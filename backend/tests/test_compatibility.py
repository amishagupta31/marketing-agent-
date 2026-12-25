"""Regression: existing consumers keep working.

The Control Room, the repo's scripts and the scheduler all talk to these
URLs. Cookies are the browser's way in; the Authorization header stays
supported for everything else.
"""
import pytest

from tests.conftest import as_user


@pytest.fixture
def people(db):
    return {
        "owner": db.member("owner@gomax.test", "owner", "Sharad"),
        "team": db.member("team@gomax.test", "team", "Kanak"),
    }


def bearer(user_id):
    return {"Authorization": f"Bearer access:{user_id}"}


def test_a_bearer_header_still_authenticates(client, people, db):
    db.doc("posts", "p1", {"title": "Reel"})
    res = client.get("/api/data/posts", headers=bearer(people["team"]))
    assert res.status_code == 200
    assert res.json() == [{"id": "p1", "title": "Reel"}]


def test_a_bearer_header_carries_the_same_role_limits(client, people):
    res = client.put("/api/data/approvals/p1", json={"data": {"decision": "yes"}},
                     headers=bearer(people["team"]))
    assert res.status_code == 403


def test_the_cookie_wins_over_a_stale_header(client, people):
    as_user(client, people["owner"])
    res = client.get("/api/auth/me", headers={"Authorization": "Bearer access:gone"})
    assert res.status_code == 200
    assert res.json()["role"] == "owner"


def test_collection_shape_is_unchanged(client, people, db):
    db.doc("posts", "p1", {"title": "Reel", "version": 2})
    as_user(client, people["team"])
    assert client.get("/api/data/posts").json() == [{"id": "p1", "title": "Reel", "version": 2}]


def test_meta_shape_is_unchanged(client, people, db):
    db.doc("meta", "agent", {"working": [], "lastNote": "ready"})
    as_user(client, people["team"])
    assert client.get("/api/data/meta/agent").json() == {"data": {"working": [], "lastNote": "ready"}}


def test_a_missing_meta_document_is_an_empty_object(client, people):
    as_user(client, people["team"])
    assert client.get("/api/data/meta/nothing").json() == {}


def test_merge_keeps_the_rest_of_the_document(client, people, db):
    db.doc("posts", "p1", {"title": "Reel", "version": 1, "status": "ready"})
    as_user(client, people["team"])
    client.post("/api/data/rpc/merge", json={"collection": "posts", "id": "p1", "patch": {"status": "changes"}})
    assert db.get_doc("posts", "p1") == {"title": "Reel", "version": 1, "status": "changes"}


def test_health_reports_missing_settings_by_name_only(client):
    body = client.get("/health").json()
    assert body["ok"] is True
    assert isinstance(body["missing_config"], list)
    assert "test-service-key" not in client.get("/health").text


def test_nudge_requires_a_member(client, people, monkeypatch):
    async def fake_dispatch(agent=None, payload=None):
        return True

    import routers.nudge as nudge_router
    monkeypatch.setattr(nudge_router, "dispatch_workflow", fake_dispatch)
    as_user(client, people["team"])
    assert client.post("/api/nudge", json={"agent": "watcher"}).status_code == 200


def test_reply_cannot_be_used_to_write_an_approval(client, people, monkeypatch):
    async def fake_reply(thread, post):
        return "hello"

    import routers.reply as reply_router
    monkeypatch.setattr(reply_router, "get_reply", fake_reply)
    as_user(client, people["team"])
    res = client.post("/api/reply", json={"collection": "approvals", "id": "p1", "thread": []})
    assert res.status_code == 403


def test_reply_works_on_a_content_document(client, people, db, monkeypatch):
    async def fake_reply(thread, post):
        return "On it."

    import routers.reply as reply_router
    import services.supabase_service as svc
    monkeypatch.setattr(reply_router, "get_reply", fake_reply)
    monkeypatch.setattr(reply_router, "merge_doc", svc.merge_doc)
    db.doc("posts", "p1", {"title": "Reel", "threadPending": True, "thread": []})
    as_user(client, people["team"])
    res = client.post("/api/reply", json={"collection": "posts", "id": "p1", "thread": []})
    assert res.status_code == 200
    assert db.get_doc("posts", "p1")["threadPending"] is False
