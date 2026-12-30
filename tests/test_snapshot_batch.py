"""Periodic node snapshots must not issue a write for every active session."""
import os
import shutil
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session

from backend.routers import mirza


class SnapshotBatchTests(unittest.IsolatedAsyncioTestCase):
    async def exercise(self, url):
        engine = create_engine(url)
        self.addCleanup(engine.dispose)
        now = 100000
        with Session(engine) as db:
            mirza._ensure_session_table(db)
            insert = text("INSERT INTO active_sessions "
                          "(session_id,user_uuid,node_id,common_name,remote_addr,acquired_at,last_seen) "
                          "VALUES (:id,:id,:node,:name,:remote,:start,:seen)")
            rows = [{"id": str(i), "name": f"client-{i}", "remote": f"client:{i}", "node": 1,
                     "start": now - 60, "seen": now - 30} for i in range(1200)]
            rows.extend([dict(rows[0], id="other-node", node=2),
                         dict(rows[1199], id="new-lock", start=now - 14, seen=now - 14),
                         dict(rows[1], id="newer", start=now - 15, seen=now + 5)])
            db.execute(insert, rows)
            db.commit()
            items = [{"common_name": " " + row["name"], "remote_addr": row["remote"]} for row in rows[:800]]
            request = mirza._GlobalSessionSnapshotRequest(sessions=items + [items[0]])
            writes = []

            @event.listens_for(engine, "before_cursor_execute")
            def capture(conn, cursor, statement, params, ctx, many):
                if statement.lstrip().startswith(("DELETE", "UPDATE")):
                    writes.append(statement)

            with patch.object(mirza, "_get_session_node", return_value=SimpleNamespace(id=1, name="demo")), \
                 patch.object(mirza, "_session_time", SimpleNamespace(time=lambda: now)):
                result = await mirza.global_session_snapshot(request, db, "fixture")
                self.assertEqual(result["received"], 800)
                self.assertEqual(result["pruned"], 400)
                self.assertEqual(result["active_sessions"], 802)
                self.assertEqual(len(writes), 3, f"{len(writes)} writes for a single snapshot")
                self.assertEqual(result["refreshed"], 800)
                seen = dict(db.execute(text("SELECT session_id, last_seen FROM active_sessions")).all())
                self.assertEqual(seen["other-node"], now - 30)
                self.assertEqual(seen["new-lock"], now - 14)
                self.assertEqual(seen["newer"], now + 5)
                self.assertEqual([seen[str(i)] for i in range(800)], [now] * 800)
                # Simulate the same identity being reacquired between the SELECT
                # and the DELETE. Its new lock must survive the old snapshot.
                @event.listens_for(engine, "before_cursor_execute")
                def reacquire(conn, cursor, statement, params, ctx, many):
                    if statement.lstrip().startswith("DELETE"):
                        conn.execute(text("UPDATE active_sessions SET acquired_at=:time WHERE session_id='0'"),
                                     {"time": now})
                empty = await mirza.global_session_snapshot(mirza._GlobalSessionSnapshotRequest(), db, "fixture")
                self.assertEqual(empty["pruned"], 799)
                self.assertEqual(empty["active_sessions"], 3)
                self.assertEqual(set(db.scalars(text("SELECT session_id FROM active_sessions"))),
                                 {"0", "new-lock", "newer", "other-node"})

    async def test_sqlite_scoped_snapshot(self):
        await self.exercise("sqlite://")

    @unittest.skipUnless(all(shutil.which(x) for x in ("initdb", "pg_ctl", "psql", "pg_restore"))
                         and getattr(os, "geteuid", lambda: 0)() != 0, "disposable PostgreSQL required")
    async def test_postgres_scoped_snapshot(self):
        from scripts.pvnetwork_artifacts import rehearsal_cluster
        with rehearsal_cluster() as (url, environment), patch.dict(os.environ, environment, clear=True):
            await self.exercise(url)
