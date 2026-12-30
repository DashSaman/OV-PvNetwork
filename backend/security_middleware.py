import ipaddress
import json
import os
import time
from collections import OrderedDict, deque
import asyncio
import sqlite3

from backend.operations.worker_state import MAX_CLIENTS, shared_limited

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from backend.config import config
from backend.db.engine import SessionLocal
from backend.db.models import SecuritySettings

_hits = OrderedDict()
_login_hits = OrderedDict()
_cache = {"at": 0, "v": None}
LOGIN_RATE_LIMIT_PER_MINUTE = max(3, int(config.LOGIN_RATE_LIMIT_PER_MINUTE))
EXEMPT_PREFIXES = (
    "/api/integrations/mirza/",
    "/api/nodes/public-health/",
)


def invalidate_settings_cache():
    _cache.update(at=0, v=None)


def cfg():
    now = time.time()
    if _cache["v"] and now - _cache["at"] < 10:
        return _cache["v"]
    db = SessionLocal()
    try:
        row = db.query(SecuritySettings).filter(SecuritySettings.id == 1).first()
        value = {
            "rate": bool(row.rate_limit_enabled) if row else True,
            "limit": int(row.rate_limit_per_minute if row else 120),
            "allow": bool(row and row.ip_allowlist_enabled),
            "cidrs": json.loads(row.allowed_cidrs if row else "[]"),
        }
    finally:
        db.close()
    _cache.update(at=now, v=value)
    return value


def client_ip(request) -> str:
    peer = request.client.host if request.client else ""
    forwarded = request.headers.get("x-forwarded-for", "")
    # The panel binds to loopback in Production. Nginx appends remote_addr to
    # X-Forwarded-For, so the LAST element cannot be replaced by a client-
    # supplied leading value. Direct non-loopback requests ignore XFF.
    candidate = peer
    if peer in {"127.0.0.1", "::1"} and forwarded:
        candidate = forwarded.split(",")[-1].strip()
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return peer or "unknown"


def _limited(bucket_map, key: str, limit: int, now: float) -> bool:
    # Ordered by last accepted hit. Refuse new clients at saturation without
    # evicting any active login window or rebuilding the full key list.
    while bucket_map:
        oldest = next(iter(bucket_map.values()))
        if oldest and oldest[-1] >= now - 60:
            break
        bucket_map.popitem(last=False)
    if key not in bucket_map and len(bucket_map) >= MAX_CLIENTS:
        return True
    bucket = bucket_map.setdefault(key, deque())
    while bucket and bucket[0] < now - 60:
        bucket.popleft()
    if len(bucket) >= limit:
        return True
    bucket.append(now)
    bucket_map.move_to_end(key)
    return False


async def limited(bucket_map, key, limit, now):
    if os.getenv("PVNETWORK_SHARED_LIMITS") != "1":
        return _limited(bucket_map, key, limit, now)
    try:
        area = "login" if bucket_map is _login_hits else "api"
        return await asyncio.to_thread(shared_limited, area, key, limit, now)
    except (OSError, sqlite3.Error):
        return True


BASE_CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob: https:; font-src 'self' data:; "
    "connect-src 'self' https: wss:; object-src 'none'; base-uri 'self'; "
    "frame-ancestors 'none'; form-action 'self'"
)

def subscription_csp(nonce):
    return BASE_CSP.replace("script-src 'self'", f"script-src 'nonce-{nonce}'; script-src-attr 'none'")


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        headers = response.headers
        headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        headers.setdefault("X-Content-Type-Options", "nosniff")
        headers.setdefault("X-Frame-Options", "DENY")
        headers.setdefault("Referrer-Policy", "no-referrer")
        headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        path = request.url.path
        sub_prefix = f"/{os.getenv('SUBSCRIPTION_PATH', 'sub').strip('/')}"
        subscription = path == sub_prefix or path.startswith(f"{sub_prefix}/")
        if subscription or path == "/api" or path.startswith("/api/"):
            headers.setdefault("Cache-Control", "no-store")
        headers.setdefault("Content-Security-Policy", BASE_CSP)
        return response


class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if not request.url.path.startswith("/api"):
            return await call_next(request)
        if request.method in {"OPTIONS", "HEAD"} or request.url.path.startswith(EXEMPT_PREFIXES):
            return await call_next(request)

        ip = client_ip(request)
        now = time.time()
        if request.url.path == "/api/login" and await limited(
            _login_hits, ip, LOGIN_RATE_LIMIT_PER_MINUTE, now
        ):
            return JSONResponse(
                {"detail": "Too many login attempts"},
                429,
                headers={"Retry-After": "60"},
            )

        conf = cfg()
        if conf["allow"] and request.url.path != "/api/login":
            try:
                allowed = any(
                    ipaddress.ip_address(ip) in ipaddress.ip_network(cidr, strict=False)
                    for cidr in conf["cidrs"]
                )
            except Exception:
                allowed = False
            if not allowed:
                return JSONResponse({"detail": "IP is not allowed"}, 403)

        if conf["rate"] and await limited(_hits, ip, conf["limit"], now):
            return JSONResponse(
                {"detail": "Rate limit exceeded"},
                429,
                headers={"Retry-After": "60"},
            )
        return await call_next(request)




def api_scope_area(path: str) -> str:
    if (
        path == "/api/users" or path.startswith("/api/users/")
        or path.startswith("/api/anyconnect/users/")
        or path.startswith("/api/router-openvpn/users/")
    ):
        return "users"
    if path.startswith("/api/operations/users/"):
        if path == "/api/operations/users/transfer":
            return "nodes"
        return "users"
    if (
        path == "/api/nodes" or path.startswith("/api/nodes/")
        or path == "/api/fleet" or path.startswith("/api/fleet/")
        or path.startswith("/api/router-openvpn/nodes/")
        or path == "/api/operations/rebalance"
    ):
        return "nodes"
    if (
        path == "/api/audit" or path.startswith("/api/audit/")
        or path == "/api/operations/audit"
    ):
        return "audit"
    return "settings"

class ApiScopeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        auth = request.headers.get("authorization", "")
        if not auth.lower().startswith(("bearer pvn_", "bearer ovp_")):
            return await call_next(request)
        import hashlib
        import time as _time
        from backend.db.models import ApiToken

        raw = auth.split(" ", 1)[1]
        db = SessionLocal()
        try:
            row = db.query(ApiToken).filter(
                ApiToken.token_hash == hashlib.sha256(raw.encode()).hexdigest(),
                ApiToken.revoked_at.is_(None),
            ).first()
            if not row or (row.expires_at is not None and row.expires_at <= int(_time.time())):
                return JSONResponse({"detail": "Invalid API token"}, 401)
            scopes = set(json.loads(row.scopes))
            path = request.url.path
            write = request.method not in {"GET", "HEAD", "OPTIONS"}
            area = api_scope_area(path)
            required = f'{area}:{"write" if write else "read"}'
            if required not in scopes:
                return JSONResponse({"detail": f"Missing scope: {required}"}, 403)
        finally:
            db.close()
        return await call_next(request)
