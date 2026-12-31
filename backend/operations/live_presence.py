from __future__ import annotations

import asyncio
import copy
import time
from typing import Iterable

from sqlalchemy import case, func

from backend.db.engine import SessionLocal
from backend.db.models import ActiveSession, Node, User
from backend.logger import logger
from backend.node.requests import NodeRequests

CENTRAL_SESSION_TTL_SECONDS = 90
DIRECT_CACHE_TTL_SECONDS = 4.0
DIRECT_STALE_GRACE_SECONDS = 30.0
PRESENCE_SNAPSHOT_TTL_SECONDS = 3.0

_direct_cache: dict[int, dict] = {}
_cache_lock: asyncio.Lock | None = None
_cache_lock_loop = None
_presence_cache: dict[str, object] = {}
_presence_lock: asyncio.Lock | None = None
_presence_lock_loop = None


def _get_cache_lock() -> asyncio.Lock:
    global _cache_lock, _cache_lock_loop
    loop = asyncio.get_running_loop()
    if _cache_lock is None or _cache_lock_loop is not loop:
        _cache_lock = asyncio.Lock()
        _cache_lock_loop = loop
    return _cache_lock


def _get_presence_lock() -> asyncio.Lock:
    global _presence_lock, _presence_lock_loop
    loop = asyncio.get_running_loop()
    if _presence_lock is None or _presence_lock_loop is not loop:
        _presence_lock = asyncio.Lock()
        _presence_lock_loop = loop
    return _presence_lock


def client_username(client_name: str, node_name: str) -> str | None:
    client = str(client_name or "")
    node = str(node_name or "")
    suffix = f"-{node}"
    if not client or not node or not client.casefold().endswith(suffix.casefold()):
        return None
    username = client[: len(client) - len(suffix)]
    return username or None


def merge_presence_snapshot(
    *,
    users: Iterable[tuple[str, str]],
    central_counts: dict,
    node_clients: dict[int, tuple[str, set[str]]],
) -> dict:
    """Union identities per node, then add sessions across different nodes."""
    by_name = {}
    known = set()
    for uuid, name in users:
        uuid = str(uuid)
        known.add(uuid)
        if name:
            key = str(name).casefold()
            if by_name.setdefault(key, uuid) != uuid:
                by_name[key] = None  # Do not guess between case variants.

    membership = {}
    central = set()
    partial = set()
    # Older callers provide global totals, with no way to assign them to a node.
    legacy = {}
    for key, value in central_counts.items():
        if isinstance(value, dict):
            membership[int(key)] = {str(uid): (int(vpn), int(other))
                                    for uid, (vpn, other) in value.items() if str(uid) in known}
        elif str(key) in known and int(value) > 0:
            legacy[str(key)] = int(value)
    central.update(legacy)
    missing = {}
    direct = set()
    for raw_id, (name, clients) in node_clients.items():
        node_id = int(raw_id)
        rows = membership.setdefault(node_id, {})
        missing[node_id] = 0
        # Older native agents give an aggregate only. Never infer the names
        # of active clients from their cumulative billing ledger.
        reported = getattr(clients, "native_count", None)
        live_names = getattr(clients, "current_names", None)
        if live_names is not None:
            current_ids = {by_name.get((client_username(cn, name) or "").casefold()) for cn in live_names}
            rows = {uid: (vpn if uid in current_ids else 0, other)
                    for uid, (vpn, other) in rows.items() if uid in current_ids or other}
            membership[node_id] = rows
        elif reported == 0:
            rows = {uid: (0, other) for uid, (_, other) in rows.items() if other}
            membership[node_id] = rows
        elif reported is not None and reported != sum(vpn > 0 for vpn, _ in rows.values()):
            partial.add(node_id)
        if getattr(clients, "partial", False):
            partial.add(node_id)
        central.update(rows)
        for cn in clients:
            label = client_username(cn, name)
            uid = by_name.get(label.casefold()) if label else None
            if not uid:
                missing[node_id] += 1
                partial.add(node_id)
                continue
            direct.add(uid)
            vpn, other = rows.get(uid, (0, 0))
            rows[uid] = (max(1, vpn), other)

    counts = {}
    for node_id, rows in membership.items():
        if node_id not in node_clients:
            central.update(rows)
        for uid, (vpn, other) in rows.items():
            counts[uid] = counts.get(uid, 0) + vpn + other
    for uid, count in legacy.items():
        counts[uid] = max(counts.get(uid, 0), count)
    return {
        "counts_by_uuid": counts,
        "online_users": len(counts),
        "central_online_users": len(central),
        "direct_fallback_users": len(direct - central),
        "managed_online_by_node": {node: len(rows) for node, rows in membership.items()},
        "_members_by_node": {node: sorted(rows) for node, rows in membership.items()},
        "_sessions_by_node": {node: {uid: vpn + other for uid, (vpn, other) in rows.items()}
                              for node, rows in membership.items()},
        "unmapped_clients": sum(missing.values()),
        "unmapped_clients_by_node": missing,
        "partial_node_ids": sorted(partial),
    }


def visible_user_ids(db, owner: str, identifiers: Iterable[str]) -> set[str]:
    """Recheck current ownership only for IDs in this sample, never cache it."""
    candidates = list(identifiers)
    allowed = set()
    for offset in range(0, len(candidates), 500):
        rows = db.query(User.uuid).filter(
            User.owner == owner, User.uuid.in_(candidates[offset:offset + 500])
        )
        allowed.update(str(uuid) for (uuid,) in rows if uuid)
    return allowed


def scoped_node_totals(snapshot: dict, allowed: set[str] | None = None) -> dict:
    """Return display-only user and session totals for each verified node."""
    partial = set(snapshot.get("partial_node_ids", ()))
    totals = {}
    for node, sessions in snapshot.get("_sessions_by_node", {}).items():
        if node in partial:
            continue
        selected = [value for uid, value in sessions.items() if allowed is None or uid in allowed]
        totals[node] = (len(selected), sum(selected))
    return totals


def _db_snapshot() -> tuple[list[tuple[str, str]], dict[int, dict[str, tuple[int, int]]], list[dict]]:
    cutoff = int(time.time()) - CENTRAL_SESSION_TTL_SECONDS
    with SessionLocal() as db:
        users = [
            (str(uuid), str(name))
            for uuid, name in db.query(User.uuid, User.name).filter(User.uuid.is_not(None))
        ]
        central_counts = {}
        is_other = ActiveSession.remote_addr.like("ocserv:%")
        for node_id, uid, count, other in (
            db.query(ActiveSession.node_id, ActiveSession.user_uuid,
                     func.count(ActiveSession.session_id), func.sum(case((is_other, 1), else_=0)))
            .join(Node, Node.id == ActiveSession.node_id)
            .filter(Node.status.is_(True), ActiveSession.last_seen >= cutoff)
            .group_by(ActiveSession.node_id, ActiveSession.user_uuid)
        ):
            central_counts.setdefault(int(node_id), {})[str(uid)] = (int(count - other), int(other))
        node_specs = [
            {
                "id": int(node.id),
                "name": str(node.name),
                "address": str(node.address),
                "port": int(node.port),
                "key": str(node.key),
                "tunnel_address": str(node.tunnel_address or node.address),
                "protocol": str(node.protocol or "udp"),
                "ovpn_port": int(node.ovpn_port or 1194),
            }
            for node in (
                db.query(Node)
                .filter(Node.status.is_(True))
                .order_by(Node.id)
                .all()
            )
        ]
    return users, central_counts, node_specs


class _LiveClients(set):
    """Preserve native status metadata while caching a direct sample."""
    native_count: int | None = None
    partial = False
    current_names: set[str] | None = None


def _read_node_clients(spec: dict) -> set[str] | None:
    request = NodeRequests(
        address=spec["address"],
        port=spec["port"],
        api_key=spec["key"],
        tunnel_address=spec["tunnel_address"],
        protocol=spec["protocol"],
        ovpn_port=spec["ovpn_port"],
        set_new_setting=False,
    )
    # With a pinned native TLS binding /usage is a durable accounting
    # ledger, including clients who disconnected months ago. A legacy
    # node's usage endpoint is a snapshot of its current status file.
    native = isinstance(request.transport.ca, (str, bytes)) and bool(request.transport.ca)
    clients = _LiveClients()
    if native:
        info = request.get_node_info()
        reported = info.get("online_count") if isinstance(info, dict) else None
        if type(reported) is not int or reported < 0:
            return None
        clients.native_count = reported
    else:
        data = request.get_users_usage(timeout=(1.0, 2.5))
        if data is not None:
            if not isinstance(data, dict) or not isinstance(data.get("users"), dict):
                return None
            clients.current_names = {str(cn) for cn in data["users"] if cn and cn != "UNDEF"}
            clients.update(clients.current_names)

    reply = request.router_openvpn_status()
    if isinstance(reply, dict) and reply.get("ok"):
        router = reply.get("data")
        if isinstance(router, dict) and router.get("enabled") is not False and router.get("healthy") is not False:
            names = router.get("online_common_names")
            if isinstance(names, list):
                clients.update(cn for cn in names if isinstance(cn, str) and cn.strip() and cn != "UNDEF")
    elif isinstance(reply, dict) and reply.get("capable") is True:
        clients.partial = True
    return clients


async def _collect_direct_clients(node_specs: list[dict]) -> tuple[dict, list[int]]:
    now = time.monotonic()
    current_ids = {int(spec["id"]) for spec in node_specs}

    async with _get_cache_lock():
        for node_id in list(_direct_cache):
            if node_id not in current_ids:
                _direct_cache.pop(node_id, None)

        stale_specs = []
        result: dict[int, tuple[str, set[str]]] = {}
        failed: list[int] = []

        for spec in node_specs:
            node_id = int(spec["id"])
            cached = _direct_cache.get(node_id)
            if cached and cached.get("endpoint", (spec["address"], spec["port"])) != (spec["address"], spec["port"]):
                _direct_cache.pop(node_id, None)
                cached = None
            if (
                cached
                and cached.get("name") == spec["name"]
                and now - float(cached.get("at", 0.0)) < DIRECT_CACHE_TTL_SECONDS
            ):
                result[node_id] = (spec["name"], copy.copy(cached["clients"]))
            else:
                stale_specs.append(spec)

        if stale_specs:
            polled = await asyncio.gather(
                *[asyncio.to_thread(_read_node_clients, spec) for spec in stale_specs],
                return_exceptions=True,
            )
            sample_time = time.monotonic()
            for spec, clients in zip(stale_specs, polled):
                node_id = int(spec["id"])
                if isinstance(clients, set):
                    _direct_cache[node_id] = {
                        "at": sample_time,
                        "name": spec["name"],
                        "endpoint": (spec["address"], spec["port"]),
                        "clients": copy.copy(clients),
                    }
                    result[node_id] = (spec["name"], clients)
                    continue

                failed.append(node_id)
                cached = _direct_cache.get(node_id)
                if (
                    cached
                    and cached.get("name") == spec["name"]
                    and sample_time - float(cached.get("at", 0.0))
                    < DIRECT_STALE_GRACE_SECONDS
                ):
                    result[node_id] = (
                        spec["name"],
                        copy.copy(cached["clients"]),
                    )

        return result, failed


async def get_display_live_presence() -> dict:
    """Return one shared display snapshot without mutating enforcement sessions."""
    now = time.monotonic()
    cached = _presence_cache.get("data")
    cached_at = float(_presence_cache.get("at") or 0.0)
    if isinstance(cached, dict) and now - cached_at < PRESENCE_SNAPSHOT_TTL_SECONDS:
        return copy.deepcopy(cached)

    async with _get_presence_lock():
        now = time.monotonic()
        cached = _presence_cache.get("data")
        cached_at = float(_presence_cache.get("at") or 0.0)
        if isinstance(cached, dict) and now - cached_at < PRESENCE_SNAPSHOT_TTL_SECONDS:
            return copy.deepcopy(cached)

        users, central_counts, node_specs = await asyncio.to_thread(_db_snapshot)
        try:
            node_clients, failed_node_ids = await _collect_direct_clients(node_specs)
        except Exception as exc:
            logger.warning("Display live-presence node fallback failed: %s", type(exc).__name__)
            node_clients, failed_node_ids = {}, [int(spec["id"]) for spec in node_specs]

        result = merge_presence_snapshot(
            users=users,
            central_counts=central_counts,
            node_clients={node: result for node, result in node_clients.items() if node not in failed_node_ids},
        )
        result["partial_node_ids"] = sorted(set(result["partial_node_ids"]) | set(failed_node_ids))
        result["checked_nodes"] = len(node_specs) - len(result["partial_node_ids"])
        result["enabled_nodes"] = len(node_specs)
        result.update(
            {
                "failed_node_ids": sorted(failed_node_ids),
                "sample_time": int(time.time()),
            }
        )
        _presence_cache["at"] = time.monotonic()
        _presence_cache["data"] = copy.deepcopy(result)
        return result
