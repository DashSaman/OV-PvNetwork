"""One panel host. Coordinate scheduled jobs and optional shared rolling limits."""
from contextlib import closing
from array import array
import hashlib
import os
from pathlib import Path
import sqlite3
import time

MAX_CLIENTS = 8192


def private_dir():
    root = Path(os.environ.get("PVNETWORK_WORKER_DIR", "/run/pvnetwork-panel-workers"))
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.is_symlink() or root.stat().st_mode & 0o077:
        raise OSError("Private worker directory required")
    return root


def run_once(job, period, function, now=None):
    """Keep the lock until completion. A failed operation can be retried."""
    import fcntl
    slot = int((time.time() if now is None else now) // period)
    descriptor = os.open(private_dir() / job, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "r+") as marker:
        try:
            fcntl.flock(marker, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        if marker.read(32) == str(slot):
            return False
        function()
        marker.seek(0)
        marker.write(str(slot))
        marker.truncate()
        marker.flush()
        return True


def shared_limited(area, key, limit, now):
    """Exact 60-second counts across local workers, backed by a private tmpfs database."""
    identity = hashlib.sha256(key.encode()).digest()
    with closing(sqlite3.connect(private_dir() / "limits.sqlite", timeout=1)) as db, db:
        db.execute("PRAGMA synchronous=OFF")
        db.execute("PRAGMA max_page_count=16384")
        db.execute("CREATE TABLE IF NOT EXISTS limits (area TEXT, client BLOB, last REAL, hits BLOB, "
                   "PRIMARY KEY(area,client)) WITHOUT ROWID")
        db.execute("CREATE INDEX IF NOT EXISTS recent ON limits(last)")
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM limits WHERE last < ?", (now - 60,))
        row = db.execute("SELECT hits FROM limits WHERE area=? AND client=?", (area, identity)).fetchone()
        if row is None and db.execute("SELECT COUNT(*) FROM limits WHERE area=?", (area,)).fetchone()[0] >= MAX_CLIENTS:
            return True
        hits = array("d", row[0] if row else b"")
        if hits and hits[0] < now - 60:
            hits = array("d", (item for item in hits if item >= now - 60))
        if len(hits) >= limit:
            return True
        hits.append(now)
        db.execute("INSERT OR REPLACE INTO limits VALUES(?,?,?,?)", (area, identity, now, hits.tobytes()))
        return False
