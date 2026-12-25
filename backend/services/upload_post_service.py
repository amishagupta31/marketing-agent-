"""Upload-Post: the provider the connected GoMax accounts use today.

Kept working exactly as `control-room/api/ig.js` has it, because accounts
whose `provider` is "uploadpost" in `meta/accounts` publish through it right
now. It is removed only after every such account has been migrated to Meta's
own login and that has been verified (see
docs/migration/INSTAGRAM_MIGRATION_REPORT.md).
"""
from __future__ import annotations

from typing import Any

import httpx

from core import config
from services.instagram_service import absolute

BASE = "https://api.upload-post.com"


def _headers() -> dict[str, str]:
    return {"Authorization": "Apikey " + config.UPLOAD_POST_API_KEY}


def user_name(account_id: str) -> str:
    return "cr-" + account_id


async def _json(method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=60) as client:
        res = await client.request(
            method, BASE + path,
            headers={**_headers(), **({"Content-Type": "application/json"} if body else {})},
            json=body,
        )
    try:
        data = res.json()
    except Exception:
        data = {}
    if res.status_code >= 400 and res.status_code != 409:
        raise RuntimeError(data.get("message") or data.get("error") or f"Upload-Post {res.status_code}")
    return data


async def connect_url(account_id: str) -> str:
    """One-time link the owner opens to connect the account at Upload-Post."""
    try:
        await _json("POST", "/api/uploadposts/users",
                    {"username": user_name(account_id), "display_name": account_id})
    except RuntimeError:
        pass  # already exists
    data = await _json("POST", "/api/uploadposts/users/generate-jwt", {"username": user_name(account_id)})
    return data.get("access_url", "")


async def check(account_id: str) -> dict[str, Any]:
    data = await _json("GET", f"/api/uploadposts/users/{user_name(account_id)}")
    profile = data.get("profile") or data.get("user") or data
    instagram = (profile.get("social_accounts") or {}).get("instagram")
    handle = ""
    if instagram:
        handle = instagram.get("username") or instagram.get("handle") or instagram.get("display_name") or ""
    return {"connected": bool(instagram), "handle": handle}


async def publish_post(account_id: str, post: dict[str, Any], *, use_cover: bool) -> dict[str, Any]:
    media = post.get("media") or {}
    fmt = str(post.get("format") or "").lower()
    fields: list[tuple[str, str]] = [
        ("user", user_name(account_id)),
        ("platform[]", "instagram"),
        ("title", post.get("caption") or ""),
        ("is_ai_generated", "true"),
        ("async_upload", "true"),
    ]

    if media.get("type") == "video" and media.get("src"):
        path = "/api/upload"
        fields.append(("video", absolute(media["src"])))
        if fmt.startswith("story"):
            fields.append(("media_type", "STORIES"))
        if use_cover and (post.get("cover") or {}).get("src"):
            fields.append(("cover_url", absolute(post["cover"]["src"])))
    elif media.get("slides"):
        path = "/api/upload_photos"
        for slide in media["slides"][:10]:
            fields.append(("photos[]", absolute(slide)))
        if fmt.startswith("story"):
            fields.append(("media_type", "STORIES"))
    else:
        raise RuntimeError("This post has no media to publish")

    async with httpx.AsyncClient(timeout=180) as client:
        res = await client.post(BASE + path, headers=_headers(), data=fields)
    try:
        data = res.json()
    except Exception:
        data = {}
    if res.status_code >= 400 or data.get("success") is False:
        why = data.get("message") or data.get("error") or f"Upload-Post {res.status_code}"
        if res.status_code == 429:
            why += " (free plan: this month's uploads are used up)"
        raise RuntimeError(why)

    instagram = (data.get("results") or {}).get("instagram") or {}
    return {
        "id": instagram.get("post_id") or data.get("request_id") or data.get("job_id") or "",
        "permalink": instagram.get("url", ""),
        "requestId": data.get("request_id", ""),
        "via": "upload-post",
    }
