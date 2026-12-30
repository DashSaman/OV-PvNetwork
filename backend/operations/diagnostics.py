"""Aggregate-only diagnostics. Never record URLs, names, credentials or node IDs."""
from collections import deque
import math
import os
from pathlib import Path
import shutil
import threading
import time

import psutil
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

_samples = {"api": deque(maxlen=2048), "node": deque(maxlen=2048)}
_disk_samples = deque(maxlen=169)
_guard = threading.Lock()


def observe(area, start, status):
    duration = max(0, round((time.monotonic() - start) * 1000))
    with _guard:
        _samples[area].append((duration, int(status >= 400)))


def percentiles(samples):
    ordered = sorted(duration for duration, _ in samples)
    def quantile(p):
        return ordered[math.ceil(p * len(ordered)) - 1] if ordered else None
    return {"samples": len(ordered), "errors": sum(errors for _, errors in samples),
            "p95_ms": quantile(.95), "p99_ms": quantile(.99)}


def volume(db):
    url = db.get_bind().url
    if url.get_backend_name() == "sqlite" and url.database not in (None, "", ":memory:"):
        return Path(url.database).resolve().parent
    directory = Path(os.getenv("PVNETWORK_STATE_DIR") or "/var/lib/pvnetwork-panel").resolve()
    while not directory.is_dir() and directory != directory.parent:
        directory = directory.parent
    return directory


def database_sizes(db):
    """Only invoked on explicit diagnostics. No row scans or identifiers in the response."""
    url = db.get_bind().url
    try:
        if url.get_backend_name() == "postgresql":
            sizes = db.execute(text("""
                SELECT pg_database_size(current_database()),
                       pg_total_relation_size(to_regclass('audit_logs')),
                       pg_total_relation_size(to_regclass('usage_history'))
            """)).one()
            return {key: int(value) for key, value in zip(("total", "audit", "history"), sizes)
                    if value is not None}
        if url.get_backend_name() == "sqlite" and url.database not in (None, "", ":memory:"):
            return {"total": Path(url.database).stat().st_size}
    except (OSError, SQLAlchemyError):
        return {}
    return {}


def disk_report(path, now, samples):
    disk = shutil.disk_usage(path)
    used = round(100 * disk.used / max(1, disk.used + disk.free), 1)
    with _guard:
        if not samples or now - samples[-1][0] >= 3600:
            samples.append((now, disk.free))
        first, free = samples[0]
    elapsed = now - first
    growth = round((free - disk.free) * 86400 / elapsed) if elapsed >= 86400 else None
    return {"used_percent": used, "free_bytes": disk.free,
            "level": "critical" if used >= 90 else "warning" if used >= 80 else "ok",
            "bytes_per_day": growth, "days_left": round(disk.free / growth, 1) if growth and growth > 0 else None}


def sample_volume(db):
    return disk_report(volume(db), time.time(), _disk_samples)


def snapshot(db, accounts):
    with _guard:
        samples = {key: tuple(rows) for key, rows in _samples.items()}
    report = {key: percentiles(rows) for key, rows in samples.items()}
    report["memory_bytes"] = psutil.Process().memory_info().rss
    report["disk"] = sample_volume(db)
    report["database_bytes"] = database_sizes(db)
    report["history_rows_per_day"] = accounts * 48
    report["storage"] = "database" if db.get_bind().url.get_backend_name() == "sqlite" else "panel"
    return report
