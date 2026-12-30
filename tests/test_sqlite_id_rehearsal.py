from contextlib import closing
import os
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

    def test_login_reseller_visibility_and_subscription_survive_both_directions(self):
        import os
        import secrets
        from urllib.parse import urlencode
        from unittest.mock import AsyncMock, patch
        from fastapi import FastAPI
        from sqlalchemy import create_engine
        from sqlalchemy.orm import Session
        from backend.auth import auth
        from backend.auth.hash import hash_password
        from backend.db.engine import get_db
        from backend.routers import sub, users
        from tests.test_node_archive_api import AsgiClient
        password = secrets.token_hex(18)
        with closing(sqlite3.connect(self.snapshot)) as db, db:
            db.execute("INSERT INTO admins(username,password,is_active) VALUES('team',?,1)", (hash_password(password),))
            db.execute("INSERT INTO users(uuid,name,owner,expiry_date,last_node_usage,is_active,device_limit,used,total) "
                       "VALUES('unrelated','unrelated','other','2030-01-01',0,1,1,4,50)")
        def exercise(path):
            engine = create_engine("sqlite:///" + str(path), connect_args={"check_same_thread": False})
            def database():
                with Session(engine) as db:
                    yield db
            app = FastAPI()
            app.include_router(auth.router, prefix="/api")
            app.include_router(users.router, prefix="/api")
            app.include_router(sub.router)
            app.dependency_overrides[get_db] = database
            client = AsgiClient(app)
            try:
                headers = {"origin": "https://test.invalid", "sec-fetch-site": "same-origin", "x-pvnetwork-browser": "1"}
                login = client.post("/api/login", headers={**headers, "content-type": "application/x-www-form-urlencoded"},
                                    content=urlencode({"username": "team", "password": password}).encode())
                self.assertEqual(login.status_code, 200)
                self.assertTrue(login.json()["browser_session"])
                headers["cookie"] = login.headers["set-cookie"].split(";")[0]
                with patch.object(users, "get_display_live_presence", AsyncMock(return_value={})):
                    listing = client.request("GET", "/api/users/", headers=headers)
                self.assertEqual([u["name"] for u in listing.json()["data"]], ["demo"])
                page = client.get(sub.router.prefix + "/demo")
                self.assertEqual(page.status_code, 200)
                nonce = page.headers["content-security-policy"].split("'nonce-")[1].split("'")[0]
                self.assertIn(f'nonce="{nonce}"', page.text)
                self.assertNotIn(nonce, client.get(sub.router.prefix + "/demo").text)
                self.assertEqual(client.post("/api/logout", headers=headers).status_code, 200)
                self.assertEqual(client.request("GET", "/api/users/", headers=headers).status_code, 401)
            finally:
                engine.dispose()
        with patch.dict(os.environ, PVNETWORK_STATE_DIR=str(self.snapshot.parent)):
            exercise(self.snapshot)
            stage_copy(self.snapshot, self.copy)
            exercise(self.copy)
            sqlite_restore(self.snapshot, self.copy, sqlite_fingerprint(self.snapshot))
            exercise(self.copy)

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

    def test_field_rotation_preflight_and_rollback(self):
        from cryptography.fernet import Fernet, InvalidToken
        from backend.monitoring_crypto import field_cipher
        from scripts.pvnetwork_field_rotation import rotate
        stage_copy(self.snapshot, self.copy)
        old = field_cipher("private-test-key")
        key = Fernet.generate_key().decode()
        replacement = field_cipher("independent-signing-secret", key)
        after = self.copy.with_name("new-fields.db")
        with closing(sqlite3.connect(self.copy)) as db, db:
            db.execute("INSERT INTO principal_security(username,principal_type,totp_enabled,updated_at,totp_secret_encrypted) "
                       "VALUES('demo','admin',1,12,?)", (old.encrypt(b"synthetic-value").decode(),))
        digest = sha256(self.copy)
        self.assertFalse(rotate(self.copy, old)["staged"])
        with self.assertRaisesRegex(ValueError, "independent"):
            rotate(self.copy, old, after, field_cipher("private-test-key"))
        self.assertFalse(after.exists())
        with self.assertRaises(InvalidToken):
            rotate(self.copy, replacement, after, old)
        self.assertFalse(after.exists())
        self.assertTrue(rotate(self.copy, old, after, replacement)["staged"])
        if os.name == "posix":
            self.assertEqual(after.stat().st_mode & 0o777, 0o600)
        self.assertEqual(digest, sha256(self.copy))
        with closing(sqlite3.connect(after)) as db:
            cipher = db.execute("SELECT totp_secret_encrypted FROM principal_security").fetchone()[0]
        self.assertEqual(field_cipher("rotated-signing-secret", key).decrypt(cipher.encode()), b"synthetic-value")
        with self.assertRaises(InvalidToken):
            old.decrypt(cipher.encode())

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
