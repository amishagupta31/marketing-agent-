import os
from supabase import create_client, Client
from functools import lru_cache


@lru_cache(maxsize=1)
def get_service_client() -> Client:
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_SERVICE_KEY"]
    return create_client(url, key)


async def get_collection(collection: str) -> list[dict]:
    sb = get_service_client()
    res = sb.from_("docs").select("id,data").eq("collection", collection).execute()
    return [{"id": r["id"], **r["data"]} for r in (res.data or [])]


async def upsert_doc(collection: str, doc_id: str, data: dict) -> None:
    sb = get_service_client()
    sb.from_("docs").upsert({"collection": collection, "id": doc_id, "data": data}).execute()


async def merge_doc(collection: str, doc_id: str, patch: dict) -> None:
    sb = get_service_client()
    sb.rpc("doc_merge", {"c": collection, "i": doc_id, "patch": patch}).execute()


async def get_members() -> list[dict]:
    sb = get_service_client()
    res = sb.from_("members").select("*").execute()
    return res.data or []


async def add_member(email: str, role: str, name: str) -> None:
    sb = get_service_client()
    sb.from_("members").insert({"email": email.lower(), "role": role, "name": name}).execute()


async def verify_token(token: str) -> dict | None:
    """Verify a Supabase JWT and return the user payload."""
    sb = get_service_client()
    try:
        res = sb.auth.get_user(token)
        return {"id": res.user.id, "email": res.user.email} if res.user else None
    except Exception:
        return None
