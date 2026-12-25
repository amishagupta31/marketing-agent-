"""The document API.

These handlers use the Supabase service key, which bypasses row-level
security, so EVERY one of them must re-apply the same rule RLS applies:

    read   -> an active member                       (public.is_member)
    write  -> an active member, and for approvals,
              aiApprovals, fixApprovals and meta/goal
              the owner                              (public.can_write)

That is the gap this module used to have: it verified a token and then wrote
with the service key, so anyone with a Supabase login of this project —
member or not — could read and write every collection, approvals included.
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

from core import audit
from core.permissions import (
    P_DATA_READ,
    is_forbidden_collection,
    required_permission_for_write,
)
from core.validation import clean_collection, clean_doc_id
from dependencies.auth import Principal, require_member
from services.supabase_service import get_service_client

router = APIRouter(prefix="/api/data", tags=["data"])


class UpsertBody(BaseModel):
    data: dict[str, Any]


class MergeBody(BaseModel):
    collection: str
    id: str
    patch: dict[str, Any]


def _authorize(request: Request, principal: Principal, collection: str,
               doc_id: str | None, write: bool) -> None:
    """The single check every handler below goes through."""
    if is_forbidden_collection(collection):
        audit.denied(principal, "data:" + ("write" if write else "read"),
                     f"{collection}/{doc_id or ''}", "collection not available through this API")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="That collection is not available through this API.")

    permission = required_permission_for_write(collection, doc_id) if write else P_DATA_READ
    if not principal.can(permission):
        audit.denied(principal, permission, f"{collection}/{doc_id or ''}", "permission denied")
        detail = ("Only the owner can change that." if write
                  else "You don't have permission to read that.")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


@router.get("/{collection}")
async def get_collection(collection: str, request: Request,
                         principal: Principal = Depends(require_member)):
    collection = clean_collection(collection)
    _authorize(request, principal, collection, None, write=False)
    sb = get_service_client()
    res = sb.table("docs").select("id,data").eq("collection", collection).execute()
    return [{"id": r["id"], **(r.get("data") or {})} for r in (res.data or [])]


@router.get("/meta/{id}")
async def get_meta(id: str, request: Request, principal: Principal = Depends(require_member)):
    doc_id = clean_doc_id(id)
    _authorize(request, principal, "meta", doc_id, write=False)
    sb = get_service_client()
    res = sb.table("docs").select("data").eq("collection", "meta").eq("id", doc_id).limit(1).execute()
    rows = res.data or []
    return rows[0] if rows else {}


@router.put("/{collection}/{id}")
async def upsert_doc(collection: str, id: str, body: UpsertBody, request: Request,
                     principal: Principal = Depends(require_member)):
    collection, doc_id = clean_collection(collection), clean_doc_id(id)
    _authorize(request, principal, collection, doc_id, write=True)
    sb = get_service_client()
    sb.table("docs").upsert({"collection": collection, "id": doc_id, "data": body.data}).execute()
    audit.allowed(principal, "data:write", f"{collection}/{doc_id}")
    return {"ok": True}


@router.delete("/{collection}/{id}")
async def delete_doc(collection: str, id: str, request: Request,
                     principal: Principal = Depends(require_member)):
    collection, doc_id = clean_collection(collection), clean_doc_id(id)
    _authorize(request, principal, collection, doc_id, write=True)
    sb = get_service_client()
    sb.table("docs").delete().eq("collection", collection).eq("id", doc_id).execute()
    audit.allowed(principal, "data:delete", f"{collection}/{doc_id}")
    return {"ok": True}


@router.post("/rpc/merge")
async def merge_doc(body: MergeBody, request: Request,
                    principal: Principal = Depends(require_member)):
    collection, doc_id = clean_collection(body.collection), clean_doc_id(body.id)
    _authorize(request, principal, collection, doc_id, write=True)
    sb = get_service_client()
    sb.rpc("doc_merge", {"c": collection, "i": doc_id, "patch": body.patch}).execute()
    audit.allowed(principal, "data:merge", f"{collection}/{doc_id}")
    return {"ok": True}
