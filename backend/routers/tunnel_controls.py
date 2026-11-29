import json
import os
import subprocess
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StringConstraints, ValidationError
from sqlalchemy.orm import Session

from backend.auth.auth import get_current_user
from backend.auth.authorization import require_interactive_main_admin
from backend.db.engine import get_db
from backend.db.models import Node
from backend.node.requests import NodeRequests


router = APIRouter(prefix='/tunnel-controls', tags=['OpenVPN tunnel controls'])
Alias = Annotated[str, StringConstraints(pattern=r'^[a-z][a-z0-9-]{0,31}$')]


class SshPeer(BaseModel):
    user: Annotated[str, StringConstraints(pattern=r'^[a-z_][a-z0-9_-]{0,31}$')]
    host: Annotated[str, StringConstraints(pattern=r'^[A-Za-z0-9][A-Za-z0-9.:-]{0,252}$')]
    port: int = Field(default=22, ge=1, le=65535)
    identity: Path
    known_hosts: Path


class Route(BaseModel):
    node_id: int = Field(gt=0)
    label: str = Field(min_length=1, max_length=80)
    choices: dict[Alias, str] = Field(min_length=1, max_length=12)
    session_peer: SshPeer | None = None


class Settings(BaseModel):
    gateway: SshPeer
    probe: SshPeer
    routes: dict[Alias, Route] = Field(min_length=1, max_length=8)


class Selection(BaseModel):
    choice: Alias | None
    expected: Alias | None


class State(BaseModel):
    override: Alias | None
    defaults: list[Alias]


class ProbeResult(BaseModel):
    connected: bool
    elapsed_ms: int = Field(ge=0, le=45_000)
    result: Literal['connected', 'authentication', 'tls', 'timeout', 'client']


class SessionResult(BaseModel):
    count: int = Field(ge=0)


def _admin(user: dict = Depends(get_current_user)) -> None:
    require_interactive_main_admin(user)


def _settings() -> Settings | None:
    path = Path(os.environ.get('PVNETWORK_TUNNEL_SETTINGS', '/etc/pvnetwork/tunnels.json'))
    try:
        return Settings.model_validate_json(path.read_bytes())
    except FileNotFoundError:
        return None
    except (OSError, ValidationError) as exc:
        raise HTTPException(503, 'Tunnel controller configuration unavailable') from exc


def _route(alias: str, settings: Settings | None) -> Route:
    if not settings or alias not in settings.routes:
        raise HTTPException(404, 'OpenVPN route does not exist')
    return settings.routes[alias]


def _remote(peer: SshPeer, request: list[str], result: type[BaseModel]):
    timeout = 45 if request[0] == 'probe' else 12
    command = [
        '/usr/bin/ssh', '-F', '/dev/null', '-T', '-o', 'BatchMode=yes',
        '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=yes',
        '-o', 'GlobalKnownHostsFile=/dev/null', '-o', f'UserKnownHostsFile={peer.known_hosts}',
        '-o', 'ConnectTimeout=5', '-i', str(peer.identity), '-p', str(peer.port),
        '--', f'{peer.user}@{peer.host}', *request,
    ]
    try:
        response = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise HTTPException(503, 'Tunnel controller unavailable') from exc
    if response.returncode == 3:
        raise HTTPException(409, 'Tunnel selection changed. Reload the current route and retry.')
    if response.returncode or len(response.stdout) > 4096:
        raise HTTPException(503, 'Tunnel controller unavailable')
    try:
        return result.model_validate_json(response.stdout)
    except ValidationError as exc:
        raise HTTPException(503, 'Tunnel controller returned an invalid result') from exc


def _check_node_idle(db: Session, node_id: int) -> None:
    node = db.get(Node, node_id)
    if node is None or not node.status:
        raise HTTPException(503, 'Node session status unavailable')
    request = NodeRequests(
        node.address, node.port, node.key, node.tunnel_address or node.address,
        node.protocol, node.ovpn_port, set_new_setting=False,
    )
    status = request.get_node_info()
    count = status.get('online_sessions') if isinstance(status, dict) else None
    if type(count) is not int or count < 0 or status.get('status') != 'running':
        raise HTTPException(503, 'Node session status unavailable')
    if count:
        raise HTTPException(409, 'Node has active OpenVPN sessions')


@router.get('', dependencies=[Depends(_admin)])
def list_routes(settings: Settings | None = Depends(_settings)):
    return [{'id': key, 'label': route.label, 'choices': route.choices} for key, route in settings.routes.items()] if settings else []


@router.get('/{alias}', dependencies=[Depends(_admin)])
def read_route(alias: Alias, settings: Settings | None = Depends(_settings)) -> State:
    _route(alias, settings)
    return _remote(settings.gateway, ['status', alias], State)


@router.post('/{alias}/selection', dependencies=[Depends(_admin)])
def switch_route(alias: Alias, selection: Selection, settings: Settings | None = Depends(_settings), db: Session = Depends(get_db)) -> State:
    route = _route(alias, settings)
    if selection.choice is not None and selection.choice not in route.choices:
        raise HTTPException(422, 'Tunnel is not allowed for this OpenVPN route')
    if selection.choice != selection.expected:
        if route.session_peer:
            active = _remote(route.session_peer, ['sessions', alias], SessionResult)
            if active.count:
                raise HTTPException(409, 'Node has active OpenVPN sessions')
        else:
            _check_node_idle(db, route.node_id)
    return _remote(settings.gateway, ['switch', alias, selection.choice or '-', selection.expected or '-'], State)


@router.post('/{alias}/probe', dependencies=[Depends(_admin)])
def probe_route(alias: Alias, settings: Settings | None = Depends(_settings)) -> ProbeResult:
    _route(alias, settings)
    return _remote(settings.probe, ['probe', alias], ProbeResult)
