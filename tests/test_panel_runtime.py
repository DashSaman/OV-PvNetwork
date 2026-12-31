"""Exercise operational guarantees without a real node, service, or customer data."""
import asyncio
from collections import deque
from datetime import date
import inspect
import os
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch

os.environ.setdefault("ADMIN_USERNAME", "ci-admin")
os.environ.setdefault("ADMIN_PASSWORD_HASH", "test-only")
os.environ.setdefault("JWT_SECRET_KEY", "ci-fixture-only-not-a-real-jwt-secret")

import jwt
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from starlette.requests import Request
from starlette.responses import Response

from backend import audit, security_core, security_middleware as guard
from backend.auth import auth
from backend.db.engine import Base, _build_engine_options
from backend.db.models import Admin, AuditLog, PrincipalSecurity, RecoveryCode, UsageHistory, User
from backend.operations import history, live_presence, server_info, user_live_rates
from backend.routers import admins, fleet, security, setting, users

OWNER = {"type": "main_admin", "username": "owner"}


def request(path="/api/login"):
    return Request({"type": "http", "method": "POST", "scheme": "https", "path": path,
                    "server": ("fixture.invalid", 443), "client": ("127.0.0.1", 1), "query_string": b"",
                    "headers": [(b"x-forwarded-for", b"203.0.113.1, 192.0.2.3"), (b"x-request-id", b"same")]})


class PanelRuntimeTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        # Concurrent dashboard workers need separate connections to the same DB.
        # A StaticPool on :memory: shares a single SQLite handle across threads.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        url = "sqlite:///" + (Path(tmp.name) / "panel.db").as_posix()
        self.engine = create_engine(url, **_build_engine_options(url))
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.db = self.Session()
        self.addCleanup(self.db.close)
        self.db.add_all([User(uuid="a", name="alpha", owner="alice", used=None, total=None, expiry_date=date.today()),
                         User(uuid="b", name="beta", owner="bob", used=54, total=100, expiry_date=date.today())])
        self.db.commit()

    async def test_cold_dashboard_requests_share_one_sample_but_not_reseller_scope(self):
        with self.engine.connect() as first, self.engine.connect() as second:
            self.assertIsNot(first.connection.driver_connection, second.connection.driver_connection)
        calls = 0

        async def sample():
            nonlocal calls
            calls += 1
            await asyncio.sleep(0.03)
            return {"counts_by_uuid": {"a": 1, "b": 2}, "online_users": 2}

        with patch("backend.db.engine.sessionLocal", self.Session), patch.dict(
            setting._dashboard_live_cache, {}, clear=True
        ), patch.object(live_presence, "get_display_live_presence", sample):
            actors = [OWNER, {"type": "admin", "username": "alice"}, {"type": "admin", "username": "bob"}] * 4
            results = await asyncio.gather(*(setting.get_dashboard_live(user=actor) for actor in actors))
            self.assertEqual(calls, 1)
            for actor, result in zip(actors, results):
                visible = result["data"]["presence"]["counts_by_uuid"]
                self.assertEqual(set(visible), {"owner": {"a", "b"}, "alice": {"a"}, "bob": {"b"}}[actor["username"]])
            self.assertEqual(set(setting._dashboard_live_cache["data"]["presence"]["counts_by_uuid"]), {"a", "b"})

    async def test_dashboard_times_existing_status_call_and_keeps_controller_identity(self):
        node = dict(id=1, name="Test", address="node.example.invalid", port=9090, key="fixture",
                    tunnel_address=None, protocol="udp", ovpn_port=1194, enabled=True)
        specs = [node, {**node, "id": 2, "enabled": False}, {**node, "id": 3}]
        replies = [{"id": 9, "name": "untrusted", "api_latency_ms": -50,
                    "_sample_mono": -1, "rx_bytes": 100, "tx_bytes": 250}, {}]
        with patch.object(setting, "_dashboard_nodes", return_value=specs), patch.object(
            live_presence, "get_display_live_presence", AsyncMock(return_value={})
        ), patch("backend.node.requests.NodeRequests") as factory, patch.dict(
            setting._dashboard_rate_state, {}, clear=True
        ):
            clients = {node["address"]: Mock(), "offline.example.invalid": Mock()}
            for client, reply in zip(clients.values(), replies):
                client.get_node_info.return_value = reply
            factory.side_effect = lambda **kw: clients[kw["address"]]
            specs[2]["address"] = "offline.example.invalid"
            result = await setting._collect_dashboard()
            self.assertEqual(factory.call_count, 2)
            for client in clients.values():
                client.get_node_info.assert_called_once_with()
            online, disabled, unreachable = result["nodes"]
            self.assertEqual((online["id"], online["name"]), (1, "Test"))
            self.assertGreaterEqual(online["api_latency_ms"], 0)
            self.assertNotIn("_sample_mono", online)
            for other in (disabled, unreachable):
                self.assertFalse(other["available"])
                self.assertNotIn("api_latency_ms", other)

    async def test_dashboard_retry_after_error_does_not_cache_failure(self):
        with patch("backend.db.engine.sessionLocal", self.Session), patch.dict(
            setting._dashboard_live_cache, {}, clear=True
        ), patch.object(live_presence, "get_display_live_presence", AsyncMock(side_effect=[RuntimeError(), {}])):
            with self.assertRaises(RuntimeError):
                await setting.get_dashboard_live(user=OWNER)
            self.assertTrue((await asyncio.wait_for(setting.get_dashboard_live(user=OWNER), 2))["success"])

    def test_owner_checks_are_current_batched_and_skip_empty_samples(self):
        statements = []
        event.listen(self.engine, "before_cursor_execute", lambda c, cursor, stmt, *args: statements.append(stmt))
        self.assertEqual(live_presence.visible_user_ids(self.db, "alice", []), set())
        self.assertFalse(statements)
        ids = ["b"] + [str(i) for i in range(500)] + ["a"]
        self.assertEqual(live_presence.visible_user_ids(self.db, "alice", ids), {"a"})
        self.assertEqual(len(statements), 2)
        self.db.query(User).filter_by(uuid="a").update({"owner": "bob"})
        self.db.commit()
        self.assertFalse(live_presence.visible_user_ids(self.db, "alice", ids))

    async def test_operations_and_presence_ignore_disabled_nodes_and_expired_rows(self):
        from backend.db.models import ActiveSession, Node
        from backend.routers import operations
        now = int(time.time())
        for node in (1, 2):
            self.db.add(Node(id=node, name=str(node), address="lab.invalid", port=9090, key="demo",
                             status=node == 1, protocol="udp", ovpn_port=1194))
        self.db.flush()
        for i, (node, age) in enumerate([(1, 0), (1, 120), (2, 0)]):
            self.db.add(ActiveSession(session_id=str(i), user_uuid="a", node_id=node, common_name="alpha",
                                      remote_addr=str(i), acquired_at=now - 124, last_seen=now - age))
        self.db.commit()
        with patch.object(operations, "build_nodes_health", AsyncMock(return_value=[])):
            result = (await operations.dashboard(self.db, OWNER)).data
        self.assertEqual((result["users_total"], result["users_active"], result["online_sessions"]), (2, 2, 1))
        self.assertEqual((result["used_bytes"], result["allocated_bytes"]), (54, 100))
        with patch.object(live_presence, "SessionLocal", self.Session):
            _, central, _ = live_presence._db_snapshot()
        self.assertEqual(central, {1: {"a": (1, 0)}})

    async def test_no_uuid_read_for_cold_or_idle_rate_samples(self):
        with patch.dict(user_live_rates._cache, {}, clear=True), patch.object(user_live_rates, "_samples", deque()), \
                patch.object(user_live_rates, "_sample_all", AsyncMock(return_value={"total": {"alpha": 1}})), \
                patch.object(user_live_rates, "_uuid_map") as lookup:
            result = await user_live_rates.get_user_live_rates()
            self.assertEqual(result["rates_bps_by_uuid"], {})
            lookup.assert_not_called()

    async def test_rates_only_resolve_users_with_positive_deltas(self):
        old = {"total": {"alpha": 1, "beta": 4}, "rx": {}, "tx": {}}
        new = {"total": {"alpha": 101, "beta": 4}, "rx": {}, "tx": {}}
        with patch.dict(user_live_rates._cache, {}, clear=True), \
                patch.object(user_live_rates, "_samples", deque([(time.monotonic() - 11, old)])), \
                patch.object(user_live_rates, "_sample_all", AsyncMock(return_value=new)), \
                patch.object(user_live_rates, "sessionLocal", self.Session), \
                patch.object(user_live_rates, "_uuid_map", wraps=user_live_rates._uuid_map) as lookup:
            result = await user_live_rates.get_user_live_rates()
            self.assertEqual(set(result["rates_bps_by_uuid"]), {"a"})
            self.assertEqual(set(lookup.call_args.args[0]), {"alpha"})

    async def test_each_server_measurement_uses_one_snapshot(self):
        with patch.object(server_info.psutil, "virtual_memory", return_value=SimpleNamespace(
                total=1000, used=90, percent=9)) as memory, patch.object(
                    server_info.psutil, "disk_usage", return_value=SimpleNamespace(total=100, used=20, percent=20)) as disk:
            self.assertEqual((await server_info.get_server_info()).disk_used, 20)
            memory.assert_called_once_with()
            disk.assert_called_once_with("/")

    async def test_admin_counts_do_not_materialize_users(self):
        self.db.add_all([Admin(username="alice", password="unused"), Admin(username="no-users", password="unused")])
        self.db.commit()
        self.db.expunge_all()
        loaded = []
        event.listen(self.db, "loaded_as_persistent", lambda db, item: loaded.append(type(item)))
        result = await admins.get_all_admins(db=self.db, user=OWNER)
        self.assertEqual({row.username: row.users_count for row in result.data}, {"alice": 1, "no-users": 0})
        self.assertNotIn(User, loaded)

    def test_usage_history_written_in_one_statement_and_no_user_objects(self):
        statements = []
        event.listen(self.engine, "before_cursor_execute", lambda c, cursor, stmt, *args: statements.append(stmt))
        with patch.object(history, "SessionLocal", self.Session):
            history.record_usage_history()
        self.assertEqual(len(statements), 1)
        rows = self.db.query(UsageHistory).order_by(UsageHistory.user_uuid).all()
        self.assertEqual([(r.user_uuid, r.used, r.total) for r in rows], [("a", 0, None), ("b", 54, 100)])
        self.assertEqual(rows[0].sampled_at, rows[1].sampled_at)

    def test_user_listing_avoids_per_account_queries_and_large_in_clauses(self):
        rows = [User(uuid=f"u{i}", name=f"user{i}", owner="alice", expiry_date=date.today())
                for i in range(501)]
        self.db.add_all(rows)
        self.db.commit()
        sizes = []
        event.listen(self.engine, "before_cursor_execute",
                     lambda c, cursor, stmt, params, *args: sizes.append(len(params)))
        self.assertEqual(users._users_with_live_state(self.db, []), [])
        self.assertEqual(sizes, [])
        result = users._users_with_live_state(self.db, rows, {"u500": 1})
        self.assertTrue(result[-1].is_online)
        self.assertEqual(len(result), 501)
        self.assertEqual(len(sizes), 5)
        self.assertLessEqual(max(sizes), 501)

    async def test_sensitive_responses_are_not_cacheable(self):
        middleware = guard.SecurityHeadersMiddleware(app=Mock())
        for path in ("/api/login", "/api/users/", "/sub/example"):
            with self.subTest(path=path):
                result = await middleware.dispatch(request(path), AsyncMock(return_value=Response()))
                self.assertIn("no-store", result.headers.get("cache-control", ""))
        result = await middleware.dispatch(request("/sub-assets/brand.webp"),
                                           AsyncMock(return_value=Response(headers={"Cache-Control": "public"})))
        self.assertEqual(result.headers["cache-control"], "public")

    async def test_audit_uses_canonical_address_and_unique_server_request_ids(self):
        middleware = audit.AuditMiddleware(app=Mock())
        with patch.object(audit, "SessionLocal", self.Session):
            for _ in range(2):
                await middleware.dispatch(request(), AsyncMock(return_value=Response()))
        rows = self.db.query(AuditLog).all()
        self.assertEqual(len(rows), 2)
        self.assertEqual({r.ip_address for r in rows}, {"192.0.2.3"})
        self.assertEqual(len({r.request_id for r in rows}), 2)

    def test_jwt_requires_expiration(self):
        token = jwt.encode({"sub": auth.config.ADMIN_USERNAME, "type": "main_admin",
                            "gen": auth.config.MAIN_ADMIN_AUTH_GENERATION}, auth.config.JWT_SECRET_KEY,
                           algorithm=auth.ALGORITHM)
        with self.assertRaises(HTTPException) as exc:
            auth.get_current_user(token=token, db=self.db)
        self.assertEqual(exc.exception.status_code, 401)

    def test_password_hashing_is_not_executed_in_async_login(self):
        self.assertFalse(inspect.iscoroutinefunction(auth.login))

    def test_recovery_claim_must_still_be_unused_after_hash_check(self):
        self.db.add(RecoveryCode(id=1, username="owner", principal_type="main_admin",
                                 code_hash="fixture", created_at=1))
        self.db.commit()
        def claimed_by_other_session(*args):
            self.db.query(RecoveryCode).filter_by(id=1).update({"used_at": 123}, synchronize_session=False)
            self.db.commit()
            return True
        with patch.object(auth.pwd_context, "verify", side_effect=claimed_by_other_session):
            self.assertFalse(auth._consume_recovery_code(self.db, "owner", "main_admin", "0123456789-abcdef0123"))
        self.db.expire_all()
        self.assertEqual(self.db.get(RecoveryCode, 1).used_at, 123)

    def test_malformed_totp_does_not_raise_or_accept_missing_digits(self):
        with patch.object(security_core, "totp", return_value="000123"):
            for code in ("123", "۱۲۳۴۵۶", "", "invalid"):
                self.assertFalse(security_core.verify_totp("fixture", code))
            self.assertTrue(security_core.verify_totp("fixture", "000123"))

    async def test_setup_cannot_replace_enabled_second_factor(self):
        self.db.add(PrincipalSecurity(id=1, username="owner", principal_type="main_admin", totp_enabled=True,
                                      totp_secret_encrypted="existing"))
        self.db.commit()
        with self.assertRaises(HTTPException) as exc:
            await security.setup(db=self.db, u=OWNER)
        self.assertEqual(exc.exception.status_code, 409)
        self.assertEqual(self.db.get(PrincipalSecurity, 1).totp_secret_encrypted, "existing")

    async def test_enrollment_recovery_and_revocation_with_isolated_credentials(self):
        setup = await security.setup(db=self.db, u=OWNER)
        code = security.TotpCode(code=security_core.totp(setup.data["secret"]))
        # Exercise the real bcrypt scheme with a cheap work factor on test inputs only.
        hashing = auth.pwd_context.copy(bcrypt__rounds=4)
        with patch.object(security, "pwd_context", hashing), patch.object(auth, "pwd_context", hashing):
            codes = security.confirm(code, db=self.db, u=OWNER).data["recovery_codes"]
            self.assertEqual(len(set(codes)), 8)
            self.assertTrue(all(row.code_hash not in codes for row in self.db.query(RecoveryCode)))
            with self.assertRaises(HTTPException) as exc:
                security.confirm(code, db=self.db, u=OWNER)
            self.assertEqual(exc.exception.status_code, 409)
            with patch.object(auth, "authenticate_user", return_value=OWNER):
                form = SimpleNamespace(username="owner", password="fixture", client_secret=codes[0])
                self.assertIn("access_token", auth.login(form_data=form, db=self.db))
                with self.assertRaises(HTTPException) as exc:
                    auth.login(form_data=form, db=self.db)
                self.assertEqual(exc.exception.status_code, 401)
            self.assertEqual((await security.get(db=self.db, u=OWNER)).data["recovery_codes_remaining"], 7)
            await security.disable(code, db=self.db, u=OWNER)
            self.assertEqual(self.db.query(RecoveryCode).count(), 0)

    def test_fleet_state_created_on_first_write_only(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(fleet, "JOBDIR", Path(tmp) / "jobs"):
            self.assertIsNone(fleet.load("missing"))
            self.assertFalse(fleet.JOBDIR.exists())
            fleet.save({"id": "test", "state": "queued"})
            self.assertEqual(fleet.load("test")["state"], "queued")
            self.assertEqual(fleet.JOBDIR.stat().st_mode & 0o777, 0o700)
