"""Refresh existing device leases without bypassing admission or recovery."""
from sqlalchemy import func, select, update

from backend.db.models import ActiveSession, User, UserNode


def refresh_existing(db, node, items, now, ttl):
    """Return indices of valid, live locks actually refreshed on this node.

    No lock is created or reassigned here. All exceptional cases go through
    the single-heartbeat handler after this short transaction is committed.
    """
    suffix = "-" + node.name
    names = {i: item.common_name[:-len(suffix)] for i, item in enumerate(items)
             if item.common_name.endswith(suffix) and len(item.common_name) > len(suffix)}
    if not names:
        return set()
    # Lock both live and recovery candidates before any writes. Acquire uses
    # the same user locks. UUID ordering is independent of node input order.
    # SQLite serializes writers. The conditional UPDATE below never inserts.
    rows = db.execute(select(User.name, User.uuid, User.device_limit)
                      .where(User.name.in_(set(names.values())), User.uuid.is_not(None))
                      .order_by(User.uuid).with_for_update()).all()
    if not rows:
        return set()
    ids = {row.uuid for row in rows}
    assigned = set()
    allowed = set()
    for uid, node_id in db.execute(select(UserNode.user_uuid, UserNode.node_id)
                                   .where(UserNode.user_uuid.in_(ids))):
        assigned.add(uid)
        if node_id == node.id:
            allowed.add(uid)
    # Count across all nodes. A stale row intentionally takes the slow path
    # so it is pruned under the original user lock.
    stats = {uid: (count, oldest) for uid, count, oldest in db.execute(
        select(ActiveSession.user_uuid, func.count(), func.min(ActiveSession.last_seen))
        .where(ActiveSession.user_uuid.in_(ids)).group_by(ActiveSession.user_uuid))}
    eligible = {}
    for name, uid, limit in rows:
        if uid in assigned and uid not in allowed:
            continue
        count, oldest = stats.get(uid, (0, None))
        if oldest is None or oldest < now - ttl or limit is None:
            continue
        if limit == 0 or count <= limit:
            eligible[name] = uid
    if not eligible:
        return set()
    candidates = db.execute(
        select(ActiveSession.user_uuid, ActiveSession.common_name,
               ActiveSession.remote_addr, ActiveSession.session_id)
        .where(ActiveSession.node_id == node.id,
               ActiveSession.user_uuid.in_(set(eligible.values())),
               ActiveSession.remote_addr.in_({item.remote_addr for item in items})))
    locks = {(uid, name, addr): sid for uid, name, addr, sid in candidates}
    matched = {}
    for index, username in names.items():
        item = items[index]
        sid = locks.get((eligible.get(username), item.common_name, item.remote_addr))
        if sid is not None:
            matched[index] = sid
    if not matched:
        return set()
    statement = update(ActiveSession).where(
        ActiveSession.node_id == node.id,
        ActiveSession.session_id.in_(set(matched.values())),
        ActiveSession.last_seen.between(now - ttl, now),
    ).values(last_seen=now).returning(ActiveSession.session_id)
    updated = set(db.scalars(statement.execution_options(synchronize_session=False)))
    return {i for i, sid in matched.items() if sid in updated}
