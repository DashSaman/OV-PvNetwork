#!/usr/bin/env python3
"""Offline signed release inventory and signed, encrypted native backup transport."""
import argparse
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import tarfile
import tempfile
import tomllib
from urllib.parse import quote

if __package__:
    from .pvnetwork_lifecycle import fsync_directory, sha256, verify_backup_files, sqlite_restore
else:
    from pvnetwork_lifecycle import fsync_directory, sha256, verify_backup_files, sqlite_restore


def fingerprint(value):
    if not re.fullmatch(r"[a-fA-F0-9]{40}|[a-fA-F0-9]{64}", value):
        raise ValueError("Provide the full independently verified GPG fingerprint")
    return value.upper()


def gpg(*args, expected=None):
    command = ["gpg", "--no-options", "--batch", "--no-auto-key-retrieve", "--no-auto-key-locate",
               "--status-fd", "1", *map(str, args)]
    result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=1800, check=True)
    records = [line.split() for line in result.stdout.decode("utf-8", "replace").splitlines()
               if line.startswith("[GNUPG:] ")]
    if expected:
        signed = [line for line in records if line[1] == "VALIDSIG"]
        bad = {"BADSIG", "ERRSIG", "EXPSIG", "EXPKEYSIG", "REVKEYSIG", "KEYEXPIRED", "SIGEXPIRED"}
        if (len(signed) != 1 or fingerprint(expected) not in (signed[0][2], signed[0][-1])
                or any(line[1] in bad for line in records)):
            raise ValueError("Unexpected or invalid signer")
    return records


def publish(file, output):
    file.chmod(0o600)
    with file.open("rb") as stream:
        os.fsync(stream.fileno())
    os.link(file, output)
    fsync_directory(output.parent)


def backup_files(folder):
    required = {"metadata.json", "RESTORE_TEST_OK", "SHA256SUMS"}
    if any((folder / name).is_symlink() or not (folder / name).is_file() for name in required):
        raise ValueError("Verified native backup required")
    info = verify_backup_files(folder)
    if "runtime.tar.gz" not in info["checksums"]:
        raise ValueError("Incomplete runtime snapshot")
    return info, required | set(info["checksums"])


def seal(folder, output, signer, recipient):
    signer, recipient = fingerprint(signer), fingerprint(recipient)
    if signer == recipient:
        raise ValueError("Use a separate recovery key")
    info, names = backup_files(folder)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        plain, sealed = Path(tmp) / "backup.tar", Path(tmp) / "backup.gpg"
        with tarfile.open(plain, "x") as archive:
            for name in sorted(names):
                archive.add(folder / name, arcname=name, recursive=False)
        if backup_files(folder)[0] != info:
            raise ValueError("Snapshot changed")
        gpg("--local-user", signer, "--recipient", recipient, "--trust-model", "always",
            "--output", sealed, "--sign", "--encrypt", plain)
        publish(sealed, output)


def recover(sealed, output, signer):
    # The recovery host has the recovery secret and only the signing public key.
    # Recovery never invokes a shell or the live database restore command.
    if output.exists() or output.is_symlink():
        raise ValueError("Use a new private destination")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        plain = Path(tmp) / "verified.tar"
        status = gpg("--output", plain, "--decrypt", sealed, expected=signer)
        if not any(r[1] == "DECRYPTION_OKAY" for r in status):
            raise ValueError("Expected encrypted backup")
        extracted = Path(tmp) / "verified"
        extracted.mkdir(mode=0o700)
        with tarfile.open(plain, "r:") as archive:
            for index, member in enumerate(archive):
                if (index >= 32 or not member.isfile() or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,80}", member.name)
                        or member.sparse is not None):
                    raise ValueError("Unexpected backup member")
                with archive.extractfile(member) as source, (extracted / member.name).open("xb") as target:
                    while block := source.read(1024**2):
                        target.write(block)
        info, names = backup_files(extracted)
        if names != {path.name for path in extracted.iterdir()}:
            raise ValueError("Unexpected backup files")
        if info["database_backend"] == "sqlite":
            sqlite_restore(extracted / "database.dump", Path(tmp) / "test.db", info["fingerprint"])
        elif info["database_backend"] != "postgresql":
            raise ValueError("Unknown backup format")
        output.mkdir(mode=0o700)
        for file in extracted.iterdir():
            publish(file, output / file.name)
        fsync_directory(output.parent)
        return {"checksums": True, "sqlite_restore": info["database_backend"] == "sqlite"}


def inventory(root, artifact, arch):
    if arch not in {"amd64", "arm64"}:
        raise ValueError("Unknown target architecture")
    components = {}
    def add(ecosystem, name, version, source):
        purl = f"pkg:{ecosystem}/{quote(name, safe='/')}@{quote(version, safe='')}"
        entry = components.setdefault(purl, {"type": "library", "name": name, "version": version,
                                           "purl": purl, "bom-ref": purl, "properties": []})
        prop = {"name": "pvnetwork:lockfile", "value": source}
        if prop not in entry["properties"]:
            entry["properties"].append(prop)
    for lock in ("uv.lock", "node-agent/uv.lock"):
        for package in tomllib.loads((root / lock).read_text())["package"]:
            if "registry" in package["source"]:
                add("pypi", package["name"], package["version"], lock)
    lock = "frontend/package-lock.json"
    for path, package in json.loads((root / lock).read_text())["packages"].items():
        if path:
            add("npm", package.get("name", path.split("node_modules/")[-1]), package["version"], lock)
    return {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
            "metadata": {"component": {"type": "application", "name": artifact.name,
                                     "version": (root / "VERSION").read_text().strip(),
                                     "hashes": [{"alg": "SHA-256", "content": sha256(artifact)}],
                                     "properties": [{"name": "pvnetwork:target", "value": arch}]}},
            "components": [components[key] for key in sorted(components)]}


def attest(root, artifact, inventory_file, signer, arch):
    signature = Path(str(inventory_file) + ".sig")
    if os.path.lexists(inventory_file) or os.path.lexists(signature):
        raise ValueError("Use new output names")
    with tempfile.TemporaryDirectory(dir=inventory_file.parent) as tmp:
        manifest = Path(tmp) / "inventory.json"
        manifest.write_text(json.dumps(inventory(root, artifact, arch), sort_keys=True) + "\n")
        signed = Path(tmp) / "inventory.sig"
        gpg("--local-user", fingerprint(signer), "--output", signed, "--detach-sign", manifest)
        publish(manifest, inventory_file)
        publish(signed, signature)


def verify_release(artifact, inventory_file, signer, machine=None):
    arch = {"x86_64": "amd64", "aarch64": "arm64"}.get(machine or platform.machine())
    with tempfile.TemporaryDirectory() as tmp:
        # Parse exactly the bytes whose detached signature was checked.
        manifest = Path(tmp) / "inventory.json"
        manifest.write_bytes(inventory_file.read_bytes())
        gpg("--verify", str(inventory_file) + ".sig", manifest, expected=signer)
        document = json.loads(manifest.read_text())
        component = document["metadata"]["component"]
        if (not arch or document["bomFormat"] != "CycloneDX" or not document["components"]
                or component["name"] != artifact.name
                or component["hashes"] != [{"alg": "SHA-256", "content": sha256(artifact)}]
                or component["properties"] != [{"name": "pvnetwork:target", "value": arch}]):
            raise ValueError("Incompatible or altered artifact")
    return {"verified": True, "target": arch, "components": len(document["components"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "recover", "attest", "verify"))
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="Destination or signed inventory for verify")
    parser.add_argument("--signer", required=True, type=fingerprint)
    parser.add_argument("--recipient", type=fingerprint)
    parser.add_argument("--arch", choices=("amd64", "arm64"))
    args = parser.parse_args()
    source = args.input.resolve(strict=True)
    target = args.output.absolute()
    if args.action == "seal" and args.recipient:
        seal(source, target, args.signer, args.recipient)
    elif args.action == "recover":
        print(json.dumps(recover(source, target, args.signer)))
    elif args.action == "attest" and args.arch:
        attest(Path(__file__).resolve().parents[1], source, target, args.signer, args.arch)
    elif args.action == "verify":
        print(json.dumps(verify_release(source, target, args.signer)))
    else:
        parser.error("seal requires --recipient and attest requires --arch")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, KeyError, ValueError, tarfile.TarError, subprocess.SubprocessError):
        raise SystemExit("Artifact operation failed. Verify key fingerprints, file integrity and available space.")
