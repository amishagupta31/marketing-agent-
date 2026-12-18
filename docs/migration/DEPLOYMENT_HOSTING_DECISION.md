# GoMax Deployment Hosting Decision
**Date:** 2026-12-18

---

## 1. What the Repository Currently Contains

### Vercel (existing production)
- `control-room/vercel.json` — deployed at `gomax-control-room.vercel.app`
  - Rewrites `/m/*` → `/media/*`
  - Rewrites `/_blob/*` → Supabase storage
  - Serverless functions in `api/*.js`, max 60s duration

### Railway (newly added, not yet deployed)
- `backend/railway.toml` — FastAPI web service, Dockerfile build, `/health` healthcheck
- `agents/railway.toml` — Python scheduler worker, no port
- Both were added in this session. No Railway project exists yet.

### Render
- **No Render configuration exists anywhere in the repository.**
- The "earlier architecture planning selected Render" referenced in the task comes from documentation/discussion that was superseded. The committed config files all point to Railway.

---

## 2. Hosting Architecture Decision

**Recommendation: Railway for backend + agents. Vercel for frontend.**

This is already the direction the committed files point to. No Render config was ever written.

### Trade-off table

| Factor | Railway | Render |
|---|---|---|
| Config already in repo | ✅ `railway.toml` × 2 | ❌ Nothing |
| Docker support | ✅ Native | ✅ Native |
| Background worker service | ✅ Worker service type | ✅ Background worker |
| Persistent cron jobs | ✅ Via scheduler service | ✅ Cron jobs built-in |
| Shared env vars across services | ✅ Shared variables | ⚠️ Per-service |
| Free tier for testing | ✅ $5 trial | ✅ Free tier (sleeps) |
| Cold starts | ❌ Workers can sleep on free plan | ❌ Free tier sleeps after 15 min |
| Paid plan for always-on | $5/month per service | $7/month per service |
| Monorepo multi-service | ✅ Root directory per service | ✅ Root directory per service |
| Rollback | ✅ Deployment history | ✅ Deployment history |

**Decision: Railway.** Config files already committed. No re-work needed to switch.

---

## 3. Worker Deployment Requirements

The agent scheduler (`agents/scheduler.py`) needs:

| Requirement | Detail |
|---|---|
| `claude` CLI available | Installed via `npm install -g @anthropic-ai/claude-code` in Dockerfile |
| Repo clone on disk | `agents/Dockerfile` must `git clone` the repo to `/repo` |
| `CLAUDE_CODE_OAUTH_TOKEN` | Required env var — same token as GitHub Actions `CLAUDE_CODE_OAUTH_TOKEN` secret |
| `SUPABASE_SECRET_KEY` | For `scripts/cr.py waiting` check |
| Internet access | To call Anthropic API, Supabase, GitHub |
| Long-running process | APScheduler blocks; Railway keeps it alive |
| No persistent storage | Agents write to Supabase + git; no disk state needed |

**Note on REPO_DIR:** The scheduler needs the full repo at `/repo` to call `python3 scripts/cr.py`. The simplest approach is to add to `agents/Dockerfile`:
```dockerfile
ARG GITHUB_TOKEN
RUN git clone https://${GITHUB_TOKEN}@github.com/Sanidhiaitest/gomax_marketing_agent.git /repo
```
Or use Railway's GitHub integration to auto-clone.

---

## 4. Cron / Background Job Requirements

| Job | Schedule (UTC) | Implementation |
|---|---|---|
| Main agent | `11 3 * * *` | APScheduler in scheduler.py |
| Reviewer | `11 4 * * *` | APScheduler |
| Quick watcher | `37 3-17 * * *` | APScheduler |
| Full watcher | `41 6,10,14 * * *` | APScheduler |
| Viral Scout | `53 5 * * 1,3,5` | APScheduler |
| Weekly planner | `17 13 * * 0` | APScheduler |

GitHub Actions `agents.yml` currently runs these. Once Railway scheduler is live and confirmed, the schedule block in `agents.yml` should be commented out (keeping `workflow_dispatch` as manual backup).

---

## 5. Persistent Storage Requirements

**None.** All state is in Supabase. Neither the backend nor the scheduler needs a persistent volume.

---

## 6. Health Checks

| Service | Healthcheck |
|---|---|
| FastAPI (`api`) | `GET /health` → `{"ok": true}` — configured in `backend/railway.toml` |
| Scheduler | No HTTP port; Railway monitors process exit code |

---

## 7. Environment Variables Needed Per Service

### Railway `api` service
```
SUPABASE_URL
SUPABASE_SERVICE_KEY        (renamed from SUPABASE_SECRET_KEY)
SUPABASE_ANON_KEY
ANTHROPIC_API_KEY
ANTHROPIC_MODEL
META_APP_ID
META_APP_SECRET
META_CONFIG_ID              (missing from backend/.env.example — add it)
META_REDIRECT_URI           (must point to Railway URL /api/ig?action=callback)
META_GRAPH_VERSION
GITHUB_TOKEN                (renamed from GITHUB_DISPATCH_TOKEN)
GITHUB_OWNER
GITHUB_REPO                 = gomax_marketing_agent (fix default)
GITHUB_WORKFLOW
CRON_SECRET                 (missing — add it)
UPLOAD_POST_API_KEY         (missing — add it)
ALLOWED_ORIGINS             (Vercel frontend URL)
```

### Railway `scheduler` service
```
CLAUDE_CODE_OAUTH_TOKEN
SUPABASE_SECRET_KEY
REPO_DIR                    = /repo
```

### Vercel `frontend`
```
NEXT_PUBLIC_SUPABASE_URL
NEXT_PUBLIC_SUPABASE_ANON_KEY   (renamed from NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY)
BACKEND_URL                     (Railway api URL)
```

---

## 8. Founder Approval Needed

Before deploying to Railway:

1. **Confirm Railway is the agreed platform.** The old discussion mentioned Render; committed config says Railway. Sharad/Sanidhi should confirm.
2. **Confirm the domain plan.** Will `gomax-control-room.vercel.app` stay as the production URL, or will a custom domain move to the new Vercel frontend?
3. **Instagram OAuth redirect URI.** Must be updated in the Meta app settings when the Railway URL is known. Only the Meta app owner can do this.
4. **CRON_SECRET rotation.** A new CRON_SECRET for the Railway backend is needed (old one is in Vercel env vars).
5. **GitHub token.** A new fine-grained `GITHUB_TOKEN` for Railway (old `GITHUB_DISPATCH_TOKEN` is set in Vercel).
