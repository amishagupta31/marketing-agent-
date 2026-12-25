"""Instagram connection: OAuth state, callback, providers, workspace isolation."""
import time

import pytest

from core import config
from services import instagram_service as meta
from tests.conftest import as_user


@pytest.fixture
def people(db):
    return {
        "owner": db.member("owner@gomax.test", "owner", "Sharad"),
        "team": db.member("team@gomax.test", "team", "Kanak"),
    }


@pytest.fixture
def accounts(db):
    db.doc("meta", "accounts", {"list": [
        {"id": "main", "business": "gomax", "handle": "@gomax", "provider": "meta"},
        {"id": "beta", "business": "gomax", "handle": "@beta", "provider": "uploadpost"},
        {"id": "other", "business": "mehshafa", "handle": "@mehshafa", "provider": "meta"},
    ]})


# --------------------------------------------------------------------------
# State
# --------------------------------------------------------------------------
def test_state_round_trips():
    state = meta.make_state("main", "gomax")
    assert meta.verify_state(state) == ("main", "gomax")


def test_a_forged_state_is_rejected():
    assert meta.verify_state("main.gomax.9999999999.deadbeef") is None
    assert meta.verify_state("main:gomax") is None
    assert meta.verify_state("") is None


def test_a_tampered_account_in_the_state_is_rejected():
    state = meta.make_state("main", "gomax")
    account, workspace, expires, signature = state.split(".")
    assert meta.verify_state(f"other.{workspace}.{expires}.{signature}") is None


def test_an_expired_state_is_rejected(monkeypatch):
    monkeypatch.setattr(time, "time", lambda: 1000)
    state = meta.make_state("main", "gomax")
    monkeypatch.setattr(time, "time", lambda: 1000 + meta.STATE_TTL_SECONDS + 1)
    assert meta.verify_state(state) is None


# --------------------------------------------------------------------------
# Connecting
# --------------------------------------------------------------------------
def test_only_the_owner_may_start_a_connection(client, people, accounts):
    as_user(client, people["team"])
    assert client.post("/api/ig/connect", json={"account": "main"}).status_code == 403
    as_user(client, people["owner"])
    res = client.post("/api/ig/connect", json={"account": "main"})
    assert res.status_code == 200
    assert res.json()["url"].startswith("https://www.facebook.com/")
    assert "config_id=test-config" in res.json()["url"]


def test_an_unauthenticated_connect_is_rejected(client, accounts):
    assert client.post("/api/ig/connect", json={"account": "main"}).status_code == 401


def test_an_unknown_account_id_is_refused(client, people, accounts):
    as_user(client, people["owner"])
    assert client.post("/api/ig/connect", json={"account": "../../etc"}).status_code == 400


def test_the_account_provider_decides_the_connection_path(client, people, accounts, monkeypatch):
    async def fake_connect_url(account_id):
        return "https://upload-post.test/connect/" + account_id

    import routers.ig as ig_router
    monkeypatch.setattr(ig_router.upload_post, "connect_url", fake_connect_url)
    as_user(client, people["owner"])
    res = client.post("/api/ig/connect", json={"account": "beta"})
    assert res.json()["provider"] == "uploadpost"
    assert res.json()["url"] == "https://upload-post.test/connect/beta"


# --------------------------------------------------------------------------
# Callback
# --------------------------------------------------------------------------
def _patch_exchange(monkeypatch, accounts_returned, token="system-user-token"):
    async def fake_exchange(code):
        if code == "bad":
            raise RuntimeError("Meta sign-in failed")
        return {"access_token": token}

    async def fake_accounts(tok):
        return accounts_returned

    import routers.ig as ig_router
    monkeypatch.setattr(ig_router.meta, "exchange_code", fake_exchange)
    monkeypatch.setattr(ig_router.meta, "granted_instagram_accounts", fake_accounts)


def test_the_callback_stores_the_token_server_side_only(client, db, accounts, monkeypatch):
    _patch_exchange(monkeypatch, [{"id": "17841400000", "username": "gomax"}])
    state = meta.make_state("main", "gomax")
    res = client.get(f"/api/ig/callback?state={state}&code=good", follow_redirects=False)
    assert res.status_code == 302
    assert "ig=connected" in res.headers["location"]
    row = db.tables["ig_connections"][0]
    assert row["account_id"] == "main" and row["token"] == "system-user-token"
    assert "system-user-token" not in res.text


def test_a_callback_without_a_valid_state_stores_nothing(client, db, accounts, monkeypatch):
    _patch_exchange(monkeypatch, [{"id": "1", "username": "gomax"}])
    res = client.get("/api/ig/callback?state=forged&code=good", follow_redirects=False)
    assert res.status_code == 302
    assert "ig=failed" in res.headers["location"]
    assert db.tables["ig_connections"] == []


def test_a_cancelled_sign_in_is_handled(client, db, accounts):
    state = meta.make_state("main", "gomax")
    res = client.get(f"/api/ig/callback?state={state}&error=access_denied", follow_redirects=False)
    assert "ig=cancelled" in res.headers["location"]
    assert db.tables["ig_connections"] == []


def test_a_token_exchange_failure_does_not_connect(client, db, accounts, monkeypatch):
    _patch_exchange(monkeypatch, [])
    state = meta.make_state("main", "gomax")
    res = client.get(f"/api/ig/callback?state={state}&code=bad", follow_redirects=False)
    assert "ig=failed" in res.headers["location"]
    assert db.tables["ig_connections"] == []


def test_no_shared_instagram_account_does_not_connect(client, db, accounts, monkeypatch):
    _patch_exchange(monkeypatch, [])
    state = meta.make_state("main", "gomax")
    res = client.get(f"/api/ig/callback?state={state}&code=good", follow_redirects=False)
    assert "ig=failed" in res.headers["location"]
    assert db.tables["ig_connections"] == []


def test_the_handle_on_the_account_chooses_among_several(client, db, accounts, monkeypatch):
    _patch_exchange(monkeypatch, [
        {"id": "1", "username": "someone_else"},
        {"id": "2", "username": "gomax"},
    ])
    state = meta.make_state("main", "gomax")
    client.get(f"/api/ig/callback?state={state}&code=good", follow_redirects=False)
    assert db.tables["ig_connections"][0]["ig_user_id"] == "2"
    entry = next(a for a in db.get_doc("meta", "accounts")["list"] if a["id"] == "main")
    assert entry["connected"] is True and entry["handle"] == "@gomax"
    assert entry["alsoShared"] == ["@someone_else"]


def test_connecting_one_account_leaves_the_others_untouched(client, db, accounts, monkeypatch):
    _patch_exchange(monkeypatch, [{"id": "9", "username": "gomax"}])
    state = meta.make_state("main", "gomax")
    client.get(f"/api/ig/callback?state={state}&code=good", follow_redirects=False)
    others = [a for a in db.get_doc("meta", "accounts")["list"] if a["id"] != "main"]
    assert [a["id"] for a in others] == ["beta", "other"]
    assert all("connected" not in a for a in others)


# --------------------------------------------------------------------------
# Status and tokens
# --------------------------------------------------------------------------
def test_status_never_returns_a_token(client, db, people, accounts):
    db.tables["ig_connections"].append(
        {"account_id": "main", "ig_user_id": "1", "username": "gomax", "token": "secret-token"})
    as_user(client, people["owner"])
    res = client.post("/api/ig/status", json={"account": "main"})
    assert res.status_code == 200
    assert res.json()["connected"] is True
    assert "secret-token" not in res.text


def test_a_team_member_cannot_read_connection_status(client, people, accounts):
    as_user(client, people["team"])
    assert client.post("/api/ig/status", json={"account": "main"}).status_code == 403


def test_insights_need_a_connection_and_return_no_token(client, db, people, accounts):
    as_user(client, people["owner"])
    assert client.post("/api/ig/insights", json={"account": "main"}).json() == {"ok": True, "insights": {}}


# --------------------------------------------------------------------------
# The ?action= entry point production uses
# --------------------------------------------------------------------------
def test_the_action_entry_point_keeps_the_same_authorization(client, people, accounts):
    as_user(client, people["team"])
    assert client.post("/api/ig?action=start", json={"account": "main"}).status_code == 403
    as_user(client, people["owner"])
    assert client.post("/api/ig?action=start", json={"account": "main"}).status_code == 200


def test_an_unknown_action_is_refused(client, people, accounts):
    as_user(client, people["owner"])
    assert client.post("/api/ig?action=sudo", json={}).status_code == 400


def test_the_legacy_callback_url_still_works(client, db, accounts, monkeypatch):
    _patch_exchange(monkeypatch, [{"id": "5", "username": "gomax"}])
    state = meta.make_state("main", "gomax")
    res = client.get(f"/api/ig?action=callback&state={state}&code=good", follow_redirects=False)
    assert res.status_code == 302 and "ig=connected" in res.headers["location"]
