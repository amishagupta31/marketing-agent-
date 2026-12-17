# Background Worker Architecture

**Date:** 2026-12-17  
**Status:** Design — not implemented  
**Scope:** All background and scheduled processing — current GitHub Actions system and target Python workers

---

## 1. Current Architecture (GitHub Actions)

```
Supabase trigger (kick_watcher on docs INSERT/UPDATE)
    │  pg_net HTTP POST to GitHub API
    ▼
GitHub Actions workflow_dispatch  →  agents.yml
    │
    ├── main agent      (8:41 AM IST daily)
    ├── reviewer agent  (9:41 AM IST daily)
    ├── watcher agent   (hourly, + dispatch)
    ├── scout agent     (Mon/Wed/Fri morning)
    ├── planner agent   (Sunday morning)
    └── tracker agent   (paused)

control-room-inbox.yml
    │  triggers on push to data/inbox/*.json
    └── apply_inbox.py  → upserts docs table, commits applied files
```

**Limitations identified:**
- Each GitHub Actions run costs 2–5 minutes of cold start + 60s minimum billing unit
- `kick_watcher` trigger fires on every doc INSERT/UPDATE — network cost even for silent edits
- No job queue — watcher can stack if workflow_dispatch fires faster than it completes
- Concurrency group `keep-only-latest` cancels in-flight runs — in-progress work can be lost
- `CLAUDE_CODE_OAUTH_TOKEN` and `SUPABASE_SECRET_KEY` stored as GitHub Actions secrets — secure but no rotation mechanism
- Mac-only media scripts cannot run in GitHub Actions
- No retry on transient failures — entire job fails

---

## 2. Target Worker Architecture

```
FastAPI (Render web service)
    │  POST /agents/jobs  or  internal queue push
    ▼
Job Queue (Supabase-backed simple queue in public.worker_jobs)
    │
Render Background Workers (Python processes, persistent)
    ├── agent-worker      reads/writes docs, calls Anthropic
    ├── media-worker      ffmpeg, Pillow, Playwright (needs Mac initially)
    ├── ig-publish-worker scheduled publish, Meta Graph API calls
    └── voice-worker      Kokoro ONNX synthesis (Mac-only until cloud)

Render Cron Service
    └── POST /ig/due every 15 min  →  ig-publish-worker picks up
```

---

## 3. Job Queue Design

The queue is a Postgres table to avoid introducing Redis. This is sufficient for the expected job volume (< 100 jobs/day).

```sql
create table public.worker_jobs (
  id            uuid primary key default gen_random_uuid(),
  workspace_id  text not null references public.workspaces(id),
  job_type      text not null,          -- 'agent_run' | 'media_render' | 'ig_publish' | 'voice_synth'
  payload       jsonb not null default '{}',
  status        text not null default 'pending',   -- pending | running | done | failed
  priority      int  not null default 5,           -- 1=high, 10=low
  attempts      int  not null default 0,
  max_attempts  int  not null default 3,
  scheduled_at  timestamptz not null default now(),
  started_at    timestamptz,
  finished_at   timestamptz,
  error         text,
  created_by    uuid references auth.users(id),
  created_at    timestamptz not null default now()
);

create index worker_jobs_pending_idx
  on public.worker_jobs (priority, scheduled_at)
  where status = 'pending';
```

**Queue worker loop (each worker type):**
```python
async def run_worker(job_type: str, handler: Callable):
    while True:
        job = await claim_job(job_type)      # UPDATE ... RETURNING, atomic claim
        if job is None:
            await asyncio.sleep(5)
            continue
        try:
            await handler(job)
            await complete_job(job["id"])
        except RetryableError as e:
            await retry_job(job["id"], str(e))
        except Exception as e:
            await fail_job(job["id"], str(e))
```

**Atomic claim (prevents double-processing):**
```sql
UPDATE public.worker_jobs
SET status = 'running', started_at = now(), attempts = attempts + 1
WHERE id = (
  SELECT id FROM public.worker_jobs
  WHERE job_type = $1
    AND status = 'pending'
    AND scheduled_at <= now()
    AND attempts < max_attempts
  ORDER BY priority, scheduled_at
  FOR UPDATE SKIP LOCKED
  LIMIT 1
)
RETURNING *;
```

---

## 4. Agent Worker

Replaces the GitHub Actions agent runs. Each agent type maps to a job_type with a prompt file.

**Job payload:**
```json
{
  "agent": "watcher",
  "trigger": "dispatch",
  "doc_id": "uuid",
  "reason": "inbox reply received"
}
```

**Worker behaviour:**
1. Load agent prompt from `agents/<agent>.md`
2. Build context: fetch relevant docs via cr.py equivalents (Supabase service-role queries)
3. Call Anthropic API (claude-sonnet-5-5)
4. Parse response for CRUD ops (same format as cr.py)
5. Apply ops via db transaction (same guards as cr.py: refuse writes to protected collections)
6. Write audit_log entry

**Agent schedules (preserved from agents.yml):**

| Agent | Current cron | Worker cron |
|---|---|---|
| main | 8:41 AM IST daily | Render cron: `11 3 * * *` UTC |
| reviewer | 9:41 AM IST daily | Render cron: `11 4 * * *` UTC |
| watcher | hourly + dispatch | queue job on doc change |
| scout | Mon/Wed/Fri morning | Render cron: `0 4 * * 1,3,5` UTC |
| planner | Sunday morning | Render cron: `0 4 * * 0` UTC |
| tracker | paused | paused |

**Migration note:** `kick_watcher` Supabase trigger continues to fire during transition. The trigger URL changes from GitHub API to `POST https://api.gomax.app/agents/jobs` with a shared secret. The FastAPI endpoint enqueues the job. This removes the GitHub Actions cold start from the latency path.

---

## 5. Media Worker

Currently Mac-only scripts. The worker design abstracts the execution environment.

**Job payload:**
```json
{
  "render_type": "reel",
  "script_path": "scripts/render/reel_v3.py",
  "inputs": {
    "template": "navy_coral",
    "clips": ["media/clip1.mp4"],
    "caption": "...",
    "music": "media/audio/track.mp3"
  },
  "output_path": "control-room/media/post-2026-12-17.mp4"
}
```

**Execution model (current):**
- Worker checks `sys.platform == 'darwin'` — Mac-only scripts fail fast on other platforms with a clear error
- Output written to repo `control-room/media/` and pushed via git (same as today)
- Render cloud can't run Kokoro or ffmpeg with Playwright in the free tier — Mac worker stays local until budget allows

**Execution model (future / cloud):**
- Render Pro instance with ffmpeg, Pillow, and headless Chromium
- Kokoro voice → ElevenLabs cloud as fallback when Mac unavailable
- Media files stored in Supabase Storage private bucket instead of git repo

**Key dependencies:**
```
ffmpeg          video/audio encode
Pillow          image compositing
Playwright      headless browser for slide/frame capture
librosa         audio analysis
numpy           array ops
Kokoro ONNX     Hindi voice synthesis (Mac / local)
```

---

## 6. Instagram Publish Worker

Replaces the `?action=due` path in `api/ig.js`.

**Job payload:**
```json
{
  "doc_id": "uuid",
  "workspace_id": "gomax",
  "scheduled_for": "2026-12-18T08:41:00Z",
  "media_url": "https://...",
  "caption": "...",
  "media_type": "REELS"
}
```

**Worker steps:**
1. Fetch token from `ig_connections` for workspace (service-role query)
2. Check token expiry — if within 7 days, refresh and upsert
3. POST to Meta Graph `/me/media` (container creation)
4. Poll container status until `FINISHED` (max 30 attempts, 5s apart)
5. POST to `/me/media_publish`
6. Update doc status to `published`, log `ig_media_id`
7. Write audit_log entry

**Retry policy:**
- Transient errors (5xx, timeout): retry up to 3 times with exponential backoff
- Token expired: attempt refresh once; if refresh fails, set doc status to `auth_error`, notify workspace_owner
- Container error: fail job, set doc status to `publish_error`

---

## 7. Voice Worker

Wraps `scripts/voice/say.py` as a queue-driven job.

**Job payload:**
```json
{
  "text": "Voice-over script text",
  "voice": "hf_beta",
  "output_path": "control-room/media/voiceover-2026-12-17.wav",
  "pronunciation_check": true
}
```

**Worker steps:**
1. Verify pronunciation of every word (custom dict loaded from `docs/rules/30-voice.md`)
2. Load Kokoro model from `KOKORO_DIR`
3. Synthesize to output path
4. Verify output is non-empty WAV
5. Update job status

**Mac-only constraint:** Kokoro ONNX requires the model files at `KOKORO_DIR` — this worker runs only on Mac until ElevenLabs fallback is wired up.

---

## 8. Inbox Worker (unchanged path)

The `control-room-inbox.yml` / `apply_inbox.py` path continues as-is during the transition. It is a git-push-triggered flow that cloud sessions and non-Mac Claudes rely on. It does not block the FastAPI migration.

**When it can be deprecated:**
- All Claude sessions that currently write to `data/inbox/` can reach the FastAPI `/docs/*` endpoints directly
- FastAPI PUT/PATCH endpoints implement the same op types (merge, set, add, history, export)
- `cr.py` updated to call FastAPI instead of Supabase REST

---

## 9. Secrets and Environment Variables

| Secret | Current location | Target location |
|---|---|---|
| `SUPABASE_SECRET_KEY` | GitHub Actions secret, Mac `.env.local` | Render env var, FastAPI config |
| `CLAUDE_CODE_OAUTH_TOKEN` | GitHub Actions secret | Render env var (agent-worker only) |
| `ANTHROPIC_API_KEY` | GitHub Actions (via Claude Code) | Render env var (FastAPI + workers) |
| `GITHUB_DISPATCH_TOKEN` | Vercel env var | Render env var (agent-worker) |
| `META_APP_ID`, `META_APP_SECRET` | Vercel env var | Render env var (ig-publish-worker) |
| `CRON_SECRET` | Vercel env var | Render env var (ig-due endpoint) |
| `SUPABASE_JWT_SECRET` | Not in Vercel | Render env var (auth middleware) |

**Key rotation plan:** Each secret should be rotatable without downtime. Render supports multiple revisions; update the env var and redeploy. GitHub Actions secrets rotate independently. This is a founder decision; rotation frequency not set.

---

## 10. Monitoring

| Signal | Mechanism |
|---|---|
| Job stuck > 10 min | Render health check endpoint reads `worker_jobs` count where `status='running' AND started_at < now() - interval '10 min'` |
| Job failed max_attempts | Write to `public.worker_errors` table, optionally send Supabase email |
| IG publish failed | Update doc status field → Control Room shows error state |
| Agent run exception | Log exception to `audit_log`, update job `error` field |
| Token expiry approaching | ig-publish-worker checks during each run, refreshes proactively |
