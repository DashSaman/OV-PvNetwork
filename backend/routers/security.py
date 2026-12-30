import hashlib
import ipaddress
import json
import secrets
import time
import urllib.parse

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from backend.auth.auth import get_current_user
from backend.auth import browser_sessions
from backend.auth.authorization import require_interactive_main_admin
from backend.db.engine import get_db
from backend.db.models import ApiToken, PrincipalSecurity, RecoveryCode, SecuritySettings
from backend.schema.output import ResponseModel
from backend.security_core import dec, enc, new_totp_secret, verify_totp
from backend.auth.hash import pwd_context
from backend.security_middleware import client_ip, invalidate_settings_cache

router = APIRouter(prefix='/security', tags=['Security'])
SCOPES={'users:read','users:write','nodes:read','nodes:write','settings:read','settings:write','audit:read'}
main = require_interactive_main_admin


class RetentionIn(BaseModel, extra="forbid"):
    backup_retention_days: int = Field(ge=0, le=3650, strict=True)


class SettingsIn(BaseModel):
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = Field(120, ge=10, le=10000)
    ip_allowlist_enabled: bool = False
    allowed_cidrs: list[str] = Field(default_factory=list)
    backup_retention_days: int = Field(10, ge=0, le=3650)


def _settings(db):
    return db.get(SecuritySettings, 1) or SecuritySettings(
        id=1, rate_limit_enabled=True, rate_limit_per_minute=120,
        ip_allowlist_enabled=False, allowed_cidrs="[]", backup_retention_days=10,
    )


def _save_settings(db, row):
    row.updated_at = int(time.time())
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Settings changed. Reload and retry.") from exc
    invalidate_settings_cache()


@router.put('/backup-retention', response_model=ResponseModel)
async def set_retention(q: RetentionIn, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    row = _settings(db)
    row.backup_retention_days = q.backup_retention_days
    _save_settings(db, row)
    return ResponseModel(success=True, msg="Retention saved", data=q.model_dump())


class TotpCode(BaseModel):
    code: str = Field(min_length=6, max_length=6, pattern=r"^[0-9]{6}$")


class TokenIn(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    scopes: list[str]
    expires_at: int | None = None


@router.get('/', response_model=ResponseModel)
async def get(db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    settings = _settings(db)
    identity = {"username": u["username"], "principal_type": u["type"]}
    enabled = bool(db.query(PrincipalSecurity.totp_enabled).filter_by(**identity).scalar())
    remaining = db.query(RecoveryCode).filter_by(**identity, used_at=None).count() if enabled else 0
    tokens = db.query(
        ApiToken.id, ApiToken.name, ApiToken.token_prefix, ApiToken.scopes,
        ApiToken.expires_at, ApiToken.revoked_at, ApiToken.last_used_at,
    ).order_by(ApiToken.id.desc())
    return ResponseModel(success=True, msg="Security settings", data={
        "rate_limit_enabled": settings.rate_limit_enabled,
        "rate_limit_per_minute": settings.rate_limit_per_minute,
        "ip_allowlist_enabled": settings.ip_allowlist_enabled,
        "allowed_cidrs": json.loads(settings.allowed_cidrs),
        "backup_retention_days": settings.backup_retention_days,
        "totp_enabled": enabled,
        "recovery_codes_remaining": remaining,
        "tokens": [{
            "id": token.id, "name": token.name, "prefix": token.token_prefix,
            "scopes": json.loads(token.scopes), "expires_at": token.expires_at,
            "revoked_at": token.revoked_at, "last_used_at": token.last_used_at,
        } for token in tokens],
    })


@router.put('/', response_model=ResponseModel)
async def put(q: SettingsIn, request: Request, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    try:
        nets = [ipaddress.ip_network(x, strict=False) for x in q.allowed_cidrs]
    except ValueError as exc:
        raise HTTPException(422, f"Invalid CIDR: {exc}") from exc
    if q.ip_allowlist_enabled:
        if not nets:
            raise HTTPException(422, "Allowlist cannot be enabled without at least one CIDR")
        try:
            address = ipaddress.ip_address(client_ip(request))
        except ValueError as exc:
            raise HTTPException(422, "Could not determine your current IP") from exc
        if not any(address in network for network in nets):
            raise HTTPException(422, "Your current IP must be included before enabling the allowlist")
    row = _settings(db)
    if "backup_retention_days" in q.model_fields_set:
        row.backup_retention_days = q.backup_retention_days
    row.rate_limit_enabled = q.rate_limit_enabled
    row.rate_limit_per_minute = q.rate_limit_per_minute
    row.ip_allowlist_enabled = q.ip_allowlist_enabled
    row.allowed_cidrs = json.dumps(q.allowed_cidrs)
    _save_settings(db, row)
    return ResponseModel(success=True, msg="Security settings saved", data=None)


@router.post('/totp/setup', response_model=ResponseModel)
async def setup(db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    secret = new_totp_secret()
    principal = db.query(PrincipalSecurity).filter_by(username=u["username"], principal_type=u["type"])
    row = principal.first()
    values = {"totp_secret_encrypted": enc(secret), "updated_at": int(time.time())}
    if row:
        if row.totp_enabled or not principal.filter_by(totp_enabled=False).update(values):
            raise HTTPException(409, "Disable your current second factor before setting up a new one")
    else:
        db.add(PrincipalSecurity(username=u["username"], principal_type=u["type"], **values))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Second factor setup changed. Reload and retry.") from exc
    uri = 'otpauth://totp/' + urllib.parse.quote('PVNetwork:' + u['username']) + '?' + urllib.parse.urlencode(
        {'secret': secret, 'issuer': 'PVNetwork'}
    )
    return ResponseModel(success=True, msg='TOTP setup', data={'secret': secret, 'uri': uri})


def _change_totp(db, user, code, *, enabled):
    identity = {"username": user["username"], "principal_type": user["type"]}
    principal = db.query(PrincipalSecurity).filter_by(**identity)
    row = principal.first()
    secret = dec(row.totp_secret_encrypted) if row else None
    if not secret or not verify_totp(secret, code):
        raise HTTPException(422, "Invalid TOTP code")
    # Keep enrollment, revocation and replacing recovery codes in one transaction.
    values = {"totp_enabled": enabled, "updated_at": int(time.time())}
    if not enabled:
        values["totp_secret_encrypted"] = None
    changed = principal.filter_by(
        id=row.id, totp_enabled=not enabled, totp_secret_encrypted=row.totp_secret_encrypted
    ).update(values)
    if changed != 1:
        raise HTTPException(409, "Second factor setup changed. Reload and retry.")
    db.query(RecoveryCode).filter_by(**identity).delete()
    return identity


@router.post('/totp/confirm', response_model=ResponseModel)
def confirm(q: TotpCode, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    identity = _change_totp(db, u, q.code, enabled=True)
    codes = []
    now = int(time.time())
    for _ in range(8):
        raw = secrets.token_hex(5) + "-" + secrets.token_hex(5)
        db.add(RecoveryCode(**identity, code_hash=pwd_context.hash(raw), used_at=None, created_at=now))
        codes.append(raw)
    db.commit()
    return ResponseModel(success=True, msg="TOTP enabled", data={"recovery_codes": codes})


@router.delete('/totp', response_model=ResponseModel)
async def disable(q: TotpCode, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    _change_totp(db, u, q.code, enabled=False)
    db.commit()
    return ResponseModel(success=True, msg="TOTP disabled", data=None)


@router.get('/sessions', response_model=ResponseModel)
def sessions(u: dict = Depends(get_current_user)):
    main(u)
    return ResponseModel(success=True, msg="Browser sessions", data=browser_sessions.listing(u))


@router.delete('/sessions/{ref}', response_model=ResponseModel)
def revoke_session(ref: str, u: dict = Depends(get_current_user)):
    main(u)
    if u.get("session_ref") == ref:
        raise HTTPException(409, "Use logout for the current browser")
    browser_sessions.revoke(u, ref)
    return ResponseModel(success=True, msg="Session revoked")


@router.post('/tokens', response_model=ResponseModel)
async def token(q: TokenIn, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    if not q.scopes or any(scope not in SCOPES for scope in q.scopes):
        raise HTTPException(422, "Invalid scopes")
    now = int(time.time())
    if q.expires_at is not None and q.expires_at <= now:
        raise HTTPException(422, "Expiration must be in the future")
    raw = 'pvn_' + secrets.token_urlsafe(36)
    row = ApiToken(
        name=q.name, token_prefix=raw[:12], token_hash=hashlib.sha256(raw.encode()).hexdigest(),
        scopes=json.dumps(q.scopes), expires_at=q.expires_at, created_at=now, created_by=u["username"],
    )
    db.add(row)
    db.commit()
    return ResponseModel(success=True, msg="Token created. Copy it now.", data={"id": row.id, "token": raw})


@router.delete('/tokens/{token_id}', response_model=ResponseModel)
async def revoke(token_id: int, db: Session = Depends(get_db), u: dict = Depends(get_current_user)):
    main(u)
    row = db.get(ApiToken, token_id)
    if not row:
        raise HTTPException(404, "Token not found")
    row.revoked_at = int(time.time())
    db.commit()
    return ResponseModel(success=True, msg="Token revoked", data=None)
