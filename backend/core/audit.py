"""Security logging. Records who was denied what — never a secret or a token."""
from __future__ import annotations

import logging

log = logging.getLogger("gomax.audit")


def _actor(principal) -> str:
    if principal is None:
        return "anonymous"
    kind = getattr(principal, "kind", "user")
    if kind == "machine":
        return f"machine:{getattr(principal, 'name', 'unknown')}"
    return f"user:{getattr(principal, 'user_id', '?')}:{getattr(principal, 'role', None) or 'none'}"


def denied(principal, action: str, resource: str = "", reason: str = "") -> None:
    log.warning("DENY %s action=%s resource=%s reason=%s", _actor(principal), action, resource, reason)


def allowed(principal, action: str, resource: str = "") -> None:
    log.info("ALLOW %s action=%s resource=%s", _actor(principal), action, resource)
