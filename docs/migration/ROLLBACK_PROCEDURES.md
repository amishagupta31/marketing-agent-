# Rollback procedures (Phase 1)

How to undo each kind of change. Keep this open during any release.

## 1. Site or function code (Vercel)

| Situation | Action | Time |
|---|---|---|
| Bad deploy, site broken | Vercel dashboard -> Deployments -> last good deployment -> "Promote to Production" (instant rollback) | ~1 min |
| Need it permanent | `git revert <bad commit>` on `main`, push; Vercel redeploys | ~3 min |
| Find the last good version | CONFIG_SNAPSHOT.md section 1 records the deployed commit; compare live file hashes with `git show <commit>:control-room/...` | |

Never `git push --force` to `main`: agents and the inbox workflow commit to it continuously.

## 2. Database schema or policies

| Situation | Action |
|---|---|
| A migration misbehaves | Run its `.down.sql` (DB_MIGRATION_PROCEDURE.md); verify with read-only catalog queries |
| No down file / unknown change | Compare live catalog with the latest backup's `schema.sql`; write and review a repair script |
| Policies wrong (data exposed) | First close access: `revoke select on public.docs from authenticated;` (site stops for everyone, data safe), then repair, then re-grant |

## 3. Data

| Situation | Action |
|---|---|
| Some rows wrong or deleted | Take a backup of the current state; restore only those rows from the last good backup (`data/docs/<collection>.json`) with a reviewed `insert ... on conflict (collection,id) do update` |
| Whole database lost | Emergency procedure in BACKUP_AND_RESTORE.md section 5; data after the backup is lost |

## 4. Agents and automation

| Situation | Action |
|---|---|
| Agents writing bad data | GitHub -> Actions -> "GoMax agents" -> Disable workflow. Then repair data. |
| Inbox applying bad changes | Disable "Control Room inbox"; the files stay in `data/inbox/` for review |
| Instant trigger misfiring | `alter table public.docs disable trigger kick_watcher;` (it is inactive today: Vault has no token) |
| A key leaked | Rotate in Supabase (API keys) or GitHub; update GitHub secrets, Vercel env, `.env.local`; redeploy |

## 5. Phase 1 changes themselves

Phase 1 added files only (`scripts/backup/`, `tests/`, `docs/migration/`). Nothing in `control-room/`, `supabase/`, `scripts/cr.py` or the workflows changed, and nothing was written to Supabase. Rollback = delete those folders.
