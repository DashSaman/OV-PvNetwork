import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from backend.node import deploy
from backend.operations.job_status import recent_jobs
from backend.routers import backups


class OperationTests(unittest.TestCase):
    def test_read_only_peer_and_private_details(self):
        with tempfile.TemporaryDirectory() as root, patch.object(deploy, "JOB_DIR", Path(root)), \
                patch.object(backups, "JOB_ROOT", Path(root) / "restores"), patch.object(deploy, "_jobs", {}):
            job = deploy.new_deploy_job("demo.invalid")
            job.state = "running"
            deploy.update_job(job, 80, "preflight", "private diagnostic")
            self.assertNotIn("worker_pid", job.public())
            path = Path(root) / (job.id + ".json")
            before = path.read_bytes()
            deploy._jobs.clear()
            self.assertEqual("running", deploy.get_deploy_job(job.id)["state"])
            with patch.object(deploy, "_worker_alive", return_value=False):
                self.assertEqual("interrupted", deploy.get_deploy_job(job.id)["stage"])
            self.assertEqual(before, path.read_bytes())
            backups._write_status(backups.JOB_ROOT / ("a" * 24), {"state": "running", "step": "restoring",
                                  "message": "private name", "progress": 20})
            jobs = recent_jobs()
            self.assertEqual(2, len(jobs))
            for forbidden in ("private", "demo.invalid", "worker_pid", job.id):
                self.assertNotIn(forbidden, json.dumps(jobs))
