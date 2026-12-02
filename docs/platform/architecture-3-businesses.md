# Control Room: architecture to run 3 businesses (December 2026 pilot)

Research behind the numbers: `docs/platform/research-free-stack-2026-12.md` (prices at $1 = ₹88; items marked ❓ there are unverified).

## The 3 accounts in the pilot
| # | Account | Content | Who posts |
|---|---|---|---|
| 1 | GoMax **old** account (@_gomax_industries) | GoMax content | Team, from the phone |
| 2 | GoMax **new** account | The same GoMax content | The system, automatically, after Sharad's Approve |
| 3 | **Sanidhi Garg** (consultancy that sells Control Room, control-room-hq.vercel.app) | Its own content: showing what Control Room makes, for manufacturer clients | The system, automatically, after approval |

If the month works (see "Pass or fail" below), the same setup opens to outside businesses.

## How one post flows
```
Brand brain ──▶ Planner + Viral Scout ──▶ Makers ──▶ Reviewer ──▶ Approval ──▶ Publisher ──▶ Insights
  (per brand)    (trend → idea, weekly)   (code/AI)  (claims,     (Control      (official      (reach, saves,
                                                      brand,       Room; later  Instagram API) shares per post)
                                                      visual)      WhatsApp)
      ▲                                                                                              │
      └──────────────────── learning loop: every edit, rejection and result updates the brain ◀──────┘
```

## Layers and the cheapest tool that is good enough
| Layer | Now (pilot) | Why / cost |
|---|---|---|
| Brain + text (plans, captions, scripts) | Claude via **API key**: Haiku 5.5 drafts, Sonnet 5.5 reviewer, Opus monthly plan | ≈ ₹100–150 per brand a month. The subscription isn't meant for client production. |
| Code-made reels, carousels, stories, covers | ffmpeg + headless Chrome templates (GoMax Pro style) | Free; most posts are made this way |
| AI images | Google Flow (Nano Banana, 0 credits) on the Mac; later Gemini API (NB2 Lite ≈ ₹1.5/image) | Free now, cheap later |
| AI video | Flow Veo 3.1 Lite (10 credits per clip; 50 free a day, Pro adds 1,000 a month) | The only real cost. Cap at 2–4 AI reels per brand a month. |
| Voice | **ElevenLabs first** (Sanidhi: its free tier gives really good Hindi voices), Kokoro (free, local) as a backup | ₹0 on the free tier |
| Transcription and caption check | whisper.cpp (local, free) | Free |
| Design extras | Canva (autofill templates) and Figma connectors, both available in Claude | Free with existing accounts |
| Stock footage | Pexels / Pixabay APIs | Free |
| Posting | Meta **Instagram API with Instagram Login** (`control-room/api/ig.js`, built) | Free; up to 100 API posts per account a day |
| Numbers | Instagram Insights API (same connection) | Free, so Windsor isn't needed |
| Database, logins | Supabase (Free now → Pro $25 when paid) | |
| Files | Supabase Storage now → **Cloudflare R2** (10 GB free) | Also gets the 570 MB of media out of git |
| Schedules | Supabase **pg_cron** calling `/api/ig?action=due` and agent jobs | Vercel Hobby cron runs only once a day |
| Dashboard | Vercel (Hobby now → Pro when a client pays) | Hobby is for non-commercial use only |
| Live replies | VS Code live bridge (Mac) + `api/reply.js` (needs the API key) | |

## Data model (multi-business)
- `businesses`: id, name, plan, licence key (HQ switch), brand brain file, claims register, goal.
- `accounts`: id, business, handle, `postedBy` (team | claude), connected (token in `ig_connections`, server-only).
- `posts`: business, `accounts[]`, media, caption, approvals, `published{account: id, link}`, insights.
- `memory`: approved captions + the draft they came from + edit diff + 7-day results.
- Every page and agent reads the business from settings. Nothing brand-specific stays hardcoded; GoMax's names, series and the 20K goal move into its business row.

## Brand brain: how the system learns each brand's language
1. **Onboarding (30 min of client time):**
   - website crawl, which gives products and claims
   - the last **30** Instagram posts with their numbers. Scalio reads 12 and only for style; we read 30 and also see what actually performed.
   - up to 30 real product photos, auto-tagged
   - a **10-minute voice note** from the owner in Hindi/Hinglish, transcribed. This captures how they really talk.
   - 3 competitor handles
2. **One brand file per business** (6–10K words): voice (language mix, slang allowed or banned, 10 "sounds like us" and 10 "never say" examples), audiences and their words, **claims register** (each claim with its source), visual rules, series and characters. The client approves it once. For GoMax this exists today as doc 02, doc 03, doc 18 and Settings → Business profile.
3. **Approved-caption memory:** the 15 best recent approved captions go into every prompt. pgvector + Gemini embeddings come later, past ~200 captions.
4. **Learning loop:** every edit and rejection is turned into a proposed rule each night. A human approves rule changes before they take effect. For GoMax this is already the "rules updated every time" habit (doc 13).
5. **Reviewer before any human sees it:**
   - claim check against the register: unmatched claims are blocked, never silently rewritten
   - brand words and language mix
   - visual check: real pack, logo, no garbled Hindi
   - platform check: length, size, music licence

## Where we win against Scalio (₹999 / ₹1,999 + GST, DIY app)
- **Market:** Indian manufacturers that sell through dealers and mistris (building materials, hardware, paints, pipes, electricals). They have bigger budgets than shop owners.
- **Model:** done for you, not do it yourself. We plan, make and post, and nothing goes out without the client's Approve.
- **Engine:** virality first. Trend-led Hinglish series and recurring characters (Tau Ki Adalat, Galti Pakdo), with every technical claim checked.
- **Pitch:** "Your brand's own Hinglish reel series that dealers forward and mistris trust, with every claim checked before it goes live."
- **Price:** ₹2,499–4,999 a month, with AI reels as the metered extra.

## Cost per brand per month (from the research)
| Scale | Cost per brand | At ₹2,499 |
|---|---|---|
| 3 brands (pilot) | ≈ ₹2,500–2,800 on paid plans; ≈ ₹700 on free tiers | Run the pilot on free tiers |
| 100 brands | ≈ ₹1,250–1,850 (₹850–1,100 if AI reels are capped at 2) | 25–65% margin |

## Pilot: 30 days, 3 accounts
**Week 1 (setup):** Meta app + connect accounts 2 and 3; Sanidhi Garg business profile; API key; first week of content for all 3.
**Weeks 2–4 (run):** every day, plan → make → review → approve → post (auto on 2 and 3, team on 1) → numbers back.

**Pass or fail (measured in Insights):**
1. ≥ 90% of planned posts go out on time on the auto accounts, with zero posts that weren't approved.
2. ≥ 70% of items approved with no or small edits by week 4. This shows the brand brain is learning.
3. Under 15 minutes a day of owner time per brand.
4. No Instagram warnings or blocks.
5. Cost stays under ₹1,000 per brand on free tiers.
6. Reach and saves trend up against the November baseline.

**What can break, and the fallback:**
| What breaks | Fallback |
|---|---|
| Mac asleep (Flow, live bridge) | Code-made posts still go out; AI video waits |
| Token expiry | Refreshed weekly automatically |
| Meta limits on unverified apps | Our own accounts work as app roles; outside clients need App Review |
| Claude limits | Moving to the API key removes this |

## Needed from Sanidhi (pilot checklist)
1. **Meta app** (free, ~15 min), developers.facebook.com:
   - Create App → "Other" → Business type → add the **Instagram** product → "API setup with Instagram login".
   - Add the redirect URL `https://gomax-control-room.vercel.app/api/ig?action=callback`.
   - Add the new GoMax and Sanidhi Garg accounts as **Instagram testers** and accept the invites in each app.
   - Copy the App ID and App Secret.
2. Both auto accounts set to **Business or Creator**. With Instagram login, no Facebook Page is needed.
3. **Vercel keys:**
   - `META_APP_SECRET` only (App ID 2848547265546140 and configuration ID 1463737938650106 are built in)
   - `SUPABASE_SECRET_KEY` (from `.env.local`; Claude can add it with your OK)
   - `CRON_SECRET` (Claude generates it)
   - `ANTHROPIC_API_KEY` (console.anthropic.com, about $5 a month for 3 brands)
4. **Yes** to two locked tables in the GoMax database: `ig_connections` (Instagram logins) and the HQ tables (switch).
5. **Sanidhi Garg business:** what it sells, who it's for, logo, 10–30 photos, any claims and proof, and a 10-minute voice note about the business.
6. Optional: Google AI Pro (₹1,950) for 1,000 more Flow credits a month if AI video is wanted beyond the free 50 a day.

## Build order (Claude)
1. Scheduler on Supabase pg_cron → `/api/ig?action=due` every 15 min; insights pull each night.
2. Businesses layer: business switcher, per-business brand file, settings and goal; agents take the business as input.
3. Claims register + automatic reviewer (blocks unmatched claims).
4. Onboarding flow for a new business: website + last 30 posts + photos + voice note → draft brand file.
5. Media to R2; agents on the API key; HQ licence switch on every business.
