from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Any
from services.supabase_service import get_service_client

router = APIRouter(prefix="/api/data", tags=["data"])
bearer = HTTPBearer()


def _auth(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    sb = get_service_client()
    res = sb.auth.get_user(creds.credentials)
    if not res or not res.user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return creds.credentials


class UpsertBody(BaseModel):
    data: dict[str, Any]


class MergeBody(BaseModel):
    collection: str
    id: str
    patch: dict[str, Any]


@router.get("/{collection}")
async def get_collection(collection: str, token: str = Depends(_auth)):
    sb = get_service_client()
    res = sb.table("docs").select("id,data").eq("collection", collection).execute()
    rows = res.data or []
    return [{"id": r["id"], **(r["data"] or {})} for r in rows]


@router.put("/{collection}/{id}")
async def upsert_doc(collection: str, id: str, body: UpsertBody, token: str = Depends(_auth)):
    sb = get_service_client()
    sb.table("docs").upsert({"collection": collection, "id": id, "data": body.data}).execute()
    return {"ok": True}


@router.delete("/{collection}/{id}")
async def delete_doc(collection: str, id: str, token: str = Depends(_auth)):
    sb = get_service_client()
    sb.table("docs").delete().eq("collection", collection).eq("id", id).execute()
    return {"ok": True}


@router.post("/rpc/merge")
async def merge_doc(body: MergeBody, token: str = Depends(_auth)):
    sb = get_service_client()
    sb.rpc("doc_merge", {"c": body.collection, "i": body.id, "patch": body.patch}).execute()
    return {"ok": True}


@router.get("/meta/{id}")
async def get_meta(id: str, token: str = Depends(_auth)):
    sb = get_service_client()
    res = sb.table("docs").select("data").eq("collection", "meta").eq("id", id).single().execute()
    return res.data or {}
