from collections import deque, namedtuple
import json
import time
import unittest
from unittest.mock import patch

from fastapi import HTTPException
from backend.operations import diagnostics as diag
from backend.routers.operations import diagnostics


class DiagnosticTests(unittest.TestCase):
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
