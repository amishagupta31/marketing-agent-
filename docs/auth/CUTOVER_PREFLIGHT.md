# Production Cutover — Preflight and Approval Gate

**22 December 2026 · Nothing in this document has been run against production.**

The only command sent to production in this phase was `backup_supabase.py`, which reads. Every
migration result below comes from rehearsing the real SQL against the real production schema and
the real production data, restored into a throwaway in-memory Postgres.

| Verification | Result |
|---|---|
| Static checks | **70/70** |
| Backend suite | **112 passed** |
| Backup restoration (22 Dec backup) | **14/14**, all counts and checksums match |
| Window A rehearsal **+ rollback** | **39/39** |
| History restoration rehearsal | **9/9** |
| Data integrity, 21 Dec → 22 Dec | **nothing lost** |

---

## 1 — The backup is complete, readable and independently restorable

| | |
|---|---|
| Folder | `C:/projects/gomax-backups/dmpyizhgwuogusqoftxr-20261222T093858Z` |
| Taken at | **2026-12-22T09:38:58Z** (15:08 IST) |
| Project | `dmpyizhgwuogusqoftxr` |
| Contents | **328 documents** across 12 collections · 2 members · 0 `ig_connections` · 2 auth users · 0 storage objects · 18 files |
| File integrity | **18 of 18 SHA-256 checksums match the manifest** |
| Readable | Every JSON file parses; `schema.sql` and `triggers.sql` present |
| Independently restorable | **Yes** — rebuilt in a clean Postgres with no access to the live project: 328 docs, 2 members, 0 connections, *"all counts and checksums match"*, **14/14 security checks pass**, exit 0 |

Per-collection checksums are recorded in the manifest. Six collections are **byte-identical** to the
17 December baseline, five days and two backups later: `approvals` (16 rows, `6f62560a…`),
`aiApprovals`, `aiReels`, `businesses`, `fixApprovals`, `tasks`. Every approval ever given is intact.

**Nothing was lost between 21 and 22 December** (`scripts/migration/compare_backups.py`): 0 documents
lost, 0 fields removed, 0 history entries lost, members identical, both auth accounts present, storage
unchanged. The 3 new documents are 2 ideas and 1 report the agents wrote overnight.

The 17 December and 21 December backups are untouched and still restore clean.

> **Known limit.** Supabase does not export password hashes, so `auth_users.json` carries identities but
> not credentials. A restore into a fresh project returns all the data and **no one can log in** until
> each member is re-invited. For an in-place rollback — which is what Window A needs — this does not matter.

---

## 2 — Ordered SQL execution plan

Everything below is a rehearsed sequence. **Run Window A inside a single transaction.** Postgres does
transactional DDL, so if any statement fails, `rollback` leaves the database exactly as it was and the
separate rollback script is not needed.

### Step 0 — Preflight (read only)

```
python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups
python tests/restore/run_restore_test.py <that folder>          # must say: all counts and checksums match
python tests/migration/run_m07_test.py <that folder>            # must say: 39/39 checks pass
-- then, against production:
scripts/migration/window_a_preflight.sql                        # every row must say PASS
```

`window_a_preflight.sql` is 11 SELECTs and nothing else. It confirms none of the migration has already
run, that every member has an auth account (or M-03 silently skips them), that the business documents
match the workspaces about to be seeded, that the roles are exactly `owner` and `team`, and it prints the
baseline counts that postflight compares against. One row is marked `REVIEW`: the member list with
roles, for sign-off, because **M-03 copies today's roles forward** — every `owner` becomes a
`workspace_owner`.

### Step 1 — Window A, 36 statements in this order

| Step | Statements | What it does | Depends on |
|---|---|---|---|
| **M-01** | 20 | Creates `workspaces`, `workspace_members`, `invitations`, `audit_log`; RLS on all four; 5 policies; grants | — |
| **M-02** | 1 | Seeds `workspaces`: `gomax`, `mehshafa` | M-01 |
| **M-03** | 1 + 1 verify | Copies `public.members` → `workspace_members`, joined to `auth.users` by email. `owner` → `workspace_owner`, `team` → `team_member` | M-01, M-02 (FK), **auth accounts must exist** |
| **M-04** | 3 | Adds `docs.workspace_id text default 'gomax'` with FK; replaces `docs_insert` to also require non-NULL | M-02 (FK target `gomax`) |
| **M-05a** | 1 | `set workspace_id='gomax' where null` — **now a no-op**, the `ALTER` already filled every row | M-04 |
| **M-05b** | 1 | `businesses/gomax → gomax`, `businesses/mehshafa → mehshafa` | M-04, M-02 |
| **M-05c** | 1 + 4 verify | Honours any document tagged `data->>'business'` | M-05b |
| **M-06** | 1 | `docs.workspace_id set not null` | M-05 (no NULLs left) |
| **M-07** | 2 | Adds `ig_connections.workspace_id text default 'gomax'` with FK, then NOT NULL | M-02 (FK target) |

### Step 2 — Postflight (read only)

```
scripts/migration/window_a_postflight.sql                       # 13 checks, every row must say PASS
python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups
python scripts/migration/compare_backups.py <before folder> <after folder>   # must say: nothing lost
```

### Step 3 — History restoration (separate, separately approved)

```
supabase/history_restore_galti2.sql
```

Independent of the migration. Run it before or after; it does not interact.

---

## 3 — Dependencies between M-03, M-04, M-05a/b/c and M-07

**The ordering constraints that matter:**

- **M-02 must precede M-04.** `docs` has 328 rows, every one of which gets `'gomax'` from the default, and
  Postgres validates them against the foreign key as part of the `ALTER`. Without the seed it fails with
  *"insert or update on table docs violates foreign key constraint docs_workspace_id_fkey"*. This
  dependency is new with the default: previously the column was NULL-able with no default, and M-02 only
  had to precede the backfill. Verified, not assumed.
- **M-07 behaves differently, and the difference is a trap.** `ig_connections` has 0 rows, so there is
  nothing for the FK to validate: `M-07` **succeeds without M-02**, NOT NULL and all. It looks done. The
  failure moves to the first Instagram connect, which inserts `workspace_id = 'gomax'` and is rejected
  with *"violates foreign key constraint ig_connections_workspace_id_fkey"*. **Never run M-07 without
  M-01 and M-02**, even though it will let you.
- **M-03 depends on `auth.users`, not on the migration.** It joins `public.members` to `auth.users` by
  lowercased email and silently skips any member without an account. Both current members have one; the
  preflight query is the gate. It also depends on M-01 (`workspace_members`) and M-02 (the FK to `gomax`).
- **M-04 → M-05 → M-06 is strict.** M-06 sets NOT NULL and fails if any row is still NULL.
- **M-05a is now a no-op.** `ALTER TABLE … ADD COLUMN … DEFAULT` fills every existing row in Postgres 11+,
  so there are no NULLs by the time it runs. It is kept because it is harmless and makes the window
  re-runnable if M-04 is ever changed back.
- **M-05b and M-05c must run after M-04 and in that order.** Neither filters on NULL — they correct rows
  the default already set, so they stay correct with the default in place. M-05c would overwrite M-05b if
  reversed.
- **M-07 is independent of M-03/M-04/M-05/M-06.** It touches only `ig_connections`, which has 0 rows. If
  Instagram connect needs unbreaking before the full window is approved, the smallest safe slice is
  **M-01 + M-02 + M-07** — the `workspaces` table must exist and `gomax` must be in it, or the first
  connect fails as above. M-07 on its own is not a shortcut; it is a delayed failure.
- **M-03 and M-04 do not depend on each other** and may be reordered freely.

**The dependency that is *not* in the SQL:** `control-room/api/ig.js:205` already sends `workspace_id` to
a column that does not exist, so **M-07 must come before any ig.js deploy, not after**. The migration's
original header said the opposite. Corrected, with the reason, in the file.

---

## 4 — The default and the foreign key are valid in the target schema

Verified against the production schema dump in the 22 December backup — the same `schema.sql` Supabase
produced from the live project.

```sql
alter table public.docs            add column if not exists workspace_id text default 'gomax' references public.workspaces(id);
alter table public.ig_connections  add column if not exists workspace_id text default 'gomax' references public.workspaces(id);
```

| Check | Result |
|---|---|
| `workspaces.id` is `text` primary key, and `'gomax'` is seeded by M-02 before either `ALTER` | PASS |
| Both columns end up `is_nullable = NO` with `column_default` containing `gomax` | PASS |
| FK rejects an unknown workspace | PASS — `an INSERT naming an unknown workspace is rejected (foreign key)` |
| All 328 documents get a valid `workspace_id`; none left NULL | PASS |
| `ig_connections` keeps its original 7 columns, types unchanged | PASS |
| `ig_connections` keeps RLS on with zero policies — tokens unreadable by team **and** owner logins | PASS |

**The contract that comes with the default,** written into the migration at M-04: it is correct only
while GoMax is single-tenant. Before a second workspace writes documents, update the five writers to send
`workspace_id` explicitly and then `alter table public.docs alter column workspace_id drop default;`.
Until then a writer that forgets lands in `gomax`, which is where it belongs today.

---

## 5 — `docs_insert` still rejects an explicit NULL

```sql
create policy docs_insert on public.docs for insert to authenticated
  with check (public.can_write(collection, id) and workspace_id is not null);
```

The default satisfies the policy for every writer that says nothing. It does **not** weaken it for a
writer that says `NULL` explicitly. Three rehearsal checks hold this line:

```
PASS app: an explicit NULL workspace_id is still refused
PASS app: the Approve button still works (owner .set() on approvals, no workspace_id)
PASS app: a team login still cannot approve after the migration
```

`can_write` is unchanged by Window A — the authorisation rule is still exactly what it was, with one
extra clause that no legitimate writer can trip.

---

## 6 — Rollback

**First line of defence: run Window A in a transaction.** `begin; … ; commit;` — a failure anywhere means
`rollback` and the database is untouched. All 36 statements are transactional DDL.

**If it has already committed:** `scripts/migration/window_a_rollback.sql`, which reverses M-07 → M-01 in
one transaction. Window A is purely additive, so the reversal is complete: no document, member, approval
or token is read or changed. The only thing destroyed is what Window A created.

**Rehearsing it found two ordering bugs that would have bitten during an incident:**

1. `docs_insert` references `workspace_id`, so dropping the column first fails —
   *"cannot drop column workspace_id of table docs because other objects depend on it"*. The policy must
   be dropped first, then the column, then the original policy recreated.
2. Two of M-01's policies read `workspace_members` from a *different* table, so dropping that table fails —
   *"cannot drop table workspace_members because other objects depend on it"*. All five policies are now
   dropped by name first. `CASCADE` would also work but hides what it takes; this does not.

Both are fixed and verified — the rollback now restores the database **byte-identically**:

```
PASS ROLLBACK applies cleanly                PASS rollback: real members are untouched
PASS rollback: workspace_id gone, both       PASS rollback: docs_insert back to the original rule
PASS rollback: the four new tables are gone  PASS rollback: the Approve button works again
PASS rollback: ig_connections back to 7 cols PASS rollback: a team login still cannot approve
PASS rollback: every document is byte-identical to before the migration
```

**Per-step rollback,** if the window is stopped part way:

| Stopped after | Reverse with |
|---|---|
| M-01 | drop the 5 policies by name, then `audit_log`, `invitations`, `workspace_members`, `workspaces` |
| M-02 | `delete from public.workspaces where id in ('gomax','mehshafa');` then as above |
| M-03 | `delete from public.workspace_members;` then as above. **`public.members` is never touched** |
| M-04/M-05 | `drop policy docs_insert`, `alter table public.docs drop column workspace_id`, recreate the original policy |
| M-06 | `alter table public.docs alter column workspace_id drop not null;` or drop the column as above |
| M-07 | `alter table public.ig_connections drop column workspace_id;` — 0 rows, nothing to lose |

**History restoration rollback:** the script runs in its own transaction and prints a verification row
before `commit`. If it does not read `23 / 3 Dec, 11:12 am`, type `rollback` instead. After committing,
the prior state is the 20-entry array in any of the three backups.

---

## 7 — Before-and-after data integrity

`python scripts/migration/compare_backups.py <before> <after>` — reads two backup folders, touches
nothing remote, exits non-zero if anything was lost. It reports per collection: documents before, after,
new, changed and **lost**; any top-level field removed from any document; any `history` or `thread` array
that shrank; members, `ig_connections`, auth accounts and storage objects; and which collections are
byte-identical.

Run against the two most recent backups — the baseline for the cutover:

```
collection        before   after   new  changed  LOST
approvals             16      16     0        0     0
aiApprovals            2       2     0        0     0
aiReels                4       4     0        0     0
businesses             2       2     0        0     0
fixApprovals           1       1     0        0     0
posts                118     118     0        1     0
...
members: 2 -> 2 (identical)       ig_connections: 0 -> 0 (identical)
auth users: 2 -> 2                storage objects: 0 -> 0
nothing lost
```

**Expected data changes from Window A:** exactly one — every row of `public.docs` gains a `workspace_id`
of `gomax`, except `businesses/mehshafa` which gets `mehshafa`. `data`, `collection`, `id` and
`updated_at` are not read or written. `public.members`, `auth.users`, storage and every approval are not
touched at all. `workspace_members` gains 2 rows, copied from `members`. `workspaces` gains 2 rows.
`ig_connections` gains a column and stays empty.

**Expected schema changes:** 4 new tables, 5 new policies, 1 new unique index, 1 replaced policy
(`docs_insert`), 2 new columns. No table dropped, no column dropped, no function changed, no trigger
changed. `is_member`, `is_owner` and `can_write` are Window **C**, not this window.

---

## 8 — The history restoration statement

**File:** `supabase/history_restore_galti2.sql` — prepared, rehearsed, **not run**.

It restores the three entries `scripts/cr.py` truncated off `posts/2026-11-30-reel-galti2` on 18 December,
when it kept only the last 20 while the other two writers keep 30. The cap is already fixed in the
repository (`h[-30:]`, lines 104 and 151) with a static check that fails if the three writers ever disagree
again — **that had to come first**, or the next agent write would truncate the restoration away.

```sql
begin;
-- refuses to run unless history is exactly 20 entries, the state this patch was built for
select public.doc_merge('posts', '2026-11-30-reel-galti2',
       jsonb_build_object('history', $hist$[ …23 entries… ]$hist$::jsonb));
select jsonb_array_length(data->'history'), data->'history'->0->>'when'   -- expect 23, "3 Dec, 11:12 am"
from public.docs where collection='posts' and id='2026-11-30-reel-galti2';
commit;
```

`doc_merge` is `data = data || patch` — a single-key merge, **not a document replacement**. Verified
against the 22 December backup, **9/9**: history becomes 23, the three lines return at the front, the 20
live entries keep their order, no other field of the post changes, no other document changes, the
document count is unchanged, and re-running it is refused by the guard.

| # | By | When | What |
|---|---|---|---|
| 1 | GoMax / Sharad | 3 Dec, 11:12 am | "Sharad picked hook 1: Is kitchen mein 3 galtiyan hain. Tum kitni pakdoge? (curiosity)" |
| 2 | Claude | 04 Dec, 01:36 AM IST | "v3 (Sharad 3 Dec): female voice; GoMax named on answers + logo on cards; cards no longer overlap the header. 38 s. Needs your Approve." |
| 3 | Reviewer | 04 Dec, 10:40 AM IST | "Reviewed v3: needs fix, 5 virality gate answers + named visual hook missing." |

The embedded array was re-checked against today's backup: the live 20 entries still match the patch
exactly, so it is current and does not need rebuilding.

---

## 9 — Exact files affected

### Changed in this phase — repository only, nothing deployed, nothing committed

| File | Change |
|---|---|
| `scripts/migration/phase2_multi_tenant.sql` | `default 'gomax'` on both `workspace_id` columns with the drop-default contract · ambiguous `id` → `workspaces.id` in `workspaces_member_read` · M-07 ordering note corrected · header prerequisites rewritten · hard-coded doc count removed from the M-05 check |
| `scripts/migration/window_a_preflight.sql` | **new** — 11 read-only gate checks |
| `scripts/migration/window_a_postflight.sql` | **new** — 13 read-only verification checks |
| `scripts/migration/window_a_rollback.sql` | **new** — ordered reversal, both ordering bugs fixed |
| `scripts/migration/compare_backups.py` | **new** — before/after integrity report |
| `scripts/cr.py` | lines 104, 151: `h[-20:]` → `h[-30:]` |
| `control-room/api/ig.js` | line 204: the token write is checked; a failure throws instead of reporting `?ig=connected` |
| `supabase/history_restore_galti2.sql` | **new — NOT RUN** |
| `tests/migration/run_m07_test.py`, `tests/migration/m07_window_a.mjs` | **new** — Window A + rollback rehearsal, **39 checks** |
| `tests/migration/history_restore.mjs` | **new** — restoration rehearsal, 9 checks |
| `tests/static/check_static.py` | new check: all three history writers agree — 70/70 |
| `tests/restore/pglite_restore.mjs` | member-count expectation derived from the backup |
| `docs/auth/PRODUCTION_DATA_AUDIT.md` | D2 cause and scope corrected |
| `docs/auth/REMEDIATION_PLAN.md`, `docs/auth/CUTOVER_PREFLIGHT.md` | the reports |

### Files production actually runs — unchanged by the migration

`control-room/index.html`, `control-room/cr-shim.js`, `control-room/api/*.js` and `scripts/cr.py` need **no
deploy** for Window A. That is what the column default buys: no code change has to be timed against the
SQL.

---

## 10 — Remaining blockers

| | Gate | Status |
|---|---|---|
| 1 | **Sharad confirms the second owner's role** | **OPEN — blocks Window A.** `amishah9883@gmail.com` holds `owner` with no invitation, no audit-log entry and no authorisation record anywhere. M-03 copies that role forward into `workspace_members` as `workspace_owner`. Migrating first and correcting after means the unauthorised grant exists in two tables instead of one. Questions in `REMEDIATION_PLAN.md` §2 |
| 2 | **History restoration approved** | **OPEN** — prepared, rehearsed 9/9, independent of the migration |
| 3 | **Instagram `account_id` architecture decided** | **OPEN — does not block Window A.** M-07 leaves `account_id` as the whole primary key, so connections are globally keyed, not per workspace. Two workspaces cannot both connect an account id of `main`; the second overwrites the first one's token. Harmless today (one workspace, zero connections), must be settled **before enabling multi-workspace Instagram** |
| 4 | **Fresh production backup verified** | **CLOSED** — 22 Dec 09:38 UTC, 18/18 checksums, restores independently, 14/14 |

**Not blockers, but open and worth knowing:**

- Instagram connect is broken in production right now (`PGRST204`). M-07 fixes it. The silent-success half
  is already fixed in the repository and needs a deploy to take effect.
- `mailer_autoconfirm: true` with self-service sign-up open to any listed email — this is how the second
  owner got in.
- The agents hold the service key, so they can write approvals directly.
- Backups cannot restore logins; a restore into a new project needs every member re-invited.
- Owner chat messages are all labelled "Sharad" regardless of who wrote them.
- Staging still does not exist; migrations are rehearsed locally against the production schema instead.

---

## Status

Preflight is complete. Window A is rehearsed forwards and backwards against today's production schema
and data, with a verified backup behind it and a verified way back.

**No production write or deployment has been made. Waiting for explicit approval.**
