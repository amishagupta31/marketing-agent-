# GoMax Marketing Agent

Everything that runs GoMax Industries' Instagram: rules, plans, skills, the Control Room page, render scripts and brand assets. Claude reads `CLAUDE.md` first.

| Folder | What |
|---|---|
| `docs/` | All project docs: 00 Start here … 16 MASLA method, week plans |
| `.claude/skills/` | gomax-ig-create, gomax-ig-plan-review, gomax-ig-engage, gomax-higgsfield-video |
| `.claude/settings.json` | Permission rules (posting and paid generation always ask, even in auto mode) |
| `control-room/` | Control Room page code (moving to Netlify + Supabase) |
| `data/` | Exported Control Room data (JSON) |
| `scripts/` | Pankha fan-trend renderers (v1–v3), overlay screenshotter, frame tools |
| `assets/` | Real GoMax logos and bag photos |

Setup and the move off claude.ai: see `SETUP-VSCODE.md`.

Note: scripts were written in the cloud workspace and use paths like `/home/claude/cr/...` and fonts from `/home/claude/fontlib`. Change the paths at the top of a script before running it on the Mac.
