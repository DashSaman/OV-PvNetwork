from collections import deque, namedtuple
import json
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from fastapi import HTTPException
from backend.operations import diagnostics as diag
from backend.routers.operations import diagnostics


class DiagnosticTests(unittest.TestCase):
    def test_postgres_measures_the_state_mount_and_storage_costs_without_reading_tables(self):
        db = Mock()
        db.get_bind.return_value.url.get_backend_name.return_value = "postgresql"
        db.execute.return_value.one.return_value = (90 * 1024**2, 60 * 1024**2, 1024**2)
        with tempfile.TemporaryDirectory() as mount, patch.dict("os.environ", PVNETWORK_STATE_DIR=mount):
            self.assertEqual(diag.volume(db), Path(mount).resolve())
            result = diag.snapshot(db, 3)
        self.assertEqual(result["storage"], "panel")
        self.assertEqual(result["database_bytes"], {"total": 90 * 1024**2, "audit": 60 * 1024**2, "history": 1024**2})
        db.execute.assert_called_once()
        sql = str(db.execute.call_args.args[0]).lower()
        self.assertIn("pg_total_relation_size", sql)
        self.assertNotIn(" from ", sql)

    def test_unavailable_state_mount_falls_back_to_nearest_existing_parent(self):
        db = Mock()
        db.get_bind.return_value.url.get_backend_name.return_value = "postgresql"
        with tempfile.TemporaryDirectory() as mount:
            with patch.dict("os.environ", PVNETWORK_STATE_DIR=str(Path(mount) / "missing" / "data")):
                self.assertEqual(diag.volume(db), Path(mount).resolve())

    def test_sqlite_reports_file_size_without_a_database_scan(self):
        db = Mock()
        with tempfile.TemporaryDirectory() as mount:
            path = Path(mount) / "fixture.db"
            path.write_bytes(b"fixture")
            db.get_bind.return_value.url = SimpleNamespace(get_backend_name=lambda: "sqlite", database=str(path))
            self.assertEqual(diag.snapshot(db, 7)["database_bytes"], {"total": 7})
        db.execute.assert_not_called()
        self.assertEqual(diag.database_sizes(db), {})

    def test_disk_growth_without_early_forecast(self):
        disk = namedtuple("disk", "total used free")
        samples = deque(maxlen=169)
        with patch.object(diag.shutil, "disk_usage", side_effect=[disk(100, 79, 21), disk(100, 80, 20),
                                                                 disk(100, 90, 10), disk(100, 77, 23)]):
            self.assertEqual("ok", diag.disk_report("/", 1, samples)["level"])
            warning = diag.disk_report("/", 3601, samples)
            self.assertEqual("warning", warning["level"])
            self.assertIsNone(warning["days_left"])
            critical = diag.disk_report("/", 86401, samples)
            self.assertEqual("critical", critical["level"])
            self.assertEqual(.9, critical["days_left"])
            self.assertIsNone(diag.disk_report("/", 90001, samples)["days_left"])

    def test_limit_percentile_and_scope(self):
        with patch.object(diag, "_samples", {"api": deque(maxlen=2048)}):
            for _ in range(5000):
                diag.observe("api", time.monotonic(), 503)
            self.assertEqual(2048, len(diag._samples["api"]))
            stats = diag.percentiles([(n, n == 1) for n in range(1, 101)])
            self.assertEqual({"p95_ms": 95, "p99_ms": 99, "errors": 1, "samples": 100}, stats)
            self.assertNotIn("path", json.dumps(stats))
        for actor in ({"type": "admin"}, {"type": "main_admin", "auth_kind": "api_token"}):
            with self.assertRaises(HTTPException):
                diagnostics(None, actor)
