# API and integration matrix (Phase 0 audit)

Audited 17 Dec 2026 on `main` @ `6b22082`. Evidence labels: see CURRENT_ARCHITECTURE.md.

## 1. Internal HTTP endpoints (Vercel functions)

| Endpoint | Method | Auth | Inputs | Writes | Calls out to | Live check |
|---|---|---|---|---|---|---|
| `/api/reply` | POST | `Bearer <user JWT>`; checks only the prefix before the key check, then RLS on reads | `{col: posts\|aiReels\|ideas, id}` | `doc_merge` (thread, threadPending, captionSuggestion) | Supabase REST, Anthropic Messages, GitHub dispatch | GET 405 [live] |
| `/api/nudge` | POST | `Bearer <user JWT>` validated with `/auth/v1/user` | none | none | GitHub runs list, GitHub dispatch | GET 405 [live] |
| `/api/ig?action=start` | POST | Owner (JWT + `members.role`) | `{account}` | none | none | GET 405 [live] |
| `/api/ig?action=callback` | GET | Signed `state` | `code`, `state` | `ig_connections`, `meta/accounts` | Meta OAuth, Graph | not exercised |
| `/api/ig?action=publish` | POST | Owner, or `x-cron-secret` | `{postId, account}` | `posts.published`, history | Meta Graph or Upload-Post | not exercised |
| `/api/ig?action=due` | POST | `x-cron-secret` | none | as publish | as publish | no caller in repo |
| `/api/ig?action=upconnect` | POST | Owner | `{account}` | none | Upload-Post | not exercised |
| `/api/ig?action=upcheck` | POST | Owner | `{account}` | `meta/accounts` | Upload-Post | not exercised |

Frontend-to-backend calls found in the page and shim: `/api/reply`, `/api/nudge` (cr-shim.js), `/api/ig?action=<start|publish|upconnect|upcheck>` (index.html). No other `/api` paths are called.

## 2. Supabase surfaces

| Surface | Used by | Credential |
|---|---|---|
| Auth: signUp, signInWithPassword, resetPasswordForEmail, updateUser, getUser | cr-shim.js, api/nudge.js, api/ig.js | Publishable key + user |
| REST `docs` select/upsert/delete | cr-shim.js, api/reply.js, api/ig.js, cr.py | User JWT or secret key |
| RPC `doc_merge(c, i, patch)` | cr-shim.js, api/reply.js, cr.py | User JWT or secret key |
| REST `members` | cr-shim.js (own row), api/ig.js (owner check) | User JWT, secret key |
| REST `ig_connections` | api/ig.js | Secret key (**denied today**) |
| Realtime `postgres_changes` on `public.docs` | cr-shim.js | User JWT |
| Storage bucket `attachments` (public) | cr-shim.js upload; `/_blob/*` rewrite for reads | User JWT for upload, none for read |
| Management API `/v1/projects/<ref>/database/query` | scripts/sb_query.sh, import_export.py | `SUPABASE_ACCESS_TOKEN` (full admin) |
| `pg_net` + Vault | kick_watcher trigger | Vault secret `github_dispatch_token` (**absent**) |

## 3. External providers

| Provider | Purpose | Called from | Auth | Execution environment | Production-ready? |
|---|---|---|---|---|---|
| Anthropic Messages API | Instant chat replies | `api/reply.js` | `ANTHROPIC_API_KEY` (Vercel) [unknown] | Vercel | Yes, if key set; no usage tracking |
| Claude Code (claude-code-action@v1) | All agent work | `agents.yml` | `CLAUDE_CODE_OAUTH_TOKEN` (subscription) | GitHub Actions | Single subscription for all brands |
| GitHub REST | Dispatch agents, list runs | `api/nudge.js`, `api/reply.js`, DB trigger | `GITHUB_DISPATCH_TOKEN`, Vault token | Vercel, Postgres | Works only for one hard-coded repo |
| Meta Graph v23.0 | Instagram connect and publish | `api/ig.js` | App ID `2848547265546140`, config `1463737938650106`, `META_APP_SECRET` | Vercel | Broken today (DB grants) |
| Upload-Post | Instagram fallback publisher | `api/ig.js` | `UPLOAD_POST_API_KEY` | Vercel | Not in use |
| Google Flow (Veo 3.1 Lite / Omni Flash, Nano Banana) | AI video and images | flow-mcp on the Mac (not in repo) | Personal Google account | Mac browser | No |
| ElevenLabs | Voice, sound effects | claude.ai connector | Connector session | claude.ai / Mac | No |
| Kokoro-82M | Free local voice | `scripts/voice/say.py` | none | Mac (Python) | Portable, needs model files (`KOKORO_DIR`) |
| Higgsfield, Runway | Premium AI video | claude.ai connectors | Connector session | claude.ai | Paused by owner rule |
| Windsor | Instagram numbers | post-tracker agent | Windsor connector | claude.ai | Paused |
| RapidTags | YouTube tags | agent (web) | none | Agent | Manual |
| YouTube, WhatsApp | Distribution | none (copy helpers only) | none | Manual | No API integration exists |

## 4. Environment variables and secrets (names only)

| Name | Read by | Where set | Required for |
|---|---|---|---|
| `SUPABASE_SECRET_KEY` | cr.py, apply_inbox.py, api/ig.js, agents.yml | GitHub secret, Vercel, `.env.local` | Agents, inbox, Instagram |
| `SUPABASE_ACCESS_TOKEN` | sb_query.sh | `.env.local` | Admin SQL |
| `CLAUDE_CODE_OAUTH_TOKEN` | agents.yml | GitHub secret | Agents |
| `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` | api/reply.js | Vercel | Instant replies |
| `GITHUB_DISPATCH_TOKEN`, `GITHUB_REPO` | api/nudge.js, api/reply.js | Vercel | Waking agents |
| `META_APP_SECRET`, `META_APP_ID`, `META_CONFIG_ID`, `IG_API_VERSION`, `SITE_URL` | api/ig.js | Vercel | Instagram |
| `UPLOAD_POST_API_KEY` | api/ig.js | Vercel | Upload-Post |
| `CRON_SECRET` | api/ig.js | Vercel | Scheduled publish |
| `KOKORO_DIR`, `SPEED` | scripts/voice/say.py | Mac shell | Local voice |
| Vault `github_dispatch_token` | kick_watcher | Supabase Vault | Instant trigger (absent) |

Hard-coded values that block a second deployment or tenant: Supabase URL and publishable key (cr-shim.js, all three functions), repo `Sanidhiaitest/gomax_marketing_agent` (functions' default, DB trigger, setup scripts, workflow git email), Meta app and config IDs, site URL default, owner email in `schema.sql`.
