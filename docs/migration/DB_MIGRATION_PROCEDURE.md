# Database migration procedure (Phase 1)

Applies to every change to the Supabase schema, policies, functions, triggers, grants or bulk data, from Phase 1 on.

## 1. Rules

1. No change goes to production without: a fresh backup, the same migration applied to staging (or, until staging exists, to a local PGlite restore), passing tests, and the owner's approval.
2. Every migration is a file in `supabase/migrations/`, named `YYYYMMDDHHMM_<short_name>.sql`, with a matching `YYYYMMDDHHMM_<short_name>.down.sql` that undoes it.
3. Migrations are additive first: add columns, tables, policies; backfill; switch readers; only then remove old things, in a later migration with its own approval.
4. No `drop table`, `drop column`, `truncate` or `delete` without a written data-loss note in the file header and explicit approval.
5. Idempotent where possible (`if not exists`, `on conflict do nothing`, `create or replace`).
6. Never run migrations automatically on push. A person runs them, one at a time, and records the result.
7. The existing files `supabase/schema.sql`, `signup_guard.sql`, `ig_connections.sql`, `instant_trigger.sql` stay as the record of the current baseline. The first file in `supabase/migrations/` will be a `0000_baseline.sql` generated from the latest backup's `schema.sql` + `triggers.sql`, so history starts from what is actually deployed.

## 2. Steps for one migration

| Step | Command / action | Pass condition |
|---|---|---|
| 1. Write | `supabase/migrations/<ts>_<name>.sql` and `.down.sql`, header: purpose, risk, data impact, rollback | Reviewed by a second person |
| 2. Backup | `python scripts/backup/backup_supabase.py --out <backup dir>` | Manifest written |
| 3. Local test | Restore the backup locally, apply up, run tests, apply down, run tests again (`tests/restore/run_restore_test.py` plus the migration) | All pass both ways |
| 4. Staging | Apply up on staging; run `tests/` and the manual checklist | All pass |
| 5. Approval | Owner approves in writing (PR comment or message) | Recorded |
| 6. Production | Apply up with the Management API or SQL editor, during a quiet hour; agents paused | No errors |
| 7. Verify | Read-only checks: `pg_policies`, grants, row counts vs backup manifest | Match expectations |
| 8. Record | Append to the log below | Done |

## 3. Migration log

| Date | Migration | Applied by | Backup | Result |
|---|---|---|---|---|
| (none yet) | | | | |
