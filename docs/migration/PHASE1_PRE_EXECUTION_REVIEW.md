# Phase 1 Pre-Execution Review

**Date:** 2026-12-17  
**Reviewer:** Claude Sonnet 4.6 (static analysis only — no network calls to production or staging)  
**Status:** COMPLETE — 4 defects found and fixed; staging blocked pending founder access

---

## 1. Files Reviewed

| File | Purpose |
|---|---|
| `scripts/backup/validate_staging.py` | Schema/data/identity validation against production and backup |
| `tests/staging/auth_test.py` | Auth config, RLS and permission regression tests on staging |
| `scripts/backup/restore_lib.py` | Shared: PRODUCTION_REFS, load_manifest, verify, docs_checksum |
| `scripts/backup/restore_to_staging.py` | Restore backup into staging project |
| `docs/migration/STAGING_ENVIRONMENT.md` | Runbook and results table |
| `docs/migration/PHASE_COMPLETION.md` | Phase gate tracker |

---

## 2. Security and Isolation Findings

### Production protection
- Both scripts call `sys.exit` immediately if `--target` is in `PRODUCTION_REFS = {"dmpyizhgwuogusqoftxr"}`. Verified on lines 108–109 of each file.
- `validate_staging.py` contacts production only for catalog SELECTs and identity reads (GET /projects/PROD). No writes.
- `restore_to_staging.py` refuses the production ref and the backup's own source ref.

### Credential handling
- Tokens are read from environment variables or `.env.local` only. Never printed or logged.
- Staging API keys are fetched at runtime via the Management API (no hardcoded keys).
- Generated test passwords are appended to `.env.local` (git-ignored); never echoed to stdout.
- `save_env` is idempotent: it checks for an existing value before writing.

### Staging-only writes
- `auth_test.py --setup` writes only to the staging project: PATCH auth config, INSERT members, POST admin/users.
- Every doc row written during tests is deleted or restored (probe approval deleted; changed post restored exactly and verified).
- The trigger test verifies `meta/agent` is unchanged after a change request, confirming `kick_watcher` is disabled.

### Network surface
- All Management API calls use `User-Agent: gomax-validate` or `gomax-staging-test` — no personal identifiers.
- Timeout: 180 s (validate) / 60 s (auth_test). Both raise on HTTP error without retrying.

---

## 3. Failure and Cleanup Analysis

### Fail-closed behavior

| Scenario | Behavior |
|---|---|
| `SUPABASE_ACCESS_TOKEN` or `STAGING_SUPABASE_ACCESS_TOKEN` missing | `sys.exit` before any network call |
| `--target` matches production ref | `sys.exit` before any network call |
| Staging project unreachable or unhealthy | identity check fails; `sys.exit(1)` at end |
| Backup manifest missing or corrupt | `load_manifest` raises; script exits non-zero |
| Any single check fails | recorded as FAIL; script continues; exits 1 at end |
| `--setup` not run, test accounts absent | **(fixed — see DEF-02)** now aborts auth-dependent checks |
| Partial test run (KeyboardInterrupt) | probe approval may remain; re-running `--setup` and re-running cleans up |

### Cleanup gaps (acceptable)
- If the process is killed between writing the probe approval (line 152) and deleting it (line 154), the row `approvals/__staging_probe__` will remain on staging. It has no effect on data integrity; a re-run will delete it via the `on conflict do nothing` / delete path. Production is unaffected.
- Test passwords in `.env.local` persist across runs (intentional: idempotent setup).

---

## 4. Defects Found and Fixed

All four defects were fixed in-place. Static suite: 26/26 (unchanged).

### DEF-01 — `assert` bypass in `validate_staging.py` (FIXED)
**File:** `scripts/backup/validate_staging.py:78`  
**Severity:** High  
**Issue:** `assert q.lstrip().lower().startswith(("select", "with"))` can be silently skipped when Python runs with the `-O` (optimize) flag, removing the read-only guarantee on the validation SQL path.  
**Fix:** Replaced with `if not ...: raise ValueError(...)`.

### DEF-02 — Silent anon fallback in `auth_test.py` (FIXED)
**File:** `tests/staging/auth_test.py` (after login block)  
**Severity:** Medium  
**Issue:** When `--setup` has not been run, `s.login()` returns `None` for both accounts. The `rest()` helper then falls back to the anon key (`jwt or self.pub`). Auth-dependent checks run against anon access instead of team/owner tokens. The `doc_merge` check for "team cannot change meta/goal" returns `(200, 0)` with anon (function returns 0 rows affected), producing a false PASS.  
**Fix:** Added an early abort after the login checks: if either token is `None`, the script prints a clear message, writes the partial report, and exits 1.

### DEF-03 — `open()` without `with` in `validate_staging.py` (FIXED)
**File:** `scripts/backup/validate_staging.py:62,144`  
**Severity:** Low  
**Issue:** Two bare `open()` calls without context managers — file handles not explicitly closed on exception.  
**Fix:** Wrapped both in `with open(...) as fh:`.

### DEF-04 — Overly permissive anon-read check in `auth_test.py` (FIXED)
**File:** `tests/staging/auth_test.py:136`  
**Severity:** Low  
**Issue:** `check("anonymous cannot read docs", code in (401, 403) or out == [])` — the `or out == []` arm would pass the check even if Supabase returned HTTP 200 with an empty list (e.g., misconfigured RLS that filters rather than blocks). A security check should require a hard rejection.  
**Fix:** Removed the `or out == []` arm; now requires `code in (401, 403)`.

---

## 5. Eight-Step Execution Order — Documentation vs Script Verification

The runbook in `STAGING_ENVIRONMENT.md` section 5 matches the scripts exactly:

| Step | Runbook description | Script reality |
|---|---|---|
| 0 | Fresh backup | `python scripts/backup/backup_supabase.py --out <folder>` |
| 1 | Restore test (PGlite) | `python tests/restore/run_restore_test.py --backup <folder>` — 14 checks |
| 2 | Restore to staging | `python scripts/backup/restore_to_staging.py --backup <folder> --target <ref> --confirm-target <ref>` |
| 3 | Validate staging | `python scripts/backup/validate_staging.py --backup <folder> --target <ref> --report report.json` |
| 4 | Auth setup | `python tests/staging/auth_test.py --target <ref> --setup` |
| 5 | Auth tests | `python tests/staging/auth_test.py --target <ref> --report auth.json` |
| 6 | Static tests | `python tests/static/check_static.py` |
| 7 | UI baseline | `python tests/ui/test_baseline.py` |

Stop at the first non-zero exit code. Record each result in `STAGING_ENVIRONMENT.md` section 6 and `PHASE_COMPLETION.md`.

---

## 6. Remaining Blockers

| Blocker | Owner | Action needed |
|---|---|---|
| Staging project does not exist | Founder (Sanidhi) | Create a new Supabase project in org `ieqefyjhyjkmholxloir`, region `ap-northeast-1`; share the Project Reference ID |
| No `STAGING_SUPABASE_ACCESS_TOKEN` | Founder | Provide a personal access token with Developer access to the org, or a project-scoped token for the new project |
| Steps 3–7 blocked | This side | Cannot run until the two items above are delivered |

---

## 7. Exact Commands — After Access Arrives

Replace `<STAGING_REF>` with the founder's Project Reference ID.

```
# 1. Set token (add to .env.local — never commit)
echo "STAGING_SUPABASE_ACCESS_TOKEN=<token>" >> .env.local

# 2. Fresh backup
python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups/pre-staging

# 3. Local restore test
python tests/restore/run_restore_test.py --backup C:/projects/gomax-backups/pre-staging
# STOP if exit code != 0

# 4. Restore to staging
python scripts/backup/restore_to_staging.py \
  --backup C:/projects/gomax-backups/pre-staging \
  --target <STAGING_REF> \
  --confirm-target <STAGING_REF>
# STOP if exit code != 0

# 5. Validate staging
python scripts/backup/validate_staging.py \
  --backup C:/projects/gomax-backups/pre-staging \
  --target <STAGING_REF> \
  --report C:/projects/gomax-backups/validate-report.json
# STOP if exit code != 0

# 6. Auth setup (once only)
python tests/staging/auth_test.py --target <STAGING_REF> --setup
# STOP if exit code != 0

# 7. Auth tests
python tests/staging/auth_test.py \
  --target <STAGING_REF> \
  --report C:/projects/gomax-backups/auth-report.json
# STOP if exit code != 0

# 8. Static + UI tests
python tests/static/check_static.py
python tests/ui/test_baseline.py
# STOP on any failure

# 9. Record results in STAGING_ENVIRONMENT.md section 6 and PHASE_COMPLETION.md
# 10. Mark Phase 1 complete only when all steps exit 0
```

---

*Review complete. No production changes. No commits or pushes. Waiting for founder access.*
