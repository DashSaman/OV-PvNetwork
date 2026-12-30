from collections import OrderedDict
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from backend import security_middleware as guard
from backend.operations import worker_state


def attempt(root):
    os.environ["PVNETWORK_WORKER_DIR"] = root
    def record():
        with (Path(root) / "runs").open("a") as out:
            out.write("ok\n")
    ran = worker_state.run_once("fixture", 300, record, 1000)
    return ran, worker_state.shared_limited("login", "demo", 3, 1000)


class WorkerTests(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "Linux worker locks")
    def test_two_workers_one_slot_and_one_quota(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, PVNETWORK_WORKER_DIR=root):
            with ProcessPoolExecutor(2, mp_context=get_context("spawn")) as workers:
                outcomes = list(workers.map(attempt, [root] * 8))
            self.assertEqual(sum(ran for ran, _ in outcomes), 1)
            self.assertEqual((Path(root) / "runs").read_text(), "ok\n")
            self.assertEqual(sum(limited for _, limited in outcomes), 5)
            self.assertFalse(worker_state.shared_limited("login", "demo", 3, 1061))

    def test_memory_cap_does_not_evict_active_limits(self):
        buckets = OrderedDict()
        with patch.object(guard, "MAX_CLIENTS", 2):
            for key in ("first", "second"):
                self.assertFalse(guard._limited(buckets, key, 1, 100))
            for n in range(500):
                self.assertTrue(guard._limited(buckets, str(n), 1, 101))
            self.assertTrue(guard._limited(buckets, "first", 1, 105))
            self.assertEqual(len(buckets), 2)
            self.assertFalse(guard._limited(buckets, "new", 1, 161))
            self.assertEqual(len(buckets), 1)
