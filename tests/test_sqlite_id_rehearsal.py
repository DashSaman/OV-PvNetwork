from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from sqlalchemy.dialects import sqlite
from sqlalchemy.schema import CreateIndex, CreateTable

from backend.db.models import Base
from scripts.pvnetwork_lifecycle import sha256, sqlite_fingerprint, sqlite_restore
from scripts.pvnetwork_sqlite_ids import TABLES, inspect_keys, stage_copy


class RehearsalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.snapshot = Path(tmp.name) / "before.db"
        self.copy = Path(tmp.name) / "after.db"
        dialect = sqlite.dialect()
        with closing(sqlite3.connect(self.snapshot)) as db, db:
            for table in Base.metadata.sorted_tables:
                ddl = str(CreateTable(table).compile(dialect=dialect))
                if table.name in TABLES:
                    ddl = ddl.replace("id INTEGER NOT NULL", "id BIGINT NOT NULL", 1)
                db.execute(ddl)
                for index in table.indexes:
                    db.execute(str(CreateIndex(index).compile(dialect=dialect)))
            db.execute("INSERT INTO users(uuid,name,owner,expiry_date,last_node_usage,is_active,device_limit,used,total) "
                       "VALUES('demo','demo','team','2030-01-01',0,1,1,5,50)")
            db.execute("INSERT INTO usage_history VALUES(11,'demo',5,50,100)")

    def test_upgrade_and_rollback_preserve_owners_ids_and_all_rows(self):
        before = sha256(self.snapshot)
        self.assertEqual({"legacy_bigint"}, set(inspect_keys(self.snapshot).values()))
        self.assertEqual({"ok"}, set(stage_copy(self.snapshot, self.copy).values()))
        self.assertEqual(sqlite_fingerprint(self.snapshot), sqlite_fingerprint(self.copy))
        with closing(sqlite3.connect(self.copy)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("INSERT INTO usage_history(user_uuid,used,total,sampled_at) VALUES('demo',7,50,200)")
            self.assertEqual(db.execute("SELECT id FROM usage_history ORDER BY id").fetchall(), [(11,), (12,)])
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO usage_history(user_uuid,used,sampled_at) VALUES('missing',0,1)")
            db.commit()
        sqlite_restore(self.snapshot, self.copy, sqlite_fingerprint(self.snapshot))
        self.assertEqual(inspect_keys(self.copy), inspect_keys(self.snapshot))
        self.assertEqual(before, sha256(self.snapshot))

    def test_history_preview_then_daily_copy(self):
        from scripts.pvnetwork_history import rollup
        stage_copy(self.snapshot, self.copy)
        with closing(sqlite3.connect(self.copy)) as db, db:
            db.executemany("INSERT INTO usage_history(user_uuid,used,total,sampled_at) VALUES('demo',?,50,?)",
                           [(7, 100), (2, 86400), (3, 86401), (4, 41 * 86400), (5, 41 * 86400 + 1)])
        old = sha256(self.copy)
        preview = rollup(self.copy, 30, now=70 * 86400)
        self.assertEqual(preview["rows_to_remove"], 2)
        self.assertFalse(preview["staged"])
        result = self.copy.with_name("daily.db")
        rollup(self.copy, 30, result, now=70 * 86400)
        self.assertEqual(sha256(self.copy), old)
        with closing(sqlite3.connect(result)) as db:
            self.assertEqual([(7,), (3,), (4,), (5,)], db.execute("SELECT used FROM usage_history ORDER BY id").fetchall())
        with self.assertRaises(ValueError):
            rollup(self.copy, 30, self.copy)

    def test_refuses_sidecars_drift_and_overwrites(self):
        marker = self.snapshot.with_name(self.snapshot.name + "-wal")
        marker.touch()
        with self.assertRaises(ValueError):
            stage_copy(self.snapshot, self.copy)
        marker.unlink()
        with self.assertRaises(ValueError):
            stage_copy(self.snapshot, self.snapshot)
        with closing(sqlite3.connect(self.snapshot)) as db:
            db.execute("CREATE INDEX custom ON usage_history(used)")
        with self.assertRaises(ValueError):
            stage_copy(self.snapshot, self.copy)
        self.assertFalse(self.copy.exists())
