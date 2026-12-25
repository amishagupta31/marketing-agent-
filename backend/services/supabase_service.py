"""Supabase clients and the small set of database helpers shared by routers.

Two clients, on purpose:
  * the service client — bypasses RLS, used for reads and writes the backend
    has already authorized itself (dependencies/auth.py). Never reachable
    without passing that authorization.
  * the auth client — the publishable/anon key, used for the user-facing auth
    calls (sign in, refresh, recovery e-mail) so that Supabase applies its own
    rate limits and the service key is never used to mint user sessions.
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from supabase import Client, create_client

from core import config


@lru_cache(maxsize=1)
def get_service_client() -> Client:
    url = config.SUPABASE_URL or os.environ["SUPABASE_URL"]
    key = config.SUPABASE_SERVICE_KEY or os.environ["SUPABASE_SERVICE_KEY"]
    return create_client(url, key)


@lru_cache(maxsize=1)
def get_auth_client() -> Client:
    """Client for user authentication. Falls back to the service key only if
    no anon key is configured (older deployments), never for data access."""
    url = config.SUPABASE_URL or os.environ["SUPABASE_URL"]
    key = config.SUPABASE_ANON_KEY or config.SUPABASE_SERVICE_KEY or os.environ["SUPABASE_SERVICE_KEY"]
    return create_client(url, key)


# --- document helpers (service role; callers must authorize first) --------
async def get_collection(collection: str) -> list[dict[str, Any]]:
    sb = get_service_client()
    res = sb.table("docs").select("id,data").eq("collection", collection).execute()
    return [{"id": r["id"], **(r.get("data") or {})} for r in (res.data or [])]


async def upsert_doc(collection: str, doc_id: str, data: dict) -> None:
    sb = get_service_client()
    sb.table("docs").upsert({"collection": collection, "id": doc_id, "data": data}).execute()


async def merge_doc(collection: str, doc_id: str, patch: dict) -> None:
    sb = get_service_client()
    sb.rpc("doc_merge", {"c": collection, "i": doc_id, "patch": patch}).execute()


async def get_doc(collection: str, doc_id: str) -> dict[str, Any] | None:
    sb = get_service_client()
    res = sb.table("docs").select("data").eq("collection", collection).eq("id", doc_id).limit(1).execute()
    rows = res.data or []
    return (rows[0].get("data") or {}) if rows else None
