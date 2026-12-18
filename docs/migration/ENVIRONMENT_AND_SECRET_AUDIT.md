# GoMax Environment & Secret Audit
**Date:** 2026-12-18

Secret values are NOT printed. Only variable names and classifications.

---

## 1. Git Tracking Status

| File | Git-tracked? | Should be tracked? |
|---|---|---|
| `.env` (root) | ❌ Blocked by `.gitignore` (`.env` pattern) | No — correct |
| `.env.local` (root) | ❌ Blocked by `.gitignore` (`.env.*` pattern) | No — correct |
| `backend/.env` | ❌ Not present — only `.env.example` | No |
| `frontend/.env.local` | ❌ Not present — only `.env.local.example` | No |
| `backend/.env.example` | ✅ Tracked — template only, no values | Yes — correct |
| `frontend/.env.local.example` | ✅ Tracked — template only, no values | Yes — correct |

**`.gitignore` correctly excludes all `.env` and `.env.*` files.** No secrets are in the git history based on the patterns in place.

---

## 2. Hardcoded Values in Source Code

| File | Value | Type | Risk |
|---|---|---|---|
| `control-room/api/reply.js:7` | `sb_publishable_kR31LcsysarL7ShO21_eLw_GenC6jNx` | Supabase publishable/anon key | ⚠️ Low — anon key, RLS enforced |
| `control-room/api/nudge.js:6` | Same anon key | Same | ⚠️ Low |
| `control-room/api/ig.js:21` | Same anon key | Same | ⚠️ Low |
| `control-room/cr-shim.js:7` | Same anon key | Same | ⚠️ Low |
| `control-room/api/ig.js:25` | `2848547265546140` | Meta App ID | ⚠️ Low — public |
| `control-room/api/ig.js:26` | `1463737938650106` | Meta Config ID | ⚠️ Low — public |
| `control-room/api/reply.js:6` | Supabase project URL | Project URL | ⚠️ Low — public |

**No service-role keys, API keys, or secrets are hardcoded.** The anon key and Meta App ID are intentionally public — the anon key is safe with RLS. No action required.

---

## 3. Root `.env` / `.env.local` Variables

Both files are **identical**. This is a duplication — one of them is unnecessary.

| Variable | Classification | Belongs to |
|---|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | Public — browser-safe | frontend `.env.local` |
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | Public — browser-safe (anon key) | frontend `.env.local` |
| `SUPABASE_SECRET_KEY` | Secret — service-role key | backend `.env` only |
| `SUPABASE_ACCESS_TOKEN` | Secret — Supabase CLI token | Local dev only, not needed at runtime |
| `ANTHROPIC_API_KEY` | Secret | backend `.env` only |
| `ANTHROPIC_MODEL` | Config | backend `.env` |
| `GITHUB_REPO` | Config | backend `.env`, agents scheduler |
| `GITHUB_DISPATCH_TOKEN` | Secret — GitHub fine-grained PAT | backend `.env` (renamed to `GITHUB_TOKEN`) |
| `CLAUDE_CODE_OAUTH_TOKEN` | Secret — Claude auth token | agents scheduler only |
| `SITE_URL` | Config | backend `.env` |
| `IG_API_VERSION` | Config | backend `.env` |
| `META_APP_ID` | Config — public | backend `.env` |
| `META_CONFIG_ID` | Config — public | backend `.env` (missing from `.env.example`) |
| `META_APP_SECRET` | Secret | backend `.env` only |
| `UPLOAD_POST_API_KEY` | Secret | backend `.env` (missing from `.env.example`) |
| `CRON_SECRET` | Secret | backend `.env` (missing from `.env.example`) |
| `KOKORO_DIR` | Local path | Local dev only — not needed in deployment |
| `SPEED` | Config | Local dev only — not needed in deployment |

---

## 4. Variable Name Mismatches

These mismatches will cause silent failures if not fixed:

| Root .env name | frontend expects | backend expects | agents expects |
|---|---|---|---|
| `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` | `NEXT_PUBLIC_SUPABASE_ANON_KEY` | — | — |
| `SUPABASE_SECRET_KEY` | — | `SUPABASE_SERVICE_KEY` | `SUPABASE_SECRET_KEY` |
| `GITHUB_DISPATCH_TOKEN` | — | `GITHUB_TOKEN` | — |

The frontend's `.env.local.example` uses `NEXT_PUBLIC_SUPABASE_ANON_KEY` but the root `.env` has `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`. When running the new frontend locally using the root `.env`, Supabase will not initialize.

---

## 5. Variables Missing from `backend/.env.example`

These are needed at runtime but absent from the backend template:

| Variable | Why needed |
|---|---|
| `META_CONFIG_ID` | Instagram Unified Login config ID hardcoded in ig.js, needs to be in env |
| `CRON_SECRET` | Required to authorize the `due` scheduled publish action |
| `UPLOAD_POST_API_KEY` | Required for Upload-Post fallback publishing |
| `SITE_URL` | Used to build the OAuth redirect fallback URL |

---

## 6. Duplicate / Obsolete Variables

| Variable | Status |
|---|---|
| `SUPABASE_ACCESS_TOKEN` | Supabase CLI tool token — only needed locally for Supabase CLI commands, not runtime |
| `KOKORO_DIR` | Local TTS path — dev machine only |
| `SPEED` | Local audio speed — dev machine only |
| Root `.env` = Root `.env.local` | Exact duplicate — one file is redundant |

---

## 7. Vercel Configuration

`control-room/vercel.json`:
- No env vars stored here — all via Vercel dashboard ✅

`frontend/vercel.json`:
- Uses Vercel secret references (`@gomax_supabase_url`, etc.) ✅
- Secrets must be created with `vercel env add` before first deploy

---

## 8. GitHub Actions Secrets

Referenced in `.github/workflows/agents.yml`:
| Secret | Purpose |
|---|---|
| `CLAUDE_CODE_OAUTH_TOKEN` | Claude Code auth — set by Sanidhi |
| `SUPABASE_SECRET_KEY` | Used by `scripts/cr.py waiting` check |

Both are confirmed as secrets in the repo (not env vars). No rotation needed unless compromised.

---

## 9. Secret Rotation Recommendation

| Variable | Recommendation |
|---|---|
| `SUPABASE_SECRET_KEY` (service-role key) | ⚠️ Rotate before Railway deploy — a new service will use it |
| `META_APP_SECRET` | No rotation needed unless connecting new Meta app |
| `ANTHROPIC_API_KEY` | No rotation needed |
| `GITHUB_DISPATCH_TOKEN` / `GITHUB_TOKEN` | Create a new token for Railway; don't reuse the Vercel one |
| `CRON_SECRET` | Generate a new one for Railway (old one is set in Vercel) |
| `CLAUDE_CODE_OAUTH_TOKEN` | Do not rotate — it's tied to Sanidhi's Claude account |

**Rotation must wait until Railway deploy is ready. Do not rotate while old Vercel is live and using those keys.**
