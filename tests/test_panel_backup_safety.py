"""Panel listing, retention and downloads on isolated, synthetic snapshots."""
import hashlib
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("ADMIN_USERNAME", "ci-admin")
os.environ.setdefault("ADMIN_PASSWORD_HASH", "test-only")
os.environ.setdefault("JWT_SECRET_KEY", "ci-fixture-only-not-a-real-jwt-secret")

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.db.engine import Base
from backend.db.models import SecuritySettings
from backend.routers import backups, security
from scripts.pvnetwork_lifecycle import verify_backup_files

OWNER = {"type": "main_admin", "username": "owner"}


class PanelBackupSafety(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        mock = patch.object(backups, "BACKUP_ROOT", self.root)
        mock.start()
        self.addCleanup(mock.stop)
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.db = Session(engine)
        self.addCleanup(self.db.close)
        self.path = self.root / "20200101-010101"
        self.path.mkdir()
        checksums = {}
        for name in ("database.dump", "env", "source.tar.gz", "runtime.tar.gz", "database-rehearsal.json"):
            content = b'{"state":"complete"}' if name.endswith(".json") else b"fixture content"
            (self.path / name).write_bytes(content)
            checksums[name] = hashlib.sha256(content).hexdigest()
        (self.path / "SHA256SUMS").write_text("".join(f"{h}  {n}\n" for n,h in checksums.items()))
        (self.path / "metadata.json").write_text(json.dumps({
            "format": "pvnetwork-native-backup-v2", "checksums": checksums,
        }))
        (self.path / "RESTORE_TEST_OK").touch()

    async def test_old_rollback_and_unrecognized_content_survive_listing(self):
        self.db.add(SecuritySettings(id=1, backup_retention_days=1))
        self.db.commit()
        extra = self.path / "operator-note"
        extra.write_text("must survive")
        os.utime(self.path, (1000000000, 1000000000))
        result = await backups.list_backups(user=OWNER, db=self.db)
        self.assertTrue(extra.exists(), "listing must never delete an operator checkpoint")
        self.assertTrue(result.data["backups"][0]["verified"])

    async def test_missing_root_is_not_created_by_a_read(self):
        missing = self.root / "missing"
        with patch.object(backups, "BACKUP_ROOT", missing):
            rows = await backups.list_backups(user=OWNER, db=self.db)
            self.assertEqual(rows.data["backups"], [])
            self.assertFalse(missing.exists())

    async def test_summary_reads_no_payload_and_never_promises_a_fresh_checksum(self):
        with patch.object(backups, "_sha256", side_effect=AssertionError("payload read")):
            result = await backups.list_backups(user=OWNER, db=self.db, summary=True)
        row = result.data["backups"][0]
        self.assertFalse(row["verified"])
        self.assertEqual(row["verification"], "recorded")
        (self.path / "FAILED.json").touch()
        result = await backups.list_backups(user=OWNER, db=self.db, summary=True)
        self.assertEqual(result.data["backups"][0]["verification"], "invalid")

    async def test_download_contains_every_file_required_by_native_restore(self):
        response = await backups.download_backup(self.path.name, user=OWNER)
        try:
            with tarfile.open(response.path) as archive:
                archive.extractall(self.root / "restore", filter="data")
            restored = self.root / "restore" / ("pvnetwork-backup-" + self.path.name)
            self.assertEqual(verify_backup_files(restored)["format"], "pvnetwork-native-backup-v2")
        finally:
            await response.background()

    async def test_download_rechecks_runtime_and_does_not_trust_listing(self):
        self.assertTrue(backups._is_verified(self.path))
        (self.path / "runtime.tar.gz").write_bytes(b"damaged")
        with self.assertRaises(HTTPException) as exc:
            await backups.download_backup(self.path.name, user=OWNER)
        self.assertEqual(exc.exception.status_code, 409)

    async def test_unavailable_missing_or_ambiguous_checksums_are_rejected(self):
        sums = self.path / "SHA256SUMS"
        original = sums.read_text()
        for value in (original + original, original.replace("  env", "  ../env"), "a" * 65537):
            with self.subTest(length=len(value)):
                sums.write_text(value)
                self.assertFalse(backups._is_verified(self.path))
        sums.write_text(original)
        (self.path / "database-rehearsal.json").unlink()
        self.assertFalse(backups._is_verified(self.path))

    async def test_legacy_dump_and_env_still_verify(self):
        for name in ("metadata.json", "runtime.tar.gz", "source.tar.gz", "database-rehearsal.json"):
            (self.path / name).unlink()
        sums = self.path / "SHA256SUMS"
        sums.write_text("\n".join(sums.read_text().splitlines()[:2]))
        self.assertTrue(backups._is_verified(self.path))

    async def test_no_access_by_reseller_or_service_token(self):
        for actor in ({"type": "admin"}, {**OWNER, "auth_kind": "api_token"}):
            with self.assertRaises(HTTPException) as exc:
                await backups.list_backups(user=actor, db=self.db)
            self.assertEqual(exc.exception.status_code, 403)

    async def test_settings_on_empty_database_and_disabled_retention_round_trip(self):
        initial = await security.get(db=self.db, u=OWNER)
        self.assertEqual(initial.data["backup_retention_days"], 10)
        self.assertEqual(self.db.query(SecuritySettings).count(), 0)
        await security.put(security.SettingsIn(backup_retention_days=0), request=None, db=self.db, u=OWNER)
        loaded = await security.get(db=self.db, u=OWNER)
        self.assertEqual(loaded.data["backup_retention_days"], 0)
        summary = await backups.list_backups(user=OWNER, db=self.db, summary=True)
        self.assertEqual(summary.data["backup_retention_days"], 0)

    async def test_retention_change_cannot_overwrite_security_settings(self):
        self.db.add(SecuritySettings(id=1, ip_allowlist_enabled=True, rate_limit_per_minute=73,
                                     allowed_cidrs='["192.0.2.0/24"]', backup_retention_days=10))
        self.db.commit()
        payload = security.RetentionIn(backup_retention_days=0)
        for actor in ({"type": "admin"}, {**OWNER, "auth_kind": "api_token"}):
            with self.assertRaises(HTTPException):
                await security.set_retention(payload, db=self.db, u=actor)
        await security.set_retention(payload, db=self.db, u=OWNER)
        row = self.db.get(SecuritySettings, 1)
        self.assertEqual((row.backup_retention_days, row.ip_allowlist_enabled, row.rate_limit_per_minute,
                          row.allowed_cidrs), (0, True, 73, '["192.0.2.0/24"]'))
        await security.put(security.SettingsIn(rate_limit_per_minute=90), request=None, db=self.db, u=OWNER)
        self.assertEqual(self.db.get(SecuritySettings, 1).backup_retention_days, 0)
