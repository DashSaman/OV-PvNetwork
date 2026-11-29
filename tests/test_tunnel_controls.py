import importlib.util
import json
import os
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from fastapi import FastAPI

os.environ.setdefault('ADMIN_USERNAME', 'ci-admin')
os.environ.setdefault('ADMIN_PASSWORD_HASH', 'ci-not-a-production-hash')
os.environ.setdefault('JWT_SECRET_KEY', 'ci-tunnel-controls-secret-over-32-characters')

from backend.routers import tunnel_controls as controls
from tests.test_node_archive_api import AsgiClient


loader = importlib.util.spec_from_file_location('tunnel_peer', Path(__file__).resolve().parents[1] / 'scripts/pvnetwork-tunnel-peer.py')
peer = importlib.util.module_from_spec(loader)
loader.loader.exec_module(peer)


class TunnelControlsTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(controls.router)
        ssh = {'host': 'peer.example.invalid', 'user': 'tunnel', 'identity': '/private/id', 'known_hosts': '/private/known_hosts'}
        self.settings = controls.Settings(gateway=ssh, probe=ssh, routes={
            'demo': {'label': 'Demo', 'node_id': 1, 'choices': {'t6': 'Tunnel A', 'hy2': 'Tunnel B'}},
        })
        self.actor = {'type': 'main_admin'}
        app.dependency_overrides[controls.get_current_user] = lambda: self.actor
        app.dependency_overrides[controls._settings] = lambda: self.settings
        app.dependency_overrides[controls.get_db] = lambda: None
        idle = patch.object(controls, '_check_node_idle')
        self.check_idle = idle.start()
        self.addCleanup(idle.stop)
        self.client = AsgiClient(app)
        self.path = '/tunnel-controls/demo'

    def test_other_users_and_api_tokens_cannot_call_peer(self):
        with patch.object(controls, '_remote', side_effect=AssertionError('Peer access denied')):
            self.actor = {'type': 'main_admin', 'auth_kind': 'api_token'}
            self.assertEqual(self.client.post(self.path + '/probe').status_code, 403)
            self.actor = {'type': 'reseller'}
            self.assertEqual(self.client.get(self.path).status_code, 403)

    def test_unmapped_routes_and_outbounds_cannot_call_peer(self):
        with patch.object(controls, '_remote', side_effect=AssertionError('Invalid peer request')):
            self.assertEqual(self.client.post('/tunnel-controls/unknown/probe').status_code, 404)
            request = {'choice': 'not-configured', 'expected': None}
            self.assertEqual(self.client.post(self.path + '/selection', json=request).status_code, 422)

    def test_peer_commands_use_pinned_host_and_only_short_route_ids(self):
        payload = json.dumps({'override': 'hy2', 'defaults': ['t6']}).encode()
        with patch.object(controls.subprocess, 'run', return_value=CompletedProcess([], 0, payload, b'')) as run:
            response = self.client.post(self.path + '/selection', json={'choice': 'hy2', 'expected': None})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['override'], 'hy2')
        command = run.call_args.args[0]
        self.assertIn('StrictHostKeyChecking=yes', command)
        self.assertIn('IdentitiesOnly=yes', command)
        self.assertEqual(command[-4:], ['switch', 'demo', 'hy2', '-'])
        self.check_idle.assert_called_once_with(None, 1)

    def test_switch_refuses_active_node_before_remote_command(self):
        self.check_idle.side_effect = controls.HTTPException(409, 'Node has active OpenVPN sessions')
        with patch.object(controls, '_remote', side_effect=AssertionError('Unexpected switch')):
            response = self.client.post(self.path + '/selection', json={'choice': 'hy2', 'expected': None})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()['detail'], 'Node has active OpenVPN sessions')

    def test_switch_conflict_returns_409_and_probe_reports_connection(self):
        connected = json.dumps({'connected': True, 'elapsed_ms': 234, 'result': 'connected'}).encode()
        with patch.object(controls.subprocess, 'run', side_effect=[
            CompletedProcess([], 3, b'', b'private details'), CompletedProcess([], 0, connected, b''),
        ]) as run:
            response = self.client.post(self.path + '/selection', json={'choice': 'hy2', 'expected': 't6'})
            self.assertEqual(response.status_code, 409)
            self.assertNotIn('private details', response.text)
            self.assertTrue(self.client.post(self.path + '/probe').json()['connected'])
            self.assertEqual(run.call_args.args[0][-2:], ['probe', 'demo'])

    def test_config_absent_reports_no_routes(self):
        self.settings = None
        self.assertEqual(self.client.get('/tunnel-controls').json(), [])


class GatewayTests(unittest.TestCase):
    SETTINGS = {'xray': '/bin/xray'}
    ROUTE = {'balancer': 'demo-balancer', 'choices': {'t6': 'demo-default', 'hy2': 'demo-alternate'}}

    def test_empty_override_is_distinct_from_default(self):
        live_output = '  - Selecting Override:\n    1                 \n  - Selects:\n    1   demo-default\n'
        with patch.object(peer, 'xray', return_value=live_output):
            state = peer.gateway_status(self.SETTINGS, self.ROUTE)
        self.assertEqual(state, {'override': None, 'defaults': ['t6']})

    def test_gateway_reports_runtime_override_and_default(self):
        live_output = '  - Selecting Override:\n    1   demo-alternate\n  - Selects:\n    1   demo-default\n'
        with patch.object(peer, 'xray', return_value=live_output):
            state = peer.gateway_status(self.SETTINGS, self.ROUTE)
        self.assertEqual(state, {'override': 'hy2', 'defaults': ['t6']})

    def test_unknown_live_outbound_fails_closed(self):
        live_output = '  - Selecting Override:\n    1   manual-unrecognized\n  - Selects:\n    1   demo-default\n'
        with patch.object(peer, 'xray', return_value=live_output), self.assertRaises(KeyError):
            peer.gateway_status(self.SETTINGS, self.ROUTE)


class NodeSessionGateTests(unittest.TestCase):
    def test_gate_uses_live_session_count_and_fails_closed_for_missing_count(self):
        node = SimpleNamespace(status=True, address='node.example.invalid', port=9443, key='synthetic',
                               tunnel_address='public.example.invalid', protocol='udp', ovpn_port=1194)
        db = SimpleNamespace(get=lambda model, node_id: node)
        with patch.object(controls, 'NodeRequests') as request:
            info = request.return_value.get_node_info
            info.return_value = {'status': 'running', 'online_sessions': 0}
            controls._check_node_idle(db, 1)
            for response, expected in (({'status': 'running', 'online_sessions': 2}, 409), ({}, 503)):
                info.return_value = response
                with self.assertRaises(controls.HTTPException) as caught:
                    controls._check_node_idle(db, 1)
                self.assertEqual(caught.exception.status_code, expected)

    def test_legacy_peer_rejects_stale_or_partial_files(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'status'
            setting = {'status_file': str(path), 'max_age': 30}
            path.write_text('HEADER,CLIENT_LIST,Common Name\nCLIENT_LIST,synthetic\nEND\n')
            self.assertEqual(peer.session_count(setting), {'count': 1})
            os.utime(path, (0, 0))
            with self.assertRaisesRegex(ValueError, 'stale'):
                peer.session_count(setting)
            path.write_text('HEADER,CLIENT_LIST,Common Name\n')
            with self.assertRaisesRegex(ValueError, 'Incomplete'):
                peer.session_count(setting)
