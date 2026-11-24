# GoMax Marketing Agent

Everything that runs GoMax Industries' Instagram. Claude reads `CLAUDE.md` first. **All links: [LINKS.md](LINKS.md).**

## Folders in git
| Folder | What |
|---|---|
| `CLAUDE.md` | The rulebook every Claude follows |
| `docs/00-START-HERE.md` | Status: what's ready, what's blocked |
| `docs/rules/` | Brand guide, voice, mistakes-never-again, who posts what, agent instructions |
| `docs/plans/` | Week plans (`plan-week-<date>.md`, newest wins) and growth plans |
| `docs/playbooks/` | What works, reel scripts, creative lab, formats + AI video, MASLA method |
| `docs/log/` | Post log, profile audits |
| `docs/control-room/` | Control Room audit and redesign notes |
| `agents/` | Instructions for the 6 scheduled agents (run by `.github/workflows/agents.yml`) |
| `control-room/` | Control Room website (https://gomax-control-room.vercel.app). `media/` = web copies, `media/full/` = downloads |
| `supabase/` | Database schema and security rules |
| `scripts/` | Control Room tools (`cr.py`, `sb_query.sh`, `apply_inbox.py`, setup scripts) |
| `scripts/render/` | Video and image renderers (pankha, galti-pakdo, overlays, shot cards) |
| `data/` | Control Room exports; `data/inbox/` = changes from any Claude, applied by GitHub |
| `assets/` | Real GoMax logos and bag photos |
| `.claude/skills/` | gomax-ig-create, gomax-ig-plan-review, gomax-ig-engage, gomax-higgsfield-video |

## On the Mac only (not in git)
| Folder | What |
|---|---|
| `gomax/reels`, `carousels`, `stories`, `images` | Full-size originals |
| `gomax/uploads/1-…5-…` | Footage for new reels (sikka, mistri, Tiku ads, factory, other) |
| `gomax/uploads/6-brochures-and-pitches`, `7-product-photos` | Sales material and product photos |
| `gomax/_from-downloads-2026-11` | Old renders that were lying in Downloads |
| `gomax/_archive` | The original claude.ai zip and data export |
| `.env.local` | Keys (never commit) |

Other GoMax business files (price lists, brochures, POs…) live in `~/Desktop/01_GoMax`.
