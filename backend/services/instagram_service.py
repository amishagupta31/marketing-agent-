import os
import httpx
from typing import Any

GRAPH = f"https://graph.facebook.com/{os.environ.get('META_GRAPH_VERSION', 'v23.0')}"
APP_ID = os.environ.get("META_APP_ID", "")
APP_SECRET = os.environ.get("META_APP_SECRET", "")
REDIRECT_URI = os.environ.get("META_REDIRECT_URI", "")


def oauth_url(account_id: str, workspace_id: str) -> str:
    state = f"{account_id}:{workspace_id}"
    return (
        f"https://www.facebook.com/dialog/oauth"
        f"?client_id={APP_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope=instagram_basic,instagram_content_publish,instagram_manage_insights,pages_show_list,pages_read_engagement"
        f"&state={state}"
        f"&response_type=code"
    )


async def exchange_code(code: str) -> dict[str, Any]:
    async with httpx.AsyncClient() as client:
        r = await client.get(
            f"{GRAPH}/oauth/access_token",
            params={
                "client_id": APP_ID,
                "client_secret": APP_SECRET,
                "redirect_uri": REDIRECT_URI,
                "code": code,
            },
        )
        r.raise_for_status()
        return r.json()


async def get_ig_accounts(access_token: str) -> list[dict[str, Any]]:
    async with httpx.AsyncClient() as client:
        pages = await client.get(
            f"{GRAPH}/me/accounts",
            params={"access_token": access_token, "fields": "id,name,instagram_business_account{id,username,name,followers_count}"},
        )
        pages.raise_for_status()
        return pages.json().get("data", [])


async def publish_reel(ig_user_id: str, access_token: str, video_url: str, caption: str) -> dict[str, Any]:
    async with httpx.AsyncClient(timeout=120) as client:
        # Step 1: Create container
        container = await client.post(
            f"{GRAPH}/{ig_user_id}/media",
            params={
                "media_type": "REELS",
                "video_url": video_url,
                "caption": caption,
                "access_token": access_token,
            },
        )
        container.raise_for_status()
        container_id = container.json()["id"]

        # Step 2: Publish
        publish = await client.post(
            f"{GRAPH}/{ig_user_id}/media_publish",
            params={"creation_id": container_id, "access_token": access_token},
        )
        publish.raise_for_status()
        return publish.json()


async def get_insights(ig_user_id: str, access_token: str) -> dict[str, Any]:
    async with httpx.AsyncClient() as client:
        r = await client.get(
            f"{GRAPH}/{ig_user_id}",
            params={
                "fields": "followers_count,media_count,profile_views",
                "access_token": access_token,
            },
        )
        r.raise_for_status()
        return r.json()
