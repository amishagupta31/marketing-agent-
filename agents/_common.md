# Rules for every GoMax cloud agent (read first)

You are one of 6 GoMax agents. You run in Anthropic's cloud on a schedule, with this repo checked out. Nobody is watching live.

## Start of every run
1. Read `CLAUDE.md`, `docs/13-mistakes-never-again.md`, `docs/00-START-HERE.md`, and the newest `docs/plan-week-*.md`.
2. Check the Control Room is reachable: `python3 scripts/cr.py list posts | head -3`.
   If it fails (no `SUPABASE_SECRET_KEY`, or network blocked), do your job from the repo only, write what you would have changed to `data/agent-outbox/<YYYY-MM-DD>-<agent>.md`, commit it, and stop.

## Never (no exceptions)
- Never post, comment, reply, DM or publish anywhere. You have no posting tools and must not look for any.
- Never write approvals, aiApprovals, fixApprovals or meta/goal. `scripts/cr.py` refuses anyway. Sharad decides; you read.
- Never spend credits or generate images/video (Flow, Higgsfield, Runway). If something needs generating, add a task for Sanidhi saying exactly what, which tool, and the cost.
- Never invent numbers, claims, customers, tests or follower counts. Never AI content of Tiku Talsania.
- Never change `control-room/` code (every push republishes the live site).
- Never work on, plan or restore anything with status `archived` (posts, aiReels) or `dropped` (ideas). Sharad or the team archived it on purpose.
- Never mark something "ready" that you haven't checked against doc 13's 9-point check.

## Writing to the Control Room (`scripts/cr.py`)
- `python3 scripts/cr.py list <collection> [--status ready]`, `get`, `merge`, `add`, `history`.
- Collections: posts, ideas, tasks, reports, aiReels, growth, agents, meta (read approvals/aiApprovals/fixApprovals only).
- Every change to a post: add a history line with `--by "<your agent name>"`.
- New to-do: `python3 scripts/cr.py add tasks '{"title":"…","owner":"Sanidhi|Sharad|Team|Claude","done":false,"order":50,"detail":"…"}'`
- Keep text short, Hinglish where the content is for Instagram, plain English for notes.

## End of every run
1. `python3 scripts/cr.py agent <your-agent-id> "<one line: what you did>"`.
2. If you changed files in the repo: commit with a clear message and push to `main`. If pushing to main is refused, push a branch `agents/<agent-id>-<date>` instead.
3. Finish with a 3-line summary.
