"""Same-origin browser sessions. Bearer integrations use the existing independent path."""
from contextlib import closing, contextmanager
import hashlib
import os
from pathlib import Path
import secrets
import sqlite3
import time
from urllib.parse import urlsplit

from fastapi import HTTPException

from backend.config import config

COOKIE = "__Host-pvn-session"
HEADER = "X-PVNetwork-Browser"


def check_origin(request):
    if request.url.scheme != "https" or request.headers.get(HEADER) != "1":
        raise HTTPException(403, "Use HTTPS and the panel browser client")
    site = request.headers.get("sec-fetch-site")
    origin = request.headers.get("origin")
    if site is not None and site != "same-origin":
        raise HTTPException(403, "Same-origin requests only")
    if origin:
        try:
            parsed = urlsplit(origin)
            valid = (parsed.scheme == "https" and parsed.hostname == request.url.hostname
                     and (site == "same-origin" or parsed.netloc == request.url.netloc))
        except ValueError:
            valid = False
        if not valid:
            raise HTTPException(403, "Invalid origin")
    elif not site:
        raise HTTPException(403, "Missing browser origin")


@contextmanager
def database():
    directory = Path(os.getenv("PVNETWORK_STATE_DIR", "/var/lib/pvnetwork-panel")) / "browser-sessions"
    try:
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        if (directory.is_symlink() or directory.stat().st_mode & 0o077
                or directory.stat().st_uid != os.geteuid()):
            raise OSError("private session directory required")
        path = directory / "sessions.sqlite"
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise OSError("unsafe session file")
        with closing(sqlite3.connect(path, timeout=2)) as db, db:
            if path.stat().st_mode & 0o077:
                path.chmod(0o600)
            db.row_factory = sqlite3.Row
            db.execute("""CREATE TABLE IF NOT EXISTS sessions (
                digest TEXT PRIMARY KEY, ref TEXT UNIQUE, username TEXT, role TEXT, generation TEXT,
                device TEXT, started INTEGER, last_used INTEGER, expires INTEGER)""")
            yield db
    except (OSError, sqlite3.Error) as exc:
        raise HTTPException(503, "Browser session storage is unavailable") from exc


def _digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def _owner(actor):
    generation = config.MAIN_ADMIN_AUTH_GENERATION if actor["type"] == "main_admin" else ""
    return actor["username"], actor["type"], generation


def create(request, response, actor):
    check_origin(request)
    raw = secrets.token_urlsafe(32)
    now = int(time.time())
    lifetime = int(config.JWT_ACCESS_TOKEN_EXPIRES)
    ua = request.headers.get("user-agent", "").lower()
    device = next((name for pattern, name in (("edg/", "Edge"), ("firefox/", "Firefox"), ("chrome/", "Chrome"),
                                            ("safari/", "Safari")) if pattern in ua), "Browser")
    with database() as db:
        db.execute("DELETE FROM sessions WHERE expires <= ?", (now,))
        if request.cookies.get(COOKIE):
            db.execute("DELETE FROM sessions WHERE digest=?", (_digest(request.cookies[COOKIE]),))
        db.execute("INSERT INTO sessions VALUES (?,?,?,?,?,?,?,?,?)",
                   (_digest(raw), secrets.token_hex(12), *_owner(actor), device, now, now, now + lifetime))
    response.set_cookie(COOKIE, raw, max_age=lifetime, path="/", secure=True, httponly=True, samesite="strict")
    return {"type": actor["type"], "expires": now + lifetime, "browser_session": True}


def current(request):
    raw = request.cookies.get(COOKIE)
    if not raw:
        raise HTTPException(401, "Session required")
    check_origin(request)
    now = int(time.time())
    with database() as db:
        row = db.execute("SELECT * FROM sessions WHERE digest=? AND expires>?", (_digest(raw), now)).fetchone()
        if row is None:
            raise HTTPException(401, "Session expired")
        if row["last_used"] < now - 60:
            db.execute("UPDATE sessions SET last_used=? WHERE digest=? AND last_used<?", (now, row["digest"], now - 60))
    return {"sub": row["username"], "type": row["role"], "gen": row["generation"], "session_ref": row["ref"]}


def listing(actor):
    with database() as db:
        rows = db.execute("""SELECT ref,device,started,last_used,expires FROM sessions
            WHERE username=? AND role=? AND generation=? AND expires>? ORDER BY last_used DESC""",
                          (*_owner(actor), int(time.time())))
        return [dict(row, current=row["ref"] == actor.get("session_ref")) for row in rows]


def revoke(actor, ref):
    with database() as db:
        db.execute("DELETE FROM sessions WHERE username=? AND role=? AND generation=? AND ref=?", (*_owner(actor), ref))
