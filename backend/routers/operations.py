import asyncio,time
from datetime import date
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import func, case
from backend.operations.diagnostics import snapshot
from backend.auth.authorization import require_interactive_main_admin
from sqlalchemy.orm import Session
from backend.auth.auth import get_current_user
from backend.db.engine import get_db
from backend.db.models import User,Node,UserNode,UsageHistory,ActiveSession,AuditLog
from backend.node.requests import NodeRequests
from backend.node.health import build_nodes_health
from backend.node.assignment import (
    change_user_status_on_assigned_nodes,
    get_user_nodes,
    replace_user_node_assignments,
)
from backend.operations.daily_checks import reset_shared_user_usage
from backend.routers.users import _USER_ONLINE_TTL, _owned_user_or_404, _serialize_user_mutation
from backend.schema.output import ResponseModel
from backend.logger import logger
router=APIRouter(prefix='/operations',tags=['Operations'])
def main(u):
 if u['type']!='main_admin':raise HTTPException(403,'Main administrator required')
class Bulk(BaseModel):user_uuids:list[str]=Field(min_length=1,max_length=1000);action:str
class Transfer(BaseModel):source_node_id:int;target_node_id:int;user_uuids:list[str]|None=None
def client(n):return NodeRequests(n.address,n.port,n.key,n.tunnel_address or n.address,n.protocol,n.ovpn_port)
@router.get('/dashboard',response_model=ResponseModel)
async def dashboard(db:Session=Depends(get_db),u:dict=Depends(get_current_user)):
    main(u)
    nodes = await build_nodes_health(db)
    total, active, expired, allocated, used = db.query(
        func.count(User.id), func.count(case((User.is_active.is_(True), 1))),
        func.count(case((User.expiry_date < date.today(), 1))), func.sum(User.total), func.sum(User.used)
    ).one()
    data = {"users_total": total, "users_active": active, "users_expired": expired,
            "online_sessions": db.query(ActiveSession).count(), "nodes_total": len(nodes),
            "allocated_bytes": int(allocated or 0), "used_bytes": int(used or 0)}
    for health in ("healthy", "degraded", "offline"):
        data["nodes_" + health] = sum(node.get("health") == health for node in nodes)
    return ResponseModel(success=True, msg="Operations dashboard", data=data)


@router.get("/diagnostics", response_model=ResponseModel)
def diagnostics(db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    require_interactive_main_admin(u)
    return ResponseModel(success=True, msg="Aggregate diagnostics",
                         data=snapshot(db, db.query(func.count(User.uuid)).scalar()))


@router.get('/users/{uuid}/history',response_model=ResponseModel)
async def history(uuid:str,days:int=Query(30,ge=1,le=365),db:Session=Depends(get_db),u:dict=Depends(get_current_user)):
 main(u);cut=int(time.time())-days*86400;rows=db.query(UsageHistory).filter(UsageHistory.user_uuid==uuid,UsageHistory.sampled_at>=cut).order_by(UsageHistory.sampled_at).all();return ResponseModel(success=True,msg='Usage history',data=[{'used':x.used,'total':x.total,'sampled_at':x.sampled_at} for x in rows])
@router.post('/users/bulk',response_model=ResponseModel)
async def bulk(q: Bulk, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    if q.action not in {'activate', 'deactivate', 'reset_usage'}:
        raise HTTPException(422, 'Invalid bulk action')
    result = await _run_for_users(q.user_uuids, lambda uuid: _bulk_account(uuid, q.action, db, u), db)
    return ResponseModel(success=not result['failed'], msg='Bulk operation completed', data=result)


async def _run_for_users(uuids, action, db, progress=None):
    completed, failed = [], []
    for uuid in dict.fromkeys(uuids):
        try:
            await action(uuid)
        except HTTPException as error:
            db.rollback()
            detail = error.detail if isinstance(error.detail, str) else 'User has an operation in progress'
            failed.append({'uuid': uuid, 'error': detail})
        except Exception:
            db.rollback()
            logger.exception('Account operation failed')
            failed.append({'uuid': uuid, 'error': 'Account operation failed; check node status and retry'})
        else:
            completed.append(uuid)
        if progress:
            progress(len(completed) + len(failed))
    return {'completed': completed, 'failed': failed}


@_serialize_user_mutation('bulk')
async def _bulk_account(uuid, action, db, actor):
    user = _owned_user_or_404(db, uuid, actor)
    if action == 'reset_usage':
        await reset_shared_user_usage(user, db)
        return
    synced = await change_user_status_on_assigned_nodes(uuid, user.name, action == 'activate', db)
    if not synced:
        raise HTTPException(409, 'Panel status saved; one or more assigned nodes did not confirm the change')


def _assert_movable_target(source, target):
    if source.id == target.id:
        raise HTTPException(422, 'Source and target must be different nodes')
    if not target.status or target.drain or target.maintenance:
        raise HTTPException(409, 'Target node is unavailable for new users')


def _check_source_session(db, uuid, source_id):
    active = db.query(ActiveSession).filter(
        ActiveSession.user_uuid == uuid,
        ActiveSession.node_id == source_id,
        ActiveSession.last_seen >= int(time.time()) - _USER_ONLINE_TTL,
    ).first()
    if active:
        raise HTTPException(409, 'User has a live VPN session on the source node; retry after disconnect')


@_serialize_user_mutation('move')
async def _move_account(uuid, source_id, target_id, db, actor):
    user = _owned_user_or_404(db, uuid, actor)
    current = {node.id: node for node in get_user_nodes(db, uuid, active_only=False)}
    if source_id not in current:
        raise HTTPException(409, 'User is not assigned to the source node')
    target = db.get(Node, target_id)
    if target is None:
        raise HTTPException(404, 'Target node not found')
    _assert_movable_target(current[source_id], target)
    _check_source_session(db, uuid, source_id)

    # Keeping the source during provisioning makes a partial move safe to retry.
    assigned = set(current) | {target_id}
    if target_id not in current:
        addition = await replace_user_node_assignments(uuid, user.name, sorted(assigned), db)
        if target_id in addition['pending_node_ids']:
            raise HTTPException(409, 'Target is assigned and waiting for provisioning; source remains assigned')

    request = client(target)
    profile = await asyncio.to_thread(request.download_ovpn_client, f'{user.name}-{target.name}')
    body = getattr(profile, 'body', b'')
    if not all(tag in body for tag in (b'<ca>', b'</ca>', b'<cert>', b'</cert>', b'<key>', b'</key>')):
        raise HTTPException(409, 'Target profile could not be verified; source remains assigned')

    db.expire_all()
    _assert_movable_target(current[source_id], target)
    _check_source_session(db, uuid, source_id)
    result = await replace_user_node_assignments(uuid, user.name, sorted(assigned - {source_id}), db)
    if result['router_cleanup_pending_node_ids']:
        raise HTTPException(409, 'OpenVPN move saved; router credential cleanup is pending')


@router.post('/users/transfer',response_model=ResponseModel)
async def transfer(q: Transfer, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    source, target = db.get(Node, q.source_node_id), db.get(Node, q.target_node_id)
    if source is None or target is None:
        raise HTTPException(422, 'Invalid nodes')
    _assert_movable_target(source, target)
    uuids = q.user_uuids
    if uuids is None:
        uuids = [uuid for (uuid,) in db.query(UserNode.user_uuid).filter_by(node_id=source.id)]
    from backend.node import deploy
    job = deploy.new_deploy_job("transfer")
    job.state = "running"
    total = max(1, len(set(uuids)))
    def progress(done):
        percent = min(99, int(done * 100 / total))
        if not done or percent > job.progress:
            deploy.update_job(job, percent, "transfer", "Transferring assignments")
    progress(0)
    try:
        result = await _run_for_users(uuids, lambda uuid: _move_account(uuid, source.id, target.id, db, u), db, progress)
    except BaseException:
        deploy.fail_job(job, RuntimeError("Transfer interrupted. Review assignments before retrying."))
        raise
    job.state = "failed" if result["failed"] else "succeeded"
    deploy.update_job(job, 100, "transfer", "Check user assignments" if result["failed"] else "Transfer complete")
    return ResponseModel(success=not result['failed'], msg='Transfer completed', data=result)

@router.get("/jobs", response_model=ResponseModel)
def jobs(u: dict = Depends(get_current_user)):
    require_interactive_main_admin(u)
    from backend.operations.job_status import recent_jobs
    return ResponseModel(success=True, msg="Recent operations", data=recent_jobs())


@router.get('/audit',response_model=ResponseModel)
async def audit(limit:int=Query(200,ge=1,le=500),db:Session=Depends(get_db),u:dict=Depends(get_current_user)):
 main(u);rows=db.query(AuditLog).order_by(AuditLog.id.desc()).limit(limit).all();return ResponseModel(success=True,msg='Audit',data=[{'id':x.id,'actor':x.actor,'action':x.action,'resource':x.resource,'success':x.success,'status_code':x.status_code,'ip_address':x.ip_address,'duration_ms':x.duration_ms,'created_at':x.created_at} for x in rows])

# PVNETWORK_AUTOMATIC_REBALANCE_V1
class RebalanceRequest(BaseModel):
    execute: bool = False
    source_node_id: int | None = None
    target_node_id: int | None = None
    limit: int = Field(25, ge=1, le=500)
    source_score_max: int = Field(45, ge=0, le=100)
    target_score_min: int = Field(70, ge=0, le=100)

async def _rebalance_data(q: RebalanceRequest, db: Session, actor: dict):
    health_rows = await build_nodes_health(db)
    health = {
        int(row["id"]): row
        for row in health_rows
        if row.get("id") is not None
    }
    nodes = {
        node.id: node
        for node in db.query(Node).all()
    }
    counts = dict(
        db.query(
            UserNode.node_id,
            func.count(UserNode.user_uuid),
        )
        .group_by(UserNode.node_id)
        .all()
    )

    def node_score(node_id):
        row = health.get(node_id, {})
        return int(
            row.get("health_score")
            or nodes[node_id].health_score
            or 0
        )

    if q.source_node_id:
        source = nodes.get(q.source_node_id)
    else:
        candidates = [
            node for node in nodes.values()
            if counts.get(node.id, 0) > 0 and (
                node.maintenance
                or node.drain
                or health.get(node.id, {}).get("health")
                   in {"offline", "degraded"}
                or node_score(node.id) <= q.source_score_max
            )
        ]
        source = min(
            candidates,
            key=lambda node: (
                node_score(node.id),
                -counts.get(node.id, 0),
            ),
            default=None,
        )

    if not source:
        return {
            "needed": False,
            "reason": "No overloaded or unhealthy source node",
        }

    if q.target_node_id:
        target = nodes.get(q.target_node_id)
    else:
        candidates = [
            node for node in nodes.values()
            if node.id != source.id
            and node.status
            and not node.drain
            and not node.maintenance
            and health.get(node.id, {}).get("health") == "healthy"
            and node_score(node.id) >= q.target_score_min
        ]
        target = max(
            candidates,
            key=lambda node: (
                node_score(node.id),
                node.weight,
                -counts.get(node.id, 0),
            ),
            default=None,
        )

    if not target:
        raise HTTPException(
            409,
            "No healthy target node has enough health score",
        )
    _assert_movable_target(source, target)

    rows = (
        db.query(User)
        .join(UserNode, UserNode.user_uuid == User.uuid)
        .filter(UserNode.node_id == source.id)
        .order_by(User.used.desc())
        .limit(q.limit)
        .all()
    )

    plan = {
        "needed": bool(rows),
        "source": {
            "id": source.id,
            "name": source.name,
            "score": node_score(source.id),
            "users": counts.get(source.id, 0),
        },
        "target": {
            "id": target.id,
            "name": target.name,
            "score": node_score(target.id),
            "users": counts.get(target.id, 0),
        },
        "users": [
            {"uuid": row.uuid, "name": row.name}
            for row in rows
        ],
    }

    if not q.execute:
        return plan

    plan.update(await _run_for_users(
        [row.uuid for row in rows],
        lambda uuid: _move_account(uuid, source.id, target.id, db, actor),
        db,
    ))
    return plan

@router.post("/rebalance", response_model=ResponseModel)
async def rebalance(
    request: RebalanceRequest,
    db: Session = Depends(get_db),
    u: dict = Depends(get_current_user),
):
    main(u)
    data = await _rebalance_data(request, db, u)
    return ResponseModel(
        success=not data.get("failed"),
        msg=(
            "Automatic rebalance executed"
            if request.execute
            else "Automatic rebalance plan generated"
        ),
        data=data,
    )
