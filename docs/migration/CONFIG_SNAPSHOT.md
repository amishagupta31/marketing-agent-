# Configuration and deployment snapshot (Phase 1)

Recorded 17 Dec 2026. Names and settings only; no secret values.

## 1. Deployed version

| Item | Value | How it was checked |
|---|---|---|
| Live site | https://gomax-control-room.vercel.app | HTTP 200 |
| Deployed page and data layer | Commit `6b22082` ("Control Room inbox applied", 15 Dec 2026) | SHA-256 of live `/` and `/cr-shim.js` equals `git show 6b22082:control-room/...` (line endings normalised) |
| Last Vercel redeploy | 17 Dec 2026 08:19 UTC (`Last-Modified` header); same page and shim content | Response headers |
| Vercel region serving | bom1 (Mumbai) | `x-vercel-id` |
| Supabase project | "Gomax marketing agent", ref `dmpyizhgwuogusqoftxr`, region ap-northeast-1 (Tokyo), Postgres 17.12, status ACTIVE_HEALTHY | Management API |
| Supabase JS in the page | `@supabase/supabase-js@2.45.4` (jsdelivr) | `index.html` |

To record a new version later: compare `sha256` of the live files with `git show <commit>:control-room/<file>`, ignoring `\r`.

## 2. Supabase settings

| Setting | Value | Note |
|---|---|---|
| Auth site URL | https://gomax-control-room.vercel.app | |
| Auth redirect allow-list | `https://gomax-control-room.vercel.app/**`, `http://localhost:3000/**` | Add each staging domain |
| Email confirmation | **Off** (`mailer_autoconfirm: true`) | See SECURITY_AUDIT S02 |
| Sign-ups | Enabled; limited by trigger `only_members_signup` | |
| Minimum password length | 6 | |
| JWT expiry | 3600 s | |
| Backups | None listed; PITR off | See BACKUP_AND_RESTORE.md |
| Vault secrets | None | Instant trigger inactive |
| Extensions | pg_net 0.20.4, supabase_vault 0.3.2, pgcrypto, uuid-ossp, pg_stat_statements | |
| Storage | bucket `attachments`, public, 0 objects | |
| Realtime | `public.docs` in `supabase_realtime` | |

The full schema as deployed is in each backup's `schema.sql` and `triggers.sql`.

## 3. Vercel (from the repo)

`control-room/vercel.json`: `cleanUrls: true`; rewrites `/m/:path*` -> `/media/:path*` and `/_blob/:path*` -> Supabase Storage public `attachments`; functions `api/*.js` `maxDuration: 60`. No crons, no headers. `/vercel.json` itself is not served (404), as expected.

Environment variable names the functions read (values unknown, no Vercel access): `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`, `GITHUB_DISPATCH_TOKEN`, `GITHUB_REPO`, `SUPABASE_SECRET_KEY`, `META_APP_SECRET`, `META_APP_ID`, `META_CONFIG_ID`, `IG_API_VERSION`, `SITE_URL`, `UPLOAD_POST_API_KEY`, `CRON_SECRET`.

## 4. GitHub Actions (from the repo)

| Workflow | Trigger | Secrets |
|---|---|---|
| `agents.yml` | cron (UTC): `11 3 * * *` main, `11 4 * * *` reviewer, `37 3-17 * * *` watcher hourly, `41 6,10,14 * * *` light sweep (Haiku), `53 5 * * 1,3,5` scout, `17 13 * * 0` planner; tracker paused; manual dispatch with agent choice | `SUPABASE_SECRET_KEY`, `CLAUDE_CODE_OAUTH_TOKEN` |
| `control-room-inbox.yml` | push to `main` touching `data/inbox/*.json`; manual | `SUPABASE_SECRET_KEY` |

Both use `concurrency` groups without cancellation and commit back to `main` as the bot identity.

## 5. Hard-coded production identifiers

| Value | Files |
|---|---|
| Supabase URL / ref `dmpyizhgwuogusqoftxr` | `control-room/cr-shim.js`, `api/reply.js`, `api/nudge.js`, `api/ig.js`, `control-room/vercel.json`, `scripts/cr.py`, `scripts/sb_query.sh` |
| Publishable key | `cr-shim.js`, `api/reply.js`, `api/nudge.js`, `api/ig.js` |
| Repo `Sanidhiaitest/gomax_marketing_agent` | `api/reply.js`, `api/nudge.js` (defaults), `supabase/instant_trigger.sql`, `scripts/setup-instant.sh`, `agents.yml` comments, workflow git email |
| Meta app ID and config ID | `api/ig.js` (defaults) |
| Site URL | `api/ig.js` (default) |
| Owner email | `supabase/schema.sql` |

A staging deployment needs at least the Supabase URL and key to be configurable in `cr-shim.js` and the functions (see STAGING_ENVIRONMENT.md).

## 6. Unknown (no access)

Vercel plan, environment values, deployment list and rollback history; GitHub Actions secrets and run history; Supabase organisation plan; Meta app settings (redirect URIs, permissions, review status).
