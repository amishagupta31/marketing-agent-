# Phase 1 status: backup, baseline and recovery

Updated 17 Dec 2026. Production was only read, never written: every database call was a `SELECT` or a catalog read, and every site call a plain GET.

## Acceptance criteria

| Criterion | Status | Evidence |
|---|---|---|
| Database backup verified | **Met** | `scripts/backup/backup_supabase.py`; backup `20261217T083917Z`: 321 docs, 1 member, 1 auth user; per-collection SHA-256 in manifest; live media references checked (350/350 exist) |
| Storage backup verified | **Met (trivially)** | Bucket `attachments` has 0 objects; the tool downloads objects when there are some (path not yet exercised with real files) |
| Restore procedure tested | **Met locally, open on staging** | `tests/restore/run_restore_test.py`: counts and checksums match, 14/14 security checks. Staging restore waits for a staging project |
| Staging environment works | **Not met** | Decided: client's organisation. Waiting for the founder to create it (STAGING_ENVIRONMENT.md section 4) |
| Existing production application remains operational | **Met** | No production writes; live `/`, `/new`, media and functions respond as before; live page = commit `6b22082` |
| Baseline regression tests documented and executable | **Met** | `tests/README.md`; static 26/26, UI baseline 19/19, restore 14/14 + data match |

## Phase 1 tasks

| # | Task | Status | Where |
|---|---|---|---|
| 1 | Back up database data and schema | Done | `scripts/backup/backup_supabase.py`, BACKUP_AND_RESTORE.md |
| 2 | Back up Storage objects | Done (0 objects) | same |
| 3 | Preserve application configuration | Done, except Vercel and GitHub settings (no access) | CONFIG_SNAPSHOT.md |
| 4 | Record deployment versions | Done | CONFIG_SNAPSHOT.md section 1 |
| 5 | Document environment variable names | Done | CONFIG_SNAPSHOT.md, API_INTEGRATION_MATRIX.md |
| 6 | Create staging environment | **Blocked: founder must create the project** (decided: client's organisation; engineer's token returned 403) | STAGING_ENVIRONMENT.md section 4 |
| 7 | Database migration procedure | Done | DB_MIGRATION_PROCEDURE.md |
| 8 | Rollback procedures | Done | ROLLBACK_PROCEDURES.md |
| 9 | Regression tests | Done | `tests/` |
| 10 | Verify restoration on a staging copy | Partly: verified on a local Postgres copy; staging pending task 6 | `tests/restore/`, `scripts/backup/restore_to_staging.py` |

## Found during Phase 1

- No Supabase backups exist (R01 confirmed).
- Email confirmation is off (S02 confirmed).
- Database functions executable by `PUBLIC` (new S17, low).
- Backup defect found by the restore test and fixed (function creation order).
- The repo copy matches production; repo media matches live data.

## Files added (nothing existing was changed)

- `scripts/backup/backup_supabase.py`, `restore_lib.py`, `restore_to_staging.py`
- `tests/README.md`, `tests/package.json`, `tests/static/check_static.py`, `tests/ui/serve_mock.py`, `tests/ui/mock-shim.js`, `tests/ui/test_baseline.py`, `tests/restore/supabase_stubs.sql`, `tests/restore/pglite_restore.mjs`, `tests/restore/run_restore_test.py`
- `docs/migration/BACKUP_AND_RESTORE.md`, `CONFIG_SNAPSHOT.md`, `STAGING_ENVIRONMENT.md`, `DB_MIGRATION_PROCEDURE.md`, `ROLLBACK_PROCEDURES.md`, `PHASE_1_STATUS.md`; updates to SECURITY_AUDIT.md and MIGRATION_RISK_REGISTER.md

Backups are stored outside the repo (`C:/projects/gomax-backups`) and are never committed.

## To close Phase 1

1. Decide where staging lives (recommended: second project in the client's Supabase organisation).
2. Create it, restore, run the tests and the manual checklist there.
3. Optional but advised: turn on email confirmation; schedule backups (daily) with encrypted storage.
