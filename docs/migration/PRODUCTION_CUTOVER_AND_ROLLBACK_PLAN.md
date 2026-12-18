# GoMax Production Cutover and Rollback Plan
**Date:** 2026-12-18  
**Status:** BLOCKED — new stack not ready. This plan activates only after all pre-conditions are met.

---

## Pre-conditions (must all be true before Stage 1)

- [ ] All 10 bugs from `NEW_STACK_READINESS_AUDIT.md` fixed and verified
- [ ] Detail panel + thread UI implemented in new frontend
- [ ] Approve / write operations implemented in new frontend
- [ ] Instagram Settings section implemented in new frontend
- [ ] `action=due` added to new backend
- [ ] OAuth callback returns redirect, not JSON
- [ ] Approval check added to `publish` action
- [ ] Founder hosting approval received (Railway confirmed)
- [ ] Railway account created by Sanidhi/Sharad

---

## Stage 1 — Backend Readiness

**Goal:** FastAPI backend passes all unit checks and is deployable.

Tasks:
1. Fix all 10 bugs from API_COMPATIBILITY_AUDIT.md
2. Add missing env vars to `backend/.env.example`: `META_CONFIG_ID`, `CRON_SECRET`, `UPLOAD_POST_API_KEY`, `SITE_URL`
3. Fix `GITHUB_REPO` default to `gomax_marketing_agent`
4. Rename `SUPABASE_SERVICE_KEY` → `SUPABASE_SECRET_KEY` (or document the rename)
5. Run `uvicorn main:app` locally with real env vars from root `.env`

**Acceptance criteria:**
- `GET /health` → `{"ok": true}`
- `POST /api/reply` with correct payload → Claude reply written to Supabase thread
- Thread message has `who: "claude"` matching old format
- `POST /api/nudge` → GitHub dispatch confirmed (204 response from GitHub)
- `POST /api/ig?action=start` → valid OAuth URL returned
- `GET /api/ig?action=callback` with valid code → 302 redirect to app
- `POST /api/ig?action=publish` with unapproved post → 403 error

---

## Stage 2 — Backend Staging Verification

**Blocked on:** Founder staging access (still pending).

Tasks:
1. Deploy `backend/` to Railway staging service
2. Set all env vars in Railway dashboard
3. Run health check: `curl https://<railway-url>/health`
4. Test each API endpoint with Postman / curl

**Acceptance criteria:**
- `/health` returns 200
- `/api/reply` writes correct thread message to staging Supabase
- `/api/nudge` dispatches watcher agent on staging repo
- `/api/ig` OAuth flow completes end-to-end (requires Meta app redirect URI set to staging URL)
- No `500` errors under normal use

---

## Stage 3 — Frontend Readiness

**Goal:** New Next.js frontend has feature parity with existing Control Room.

Tasks:
1. Implement post detail drawer
2. Implement chat thread UI with `/api/reply` call
3. Implement approve button with Supabase write
4. Implement Instagram connect/check in Settings panel
5. Add `/m/` and `/_blob/` rewrites to `frontend/vercel.json`

**Acceptance criteria:**
- Sign in → inbox loads with correct data
- Open a post → detail drawer opens
- Send a chat message → Claude replies within 30 seconds
- Approve a post → status changes in Supabase + visible in old Control Room simultaneously
- Instagram connect → OAuth flow completes → account shows as connected
- Mobile layout matches old Control Room

---

## Stage 4 — API Compatibility Testing

Run with both old and new backends pointed at the same staging Supabase:

| Test | Expected |
|---|---|
| POST /api/reply: `{col, id}` (old format) | Should return 422 (new format) — confirm old frontend must still use old backend |
| POST /api/reply: `{collection, id, thread}` (new format) | 200, reply written, `who: "claude"` |
| POST /api/ig?action=callback (browser GET) | 302 redirect to `/?ig=connected#settings` |
| POST /api/ig?action=publish with approved post | 200, published |
| POST /api/ig?action=publish with unapproved post | 403 |
| POST /api/ig?action=due with valid CRON_SECRET | Publishes due approved posts |
| POST /api/nudge rapid fire (3 times in 10s) | Only 1 GitHub dispatch sent |

---

## Stage 5 — Authentication Testing

| Test | Expected |
|---|---|
| Sign in with owner email | Access to all 7 tabs including Admin |
| Sign in with team email | Access to 6 tabs, no Admin |
| Sign in with unknown email | Error: "not on team list" |
| Expired session | Redirected to login |
| Password reset email | Email received, link works |

---

## Stage 6 — Workspace Isolation Testing

| Test | Expected |
|---|---|
| Switch to GoMax workspace | Only GoMax posts visible |
| Switch to Mehshafa workspace | Only Mehshafa doc visible |
| Write a post as GoMax workspace | `business: "gomax"` in data |
| Confirm Mehshafa data not in GoMax view | True |

---

## Stage 7 — Integration Testing

| Integration | Test | Expected |
|---|---|---|
| Anthropic | Send chat message | Claude replies in <30s |
| GitHub Actions | POST /api/nudge | Watcher run starts in GitHub Actions |
| Meta Graph (Instagram) | Full OAuth → publish | Post appears on Instagram |
| Supabase Realtime | Update a post from another browser | First browser auto-updates |
| Agent scheduler | Let scheduler.py run past a cron time | Agent run logs appear in Railway |

---

## Stage 8 — Existing Production Data Compatibility

| Check | Method | Expected |
|---|---|---|
| All existing posts load | Load production data via new frontend | 320 GoMax docs visible |
| Approval records intact | Check approvals in new Inbox panel | Approved posts show correctly |
| History entries preserved | Open any post | History visible in detail drawer |
| IG connections readable | Settings → Instagram | Accounts show as connected |
| Members list correct | Admin panel | 1 owner + team members listed |

**Risk:** `ig_connections` stored in old backend's Postgres table is NOT readable by new backend (BUG-10). Must add a migration step to copy `ig_connections` rows into `docs` collection OR update `ig.py` to read from both tables. Decide before cutover.

---

## Stage 9 — Controlled Deployment

1. Deploy new frontend to Vercel as a **separate project** (`gomax-new.vercel.app`)
2. Keep old `gomax-control-room.vercel.app` live and unchanged
3. Have Sharad test the new URL for 1 week — normal daily usage
4. Zero production data writes from new frontend until sign-off
5. After sign-off: proceed to Stage 10

---

## Stage 10 — Domain Cutover

**Prerequisites before domain move:**
- [ ] Meta app `redirect_uri` updated to new Vercel URL in Facebook Developer Console
- [ ] Supabase Auth URL Configuration updated with new domain
- [ ] `ALLOWED_ORIGINS` on Railway updated with new domain
- [ ] `META_REDIRECT_URI` on Railway updated with new domain
- [ ] `SITE_URL` on Railway updated with new domain
- [ ] Any cached OAuth sessions will be invalidated — users must re-authenticate

**Cutover steps:**
1. Add custom domain to new Vercel project (or point existing domain)
2. Set old Vercel project to redirect to new URL (3-5 minute DNS propagation)
3. Monitor error rates in Railway logs and Supabase dashboard
4. Keep old Vercel project live (paused, not deleted) for 72 hours

**DNS note:** After pointing the domain, any in-flight OAuth flows on the old URL will fail. Time the cutover for a low-activity period (Sunday morning IST).

---

## Stage 11 — Monitoring

For 72 hours post-cutover:

| Signal | Watch | Alert threshold |
|---|---|---|
| Railway API error rate | Railway logs | >1% 5xx responses |
| Supabase connections | Supabase dashboard | >80% of connection pool |
| Agent scheduler | Railway scheduler logs | No runs at expected times |
| Anthropic API | Reply success rate | <95% success |
| Instagram OAuth | Supabase `ig_connections` | Unexpected disconnections |

---

## Stage 12 — Rollback

**Rollback trigger:** Any Stage 11 alert fires AND cannot be fixed within 2 hours.

**Rollback procedure (all reversible within 5 minutes):**

1. In Vercel: repoint domain back to old `control-room/` project
2. In Meta Developer Console: revert `redirect_uri` to `gomax-control-room.vercel.app/api/ig?action=callback`
3. In Supabase Auth: revert Site URL
4. Railway services: stop (do not delete)

**What is NOT reversible:**
- Any posts published to Instagram during the new stack period — these stay published
- Any Supabase rows written by new backend — these stay (but are compatible with old stack)
- DNS TTL: if TTL was lowered before cutover, propagation on rollback takes ≤5 min; if not, up to 1 hour

**Rollback must be pre-tested:** Before cutover, do a dry run of the domain swap on a staging subdomain and confirm the old stack serves correctly.

---

## Current Status

**Can production be safely cut over now?**

**❌ No.** 

Blockers:
1. 24 features not implemented in new frontend
2. 10 confirmed bugs in new backend
3. No staging environment (founder access pending)
4. No cutover testing completed
5. Railway not deployed

Estimated minimum additional work before cutover readiness:
- Fix backend bugs: 2–3 days
- Implement detail panel + write operations: 5–7 days
- Staging testing: 3–5 days (after staging access arrives)
- Controlled parallel run: 7 days
- **Total: ~3–4 weeks from today**
