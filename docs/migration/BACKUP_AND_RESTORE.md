# Backup and restore runbook (Phase 1)

Supabase holds no backups for this project today: the backup list is empty and point-in-time recovery is off (checked 17 Dec 2026 via the Management API). Until the plan changes, the logical backup below is the only copy of the database outside Supabase.

## 1. What is backed up

| Item | Backed up by | Notes |
|---|---|---|
| Schema: tables, constraints, functions, RLS, policies, table and function grants, Realtime publication, Storage buckets | `scripts/backup/backup_supabase.py` -> `schema.sql` | Regenerated from the live catalog each time |
| Triggers | same -> `triggers.sql` | Kept separate so data loads before triggers exist |
| All rows of `public.docs`, `public.members`, `public.ig_connections` | same -> `data/` (docs also per collection) | `ig_connections` holds Instagram tokens when connected: the script warns |
| Auth users | same -> `auth_users.json` | Email, dates, metadata only. **No password hashes**: restored users reset their password |
| Storage objects (all buckets) | same -> `storage/` | 0 objects today |
| Auth settings, Vault secret names | same -> `manifest.json` | Names only, never values |
| Media and code | Git (client repo on GitHub, plus a mirror) | 2.46 GiB; not in the database backup |
| Vercel and GitHub settings | Not reachable | See CONFIG_SNAPSHOT.md "Unknown" |

## 2. Taking a backup

```
python scripts/backup/backup_supabase.py --out C:/projects/gomax-backups
```

- Reads `SUPABASE_ACCESS_TOKEN` and `SUPABASE_SECRET_KEY` from the environment or `.env.local`; never prints them.
- Sends only `SELECT` statements; the script refuses anything else.
- Refuses an output folder inside the repository: backups contain client data and must never be committed.
- Output: `<out>/<project>-<UTC timestamp>/` with `manifest.json` holding row counts, a SHA-256 per collection and per file.

Take one before every migration, every schema change and every bulk data change. Keep at least the last 7. Store them encrypted (for example a password-protected archive or a private bucket), because they hold client content and, once Instagram is connected, tokens.

## 3. Checking a backup (no remote access needed)

```
cd tests && npm install            # once
python tests/restore/run_restore_test.py C:/projects/gomax-backups/<backup folder>
```

This rebuilds the backup in an in-memory Postgres (PGlite) with stand-ins for the Supabase platform (`tests/restore/supabase_stubs.sql`), then:
1. checks every file against the manifest SHA-256;
2. compares row counts and per-collection checksums with the manifest;
3. runs 14 security checks on the restored copy (RLS for anon, non-member, team and owner; members visibility; token table closed; `kick_watcher` disabled and silent; production trigger behaviour).

Exit code 0 only if all pass.

## 4. Restoring to staging

```
set STAGING_SUPABASE_ACCESS_TOKEN=...      (PowerShell: $env:STAGING_SUPABASE_ACCESS_TOKEN = "...")
python scripts/backup/restore_to_staging.py --backup <backup folder> --target <staging ref> --confirm-target <staging ref>
```

Safety built in:
- Refuses the production project ref and the backup's own source project.
- Refuses a damaged backup (file checksum mismatch).
- Loads schema, then data with `ON CONFLICT DO NOTHING`, then triggers, then **disables `kick_watcher`**, so staging can never wake the production agents.
- Skips `ig_connections` when it holds tokens.
- Verifies counts and checksums on the target afterwards and exits non-zero on any difference.

After a staging restore: create staging logins by hand (passwords are not restorable) and confirm `members` lists them.

## 5. Restoring production (emergency only)

Restoring over production loses every change made after the backup. Only with the owner's written go-ahead:
1. Take a fresh backup of the current (damaged) state first.
2. Stop the writers: disable both workflows in GitHub (Actions -> workflow -> Disable), and ask the team to stop using the Control Room.
3. Restore only what is damaged. Prefer row-level repair (`data/docs/<collection>.json` -> targeted `insert ... on conflict (collection,id) do update`) over a full reload.
4. Re-run the security checks against production with read-only queries (`pg_policies`, grants) and compare with `schema.sql`.
5. Re-enable workflows.

`restore_to_staging.py` deliberately cannot target production; a production repair is a reviewed, hand-run SQL script.

## 6. Verified so far

| Date | Backup | Result |
|---|---|---|
| 17 Dec 2026 | `dmpyizhgwuogusqoftxr-20261217T083917Z` (in `C:/projects/gomax-backups`, on the engineer's machine) | 321 docs (12 collections), 1 member, 0 tokens, 1 auth user, 0 storage objects. Local restore: all counts and checksums match, 14/14 security checks pass. |

The restore test found and fixed one real defect: functions were recreated in alphabetical order, so `can_write` failed because `is_member` did not exist yet. The backup now creates functions with body checks off.
