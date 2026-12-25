"""Session cookies.

The browser never holds a refresh token in JavaScript-reachable storage: both
tokens are HttpOnly cookies set by this backend. The Next.js frontend reaches
the backend on its own origin (next.config.ts rewrites /api/* to BACKEND_URL),
so SameSite=Lax first-party cookies are enough and no token is exposed to
page scripts or to an XSS payload.
"""
from __future__ import annotations

from fastapi import Response

from core import config


def set_session(response: Response, access_token: str, refresh_token: str | None) -> None:
    response.set_cookie(
        config.ACCESS_COOKIE, access_token,
        max_age=config.ACCESS_COOKIE_MAX_AGE, httponly=True,
        secure=config.COOKIE_SECURE, samesite=config.COOKIE_SAMESITE,
        domain=config.COOKIE_DOMAIN, path="/",
    )
    if refresh_token:
        response.set_cookie(
            config.REFRESH_COOKIE, refresh_token,
            max_age=config.REFRESH_COOKIE_MAX_AGE, httponly=True,
            secure=config.COOKIE_SECURE, samesite=config.COOKIE_SAMESITE,
            domain=config.COOKIE_DOMAIN, path="/",
        )


def clear_session(response: Response) -> None:
    for name in (config.ACCESS_COOKIE, config.REFRESH_COOKIE):
        response.delete_cookie(name, domain=config.COOKIE_DOMAIN, path="/")
