"""Minimal HMAC-signed bearer tokens for development.

Deliberately tiny and stdlib-only — real OIDC is a later phase. A token
is `base64(user_id:org_id).base64(hmac_sha256)`. Tamper-evident, stateless,
good enough to carry tenant context through the demo.
"""

import base64
import hashlib
import hmac
from dataclasses import dataclass
from uuid import UUID

from src.config import get_settings


@dataclass(frozen=True)
class Principal:
    user_id: UUID
    org_id: UUID


def _sign(payload: bytes) -> str:
    secret = get_settings().dev_auth_secret.encode()
    digest = hmac.new(secret, payload, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode()


def mint_token(principal: Principal) -> str:
    payload = f"{principal.user_id}:{principal.org_id}".encode()
    body = base64.urlsafe_b64encode(payload).decode()
    return f"{body}.{_sign(payload)}"


def verify_token(token: str) -> Principal | None:
    try:
        body, sig = token.split(".", 1)
        payload = base64.urlsafe_b64decode(body.encode())
    except (ValueError, Exception):
        return None
    if not hmac.compare_digest(sig, _sign(payload)):
        return None
    try:
        user_str, org_str = payload.decode().split(":", 1)
        return Principal(user_id=UUID(user_str), org_id=UUID(org_str))
    except ValueError:
        return None
