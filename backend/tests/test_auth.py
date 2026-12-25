"""Authentication: login, session, refresh, logout, invitation, recovery."""
from tests.conftest import as_user


def test_valid_login_sets_httponly_cookies(client, db):
    db.member("owner@gomax.test", "owner", "Sharad")
    res = client.post("/api/auth/login", json={"email": "owner@gomax.test", "password": "correct horse"})
    assert res.status_code == 200
    body = res.json()
    assert body["member"]["role"] == "owner"
    set_cookies = res.headers.get_list("set-cookie")
    assert any(c.startswith("cr_at=") and "HttpOnly" in c for c in set_cookies)
    assert any(c.startswith("cr_rt=") and "HttpOnly" in c for c in set_cookies)
    # the tokens are never in the body
    assert "access_token" not in res.text and "refresh_token" not in res.text


def test_invalid_password_is_rejected_without_leaking(client, db):
    db.member("owner@gomax.test", "owner")
    res = client.post("/api/auth/login", json={"email": "owner@gomax.test", "password": "wrong"})
    assert res.status_code == 401
    assert res.json()["detail"] == "Wrong email or password."


def test_unknown_user_gets_the_same_answer(client, db):
    res = client.post("/api/auth/login", json={"email": "nobody@gomax.test", "password": "x"})
    assert res.status_code == 401
    assert res.json()["detail"] == "Wrong email or password."


def test_user_without_membership_cannot_sign_in(client, db):
    db.auth_only_user("stranger@gomax.test")
    res = client.post("/api/auth/login", json={"email": "stranger@gomax.test", "password": "correct horse"})
    assert res.status_code == 403
    assert "team list" in res.json()["detail"]
    assert not res.headers.get_list("set-cookie")


def test_inactive_member_cannot_sign_in(client, db):
    db.member("paused@gomax.test", "team", suspended_at="2026-12-01")
    res = client.post("/api/auth/login", json={"email": "paused@gomax.test", "password": "correct horse"})
    assert res.status_code == 403


def test_expired_or_invalid_access_token_is_rejected(client, db):
    db.member("team@gomax.test", "team")
    client.cookies.set("cr_at", "access:does-not-exist")
    assert client.get("/api/auth/me").status_code == 401


def test_refresh_issues_a_new_session(client, db):
    uid = db.member("team@gomax.test", "team")
    client.cookies.set("cr_rt", f"refresh:{uid}")
    res = client.post("/api/auth/refresh")
    assert res.status_code == 200
    assert any(c.startswith("cr_at=") for c in res.headers.get_list("set-cookie"))


def test_refresh_with_a_revoked_token_fails_and_clears_the_session(client, db):
    db.member("team@gomax.test", "team")
    client.cookies.set("cr_rt", "refresh:revoked")
    res = client.post("/api/auth/refresh")
    assert res.status_code == 401
    assert any('cr_at=""' in c or "cr_at=;" in c or "Max-Age=0" in c for c in res.headers.get_list("set-cookie"))


def test_refresh_is_refused_once_membership_is_removed(client, db):
    uid = db.member("gone@gomax.test", "team")
    db.tables["members"].clear()
    client.cookies.set("cr_rt", f"refresh:{uid}")
    assert client.post("/api/auth/refresh").status_code == 403


def test_logout_clears_cookies_even_for_a_dead_token(client, db):
    client.cookies.set("cr_at", "access:anything")
    res = client.post("/api/auth/logout")
    assert res.status_code == 200
    assert any("Max-Age=0" in c or 'cr_at=""' in c for c in res.headers.get_list("set-cookie"))


def test_me_returns_the_existing_role_and_its_permissions(client, db):
    uid = db.member("owner@gomax.test", "owner", "Sharad")
    as_user(client, uid)
    body = client.get("/api/auth/me").json()
    assert body["role"] == "owner"
    assert "decision:write" in body["permissions"]
    assert body["member"] == {"role": "owner", "name": "Sharad"}


def test_recovery_never_reveals_whether_an_address_exists(client, db):
    db.member("owner@gomax.test", "owner")
    known = client.post("/api/auth/reset", json={"email": "owner@gomax.test"})
    unknown = client.post("/api/auth/reset", json={"email": "nobody@example.com"})
    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json() == {"ok": True}


def test_set_password_requires_a_valid_link_token(client, db):
    db.member("team@gomax.test", "team")
    res = client.post("/api/auth/set-password", json={"access_token": "expired", "password": "newpassword"})
    assert res.status_code == 401
    assert "expired" in res.json()["detail"]


def test_set_password_requires_membership(client, db):
    uid = db.auth_only_user("stranger@gomax.test")
    res = client.post("/api/auth/set-password",
                      json={"access_token": f"access:{uid}", "password": "newpassword"})
    assert res.status_code == 403
    assert db.password_updates == []


def test_invitation_acceptance_sets_the_password_and_signs_in(client, db):
    uid = db.member("invited@gomax.test", "team")
    res = client.post("/api/auth/set-password",
                      json={"access_token": f"access:{uid}", "password": "a new password"})
    assert res.status_code == 200
    assert db.password_updates == [(uid, "set")]


def test_short_passwords_are_refused(client, db):
    uid = db.member("invited@gomax.test", "team")
    res = client.post("/api/auth/set-password", json={"access_token": f"access:{uid}", "password": "123"})
    assert res.status_code == 422
