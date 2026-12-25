"""The publishing approval gate — the production-critical rule.

Nothing reaches Instagram without an approval of that exact version, whoever
asks: the owner, the scheduler, or a retry.
"""
from datetime import datetime, timedelta, timezone

import pytest

from tests.conftest import as_user

IST = timezone(timedelta(hours=5, minutes=30))
# A time that is in the past but inside the 36-hour publishing window.
DUE_DATE = (datetime.now(IST) - timedelta(hours=2)).strftime("%Y-%m-%d")
DUE_TIME = (datetime.now(IST) - timedelta(hours=2)).strftime("%I:%M %p").lstrip("0").lower()

CRON = {"x-cron-secret": "test-cron-secret"}


@pytest.fixture
def people(db):
    return {
        "owner": db.member("owner@gomax.test", "owner", "Sharad"),
        "team": db.member("team@gomax.test", "team", "Kanak"),
    }


@pytest.fixture
def post(db):
    db.doc("meta", "accounts", {"list": [
        {"id": "main", "business": "gomax", "handle": "@gomax", "connected": True,
         "postedBy": "claude", "provider": "meta"},
    ]})
    db.tables["ig_connections"].append(
        {"account_id": "main", "ig_user_id": "17841400000", "username": "gomax", "token": "ig-token"})
    db.doc("posts", "p1", {
        "title": "Reel", "version": 3, "status": "ready", "business": "gomax",
        "accounts": ["main"], "date": DUE_DATE, "time": DUE_TIME,
        "media": {"type": "video", "src": "media/reel.mp4"},
        "caption": "Hello",
    })
    return "p1"


@pytest.fixture
def sent(monkeypatch):
    """Capture what would have gone to Instagram. Nothing leaves the process."""
    calls = []

    async def fake_publish(ig_user_id, token, post, *, use_cover):
        calls.append({"ig_user_id": ig_user_id, "post": post["title"], "cover": use_cover})
        return {"id": "ig-post-1", "permalink": "https://instagram.com/p/1", "via": "meta"}

    import services.instagram_service as meta
    import services.publishing_service as publishing
    monkeypatch.setattr(meta, "publish_post", fake_publish)
    monkeypatch.setattr(publishing.meta, "publish_post", fake_publish)
    return calls


def approve(db, post_id, version, decision="yes"):
    db.doc("approvals", post_id, {"decision": decision, "version": version})


# --------------------------------------------------------------------------
# The gate
# --------------------------------------------------------------------------
def test_approved_current_version_publishes(client, db, people, post, sent):
    approve(db, post, 3)
    as_user(client, people["owner"])
    res = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert res.status_code == 200, res.text
    assert res.json()["permalink"] == "https://instagram.com/p/1"
    assert len(sent) == 1
    published = db.get_doc("posts", post)["published"]["main"]
    assert published["version"] == 3 and published["by"] == "Sharad"


def test_a_post_with_no_approval_is_refused(client, db, people, post, sent):
    as_user(client, people["owner"])
    res = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert res.status_code == 409
    assert "not been approved" in res.json()["detail"]
    assert sent == []


def test_a_refused_decision_is_not_a_publish(client, db, people, post, sent):
    approve(db, post, 3, decision="no")
    as_user(client, people["owner"])
    assert client.post("/api/ig/publish", json={"postId": post, "account": "main"}).status_code == 409
    assert sent == []


def test_a_stale_approval_is_refused(client, db, people, post, sent):
    approve(db, post, 2)          # approved v2, the post is now v3
    as_user(client, people["owner"])
    res = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert res.status_code == 409
    assert "needs approving again" in res.json()["detail"]
    assert sent == []


def test_a_post_edited_after_approval_is_refused(client, db, people, post, sent):
    approve(db, post, 3)
    db.get_doc("posts", post)["version"] = 4          # a new version after approval
    as_user(client, people["owner"])
    assert client.post("/api/ig/publish", json={"postId": post, "account": "main"}).status_code == 409
    assert sent == []


def test_an_unknown_post_is_a_404(client, db, people, sent):
    as_user(client, people["owner"])
    assert client.post("/api/ig/publish", json={"postId": "nope", "account": "main"}).status_code == 404


def test_a_post_not_set_for_that_account_is_refused(client, db, people, post, sent):
    approve(db, post, 3)
    db.get_doc("posts", post)["accounts"] = ["other"]
    as_user(client, people["owner"])
    assert client.post("/api/ig/publish", json={"postId": post, "account": "main"}).status_code == 409
    assert sent == []


def test_another_workspace_cannot_publish_this_post(client, db, people, post, sent):
    approve(db, post, 3)
    as_user(client, people["owner"])
    res = client.post("/api/ig/publish",
                      json={"postId": post, "account": "main", "workspace_id": "mehshafa"})
    assert res.status_code == 403
    assert sent == []


def test_an_archived_post_is_refused(client, db, people, post, sent):
    approve(db, post, 3)
    db.get_doc("posts", post)["status"] = "archived"
    as_user(client, people["owner"])
    assert client.post("/api/ig/publish", json={"postId": post, "account": "main"}).status_code == 409


# --------------------------------------------------------------------------
# Who may ask
# --------------------------------------------------------------------------
def test_a_team_member_cannot_publish(client, db, people, post, sent):
    approve(db, post, 3)
    as_user(client, people["team"])
    res = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert res.status_code == 403
    assert "owner" in res.json()["detail"]
    assert sent == []


def test_an_unauthenticated_publish_is_rejected(client, db, post, sent):
    approve(db, post, 3)
    assert client.post("/api/ig/publish", json={"postId": post, "account": "main"}).status_code == 401
    assert sent == []


def test_a_wrong_cron_secret_cannot_publish(client, db, post, sent):
    approve(db, post, 3)
    res = client.post("/api/ig/publish", json={"postId": post, "account": "main"},
                      headers={"x-cron-secret": "guess"})
    assert res.status_code == 401
    assert sent == []


def test_an_empty_cron_secret_never_matches(client, db, post, sent, monkeypatch):
    import core.config as config
    monkeypatch.setattr(config, "CRON_SECRET", "")
    approve(db, post, 3)
    assert client.post("/api/ig/due", headers={"x-cron-secret": ""}).status_code == 403
    assert sent == []


# --------------------------------------------------------------------------
# The scheduler takes the same gate
# --------------------------------------------------------------------------
def test_the_scheduler_publishes_only_approved_due_posts(client, db, post, sent):
    approve(db, post, 3)
    db.doc("posts", "p2", {
        "title": "Unapproved", "version": 1, "status": "ready", "accounts": ["main"],
        "date": DUE_DATE, "time": DUE_TIME, "media": {"type": "video", "src": "media/x.mp4"},
    })
    res = client.post("/api/ig/due", headers=CRON)
    assert res.status_code == 200
    body = res.json()
    assert [d["post"] for d in body["done"]] == ["p1"]
    assert len(sent) == 1
    assert db.get_doc("posts", "p2").get("published") is None


def test_the_scheduler_skips_posts_that_are_not_due_yet(client, db, post, sent):
    approve(db, post, 3)
    db.get_doc("posts", post)["date"] = "2099-01-01"
    res = client.post("/api/ig/due", headers=CRON)
    assert res.json()["done"] == []
    assert sent == []


def test_the_scheduler_records_the_machine_as_the_publisher(client, db, post, sent):
    approve(db, post, 3)
    client.post("/api/ig/due", headers=CRON)
    assert db.get_doc("posts", post)["published"]["main"]["by"] == "Claude (scheduled)"


# --------------------------------------------------------------------------
# Duplicates, retries and recovery
# --------------------------------------------------------------------------
def test_publishing_twice_does_not_send_twice(client, db, people, post, sent):
    approve(db, post, 3)
    as_user(client, people["owner"])
    first = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    second = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert first.status_code == second.status_code == 200
    assert second.json().get("already") is True
    assert len(sent) == 1


def test_a_live_claim_blocks_a_second_publisher(client, db, people, post, sent):
    approve(db, post, 3)
    db.get_doc("posts", post)["publishing"] = {"main": {"at": "now", "version": 3}}
    as_user(client, people["owner"])
    res = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert res.status_code == 409
    assert "already being published" in res.json()["detail"]
    assert sent == []


def test_a_failed_publish_releases_the_claim_and_can_be_retried(client, db, people, post, monkeypatch):
    approve(db, post, 3)
    calls = []

    async def failing(ig_user_id, token, post_doc, *, use_cover):
        calls.append(1)
        raise RuntimeError("Instagram could not process the file (ERROR)")

    import services.publishing_service as publishing
    monkeypatch.setattr(publishing.meta, "publish_post", failing)

    as_user(client, people["owner"])
    first = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert first.status_code == 502
    assert (db.get_doc("posts", post).get("publishing") or {}).get("main") is None

    second = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert second.status_code == 502          # fails again, but it was allowed to try
    assert len(calls) == 2


def test_a_retry_after_failure_still_needs_the_approval(client, db, people, post, sent):
    approve(db, post, 3)
    db.doc("approvals", post, {"decision": "no", "version": 3})   # owner changed their mind
    as_user(client, people["owner"])
    assert client.post("/api/ig/publish", json={"postId": post, "account": "main"}).status_code == 409
    assert sent == []


def test_publishing_without_the_database_lock_is_refused(client, db, people, post, sent):
    approve(db, post, 3)
    db.rpcs.pop("claim_publish")
    as_user(client, people["owner"])
    res = client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert res.status_code == 503
    assert "publish lock" in res.json()["detail"]
    assert sent == []


# --------------------------------------------------------------------------
# Cover approval
# --------------------------------------------------------------------------
def test_an_unapproved_cover_is_not_used(client, db, people, post, sent):
    approve(db, post, 3)
    db.get_doc("posts", post)["cover"] = {"src": "media/cover.jpg"}
    as_user(client, people["owner"])
    client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert sent[0]["cover"] is False


def test_an_approved_cover_is_used(client, db, people, post, sent):
    approve(db, post, 3)
    db.get_doc("posts", post)["cover"] = {"src": "media/cover.jpg"}
    db.doc("approvals", post + "__cover", {"decision": "yes"})
    as_user(client, people["owner"])
    client.post("/api/ig/publish", json={"postId": post, "account": "main"})
    assert sent[0]["cover"] is True
