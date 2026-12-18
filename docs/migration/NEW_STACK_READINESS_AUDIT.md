# GoMax New Stack Readiness Audit
**Date:** 2026-12-18  
**Auditor:** Principal Architecture Review  
**Status:** NOT READY FOR PRODUCTION CUTOVER

---

## Executive Summary

The new Next.js frontend renders data and handles authentication correctly but has **zero write operations implemented** — it is a read-only shell. The FastAPI backend has **10+ confirmed bugs** relative to the production API it replaces. The two new services cannot safely replace the live Control Room at this time.

---

## 1. New Frontend (Next.js) — Actual State

### What is implemented and working
| Component | Status | Evidence |
|---|---|---|
| Supabase auth (sign-in, password reset) | ✅ COMPLETE | `AuthGate.tsx` — full sign-in form, member check, reset flow |
| Member/team check on login | ✅ COMPLETE | `AuthGate.tsx:36-44` checks `members` table |
| Realtime subscription to docs table | ✅ COMPLETE | `AppShell.tsx:58-65` |
| All 7 panel routes | ✅ COMPLETE | inbox/calendar/content/ideas/insights/settings/admin |
| Hash-based navigation | ✅ COMPLETE | `AppShell.tsx:35-42` |
| Workspace (business) selector | ✅ COMPLETE | `setBiz()`, localStorage persistence |
| Read-only display of all collections | ✅ COMPLETE | `refreshCollections()` loads posts, tasks, ideas, reports, ai, agents |
| CSS design tokens, dark mode, responsive | ✅ COMPLETE | `globals.css` ported from index.html |
| Mobile top bar + tab bar | ✅ COMPLETE | `TabBar.tsx`, `Sidebar.tsx` |

### What is NOT implemented
| Feature | Panel | Evidence |
|---|---|---|
| Approve post button (onClick) | Inbox | Button rendered, `onClick` handler missing |
| "Make it" / "Schedule" buttons | Inbox | Buttons rendered, no handlers |
| "Open" post / detail drawer | Inbox, Content | No detail panel exists in new frontend |
| Chat / thread UI | (would be in detail drawer) | No component exists |
| `/api/reply` call from frontend | — | `store.ts` has no reply call; `callApi()` only wraps `/api/ig` |
| `/api/nudge` call from frontend | — | No nudge call exists anywhere in `src/` |
| Instagram connect flow | Settings | `SettingsPanel.tsx` has no IG section at all |
| Post approve → write to Supabase | — | No `dbUpdate` call in any panel |
| Post status change | — | No write operations in any panel |
| AI approval write | — | No write operations |
| Caption edit | — | No write operations |

**Verdict: The new frontend is a read-only data viewer. All user-facing write operations are absent.**

---

## 2. New Backend (FastAPI) — Actual State

### What is implemented
- FastAPI app with CORS, 4 routers registered (`main.py`)
- JWT verification via Supabase (`supabase_service.py:verify_token`)
- `doc_merge` RPC call works identically to old stack
- GitHub workflow dispatch (`github_service.py`)
- Meta Graph API OAuth and publishing (`instagram_service.py`)

### Confirmed bugs (10)

**BUG-01 — Wrong default GitHub repo name** *(High)*  
`github_service.py:5`: `REPO = os.environ.get("GITHUB_REPO", "gomax-control-room")`  
Actual repo: `gomax_marketing_agent`. If `GITHUB_REPO` env var is not set, every agent dispatch silently fails.

**BUG-02 — Thread message `who` field mismatch** *(High)*  
Old API writes `{who: "claude"}`. New `reply.py:30` writes `{who: "cl"}`.  
Old API checks `thread[last].who === "claude"` to skip re-answering. With `"cl"`, Claude will answer the same message repeatedly.

**BUG-03 — Reply endpoint fetches nothing from DB** *(High)*  
Old `reply.js` takes `{col, id}`, fetches the post, reads the live thread, checks `threadPending`, then writes.  
New `reply.py` takes the thread from the request body — the client must pass the full thread. No `threadPending` check. No protection against answering already-answered messages.

**BUG-04 — `threadPending` always set to False** *(Medium)*  
Old API: `threadPending: !!out.needs_agent || newer_messages_arrived`.  
New backend: `patch = {"thread": thread, "threadPending": False}` unconditionally.  
If Claude says `needs_agent=true`, the agent watcher never picks it up because `threadPending` is false.

**BUG-05 — OAuth callback returns JSON instead of redirect** *(Critical)*  
Instagram OAuth callback (`ig.py:88`): returns `{"ok": True}`.  
The browser lands on this URL after Meta sign-in. It needs an HTTP 302 redirect back to the app (like old `res.redirect(302, ...)`). The OAuth connection flow is broken.

**BUG-06 — OAuth state has no HMAC or expiry** *(High — security)*  
Old `ig.js:175`: `state = "${acc}.${exp}.${sign(acc+exp)}"` — HMAC-signed, 15-min expiry.  
New `instagram_service.py:12`: `state = f"{account_id}:{workspace_id}"` — no signing, no expiry.  
An attacker can forge the state parameter and hijack an OAuth callback.

**BUG-07 — `action=due` missing** *(High)*  
Old `ig.js` has `action=due` for the CRON scheduler to publish all approved due posts.  
New `ig.py` has no `due` action. Scheduled publishing is completely broken.

**BUG-08 — No approval check before publish** *(Critical)*  
Old `ig.js:103`: checks `approvedNow(p, appr)` — only published if Sharad approved that exact version.  
New `ig.py:122-130`: publishes any post with a video URL. This violates the core business rule.

**BUG-09 — Upload-Post fallback missing** *(Medium)*  
Old `ig.js` has a full Upload-Post API fallback (`action=upconnect`, `action=upcheck`, `upPublish`).  
New backend `upconnect` and `upcheck` route to the Meta OAuth path — different behavior.

**BUG-10 — Connection stored in wrong table** *(High)*  
Old `ig.js:199`: stores in `ig_connections` Postgres table (via REST).  
New `ig.py:22-28`: stores in `docs` collection with id `workspace_id:account_id`.  
Existing connections in `ig_connections` will not be found by the new backend.

---

## 3. Summary Verdict

| Layer | Functional? | Production-ready? |
|---|---|---|
| Next.js frontend | Partial (read-only) | ❌ No |
| FastAPI backend | Partial (10 bugs) | ❌ No |
| Agent scheduler | Not deployed/tested | ❌ No |

**Production cannot be safely cut over.** Minimum 3-4 weeks of additional work required.
