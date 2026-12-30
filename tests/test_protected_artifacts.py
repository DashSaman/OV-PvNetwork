from contextlib import closing
import io
import json
import os
from pathlib import Path
import secrets
import shutil
import sqlite3
import stat
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from scripts import pvnetwork_artifacts as artifacts
from scripts.pvnetwork_lifecycle import postgres_fingerprint, sha256, sqlite_fingerprint


def write_sums(folder, metadata):
    (folder / "SHA256SUMS").write_text("".join(f"{digest}  {name}\n" for name, digest in metadata["checksums"].items()))


class BackupReadinessTests(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.root = Path(private.name)
        for name in ("env", "database.dump", "runtime.tar.gz", "source.tar.gz"):
            (self.root / name).write_bytes(name.encode())
        sums = {p.name: sha256(p) for p in self.root.iterdir()}
        document = {"format": "pvnetwork-native-backup-v2", "database_backend": "sqlite",
                    "checksums": sums, "fingerprint": {"fixture": {"count": 1}}}
        (self.root / "metadata.json").write_text(json.dumps(document))
        (self.root / "RESTORE_TEST_OK").touch()
        self.lines = [f"{value}  {name}\n" for name, value in sums.items()]
        self.manifest = self.root / "SHA256SUMS"
        self.manifest.write_text("".join(self.lines))

    def test_failed_after_rehearsal_is_not_exportable(self):
        artifacts.backup_files(self.root)
        (self.root / "FAILED.json").write_text('{"state":"FAILED"}')
        with self.assertRaises(ValueError):
            artifacts.backup_files(self.root)

    def test_complete_checksum_list_must_match_metadata(self):
        for lines in ([], self.lines[:-1], self.lines + self.lines[:1],
                      [("0" * 64) + self.lines[0][64:], *self.lines[1:]]):
            with self.subTest(count=len(lines)):
                self.manifest.write_text("".join(lines))
                with self.assertRaises(ValueError):
                    artifacts.backup_files(self.root)


@unittest.skipUnless(shutil.which("gpg") and shutil.which("gpgconf") and os.name == "posix", "offline GPG rehearsal")
class ArtifactTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.sender = self.root / "sender"
        self.receiver = self.root / "receiver"
        for home in (self.sender, self.receiver):
            home.mkdir(mode=0o700)
            self.addCleanup(subprocess.run, ["gpgconf", "--homedir", str(home), "--kill", "gpg-agent"],
                            capture_output=True, timeout=10)
        self.signer = self.key(self.sender, "sign", "ed25519")
        self.recipient = self.key(self.receiver, "encr", "rsa2048")
        for a, b in ((self.sender, self.receiver), (self.receiver, self.sender)):
            self.command(b, "--import", data=self.command(a, "--export"))

    def command(self, home, *args, data=b""):
        return subprocess.run(["gpg", "--homedir", str(home), "--batch", "--no-options", *args],
                              input=data, capture_output=True, check=True, timeout=45).stdout

    def key(self, home, usage, algorithm):
        self.command(home, "--pinentry-mode", "loopback", "--passphrase", "", "--quick-generate-key",
                     "Temporary fixture <qa@example.invalid>", algorithm, usage, "1d")
        return next(line.split(":")[9] for line in self.command(home, "--with-colons", "--list-keys")
                    .decode().splitlines() if line.startswith("fpr:"))

    @unittest.skipUnless(all(shutil.which(x) for x in ("initdb", "pg_ctl", "psql", "pg_restore", "pg_dump"))
                         and getattr(os, "geteuid", lambda: 0)() != 0, "isolated, unprivileged PostgreSQL tools")
    def test_signed_postgres_restore_checks_rows_before_publishing(self):
        for legacy in (False, True):
            with self.subTest(legacy=legacy):
                self.exercise_postgres_fields(legacy)

    def exercise_postgres_fields(self, legacy):
        from backend.monitoring_crypto import field_cipher
        from cryptography.fernet import Fernet
        from sqlalchemy import create_engine, text
        from scripts.pvnetwork_field_rotation import FIELDS
        secret = secrets.token_urlsafe(48)
        key = None if legacy else Fernet.generate_key().decode()
        token = field_cipher(secret, key).encrypt(b"synthetic-only").decode()
        trial = self.root / ("legacy" if legacy else "independent")
        trial.mkdir(mode=0o700)
        source, target = trial / "backup", trial / "recovered"
        source.mkdir(mode=0o700)
        with artifacts.rehearsal_cluster() as (url, environment):
            engine = create_engine(url)
            try:
                with engine.begin() as conn:
                    self.assertIsNone(conn.scalar(text("SELECT inet_server_addr()")))
                    self.assertFalse(conn.scalar(text("SELECT rolsuper FROM pg_roles WHERE rolname=current_user")))
                    conn.execute(text("CREATE TABLE fixture AS SELECT i, repeat('x', 240) AS payload "
                                      "FROM generate_series(1,10000) AS i"))
                    for table, field in FIELDS:
                        conn.execute(text(f'CREATE TABLE "{table}" (id INT PRIMARY KEY, "{field}" TEXT)'))
                        conn.execute(text(f'INSERT INTO "{table}" VALUES (1, :token), (2, NULL)'), {"token": token})
                expected = postgres_fingerprint(url)
                subprocess.run(["pg_dump", "--no-owner", "--no-acl", "-Fc", "-f", source / "database.dump"],
                               env=environment, check=True, capture_output=True, timeout=30)
            finally:
                engine.dispose()
        self.assertEqual(expected["fixture"]["count"], 10000)
        from dotenv import set_key
        set_key(source / "env", "JWT_SECRET_KEY", secret)
        if key is not None:
            set_key(source / "env", "PVNETWORK_FIELD_KEY", key)
        for name in ("source.tar.gz", "runtime.tar.gz"):
            (source / name).write_bytes(b"synthetic recovery data")
        metadata = {"checksums": {p.name: sha256(p) for p in source.iterdir()},
                    "database_backend": "postgresql", "format": "pvnetwork-native-backup-v2", "fingerprint": expected}
        (source / "RESTORE_TEST_OK").touch()
        write_sums(source, metadata)
        for valid in (False, True):
            bundle = trial / f"backup-{valid}.gpg"
            metadata["fingerprint"]["fixture"]["count"] = 10000 if valid else 9999
            (source / "metadata.json").write_text(json.dumps(metadata))
            with patch.dict(os.environ, GNUPGHOME=str(self.sender)):
                artifacts.seal(source, bundle, self.signer, self.recipient)
            with patch.dict(os.environ, GNUPGHOME=str(self.receiver), PGHOST="invalid.example.invalid",
                            PGDATABASE="must_not_be_used", PGSERVICE="must_not_be_used", PGHOSTADDR="192.0.2.1"):
                if valid:
                    result = artifacts.recover(bundle, target, self.signer, rehearse_postgres=True, rehearse_fields=True)
                    self.assertTrue(result["postgres_restore"])
                    self.assertEqual(result["field_rollback"], {table: 1 for table, _ in FIELDS})
                    self.assertEqual(sha256(target / "database.dump"), metadata["checksums"]["database.dump"])
                else:
                    with self.assertRaisesRegex(ValueError, "fingerprint"):
                        artifacts.recover(bundle, target, self.signer, rehearse_postgres=True)
                    self.assertFalse(target.exists())
        set_key(source / "env", "PVNETWORK_FIELD_KEY", Fernet.generate_key().decode())
        metadata["checksums"]["env"] = sha256(source / "env")
        write_sums(source, metadata)
        (source / "metadata.json").write_text(json.dumps(metadata))
        invalid = trial / "wrong-key.gpg"
        with patch.dict(os.environ, GNUPGHOME=str(self.sender)):
            artifacts.seal(source, invalid, self.signer, self.recipient)
        refused = trial / "refused"
        with patch.dict(os.environ, GNUPGHOME=str(self.receiver)):
            with self.assertRaisesRegex(ValueError, "field"):
                artifacts.recover(invalid, refused, self.signer, rehearse_postgres=True, rehearse_fields=True)
            self.assertFalse(refused.exists())

    def release(self, *, change_lock=False):
        project = Path(__file__).resolve().parents[1]
        version = (project / "VERSION").read_text().strip()
        artifact = self.root / ("pvnetwork-panel-v" + version + ".tar.gz")
        with tarfile.open(artifact, "w:gz") as tar:
            metadata = json.dumps({"version": version})
            contents = {"VERSION": version, "node-agent/VERSION": version, "manifest.json": metadata,
                        "frontend/package.json": metadata, "main.py": "# synthetic",
                        "install-local.sh": 'printf ok > "$MARKER"'}
            for name in ("uv.lock", "node-agent/uv.lock", "frontend/package-lock.json"):
                contents[name] = (project / name).read_text(encoding="utf-8")
            if change_lock:
                contents["node-agent/uv.lock"] += "\n# changed after build\n"
            for name, value in contents.items():
                item = tarfile.TarInfo("release/" + name)
                item.size = len(value.encode())
                tar.addfile(item, io.BytesIO(value.encode()))
        return artifact

    def test_interrupted_publication_can_retry_without_overwriting_other_files(self):
        project = Path(__file__).resolve().parents[1]
        artifact = self.release()
        manifest = self.root / "signed.json"
        signature = self.root / "signed.json.sig"
        link = os.link
        for competing in (False, True):
            def interrupted(source, dest):
                if manifest.exists() or signature.exists():
                    if competing:
                        dest.write_bytes(b"other publisher")
                    raise OSError("interrupted publication")
                link(source, dest)

            with patch.dict(os.environ, GNUPGHOME=str(self.sender)), patch.object(os, "link", interrupted):
                with self.assertRaises(OSError):
                    artifacts.attest(project, artifact, manifest, self.signer, "amd64")
            self.assertFalse(signature.exists())
            if competing:
                self.assertEqual(manifest.read_bytes(), b"other publisher")
                manifest.unlink()
            self.assertFalse(manifest.exists())
        with patch.dict(os.environ, GNUPGHOME=str(self.sender)):
            artifacts.attest(project, artifact, manifest, self.signer, "amd64")
        with patch.dict(os.environ, GNUPGHOME=str(self.receiver)):
            self.assertEqual(artifacts.verify_release(artifact, manifest, self.signer, "x86_64")["target"], "amd64")

    def test_signed_release_requires_matching_lockfiles_and_architecture(self):
        project = Path(__file__).resolve().parents[1]
        artifact = self.release(change_lock=True)
        with patch.dict(os.environ, GNUPGHOME=str(self.sender)):
            with self.assertRaisesRegex(ValueError, "lockfile"):
                artifacts.attest(project, artifact, self.root / "wrong", self.signer, "arm64")
            self.assertFalse((self.root / "wrong.sig").exists())
            artifact = self.release()
            manifests = {}
            for arch in ("amd64", "arm64"):
                manifests[arch] = self.root / (arch + ".cdx.json")
                artifacts.attest(project, artifact, manifests[arch], self.signer, arch)
        with patch.dict(os.environ, GNUPGHOME=str(self.receiver)):
            for arch, machine in (("amd64", "x86_64"), ("arm64", "aarch64")):
                verified = artifacts.verify_release(artifact, manifests[arch], self.signer, machine)
                self.assertEqual(verified["target"], arch)
                self.assertGreater(verified["components"], 100)
            with self.assertRaises(ValueError):
                artifacts.verify_release(artifact, manifests["arm64"], self.signer, "x86_64")

    @unittest.skipUnless(shutil.which("gpgv") and shutil.which("bash"), "Linux bootstrap tools")
    def test_signed_installer_refuses_a_mismatched_pin_before_extraction(self):
        import platform
        project = Path(__file__).resolve().parents[1]
        version = (project / "VERSION").read_text().strip()
        artifact = self.release()
        pin = self.root / "trusted.gpg"
        pin.write_bytes(self.command(self.sender, "--export", self.signer))
        arch = {"x86_64": "amd64", "aarch64": "arm64"}.get(platform.machine())
        if not arch:
            self.skipTest("No test inventory for this architecture")
        with patch.dict(os.environ, GNUPGHOME=str(self.sender)):
            artifacts.attest(project, artifact, self.root / "manifest", self.signer, arch)
        marker = self.root / "invoked"
        (self.root / "checksum").write_text(sha256(artifact) + "  " + artifact.name + "\n")
        curl = self.root / "curl"
        curl.write_text("""#!/usr/bin/env python3
from pathlib import Path
import shutil, os, sys
url = next(arg for arg in sys.argv if arg.startswith("https://"))
root = Path(__file__).resolve().parent
name = "checksum" if url.endswith(".sha256") else "manifest.sig" if url.endswith(".sig") else "manifest" if url.endswith(".json") else os.environ["ASSET_NAME"]
shutil.copyfile(root / name, sys.argv[sys.argv.index("-o") + 1])
""")
        curl.chmod(0o700)
        args = ["bash", str(project / "install.sh")]
        if os.geteuid() != 0:
            if not shutil.which("unshare") or subprocess.run(["unshare", "-Ur", "true"], capture_output=True).returncode:
                self.skipTest("Unprivileged user namespaces unavailable")
            args = ["unshare", "-Ur", "--", *args]
        for signer, success in ((self.recipient, False), (self.signer, True)):
            env = dict(os.environ, PVNETWORK_SIGNING_KEYRING=str(pin), PVNETWORK_SIGNER_FINGERPRINT=signer,
                       ASSET_NAME=artifact.name, MARKER=str(marker), PVNETWORK_REF="v" + version,
                       PATH=str(self.root) + os.pathsep + os.environ["PATH"], GNUPGHOME=str(self.receiver))
            result = subprocess.run(args, env=env, capture_output=True, timeout=30)
            self.assertEqual(result.returncode == 0, success, result.stderr)
            self.assertEqual(marker.exists(), success)

    def test_isolated_recovery_and_signed_inventory(self):
        source, target = self.root / "backup", self.root / "recovered"
        source.mkdir(mode=0o700)
        with closing(sqlite3.connect(source / "database.dump")) as db, db:
            db.execute("CREATE TABLE fixture(id INTEGER PRIMARY KEY)")
            db.execute("INSERT INTO fixture VALUES(15)")
        for name in ("source.tar.gz", "runtime.tar.gz", "env"):
            (source / name).write_bytes(b"synthetic recovery data")
        metadata = {"checksums": {p.name: sha256(p) for p in source.iterdir()},
                    "database_backend": "sqlite", "format": "pvnetwork-native-backup-v2",
                    "fingerprint": sqlite_fingerprint(source / "database.dump")}
        (source / "metadata.json").write_text(json.dumps(metadata))
        (source / "RESTORE_TEST_OK").touch()
        write_sums(source, metadata)
        bundle = self.root / "encrypted.gpg"
        release = self.release()
        manifest = self.root / "inventory.json"
        with patch.dict(os.environ, GNUPGHOME=str(self.sender)):
            artifacts.seal(source, bundle, self.signer, self.recipient)
            artifacts.attest(Path(__file__).resolve().parents[1], release, manifest, self.signer, "amd64")
            self.assertNotIn(b"synthetic recovery", bundle.read_bytes())
            with self.assertRaises(subprocess.CalledProcessError):
                artifacts.recover(bundle, target, self.signer)
        with patch.dict(os.environ, GNUPGHOME=str(self.receiver)):
            with self.assertRaises(ValueError):
                artifacts.recover(bundle, target, self.recipient)
            self.assertFalse(target.exists())
            truncated = self.root / "interrupted.gpg"
            truncated.write_bytes(bundle.read_bytes()[:bundle.stat().st_size // 2])
            with self.assertRaises(subprocess.CalledProcessError):
                artifacts.recover(truncated, target, self.signer)
            self.assertFalse(target.exists())
            original_fsync = os.fsync
            saved = 0

            def interrupted(fd):
                nonlocal saved
                if stat.S_ISREG(os.fstat(fd).st_mode):
                    saved += 1
                    if saved == 2:
                        raise OSError("interrupted during recovery")
                return original_fsync(fd)

            before = set(self.root.iterdir())
            with patch.object(os, "fsync", side_effect=interrupted):
                with self.assertRaisesRegex(OSError, "interrupted during recovery"):
                    artifacts.recover(bundle, target, self.signer)
            self.assertEqual(saved, 2)
            self.assertEqual(set(self.root.iterdir()), before)
            publish_recovery = artifacts.publish_recovery

            def concurrent(staged, output):
                output.mkdir(mode=0o700)
                publish_recovery(staged, output)

            with patch.object(artifacts, "publish_recovery", side_effect=concurrent):
                with self.assertRaises(FileExistsError):
                    artifacts.recover(bundle, target, self.signer)
            self.assertEqual(list(target.iterdir()), [])
            target.rmdir()
            self.assertTrue(artifacts.recover(bundle, target, self.signer)["sqlite_restore"])
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o700)
            self.assertTrue(all(stat.S_IMODE(p.stat().st_mode) == 0o600 for p in target.iterdir()))
            with self.assertRaisesRegex(ValueError, "new private destination"):
                artifacts.recover(bundle, target, self.signer)
            self.assertEqual(sqlite_fingerprint(target / "database.dump"), metadata["fingerprint"])
            verified = artifacts.verify_release(release, manifest, self.signer, "x86_64")
            self.assertGreater(verified["components"], 100)
            with self.assertRaises(ValueError):
                artifacts.verify_release(release, manifest, self.signer, "aarch64")
            release.write_bytes(release.read_bytes() + b"alteration")
            with self.assertRaises(ValueError):
                artifacts.verify_release(release, manifest, self.signer, "x86_64")
            manifest.write_text("{}")
            with self.assertRaises(subprocess.CalledProcessError):
                artifacts.verify_release(release, manifest, self.signer, "x86_64")
