# Production Remediation Report — before cutover

**Date:** 21 December 2026 · **Status:** nothing has been executed against production.
Every finding below is evidence gathered read-only, or a plan rehearsed on a local copy of the backup.

Four things wait on an explicit decision:

| # | Decision needed | From |
|---|---|---|
| 1 | Is the second `owner` account authorised? | Sharad |
| 2 | Restore the 3 lost history lines on `posts/2026-11-30-reel-galti2`? | Sharad |
| 3 | Does an Instagram connection belong to a workspace, and is `account_id` still globally unique? | Architecture |
| 4 | ~~Window A breaks the Approve button~~ — **closed 22 Dec.** `workspace_id` now carries `default 'gomax'`, so no writer has to change and no deploy has to be ordered against the migration. 29/29 rehearsal checks pass, including the Approve button. | — |

---

## 1 — Fresh backup

Taken with `python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups`.

| | |
|---|---|
| Folder | `C:/projects/gomax-backups/dmpyizhgwuogusqoftxr-20261221T124427Z` |
| Taken at | **2026-12-21T12:44:27Z** (18:14 IST) |
| Contents | 325 documents across 12 collections · 2 members · 0 `ig_connections` · 2 auth users · 0 storage objects · 18 files |
| Integrity | **18 of 18 file SHA-256 checksums match the manifest, 0 mismatched** |
| Readable? | Yes — every JSON file parses; `schema.sql` and `triggers.sql` are present |
| Recoverable? | **Yes.** `python tests/restore/run_restore_test.py <folder>` rebuilt it in a throwaway Postgres: 325 docs, 2 members, 0 connections, "all counts and checksums match", **14/14 security checks pass**, exit 0 |

Per-collection checksums were recorded. The five collections that carry decisions are **byte-identical to the 17 December backup**: `approvals` `6f62560a…` (16 rows), `aiApprovals` `e35599011…`, `aiReels` `4113f3b5…`, `businesses` `57178eed…`, `fixApprovals` `ee94002b…`. The collections that grew: `posts` 118, `ideas` 69, `tasks` 65, `reports` 36, `agents` 6, `growth` 2, `meta` 4.

**The 17 December backup was not overwritten.** It was re-read and re-tested in place: `taken_at 20261217T083917Z`, 321 docs / 1 member / 0 connections, 18 files, restores clean, 14/14 checks pass.

One test-harness correction was needed to get there: `tests/restore/pglite_restore.mjs` expected a hard-coded 2 member rows. It now derives the number from the backup. This was a stale test, not a data fault — see D1 below for why the count changed.

> **Gap worth knowing.** `auth_users.json` holds id, email, confirmation and sign-in times — Supabase does not export password hashes. A restore into a fresh project brings back all the data but **no one can log in** until each member is re-invited. The backup is a data backup, not a full account backup.

---

## 2 — The second `owner` account

**Nothing was changed.** The role still reads `owner`, the membership row is intact, the auth account is untouched.

| | |
|---|---|
| Email | `amishah9883@gmail.com` |
| Name on the membership row | `GoMax Amisha` |
| Role | `owner` — the same level as Sharad: can Approve, publish, and change the goal |
| Auth user id | `7c737a65-c784-4ad5-813f-1ea8c96231ea` |
| Account created | **19 Dec 2026, 13:33:48 UTC** |
| Confirmed | 0.046 s later — `mailer_autoconfirm: true`, so no email was ever sent or clicked |
| Invited? | **No.** `invited_at` is NULL and `confirmation_sent_at` is NULL: this was a self-service sign-up, not an invitation |
| Last sign-in | 21 Dec 2026, 07:02 UTC |
| Acted in production | Yes — requested changes on `posts/2026-12-20-reel-tau-adalat-ep02` on 21 Dec, 12:33 IST |

**How it was created.** `public.members` must already have contained the row before 13:33 on 19 Dec, because the `only_members_signup` trigger rejects any sign-up whose email is not on that list. Nothing shipped can write that row: the legacy Control Room only reads `members`, `scripts/cr.py` and `scripts/apply_inbox.py` write only to `docs`, and the new FastAPI invite endpoint has never been deployed. **The row was inserted directly, with the service key or through the Management API SQL editor.**

**Authorisation history: none exists.** `auth.audit_log_entries` is empty (0 rows). There is no invitation record, no inbox file, no history entry on any document, and no note in the repository.

**The one connection that can be made.** Every commit in this repository is authored by `amishagupta31 <amishah9883@gmail.com>` — the same address — on 18, 19 and 21 December. The account belongs to the developer carrying out this migration, who provisioned themselves as owner. That explains it; it does not authorise it.

**A side effect to be aware of either way.** `control-room/index.html` labels chat messages with `state.isOwner ? "Sharad" : state.me`. Any message this account posts is **shown as "Sharad"**, while `history` correctly records "GoMax Amisha". The audit trail and the visible name disagree for every owner who is not Sharad.

### For Sharad to confirm

1. Did you authorise `amishah9883@gmail.com` (GoMax Amisha) to have an account at all?
2. Did you authorise it at **owner** level — able to Approve posts and publish to Instagram?
3. If yes, may it stay at `owner`, or should it move to `team` for the rest of the migration?

Until that answer arrives, **both accounts stay exactly as they are.** No role change, no deletion, no password reset. If the answer is "not authorised", the safe first step is to demote to `team` (one UPDATE on `public.members.role`) rather than delete, so the audit trail survives.

---

## 3 — Recovering the 3 lost history lines

### What happened, and why

`posts/2026-11-30-reel-galti2` went from 21 history entries to 20 on **18 Dec 2026, 13:24 UTC**, when the watcher agent added two new lines.

The cause is **not** a race and **not** the 30-entry cap. `scripts/cr.py` kept only the last **20** entries — `merge(col, i, {"history": h[-20:]})` at lines 104 and 151 — while `control-room/index.html:1221` and `control-room/api/ig.js` both keep **30**. The agent read 21, appended 2, and wrote back 20. Listing both arrays in order confirms it exactly: the live array is the backup's entries 3→20 followed by the 2 new lines. 21 + 2, truncated to 20.

**This is systematic.** Any post that reaches 21 entries loses its oldest lines on the next `cr.py history` write. Live posts already at or over the old cap:

| Post | Entries |
|---|---|
| `2026-12-14-reel-factory` | 22 |
| `2026-11-20-reel-kaunsa`, `2026-11-23-reel-khokhli`, `2026-11-24-reel-galtipakdo`, `2026-11-24-reel-pankha`, `2026-11-27-reel-tiku1`, `2026-11-30-reel-tau-adalat-ep01` | 21 each |
| `2026-11-30-reel-galti2` (already truncated), `2026-12-04-reel-cement-vs-adhesive`, `2026-12-04-reel-pureclean-talking-tile` | 20 each |

123 documents carry history; 663 entries are live. A direct comparison of both backups confirms **`galti2` is the only document that has lost anything so far**.

### Already done: the cap is closed

`scripts/cr.py` lines 104 and 151 now read `h[-30:]`, matching the other two writers. This is a repository change only — nothing was deployed and no production data was touched — and it cannot lose data; it only stops the truncation. `tests/static/check_static.py` gained a check that fails if the three writers ever disagree again (70/70 checks pass).

**This had to come first.** Restoring 23 entries while `cr.py` still kept 20 would have been undone by the very next agent write.

### The three lines

| # | By | When | What |
|---|---|---|---|
| 1 | GoMax / Sharad | 3 Dec, 11:12 am | "Sharad picked hook 1: Is kitchen mein 3 galtiyan hain. Tum kitni pakdoge? (curiosity)" |
| 2 | Claude | 04 Dec, 01:36 AM IST | "v3 (Sharad 3 Dec): female voice; GoMax named on answers + logo on cards; cards no longer overlap the header. 38 s. Needs your Approve." |
| 3 | Reviewer | 04 Dec, 10:40 AM IST | "Reviewed v3: needs fix, 5 virality gate answers + named visual hook missing." |

Source: `C:/projects/gomax-backups/dmpyizhgwuogusqoftxr-20261217T083917Z/data/docs/posts.json`.

### The restoration — prepared, not run

**File:** `supabase/history_restore_galti2.sql`

It is **not** a document replacement. It is one `doc_merge` call, which is `data = data || patch` — a single-key merge that touches `data->'history'` and nothing else. Every other field keeps its current value, and the 20 entries live today keep their order; the three restored lines go back at the front, where they were. The script opens a transaction, refuses to run unless the history is exactly 20 entries long, prints a verification row, and can be rolled back.

**Rehearsed** against a restored copy of the fresh backup (`tests/migration/history_restore.mjs`) — **9/9 pass**:

```
PASS patch runs                                    PASS no other field of the post changed
PASS history is 23 entries                         PASS every field the post had is still there
PASS the 3 lost lines are back, at the front       PASS no other document changed
PASS the 20 live entries are unchanged, in order   PASS document count unchanged
PASS re-running the patch is refused by the guard
```

**Waiting on Sharad's approval to run.**

---

## 4 — Instagram connections and `workspace_id`

### What M-07 does

```sql
alter table public.ig_connections add column if not exists workspace_id text
  references public.workspaces(id);
alter table public.ig_connections alter column workspace_id set not null;
```

Additive, with no backfill: the table has 0 rows and always has. Rollback is one `drop column`.

### The relationship it intends — and the gap

M-07 makes every Instagram connection belong to exactly one workspace, enforced by a foreign key and NOT NULL. But it **does not change the primary key**, which is still `account_id` alone. So the table remains globally keyed: two workspaces cannot both connect an account whose id is `main`, and whoever connects second overwrites the first workspace's token through `Prefer: resolution=merge-duplicates`.

Today that is harmless — one workspace, three account ids. It stops being harmless the moment a second workspace connects Instagram. **The architectural decision:** either the primary key becomes `(workspace_id, account_id)`, or account ids are documented as globally unique across all workspaces and the UI enforces it. M-07 as written does neither, and should not be applied as the final word on multi-tenancy.

### Instagram connection is broken in production right now

`control-room/api/ig.js:205` already sends `workspace_id: "gomax"` in the INSERT — committed in `60c627d`, deployed, and the column does not exist. PostgREST rejects the row with `PGRST204`.

Worse, **it failed silently**. That one `fetch` at line 204 was the only database write in the file without an `if (!r.ok) throw` check. The OAuth callback carried on, wrote `connected: true` into `meta/accounts`, and redirected to `?ig=connected`. The Control Room would show the account as connected with **no token stored**, and publishing would then fail with "not connected".

**Fixed in the repository on 22 Dec** — the write is now checked and throws `db write 400 (token not saved)` instead of reporting success. This is not deployed. It makes the failure visible; it does not make connect work. Only M-07 does that.

This has never been hit: zero accounts have ever been connected, and no post has ever been published.

### Tested, in place of staging

The founder's staging project does not exist yet, so the migration was rehearsed where it can be rehearsed honestly: the same SQL, over the same data, in an in-memory Postgres loaded from the fresh backup, with `auth.users` seeded from the backup so the member migration runs for real.

```
python tests/migration/run_m07_test.py C:/projects/gomax-backups/dmpyizhgwuogusqoftxr-20261221T124427Z
26/26 checks pass
```

**It found a bug that would have failed the whole window.** In the `workspaces_member_read` policy, `where wm.workspace_id = id` — the unqualified `id` resolves to `workspace_members.id`, a uuid, not `workspaces.id`, text. Window A aborted with `operator does not exist: text = uuid`. Fixed in place to `workspaces.id`. Had this run against staging or production first, Window A would have stopped at M-01 with four tables half-created.

What the rehearsal then confirmed:

- M-07 adds the column as NOT NULL with the foreign key; **the 7 original columns are unchanged**.
- `ig_connections` stays empty; RLS stays on with zero policies; **neither a team login nor an owner login can read Instagram tokens**, before or after.
- The `api/ig.js:205` INSERT succeeds after M-07, is rejected without a `workspace_id`, and is rejected with an unknown workspace.
- All 325 documents survive, every document gets `workspace_id = 'gomax'` except the business documents, which get their own id.
- The existing authorisation baseline is unchanged: team reads all docs, team cannot write approvals or `meta/goal`, owner can.
- M-03 migrates both real members to `workspace_members` with the right roles.

### The blocker was not M-07 — it was M-04 and M-06 (now fixed)

Window A also makes `docs.workspace_id` NOT NULL and requires it on insert. **Every writer that upserts a document sends no `workspace_id`**, so as the migration was written, every one of them failed:

| Writer | Path | As written | With `default 'gomax'` |
|---|---|---|---|
| `control-room/cr-shim.js:181` (`.set()`) — the Approve button | browser, authenticated role | **Rejected** | Works |
| `scripts/cr.py:66` (`setdoc`) | agent, service key | **Rejected** | Works |
| `control-room/api/ig.js:44` (`mergeDoc`) | server, service key | **Rejected** — and it throws, breaking the connect flow | Works |
| `backend/routers/data.py:88`, `backend/services/supabase_service.py:47` | new stack | **Rejected** | Works |
| `doc_merge` RPC — `cr.py merge`, `.update()`, 22 call sites in `index.html` | UPDATE only | Unaffected | Unaffected |

PostgREST turns `Prefer: resolution=merge-duplicates` into `INSERT … ON CONFLICT DO UPDATE`, and NOT NULL is checked on the proposed row before the conflict is detected — so **even updating a document that already exists fails**. Both are proven in the rehearsal.

In plain terms: the eight `.set()` call sites in the Control Room include **Approve, Approve cover, approve script, Save profile, Save accounts, the fix go-ahead, and the follower goal**. Applying Window A as written to production breaks the Approve button.

### How R5 was closed — 22 December

The fix is one word in the migration, not five application deploys:

```sql
alter table public.docs add column if not exists workspace_id text
  default 'gomax' references public.workspaces(id);
```

Existing rows are filled by the `ALTER` itself, new rows get `'gomax'` when a writer says nothing, and the
`docs_insert` policy still refuses an explicit NULL. The same default is now on `ig_connections.workspace_id`.
M-05a becomes a no-op; M-05b and M-05c still correct the business documents.

Nothing has to be deployed before or after the migration, which also removes the ordering hazard that broke
Instagram connect in the first place. The rehearsal now proves the writers survive — **29/29**:

```
PASS app: the Approve button still works (owner .set() on approvals, no workspace_id)
PASS app: cr.py setdoc / ig.js mergeDoc create a NEW doc without workspace_id
PASS app: upserting an EXISTING doc without workspace_id still works
PASS app: an INSERT without workspace_id still works, defaulting to gomax
PASS app: a team login still cannot approve after the migration
PASS app: an explicit NULL workspace_id is still refused
```

**The contract that comes with it,** written into the migration at M-04: the default is correct only while
GoMax is single-tenant. Before a second workspace writes documents, update the five writers to send
`workspace_id` explicitly, then `alter table public.docs alter column workspace_id drop default;`. Until then a
writer that forgets lands in `gomax`, which is where it belongs today. This is the ordinary expand → migrate →
contract sequence, and it is the only part of multi-tenancy this migration defers.

### Recommendation

1. **Apply Window A** once the second-owner question is settled. The writers need no change; the default
   handles them. Run it in a transaction and check the M-05 verification queries before committing.
2. M-07 goes **before** any `ig.js` deploy, not after — it is what unbreaks Instagram connect.
3. ~~Add the missing `if (!r.ok) throw` on `api/ig.js:204`~~ — **done 22 Dec**, in the repository. A failed
   token write now throws instead of redirecting to `?ig=connected`.
4. Settle the primary key question before a second workspace connects Instagram. Noted in the migration at M-07.

`workspace_id` has **not** been removed from anything, and no production SQL has been applied.

---

## 5 — Unresolved production risks

| # | Risk | Severity | Status |
|---|---|---|---|
| R1 | Backup was 4 days old | High | **Closed** — fresh verified backup, 21 Dec |
| R2 | A second account holds `owner` with no authorisation record | High | **Open** — waiting on Sharad (§2) |
| R3 | `api/ig.js` writes a column that does not exist, and reports success anyway | High | **Half closed** — the silent-success half is fixed in the repository (`api/ig.js:206`); connect stays broken in production until M-07 is applied *or* that deploy ships (§4) |
| R4 | `cr.py` truncated history to 20 while other writers kept 30 | High | **Closed** — cap raised to 30, static check added |
| R5 | Window A breaks every document-creating writer, including Approve | ~~Critical~~ | **Closed 22 Dec** — `default 'gomax'` on both columns; 29/29 rehearsal checks (§4) |
| R6 | 3 history lines exist only in the backup | Low | **Open** — patch prepared and rehearsed, awaiting approval (§3) |
| R7 | `mailer_autoconfirm: true` and self-service sign-up is open to any listed email | Medium | **Open** — this is how the second owner got in |
| R8 | The agents hold the service key, so they can write approvals directly | Medium | **Open** — the new backend closes the HTTP path, not the key |
| R9 | Backups cannot restore logins (no password hashes) | Medium | **Open** — a restore needs every member re-invited |
| R10 | Owner chat messages are all labelled "Sharad" regardless of who wrote them | Medium | **Open** — audit trail and display disagree (§2) |
| R11 | Staging does not exist; migrations are rehearsed locally instead | Medium | **Open** — founder must create the project |

---

## 6 — Exactly what would change

### Changed in this phase (repository only — nothing deployed, nothing committed)

| File | Change | Why |
|---|---|---|
| `scripts/cr.py` | lines 104, 151: `h[-20:]` → `h[-30:]` | Stops history truncation; prerequisite for §3 |
| `scripts/migration/phase2_multi_tenant.sql` | line 90: `wm.workspace_id = id` → `wm.workspace_id = workspaces.id` | Window A aborted without it |
| `scripts/migration/phase2_multi_tenant.sql` | M-04 and M-07: `default 'gomax'` on `workspace_id`, with the contract for dropping it; M-07 ordering note corrected; hard-coded doc count removed from the M-05 check | Closes R5 without touching a single writer |
| `control-room/api/ig.js` | line 204: check the token write and throw on failure | A failed write reported `?ig=connected` with no token stored |
| `docs/auth/PRODUCTION_DATA_AUDIT.md` | D2 cause and scope corrected; R4 and R6 rewritten | The first write-up blamed a race; the cap is the real cause |
| `tests/static/check_static.py` | new check: all three history writers agree | 70/70 pass |
| `tests/restore/pglite_restore.mjs` | member-count expectation derived from the backup | Was hard-coded to 2 |
| `tests/migration/run_m07_test.py`, `tests/migration/m07_window_a.mjs` | **new** — Window A rehearsal, **29 checks** | Stands in for staging |
| `tests/migration/history_restore.mjs` | **new** — restoration rehearsal, 9 checks | Proves the patch is minimal |
| `supabase/history_restore_galti2.sql` | **new — NOT RUN** | §3, awaiting approval |
| `docs/auth/REMEDIATION_PLAN.md` | this report | — |

### SQL that would touch production — none of it has been run

| File | What it does | Gate |
|---|---|---|
| `supabase/history_restore_galti2.sql` | One `doc_merge` on `posts/2026-11-30-reel-galti2`, restoring `history` to 23 entries. Guarded, verified, reversible. | **Sharad's approval** |
| `scripts/migration/phase2_multi_tenant.sql` Window A | M-01 four new tables + policies · M-02 seed `workspaces` · M-03 members → `workspace_members` · M-04/M-05/M-06 `docs.workspace_id` · **M-07 `ig_connections.workspace_id`** | **Unblocked** — rehearsed 29/29. Waiting on the second-owner answer, since M-03 copies today's roles into `workspace_members` |
| Window B | Replaces `only_members_signup` with `only_invited_signup` | After Window A |
| Window C | Workspace-aware `is_member` / `is_owner` / `can_write` | After Window B |
| `supabase/publish_claim.sql` | `claim_publish` / `release_publish_claim` — the atomic publish lock the new backend needs | Only when the new stack is deployed |

### Role changes that would be made

**None without authorisation.** If Sharad says the second owner is not authorised, the single statement would be:

```sql
update public.members set role = 'team' where lower(email) = 'amishah9883@gmail.com';
```

No account is deleted, no membership removed, no password reset.

---

## Status

Phases 1–5 are complete. Phase 1 executed a backup — a read of production, and the only command run against it. Phases 2–5 performed no write, no migration and no deployment: every other statement sent to production in this work was a `SELECT` through the read-only auditor.

**Waiting for approval before any production write.**

### 22 December

Work that needed no production write and no pending decision:

- **R5 closed.** `workspace_id` now carries `default 'gomax'` in M-04 and M-07, so Window A no longer breaks the
  Approve button or any other writer. Rehearsal: 29/29.
- **R3 half closed.** `api/ig.js` no longer reports a connection it did not store.
- Static checks 70/70 · backend suite 112 passed · both backups still restore clean, 14/14.

Still waiting on: the second-owner answer (§2), approval for the history restoration (§3), and the
Instagram primary-key decision (§4). No production write has been made.
