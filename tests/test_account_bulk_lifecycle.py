import os
import time
import unittest
from datetime import date, timedelta
from unittest.mock import Mock, patch

os.environ.setdefault('ADMIN_USERNAME', 'ci-admin')
os.environ.setdefault('ADMIN_PASSWORD_HASH', '$2b$12$abcdefghijklmnopqrstuu1234567890123456789012')
os.environ.setdefault('JWT_SECRET_KEY', 'ci-bulk-contract-secret-over-32-characters')

from fastapi import FastAPI, Response
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.auth.auth import get_current_user
from backend.db.engine import Base, get_db
from backend.db.models import ActiveSession, Node, User, UserNode
from backend.node import assignment
from backend.operations import daily_checks
from backend.routers import operations
from tests.test_node_archive_api import AsgiClient


class BulkLifecycleTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch as patch_jobs
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        jobs = patch_jobs("backend.node.deploy.JOB_DIR", Path(directory.name))
        jobs.start()
        self.addCleanup(jobs.stop)
        self.engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
        Base.metadata.create_all(self.engine)
        self.session = sessionmaker(bind=self.engine, expire_on_commit=False)
        with self.session() as db:
            db.add(User(uuid='existing-id', name='demo', owner='owner', total=10000, used=125,
                        expiry_date=date.today() + timedelta(days=1), is_active=True, device_limit=1))
            for number, name in [(1, 'Old'), (2, 'New')]:
                db.add(Node(id=number, name=name, address=f'{name.lower()}.example.invalid', port=9443,
                            key='test-node-token', tunnel_address='vpn.example.invalid', protocol='udp', ovpn_port=21194, status=True))
            db.add(UserNode(user_uuid='existing-id', node_id=1))
            db.commit()
        self.node = {}
        for number in (1, 2):
            stub = Mock(spec=['check_node', 'create_user', 'change_user_status', 'delete_user', 'download_ovpn_client'])
            stub.check_node.return_value = True
            stub.create_user.return_value = True
            stub.change_user_status.return_value = True
            stub.download_ovpn_client.return_value = Response('<ca>test</ca>\n<cert>test</cert>\n<key>test</key>')
            self.node[number] = stub
        factories = [patch.object(assignment, '_node_request', side_effect=lambda n: self.node[n.id]),
                     patch.object(operations, 'client', side_effect=lambda n: self.node[n.id])]
        for factory in factories:
            factory.start()
            self.addCleanup(factory.stop)

        def database():
            with self.session() as db:
                yield db

        app = FastAPI()
        app.include_router(operations.router)
        app.dependency_overrides[get_db] = database
        app.dependency_overrides[get_current_user] = lambda: {'type': 'main_admin', 'username': 'ci-admin'}
        self.client = AsgiClient(app)
        self.addCleanup(self.engine.dispose)

    def assigned(self):
        with self.session() as db:
            return {row.node_id for row in db.query(UserNode).filter_by(user_uuid='existing-id')}

    def transfer(self):
        return self.client.post('/operations/users/transfer', json={
            'source_node_id': 1, 'target_node_id': 2, 'user_uuids': ['existing-id']
        }).json()

    def test_bulk_status_changes_canonical_profile_and_reports_missing_users(self):
        response = self.client.post('/operations/users/bulk', json={
            'action': 'deactivate', 'user_uuids': ['existing-id', 'missing-id', 'existing-id'],
        }).json()
        self.node[1].change_user_status.assert_called_once_with('demo-Old', False)
        self.assertEqual(response['data']['completed'], ['existing-id'])
        self.assertEqual([failure['uuid'] for failure in response['data']['failed']], ['missing-id'])

    def test_bulk_reset_baselines_real_per_node_usage(self):
        with patch.object(daily_checks, 'get_users_used_traffic', return_value={'demo-Old': 9876}) as read_usage:
            response = self.client.post('/operations/users/bulk', json={'action': 'reset_usage', 'user_uuids': ['existing-id']}).json()
        self.assertTrue(response['success'], response)
        read_usage.assert_awaited_once()
        with self.session() as db:
            self.assertEqual(db.query(User).filter_by(uuid='existing-id').one().used, 0)

    def test_move_requires_a_downloadable_target_before_releasing_source(self):
        self.node[2].download_ovpn_client.return_value = None
        self.assertFalse(self.transfer()['success'])
        self.assertIn(1, self.assigned())
        self.node[1].change_user_status.assert_not_called()

    def test_move_reuses_profile_identity_and_changes_only_target_assignment(self):
        self.assertTrue(self.transfer()['success'])
        self.assertEqual(self.assigned(), {2})
        self.node[2].create_user.assert_called_once_with('demo-New')
        self.node[2].download_ovpn_client.assert_called_once_with('demo-New')
        self.node[1].change_user_status.assert_called_once_with('demo-Old', False)
        self.node[1].delete_user.assert_not_called()

    def test_active_source_session_keeps_its_assignment_and_credential(self):
        with self.session() as db:
            now = int(time.time())
            db.add(ActiveSession(session_id='s1', user_uuid='existing-id', node_id=1,
                                 common_name='demo-Old', remote_addr='192.0.2.10', acquired_at=now, last_seen=now))
            db.commit()
        self.assertFalse(self.transfer()['success'])
        self.assertEqual(self.assigned(), {1})
        self.node[1].change_user_status.assert_not_called()

    def test_rebalance_execute_uses_the_same_destination_gate(self):
        self.node[2].download_ovpn_client.return_value = None
        with patch.object(operations, 'build_nodes_health', return_value=[
            {'id': 1, 'health': 'degraded', 'health_score': 30}, {'id': 2, 'health': 'healthy', 'health_score': 90},
        ]):
            response = self.client.post('/operations/rebalance', json={
                'execute': True, 'source_node_id': 1, 'target_node_id': 2,
            }).json()
        self.assertFalse(response['success'])
        self.assertIn(1, self.assigned())
