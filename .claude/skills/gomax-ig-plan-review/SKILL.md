---
name: "gomax-ig-plan-review"
description: "Plan GoMax's Instagram and Facebook week across every format and all five audiences, audit past posts by outlier multiple and sends, score the profile, and refresh competitor research."
---

# GoMax: plan and review

Adapted from instagram-agent-skill (ig-plan, ig-audit, ig-profile, ig-viral, MIT). Tools: `git clone https://github.com/Jakeschincariol/instagram-agent-skill.git /tmp/ig`.

## Weekly plan
Read the project docs (playbook `12-playbook-formats-audiences-ai-video.md`, brand guide, voice, post log, what-works). Always run a research sub-agent first. Plan only the best ideas.

**Every format, every week** (Instagram + Facebook): reels 4-5, carousels 2 (incl. animated), 1 static/meme, **Stories daily (3-5 frames)**, highlights refresh, 1 collab post when possible, trial reels when unlocked, broadcast channel 2-3 messages, Notes, Instants (team's phone, mutuals and close friends), monthly Live, Threads 3-5 text posts, Facebook reels/page posts/stories mirrored, and helpful posts in local FB groups. Festivals only for major days.

**Five audiences:** masons, contractors, architects/interior designers, dealers, homeowners. Each post targets one (set `audience` in the Control Room); each week covers all five, roughly 30/20/20/15/15 (masons/contractors/homeowners/architects/dealers). Architects get English-leaning premium spec content; homeowners get emotional, simple Hindi.

**Tiku ji:** real ad clips may be cut, cropped and framed with text cards; never AI. Plan at least one Tiku clip a week once the videos are in Drive.

**AI video (Higgsfield):** plan the concept only; scripts go through skill `gomax-higgsfield-video` and need Sharad's FINAL before any generation.

Post mix, never two of the same type back to back:
- Proof (1 a week, reel with a real number or site result)
- Teach (1 to 2, reel or carousel: which adhesive or grout, how to apply, mistakes)
- Opinion (1, reel: e.g. cement mortar vs adhesive, cheap adhesive on big tiles)
- Story (1 a fortnight: a site scene with a cost)
- Offer (1 a fortnight: dealer or product carousel or stories)
For each slot give the angle (not just a topic), format, hook formula number and assets needed. Default posting time is 7:30 pm IST, but the first 2 seconds matter far more than the hour. Stories: 3 to 5 frames daily, with the sticker at frame 4. Engagement list of 10: 5 reach, 3 peers, 2 buyers (local dealers and contractors). Write the plan as a project doc `plan-week-YYYY-MM-DD.md`, add every item (with format and audience) to the GoMax Marketing Control Room (artifact slug 044bc9e0-91b4-4b70-a337-b1a17988074a, collection `posts`, status planned), and send it to Sharad for approval.

## Audit (weekly, from Windsor insights or Sharad's screenshots)
Work out, showing the working: outlier multiple (views / account median), non-follower reach %, hold at 3s, average watch time, sends per reach, follows per reach. Rank by outlier multiple and sends, not raw views. Also break results down by audience and by format (stories: reach, taps forward, replies, sticker taps). Compare the top 5 and bottom 5 by hold at 3s first, then hook formula, format, length and theme. Check day/time last. Say how confident you are (6 posts can't show a pattern). Views with no follows is a profile problem, not a hook problem. Update the post log and send Sharad: STOP x, DO MORE y.

## Profile score (monthly)
Score against /tmp/ig/skills/ig-profile/rubric.json (12 items, 100 points), from screenshots or the public profile. Never log in. Fix in order of points lost: name field ("GoMax | Tile Adhesive & Grout"-style search words), bio line 1, pinned three (best proof, product chooser, dealer offer), highlights (Products, Kaise Lagaye, Dealer Bano, Architects, Projects, Tiku ji, Contact), the single link, grid covers.

## Competitor swipe (monthly)
Accounts: MYK Laticrete, Ardex Endura, Roff, Kerakoll, Weber, Bostik, Fosroc, plus adjacent ones (Dr. Fixit, tile brands, mason creators). Read about 12 reels each at human speed, never scrape, never log in on Sharad's behalf. Capture account, followers, median views, views, hook verbatim and length into a TSV and run `python3 /tmp/ig/skills/ig-viral/swipe.py captured.tsv --out swipe.md`. Report formulas that over-index, structural patterns, unclassified hooks, and 3 GoMax versions. Copy the formula, never the video. Save to project doc `06-swipe.md` and Drive `02 Competitor Research`.