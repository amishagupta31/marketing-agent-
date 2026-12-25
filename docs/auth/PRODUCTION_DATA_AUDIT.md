# Production data preservation audit

Run 21 Dec 2026, 16:5x IST, against Supabase project `dmpyizhgwuogusqoftxr`
(production). **Read-only: every statement was a `SELECT`, sent with
`read_only: true`.** No write, update, delete, migration or deployment was
executed, by this audit or by any of the authentication work that preceded it.

Reproduce with `python scripts/qa/production_audit.py --backup <dir>`; that
script refuses to send a statement that does not begin with `SELECT`/`WITH` or
that contains a write keyword.

Compared against backup `20261217T083917Z` (17 Dec 2026, 08:39 UTC) in
`C:/projects/gomax-backups/`.

---

## Verdict

**No production record has been deleted, reset or overwritten.** Every
document, user, membership, workspace, approval and post that existed in the
17 Dec backup is still present. Zero documents missing, zero top-level fields
removed. Two discrepancies were found; neither was caused by this work and one
is a small, recoverable loss inside a single post's history — both are in
section 3.

---

## 1. Verified

### 1.1 Row counts (backup → live)

| Table | Backup | Live | |
|---|---|---|---|
| `public.docs` | 321 | 325 | grew by 4 |
| `public.members` | 1 | 2 | grew by 1 — see D1 |
| `public.ig_connections` | 0 | 0 | same |
| `auth.users` | 1 | 2 | grew by 1 — see D1 |
| `storage.objects` | 0 | 0 | same |

### 1.2 Documents, per collection

| Collection | Backup | Live | Content |
|---|---|---|---|
| `approvals` | 16 | 16 | **byte-identical** |
| `aiApprovals` | 2 | 2 | **byte-identical** |
| `fixApprovals` | 1 | 1 | **byte-identical** |
| `businesses` | 2 | 2 | **byte-identical** |
| `aiReels` | 4 | 4 | **byte-identical** |
| `posts` | 118 | 118 | all 118 ids present; 16 edited |
| `ideas` | 67 | 69 | 2 added, 1 edited, none missing |
| `tasks` | 64 | 65 | 1 added, none missing |
| `reports` | 35 | 36 | 1 added, none missing |
| `agents` | 6 | 6 | 5 edited (`lastRun`, `lastNote` only) |
| `growth` | 2 | 2 | 1 edited (`analyseNote`) |
| `meta` | 4 | 4 | only `meta/agent` edited |

Checksums are the same canonical SHA-256 the backup tool computes
(`scripts/backup/backup_supabase.py`), recomputed from live rows.

**Every decision record is byte-identical.** All 16 approvals keep the same
id, `decision` and `version`:
`2026-11-20-reel-kaunsa` v4 · `…__cover` v2 · `2026-11-20-stories` v3 ·
`2026-11-21-carousel-bagcode` v4 · `2026-11-22-carousel-dealer` v3 ·
`2026-11-23-reel-khokhli` v10 · `2026-11-24-reel-galtipakdo` v5 ·
`2026-11-24-reel-pankha` v7 · `2026-11-24-static-gurunanak` v3 ·
`2026-11-26-carousel-tileontile` v3 · `2026-11-27-reel-tiku1` v5 ·
`2026-11-30-reel-galti2` v3 · `2026-11-30-reel-tau-adalat-ep01` v5 ·
`2026-12-04-reel-cement-vs-adhesive` v4 · `2026-12-13-reel-sampling` v6 ·
`2026-12-14-reel-factory` v7. All `decision: yes`.

`meta/goal`, `meta/accounts` and `meta/business` are unchanged.

### 1.3 Field-level check

Every document that changed since the backup was compared key by key.
**No top-level key was removed from any document**, with the single exception
in D2. All 16 edited posts gained or edited `history`, `youtube`, `caption`,
`version`, `status` or a chat thread — the shape of normal work. Media
references, captions and versions are intact; `tests/static/check_static.py`
confirms all 350 media paths an active post points to still exist.

### 1.4 Roles and memberships

| Email | Role | Name |
|---|---|---|
| `gomaxindustries2272@gmail.com` | `owner` | GoMax / Sharad |
| `amishah9883@gmail.com` | `owner` | GoMax Amisha |

The original owner is unchanged: same e-mail, same role, same name, same auth
user id `fcb1008e-…`, created 23 Nov 2026. No role value was altered. The
second row is D1.

`public.members` still has exactly three columns (`email`, `role`, `name`) and
the `role` CHECK still allows only `owner` and `team`.

### 1.5 Instagram connections

**There are none, and there never have been.** `public.ig_connections` holds 0
rows, in the backup and live. None of the three accounts in `meta/accounts`
(`main` → @_gomax_industries, `new` → @gomaxindustries, `mehshafa`) carries a
`provider`, `connected`, `connectedAt` or `handle` change; they hold only
`id`, `name`, `handle`, `business`, `postedBy`, exactly as in the backup.

No post has a `published` record: **nothing has ever been published through
the application**, by either provider. Publishing has been done by hand.

So there is no connection to preserve, re-associate or migrate, and no
publishing history at risk.

### 1.6 Nothing from this work is in production

| Check | Result |
|---|---|
| `claim_publish`, `release_publish_claim` functions | **absent** — `supabase/publish_claim.sql` was not applied |
| Posts with a `publishing` key | 0 — no claim was ever written |
| `docs` rows in collection `ig_connections` | 0 — the old code path left nothing behind |
| `workspace_id` / `user_id` / `suspended_at` / `active` columns anywhere in `public` | none — Phase 2 was not applied |
| Functions in `public` | the original six: `can_write`, `doc_merge`, `is_member`, `is_owner`, `kick_watcher`, `only_members_signup` |
| RLS policies | the original six: `docs_read/insert/update/delete`, `members_self`, `attachments_upload` |
| Triggers | the original two: `kick_watcher` on `docs`, `only_members_signup` on `auth.users` |
| `ig_connections` columns | the original seven; unchanged |

The backend and frontend changes are code in this working tree. Nothing has
been committed, pushed or deployed, and the live Control Room still serves
`control-room/` at commit `6b22082`-era behaviour.

---

## 2. Is the `public.ig_connections` change a data migration?

**No. It is a code-level integration change only.**

The new backend used to read and write a `docs` collection called
`ig_connections`; it now reads and writes the real `public.ig_connections`
table, which is where `control-room/api/ig.js` already writes. No SQL was
written for it, no row was moved, and no row exists to move: both locations
hold 0 rows.

The only SQL this project adds is `supabase/publish_claim.sql`, which creates
two functions and touches no table, no row and no policy. It has not been
applied. Its rollback is `supabase/publish_claim_rollback.sql`.

---

## 3. Discrepancies

### D1 — A second `owner` was added to the team list (not by this work)

| | |
|---|---|
| What | `amishah9883@gmail.com`, name "GoMax Amisha", role **`owner`**, in `public.members`; matching `auth.users` row `7c737a65-…` |
| When | Auth user created **19 Dec 2026, 13:33 UTC**; last sign-in 21 Dec 2026, 07:02 UTC |
| Was it this work? | **No.** It predates this session by two days. The `only_members_signup` trigger refuses an `auth.users` insert unless the `members` row already exists, so the membership row was created on or before 19 Dec 13:33 UTC. This session made no production write at all. |
| Why it matters | `owner` is not a read-only role. It can approve posts, undo approvals, set the follower goal, connect Instagram, publish, and reach the admin endpoints. CLAUDE.md says approval is Sharad's decision alone. |
| What I did | Nothing. Reporting it. |
| What to decide | Confirm with Sharad that this account is intended, and whether `owner` is the right role for it or whether `team` is. Changing it is one UPDATE on `public.members`; **I have not run it.** |

`public.members` has no `created_at`, so the exact insertion time of the
membership row cannot be read — only bounded, as above.

### D2 — One post lost 3 history lines on 18 Dec (not by this work)

| | |
|---|---|
| What | `posts/2026-11-30-reel-galti2`: history went from 21 entries to 20. Three entries disappeared and two were added. |
| Lines lost | "Sharad picked hook 1: Is kitchen mein 3 galtiyan hain…" (3 Dec, by GoMax / Sharad) · "v3 (Sharad 3 Dec): female voice; GoMax named on answers…" (by Claude) · "Reviewed v3: needs fix, 5 virality gate answers + named visual hook missing." (4 Dec, by Reviewer) |
| When | 18 Dec 2026, 13:24 UTC (18:54 IST) |
| By what | The watcher agent, which added the two new lines in the same write. |
| Cause | **A hard 20-entry cap in `scripts/cr.py`** — lines 104 and 151 write `{"history": h[-20:]}`. The agent read 21, appended 2, then kept only the last 20, dropping backup indices 0, 1 and 2. The live array is exactly the backup's entries 3-20 followed by the 2 new lines. `control-room/index.html:1221` and `control-room/api/ig.js` cap at 30, so the three writers disagree. (An earlier draft of this audit blamed a read-modify-write race, S13-class; the ordering evidence rules that out.) |
| Was it this work? | **No.** Three days before this session; this session made no production write. |
| Recoverable? | **Yes**, in full, from the 17 Dec backup: `C:/projects/gomax-backups/dmpyizhgwuogusqoftxr-20261217T083917Z/data/docs/posts.json`. Restoring it is a write, so it has not been done. |
| Scope | **Systematic, not a one-off.** One document has lost entries so far, but the cap fires on any post whose history reaches 21. Live posts already at or over it: `2026-12-14-reel-factory` (22), `2026-11-20-reel-kaunsa`, `2026-11-23-reel-khokhli`, `2026-11-24-reel-galtipakdo`, `2026-11-24-reel-pankha`, `2026-11-27-reel-tiku1`, `2026-11-30-reel-tau-adalat-ep01` (21 each), and three at exactly 20. Each loses its oldest lines on the next `cr.py history` write. 123 documents carry history; 663 entries live. |

---

## 4. Unverified

| What | Why |
|---|---|
| Anything that happened between 17 Dec 08:39 UTC and now, judged as *intended* | There is no backup newer than 17 Dec. Loss can be ruled out (it has been); intent cannot be checked against a snapshot. |
| The exact moment the second membership row was inserted | `public.members` has no timestamp column. Bounded by the auth user and the signup trigger. |
| Vercel and GitHub project settings, and all secret values | No access, and no value of any secret was read by design. |
| Instagram token contents | Nothing to read: zero rows. The audit only ever asked whether a token is non-empty, never for its value. |
| Legacy UI behaviour after the two `control-room/api/*.js` hardening edits | `tests/ui/test_baseline.py` needs a Chromium install; it was not run. The edits are in the Vercel functions, which that suite does not exercise, and both files still parse (`node --check`). |
| Uploaded attachments | `storage.objects` is 0, in the backup and live. Nothing to verify. |

---

## 5. Migrations still required

| # | Migration | Status | Blocking what |
|---|---|---|---|
| M1 | `supabase/publish_claim.sql` | Not applied | The new backend refuses to publish without it (by design). Needed before the new stack publishes anything. Additive; rollback provided. |
| M2 | `ig_connections.workspace_id` (Phase 2, M-07 in `scripts/migration/phase2_multi_tenant.sql`) | Not applied — **and `control-room/api/ig.js` already writes that column** | **This is a live defect.** The production INSERT at `control-room/api/ig.js:199` sends `workspace_id`, which the table does not have, so the first Meta "connect" in production would fail with a PostgREST 400. It has never been hit because no account has ever been connected. Fix by applying M-07 or by removing the field from that INSERT — **do not change it without deciding which**. |
| M3 | The rest of `scripts/migration/phase2_multi_tenant.sql` (workspaces, workspace_members, invitations, audit_log, `docs.workspace_id`) | Not applied; staging does not exist yet | Multi-tenancy. Out of scope for the authentication work; unchanged by it. |
| M4 | `members.user_id` (optional) | Not applied | Nothing. The backend keys membership on the verified e-mail, exactly as the live RLS functions do, and prefers `user_id` only where that column exists. |

No data migration is required for anything the authentication work changed.

---

## 6. Remaining risks

| # | Risk | Severity | Action |
|---|---|---|---|
| R1 | **The newest backup is four days old (17 Dec).** Four days of posts, ideas, tasks and reports exist only in production. | High | Take one now: `python scripts/backup/backup_supabase.py`. Do it before applying any migration. |
| R2 | A second account holds `owner`, which can approve and publish (D1). | High, pending confirmation | Sharad confirms the account and the role. |
| R3 | `api/ig.js` writes a column the database does not have (M2), so Instagram connection is broken in production today. | High for the Instagram migration | Decide M-07 or a code change before the connect flow is used. |
| R4 | **`scripts/cr.py` truncates history to the last 20 entries** (lines 104, 151), while the Control Room and `api/ig.js` keep 30. Seven live posts are already over 20 and lose their oldest lines on the next agent write (D2). | High | Raise the cap in `cr.py` to 30 to match the other writers, **before** restoring D2's lines — otherwise the restoration is truncated again on the next write. |
| R5 | `mailer_autoconfirm: true` — a login is confirmed instantly, and the legacy page still offers self-service first sign-up to any address on the team list. | Medium (S02) | Turn email confirmation on before adding another member. |
| R6 | 3 history lines from D2 are only in the backup. | Low | Restore them, as a deliberate, logged write, once Sharad agrees — after R4. Plan: `docs/auth/REMEDIATION_PLAN.md`. |
| R7 | Approvals are intact but unprotected from the agents, which hold the service key. | Medium (S01) | Unchanged by this work; the new backend closes the HTTP path, not the agents' direct key. |

---

## 7. Statement

During the authentication and authorization work and during this audit:

* no production row was inserted, updated or deleted;
* no migration or DDL was executed on any database;
* no deployment was made, and no commit was pushed;
* no Supabase user was created, reset or signed out;
* no Instagram token was read, written or transmitted;
* no secret value was printed, logged or stored.

The two discrepancies above both predate this session and were found, not
caused, by it. Neither has been "fixed" by touching production data.
