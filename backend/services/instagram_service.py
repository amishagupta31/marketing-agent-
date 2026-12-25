"""Meta / Instagram: OAuth and publishing.

Parity with the production handler (`control-room/api/ig.js`):
  * Facebook Login for Business with `config_id` ("Instagram API with Unified
    Login"), which returns a system-user token that does not expire.
  * `state` is HMAC-signed with the app secret and expires after 15 minutes,
    and is compared in constant time.
  * Reels, stories, carousels and single images, each waiting for Meta to
    finish processing before publishing.

Nothing in this module decides whether a post MAY be published: that is
services/approval_service.py, and it runs first for every caller.
"""
from __future__ import annotations

import asyncio
import hmac
import time
from hashlib import sha256
from typing import Any
from urllib.parse import urlencode

import httpx

from core import config
from core.security import secret_matches

STATE_TTL_SECONDS = 15 * 60


def _graph() -> str:
    return f"https://graph.facebook.com/{config.META_GRAPH_VERSION}"


def _redirect_uri() -> str:
    return config.META_REDIRECT_URI or (config.SITE_URL.rstrip("/") + "/api/ig?action=callback")


def absolute(url: str | None) -> str:
    """Media paths in posts are relative to the Control Room site."""
    if not url:
        return ""
    if url.startswith("http://") or url.startswith("https://"):
        return url
    clean = str(url).lstrip("/")
    if clean.startswith("m/"):
        clean = "media/" + clean[2:]
    return config.SITE_URL.rstrip("/") + "/" + clean


# --------------------------------------------------------------------------
# OAuth state
# --------------------------------------------------------------------------
def _sign(payload: str) -> str:
    return hmac.new(config.META_APP_SECRET.encode(), payload.encode(), sha256).hexdigest()


def make_state(account_id: str, workspace_id: str) -> str:
    expires = int(time.time()) + STATE_TTL_SECONDS
    payload = f"{account_id}.{workspace_id}.{expires}"
    return f"{payload}.{_sign(payload)}"


def verify_state(state: str) -> tuple[str, str] | None:
    """Return (account_id, workspace_id) only for a signed, unexpired state."""
    if not state or not config.META_APP_SECRET:
        return None
    parts = state.split(".")
    if len(parts) != 4:
        return None
    account_id, workspace_id, expires, signature = parts
    if not secret_matches(signature, _sign(f"{account_id}.{workspace_id}.{expires}")):
        return None
    try:
        if int(expires) < int(time.time()):
            return None
    except ValueError:
        return None
    return account_id, workspace_id


def oauth_url(account_id: str, workspace_id: str) -> str:
    params = {
        "client_id": config.META_APP_ID,
        "redirect_uri": _redirect_uri(),
        "response_type": "code",
        "override_default_response_type": "true",
        "display": "popup",
        "state": make_state(account_id, workspace_id),
    }
    if config.META_CONFIG_ID:
        params["config_id"] = config.META_CONFIG_ID
    else:
        params["scope"] = ("instagram_basic,instagram_content_publish,instagram_manage_insights,"
                           "pages_show_list,pages_read_engagement")
    return f"https://www.facebook.com/{config.META_GRAPH_VERSION}/dialog/oauth?{urlencode(params)}"


# --------------------------------------------------------------------------
# Graph helpers
# --------------------------------------------------------------------------
async def _get(client: httpx.AsyncClient, path: str, params: dict[str, Any]) -> dict[str, Any]:
    res = await client.get(f"{_graph()}/{path}", params=params)
    body = res.json()
    if isinstance(body, dict) and body.get("error"):
        raise RuntimeError(body["error"].get("message") or "Instagram error")
    return body


async def _post(client: httpx.AsyncClient, path: str, params: dict[str, Any]) -> dict[str, Any]:
    res = await client.post(f"{_graph()}/{path}", data=params)
    body = res.json()
    if isinstance(body, dict) and body.get("error"):
        raise RuntimeError(body["error"].get("message") or "Instagram error")
    return body


async def exchange_code(code: str) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=30) as client:
        res = await client.get(f"{_graph()}/oauth/access_token", params={
            "client_id": config.META_APP_ID,
            "client_secret": config.META_APP_SECRET,
            "redirect_uri": _redirect_uri(),
            "code": code,
        })
        body = res.json()
    if not body.get("access_token"):
        raise RuntimeError((body.get("error") or {}).get("message") or "Meta sign-in failed")
    return body


async def granted_instagram_accounts(token: str) -> list[dict[str, Any]]:
    """Accounts this login granted: system-user assets first, then Page-linked."""
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            assigned = await _get(client, "me/assigned_instagram_accounts",
                                  {"fields": "id,username", "access_token": token})
            found = [{"id": x["id"], "username": x.get("username", "")} for x in (assigned.get("data") or [])]
            if found:
                return found
        except Exception:
            pass
        try:
            pages = await _get(client, "me/accounts",
                               {"fields": "instagram_business_account{id,username}", "access_token": token})
        except Exception:
            return []
    out = []
    for page in pages.get("data") or []:
        ig = page.get("instagram_business_account")
        if ig:
            out.append({"id": ig["id"], "username": ig.get("username", "")})
    return out


async def get_insights(ig_user_id: str, token: str) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=30) as client:
        return await _get(client, ig_user_id,
                          {"fields": "followers_count,media_count", "access_token": token})


async def _wait_ready(client: httpx.AsyncClient, container_id: str, token: str) -> None:
    for _ in range(25):
        status_body = await _get(client, container_id, {"fields": "status_code", "access_token": token})
        code = status_body.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram could not process the file ({code})")
        await asyncio.sleep(2)
    raise RuntimeError("Instagram is still processing the video; try again in a minute")


# --------------------------------------------------------------------------
# Publishing
# --------------------------------------------------------------------------
async def publish_post(ig_user_id: str, token: str, post: dict[str, Any],
                       *, use_cover: bool) -> dict[str, Any]:
    """Publish one approved post. Mirrors the production media handling."""
    media = post.get("media") or {}
    fmt = str(post.get("format") or "").lower()
    caption = post.get("caption") or ""

    async with httpx.AsyncClient(timeout=180) as client:
        if fmt.startswith("story"):
            src = media.get("src") if media.get("type") == "video" else (media.get("slides") or [None])[0]
            if not src:
                raise RuntimeError("This post has no media to publish")
            key = "video_url" if media.get("type") == "video" else "image_url"
            created = await _post(client, f"{ig_user_id}/media",
                                  {"media_type": "STORIES", key: absolute(src), "access_token": token})
            await _wait_ready(client, created["id"], token)
            creation_id = created["id"]

        elif media.get("type") == "video" and media.get("src"):
            params = {
                "media_type": "REELS",
                "video_url": absolute(media["src"]),
                "caption": caption,
                "share_to_feed": "true",
                "access_token": token,
            }
            if use_cover and (post.get("cover") or {}).get("src"):
                params["cover_url"] = absolute(post["cover"]["src"])
            created = await _post(client, f"{ig_user_id}/media", params)
            await _wait_ready(client, created["id"], token)
            creation_id = created["id"]

        elif len(media.get("slides") or []) > 1:
            children = []
            for slide in media["slides"][:10]:
                is_video = str(slide).lower().endswith(".mp4")
                params = {
                    "is_carousel_item": "true",
                    ("video_url" if is_video else "image_url"): absolute(slide),
                    "access_token": token,
                }
                if is_video:
                    params["media_type"] = "VIDEO"
                child = await _post(client, f"{ig_user_id}/media", params)
                if is_video:
                    await _wait_ready(client, child["id"], token)
                children.append(child["id"])
            created = await _post(client, f"{ig_user_id}/media", {
                "media_type": "CAROUSEL",
                "children": ",".join(children),
                "caption": caption,
                "access_token": token,
            })
            await _wait_ready(client, created["id"], token)
            creation_id = created["id"]

        elif (media.get("slides") or [None])[0]:
            created = await _post(client, f"{ig_user_id}/media", {
                "image_url": absolute(media["slides"][0]),
                "caption": caption,
                "access_token": token,
            })
            await _wait_ready(client, created["id"], token)
            creation_id = created["id"]

        else:
            raise RuntimeError("This post has no media to publish")

        published = await _post(client, f"{ig_user_id}/media_publish",
                                {"creation_id": creation_id, "access_token": token})
        permalink = ""
        try:
            info = await _get(client, published["id"], {"fields": "permalink", "access_token": token})
            permalink = info.get("permalink", "")
        except Exception:
            pass

    return {"id": published["id"], "permalink": permalink, "via": "meta"}
