"""The verification layer itself, and the machine credentials."""
import jwt
import pytest

from core import config, permissions
from core.security import secret_matches, verify_access_token


# --------------------------------------------------------------------------
# Never trust an unverified JWT
# --------------------------------------------------------------------------
def test_an_unsigned_token_is_never_accepted(monkeypatch):
    monkeypatch.setattr(config, "SUPABASE_JWT_SECRET", "")
    forged = jwt.encode({"sub": "attacker", "email": "owner@gomax.test", "aud": "authenticated"},
                        "not-the-secret", algorithm="HS256")
    # No local secret and no network: the token must not be accepted.
    import core.security as security
    monkeypatch.setattr(security, "_verify_remotely", lambda token: None)
    assert verify_access_token(forged) is None


def test_a_token_signed_with_the_wrong_key_is_rejected(monkeypatch):
    monkeypatch.setattr(config, "SUPABASE_JWT_SECRET", "the-real-secret")
    import core.security as security
    monkeypatch.setattr(security, "_verify_remotely", lambda token: None)
    forged = jwt.encode({"sub": "attacker", "aud": "authenticated"}, "wrong", algorithm="HS256")
    assert verify_access_token(forged) is None


def test_a_correctly_signed_token_is_accepted(monkeypatch):
    monkeypatch.setattr(config, "SUPABASE_JWT_SECRET", "the-real-secret")
    token = jwt.encode({"sub": "u1", "email": "Owner@Gomax.test", "aud": "authenticated"},
                       "the-real-secret", algorithm="HS256")
    identity = verify_access_token(token)
    assert identity is not None
    assert identity.id == "u1"
    assert identity.email == "owner@gomax.test"


def test_an_expired_token_is_rejected(monkeypatch):
    monkeypatch.setattr(config, "SUPABASE_JWT_SECRET", "the-real-secret")
    import core.security as security
    monkeypatch.setattr(security, "_verify_remotely", lambda token: None)
    token = jwt.encode({"sub": "u1", "aud": "authenticated", "exp": 1}, "the-real-secret", algorithm="HS256")
    assert verify_access_token(token) is None


def test_the_alg_none_trick_is_rejected(monkeypatch):
    monkeypatch.setattr(config, "SUPABASE_JWT_SECRET", "the-real-secret")
    import core.security as security
    monkeypatch.setattr(security, "_verify_remotely", lambda token: None)
    token = jwt.encode({"sub": "attacker", "aud": "authenticated"}, key="", algorithm="none")
    assert verify_access_token(token) is None


def test_rubbish_is_rejected_without_a_network_call(monkeypatch):
    import core.security as security
    called = []
    monkeypatch.setattr(security, "_verify_remotely", lambda token: called.append(1))
    assert verify_access_token("not-a-token") is None
    assert verify_access_token("") is None
    assert called == []


def test_the_identity_never_prints_its_token(monkeypatch):
    monkeypatch.setattr(config, "SUPABASE_JWT_SECRET", "the-real-secret")
    token = jwt.encode({"sub": "u1", "aud": "authenticated"}, "the-real-secret", algorithm="HS256")
    identity = verify_access_token(token)
    assert token not in repr(identity)


# --------------------------------------------------------------------------
# Machine secrets
# --------------------------------------------------------------------------
def test_secret_comparison_is_safe_about_empties():
    assert secret_matches("abc", "abc") is True
    assert secret_matches("abc", "abd") is False
    assert secret_matches("", "") is False
    assert secret_matches(None, "abc") is False
    assert secret_matches("abc", None) is False
    assert secret_matches("abc", "") is False


# --------------------------------------------------------------------------
# The role model is exactly the one that exists
# --------------------------------------------------------------------------
def test_the_existing_roles_are_the_only_roles():
    assert permissions.KNOWN_ROLES == ("owner", "team")
    assert set(permissions.ROLE_PERMISSIONS) == {"owner", "team"}


def test_a_team_member_keeps_exactly_its_current_abilities():
    team = permissions.permissions_for("team")
    assert permissions.P_DATA_READ in team
    assert permissions.P_DATA_WRITE in team
    assert permissions.P_DECISION_WRITE not in team
    assert permissions.P_GOAL_WRITE not in team
    assert permissions.P_IG_PUBLISH not in team
    assert permissions.P_ADMIN_MEMBERS not in team


def test_the_owner_keeps_every_team_ability_and_more():
    owner = permissions.permissions_for("owner")
    assert permissions.permissions_for("team") <= owner
    assert permissions.P_DECISION_WRITE in owner
    assert permissions.P_IG_PUBLISH in owner


def test_an_unknown_role_gets_nothing():
    assert permissions.permissions_for("superadmin") == frozenset()
    assert permissions.permissions_for(None) == frozenset()
    assert permissions.permissions_for("") == frozenset()


@pytest.mark.parametrize("collection", ["approvals", "aiApprovals", "fixApprovals"])
def test_decision_collections_need_the_decision_permission(collection):
    assert permissions.required_permission_for_write(collection, "p1") == permissions.P_DECISION_WRITE


def test_only_meta_goal_is_owner_only_among_meta_documents():
    assert permissions.required_permission_for_write("meta", "goal") == permissions.P_GOAL_WRITE
    assert permissions.required_permission_for_write("meta", "accounts") == permissions.P_DATA_WRITE
    assert permissions.required_permission_for_write("posts", "p1") == permissions.P_DATA_WRITE
