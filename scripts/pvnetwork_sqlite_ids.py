#!/usr/bin/env python3
"""Check an offline native SQLite snapshot. --stage publishes a NEW copy only."""
from __future__ import annotations

import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

TABLES = (
    "reseller_credit_transactions", "domain_activity", "audit_logs",
    "principal_security", "two_factor_recovery_codes", "api_tokens", "usage_history",
)


def inspect_keys(path: Path) -> dict[str, str]:
    if path.is_symlink() or not path.is_file():
        raise ValueError("Provide a regular, offline SQLite snapshot")
    path = path.resolve(strict=True)
    if any(path.with_name(path.name + suffix).is_symlink()
           or path.with_name(path.name + suffix).exists()
           for suffix in ("-wal", "-journal", "-shm")):
        raise ValueError("The snapshot has database sidecars. Use a completed offline backup")
    if sqlite3.sqlite_version_info < (3, 37, 0):
        raise ValueError("SQLite 3.37 or newer is required for table_list")
    with path.open("rb") as stream:
        if stream.read(16) != b"SQLite format 3\x00":
            raise ValueError("Expected a SQLite database file")
    result = {}
    uri = path.as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True, timeout=1)) as db:
        db.execute("PRAGMA query_only = ON")
        db.execute("PRAGMA trusted_schema = OFF")
        tables = {r[1]: (r[2], r[4]) for r in db.execute("PRAGMA main.table_list") if r[0] == "main"}
        for table in TABLES:
            if tables.get(table) != ("table", 0):
                result[table] = "missing_or_not_a_rowid_table"
                continue
            keys = [(r[1], r[2].strip().upper(), r[5]) for r in db.execute(
                "SELECT * FROM pragma_table_info(?, 'main')", (table,)
            ) if r[5]]
            # INTEGER PRIMARY KEY DESC has a separate primary index and is not a rowid alias.
            separate_pk = any(r[3] == "pk" for r in db.execute(
                "SELECT * FROM pragma_index_list(?, 'main')", (table,)
            ))
            if keys == [("id", "INTEGER", 1)] and not separate_pk:
                result[table] = "ok"
            elif keys == [("id", "BIGINT", 1)]:
                result[table] = "legacy_bigint"
            else:
                result[table] = "unexpected_primary_key"
    return result


def _sql(sql):
    return re.sub(r"\s+", " ", sql.strip())


def stage_copy(snapshot: Path, destination: Path):
    # Only the offline staging command requires the panel's pinned Python environment.
    from sqlalchemy.dialects import sqlite
    from sqlalchemy.schema import CreateIndex, CreateTable
    from backend.db.models import Base
    from scripts.pvnetwork_lifecycle import fsync_directory, sha256, sqlite_fingerprint, sqlite_restore

    keys = inspect_keys(snapshot)
    if set(keys.values()) - {"ok", "legacy_bigint"}:
        raise ValueError("Unrecognized database layout")
    if destination.exists() or destination.is_symlink() or any(
        os.path.lexists(str(destination) + suffix) for suffix in ("-wal", "-shm", "-journal")
    ):
        raise ValueError("A new destination without sidecars is required")
    before = sha256(snapshot)
    expected = sqlite_fingerprint(snapshot)
    dialect = sqlite.dialect()
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        path = Path(tmp) / "staging.db"
        sqlite_restore(snapshot, path, expected)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA foreign_keys=OFF")
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM sqlite_master WHERE type IN ('trigger','view')").fetchone():
                raise ValueError("Custom triggers or views require manual review")
            for name in TABLES:
                if keys[name] == "ok":
                    continue
                table = Base.metadata.tables[name]
                ddl = str(CreateTable(table).compile(dialect=dialect)).strip()
                indexes = {idx.name: str(CreateIndex(idx).compile(dialect=dialect)) for idx in table.indexes}
                actual = {key: _sql(sql) for key, sql in db.execute(
                    "SELECT name,sql FROM sqlite_master WHERE tbl_name=? AND sql IS NOT NULL", (name,)
                )}
                legacy = re.sub(r"\bid INTEGER NOT NULL\b", "id BIGINT NOT NULL", _sql(ddl), count=1)
                if actual != {name: legacy, **{key: _sql(sql) for key, sql in indexes.items()}}:
                    raise ValueError("Custom columns, constraints or indexes require manual review")
                # All identifiers and SQL below come from the seven fixed application models.
                replacement = ddl.replace("CREATE TABLE " + name + " ", "CREATE TABLE pvn_rekey ", 1)
                if replacement == ddl:
                    raise ValueError("Unrecognized table declaration")
                db.execute(replacement)
                db.execute('INSERT INTO pvn_rekey SELECT * FROM "' + name + '"')  # nosec B608
                db.execute('DROP TABLE "' + name + '"')
                db.execute('ALTER TABLE pvn_rekey RENAME TO "' + name + '"')
                for sql in indexes.values():
                    db.execute(sql)
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Foreign key validation failed")
        if set(inspect_keys(path).values()) != {"ok"} or sqlite_fingerprint(path) != expected:
            raise ValueError("Staged copy failed row or primary key verification")
        # Actually restore the original into a second disposable file before publication.
        restored = Path(tmp) / "rollback.db"
        sqlite_restore(snapshot, restored, expected)
        if inspect_keys(restored) != keys or sha256(snapshot) != before:
            raise ValueError("Rollback rehearsal failed or input changed")
        path.chmod(0o600)
        with path.open("rb") as f:
            os.fsync(f.fileno())
        os.link(path, destination)
        fsync_directory(destination.parent)
    return inspect_keys(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--stage", type=Path, help="Create a separate verified copy and rehearse rollback")
    args = parser.parse_args()
    try:
        results = stage_copy(args.snapshot, args.stage) if args.stage else inspect_keys(args.snapshot)
    except (OSError, sqlite3.Error, ValueError):
        print(json.dumps({"result": "not_checked", "reason": "Check the offline snapshot, schema and destination"}))
        return 2
    valid = set(results.values()) == {"ok"}
    print(json.dumps({"result": "keys_match" if valid else "review_required", "tables": results}))
    return 0 if valid else 1


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    raise SystemExit(main())
