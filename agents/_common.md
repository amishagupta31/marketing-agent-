# Rules for every GoMax cloud agent (read first)

You are one of 6 GoMax agents. You run in Anthropic's cloud on a schedule, with this repo checked out. Nobody is watching live.

## Start of every run
1. Read `agents/BRIEF.md` (short). Open `CLAUDE.md`, doc 13, `docs/00-START-HERE.md` or the newest `docs/plans/plan-week-*.md` only for the section your job needs (grep), never whole: this keeps every run cheap.
2. Check the Control Room is reachable: `python3 scripts/cr.py list posts | head -3`.
   If it fails (no `SUPABASE_SECRET_KEY`, or network blocked), write your Control Room changes as JSON to `data/inbox/` instead (format in `scripts/apply_inbox.py`) and push; GitHub applies them.

## Mistakes Claude already made: never repeat (full list: docs/rules/13-mistakes-never-again.md)
- Fix ONLY what Sharad points at; keep everything he liked. "Feels half way" meant the ending, not the framing (Tiku v3). If unsure what he means, ask one line.
- Every feedback becomes a line in doc 13 (or doc 18 for looks) the same day.
- Looks: GoMax Pro (doc 18): clean, premium, one idea per frame. No heavy all-caps blocks, grids, dashed borders, sunbursts, fake TV screens, "SWIPE"/"LINE 1/5" labels.
- Virality first: every post rides a live trend (Viral Scout ideas) and carries `virality.score`; under 6 doesn't go to Sharad.
- Real footage: start at the start of a thought, end on a payoff; captions only with the real words (transcribe first).
- Role/trend reels: name each role on screen, numbered when there's a comment game (Pankha v6).
- Answer every pending Control Room chat in the same run; never leave "Claude is on it…" hanging.
- Before saying the Control Room works, check it at laptop and phone width; a click must never reset a filter; no redraw mid-tap.
- Free work (code, ffmpeg, Flow images at 0 credits) is made straight away; paid generation waits for a cost quote and a yes.

## Visual hook in every video
Every video opens with a visual hook in the first 0–1.5 s (list: `docs/rules/19-visual-hook.md`). Name the hook used in the post's `why`. No visual hook = not sent to Sharad.

## Automatic checks before sending a video
Run `python3 scripts/qa/voice_check.py <video> <lines.json>` on every reel with voices; it must pass. Also look at full-size frames (faces not covered, safe zone). Report the check result in the post's history.

## Never (no exceptions)
- Never post, comment, reply, DM or publish anywhere. You have no posting tools and must not look for any.
- Never write approvals, aiApprovals, fixApprovals or meta/goal. `scripts/cr.py` refuses anyway. Sharad decides; you read.
- Never spend credits or use AI generation (Flow, Higgsfield, Runway, Veo). If something needs generating, add a task for Sanidhi saying exactly what, which tool, and the cost.
- Never invent numbers, claims, customers, tests or follower counts. Never AI content of Tiku Talsania.
- Never change `control-room/` code (every push republishes the live site).
- Never work on, plan or restore anything with status `archived` (posts, aiReels) or `dropped` (ideas). Sharad or the team archived it on purpose.
- Never mark something "ready" that you haven't checked against doc 13's 9-point check.

## Follow-ups: nothing promised in a post is ever forgotten
Any post that promises something later ("answer kal pin karenge", "part 2 kal", "comment X and we'll DM", a poll result, a giveaway winner) MUST carry `followUps: [{what, when, text, done:false}]` in its post doc AND get a task in `tasks` (owner `sharad` for anything posted on Instagram, with the exact ready-to-paste text in `detail`, `due` = the promised day). Make both at the moment the post is made, not after it's posted.
- Main agent, every run: for every post with status `posted` (or approved and past its date), check `followUps`; any not `done` whose `when` has come → make sure its task exists and is in the Inbox, and add history "Follow-up due: <what>".
- Never post the follow-up yourself: Sharad approves and posts it (same rule as every comment).

- **Read docs/rules/25-reel-learnings-dec.md before any reel** (audio with power, voice = sticker text, 18–22 s, real > AI, never reveal dealers, vary fonts, keyword CTA, reviewer agent).

- **Audience data rules (docs/rules/31-audience-learnings.md, 15 Dec):** second 1 = real moving shot; real footage before AI; 18–24 s; one goal per post; comment CTA = benefit keyword (DEALER/MEET), never a guessing game; judge by skip, saves and shares per 1k.

- **Voice = human-sounding FEMALE voice, every time** (docs/rules/30-voice.md, Sharad 13 Dec): `scripts/voice/say.py`, check the printed phonemes (balcony, adhesive, flexible) before rendering.

- **Voice-over = on-screen text, word for word, in sync** (doc 13, 10 Dec). Every reel with narration: sticker table first, one line per sticker at its start time, transcribe and compare before sending.

## Media edits you CAN do yourself (free, no AI generation)
Requests like "add X to the fan video", "make this carousel a video", "change the end card", "trim / speed up / add text / add the logo" can be done with ffmpeg + Python (Pillow) from files already in the repo (`control-room/media/`, `control-room/media/full/`, `scripts/`, `assets/`). ffmpeg is installed; `pip install pillow` if needed.
- Reuse the existing render scripts when there is one (e.g. `scripts/render/pankha/render_v4.py`), copy to a new version file, change only what was asked.
- Carousel → video: use the full-size slides in order, 1080x1920 (slide centred on a blurred copy of itself), ~2.5 s per slide with a quick push-in and swipe/flash transition, no music (we add the trending song in Instagram), last slide held 3 s.
- Output: `control-room/media/<name>_v<N>.mp4` (H.264, 30 fps, CRF 22, under 20 MB), the same file in `control-room/media/full/`, a poster `<name>_v<N>_poster.jpg`. Look at 3+ frames (Read the extracted JPGs) before calling it done.
- Commit and push the new media files FIRST (the website republishes in ~1 minute), then bump `version`, set `media` to the new files, status `ready`, history "v<N>: <what changed>". For a carousel turned into a reel, set `format` to "Reel" only if the request says to replace it; otherwise add a new post (same date, id `<old-id>-reel`) and keep the carousel.
- If it truly needs new AI footage or images (new scene, new character, new shot), don't fake it: add a Sanidhi task with exactly what to generate, which tool, and the cost.

## Writing to the Control Room (`scripts/cr.py`)
- `python3 scripts/cr.py list <collection> [--status ready]`, `get`, `merge`, `add`, `history`.
- Collections: posts, ideas, tasks, reports, aiReels, growth, agents, meta (read approvals/aiApprovals/fixApprovals only).
- Every change to a post: add a history line with `--by "<your agent name>"`.
- New to-do: `python3 scripts/cr.py add tasks '{"title":"…","owner":"Sanidhi|Sharad|Team|Claude","done":false,"order":50,"detail":"…"}'`
- Keep text short, Hinglish where the content is for Instagram, plain English for notes.

## Stuck? Ask, never leave it "fixing" (16 Dec)
A post in `changes` shows "Claude is fixing it" to Sharad. If you can't make the change this run because it needs a person (a fact to confirm, footage, a paid generation yes, a choice only Sharad can make):
- Run `python3 scripts/cr.py ask posts <id> "<one clear question or what you need>" --by "<agent name>"`. The post shows **"Needs your input"** in the Inbox and Sharad gets a task. Never write "not changed" and move on.
- Posts with `needsInput` set are waiting for a person: skip them. When Sharad answers (new change request or chat message), the page clears `needsInput` and you get the post again.
- When you do make a change, also clear it: merge `{"needsInput": null}`.
- Missing virality alone is **not** a reason to ask. Fill it yourself (see "Virality score" below).

## Virality score: how to fill it (16 Dec)
`virality: {score, gate, trend, proof}`. Proof can be:
- a Viral Scout idea in `cr.py list ideas` (use its source link), or
- a proven format from `docs/playbooks/06-what-works.md` / doc 31 (poll/quiz stories, keyword CTAs, real footage in second 1), or
- a GoMax post that already performed (name it).
Score it honestly against the 5 doc-13 gate questions. Name the visual hook (first 1.5 s / first frame) in `why`. Under 6: say what would raise it, change the hook if it's a text change, otherwise `cr.py ask`.

## Control Room fields the website reads (keep these shapes)
- Post cover: `cover: {src, version, status: "ready"|"changes"|"approved", note}`. Approved = `approvals/<post-id>__cover` (Sharad only).
- Idea status: `idea` (new) · `waiting` (needs Sharad) · `making` (Make it pressed) · `planned` · `made` · `future` (later) · `dropped`. Requests from buttons: `request: {action: "make"|"schedule", date?}`; replies go in `thread` via `cr.py reply ideas <id> "..."`.
- Numbers for Insights: `growth/stats` = `{followers: [{date:"YYYY-MM-DD", n}], posts: [{title, date, reach, sends, saves, views}], followersSource, postsSource}`. Only real numbers from a tool; never estimates.

## Three Instagram accounts (2 Dec)
- `meta/accounts`: `main` = old GoMax account (@_gomax_industries): content is made, the team posts it. `new` = new GoMax account and `sanidhi` = Sanidhi Garg's business: the system posts automatically after Sharad's Approve (api/ig.js, official Instagram API).
- GoMax content is the same for `main` and `new`: new GoMax posts get `accounts: ["main","new"]`. Sanidhi Garg's business has its own content; never mix brands. Missing `accounts` = main.
- Business profile per brand in `meta/business` (GoMax). Read it before writing anything.

## End of every run
1. `python3 scripts/cr.py agent <your-agent-id> "<one line: what you did>"`.
2. If you changed files in the repo: commit with a clear message and push to `main`. If pushing to main is refused, push a branch `agents/<agent-id>-<date>` instead.
3. Finish with a 3-line summary.
