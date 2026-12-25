"""Cryptographic verification of identities and machine credentials.

Rules this module exists to enforce:
  * An access token is never trusted until its signature has been verified.
  * A machine secret is compared in constant time.
  * No token, secret or password is ever logged.
"""
from __future__ import annotations

import hmac
import logging
import time
from typing import Any

import httpx
import jwt
from jwt import PyJWKClient

from core import config

log = logging.getLogger("gomax.security")

_JWKS_CLIENT: PyJWKClient | None = None
_JWKS_FAILED_AT: float = 0.0
_JWKS_RETRY_SECONDS = 60.0


class VerifiedIdentity:
    """A Supabase end user whose access token has been cryptographically verified."""

    __slots__ = ("id", "email", "claims", "token")

    def __init__(self, user_id: str, email: str, claims: dict[str, Any], token: str):
        self.id = user_id
        self.email = (email or "").lower()
        self.claims = claims
        self.token = token

    def __repr__(self) -> str:  # never print the token
        return f"VerifiedIdentity(id={self.id!r})"


def _jwks_client() -> PyJWKClient | None:
    """JWKS client for asymmetric (ES256/RS256) Supabase projects, cached."""
    global _JWKS_CLIENT, _JWKS_FAILED_AT
    if _JWKS_CLIENT is not None:
        return _JWKS_CLIENT
    if not config.SUPABASE_URL:
        return None
    if time.monotonic() - _JWKS_FAILED_AT < _JWKS_RETRY_SECONDS:
        return None
    try:
        _JWKS_CLIENT = PyJWKClient(
            config.SUPABASE_URL.rstrip("/") + "/auth/v1/.well-known/jwks.json",
            cache_keys=True,
            lifespan=600,
        )
        return _JWKS_CLIENT
    except Exception as exc:  # network or malformed JWKS
        _JWKS_FAILED_AT = time.monotonic()
        log.warning("JWKS unavailable, falling back to the Auth API: %s", type(exc).__name__)
        return None


def _claims_to_identity(claims: dict[str, Any], token: str) -> VerifiedIdentity | None:
    user_id = claims.get("sub")
    if not user_id:
        return None
    email = claims.get("email") or (claims.get("user_metadata") or {}).get("email") or ""
    return VerifiedIdentity(str(user_id), str(email), claims, token)


def _verify_locally(token: str) -> VerifiedIdentity | None:
    """Verify the signature without a network round trip where possible."""
    try:
        header = jwt.get_unverified_header(token)
    except Exception:
        return None
    alg = header.get("alg", "")

    if alg in ("RS256", "ES256"):
        client = _jwks_client()
        if client is None:
            return None
        try:
            key = client.get_signing_key_from_jwt(token).key
            claims = jwt.decode(token, key, algorithms=[alg], audience="authenticated")
        except jwt.PyJWTError:
            return None
        except Exception as exc:
            log.warning("JWKS verification error: %s", type(exc).__name__)
            return None
        return _claims_to_identity(claims, token)

    if alg == "HS256" and config.SUPABASE_JWT_SECRET:
        try:
            claims = jwt.decode(token, config.SUPABASE_JWT_SECRET, algorithms=["HS256"], audience="authenticated")
        except jwt.PyJWTError:
            return None
        return _claims_to_identity(claims, token)

    return None


def _verify_remotely(token: str) -> VerifiedIdentity | None:
    """Ask Supabase Auth to verify the token (also catches revoked sessions)."""
    if not config.SUPABASE_URL:
        return None
    key = config.SUPABASE_ANON_KEY or config.SUPABASE_SERVICE_KEY
    if not key:
        return None
    try:
        res = httpx.get(
            config.SUPABASE_URL.rstrip("/") + "/auth/v1/user",
            headers={"apikey": key, "Authorization": "Bearer " + token},
            timeout=10,
        )
    except httpx.HTTPError as exc:
        log.warning("Auth API unreachable: %s", type(exc).__name__)
        return None
    if res.status_code != 200:
        return None
    body = res.json()
    user_id = body.get("id")
    if not user_id:
        return None
    return VerifiedIdentity(str(user_id), str(body.get("email") or ""), body, token)


def verify_access_token(token: str) -> VerifiedIdentity | None:
    """Verify a Supabase access token. Returns None for anything unverified.

    Local signature verification first (no round trip); the Auth API is the
    fallback and is itself authoritative. A payload is never read before its
    signature has been checked by one of the two.
    """
    if not token or token.count(".") != 2:
        return None
    return _verify_locally(token) or _verify_remotely(token)


def secret_matches(provided: str | None, expected: str | None) -> bool:
    """Constant-time comparison for machine secrets. Empty never matches."""
    if not provided or not expected:
        return False
    return hmac.compare_digest(str(provided), str(expected))
