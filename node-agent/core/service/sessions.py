"""Refresh central device leases without restarting OpenVPN or the agent."""
import concurrent.futures
import http.client
import json
import subprocess
import socket
import urllib.error
import urllib.request

from core.config import settings
from core.controller_transport import open_controller
from core.service.accounting import status_samples,parse_status


def _request(action, payload):
    return urllib.request.Request(settings.panel_url.rstrip('/')+'/api/integrations/mirza/session/'+action,
                data=json.dumps(payload).encode(),method='POST',
                headers={'Content-Type':'application/json','X-PVNetwork-Node-Key':settings.api_key})


def callback(action,payload):
    request = _request(action, payload)
    try:
        with open_controller(request,timeout=4) as response:return response.status
    except urllib.error.HTTPError as exc:
        exc.close()
        return exc.code
    except (OSError, http.client.HTTPException):return 0


def _heartbeat_batch(items):
    """Only an explicitly unsupported route permits legacy replay."""
    request = _request('heartbeat-batch', {'sessions': items})
    try:
        with open_controller(request, timeout=6) as response:
            if response.status != 200:
                return []
            raw = response.read(65537)
        if len(raw) > 65536:
            return []
        body = json.loads(raw)
    except urllib.error.HTTPError as exc:
        exc.close()
        return None if exc.code in (404, 405) else []
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
        return []
    if not isinstance(body, dict) or body.get('success') is not True:
        return []
    results = body.get('results')
    if not isinstance(results, list) or len(results) != len(items):
        return []
    codes = []
    for item, result in zip(items, results):
        if not isinstance(result, dict) or any(result.get(k) != v for k, v in item.items()):
            return []
        code = result.get('status')
        if type(code) is not int or code not in (200, 403, 404, 409, 422):
            return []
        codes.append(code)
    return codes


def terminate_session(sample,all_samples):
    # Client IDs address one transport instance; never kill another accepted
    # session of the same common name due to an excess-device heartbeat.
    # Resolve and act on the SAME connected socket. A server restart cannot
    # turn an old client ID into another user's newly allocated client ID.
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as management:
        management.settimeout(3);management.connect(settings.openvpn_management_socket)
        management.sendall(b'status 3\n');content=b''
        while b'\nEND\n' not in content and b'\nEND\r\n' not in content:
            chunk=management.recv(65536)
            if not chunk:return
            content+=chunk
            if len(content)>4*1024**2:return
        current=parse_status(content.decode(errors='replace'))
        identity=[x for x in current if all(x[key]==sample[key] for key in ['name','remote','since'])]
        if len(identity)!=1 or not isinstance(identity[0].get('client_id'),int):return
        management.sendall(('client-kill '+str(identity[0]['client_id'])+'\nquit\n').encode())


def synchronize():
    samples=status_samples(settings.openvpn_status_file,require_complete=True)
    if samples is None:return 0
    items = [{'common_name': x['name'], 'remote_addr': x['remote']} for x in samples]

    def refresh(index):
        if callback('heartbeat', items[index]) in {403, 409}:
            terminate_session(samples[index], samples)

    if len(items) == 1:
        refresh(0)
    else:
        for offset in range(0, len(items), 100):
            codes = _heartbeat_batch(items[offset:offset + 100])
            if codes is None:
                with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                    list(pool.map(refresh, range(offset, len(items))))
                break
            if not codes:
                # Ambiguous transport or invalid response. Never replay a
                # possibly committed request or interpret it as a denial.
                return 0
            for index, code in enumerate(codes, offset):
                if code in {403, 409}:
                    terminate_session(samples[index], samples)
    # A truncated authoritative snapshot would evict valid connections.
    if len(items) > 4096:
        return 0
    return callback('snapshot', {'sessions': items})
