from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import pvnetwork_artifacts as artifacts
from scripts.pvnetwork_lifecycle import sha256, sqlite_fingerprint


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
        (source / "SHA256SUMS").touch()
        bundle = self.root / "encrypted.gpg"
        manifest = self.root / "inventory.json"
        with patch.dict(os.environ, GNUPGHOME=str(self.sender)):
            artifacts.seal(source, bundle, self.signer, self.recipient)
            artifacts.attest(Path(__file__).resolve().parents[1], bundle, manifest, self.signer, "amd64")
            self.assertNotIn(b"synthetic recovery", bundle.read_bytes())
            with self.assertRaises(subprocess.CalledProcessError):
                artifacts.recover(bundle, target, self.signer)
        with patch.dict(os.environ, GNUPGHOME=str(self.receiver)):
            with self.assertRaises(ValueError):
                artifacts.recover(bundle, target, self.recipient)
            self.assertFalse(target.exists())
            self.assertTrue(artifacts.recover(bundle, target, self.signer)["sqlite_restore"])
            self.assertEqual(sqlite_fingerprint(target / "database.dump"), metadata["fingerprint"])
            verified = artifacts.verify_release(bundle, manifest, self.signer, "x86_64")
            self.assertGreater(verified["components"], 100)
            with self.assertRaises(ValueError):
                artifacts.verify_release(bundle, manifest, self.signer, "aarch64")
            bundle.write_bytes(bundle.read_bytes() + b"alteration")
            with self.assertRaises(ValueError):
                artifacts.verify_release(bundle, manifest, self.signer, "x86_64")
            manifest.write_text("{}")
            with self.assertRaises(subprocess.CalledProcessError):
                artifacts.verify_release(bundle, manifest, self.signer, "x86_64")
