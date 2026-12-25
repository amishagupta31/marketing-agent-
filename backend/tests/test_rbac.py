"""Role-based access control on every sensitive endpoint.

Both existing roles are covered. For each endpoint: the right role succeeds,
the wrong role is rejected, no token is rejected, and a Supabase login that is
not on the team list is rejected — which is the gap the data API used to have,
because it verified a token and then wrote with the service key.
"""
import pytest

from tests.conftest import as_user

OWNER_ONLY_COLLECTIONS = ["approvals", "aiApprovals", "fixApprovals"]


@pytest.fixture
def people(db):
    return {
        "owner": db.member("owner@gomax.test", "owner", "Sharad"),
        "team": db.member("team@gomax.test", "team", "Kanak"),
        "stranger": db.auth_only_user("stranger@gomax.test"),
    }


# --------------------------------------------------------------------------
# Membership is the floor
# --------------------------------------------------------------------------
def test_unauthenticated_requests_are_rejected(client):
    assert client.get("/api/data/posts").status_code == 401
    assert client.put("/api/data/posts/x", json={"data": {}}).status_code == 401
    assert client.get("/api/admin/members").status_code == 401
    assert client.post("/api/nudge", json={}).status_code == 401


def test_a_supabase_login_without_membership_cannot_read_data(client, people):
    as_user(client, people["stranger"])
    res = client.get("/api/data/posts")
    assert res.status_code == 403
    assert "team list" in res.json()["detail"]


def test_a_supabase_login_without_membership_cannot_write_data(client, people, db):
    as_user(client, people["stranger"])
    assert client.put("/api/data/posts/p1", json={"data": {"title": "x"}}).status_code == 403
    assert client.post("/api/data/rpc/merge",
                       json={"collection": "approvals", "id": "p1", "patch": {"decision": "yes"}}
                       ).status_code == 403
    assert db.get_doc("posts", "p1") is None
    assert db.get_doc("approvals", "p1") is None


def test_a_removed_member_loses_access_at_once(client, people, db):
    as_user(client, people["team"])
    assert client.get("/api/data/posts").status_code == 200
    db.tables["members"][:] = [m for m in db.tables["members"] if m["email"] != "team@gomax.test"]
    assert client.get("/api/data/posts").status_code == 403


def test_a_suspended_member_is_rejected(client, db):
    uid = db.member("paused@gomax.test", "team", suspended_at="2026-12-01")
    as_user(client, uid)
    assert client.get("/api/data/posts").status_code == 403


# --------------------------------------------------------------------------
# The two existing roles
# --------------------------------------------------------------------------
def test_team_member_keeps_every_ability_it_has_today(client, people, db):
    as_user(client, people["team"])
    assert client.get("/api/data/posts").status_code == 200
    assert client.put("/api/data/posts/p1", json={"data": {"title": "Reel"}}).status_code == 200
    assert client.post("/api/data/rpc/merge",
                       json={"collection": "ideas", "id": "i1", "patch": {"title": "idea"}}).status_code == 200
    assert client.delete("/api/data/tasks/t1").status_code == 200
    assert db.get_doc("posts", "p1") == {"title": "Reel"}


@pytest.mark.parametrize("collection", OWNER_ONLY_COLLECTIONS)
def test_team_member_cannot_write_a_decision(client, people, db, collection):
    as_user(client, people["team"])
    assert client.put(f"/api/data/{collection}/p1",
                      json={"data": {"decision": "yes", "version": 1}}).status_code == 403
    assert client.post("/api/data/rpc/merge",
                       json={"collection": collection, "id": "p1", "patch": {"decision": "yes"}}
                       ).status_code == 403
    assert client.delete(f"/api/data/{collection}/p1").status_code == 403
    assert db.get_doc(collection, "p1") is None


@pytest.mark.parametrize("collection", OWNER_ONLY_COLLECTIONS)
def test_owner_can_write_a_decision(client, people, db, collection):
    as_user(client, people["owner"])
    assert client.put(f"/api/data/{collection}/p1",
                      json={"data": {"decision": "yes", "version": 1}}).status_code == 200
    assert db.get_doc(collection, "p1") == {"decision": "yes", "version": 1}


def test_team_member_cannot_change_the_follower_goal(client, people, db):
    as_user(client, people["team"])
    assert client.post("/api/data/rpc/merge",
                       json={"collection": "meta", "id": "goal", "patch": {"followers": 99999}}
                       ).status_code == 403
    assert client.put("/api/data/meta/goal", json={"data": {"followers": 99999}}).status_code == 403
    assert db.get_doc("meta", "goal") is None


def test_owner_can_change_the_follower_goal(client, people, db):
    as_user(client, people["owner"])
    assert client.put("/api/data/meta/goal", json={"data": {"followers": 5000}}).status_code == 200


def test_other_meta_documents_stay_writable_by_the_team(client, people, db):
    as_user(client, people["team"])
    assert client.put("/api/data/meta/accounts", json={"data": {"list": []}}).status_code == 200


def test_credential_collections_are_closed_to_everyone(client, people):
    for who in ("owner", "team"):
        as_user(client, people[who])
        assert client.get("/api/data/ig_connections").status_code == 403
        assert client.put("/api/data/ig_connections/main", json={"data": {"token": "x"}}).status_code == 403
        assert client.get("/api/data/members").status_code == 403


# --------------------------------------------------------------------------
# Admin
# --------------------------------------------------------------------------
def test_team_member_cannot_reach_admin(client, people):
    as_user(client, people["team"])
    assert client.get("/api/admin/members").status_code == 403
    assert client.get("/api/admin/workspaces").status_code == 403
    assert client.post("/api/admin/invite", json={"email": "x@y.test", "role": "team"}).status_code == 403
    assert client.delete("/api/admin/members/owner@gomax.test").status_code == 403


def test_owner_can_list_and_invite(client, people, db):
    as_user(client, people["owner"])
    assert client.get("/api/admin/members").status_code == 200
    res = client.post("/api/admin/invite", json={"email": "New@Gomax.test", "role": "team"})
    assert res.status_code == 200
    assert res.json()["email"] == "new@gomax.test"
    assert db.invites == ["new@gomax.test"]
    assert any(m["email"] == "new@gomax.test" and m["role"] == "team" for m in db.tables["members"])


def test_inviting_an_existing_member_is_refused(client, people):
    as_user(client, people["owner"])
    assert client.post("/api/admin/invite", json={"email": "team@gomax.test"}).status_code == 409


def test_an_unknown_role_cannot_be_invented(client, people):
    as_user(client, people["owner"])
    res = client.post("/api/admin/invite", json={"email": "x@gomax.test", "role": "superadmin"})
    assert res.status_code == 400
    assert "owner, team" in res.json()["detail"]


def test_nobody_can_escalate_their_own_role(client, people, db):
    as_user(client, people["team"])
    assert client.post("/api/admin/members/team@gomax.test/role", json={"role": "owner"}).status_code == 403
    as_user(client, people["owner"])
    assert client.post("/api/admin/members/owner@gomax.test/role", json={"role": "team"}).status_code == 403
    assert next(m for m in db.tables["members"] if m["email"] == "team@gomax.test")["role"] == "team"


def test_the_last_owner_cannot_be_removed_or_demoted(client, people):
    as_user(client, people["owner"])
    assert client.delete("/api/admin/members/owner@gomax.test").status_code == 403  # own row


def test_owner_can_change_someone_elses_role_between_existing_roles(client, people, db):
    as_user(client, people["owner"])
    res = client.post("/api/admin/members/team@gomax.test/role", json={"role": "owner"})
    assert res.status_code == 200
    assert next(m for m in db.tables["members"] if m["email"] == "team@gomax.test")["role"] == "owner"


def test_a_role_outside_the_existing_set_is_refused(client, people):
    as_user(client, people["owner"])
    assert client.post("/api/admin/members/team@gomax.test/role",
                       json={"role": "editor"}).status_code == 400


# --------------------------------------------------------------------------
# A role is never taken from the request
# --------------------------------------------------------------------------
def test_a_claimed_role_in_the_body_is_ignored(client, people, db):
    as_user(client, people["team"])
    res = client.put("/api/data/approvals/p1",
                     json={"data": {"decision": "yes", "version": 1, "role": "owner"}})
    assert res.status_code == 403
    assert db.get_doc("approvals", "p1") is None
