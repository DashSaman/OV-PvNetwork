"""Disposable observer fixture. Only the test process and the virtual authenticator participate."""
import asyncio
import importlib.util
import json
import os
from pathlib import Path
import secrets
import shutil
import sys
import tempfile
import time

from webauthn import (
    generate_registration_options, generate_authentication_options, options_to_json,
    verify_registration_response, verify_authentication_response,
)
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria, PublicKeyCredentialDescriptor, UserVerificationRequirement,
)

ORIGIN = "https://observer.example.invalid"
RP = "observer.example.invalid"
REQUIRED = UserVerificationRequirement.REQUIRED


def send(data):
    print(json.dumps(data), flush=True)


def receive():
    return json.loads(input())


def enroll(account, *, expect_cancel=False):
    registration = generate_registration_options(
        rp_id=RP, rp_name="PVNetwork isolated pilot", user_name="synthetic-observer",
        user_id=account, authenticator_selection=AuthenticatorSelectionCriteria(user_verification=REQUIRED),
    )
    send(json.loads(options_to_json(registration)))
    response = receive()
    if expect_cancel:
        if response != {"cancelled": True}:
            raise ValueError("Expected cancelled enrollment")
        return None
    return verify_registration_response(
        credential=response, expected_challenge=registration.challenge, expected_rp_id=RP,
        expected_origin=ORIGIN, require_user_verification=True,
    )


def authenticate(registered, *, expect_cancel=False):
    options = generate_authentication_options(
        rp_id=RP, user_verification=REQUIRED,
        allow_credentials=[PublicKeyCredentialDescriptor(id=registered.credential_id)],
    )
    send(json.loads(options_to_json(options)))
    response = receive()
    if expect_cancel:
        if response != {"cancelled": True}:
            raise ValueError("Expected a cancelled challenge")
        return
    authenticated = verify_authentication_response(
        credential=response, expected_challenge=options.challenge, expected_origin=ORIGIN,
        expected_rp_id=RP, credential_public_key=registered.credential_public_key,
        credential_current_sign_count=registered.sign_count, require_user_verification=True,
    )
    if authenticated.credential_id != registered.credential_id:
        raise ValueError("Unexpected credential")
    registered.sign_count = authenticated.new_sign_count


async def pilot():
    # Use the panel's real recovery claim and API authorization with no network or production configuration.
    from fastapi import Request, Response
    from backend.auth.auth import _consume_recovery_code, get_current_user
    from backend.auth.hash import pwd_context
    from backend.db.engine import SessionLocal, engin
    from backend.db.models import ApiToken, RecoveryCode
    from backend.security_middleware import ApiScopeMiddleware

    # Import the tested router alone. Loading the whole router registry also
    # imports Linux-only service management code on developer machines.
    spec = importlib.util.spec_from_file_location("pilot_security", Path(sys.path[0]) / "backend/routers/security.py")
    security = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(security)
    owner = {"type": "main_admin", "username": "pilot-owner"}
    account = secrets.token_bytes(32)
    observer = "synthetic-observer"
    guard = ApiScopeMiddleware(app=None)
    code = secrets.token_hex(5) + "-" + secrets.token_hex(5)
    try:
        for table in (RecoveryCode.__table__, ApiToken.__table__):
            table.create(engin)
        with SessionLocal() as db:
            db.add(RecoveryCode(username=observer, principal_type="admin", code_hash=pwd_context.hash(code)))
            db.commit()

            async def status(key, method="GET", path="/api/users/"):
                request = Request({"type": "http", "method": method, "path": path,
                                   "headers": [(b"authorization", b"Bearer " + key.encode())]})

                async def endpoint(_request):
                    actor = get_current_user(token=key, db=db)
                    if actor["auth_kind"] != "api_token" or actor["scopes"] != ["users:read"]:
                        raise ValueError("Wrong pilot scope")
                    return Response(status_code=200)

                return (await guard.dispatch(request, endpoint)).status_code

            previous = None
            for round_number, sign_ins in enumerate((2, 1)):
                if round_number:
                    before = db.query(ApiToken).count()
                    cancelled = enroll(account, expect_cancel=True)
                    send({"enrolled": cancelled is not None, "issued": db.query(ApiToken).count() != before,
                          "oldSession": await status(raw)})
                credential = enroll(account)
                if credential.credential_id == previous:
                    raise ValueError("Expected a replacement credential")
                grant = None
                if round_number == 0:
                    authenticate(credential, expect_cancel=True)
                    send({"issued": db.query(ApiToken).count() != 0})
                for _ in range(sign_ins):
                    authenticate(credential)
                    if grant is None:
                        # Only the fixture owner provisions the restricted key. The browser never receives it.
                        grant = (await security.token(security.TokenIn(
                            name=observer, scopes=["users:read"], expires_at=int(time.time()) + 120,
                        ), db, owner)).data
                    raw = grant["token"]
                    send({"verified": True, "read": await status(raw), "write": await status(raw, "POST"),
                          "settings": await status(raw, path="/api/security/")})
                previous = credential.credential_id
                if round_number == 0:
                    if not _consume_recovery_code(db, observer, "admin", code):
                        raise ValueError("Recovery failed")
                    reused = _consume_recovery_code(db, observer, "admin", code)
                await security.revoke(grant["id"], db, owner)
                credential = None
                if round_number == 0:
                    send({"recovered": True, "reused": reused, "oldSession": await status(raw)})
                else:
                    send({"enrolled": credential is not None, "revokedSession": await status(raw)})
    finally:
        engin.dispose()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        # Keep the logger, .env lookup and database fully inside the disposable copy.
        shutil.copytree(Path(__file__).resolve().parents[1] / "backend", root / "backend",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".env*"))
        sys.path.insert(0, work)
        os.environ.update({"ADMIN_USERNAME": "pilot-owner", "ADMIN_PASSWORD_HASH": "disabled",
                           "JWT_SECRET_KEY": secrets.token_urlsafe(48), "DATABASE_URL": "sqlite:///" + str(root / "test.db")})
        try:
            asyncio.run(pilot())
        finally:
            import logging
            logging.shutdown()
