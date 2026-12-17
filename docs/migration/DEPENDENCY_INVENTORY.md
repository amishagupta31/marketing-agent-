# Dependency inventory (Phase 0 audit)

Audited 17 Dec 2026 on `main` @ `6b22082`. Evidence labels: see CURRENT_ARCHITECTURE.md.

## 1. Runtime dependencies

| Dependency | Version / source | Used by | Pinned? |
|---|---|---|---|
| Supabase JS | `@supabase/supabase-js@2.45.4` UMD from cdn.jsdelivr.net, in `index.html` | Browser | Version pinned; no Subresource Integrity hash |
| Node.js (Vercel default) | Vercel runtime | `api/*.js` | No `package.json`, no engines field |
| Node built-ins: `crypto`, global `fetch`, `FormData` | Node 18+ | `api/ig.js` | n/a |
| Python 3 | GitHub runner / Mac | `cr.py`, `apply_inbox.py`, render scripts | No `requirements.txt` |
| Postgres extensions | `pg_net 0.20.4`, `supabase_vault 0.3.2`, `pgcrypto 1.3`, `uuid-ossp 1.1`, `pg_stat_statements 1.11` [live] | Triggers | Managed by Supabase |
| GitHub Actions | `actions/checkout@v4`, `anthropics/claude-code-action@v1` | Workflows | Major tag only |

## 2. Media pipeline dependencies (Mac, not declared anywhere)

Imports counted across `scripts/` and `campaigns/` Python files:

| Package | Files | Purpose |
|---|---|---|
| playwright (+ Chromium) | 33 | HTML templates rendered to frames, covers |
| numpy | 18 | Audio and image maths |
| Pillow | 16 | Images |
| subprocess -> ffmpeg / ffprobe | 9 | Encoding, mixing, overlays |
| librosa | 1 | Beat and audio analysis |
| cv2 (OpenCV) | 1 | Video frames |
| kokoro_onnx (+ espeak-ng, model files) | 1 | Local TTS |
| jsdom (Node) | 1 | `scripts/test/ui-test.js` |
| Whisper (offline transcription) | docs only | Voice-over check |

57 script files call Chromium, Playwright or ffmpeg. There is no lock file, container or install script; versions are whatever is on the Mac.

## 3. Local-only dependencies (block cloud execution)

| Item | Where | Effect if Mac is off |
|---|---|---|
| flow-mcp at `~/flow-mcp`, outputs `~/flow-mcp-out` | Mac | No AI video or images |
| Google Flow personal account and browser session | Mac | Same |
| ElevenLabs and other connectors | claude.ai account | No premium voice |
| `gomax/` full-size originals (git-ignored) | Mac | Re-renders impossible elsewhere |
| `/Users/sanidhi/Desktop/Gomax content and marketing/...` | 2 script files (incl. `scripts/test/ui-test.js`) | Scripts fail on any other machine |
| `scripts/live-bridge.sh` (uses `shasum`) | Mac | Chat answered only by hourly watcher |
| `~/Desktop/GoMax Links.html` | `make-links-page.py` | None (convenience) |

## 4. Account and platform dependencies

| Account | Owner | Used for |
|---|---|---|
| Supabase project `dmpyizhgwuogusqoftxr` | Client | Database, auth, storage |
| Vercel project (gomax-control-room) | Client [unknown plan] | Hosting, functions |
| GitHub `Sanidhiaitest/gomax_marketing_agent` (private) | Client | Code, media, agents |
| Claude subscription (OAuth token) | Client | Agents |
| Anthropic API key | Client [unknown] | Instant replies |
| Meta app "Marketing control room" | Client | Instagram |
| Google account (Flow, AI Pro) | Client | AI media |
| ElevenLabs account | Client | Voice |

## 5. Size and growth

- Git pack: 2.46 GiB [live]. `control-room/media`: about 2.5 GB.
- Largest known file: `control-room/media/full/khokhli_v9.mp4`, 94.76 MB (GitHub hard limit is 100 MB per file).
- Earlier repo docs measured 570 MB on 25 Nov and about 100 MB growth a week; actual growth since then is about 4x that rate.

## 6. Unknown dependencies (explicitly reported)

- Vercel plan, environment variables and deployment history.
- GitHub Actions secrets present and recent run results.
- Supabase plan, Auth settings (email confirmation, redirect allow-list, password policy), backups (PITR or daily).
- What runs on the Mac beyond the repo (other MCP servers, cron jobs).
