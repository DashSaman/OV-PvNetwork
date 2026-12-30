#!/usr/bin/env python3
"""Preview history rollup, or build a NEW offline copy retaining daily closing counters."""
from contextlib import closing
import argparse
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import time

if __package__:
    from .pvnetwork_lifecycle import fsync_directory, sha256, sqlite_fingerprint, sqlite_restore
    from .pvnetwork_sqlite_ids import inspect_keys
else:
    from pvnetwork_lifecycle import fsync_directory, sha256, sqlite_fingerprint, sqlite_restore
    from pvnetwork_sqlite_ids import inspect_keys


def rollup(snapshot, days, destination=None, *, now=None):
    if days < 30 or days > 3650 or set(inspect_keys(snapshot).values()) != {"ok"}:
        raise ValueError("Check snapshot schema and retention window")
    cutoff = (int(now if now is not None else time.time()) // 86400 - days) * 86400
    query = """SELECT id, row_number() OVER (
        PARTITION BY user_uuid, CAST(sampled_at / 86400 AS INTEGER)
        ORDER BY sampled_at DESC, id DESC) position
        FROM usage_history WHERE sampled_at>=0 AND sampled_at<?"""
    with closing(sqlite3.connect(snapshot.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA temp_store=FILE")
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='trigger'").fetchone():
            raise ValueError("Custom triggers require manual review")
        if db.execute("SELECT 1 FROM usage_history WHERE sampled_at IS NULL OR sampled_at<0").fetchone():
            raise ValueError("Invalid sample time")
        count, keep = db.execute("SELECT count(*),coalesce(sum(position=1),0) FROM (" + query + ")", (cutoff,)).fetchone()  # nosec B608
    report = {"cutoff_utc": cutoff, "old_rows": count, "daily_closing_rows": keep,
              "rows_to_remove": count - keep, "original_bytes": snapshot.stat().st_size, "staged": False}
    if destination is None:
        return report
    if any(os.path.lexists(str(destination) + suffix) for suffix in ("", "-wal", "-journal", "-shm")):
        raise ValueError("Destination must be new")
    digest = sha256(snapshot)
    before = sqlite_fingerprint(snapshot)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        path = Path(tmp) / "rollup.db"
        sqlite_restore(snapshot, path, before)
        with closing(sqlite3.connect(path)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA temp_store=FILE")
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("CREATE TEMP TABLE removed (id INTEGER PRIMARY KEY)")
            db.execute("INSERT INTO removed SELECT id FROM (" + query + ") WHERE position>1", (cutoff,))  # nosec B608
            while True:
                batch = db.execute("SELECT id FROM removed ORDER BY id LIMIT 2000").fetchall()
                if not batch:
                    break
                with db:
                    db.executemany("DELETE FROM usage_history WHERE id=?", batch)
                    db.executemany("DELETE FROM removed WHERE id=?", batch)
            db.commit()
            db.execute("VACUUM")
        after = sqlite_fingerprint(path)
        old = before.pop("usage_history")
        new = after.pop("usage_history")
        if before != after or old["count"] - new["count"] != count - keep or sha256(snapshot) != digest:
            raise ValueError("History verification failed")
        if rollup(path, days, now=cutoff + days * 86400)["rows_to_remove"]:
            raise ValueError("Daily rollup not complete")
        path.chmod(0o600)
        with path.open("rb") as stream:
            os.fsync(stream.fileno())
        os.link(path, destination)
        fsync_directory(destination.parent)
    return dict(report, staged=True, staged_bytes=destination.stat().st_size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--stage-daily-copy", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(rollup(args.snapshot, args.days, args.stage_daily_copy)))
    except (OSError, sqlite3.Error, ValueError):
        parser.error("Cannot verify the offline input, schema, free space or output")
