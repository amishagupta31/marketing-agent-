# Staging environment plan (Phase 1)

Status 17 Dec 2026: **decided: option A (client's organisation). Not created yet.** The access token the engineer holds is limited to the production project: creating a project returned 403 Forbidden, and the organisation is not visible to it. The founder creates the project (section 4). Everything needed to fill it is ready (backup, restore tool, tests).

## 1. What staging is

A full copy of the system that never touches production data, never wakes production agents, never posts to Instagram and never spends production credits.

| Part | Staging | How it is kept apart |
|---|---|---|
| Database | Separate Supabase project | `restore_to_staging.py` refuses the production ref; `kick_watcher` restored disabled |
| Site | Separate Vercel project (preview or its own domain) | Points to the staging Supabase project |
| Functions | Same code, staging env vars | No `GITHUB_DISPATCH_TOKEN`, no `META_APP_SECRET`, no `CRON_SECRET`; `ANTHROPIC_API_KEY` optional with a spend limit |
| Agents | Off by default | GitHub Actions disabled in the staging repo; when needed, run one agent by hand against staging with a staging secret key |
| Media | Same repo files | Read-only |

## 2. Options for the Supabase project

| Option | Cost | Who owns it | Notes |
|---|---|---|---|
| A. Second project in the client's Supabase organisation | Free plan allows 2 active free projects (to confirm: Supabase counts this across the organisations the owner administers); this org has 1 today | Client | Best: stays with the client; access can be granted per person |
| B. Project in the engineer's own Supabase account | Free | Engineer | Fast, but client data then lives in a third-party account |
| C. Local only (PGlite, already working) | Free | n/a | Good for schema, RLS and restore tests; no Auth, Realtime or Storage, so not a full staging |

Recommendation: **A**. Option C is in use meanwhile.

## 3. Steps once a project exists

1. Create the project (region close to users; production is ap-northeast-1).
2. `restore_to_staging.py` with the latest backup. It verifies counts and checksums.
3. In staging Auth: turn email confirmation on; set site URL and redirect allow-list to the staging domain; create test logins for the emails in `members` (owner and one team member).
4. Make the Supabase URL and publishable key configurable (one small change, kept backward compatible):
   - `cr-shim.js`: use `window.CR_CONFIG.supabaseUrl/Key` when present, else the current production values.
   - `api/*.js`: read `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` env vars, else the current values.
   - Production keeps working unchanged because it sets nothing new.
5. Vercel staging project from the same repo, root `control-room`, env vars pointing at staging. Never copy production tokens.
6. Run `tests/ui/test_baseline.py` against the mock, then the manual checklist in BASELINE_TEST_REPORT.md against staging.

Step 4 changes production files, so it goes through the normal review: offline tests pass, then a pull request, then the owner merges.

## 4. For the founder: create the staging project (about 5 minutes)

1. supabase.com/dashboard, same organisation as "Gomax marketing agent" -> New project.
2. Name: `Gomax marketing agent - staging`. Region: Northeast Asia (Tokyo), same as production. Plan: Free. Choose any database password and keep it yourself.
3. When it shows "Healthy", send the engineer the **project ref** (Project Settings -> General -> Reference ID). Nothing secret.
4. Give access in one of two ways:
   - Preferred: invite the engineer to the organisation (Organization -> Team -> Invite) with the Developer role. They then create their own access token.
   - Or: create a personal access token (Account -> Access Tokens) and share it privately. It can reach every project you own, so revoke it when staging is set up.

The engineer then restores the latest backup (`restore_to_staging.py`), turns email confirmation on, creates test logins, and runs the tests there.

## 5. Runbook once access arrives

Stop at the first failing step, record the exact error below, and report before going further. Production is only read (catalog SELECTs); every script refuses the production ref.

| # | Step | Command | Pass condition |
|---|---|---|---|
| 0 | Fresh backup of production | `python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups` | Manifest written |
| 1 | Backup integrity, local restore | `python tests/restore/run_restore_test.py <backup>` | 14/14, data match |
| 2 | Restore into staging only | `python scripts/backup/restore_to_staging.py --backup <backup> --target <ref> --confirm-target <ref>` | Exit 0, no problems |
| 3 | Validate identity, catalog, triggers, data, relations | `python scripts/backup/validate_staging.py --backup <backup> --target <ref> --report <file>` | All pass |
| 4 | Email confirmation on + isolated test accounts | `python tests/staging/auth_test.py --target <ref> --setup --report <file>` | All pass |
| 5 | Offline regression suites | `python tests/static/check_static.py`; `python tests/ui/test_baseline.py` | All pass |
| 6 | Record | Fill section 6 and PHASE_COMPLETION.md | |

Test accounts: `staging-owner@example.com` (owner) and `staging-team@example.com` (team), staging only, passwords in the engineer's git-ignored `.env.local`. The production owner email stays in staging `members` (restored data) but has no staging login.

## 6. Results

| Date | Step | Result | Detail |
|---|---|---|---|
| 17 Dec 2026 | Create project | Blocked | Engineer's token: HTTP 403 Forbidden on project creation; organisation not visible. Waiting for the founder. |
