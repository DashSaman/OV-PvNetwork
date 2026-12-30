"""Drive the actual panel API, job journal, native bundle and registration without a network."""
from contextlib import ExitStack
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.auth.auth import get_current_user
from backend.db.models import Base, Node
from backend.node import deploy, deploy_probe, native_deploy, tls
from backend.routers import node
from tests.test_node_archive_api import AsgiClient


class PanelDeploymentTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
        stack.callback(engine.dispose)
        Base.metadata.create_all(engine)
        self.session = sessionmaker(bind=engine)
        stack.enter_context(patch.object(deploy, "JOB_DIR", root))
        stack.enter_context(patch.object(deploy, "_jobs", {}))
        stack.enter_context(patch.object(node, "SessionLocal", self.session))
        stack.enter_context(patch.object(node, "_sync_existing_assignments_to_node", return_value={"attempted": 0}))
        self.control = stack.enter_context(patch.object(native_deploy, "control"))
        self.install = stack.enter_context(patch.object(native_deploy, "install", side_effect=self.remote))
        self.trust = stack.enter_context(patch.object(tls, "save_trust"))
        self.health = stack.enter_context(patch.object(node, "_verify_node_from_panel"))
        self.actor = {"type": "main_admin", "username": "demo"}
        app = FastAPI()
        app.include_router(node.router, prefix="/api")
        app.dependency_overrides[get_current_user] = lambda: self.actor
        self.client = AsgiClient(app)
        self.payload = {"name": "Trial", "address": "node.example.invalid", "ssh_password": "fixture-only",
                        "ssh_fingerprint": "SHA256:" + "A" * 43, "controller_url": "https://panel.example.invalid"}

    def remote(self, *, configuration, fingerprint, source, digest, **kwargs):
        import hashlib
        self.assertEqual(hashlib.sha256(source).hexdigest(), digest)
        self.assertEqual(fingerprint, self.payload["ssh_fingerprint"])
        self.assertEqual("fresh", configuration["mode"])
        self.key = configuration["api_key"]
        self.nonce = configuration["controller_probe_nonce"]
        self.assertTrue(deploy_probe.matches(self.key, self.nonce))
        return {"transaction_id": "trial", "ca_pem": "synthetic-ca"}, fingerprint

    def submit(self):
        # Capture the worker at the router boundary without patching global threads.
        launcher = Mock()
        with patch.object(node, "threading", launcher):
            response = self.client.post("/api/nodes/deploy/", json=self.payload)
        self.assertEqual(200, response.status_code, response.text)
        job_id = response.json()["data"]["job_id"]
        args = launcher.Thread.call_args.kwargs
        with patch("subprocess.Popen"):
            args["target"](*args["args"])
        self.assertEqual("", args["args"][1]["ssh_password"])
        for _ in range(2):
            read = self.client.get("/api/nodes/deploy/" + job_id + "/")
            self.assertNotIn(self.payload["ssh_password"], read.text)
            self.assertNotIn(self.key, read.text)
        self.assertFalse(deploy_probe.matches(self.key, self.nonce))
        return read.json()["data"]

    def test_registration_finalize_and_duplicate(self):
        result = self.submit()
        self.assertEqual("succeeded", result["state"], result.get("error"))
        self.assertEqual("finalize", self.control.call_args.kwargs["action"])
        self.assertEqual("failed", self.submit()["state"])
        self.assertEqual(1, self.install.call_count)
        with self.session() as db:
            self.assertEqual(1, db.query(Node).count())

    def test_failed_panel_check_rolls_back_before_registration(self):
        self.health.side_effect = RuntimeError("fixture health unavailable")
        self.assertEqual("failed", self.submit()["state"])
        self.assertEqual("rollback", self.control.call_args.kwargs["action"])
        with self.session() as db:
            self.assertEqual(0, db.query(Node).count())

    def test_reseller_cannot_schedule_install(self):
        self.actor["type"] = "admin"
        self.assertEqual(403, self.client.post("/api/nodes/deploy/", json=self.payload).status_code)
        self.install.assert_not_called()
