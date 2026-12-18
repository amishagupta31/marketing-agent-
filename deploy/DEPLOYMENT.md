# GoMax Deployment Guide

## Architecture

```
┌─────────────────────────────────────────────────┐   ┌──────────────────────────┐
│               Railway Project                   │   │          Vercel           │
│                                                 │   │                          │
│  Service: api (FastAPI)                         │   │  Project: frontend        │
│  ─────────────────────────────                  │   │  ─────────────────────── │
│  • POST /api/reply    (Claude AI)               │◄──│  Next.js 15 app           │
│  • POST /api/nudge    (GitHub dispatch)         │   │  /api/* → Railway api     │
│  • POST /api/ig       (Meta Graph)              │   │                          │
│  • GET/POST /api/admin/*                        │   └──────────────────────────┘
│                                                 │
│  Service: scheduler (Agent Runner)              │
│  ─────────────────────────────                  │
│  • main-agent    08:41 IST daily                │
│  • reviewer      09:41 IST daily                │
│  • watcher       hourly 09–23 IST               │
│  • scout         Mon/Wed/Fri 11:23 IST          │
│  • planner       Sunday 18:47 IST               │
│  • tracker       (paused)                       │
│                                                 │
│  Shared env: SUPABASE_*, ANTHROPIC_*,           │
│              CLAUDE_CODE_OAUTH_TOKEN            │
└─────────────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────┐
│   Supabase (existing)   │
│   dmpyizhgwuogusqoftxr  │
└─────────────────────────┘
```

---

## 1. Deploy Backend + Agents → Railway

### Create Railway project

1. Go to https://railway.app → New Project → Deploy from GitHub repo
2. Select `Sanidhiaitest/gomax_marketing_agent`

### Service 1: `api` (FastAPI backend)

In Railway dashboard → Add Service → GitHub Repo:
- **Root Directory**: `backend`
- **Build**: Dockerfile (auto-detected via `backend/Dockerfile`)
- **Port**: `8000` (Railway auto-exposes via `$PORT`)

**Environment variables** (Settings → Variables):
```
SUPABASE_URL=https://dmpyizhgwuogusqoftxr.supabase.co
SUPABASE_SERVICE_KEY=<service role key>
SUPABASE_ANON_KEY=<anon key>
ANTHROPIC_API_KEY=<key>
ANTHROPIC_MODEL=claude-sonnet-4-5
META_APP_ID=<id>
META_APP_SECRET=<secret>
META_REDIRECT_URI=https://<your-railway-domain>/api/ig/callback
META_GRAPH_VERSION=v23.0
GITHUB_TOKEN=<token>
GITHUB_OWNER=Sanidhiaitest
GITHUB_REPO=gomax_marketing_agent
GITHUB_WORKFLOW=agents.yml
ALLOWED_ORIGINS=https://<your-vercel-domain>
```

After deploy, copy the generated domain: `https://api-gomax-xxxx.railway.app`

### Service 2: `scheduler` (Agent runner)

In Railway dashboard → Add Service → GitHub Repo (same repo):
- **Root Directory**: `agents`
- **Build**: Dockerfile (auto-detected via `agents/Dockerfile`)
- **No port** needed (background worker)

**Environment variables** (can share from `api` service via Railway shared variables, plus):
```
CLAUDE_CODE_OAUTH_TOKEN=<token from: claude setup-token>
SUPABASE_SECRET_KEY=<same as SUPABASE_SERVICE_KEY above>
REPO_DIR=/repo
```

> **Note on REPO_DIR**: The scheduler needs the repo checked out at `/repo` to run
> `scripts/cr.py`. Add a build step in `agents/Dockerfile` or use Railway's
> GitHub repo mount. Simplest: add `git clone` to the Dockerfile (see below).

**Add to `agents/Dockerfile`** after the base setup:
```dockerfile
RUN git clone https://github.com/Sanidhiaitest/gomax_marketing_agent.git /repo
```
Or use a Railway deploy hook to `git pull` on each deploy.

---

## 2. Deploy Frontend → Vercel

### Connect repo

1. Go to https://vercel.com → Add New Project → Import `Sanidhiaitest/gomax_marketing_agent`
2. **Framework Preset**: Next.js
3. **Root Directory**: `frontend`

### Environment variables (Vercel → Settings → Environment Variables):
```
NEXT_PUBLIC_SUPABASE_URL=https://dmpyizhgwuogusqoftxr.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=<anon key>
BACKEND_URL=https://api-gomax-xxxx.railway.app
```

### Vercel secrets (alternative — reference in vercel.json):
```bash
vercel env add NEXT_PUBLIC_SUPABASE_URL
vercel env add NEXT_PUBLIC_SUPABASE_ANON_KEY
vercel env add BACKEND_URL
```

---

## 3. Local development

```bash
# Copy env files
cp backend/.env.example backend/.env
cp frontend/.env.local.example frontend/.env.local
# Fill in values in both files

# Run everything
docker compose up

# Or run individually:
# Backend
cd backend && uvicorn main:app --reload

# Frontend
cd frontend && npm install && npm run dev

# Agents (dry run — won't actually call Claude)
cd agents && python scheduler.py
```

---

## 4. After deploy checklist

- [ ] `GET https://<railway-domain>/health` returns `{"ok": true}`
- [ ] Frontend loads at Vercel URL and can sign in
- [ ] `/api/reply` proxies correctly from frontend to Railway
- [ ] Update `ALLOWED_ORIGINS` on Railway with the final Vercel URL
- [ ] Update `META_REDIRECT_URI` with the final Railway URL
- [ ] Add Vercel domain to Supabase Auth → URL Configuration → Site URL
- [ ] Confirm scheduler logs show agent runs at correct IST times

---

## 5. Switching agents from GitHub Actions to Railway scheduler

Once Railway scheduler is confirmed working:

1. Disable the GitHub Actions schedules (keep `workflow_dispatch` for manual runs):

```yaml
# .github/workflows/agents.yml
on:
  # schedule:   ← comment out all cron lines
  workflow_dispatch:
    ...
```

2. Keep `workflow_dispatch` as a manual backup trigger.

The Railway scheduler now owns all automated agent runs.
