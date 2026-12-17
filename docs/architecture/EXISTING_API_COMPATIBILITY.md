# Existing API Compatibility

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**Purpose:** Ensure no existing callers break during migration from Vercel JS functions to FastAPI

---

## 1. Existing Endpoints and All Known Callers

### api/ig.js

**URL pattern:** `POST /api/ig?action=<action>`  
**Called by:**
- Control Room browser UI (`control-room/index.html`, `control-room/new.html`) — Instagram connect button, publish button, status check
- `scripts/cr.py` — not currently called here
- GitHub Actions `agents.yml` — not directly; agents use cr.py

**Actions and their callers:**

| Action | Called from | Auth used |
|---|---|---|
| `upconnect` | Browser (connect button) | Supabase user JWT |
| `upcheck` | Browser (status polling) | Supabase user JWT |
| `start` | Browser (OAuth initiation) | Supabase user JWT |
| `callback` | Instagram OAuth redirect | None (token in query string) |
| `publish` | Browser (publish button) | Supabase user JWT |
| `due` | Vercel cron / GitHub Actions | CRON_SECRET header |

---

### api/reply.js

**URL pattern:** `POST /api/reply`  
**Called by:**
- Control Room browser UI — chat reply input
- `agents/watcher.md` — via cr.py wake mechanism (the trigger returns `[[WAKE_AGENT]]`)

---

### api/nudge.js

**URL pattern:** `POST /api/nudge`  
**Called by:**
- Control Room browser UI — "nudge" button
- `api/reply.js` — when reply triggers agent wake

---

## 2. Compatibility Requirements

**Constraint from instruction block:** Do not remove existing APIs.

All 3 existing Vercel endpoints must remain live and return correct responses throughout the migration. No browser-side changes required during the migration window.

---

## 3. Migration Strategies by Endpoint

### Strategy A — Keep Vercel, proxy to FastAPI

The Vercel function stays unchanged as a thin proxy. FastAPI holds the new logic. Zero browser-side changes.

```javascript
// api/ig.js — transition shim (not yet implemented)
export default async function handler(req, res) {
  const upstream = process.env.FASTAPI_URL;  // e.g. https://api.gomax.app
  const action = req.query.action;
  
  const methodMap = {
    upconnect: { method: 'POST', path: '/ig/connect' },
    upcheck:   { method: 'GET',  path: '/ig/check' },
    start:     { method: 'GET',  path: '/ig/callback' },
    callback:  { method: 'GET',  path: '/ig/callback' },
    publish:   { method: 'POST', path: '/ig/publish' },
    due:       { method: 'GET',  path: '/ig/due' },
  };
  
  const target = methodMap[action];
  if (!target) return res.status(400).json({ error: 'unknown_action' });
  
  // Forward auth header, body, query params
  const upstream_res = await fetch(`${upstream}${target.path}`, {
    method: target.method,
    headers: { ...req.headers, host: undefined },
    body: target.method !== 'GET' ? JSON.stringify(req.body) : undefined,
  });
  res.status(upstream_res.status).json(await upstream_res.json());
}
```

**Pros:** Zero risk to existing callers. FastAPI can be developed and tested independently.  
**Cons:** Extra network hop per request; Vercel function count stays the same.

---

### Strategy B — Feature-flag in Vercel function

Add a Vercel env var `FASTAPI_URL`. If set, proxy; if unset (default during development), use existing code.

```javascript
// api/ig.js — dual-mode (not yet implemented)
const FASTAPI_URL = process.env.FASTAPI_URL;

export default async function handler(req, res) {
  if (FASTAPI_URL) {
    return proxyToFastAPI(req, res);
  }
  // existing ig.js logic unchanged below
  ...
}
```

**Pros:** Easy rollback (remove env var). Can test FastAPI path with real traffic before full cutover.  
**Cons:** Two code paths to maintain.

**Recommended:** Strategy B for ig.js and reply.js. Strategy A (keep existing, don't change) for nudge.js until the job queue is ready.

---

## 4. Exact Caller Inventory

### Browser (control-room/index.html and control-room/new.html)

| Call | Trigger | Current URL | Target URL |
|---|---|---|---|
| IG connect | Connect button click | `/api/ig?action=upconnect` | `/api/ig?action=upconnect` (unchanged) |
| IG check | Page load | `/api/ig?action=upcheck` | `/api/ig?action=upcheck` (unchanged) |
| IG OAuth start | Connect flow | `/api/ig?action=start` | `/api/ig?action=start` (unchanged) |
| IG OAuth callback | Instagram redirect | `/api/ig?action=callback` | `/api/ig?action=callback` (unchanged) |
| Publish | Publish button | `/api/ig?action=publish` | `/api/ig?action=publish` (unchanged) |
| AI reply | Chat input submit | `/api/reply` | `/api/reply` (unchanged) |
| Nudge agent | Nudge button | `/api/nudge` | `/api/nudge` (unchanged) |

No browser-side URL changes are needed during the migration.

---

### scripts/cr.py (GitHub Actions + Mac sessions)

cr.py calls Supabase REST directly, not the Vercel endpoints. It is unaffected by the ig.js / reply.js migration.

When FastAPI is live, cr.py will be updated to optionally call `https://api.gomax.app/docs/*` instead of Supabase REST. The flag `--use-api` will be additive — existing `python3 scripts/cr.py merge ...` calls continue to work unchanged until the flag is set.

---

### .github/workflows/agents.yml

Agents use `claude-code-action@v1` with the `CLAUDE_CODE_OAUTH_TOKEN`. They call cr.py for all data operations. No direct Vercel API calls.

The `kick_watcher` Supabase trigger can be redirected from GitHub API dispatch to FastAPI `/agents/jobs` as a later step. Until then, GitHub Actions workflows continue as today.

---

### .github/workflows/control-room-inbox.yml

Calls `python3 scripts/apply_inbox.py`. Not affected by FastAPI migration.

---

## 5. Response Format Compatibility

The existing Vercel functions return ad-hoc JSON. The FastAPI endpoints return structured JSON per the API contracts. During the proxy phase, the Vercel shim translates if needed.

**Known format differences that require shim translation:**

| Endpoint | Existing response | FastAPI response | Translation needed |
|---|---|---|---|
| `ig?action=upcheck` | `{ connected: true, ... }` | `{ connected: true, username: ..., account_type: ..., token_expires_at: ... }` | None — superset |
| `ig?action=publish` | `{ success: true, media_id: "..." }` | `{ ig_media_id: "...", permalink: "..." }` | Rename `media_id` → `ig_media_id` |
| `reply` | `{ reply: "..." }` | `{ reply: "...", tokens_used: {...}, wake_agent: false }` | None — superset |
| `nudge` | `{ ok: true }` | `{ job_id: "...", queued_at: "..." }` | Add `ok: true` for backwards compat |

The shim adds backwards-compatible fields where needed; it never removes existing fields.

---

## 6. Deprecation Timeline

This is a design document. No timeline is committed. The sequence when approved:

1. **Phase A — Build FastAPI, no traffic:** Develop `backend/` locally. Unit-test all routes. No production traffic.
2. **Phase B — Shadow mode:** Vercel shim calls both old code and FastAPI; compares responses. No change to what browser receives.
3. **Phase C — Proxy cutover:** Shim forwards all traffic to FastAPI. Old Vercel code path removed from shim.
4. **Phase D — Browser migration:** Browser calls FastAPI URLs directly. Vercel shims become deprecated stubs returning 301.
5. **Phase E — Vercel cleanup:** Remove api/ig.js, api/reply.js, api/nudge.js once all callers are migrated.

**Phase E is not on the roadmap until Phase D is stable in production.**
