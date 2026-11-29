#!/usr/bin/env python3
"""Forced SSH command for a dedicated OpenVPN gateway or probe account."""

import fcntl
import json
import os
from pathlib import Path
import re
from selectors import DefaultSelector, EVENT_READ
import subprocess
import sys
import time


ID = re.compile(r'[a-z][a-z0-9-]{0,31}\Z')
CONNECTED = b'Initialization Sequence Completed'


def xray(settings, *args):
    port = int(settings['api_port'])
    if not 1 <= port <= 65535:
        raise ValueError('Invalid local API port')
    output = subprocess.run(
        [settings['xray'], 'api', args[0], f'-server=127.0.0.1:{port}', *args[1:]],
        stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=5,
    )
    return output.stdout.decode('utf-8')


def gateway_status(settings, route):
    output = xray(settings, 'bi', route['balancer'])
    override_section, marker, defaults_section = output.partition('- Selects:')
    if not marker or '- Selecting Override:' not in override_section:
        raise ValueError('Unexpected Xray status')
    overrides = re.findall(r'^\s*\d+[ \t]+([^\s]+)[ \t]*$', override_section, re.MULTILINE)
    defaults = re.findall(r'^\s*\d+[ \t]+([^\s]+)[ \t]*$', defaults_section, re.MULTILINE)
    names = {tag: name for name, tag in route['choices'].items()}
    if len(overrides) > 1 or not defaults:
        raise ValueError('Invalid Xray route status')
    return {'override': names[overrides[0]] if overrides else None, 'defaults': [names[tag] for tag in defaults]}


def gateway_command(settings, route, action, args):
    if action == 'status' and not args:
        return gateway_status(settings, route)
    if action != 'switch' or len(args) != 2:
        raise ValueError('Unsupported gateway operation')
    choice, expected = (None if value == '-' else value for value in args)
    if any(value is not None and value not in route['choices'] for value in (choice, expected)):
        raise ValueError('Unknown outbound')
    with open(settings['lock'], 'a', encoding='utf-8') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = gateway_status(settings, route)
        if state['override'] != expected:
            raise SystemExit(3)
        if choice != state['override']:
            argument = route['choices'][choice] if choice is not None else '-r'
            xray(settings, 'bo', '-b', route['balancer'], argument)
            state = gateway_status(settings, route)
            if state['override'] != choice:
                raise ValueError('Xray did not apply the selection')
        return state


def probe(profile):
    started = time.monotonic()
    deadline = started + 30
    output = bytearray()
    with subprocess.Popen([
        '/usr/sbin/openvpn', '--config', profile, '--dev', 'null',
        '--disable-dco', '--ifconfig-noexec', '--route-noexec', '--route-nopull',
        '--script-security', '1', '--auth-nocache', '--connect-retry-max', '1',
        '--connect-timeout', '10', '--verb', '3',
    ], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as client:
        try:
            with DefaultSelector() as selector:
                selector.register(client.stdout, EVENT_READ)
                while time.monotonic() < deadline:
                    if not selector.select(max(0, deadline - time.monotonic())):
                        break
                    chunk = os.read(client.stdout.fileno(), 4096)
                    if not chunk:
                        break
                    output.extend(chunk)
                    if CONNECTED in output or len(output) >= 65_536:
                        break
        finally:
            if client.poll() is None:
                client.terminate()
                try:
                    client.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    client.kill()
                    client.wait()
    if CONNECTED in output:
        result = 'connected'
    elif b'AUTH_FAILED' in output:
        result = 'authentication'
    elif b'TLS Error' in output:
        result = 'tls'
    elif time.monotonic() >= deadline:
        result = 'timeout'
    else:
        result = 'client'
    return {'connected': result == 'connected', 'result': result, 'elapsed_ms': round((time.monotonic() - started) * 1000)}


def session_count(route):
    path = Path(route['status_file'])
    with path.open('rb') as status:
        metadata = os.fstat(status.fileno())
        if not 0 <= time.time() - metadata.st_mtime <= int(route['max_age']):
            raise ValueError('Session status is stale')
        data = status.read(4_194_305)
    lines = data.splitlines()
    if len(data) > 4_194_304 or not lines or lines[-1] != b'END':
        raise ValueError('Incomplete session snapshot')
    if not any(line.startswith((b'HEADER,CLIENT_LIST,', b'HEADER\tCLIENT_LIST\t')) for line in lines):
        raise ValueError('Unsupported session snapshot')
    return {'count': sum(line.startswith((b'CLIENT_LIST,', b'CLIENT_LIST\t')) for line in lines)}


def main():
    role, private_config = sys.argv[1:]
    settings = json.loads(Path(private_config).read_text(encoding='utf-8'))
    action, node, *args = os.environ['SSH_ORIGINAL_COMMAND'].split()
    if not all(value == '-' or ID.fullmatch(value) for value in (action, node, *args)):
        raise ValueError('Invalid command')
    route = settings['routes'][node]
    if role == 'gateway':
        result = gateway_command(settings, route, action, args)
    elif role == 'probe' and action == 'probe' and not args:
        with open(route['lock'], 'a', encoding='utf-8') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result = probe(route['profile'])
    elif role == 'sessions' and action == 'sessions' and not args:
        result = session_count(route)
    else:
        raise ValueError('Unsupported role or operation')
    print(json.dumps(result, separators=(',', ':')))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        sys.exit('Tunnel peer refused or could not complete the request')
