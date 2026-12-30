"""PVN-1057. Check the real DB, API contract and overlapping session limits."""
import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import os
import shutil
import threading
import unittest
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, event, select, update
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from backend.db.models import ActiveSession, Node, User, UserNode
from backend.routers import mirza

KEY = "test-only-node-a"
NOW = 100000


def item(name, remote="127.0.0.1:8080", node="Lab"):
    return {"common_name": name + "-" + node, "remote_addr": remote}


def prepare(engine, count=100):
    for model in (User, Node, UserNode, ActiveSession):
        model.__table__.create(engine)
    with Session(engine) as db:
        db.add_all([Node(id=i, name=name, key=key, address="localhost", protocol="udp",
                         port=9090, ovpn_port=1194, status=i != 3)
                    for i, name, key in [(1, "Lab", KEY), (2, "Beta", "test-other"), (3, "Off", "off")]])
        for i in range(count):
            db.add(User(uuid=str(i), name=f"user{i}", owner="fixture", expiry_date=date(2099, 1, 1),
                        used=0, total=0, device_limit=0 if i == 2 else 1))
        db.flush()
        db.add_all([UserNode(user_uuid="0", node_id=1), UserNode(user_uuid="1", node_id=2)])
        db.commit()


def batch(db, items, key=KEY):
    return mirza.global_session_heartbeat_batch(mirza._HeartbeatBatch(sessions=items), db, key)


class SessionRefreshTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://", poolclass=StaticPool,
                                    connect_args={"check_same_thread": False})
        self.addCleanup(self.engine.dispose)
        prepare(self.engine)
        self.db = Session(self.engine, expire_on_commit=False)
        self.addCleanup(self.db.close)
        self.enterContext(patch.object(mirza, "_session_time", unittest.mock.Mock(time=lambda: NOW)))

    def test_wire_auth_and_bounds(self):
        app = FastAPI()
        app.include_router(mirza.router)
        app.dependency_overrides[mirza._session_get_db] = lambda: self.db

        async def post(key, count):
            headers = [(b"content-type", b"application/json")]
            if key:
                headers.append((b"x-pvnetwork-node-key", key.encode()))
            scope = {"type": "http", "method": "POST", "headers": headers,
                     "path": "/integrations/mirza/session/heartbeat-batch", "query_string": b""}
            messages = []

            async def receive():
                return {"type": "http.request", "body": json.dumps({"sessions": [item("user0")] * count}).encode()}

            async def send(message):
                messages.append(message)

            await app(scope, receive, send)
            return messages[0]["status"], json.loads(messages[-1]["body"])

        for key, count, status in [(None, 1, 422), ("wrong", 1, 401), ("off", 1, 401),
                                   (KEY, 0, 422), (KEY, 101, 422)]:
            self.assertEqual(asyncio.run(post(key, count))[0], status)
        self.assertEqual(self.db.query(ActiveSession).count(), 0)
        self.assertEqual(asyncio.run(post(KEY, 1)),
                         (200, {"success": True, "results": [dict(item("user0"), status=200)]}))

    def test_scope_and_order_preserve_single_heartbeat_policy(self):
        items = [item("user0"), item("user1"), item("unknown"), item("user2", node="Beta"),
                 item("user2"), item("user2", "[::1]:999"), item("user0", "127.0.0.1:999")]
        for _ in range(2):
            results = batch(self.db, items)["results"]
            self.assertEqual(results, [dict(req, status=code) for req, code in
                                       zip(items, [200, 403, 404, 422, 200, 200, 200])])
            self.assertEqual(self.db.query(ActiveSession).count(), 3)
            self.assertEqual(self.db.query(ActiveSession).filter_by(user_uuid="0").one().remote_addr,
                             items[0]["remote_addr"])
        # A revoked grant must not refresh an existing lease via the fast path.
        self.db.add(UserNode(user_uuid="2", node_id=2))
        self.db.execute(update(ActiveSession).values(last_seen=NOW - 30))
        self.db.commit()
        self.assertEqual(batch(self.db, [item("user2")])["results"][0]["status"], 403)
        self.assertEqual(set(self.db.scalars(select(ActiveSession.last_seen))), {NOW - 30})

    def test_bounded_work_stale_locks_and_limit_reduction(self):
        items = [item(f"user{i}") for i in range(2, 100)]
        with patch.object(self.db, "commit", wraps=self.db.commit) as commits:
            batch(self.db, items)
            self.assertEqual(commits.call_count, 1)
        self.db.execute(update(ActiveSession).values(last_seen=NOW - 30))
        self.db.commit()
        statements = []

        @event.listens_for(self.engine, "before_cursor_execute")
        def capture(conn, cursor, statement, params, ctx, many):
            statements.append(statement.strip().split()[0])

        with patch.object(mirza, "_refresh_heartbeat", side_effect=AssertionError("unexpected recovery")):
            result = batch(self.db, items + items[:2])
        self.assertEqual(len(result["results"]), 100)
        self.assertLessEqual(len(statements), 10, statements)
        self.assertEqual(statements.count("UPDATE"), 1)
        self.assertEqual(set(self.db.scalars(select(ActiveSession.last_seen))), {NOW})
        batch(self.db, [item("user2", "127.0.0.1:999")])
        self.db.execute(update(User).where(User.uuid == "2").values(device_limit=1))
        self.db.execute(update(ActiveSession).where(ActiveSession.user_uuid == "3").values(last_seen=NOW - 91))
        self.db.commit()
        batch(self.db, [item("user2"), item("user3", "127.0.0.1:1234")])
        self.assertEqual(self.db.query(ActiveSession).filter_by(user_uuid="2").one().remote_addr,
                         items[0]["remote_addr"])
        self.assertEqual(self.db.query(ActiveSession).filter_by(user_uuid="3").one().remote_addr,
                         "127.0.0.1:1234")

    def test_incomplete_recovery_does_not_commit_a_partial_batch(self):
        original = mirza._refresh_heartbeat

        def fail_second(request, db, node):
            if request.common_name == "user3-Lab":
                raise RuntimeError("interrupted recovery")
            return original(request, db, node)

        with patch.object(mirza, "_refresh_heartbeat", side_effect=fail_second):
            with self.assertRaises(RuntimeError):
                batch(self.db, [item("user2"), item("user3")])
        self.db.close()  # FastAPI dependency teardown rolls back the transaction.
        with Session(self.engine) as db:
            self.assertEqual(db.query(ActiveSession).count(), 0)

    @unittest.skipUnless(all(shutil.which(x) for x in ("initdb", "pg_ctl", "psql", "pg_restore"))
                         and getattr(os, "geteuid", lambda: 0)() != 0, "disposable PostgreSQL required")
    def test_parallel_postgres_recovery_and_acquire_cannot_exceed_limit(self):
        from tests.pvn_session_postgres import rehearsal_cluster
        with rehearsal_cluster() as (url, environment), patch.dict(os.environ, environment, clear=True):
            engine = create_engine(url)
            try:
                prepare(engine, 6)
                barrier = threading.Barrier(8)

                def run(i):
                    with Session(engine, expire_on_commit=False) as db:
                        node, key = ("Lab", KEY) if i % 2 == 0 else ("Beta", "test-other")
                        req = item("user4", f"127.0.0.1:{1000+i}", node=node)
                        barrier.wait(timeout=10)
                        if i % 2:
                            try:
                                asyncio.run(mirza.global_session_acquire(mirza._GlobalSessionRequest(**req),
                                                                        db, key))
                            except HTTPException as exc:
                                self.assertEqual(exc.status_code, 409)
                        else:
                            batch(db, [req], key)

                with ThreadPoolExecutor(max_workers=8) as pool:
                    list(pool.map(run, range(8)))
                with Session(engine, expire_on_commit=False) as db:
                    lock = db.query(ActiveSession).one()
                    active = {"common_name": lock.common_name, "remote_addr": lock.remote_addr}
                    with patch.object(mirza, "_refresh_heartbeat", side_effect=AssertionError("slow path")):
                        batch(db, [active], KEY if lock.node_id == 1 else "test-other")
                    self.assertEqual(db.query(ActiveSession).count(), 1)

                # Both batches renew a live unlimited lease and compete to
                # recover a one-device account. Their input order is reversed.
                with Session(engine, expire_on_commit=False) as db:
                    batch(db, [item("user2")])
                    batch(db, [item("user2", node="Beta")], "test-other")
                mixed = threading.Barrier(2)

                def recover(pair):
                    node, key = pair
                    requests = [item("user2", node=node), item("user5", node=node)]
                    if node == "Beta":
                        requests.reverse()
                    with Session(engine, expire_on_commit=False) as db:
                        mixed.wait(timeout=10)
                        response = batch(db, requests, key)
                        self.assertEqual(response["results"], [dict(r, status=200) for r in requests])

                with ThreadPoolExecutor(max_workers=2) as pool:
                    list(pool.map(recover, [("Lab", KEY), ("Beta", "test-other")]))
                with Session(engine) as db:
                    self.assertEqual(db.query(ActiveSession).filter_by(user_uuid="2").count(), 2)
                    self.assertEqual(db.query(ActiveSession).filter_by(user_uuid="5").count(), 1)
            finally:
                engine.dispose()
