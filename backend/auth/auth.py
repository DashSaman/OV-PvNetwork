from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import hashlib
import json
import re
import time
import jwt
from jwt import InvalidTokenError as JWTError

from backend.auth.hash import verify_password
from backend.auth import browser_sessions
from backend.db.engine import get_db
from backend.config import config
from backend.db import crud
from backend.db.models import PrincipalSecurity, ApiToken, RecoveryCode
from backend.security_core import verify_totp, dec
from backend.auth.hash import pwd_context

def _consume_recovery_code(db, username, principal_type, raw):
    if not re.fullmatch(r"[a-f0-9]{10}-[a-f0-9]{10}", raw):
        return False
    unused = db.query(RecoveryCode).filter_by(username=username, principal_type=principal_type, used_at=None)
    for row in unused.all():
        try:
            if not pwd_context.verify(raw, row.code_hash):
                continue
        except (ValueError, TypeError):
            continue
        used_at = int(time.time())
        claimed = unused.filter_by(id=row.id, code_hash=row.code_hash).update({"used_at": used_at})
        db.commit()
        return claimed == 1
    return False


ALGORITHM = "HS256"

router = APIRouter(tags=["Login"])


def authenticate_user(db: Session, username: str, password: str):
    main_admin_username = config.ADMIN_USERNAME
    main_admin_password_hash = config.ADMIN_PASSWORD_HASH
    if (
        username == main_admin_username
        and main_admin_password_hash
        and verify_password(password, main_admin_password_hash)
    ):
        return {"username": username, "type": "main_admin"}

    admin = crud.it_is_admin(db, username=username)
    if admin:
        if not admin.is_active:
            return None
        if verify_password(password, admin.password):
            return {"username": admin.username, "type": "admin"}

    return None


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if to_encode.get("type") == "main_admin" and "gen" not in to_encode:
        to_encode["gen"] = config.MAIN_ADMIN_AUTH_GENERATION
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(hours=24))
    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, config.JWT_SECRET_KEY, algorithm=ALGORITHM)


def mint_main_admin_token(username: str, generation: str) -> str:
    return create_access_token(
        {"sub": username, "type": "main_admin", "gen": generation},
        expires_delta=timedelta(seconds=config.JWT_ACCESS_TOKEN_EXPIRES),
    )


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db),
    request: Request = None, response: Response = None,
):
    browser = request is not None and request.headers.get(browser_sessions.HEADER) == "1"
    if browser:
        browser_sessions.check_origin(request)
    admin = authenticate_user(db, form_data.username, form_data.password)
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The username or password is incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )

    principal = db.query(PrincipalSecurity).filter_by(username=admin["username"], principal_type=admin["type"]).first()
    if principal and principal.totp_enabled:
        otp = (form_data.client_secret or "").strip()
        secret = dec(principal.totp_secret_encrypted)
        if not secret or not verify_totp(secret, otp):
            # PVN-540: accept a one-time recovery code instead of the TOTP.
            if "-" in otp and _consume_recovery_code(
                db, admin["username"], admin["type"], otp
            ):
                pass
            else:
                raise HTTPException(status_code=401, detail="TOTP code required or invalid")

    if browser:
        return browser_sessions.create(request, response, admin)
    access_token_expires = timedelta(seconds=config.JWT_ACCESS_TOKEN_EXPIRES)
    if admin["type"] == "main_admin":
        access_token = mint_main_admin_token(
            admin["username"], config.MAIN_ADMIN_AUTH_GENERATION
        )
    else:
        access_token = create_access_token(
            data={"sub": admin["username"], "type": admin["type"]},
            expires_delta=access_token_expires,
        )
    return {"access_token": access_token, "token_type": "bearer"}


oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"/api/login", auto_error=False)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db), request: Request = None):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        if token:
            payload = jwt.decode(token, config.JWT_SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["exp"]})
        elif request is not None and "authorization" not in request.headers:
            payload = browser_sessions.current(request)
        else:
            raise credentials_exception

        username: str = payload.get("sub")
        user_type: str = payload.get("type")
        if username is None:
            raise credentials_exception
    except JWTError:
        if not token.startswith(("pvn_", "ovp_")):
            raise credentials_exception
        digest = hashlib.sha256(token.encode()).hexdigest()
        api_token = db.query(ApiToken).filter(ApiToken.token_hash == digest, ApiToken.revoked_at.is_(None)).first()
        now = int(time.time())
        if not api_token or (api_token.expires_at is not None and api_token.expires_at <= now):
            raise credentials_exception
        api_token.last_used_at = now
        db.commit()
        return {"username": api_token.created_by, "type": "main_admin", "auth_kind": "api_token", "scopes": json.loads(api_token.scopes)}
    if user_type == "main_admin":
        if username != config.ADMIN_USERNAME:
            raise credentials_exception
        if payload.get("gen") != config.MAIN_ADMIN_AUTH_GENERATION:
            raise credentials_exception
    elif user_type == "admin":
        admin = crud.get_admin_by_username(db, username)
        if not admin or not admin.is_active:
            raise credentials_exception
    else:
        raise credentials_exception
    actor = {"username": username, "type": user_type}
    if not token:
        actor["session_ref"] = payload["session_ref"]
        request.state.browser_actor = (username, user_type)
    return actor


@router.post("/logout")
def logout(response: Response, request: Request, actor: dict = Depends(get_current_user)):
    if not actor.get("session_ref"):
        raise HTTPException(403, "Browser session required")
    browser_sessions.revoke(actor, actor["session_ref"])
    response.delete_cookie(browser_sessions.COOKIE, path="/", secure=True, httponly=True, samesite="strict")
    return {"success": True}
