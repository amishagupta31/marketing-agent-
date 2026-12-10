# GoMax Content & Marketing: handover from the claude.ai chat
_Moved to Claude Code on 2026-11-23. Source: the shared claude.ai chat (pasted by Sanidhi)._

## Where everything is now (23 Nov, from the 2 ZIPs)
- `gomax/docs/`: all 19 project docs. **Read `00-START-HERE.md` and `13-mistakes-never-again.md` before making anything.**
- `gomax/control-room/GoMax_Control_Room.html`: Control Room code. The live artifact (claude.ai/artifact/1XmaqV3hckqL8dUvPMMkiM) is under another claude.ai account, so Claude Code can't read or edit it.
- `gomax/reels/` (galti-pakdo, khokhli, pankha-fan-trend, raat-ke-2-baje, reel1-ek-adhesive), `carousels/`, `stories/`, `images/`
- Skills installed to `.claude/skills/` (gomax-ig-create, gomax-ig-engage, gomax-ig-plan-review)
- Approver is **Sharad**. Nothing posts without his OK on that exact version.

## Brand basics
- Brand: **GoMax Industries**, tile adhesive. Products: **P40, P20, IS100** bags.
- Instagram: **@_gomax_industries**, 866 followers at last check. Target: **cross 1,000** (unlocks Trial Reels for A/B testing hooks).
- Google account for Flow: gomaxindustries2272@gmail.com
- Language/voice: Hinglish/Hindi, aimed at mistri, thekedaar, architect and homeowners (ghar wale), plus dealers.
- Audience CTA style: comment-keyword funnels ("Comment DEALER", "Comment TILE"). Auto-DM isn't set up yet; it needs an Instagram-approved DM tool such as ManyChat. Windsor can't send DMs.

## Control Room (claude.ai artifact, "Only you")
A dashboard artifact made inside the claude.ai chat. **It isn't in the artifact gallery this account sees from Claude Code**, so it has to be exported or rebuilt here.
- Tabs after the restructure: **Today · Content · Plan · Ideas · Numbers · Team** (+ a Growth tab for MASLA).
- Content: filter chips 🤖 AI Reel · 🎬 Reel · 🗂 Carousel · 📱 Story · 😂 Meme/Post. Each item shows its type colour and "👉 Your move: …". List → detail on mobile, with Preview / Files / History.
- Look: warm paper background, serif headings, monospaced labels (styled after the creator @alucreative's tool).
- "6 agents running" pill → Team tab: main agent, watcher, post tracker, Viral Scout, weekly planner, reviewer.
- Today: pending approvals, next 3 days, latest numbers, a do/don't strip.
- Less text: long notes sit behind a tap.

## Rules I must follow (from "13 mistakes never again")
- **Always tell Sanidhi exactly what I'm about to make before generating anything** (credits/time).
- Never post anything unapproved.
- Judge Instagram creators' claims critically ("Claude doubled my followers" is unproven).
- Don't add new tabs or sections when asked to *reorganise*; improve the existing structure.
- Keep the UI low on text and clear on mobile.
- AI-made visuals: turn on Instagram's "AI info" label when posting.
- No gamchha or check cloth stereotypes on characters; each persona gets a clearly different costume, same face.

## MASLA method (doc 16)
- **M Map profile:** weak spot is no person in the first second, so ~85% of viewers skip.
- **A Analyse competitors:** gap is real failure sounds + mistri humour + the "why", in Hinglish.
- **S Spot ideas:** top 3 are the coin test (Sikka Test), the fan trend and the trowel ASMR (planned Wed 26 Nov).
- **L Launch scripts:** 3 hooks each (curiosity, bold, pain point) + a full script.
- **A A/B test:** Trial Reels need ~1,000 followers.

## Content status
| Item | Type | Status |
|---|---|---|
| Pankha Ghooma (fan trend) v3, `gomax_pankha_v3.mp4`, 13.6 s | AI Reel | **Ready, waiting for approval**. Real fan photo spins; outfit changes per blade pass: Mistri → Thekedaar → Architect → Ghar wale → end card with P40/P20/IS100, "Tum kaunse ho? 1, 2, 3 ya 4". Sanidhi: "rest all is perfect". |
| Dealer Sunday | Carousel + story poll + caption + WhatsApp msg | in packs |
| Bag Code | Carousel (posted), story, team reel, WhatsApp msg for mistri groups | partly posted |
| Sikka Test (coin tap) | Reel | waiting for the team's clip |
| Trowel ASMR | Reel | planned Wed 26 Nov |
| Khokhli (v5–v8), Raat (voices), Reel1 v4 realvoice, stories, carousels S1–S7 | various | made earlier in the chat |
| 3 posts already put up | — | **Sanidhi still needs to say which 3** |

Fan reel caption:
```
Pankha ghooma… aur mistri badal gaya 😄 Tum inme se kaun ho?

1️⃣ Mistri: "Koi bhi chalega?"
2️⃣ Thekedaar: "Jaldi khatam karo!"
3️⃣ Architect: "Ekdum level chahiye."
4️⃣ Ghar wale: "Tile kabhi na hile."

Sab ki ek hi demand: sahi tile adhesive.

Comment mein apna number likho, aur us dost ko bhejo jo 2 number wala hai 😅

#tileadhesive #mistri #construction #fantrend #gomax
```

## Tools and logins (as of the chat)
| Tool | Used for | Status |
|---|---|---|
| Windsor.ai | Instagram posting + numbers | **Disconnected**, needs reconnect via Windsor link |
| Google Flow (labs.google/flow) | AI photos (0 credits) and video (Veo, 10 credits/clip; 50 free/day) | Signed in on the Claude desktop browser; project "Gomax Reels" |
| flow-mcp (github.com/GTAI-1/flow-mcp) | Drive Flow from Claude Code | **Installed 2026-11-23** at `~/flow-mcp`, connected to Claude Code (user scope) as `flow`; FFmpeg installed. Sign in: `cd ~/flow-mcp && npm run login`. Outputs go to `~/flow-mcp-out`. Control panel: http://127.0.0.1:8787 |
| instagram-agent-skill (github.com/Jakeschincariol/instagram-agent-skill) | IG skills | Folded into 3 GoMax skills: create, engage, plan-review |
| Higgsfield, Runway | AI video | Connected in claude.ai |

## Open to-dos
1. Approve / change Pankha v3, then post with the trending song + AI label.
2. Reconnect Instagram (Windsor).
3. Tell Claude which 3 posts were already published.
4. Decide on auto-DM (ManyChat) for comment-keyword funnels.
5. Team to shoot the Sikka Test coin-tap clip.

## Handover 25 Nov 2026, 9:20 pm (claude.ai chat → next Claude)
**Do next (26 Nov morning, after Google Flow's free daily credits reset):**
1. Tau Ki Adalat Ep 1 (`posts/2026-11-30-reel-tau-adalat-ep01`): clip 1 is already in Flow project "Gomax Reels" ("Judge bangs lathi…"). Make clips 2–4 with Veo 3.1 Lite x1 (10 credits each, Sharad approved by "make the video"): evidence close-up (lathi taps black grout joint), verdict, laugh ending. Ingredient: `assets/tau-ki-adalat/FINAL_ep01_look.jpg`. Script in the post doc. Edit + text cards + end card with the real Purepoxy HG 1200 photo → v1 ready.
2. Pankha fan v8 (`posts/2026-11-24-reel-pankha`, status changes): each look (mistri, thekedaar, architect, ghar wale) as a short moving clip, not a still. ≈4 × 10 Flow credits: tell Sharad the count first. Keep remote opening, role names, sound. Remove `claimedBy` from both posts when done.
- Flow tips: use the bottom prompt bar only (never the agent side panel); images = Nano Banana 0 credits; download a video by reading its signed URL from network requests, fetching it in the page and PUTting it to a Higgsfield `media_upload` presigned URL (free), then curl it.

**Built today:** phone layout fix; cover download; "Make one like this" (Ideas); instant chat replies `control-room/api/reply.js` (needs `ANTHROPIC_API_KEY` in Vercel); instant agent wake `api/nudge.js` (needs `GITHUB_DISPATCH_TOKEN`); hourly backup watcher; follow-up rule (agents/_common.md); Tiku Ep 1 v5 + cover v3; client pitch deck https://claude.ai/artifact/EWUB9s2wFwJTvz1FBSXqJA; plan `docs/platform/control-room-platform-plan.md`; test report `docs/platform/test-report-2026-11-25.md`.
**Waiting on Sharad:** Vercel keys, Windsor, 2 pilot clients, HQ repo, Tiku live link, approvals (Tiku v5, Galti v5, Pankha v8 later).
**Next build:** fix plan in `docs/platform/fix-plan.md`.


## 10 Dec 2026 (claude.ai chat): handover to VS Code
Done and in the Control Room (status ready, waiting for Sharad's Approve):
- Tiku ji Ka Gyaan Ep 3 v1 (`media/tiku3_v1.mp4`, real clip only; render files `scripts/render/tiku3/`) + cover.
- GoMax Wrapped 2026 reel v1 (`media/wrapped_v1.mp4`; `scripts/render/wrapped/w2.html` + `rec.py`) + cover.
- Click-to-WhatsApp ads v1: 5 ads x 2 sizes (`media/ads/`, copy + targeting in `docs/plans/ads-click-to-whatsapp.md`). DRAFTS: no ads run, no money spent.
New rules: doc 21 (share/save/comment in every video), doc 22 (clean minimal premium), doc 23 (covers). Instagram review: `docs/reports/2026-12-10-instagram-review.md`.
Open:
- Sharad: reconnect Instagram in Windsor (still inactive "password_changed" at 10 Dec 13:00 IST). The built-in browser on Sharad's Mac IS signed in to @_gomax_industries (read-only use: views from the /reels/ grid, og:description for likes/comments).
- Brand Story Part 1 fixes (chhote audio, 5 modern backgrounds, ribbon blender, board animation, "phir se business karenge") are still pending; Part 2 v4 waits for feedback.
- Pure Clean v4, Cement vs Adhesive v4, Galti Pakdo 2 v3: ready, waiting for Approve. Tiku Ep 2 v3: Sharad posts himself.
- Real photos/specs needed for floor hardener, PP fibre, steel fibre, micro silica ads.
- 10 Dec 13:10 IST update: Instagram is RECONNECTED in Windsor (account 17841472411972658, @_gomax_industries). First job in VS Code: pull real per-post numbers (views, reach, saves, shares, follows) via Windsor `get_data` (call `get_fields` first) into `growth/stats`, then re-rank last month's posts.
- Sharad says Manoj's reels are now posted as Collab with @_gomax_industries. Track their numbers on our account.

## 10 Dec 2026 (VS Code → claude.ai chat): please do
1. From the signed-in browser, list EVERY post on @_gomax_industries (all ~356): date, type, topic in 5 words, views. Write it to `docs/reports/instagram-grid.md` and push. VS Code uses it so we never repeat a topic (rule 24).
2. Note the exact upload dates of: Pankha, Tile-on-tile carousel, Cement ya Adhesive, Tiku Ep 2 (Control Room needs `postedOn`).
