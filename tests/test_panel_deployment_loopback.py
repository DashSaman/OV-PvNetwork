"""Panel API through pinned SSH and verified HTTPS. The guest never runs a shell or starts a VPN."""
import asyncio
import base64
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from ipaddress import ip_address
import json
import os
from pathlib import Path
import secrets
import socket
import ssl
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import paramiko
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from fastapi import FastAPI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from tests.test_node_archive_api import AsgiClient
from backend import security_ssh
from backend.auth.auth import get_current_user
from backend.db.models import Base, Node
from backend.node import deploy, deploy_probe, native_deploy, tls, tls_binding
from backend.routers import node


HOST = "127.0.0.1"


class DeploymentCleanupTests(unittest.TestCase):
    def test_worker_start_failure_is_terminal(self):
        data = {"address": HOST, "ssh_password": "synthetic-only"}
        request = Mock(address=HOST, model_dump=Mock(return_value=data))
        with tempfile.TemporaryDirectory() as root, patch.object(deploy, "JOB_DIR", Path(root)), \
                patch.object(deploy, "_jobs", {}), patch.object(node, "threading") as worker:
            worker.Thread.return_value.start.side_effect = RuntimeError("thread unavailable")
            with self.assertRaises(node.HTTPException) as error:
                asyncio.run(node.auto_deploy_node(request, {"type": "main_admin"}))
            self.assertEqual(error.exception.status_code, 503)
            self.assertEqual(data["ssh_password"], "")
            self.assertFalse(deploy._jobs)
            self.assertEqual([json.loads(f.read_text())["state"] for f in Path(root).glob("*.json")], ["failed"])

    def test_unknown_commit_result_never_triggers_blind_remote_rollback(self):
        result = SimpleNamespace(address=HOST, api_port=9090, api_key="fixture-key", fingerprint="fixture",
                                 protocol="udp", ovpn_port=1197, transaction_id="a" * 24)
        db = Mock()
        db.query.return_value.filter.return_value.first.return_value = None
        db.commit.side_effect = RuntimeError("lost database connection")
        lock = threading.Lock()
        data = node.AutoNodeDeployRequest(name="Trial", address=HOST, ssh_password="synthetic-only",
                                          controller_url="https://controller.example.invalid").model_dump()
        with tempfile.TemporaryDirectory() as root, patch.object(deploy, "JOB_DIR", Path(root)), \
                patch.object(deploy, "_jobs", {}), patch.object(node, "host_deploy_lock", return_value=lock), \
                patch.object(node, "SessionLocal", side_effect=[db, RuntimeError("unavailable")]), \
                patch.object(node, "deploy_node", return_value=result), patch.object(node, "_verify_node_from_panel"), \
                patch.object(native_deploy, "control") as control:
            job = deploy.new_deploy_job(HOST)
            node._run_deploy_job(job, data)
            db.commit.assert_called_once()
            control.assert_not_called()
            self.assertFalse(lock.locked())
            self.assertEqual(job.state, "failed")
            record = (Path(root) / (job.id + ".json")).read_text()
            self.assertIn("registration could not be confirmed", record)
            self.assertNotIn(result.api_key, record)

    def test_worker_failures_do_not_keep_credentials_or_host_lock(self):
        for failure in ("busy", "open", "rollback", "close"):
            with self.subTest(failure=failure), ExitStack() as stack:
                root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
                stack.enter_context(patch.object(deploy, "JOB_DIR", root))
                stack.enter_context(patch.object(deploy, "_jobs", {}))
                lock = threading.Lock()
                stack.enter_context(patch.object(node, "host_deploy_lock", return_value=lock))
                db = Mock()
                session = stack.enter_context(patch.object(node, "SessionLocal", return_value=db))
                db.query.return_value.filter.return_value.first.return_value = object()
                if failure == "busy":
                    lock.acquire()
                elif failure == "open":
                    session.side_effect = RuntimeError("session unavailable")
                else:
                    getattr(db, failure).side_effect = RuntimeError("cleanup failed")
                job = deploy.new_deploy_job(HOST)
                secret_keys = ("ssh_password", "ssh_private_key", "ssh_key_passphrase")
                data = {"address": HOST, "name": "Trial", **{k: "synthetic-only" for k in secret_keys}}
                node._run_deploy_job(job, data)
                self.assertEqual(lock.locked(), failure == "busy")
                self.assertEqual(job.state, "failed")
                self.assertTrue(all(data[k] == "" for k in secret_keys))
                self.assertNotIn("synthetic-only", (root / (job.id + ".json")).read_text())

    def test_failed_ssh_setup_closes_client_and_channel(self):
        with patch.object(native_deploy.paramiko, "SSHClient") as factory, patch.object(native_deploy, "configure_ssh_client"):
            client = factory.return_value
            client.connect.side_effect = OSError("test connection failed")
            with self.assertRaises(OSError):
                native_deploy.connect(HOST, 22, "fixture")
            client.close.assert_called_once()
        for step in ("exec_command", "sendall", "shutdown_write"):
            with self.subTest(step=step):
                client = Mock()
                channel = client.get_transport.return_value.open_session.return_value
                getattr(channel, step).side_effect = OSError("test channel interrupted")
                with self.assertRaises(OSError):
                    native_deploy.execute(client, "unused", b"fixture", Mock(), 1)
                channel.close.assert_called_once()


def endpoint_certificate(root):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "loopback.invalid")])
    now = datetime.now(timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - timedelta(minutes=5))
            .not_valid_after(now + timedelta(hours=1))
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip_address(HOST))]), critical=False)
            .sign(key, hashes.SHA256()))
    pem = cert.public_bytes(serialization.Encoding.PEM)
    chain = root / "test-chain"
    chain.write_bytes(pem + key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                             serialization.NoEncryption()))
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain(chain)
    return server, pem.decode()


class Guest(paramiko.ServerInterface):
    """Fixed test protocol. Authenticate only an ephemeral local account and never execute input."""
    def __init__(self, secret, pem):
        self.secret, self.pem = secret, pem
        self.transaction = secrets.token_hex(12)
        self.actions = []
        self.ready = threading.Event()
        self.errors = []
        self.authenticated = 0

    def get_allowed_auths(self, username):
        return "password"

    def check_auth_password(self, username, password):
        if username == "fixture" and secrets.compare_digest(password, self.secret):
            self.authenticated += 1
            return paramiko.AUTH_SUCCESSFUL
        return paramiko.AUTH_FAILED

    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED if kind == "session" else paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

    def check_channel_exec_request(self, channel, command):
        if self.secret.encode() in command or not command.startswith(b"sudo -n "):
            return False
        self.ready.set()
        return True

    def serve(self, listener, host_key):
        try:
            for _ in range(2):
                self.ready.clear()
                sock, _ = listener.accept()
                with paramiko.Transport(sock) as transport:
                    transport.add_server_key(host_key)
                    transport.start_server(server=self)
                    channel = transport.accept(8)
                    if channel is None or not self.ready.wait(8):
                        raise RuntimeError("no loopback session")
                    channel.settimeout(8)
                    with channel.makefile("rb") as stream:
                        message = json.loads(stream.read(24 * 1024**2))
                    source = base64.b64decode(message["source"], validate=True)
                    if hashlib.sha256(source).hexdigest() != message["sha256"] or source != self.bundle:
                        raise ValueError("unexpected source archive")
                    action = message.get("action", "install")
                    self.actions.append(action)
                    result = {"transaction_id": self.transaction}
                    if action == "install":
                        cfg = message["configuration"]
                        self.api_key, self.nonce = cfg["api_key"], cfg["controller_probe_nonce"]
                        if cfg["mode"] != "fresh" or not deploy_probe.matches(self.api_key, self.nonce):
                            raise ValueError("invalid controller proof")
                        channel.sendall(b"PVNETWORK_STAGE|80|node_ready|temporary guest\n")
                        result.update(state="ready", ca_pem=self.pem)
                    else:
                        if message["transaction_id"] != self.transaction:
                            raise ValueError("transaction mismatch")
                        result["state"] = {"finalize": "finalized", "rollback": "rolled_back"}[action]
                    channel.sendall(b"PVNETWORK_RESULT|" + json.dumps(result).encode() + b"\n")
                    channel.send_exit_status(0)
                    channel.shutdown_write()
                    channel.close()
        except Exception as error:
            self.errors.append(type(error).__name__)


@unittest.skipUnless(os.name == "posix", "private POSIX trust storage")
class PanelLoopbackTests(unittest.TestCase):
    def exercise(self, healthy, *, wrong_certificate=False):
        with ExitStack() as stack:
            root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
            engine = create_engine("sqlite:///" + str(root / "test.db"))
            stack.callback(engine.dispose)
            Base.metadata.create_all(engine)
            session = sessionmaker(bind=engine)
            stack.enter_context(patch.object(tls_binding, "database", return_value=engine))
            stack.enter_context(patch.object(tls, "ROOT", root / "trust"))
            stack.enter_context(patch.object(security_ssh, "KNOWN_HOSTS_PATH", root / "known_hosts"))
            stack.enter_context(patch.object(deploy, "JOB_DIR", root / "jobs"))
            stack.enter_context(patch.object(deploy, "_jobs", {}))
            stack.enter_context(patch.object(node, "SessionLocal", session))
            stack.enter_context(patch.object(node, "_sync_existing_assignments_to_node", return_value={"attempted": 0}))
            stack.enter_context(patch.dict(os.environ, NO_PROXY=HOST, no_proxy=HOST))
            context, pem = endpoint_certificate(root)
            if wrong_certificate:
                # The certificate offered by the HTTPS endpoint differs from the SSH receipt.
                context, _ = endpoint_certificate(root)
            host_key = paramiko.RSAKey.generate(2048)
            guest = Guest(secrets.token_urlsafe(24), pem)
            guest.bundle = deploy.build_native_node_bundle()[0]
            listener = stack.enter_context(socket.socket())
            listener.bind((HOST, 0))
            listener.listen(2)
            listener.settimeout(12)
            checks = []

            class Status(BaseHTTPRequestHandler):
                def log_message(self, *args):
                    pass

                def do_GET(self):
                    body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                    valid = (self.path == "/sync/status" and self.headers.get("key") == guest.api_key
                             and self.headers.get("api-key") == guest.api_key and body["set_new_setting"] is False)
                    checks.append(valid)
                    self.send_response(200 if valid and (healthy or wrong_certificate) else 503)
                    self.end_headers()
                    self.wfile.write(b'{"success": true}')

            server = stack.enter_context(HTTPServer((HOST, 0), Status))
            server.socket = context.wrap_socket(server.socket, server_side=True)
            https = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": .05}, daemon=True)
            ssh = threading.Thread(target=guest.serve, args=(listener, host_key), daemon=True)
            https.start()
            stack.callback(https.join, 2)
            stack.callback(server.shutdown)
            ssh.start()
            app = FastAPI()
            app.include_router(node.router, prefix="/api")
            app.dependency_overrides[get_current_user] = lambda: {"username": "demo", "type": "main_admin"}
            client = AsgiClient(app)
            payload = {"name": "Trial", "address": HOST, "ssh_port": listener.getsockname()[1],
                       "node_port": server.server_port, "ssh_password": guest.secret, "ssh_username": "fixture",
                       "ssh_fingerprint": security_ssh.sha256_fingerprint(host_key),
                       "controller_url": "https://panel.example.invalid"}
            launcher = Mock()
            with patch.object(node, "threading", launcher):
                submitted = client.post("/api/nodes/deploy/", json=payload)
            self.assertEqual(submitted.status_code, 200)
            job_id = submitted.json()["data"]["job_id"]
            launch = launcher.Thread.call_args.kwargs
            with patch("subprocess.Popen"):
                launch["target"](*launch["args"])
            self.assertEqual(launch["args"][1]["ssh_password"], "")
            journal = client.get("/api/nodes/deploy/" + job_id + "/")
            self.assertNotIn(guest.secret, journal.text)
            self.assertNotIn("pvn_tls_v1_", journal.text)
            ssh.join(12)
            self.assertFalse(ssh.is_alive())
            self.assertEqual(guest.errors, [])
            self.assertEqual(guest.actions, ["install", "finalize" if healthy else "rollback"])
            self.assertEqual(guest.authenticated, 2)
            self.assertEqual(checks, [] if wrong_certificate else [True])
            self.assertFalse(deploy_probe.matches(guest.api_key, guest.nonce))
            self.assertEqual(journal.json()["data"]["state"], "succeeded" if healthy else "failed")
            with session() as db:
                self.assertEqual(db.query(Node).count(), int(healthy))

    def test_pinned_ssh_install_and_https_registration(self):
        self.exercise(True)

    def test_pinned_ssh_rollback_after_https_failure(self):
        self.exercise(False)

    def test_untrusted_https_endpoint_receives_no_key_and_triggers_rollback(self):
        self.exercise(False, wrong_certificate=True)
