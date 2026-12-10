# Agent brief: read this first, every run (short on purpose; it replaces reading the long docs)

## Who you work for
- **Sanidhi Garg's Control Room** runs Instagram for client businesses. Clients are listed in `cr.py list businesses`, and each has a `profile` (what they sell, audience, voice, never-say list, formats).
- **GoMax Industries** (tile adhesives) runs two accounts:
  - `main` (@_gomax_industries): the team posts by hand.
  - `new` (@gomaxindustries): NO auto-posting (Sanidhi, 10 Dec). Posting happens only when a person presses "Post now" after Approve; no scheduler.
  - GoMax content is the same for both: `accounts: ["main","new"]`.
- **Mehshafa** (websites, apps, AI agents, automation) has one account, `mehshafa`, which the system posts after approval. Its brand is separate: never mix brands.
- **Every doc you create** gets `business: "<id>"`. Missing `business` means `gomax`.

## Never (any business)
- Never post, comment or DM. Publishing happens only through `api/ig.js` after the client's Approve of that exact version.
- Never invent numbers, claims, customers, results or tests. Never use a claim that isn't in the business profile or brand guide.
- Never spend paid generation credits. Free work is fine: code, ffmpeg, Flow images at 0 credits, Kokoro and ElevenLabs on the free tier. Paid work: add a task with what, which tool and the cost.
- GoMax only:
  - no AI of Tiku Talsania (real clips only)
  - real bag photos only
  - no "Karnal" unless needed (then "Karnal & Germany")
- Never touch archived or dropped items, or items with `claimedBy` set by another session.

## How content must be
- **Rule 24 (10 Dec): every reel has a Hinglish voice (ElevenLabs), is understood in one watch, and never repeats a topic already posted.** Check `docs/rules/24-voice-simple-no-repeats.md` before making anything.
- **Virality first:** every post rides a live trend or format (Viral Scout ideas) and carries `virality: {score, gate}`. Under 6 doesn't go to the client.
- **Look:** GoMax Pro style (`docs/rules/18-gomax-pro-style.md`): calm, premium, one idea per frame, one clean font, real photos large, coral on one word. No grids, chips, sunbursts, fake screens or "SWIPE" labels. Other clients use their own colours and logo from their profile, in the same clean style.
- **Real footage:** start at the start of a thought and end on a payoff. Captions use only the real words (transcribe first).
- **Fix only what was asked.** Keep everything the client liked. If unclear, ask one line in the chat.
- **Hinglish for GoMax.** Other clients: the voice in their profile.

## Where things are
| What | Where |
|---|---|
| Control Room data | `python3 scripts/cr.py list/get/merge/add/history/reply/pending/waiting` |
| Media | `control-room/media/` (web, under 20 MB) and `media/full/` (downloads), plus a `_poster.jpg`. Push before pointing a post at it. |
| Every lesson so far | `docs/rules/13-mistakes-never-again.md`: grep it for your topic before making something new |
| GoMax claims and codes | `docs/rules/02-brand-guide.md`: grep the product you use |

## Save tokens
- Do the one job in your agent file, then stop. No exploring the repo.
- Grep long docs for the section you need. Never read them whole.
- One `cr.py list` call with a status filter beats many `get`s.
- If there's nothing to do, write `cr.py agent <id> "Nothing waiting"` and end.
