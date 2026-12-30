"""Keep pre-rotation installations readable until a staged key change is applied."""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken


def field_cipher(signing_secret, field_key=None):
    if field_key is not None:
        # A malformed explicit key must never silently select the old key.
        if not field_key or field_key == signing_secret:
            raise ValueError("An independent field key is required")
        return Fernet(field_key.encode("ascii"))
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(signing_secret.encode()).digest()))


def _f():
    # Offline rehearsals use field_cipher without loading the local panel's .env.
    from backend.config import config

    key = config.PVNETWORK_FIELD_KEY
    return field_cipher(config.JWT_SECRET_KEY, key.get_secret_value() if key is not None else None)


def encrypt_secret(v):
    return _f().encrypt(v.encode()).decode()


def decrypt_secret(v):
    if not v:
        return None
    try:
        return _f().decrypt(v.encode()).decode()
    except InvalidToken:
        return None
