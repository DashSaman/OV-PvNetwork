#!/usr/bin/env python3
"""Offline signed release inventory and signed, encrypted native backup transport."""
import argparse
from contextlib import contextmanager
import ctypes
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from urllib.parse import quote

if __package__:
    from .pvnetwork_lifecycle import extract_release, fsync_directory, sha256, verify_backup_files, sqlite_restore
else:
    from pvnetwork_lifecycle import extract_release, fsync_directory, sha256, verify_backup_files, sqlite_restore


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


def publish_recovery(staged, output):
    """Make the complete, durable directory visible without replacing a concurrent recovery."""
    rename = getattr(ctypes.CDLL(None, use_errno=True), "renameat2", None)
    if rename is None:
        raise RuntimeError("Atomic recovery requires Linux renameat2 with RENAME_NOREPLACE")
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    for file in staged.iterdir():
        file.chmod(0o600)
        with file.open("rb") as stream:
            os.fsync(stream.fileno())
    fsync_directory(staged)
    at_fdcwd, noreplace = -100, 1
    if rename(at_fdcwd, os.fsencode(staged), at_fdcwd, os.fsencode(output), noreplace) != 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), output)
    fsync_directory(output.parent)


MEMBER_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,80}")


def backup_files(folder):
    required = {"metadata.json", "RESTORE_TEST_OK", "SHA256SUMS"}
    if os.path.lexists(folder / "FAILED.json"):
        raise ValueError("Snapshot marked as failed")
    if any((folder / name).is_symlink() or not (folder / name).is_file() for name in required):
        raise ValueError("Verified native backup required")
    try:
        info = verify_backup_files(folder)
    except (AttributeError, TypeError) as error:
        raise ValueError("Invalid native backup metadata") from error
    sums = info["checksums"]
    if ("runtime.tar.gz" not in sums or info.get("database_backend") not in ("sqlite", "postgresql")
            or not isinstance(info.get("fingerprint"), dict) or not info["fingerprint"]):
        raise ValueError("Incomplete runtime snapshot")
    if (len(sums) + len(required) > 32 or required.intersection(sums)
            or any(not MEMBER_NAME.fullmatch(name) for name in sums)):
        raise ValueError("Unexpected backup member")
    expected = sorted(f"{digest}  {name}\n".encode("ascii") for name, digest in sums.items())
    with (folder / "SHA256SUMS").open("rb") as stream:
        lines = stream.read(8193)
    if len(lines) > 8192 or sorted(lines.splitlines(keepends=True)) != expected:
        raise ValueError("Checksum list does not match native backup metadata")
    return info, required | set(sums)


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
        if os.path.lexists(folder / "FAILED.json"):
            raise ValueError("Snapshot marked as failed")
        publish(sealed, output)


@contextmanager
def rehearsal_cluster():
    """Run an unprivileged restore in a fresh local cluster with no TCP listeners."""
    from sqlalchemy.engine import URL

    if os.name != "posix" or os.geteuid() == 0:
        raise ValueError("Run the rehearsal as an unprivileged account on an isolated recovery host")
    if not all(shutil.which(x) for x in ("initdb", "pg_ctl", "psql", "pg_restore")):
        raise ValueError("Add the PostgreSQL server and client tools to PATH")
    with tempfile.TemporaryDirectory(prefix="pvn-pg-") as home:
        root = Path(home)
        if len(os.fsencode(home)) > 80 or not re.fullmatch(r"/[A-Za-z0-9_./-]+", home):
            raise ValueError("Use a short, private temporary directory")
        # Discard ambient service, database, password, host and connection options.
        env = {k: os.environ[k] for k in ("PATH", "LANG", "LC_ALL", "TMPDIR", "LD_LIBRARY_PATH", "PYTHONHOME")
               if k in os.environ}
        env.update(HOME=home, PGHOST=home, PGPORT="5432", PGUSER="pvn_rehearsal", PGDATABASE="pvn_recovery",
                   PGCONNECT_TIMEOUT="5", PGPASSFILE=os.devnull)
        data = root / "data"

        def execute(*args, timeout=60):
            subprocess.run(args, check=True, env=env, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)

        execute("initdb", "-D", data, "-U", "pvn_admin", "--auth-local=trust", "--auth-host=reject",
                "--encoding=UTF8", "--locale=C")
        control = ["pg_ctl", "-D", data, "-w", "-t", "45"]
        try:
            execute(*control, "-l", root / "postgres.log", "-o",
                    f"-c listen_addresses= -k {home} -p 5432 -c unix_socket_permissions=0700", "start")
            for statement in ("CREATE ROLE pvn_rehearsal LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE",
                              "CREATE DATABASE pvn_recovery OWNER pvn_rehearsal"):
                execute("psql", "-X", "-U", "pvn_admin", "-d", "postgres", "-v", "ON_ERROR_STOP=1",
                        "-c", statement)
            url = URL.create("postgresql+psycopg", username=env["PGUSER"], database=env["PGDATABASE"],
                             host=home, port=5432)
            yield url, env
        finally:
            if (data / "postmaster.pid").exists():
                execute(*control, "-m", "fast", "stop")


def verify_postgres_copy(dump, expected, *, rehearse_fields=False):
    with rehearsal_cluster() as (_, env):
        subprocess.run(["pg_restore", "--exit-on-error", "--no-owner", "--no-acl", "--no-tablespaces",
                        "--no-subscriptions", "--no-publications", "-d", env["PGDATABASE"], dump],
                       env=env, check=True, timeout=1800, stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # libpq also reads PGSERVICE and PGHOSTADDR for Python connections. Use
        # the same private environment as pg_restore without changing the caller.
        check = ("from pvnetwork_lifecycle import postgres_fingerprint; "
                 "from sqlalchemy.engine import URL; import json, os; "
                 "url = URL.create('postgresql+psycopg', username=os.environ['PGUSER'], host=os.environ['PGHOST'], "
                 "port=int(os.environ['PGPORT']), database=os.environ['PGDATABASE']); "
                 "print(json.dumps(postgres_fingerprint(url)))")
        result = subprocess.run([sys.executable, "-c", check], cwd=Path(__file__).resolve().parent,
                                env=env, check=True, timeout=1800, stdin=subprocess.DEVNULL, capture_output=True)
        if not expected or json.loads(result.stdout) != expected:
            raise ValueError("Restored database fingerprint mismatch")
        if rehearse_fields:
            # Do not import panel configuration, interpolate .env or pass keys in argv.
            exercise = ("from scripts.pvnetwork_field_rotation import rehearse_postgres_fields; "
                        "import json, sys; print(json.dumps(rehearse_postgres_fields(sys.argv[1])))")
            run = subprocess.run([sys.executable, "-c", exercise, dump.with_name("env").absolute()],
                                 cwd=Path(__file__).resolve().parents[1], env=env, timeout=1800,
                                 stdin=subprocess.DEVNULL, capture_output=True)
            if run.returncode:
                raise ValueError("Protected field rehearsal failed")
            after = subprocess.run([sys.executable, "-c", check], cwd=Path(__file__).resolve().parent,
                                   env=env, check=True, timeout=1800, stdin=subprocess.DEVNULL, capture_output=True)
            if json.loads(after.stdout) != expected:
                raise ValueError("Protected field rollback mismatch")
            return json.loads(run.stdout)


def recover(sealed, output, signer, *, rehearse_postgres=False, rehearse_fields=False):
    # The recovery host has the recovery secret and only the signing public key.
    # Recovery never invokes a shell or the live database restore command.
    if rehearse_fields and not rehearse_postgres:
        raise ValueError("Field rehearsal requires a PostgreSQL restore")
    counts = None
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
                if (index >= 32 or not member.isfile() or not MEMBER_NAME.fullmatch(member.name)
                        or member.sparse is not None):
                    raise ValueError("Unexpected backup member")
                with archive.extractfile(member) as source, (extracted / member.name).open("xb") as target:
                    while block := source.read(1024**2):
                        target.write(block)
        info, names = backup_files(extracted)
        if names != {path.name for path in extracted.iterdir()}:
            raise ValueError("Unexpected backup files")
        if rehearse_postgres and info["database_backend"] != "postgresql":
            raise ValueError("Expected a PostgreSQL backup")
        if info["database_backend"] == "sqlite":
            sqlite_restore(extracted / "database.dump", Path(tmp) / "test.db", info["fingerprint"])
        elif rehearse_postgres:
            counts = verify_postgres_copy(extracted / "database.dump", info["fingerprint"],
                                          rehearse_fields=rehearse_fields)
        elif info["database_backend"] != "postgresql":
            raise ValueError("Unknown backup format")
        publish_recovery(extracted, output)
        report = {"checksums": True, "sqlite_restore": info["database_backend"] == "sqlite",
                  "postgres_restore": rehearse_postgres}
        if counts is not None:
            report["field_rollback"] = counts
        return report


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
    version = (root / "VERSION").read_text().strip()
    if not re.fullmatch(r"1\.0\.\d+", version) or artifact.name != f"pvnetwork-panel-v{version}.tar.gz":
        raise ValueError("Use the release archive matching the checkout version")
    if artifact.is_symlink() or not artifact.is_file() or artifact.stat().st_size > 128 * 1024**2:
        raise ValueError("Expected a regular release file within the download limit")
    with tempfile.TemporaryDirectory(dir=inventory_file.parent) as tmp:
        # Sign a snapshot of the exact archive inspected. A nearby checkout alone
        # is not evidence that these dependencies were packaged.
        snapshot = Path(tmp) / artifact.name
        shutil.copyfile(artifact, snapshot)
        packaged = Path(tmp) / "packaged"
        extract_release(snapshot, packaged, version)
        for lock in ("uv.lock", "node-agent/uv.lock", "frontend/package-lock.json"):
            if not (packaged / lock).is_file() or sha256(packaged / lock) != sha256(root / lock):
                raise ValueError("Packaged lockfile does not match the reviewed checkout")
        manifest = Path(tmp) / "inventory.json"
        manifest.write_text(json.dumps(inventory(packaged, snapshot, arch), sort_keys=True) + "\n")
        signed = Path(tmp) / "inventory.sig"
        gpg("--local-user", fingerprint(signer), "--output", signed, "--detach-sign", manifest)
        if sha256(artifact) != sha256(snapshot):
            raise ValueError("Release changed during signing")
        # Publish the inventory last so a reader can always find its signature.
        try:
            publish(signed, signature)
            publish(manifest, inventory_file)
        except BaseException:
            # A directory sync may have failed after linking. Keep competing files.
            for source, dest in ((manifest, inventory_file), (signed, signature)):
                try:
                    if os.path.samestat(source.stat(), dest.lstat()):
                        dest.unlink()
                except FileNotFoundError:
                    pass
            fsync_directory(inventory_file.parent)
            raise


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
                or not re.fullmatch(r"1\.0\.\d+", component["version"])
                or artifact.name != f"pvnetwork-panel-v{component['version']}.tar.gz"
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
    parser.add_argument("--rehearse-postgres", action="store_true",
                        help="Restore into a temporary local cluster and check every table before writing output")
    parser.add_argument("--rehearse-fields", action="store_true",
                        help="Also test field key replacement and rollback inside the temporary PostgreSQL cluster")
    args = parser.parse_args()
    if args.rehearse_fields and not args.rehearse_postgres:
        parser.error("--rehearse-fields requires --rehearse-postgres")
    if args.rehearse_postgres and args.action != "recover":
        parser.error("--rehearse-postgres is only valid for recover")
    source = args.input.resolve(strict=True)
    target = args.output.absolute()
    if args.action == "seal" and args.recipient:
        seal(source, target, args.signer, args.recipient)
    elif args.action == "recover":
        print(json.dumps(recover(source, target, args.signer, rehearse_postgres=args.rehearse_postgres,
                                 rehearse_fields=args.rehearse_fields)))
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
