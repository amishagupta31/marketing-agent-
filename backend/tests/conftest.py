"""Offline test harness for the backend.

Nothing here touches Supabase, Meta, GitHub or Upload-Post: a fake Supabase
client stands in for the database and the auth API, and the network services
are monkeypatched per test. No production data, no credentials, no network.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

import pytest

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

os.environ.setdefault("SUPABASE_URL", "https://test.supabase.co")
os.environ.setdefault("SUPABASE_SERVICE_KEY", "test-service-key")
os.environ.setdefault("SUPABASE_ANON_KEY", "test-anon-key")
os.environ.setdefault("CRON_SECRET", "test-cron-secret")
os.environ.setdefault("SITE_URL", "https://control-room.test")
os.environ.setdefault("META_APP_ID", "test-app")
os.environ.setdefault("META_APP_SECRET", "test-app-secret")
os.environ.setdefault("META_CONFIG_ID", "test-config")
os.environ.setdefault("UPLOAD_POST_API_KEY", "test-upload-post")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("COOKIE_SECURE", "0")


# --------------------------------------------------------------------------
# A fake Supabase client: tables as dicts, RPCs as functions
# --------------------------------------------------------------------------
class Result:
    def __init__(self, data: Any):
        self.data = data


class Query:
    def __init__(self, db: "FakeDB", table: str):
        self.db, self.table = db, table
        self._filters: list[tuple[str, Any]] = []
        self._op = "select"
        self._payload: Any = None
        self._limit: int | None = None
        self._columns: list[str] | None = None

    # -- builders --
    def select(self, *columns, **_k):
        self._op = "select"
        wanted = [c.strip() for spec in columns for c in str(spec).split(",") if c.strip()]
        self._columns = None if (not wanted or "*" in wanted) else wanted
        return self

    def insert(self, payload):
        self._op, self._payload = "insert", payload
        return self

    def upsert(self, payload):
        self._op, self._payload = "upsert", payload
        return self

    def update(self, payload):
        self._op, self._payload = "update", payload
        return self

    def delete(self):
        self._op = "delete"
        return self

    def eq(self, column, value):
        self._filters.append((column, value))
        return self

    def limit(self, n):
        self._limit = n
        return self

    def single(self):
        self._limit = 1
        return self

    # -- execution --
    def _matches(self, row: dict) -> bool:
        return all(row.get(c) == v for c, v in self._filters)

    def execute(self):
        rows = self.db.tables.setdefault(self.table, [])
        if self.table in self.db.missing_columns:
            for column, _ in self._filters:
                if column in self.db.missing_columns[self.table]:
                    raise RuntimeError(f"column {self.table}.{column} does not exist")
        if self._op == "select":
            hits = [dict(r) for r in rows if self._matches(r)]
            if self._columns is not None:
                hits = [{c: r.get(c) for c in self._columns} for r in hits]
            return Result(hits[: self._limit] if self._limit else hits)
        if self._op in ("insert", "upsert"):
            items = self._payload if isinstance(self._payload, list) else [self._payload]
            for item in items:
                key = self.db.keys.get(self.table, ("id",))
                existing = next((r for r in rows if all(r.get(k) == item.get(k) for k in key)), None)
                if existing is not None and self._op == "upsert":
                    existing.update(item)
                elif existing is not None:
                    raise RuntimeError("duplicate key")
                else:
                    rows.append(dict(item))
            return Result(items)
        if self._op == "update":
            hit = [r for r in rows if self._matches(r)]
            for r in hit:
                r.update(self._payload)
            return Result(hit)
        if self._op == "delete":
            keep = [r for r in rows if not self._matches(r)]
            removed = len(rows) - len(keep)
            rows[:] = keep
            return Result([{"removed": removed}])
        raise AssertionError(self._op)


class Rpc:
    def __init__(self, db: "FakeDB", name: str, params: dict):
        self.db, self.name, self.params = db, name, params

    def execute(self):
        fn = self.db.rpcs.get(self.name)
        if fn is None:
            raise RuntimeError(f"function {self.name} does not exist")
        return Result(fn(self.params))


class FakeAuthAdmin:
    def __init__(self, db: "FakeDB"):
        self.db = db

    def update_user_by_id(self, user_id, attrs):
        self.db.password_updates.append((user_id, "set"))
        return {"id": user_id}

    def invite_user_by_email(self, email, options=None):
        self.db.invites.append(email)
        return {"id": "invited"}

    def sign_out(self, token):
        self.db.signed_out.append("token")


class _User:
    def __init__(self, id, email):
        self.id, self.email = id, email


class _Session:
    def __init__(self, access_token, refresh_token):
        self.access_token, self.refresh_token = access_token, refresh_token


class _AuthResult:
    def __init__(self, user, session):
        self.user, self.session = user, session


class FakeAuth:
    def __init__(self, db: "FakeDB"):
        self.db = db
        self.admin = FakeAuthAdmin(db)

    def sign_in_with_password(self, creds):
        record = self.db.passwords.get((creds["email"] or "").lower())
        if not record or record["password"] != creds["password"]:
            raise RuntimeError("Invalid login credentials")
        user = _User(record["id"], creds["email"])
        return _AuthResult(user, _Session(f"access:{record['id']}", f"refresh:{record['id']}"))

    def refresh_session(self, refresh_token):
        user_id = self.db.refresh_tokens.get(refresh_token)
        if not user_id:
            raise RuntimeError("Invalid refresh token")
        email = next(e for e, r in self.db.passwords.items() if r["id"] == user_id)
        return _AuthResult(_User(user_id, email), _Session(f"access:{user_id}", f"refresh2:{user_id}"))

    def reset_password_email(self, email, options=None):
        self.db.recovery_mails.append(email)

    def sign_out(self):
        self.db.signed_out.append("client")


class FakeDB:
    def __init__(self):
        self.tables: dict[str, list[dict]] = {"docs": [], "members": [], "ig_connections": []}
        self.keys = {"docs": ("collection", "id"), "members": ("email",), "ig_connections": ("account_id",)}
        self.missing_columns: dict[str, set[str]] = {"members": {"user_id"}}
        self.rpcs: dict[str, Any] = {}
        self.passwords: dict[str, dict] = {}
        self.refresh_tokens: dict[str, str] = {}
        self.invites: list[str] = []
        self.recovery_mails: list[str] = []
        self.password_updates: list[tuple] = []
        self.signed_out: list[str] = []
        self.auth = FakeAuth(self)
        self._install_rpcs()

    # -- helpers used by tests --
    def doc(self, collection, doc_id, data):
        rows = self.tables.setdefault("docs", [])
        hit = next((r for r in rows if r["collection"] == collection and r["id"] == doc_id), None)
        if hit:
            hit["data"] = data
        else:
            rows.append({"collection": collection, "id": doc_id, "data": data})

    def get_doc(self, collection, doc_id):
        for r in self.tables.get("docs", []):
            if r["collection"] == collection and r["id"] == doc_id:
                return r["data"]
        return None

    def member(self, email, role, name="Someone", user_id=None, **extra):
        self.tables.setdefault("members", []).append(
            {"email": email.lower(), "role": role, "name": name, **extra})
        uid = user_id or f"uid-{email}"
        self.passwords[email.lower()] = {"id": uid, "password": "correct horse"}
        self.refresh_tokens[f"refresh:{uid}"] = uid
        return uid

    def auth_only_user(self, email):
        """A Supabase login with no row in members."""
        uid = f"uid-{email}"
        self.passwords[email.lower()] = {"id": uid, "password": "correct horse"}
        self.refresh_tokens[f"refresh:{uid}"] = uid
        return uid

    # -- database functions --
    def _install_rpcs(self):
        def doc_merge(p):
            data = self.get_doc(p["c"], p["i"])
            if data is None:
                self.doc(p["c"], p["i"], dict(p["patch"]))
                return 1
            data.update(p["patch"])
            return 1

        def claim_publish(p):
            post = self.get_doc("posts", p["p_id"])
            if post is None:
                return {"claimed": False}
            if (post.get("published") or {}).get(p["p_account"]):
                return {"claimed": False}
            if int(post.get("version") or 1) != int(p["p_version"]):
                return {"claimed": False}
            if (post.get("publishing") or {}).get(p["p_account"]):
                return {"claimed": False}
            post.setdefault("publishing", {})[p["p_account"]] = {"at": "now", "version": p["p_version"]}
            return {"claimed": True}

        def release_publish_claim(p):
            post = self.get_doc("posts", p["p_id"]) or {}
            (post.get("publishing") or {}).pop(p["p_account"], None)
            return True

        self.rpcs = {"doc_merge": doc_merge, "claim_publish": claim_publish,
                     "release_publish_claim": release_publish_claim}

    # -- supabase client surface --
    def table(self, name):
        return Query(self, name)

    from_ = table

    def rpc(self, name, params):
        return Rpc(self, name, params)


@pytest.fixture
def db(monkeypatch):
    fake = FakeDB()
    import services.supabase_service as svc
    svc.get_service_client.cache_clear()
    svc.get_auth_client.cache_clear()
    monkeypatch.setattr(svc, "get_service_client", lambda: fake)
    monkeypatch.setattr(svc, "get_auth_client", lambda: fake)
    for module in ("services.members_service", "services.approval_service",
                   "services.ig_connection_service", "routers.data", "routers.admin"):
        __import__(module)
        mod = sys.modules[module]
        if hasattr(mod, "get_service_client"):
            monkeypatch.setattr(mod, "get_service_client", lambda: fake)
    import routers.auth as auth_router
    monkeypatch.setattr(auth_router, "get_service_client", lambda: fake)
    monkeypatch.setattr(auth_router, "get_auth_client", lambda: fake)
    return fake


@pytest.fixture
def verify(monkeypatch, db):
    """Token verification without a network call: 'access:<uid>' is valid."""
    from core.security import VerifiedIdentity

    def fake_verify(token: str):
        if not token or not token.startswith("access:"):
            return None
        user_id = token.split(":", 1)[1]
        email = next((e for e, r in db.passwords.items() if r["id"] == user_id), "")
        if not email:
            return None
        return VerifiedIdentity(user_id, email, {"sub": user_id, "email": email}, token)

    import core.security as security
    import dependencies.auth as deps
    import routers.auth as auth_router
    monkeypatch.setattr(security, "verify_access_token", fake_verify)
    monkeypatch.setattr(deps, "verify_access_token", fake_verify)
    monkeypatch.setattr(auth_router, "verify_access_token", fake_verify)
    return fake_verify


@pytest.fixture
def client(db, verify):
    from fastapi.testclient import TestClient
    from main import app
    with TestClient(app) as c:
        yield c


def as_user(client, user_id: str):
    """Authenticate this client as a user, the way a browser does."""
    client.cookies.set("cr_at", f"access:{user_id}")
    client.cookies.set("cr_rt", f"refresh:{user_id}")
    return client
