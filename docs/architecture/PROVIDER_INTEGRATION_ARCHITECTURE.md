# Provider Integration Architecture

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**Scope:** Every external provider the system calls — current and target integration patterns

---

## 1. Provider Inventory

| Provider | Purpose | Current integration | Secret(s) |
|---|---|---|---|
| Anthropic | AI content generation, agent reasoning, chat reply | GitHub Actions (Claude Code), api/reply.js | `CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_API_KEY` |
| Meta Graph API v23+ | Instagram OAuth, media publish, token refresh | api/ig.js | `META_APP_ID`, `META_APP_SECRET`, per-account token in `ig_connections` |
| UploadPost (beta) | Alternative Instagram publish path | api/ig.js (publish action) | `UPLOADPOST_API_KEY` (Vercel env) |
| Supabase | Database, auth, realtime | Direct REST (browser + cr.py + ig.js), PostgreSQL (GitHub Actions) | `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SECRET_KEY`, `SUPABASE_JWT_SECRET` |
| GitHub API | Workflow dispatch (agent trigger), inbox apply | Vercel ig.js, nudge.js, kick_watcher trigger | `GITHUB_DISPATCH_TOKEN` |
| Google Flow (flow-mcp) | AI image generation | Mac-local flow-mcp process | Flow API credentials in `~/flow-mcp/.env` |
| Kokoro ONNX | Hindi voice synthesis | Mac-local `scripts/voice/say.py` | None — local model files at `KOKORO_DIR` |
| ElevenLabs | Cloud voice synthesis (future fallback) | Not yet integrated | `ELEVENLABS_API_KEY` |
| Vercel | Hosting, serverless functions, cron | Platform | `VERCEL_TOKEN` (CI/CD) |
| Render | Target hosting for FastAPI + workers | Not yet set up | `RENDER_API_KEY` |

---

## 2. Anthropic Integration

### Current

GitHub Actions runs `claude-code-action@v1` using `CLAUDE_CODE_OAUTH_TOKEN`. Each agent job starts a new Claude Code session and runs the agent prompt. `api/reply.js` uses `ANTHROPIC_API_KEY` directly with the Messages API.

### Target

FastAPI calls the Anthropic Messages API directly. The agent-worker calls Claude Code SDK.

**reply.js replacement (FastAPI ai/reply.py service):**
```python
import anthropic

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

async def instant_reply(prompt: str, context: str) -> tuple[str, dict]:
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=512,
        messages=[
            {"role": "user", "content": f"{context}\n\n{prompt}"}
        ]
    )
    text = message.content[0].text
    usage = {"input": message.usage.input_tokens, "output": message.usage.output_tokens}
    return text, usage
```

**Agent worker (agent_runner.py):**
```python
# Uses Claude Code SDK for agentic runs with tool access
# Not the Messages API — agents need file read/write, cr.py calls, etc.
# Claude Code OAuth token required; not interchangeable with API key
import subprocess

async def run_agent(agent_name: str, context: dict) -> str:
    result = subprocess.run(
        ["claude", "--agent", agent_name, "--json"],
        env={**os.environ, "SUPABASE_SECRET_KEY": settings.SUPABASE_SECRET_KEY},
        input=json.dumps(context),
        capture_output=True, text=True, timeout=300
    )
    return result.stdout
```

**Models in use:**

| Use case | Model | Reason |
|---|---|---|
| Instant chat reply | claude-haiku-5-5 | Low latency, simple task |
| Agent jobs (content, review) | claude-sonnet-5-5 | Reasoning quality |
| Planner, reviewer | claude-sonnet-5-5 | Long context, planning |

---

## 3. Meta Graph API (Instagram)

### Current ig.js integration

```
upconnect → builds OAuth URL → redirect to Instagram
start     → OAuth initiation (same as upconnect for some flows)
callback  → receives ?code, exchanges for short-lived token
           → GET /me?fields=user_id,username,account_type for IG user info
           → POST /oauth/access_token (long-lived 60-day token)
           → upsert ig_connections (service-role key)
upcheck   → SELECT from ig_connections for workspace "gomax"
publish   → POST /me/media (container), poll status, POST /me/media_publish
           → OR: UploadPost beta path if `USE_UPLOADPOST=true`
due       → query docs for scheduled posts due in next 15 min, publish each
```

### Token lifecycle

```
Instagram OAuth authorization
    ↓
Short-lived token (1 hour)
    ↓  exchange via /oauth/access_token
Long-lived token (60 days)
    │  stored in ig_connections
    ↓  refresh when < 7 days remaining
Refreshed long-lived token
```

**Token refresh call:**
```
GET https://graph.instagram.com/refresh_access_token
    ?grant_type=ig_refresh_token
    &access_token=<current_token>
```

**Failure modes and handling:**

| Failure | Detection | Recovery |
|---|---|---|
| Token expired without refresh | `OAuthException code 190` | Notify workspace_owner, set `ig_connections.token_error = 'expired'`, block publish |
| Container creation error | `error.type = 'OAuthException'` or non-200 | Log error, set doc status `publish_error` |
| Container stuck (not `FINISHED` after 30 polls) | Poll loop exhausted | Fail job, set doc status `publish_timeout` |
| Rate limit (200 publishes/day per account) | `code 4` or `code 32` | Retry after `Retry-After` header |

**Security rules (target):**
- Token stored encrypted at rest in `ig_connections.token` (Supabase column-level encryption or application-level AES)
- Token never logged or included in audit_log entries
- Token never returned to the browser
- Token refresh done server-side only

---

## 4. UploadPost Beta Integration

UploadPost is a third-party service that wraps the Instagram API and handles retries. Currently used as an optional publish path.

**Current usage in ig.js:**
```javascript
if (process.env.USE_UPLOADPOST === 'true') {
  // POST to UploadPost API instead of Meta directly
}
```

**Target:** Keep as optional publish path, selectable per-workspace in `workspaces.ig_publish_provider` column (`'meta_direct'` or `'uploadpost'`). The ig-publish-worker checks this flag before choosing the publish path.

**Risk:** UploadPost is a third-party intermediary that receives the access token. If discontinued, the fallback is Meta direct. This is a founder decision on whether to keep it.

---

## 5. Supabase Integration

### Current paths

| Caller | Method | Key |
|---|---|---|
| Browser (read) | Supabase REST (`/rest/v1/`) | Anon (publishable) |
| Browser (auth) | Supabase Auth (`/auth/v1/`) | Anon |
| api/ig.js (write) | Supabase REST | Service-role (server-side) |
| cr.py | Supabase REST | Service-role |
| apply_inbox.py | Supabase REST | Service-role |
| GitHub Actions (agent) | cr.py (see above) | Service-role via cr.py |

### Target paths

| Caller | Method | Key |
|---|---|---|
| Browser (auth) | Supabase Auth directly | Anon |
| Browser (realtime) | Supabase Realtime | Anon |
| Browser (read, non-sensitive) | Supabase REST (anon) | Anon |
| FastAPI (all mutations + reads) | asyncpg direct Postgres (port 6543 transaction pooler) | Named app role (not service-role) |
| Workers | asyncpg (same as FastAPI) | Named app role |
| cr.py (backward compat) | Supabase REST | Service-role (unchanged) |

**JWT verification in FastAPI:**
```python
import jwt as pyjwt

def verify_supabase_jwt(token: str) -> dict:
    return pyjwt.decode(
        token,
        settings.SUPABASE_JWT_SECRET,
        algorithms=["HS256"],
        audience="authenticated",
    )
```

The JWT secret (`SUPABASE_JWT_SECRET`) is the Supabase project JWT secret — found in Supabase dashboard > Project Settings > API. It is never shared with the browser or committed to the repo.

---

## 6. GitHub API Integration

### Current

Two uses:
1. `api/nudge.js`: dispatches `workflow_dispatch` to `agents.yml` using `GITHUB_DISPATCH_TOKEN`
2. `kick_watcher` PostgreSQL trigger: fires `pg_net.http_post` to GitHub API on doc changes

### Target

The `kick_watcher` trigger URL changes from GitHub API to FastAPI:
```sql
-- Current target URL in trigger:
-- https://api.github.com/repos/Sanidhiaitest/gomax_marketing_agent/dispatches

-- Target URL after FastAPI is live:
-- https://api.gomax.app/agents/jobs
-- with header: Authorization: Bearer <CRON_SECRET>
```

This removes the GitHub cold start from the latency path. The FastAPI endpoint enqueues the job immediately.

`nudge.js` can be updated to call `POST https://api.gomax.app/agents/jobs` and pass through the GitHub dispatch as an optional secondary trigger (or drop the GitHub dispatch entirely once workers are live).

**Token scope required for GitHub dispatch:**  
`GITHUB_DISPATCH_TOKEN` needs `repo` scope (or `actions: write` with fine-grained PAT). After migration to FastAPI workers, this token can be revoked if no other GitHub API calls remain.

---

## 7. Google Flow (flow-mcp)

**Current:** Mac-local only. `~/flow-mcp/` directory, runs as a local MCP server. Claude on VS Code calls it directly for image generation.

**Target:** No server-side integration planned. Flow generation remains a human-in-the-loop Mac operation triggered by Claude VS Code sessions. The FastAPI backend does not call Flow.

**Constraint:** Flow API credentials are local to the Mac. They are not in the repo or in GitHub Actions secrets. This remains unchanged.

---

## 8. Kokoro / Voice Synthesis

**Current:** `scripts/voice/say.py`, Mac-only, model files at `KOKORO_DIR`, hf_beta Hindi voice.

**Target (Phase A — no change):** Remains Mac-local. The voice-worker runs only when `KOKORO_DIR` is set and `sys.platform == 'darwin'`.

**Target (Phase B — cloud fallback):** 
```python
async def synthesize(text: str, voice: str = "hf_beta") -> bytes:
    if settings.KOKORO_DIR and sys.platform == "darwin":
        return await kokoro_local(text, voice)
    elif settings.ELEVENLABS_API_KEY:
        return await elevenlabs_cloud(text, voice_id=settings.ELEVENLABS_VOICE_ID)
    else:
        raise RuntimeError("No voice synthesis provider available")
```

**ElevenLabs fallback voice selection:** Needs Sharad approval — the Hindi voice quality and accent must match Kokoro hf_beta to meet the `docs/rules/30-voice.md` requirement.

---

## 9. Provider Secret Management

**Current state:** Secrets are split across four locations:
- Vercel env vars (for api/ functions)
- GitHub Actions secrets (for agents)
- Mac `.env.local` (for cr.py on Mac)
- Local model files (Kokoro — no secret, just filesystem)

**Target state (FastAPI):** All secrets consolidated in Render env vars. Mac `.env.local` kept for local cr.py use only.

**Secret rotation checklist (to be done before production launch):**

| Secret | Rotation method | Who rotates | Downtime |
|---|---|---|---|
| `META_APP_SECRET` | Regenerate in Meta App Dashboard, update Render env | Sharad (Meta app owner) | Requires ig.js redeploy |
| `SUPABASE_SECRET_KEY` | Generate new key in Supabase, update all locations | Sanidhi (Supabase owner) | cr.py + FastAPI simultaneously |
| `SUPABASE_JWT_SECRET` | Rotate in Supabase, update FastAPI | Sanidhi | All active sessions invalidated |
| `CLAUDE_CODE_OAUTH_TOKEN` | Revoke + generate in claude.ai, update GitHub + Render | amishagupta31 / Sanidhi | Agents offline until updated |
| `GITHUB_DISPATCH_TOKEN` | Revoke + generate in GitHub PAT settings | amishagupta31 / Sanidhi | nudge.js / trigger offline |

Rotation is a founder decision. The table above is for planning only.

---

## 10. Provider Error Budget and Fallbacks

| Provider | Acceptable downtime | Fallback if down |
|---|---|---|
| Anthropic | Hours — agents can queue | Jobs stay `pending` until back up |
| Meta Graph API | Hours — scheduled posts can delay | Queue job, retry up to 3×, then notify |
| UploadPost | Unlimited — optional path | Switch `ig_publish_provider` to `meta_direct` |
| Supabase | Minutes — all features depend on it | No fallback — Supabase is the data store |
| GitHub Actions | Days — agents can run from workers | Workers handle agent jobs; GH Actions is backup |
| Kokoro / ElevenLabs | Days — voice is non-blocking | Use ElevenLabs fallback; or skip voice for that job |
| Google Flow | Days — human-triggered | Claude session on Mac waits for Flow to return |
