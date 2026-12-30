#!/usr/bin/env python3
"""Check or rewrap three protected field types on an OFFLINE SQLite copy only."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile

from cryptography.fernet import Fernet, InvalidToken, MultiFernet

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.pvnetwork_lifecycle import fsync_directory, sha256, sqlite_fingerprint, sqlite_restore
from scripts.pvnetwork_sqlite_ids import inspect_keys

FIELDS = (
    ("monitoring_settings", "telegram_token_encrypted"),
    ("principal_security", "totp_secret_encrypted"),
    ("router_openvpn_credentials", "password_ciphertext"),
)


def rotate(snapshot, old, destination=None, replacement=None):
    if set(inspect_keys(snapshot).values()) != {"ok"}:
        raise ValueError("Check the offline database layout")
    if (destination is None) != (replacement is None):
        raise ValueError("Both replacement and destination are required")
    if replacement is not None:
        try:
            replacement.decrypt(old.encrypt(b"rotation-check"))
        except InvalidToken:
            pass
        else:
            raise ValueError("Replacement must be independent")
    if destination is not None and any(os.path.lexists(str(destination) + suffix)
                                       for suffix in ("", "-wal", "-shm", "-journal")):
        raise ValueError("Use a new private destination")
    before = sha256(snapshot)
    expected = sqlite_fingerprint(snapshot)
    counts = {}
    with tempfile.TemporaryDirectory(dir=destination.parent if destination else None) as tmp:
        path = Path(tmp) / "copy.db"
        sqlite_restore(snapshot, path, expected)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA secure_delete=ON")
            if db.execute("SELECT 1 FROM sqlite_master WHERE type IN ('view','trigger')").fetchone():
                raise ValueError("Review custom views or triggers first")
            for table, field in FIELDS:
                count = 0
                # Fixed application identifiers. Never use catalog data to construct DML.
                sql = f'SELECT rowid,"{field}" FROM "{table}" WHERE "{field}" IS NOT NULL ORDER BY rowid'  # nosec B608
                for identity, value in db.execute(sql):
                    clear = old.decrypt(value.encode())
                    if replacement is not None:
                        wrapped = MultiFernet([replacement, old]).rotate(value.encode())
                        if replacement.decrypt(wrapped) != clear:
                            raise ValueError("Field could not be verified")
                        db.execute(f'UPDATE "{table}" SET "{field}"=? WHERE rowid=?',  # nosec B608
                                   (wrapped.decode("ascii"), identity))
                    count += 1
                counts[table] = count
            if destination is not None:
                db.commit()
                db.execute("VACUUM")
        if destination is not None:
            actual = sqlite_fingerprint(path)
            for table, field in FIELDS:
                if actual[table]["count"] != expected[table]["count"]:
                    raise ValueError("Row count changed")
                del actual[table], expected[table]
            if actual != expected or before != sha256(snapshot):
                raise ValueError("Unrelated state changed")
            with closing(sqlite3.connect(path)) as db:
                db.execute("PRAGMA trusted_schema=OFF")
                for table, field in FIELDS:
                    for value, in db.execute(f'SELECT "{field}" FROM "{table}" WHERE "{field}" IS NOT NULL'):  # nosec B608
                        replacement.decrypt(value.encode())
            path.chmod(0o600)
            with path.open("rb") as stream:
                os.fsync(stream.fileno())
            os.link(path, destination)
            fsync_directory(destination.parent)
    return {"staged": destination is not None, "verified_fields": counts}


def rehearse_postgres_fields(environment_file):
    """Rewrap and roll back inside the recovery tool's disposable cluster only."""
    import psycopg
    from psycopg import sql
    from dotenv import dotenv_values
    from backend.monitoring_crypto import field_cipher

    fields = dotenv_values(environment_file, interpolate=False)
    if not fields.get("JWT_SECRET_KEY") or ("PVNETWORK_FIELD_KEY" in fields and not fields["PVNETWORK_FIELD_KEY"]):
        raise ValueError("Missing or invalid field configuration")
    old = field_cipher(fields["JWT_SECRET_KEY"], fields.get("PVNETWORK_FIELD_KEY"))
    replacement = Fernet(Fernet.generate_key())
    cipher = MultiFernet([replacement, old])
    counts = {}
    with psycopg.connect() as db:
        if db.execute("SELECT inet_server_addr() IS NULL AND current_database() = 'pvn_recovery' "
                      "AND current_user = 'pvn_rehearsal'").fetchone() != (True,):
            raise ValueError("Expected the disposable recovery database")
        db.execute("SET LOCAL statement_timeout = '30s'")
        db.execute("SET LOCAL search_path = pg_catalog, public")
        if db.execute("SELECT 1 FROM pg_trigger WHERE NOT tgisinternal LIMIT 1").fetchone():
            raise ValueError("Review custom triggers first")
        for table, field in FIELDS:
            relation, column = sql.Identifier("public", table), sql.Identifier(field)
            # The physical row locator is valid within this isolated transaction,
            # including tables whose primary key consists of several columns.
            read = sql.SQL("SELECT ctid, {} FROM {} WHERE {} IS NOT NULL").format(column, relation, column)
            write = sql.SQL("UPDATE {} SET {} = %s WHERE ctid = %s RETURNING {}").format(relation, column, column)
            counts[table] = 0
            with db.cursor(name="protected_rows") as rows:
                rows.itersize = 128
                rows.execute(read)
                for locator, value in rows:
                    original = value.encode("ascii")
                    wrapped = cipher.rotate(original).decode("ascii")
                    result = db.execute(write, (wrapped, locator)).fetchone()
                    if not result or replacement.decrypt(result[0].encode("ascii")) != old.decrypt(original):
                        raise ValueError("Field verification failed")
                    counts[table] += 1
        db.rollback()
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--new-key-file", type=Path)
    args = parser.parse_args()
    from backend.monitoring_crypto import _f
    replacement = None
    if args.new_key_file:
        key = args.new_key_file
        if key.is_symlink() or not key.is_file() or key.stat().st_mode & 0o077 or key.stat().st_size > 128:
            raise ValueError("Use a private Fernet key file")
        replacement = Fernet(key.read_bytes().strip())
    print(json.dumps(rotate(args.snapshot, _f(), args.stage, replacement)))


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, sqlite3.Error, InvalidToken, ValueError, TypeError):
        raise SystemExit("Private rotation check failed. Verify the key, schema, snapshot and destination.")
