"""PVN-1016/1017/1020 — per-user live traffic rates from node counters.

/sync/usage on each node reports cumulative rx/tx bytes per Common Name
(``{username}-{node_name}``), refreshed by OpenVPN's status log every 10
seconds. A short 1–2 s delta therefore oscillates between zero and spikes,
so rates are computed over a rolling window: the newest sample is compared
against the oldest sample that is at least ``MIN_WINDOW`` seconds old. The
result is a stable, genuinely realtime average per user.
"""
from __future__ import annotations

import asyncio
import time
from collections import deque

from backend.db.engine import sessionLocal
from backend.db.models import Node, User
from backend.node.requests import NodeRequests
from backend.operations.live_presence import client_username

_CACHE_TTL = 1.2
# Node status counters refresh every ~10s; compare against a sample at least
# that old so the delta spans a full counter refresh.
MIN_WINDOW = 10.0
MAX_WINDOW = 35.0
MAX_SAMPLES = 48

_lock = asyncio.Lock()
_cache: dict = {"data": None, "time": 0.0}
_samples: "deque[tuple[float, dict]]" = deque(maxlen=MAX_SAMPLES)


def _fetch_usage(client: NodeRequests) -> dict | None:
    data = client.get_users_usage(timeout=(1.0, 2.5))
    if isinstance(data, dict) and isinstance(data.get("users"), dict):
        return data
    return None


def _accumulate(target: dict, username: str, value) -> None:
    try:
        target[username] = target.get(username, 0.0) + float(value or 0.0)
    except (TypeError, ValueError):
        pass


def _node_clients():
    db = sessionLocal()
    try:
        nodes = db.query(Node).filter(Node.status.is_(True)).all()
        clients = []
        for n in nodes:
            try:
                client = NodeRequests(address=str(n.address), port=int(n.port), api_key=str(n.key),
                                      tunnel_address=str(n.tunnel_address or n.address))
            except (ValueError, OSError, RuntimeError):
                continue
            clients.append((int(n.id), str(n.name), client))
        return clients
    finally:
        db.close()


async def _sample_all() -> dict:
    """Fetch cumulative byte counters after closing the database session."""
    loop = asyncio.get_running_loop()
    specs = await asyncio.to_thread(_node_clients)

    async def one(node_name: str, client: NodeRequests):
        try:
            payload = await loop.run_in_executor(None, _fetch_usage, client)
        except Exception:
            payload = None
        if not isinstance(payload, dict):
            return None
        totals: dict[str, float] = {}
        rx_map: dict[str, float] = {}
        tx_map: dict[str, float] = {}
        users = payload.get("users") if isinstance(payload.get("users"), dict) else {}
        users_rx = payload.get("users_rx") if isinstance(payload.get("users_rx"), dict) else {}
        users_tx = payload.get("users_tx") if isinstance(payload.get("users_tx"), dict) else {}
        for client_name, value in users.items():
            username = client_username(client_name, node_name)
            if username:
                _accumulate(totals, username, value)
        for client_name, value in users_rx.items():
            username = client_username(client_name, node_name)
            if username:
                _accumulate(rx_map, username, value)
        for client_name, value in users_tx.items():
            username = client_username(client_name, node_name)
            if username:
                _accumulate(tx_map, username, value)
        return totals, rx_map, tx_map

    results = await asyncio.gather(
        *(one(name, client) for _, name, client in specs),
        return_exceptions=True,
    )

    # Compare one node's counters only to the same node. A recovered node
    # must never contribute its entire historical ledger as a traffic spike.
    sample = {"total": {}, "rx": {}, "tx": {}}
    for (node_id, _, _), result in zip(specs, results):
        if not isinstance(result, tuple):
            continue
        for axis, values in zip(("total", "rx", "tx"), result):
            sample[axis].update({(node_id, name): value for name, value in values.items()})
    return sample


def _uuid_map(names: list[str]) -> dict[str, str]:
    mapping = {}
    with sessionLocal() as db:
        for index in range(0, len(names), 500):
            rows = db.query(User.uuid, User.name).filter(User.name.in_(names[index:index + 500]))
            mapping.update((str(name), str(uuid)) for uuid, name in rows if uuid)
    return mapping


def _reference_index(now: float) -> int | None:
    """Index of the oldest sample inside the delta window (>= MIN_WINDOW old)."""
    ref: int | None = None
    for index, (stamp, _) in enumerate(_samples):
        if now - stamp >= MIN_WINDOW:
            ref = index
        else:
            break
    if ref is None and len(_samples) >= 2:
        # Window still shorter than the node refresh; use the oldest sample.
        ref = 0
    return ref


async def get_user_live_rates() -> dict:
    """Return per-uuid live rates in bits/s.

    ``{"rates_bps_by_uuid": {uuid: {"down": bps, "up": bps, "total": bps}}}``.
    """
    async with _lock:
        now = time.monotonic()
        cached = _cache.get("data")
        if cached is not None and now - float(_cache.get("time") or 0.0) < _CACHE_TTL:
            return cached

        current = await _sample_all()
        now_real = time.monotonic()
        if current.get("total"):
            _samples.append((now_real, current))
            while _samples and now_real - _samples[0][0] > MAX_WINDOW:
                _samples.popleft()

        ref = _reference_index(now_real)
        rates_total: dict[str, float] = {}
        rates_rx: dict[str, float] = {}
        rates_tx: dict[str, float] = {}
        if ref is not None and len(_samples) > ref + 1:
            ref_time, ref_maps = _samples[ref]
            elapsed = now_real - ref_time
            if 0.4 <= elapsed <= MAX_WINDOW:

                def delta(which: str) -> dict[str, float]:
                    out: dict[str, float] = {}
                    ref_map = ref_maps.get(which) or {}
                    for key, value in current.get(which, {}).items():
                        before = ref_map.get(key)
                        if before is not None and value >= before:
                            username = key[1] if isinstance(key, tuple) else key
                            out[username] = out.get(username, 0.0) + (value - before) / elapsed
                    return out

                rates_total = delta("total")
                rates_rx = delta("rx")
                rates_tx = delta("tx")

        active = [name for name, value in rates_total.items() if value > 0]
        try:
            mapping = await asyncio.to_thread(_uuid_map, active) if active else {}
        except Exception:
            mapping = {}

        by_uuid: dict[str, dict] = {}
        for username, total_bps in rates_total.items():
            uuid = mapping.get(username)
            if not uuid or total_bps <= 0:
                continue
            # OpenVPN's byte counters use the server perspective. The user
            # downloads what the server sent and uploads what it received.
            down = rates_tx.get(username, 0.0)
            up = rates_rx.get(username, 0.0)
            by_uuid[uuid] = {
                "down": round(down * 8, 1) if username in rates_tx else None,
                "up": round(up * 8, 1) if username in rates_rx else None,
                "total": round(total_bps * 8, 1),
            }

        payload = {"rates_bps_by_uuid": by_uuid, "sample_time": int(time.time())}
        _cache["data"] = payload
        _cache["time"] = time.monotonic()
        return payload
