# 20 · Reel script framework (any brand)

Sharad, 4 Dec 2026: "My reels are not getting million views and the followers aren't increasing. Add this to the agent." This is brand-agnostic. It works for GoMax and for every other brand the Control Room runs. Every reel and carousel script goes through it before anything is made. It sits on top of doc 19 (visual hook in 0–1.5 s) and doc 06 (what works).

No framework guarantees a million views. What it does is remove the reasons a post can't travel: a weak first second, no value, no reason to save, share or follow.

## Step 0 · Pick ONE goal per reel (before writing)
Exactly one of these: **followers · comments · saves · shares · leads/sales.** Write it at the top of the script. The CTA, the hook angle and the caption all follow from it.

## Step 1 · Audience research (once per brand, refreshed monthly)
For each audience (one person, not "everyone"), list:
1. 10 common problems
2. 10 frustrations
3. 10 desired outcomes
4. 10 repeated questions
5. 10 common mistakes
6. 10 objections or limiting beliefs
7. The emotional reasons behind these problems (shame, fear of loss, pride, money worry, family pressure)
8. The exact phrases and words this audience uses (their language, not ours: "tile hil rahi hai", "khokhli awaaz", "seelan")

Sources, in order of trust: real comments and DMs → dealer/mason/sales-team conversations → Sharad's own experience → competitor comment sections. Mark anything not yet checked with real people as a **hypothesis**. Store the lists in `docs/brands/<brand>-audience-research.md`. Every script must point at one item from these lists.

## Step 2 · Write the script in 4 blocks

### HOOK (0–1.5 s): grab attention immediately
- **Text hook + verbal hook, together, in the first frame.** On-screen text (≤ 6 words, big, in the safe zone) AND a spoken line or striking sound at the same moment. Never a silent static frame. Never a logo first.
- The hook must call out one problem, mistake, desire or surprising truth from the audience lists, in their words.
- Pair it with a visual hook (doc 19): motion, a shock, a before/after, a hand doing something.
- Write 3 hooks from 3 different formulas and keep the strongest (score with hookscore.py per the create skill).

### VALUE: make the viewer feel understood
- Explain the problem, mistake, misconception or insight.
- Say what they're already thinking ("Tum sochte ho cement sasta hai…").
- Useful information, not filler. One idea per beat; change the frame every 2–4 s.

### SOLUTION: clear and actionable
- One clear fix. Use steps, a framework or a simple example when it helps (e.g. "Bag par code dekho: C1T · C1TE · C2TE").
- Show it being done where possible (real footage beats a card).
- The product appears as the tool that solves it, not as the opening.

### CTA: ONE clear next action, matched to the goal
- **Followers:** give a compelling reason to follow ("Har hafte ek galti pakdenge — follow karo").
- **Comments:** an easy but meaningful question ("Tumne kitni galtiyan pakdi? 1, 2 ya 3?").
- **Saves:** make it worth revisiting (a chart or checklist on screen: "Save karo, site pe kaam aayega").
- **Shares:** say who should get it ("Apne mistri ko bhejo").
- **Leads/sales:** a natural next step without sounding desperate ("Dealer chahiye? Comment karo DEALER").
- One CTA only. Never stack "like, share, subscribe, comment, follow".
- The last line should echo a hook word so the reel loops.

## Step 3 · Gate before showing the client (add to the doc 13 nine-point check)
- [ ] One goal written at the top
- [ ] Hook = text + verbal (or sound) in the first 1.5 s, from an audience-list item, in their words
- [ ] Value makes the viewer feel understood (states their thought or mistake)
- [ ] Solution is one clear action
- [ ] Exactly one CTA, matching the goal
- [ ] No brand or logo before second 2 (except a small corner bug)
- [ ] Captions burned in; every spoken word captioned
- [ ] Score the virality gate (doc 13); below 6/10 is not sent

## Step 4 · Learn from every post (no data = no learning)
After 24 h and 72 h, log in the post log: views, reach, non-follower %, **3-second hold**, average watch, saves, shares, comments and follows. Then judge:
- 3-second hold < 40% → the hook failed. Rewrite the hook first, not the body.
- Good hold but low average watch → the value is slow. Cut filler and change frames faster.
- Good watch but no saves or shares → the CTA or the "worth keeping" reason is missing.
- Follows / reach < 0.5% → no reason to follow. Make it a series with a promise.

Double down on whatever beats the brand's median by 2x or more (outlier multiple, doc 06). Keep a winning hook formula and re-run it on a new topic.


## Add-on (10 Dec): the CTA is built into the video
The ONE CTA appears inside the video too: a save moment, share arrows to IG's share button with a named person to send it to, and the comment question on the end card. Details: docs/rules/21-share-save-comment.md.
