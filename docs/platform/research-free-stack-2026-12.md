# Control Room: Free/Lean Stack and Positioning vs Scalio

Research date: 2 Dec 2026. All prices were checked on the web today unless marked **[UNVERIFIED]**. FX assumption: **US$1 = ₹88** (not verified today; adjust). GST is 18% on SaaS in India.

---

## 0. Ten things to act on

1. **Scalio is cheaper than you thought.** Its own page today lists **Starter ₹999/mo and Professional ₹1,999/mo**. Your figures of ₹1,179 and ₹2,359 are those prices **plus 18% GST** (999 × 1.18 = 1,179; 1,999 × 1.18 = 2,359). Both plans include 30 posts/month. Starter adds 10 stories and 200 credits; Professional adds 25 stories and 500 credits. The US price is $29.99 / $49.99. Decide now whether your ₹2,500 includes GST.
2. **Scalio's user counts don't agree with each other.** Peerlist says "100,000+", a Cutshort listing quoting their site says "300K+ businesses / 1M ads", and you saw "600,000+". The homepage today shows no number. Google Play shows **500K+ downloads and about 11.4K reviews**. These are almost certainly sign-ups or downloads, not paying businesses. Their reviews are split: people like the speed, but there are complaints like "paid ₹999, video quality is pathetic", videos that ignore the prompt, and garments changed (sleeveless turned into full sleeves).
3. **Text generation is almost free now.** Claude **Haiku 5.5 costs $0.10 input / $0.50 output per million tokens** ($0.05/$0.25 with batch), and Sonnet 5.5 costs $2/$10. A full month of captions, plans and claim reviews for one brand comes to about **$1–2 (₹90–180)**.
4. **Your Claude subscription should not run a multi-client business.** From 15 Jun 2026, Agent SDK, `claude -p` and GitHub Actions usage on Pro/Max comes from a separate monthly credit pool (reportedly $20 on Pro, $100 on Max 5x). Anthropic describes that pool as sized for *individual* automation and points shared production automation to an API key. Consumer OAuth tokens are restricted to Claude apps and Claude Code. Move production agents to an API key; at about ₹150 per brand per month it is cheap.
5. **Nano Banana has no free tier on the Gemini API.** Google's pricing page marks every image model "free tier: not available". The cheapest option is **Nano Banana 2 Lite at $0.0336 per 1K image, or $0.0168 with batch**. Gemini 2.5 Flash Image is deprecated and shuts down **15 Mar 2027**. Images are free only through Flow or the Gemini app.
6. **Flow change in 3 days.** **Veo 3.1 Fast and Quality retire in Flow on 5 Dec 2026**; Google points to Veo 3.1 Lite or Omni Flash 1.2. Free Flow accounts get **50 credits/day**, and Pro (₹1,950/mo) adds 1,000 Flow credits/month. Veo 3.1 Lite costs 10 credits per clip. Driving Flow from a Mac with browser automation is fine for your own brand but is consumer-product use. **[UNVERIFIED]** whether Google's terms allow automated, resold output, so don't build a 100-client business on it.
7. **AI video is the only real cost.** On the paid API, Veo 3.1 Fast is about $0.10/s at 720p and Gemini Omni 1.2 Flash is about $0.07/s. Four AI reels a month (about 128 s of footage including retries) costs about **₹800**. Everything else costs less than **₹300** per brand.
8. **Hosting terms matter.** **Vercel Hobby is non-commercial only** and limits cron jobs to once a day. Supabase Free pauses after 1 week without activity and gives 500 MB of database and 1 GB of file storage. For paying clients you need Vercel Pro and Supabase Pro ($25), or you move the API to Cloudflare. Run schedules with **Supabase pg_cron**, not Vercel cron.
9. **Instagram posting and insights are free, but you need App Review to scale.** The current Meta docs allow **100 API posts per 24 h per account** (a carousel counts as 1), plus a 400-container limit. To serve accounts you don't own you need **Advanced Access, which requires App Review and Business Verification as a Tech Provider**. Start that now. Three accounts can run in Standard Access if each owner has a role on the app.
10. **Positioning: don't fight Scalio on price.** Their buyer is a single shop owner with a phone. Yours is an Indian **manufacturer or B2B brand with dealers, masons, contractors and technical claims**. That buyer needs Hinglish trend formats, recurring characters and series, claim-checked copy and a human approval step, none of which Scalio's template engine provides.

---

## 1. How Scalio sells at ₹999–1,999 (₹1,179–2,359 with GST)

### What is verified
- Price: ₹999 / ₹1,999 per month excluding tax. Both plans have 30 posts; Starter has 10 stories and 200 credits, Professional has 25 stories and 500 credits, 5 users, a website, AI replies and Google Business Profile tools. Content in "10+ languages", Reels with AI actors, "photoshoots" from phone photos, ads for IG, FB and Google, and review replies. (scalio.app, fetched today)
- Company: founded 2025, 0–20 staff, listed as "profitable" on Cutshort. iOS, Android and web apps. Play Store: 500K+ downloads, about 11.4K reviews. "Maya" appears only in the Play listing ("previews your video before you create it").
- The homepage names no AI models.

### Likely stack (inferred, not verified)
| Job | Likely component | Their cost per unit |
|---|---|---|
| Captions, plans, replies | Cheap LLM (Gemini Flash-Lite, GPT-mini class, Haiku class) | Less than ₹0.05 per caption |
| "Photoshoots" and product images | Gemini Flash Image / Nano Banana 2 Lite, or Flux via a reseller, batched | ₹1.5–3 per image |
| Post Maker | Fixed template library (brand colours and logo poured into layouts), server-side rendering | About ₹0 |
| Reel Maker | Stock and template motion plus TTS; "AI actor" reels via Veo, Kling or Seedance-class APIs or a HeyGen-style avatar vendor | ₹5–15 per second of AI video |
| "Learn your style from last 12 posts" | Instagram API `/me/media` captions and images fed to a vision LLM once, producing a style summary | Less than ₹2 per brand, once |
| Posting | Meta official API (free) | ₹0 |
| Review | None or minimal; the user taps "approve" in the app | ₹0 |

### Unit economics, Starter at ₹999 (estimate)
- **Revenue after app-store cut:** Google Play and Apple subscription fees are typically 15% in year one **[UNVERIFIED for 2026 India rates]**. That leaves ₹999 → about ₹850 net. Web checkout avoids the fee.
- **COGS if a user spends everything:** 30 posts × ₹2 image ≈ ₹60. Captions ≈ ₹5. 200 credits, assuming a reel uses 20–40 credits, buys about 5–10 short reels. At 8–10 s of AI video each at about ₹7/s, that is ₹300–700. So **₹350–800 COGS for a heavy user**.
- **Breakage carries the margin.** Most SMB subscribers don't use all their credits. The credit system caps the one expensive item (video) and leaves the cheap items (posts, captions) "unlimited-feeling". That is the business model.
- Batch APIs give a 50% discount (Gemini and Claude both offer it), and a 30-post calendar can be generated overnight in one batch.

### Weaknesses (be critical)
1. **Generic copy.** Their reel ideas were generic English, which fits a one-time style summary with no strategy layer, no trend input and no per-brand performance loop.
2. **"10+ languages" means translation, not native Hinglish.** Romanised Hinglish with Indian trade slang ("mistri bhai", "tile popping", "thekedaar") is not what translation models produce by default.
3. **Templates repeat.** 600K "businesses" sharing one template library produces look-alike feeds.
4. **No claim checking.** For a tile-adhesive brand, a wrong IS-code grade, coverage figure or "waterproof" claim is a legal and dealer-trust risk. Scalio's flow has no claim register and no reviewer.
5. **Quality complaints about video.** Reviews mention prompt-ignoring video and altered products, which is the worst failure for a manufacturer, whose product *must* look exactly right.
6. **No dealer or mason funnel.** Scalio is built for a shop owner selling to consumers, not for B2B2C brands whose content has to move dealers, applicators and architects.
7. **Inflated, shifting claims** (100K, 300K, 600K) and no named models. Treat their marketing as a funnel, not as proof of quality.

---

## 2. Free and near-free building blocks, by job

Legend: ✅ verified today · ⚠️ sources conflict · ❓ unverified

### 2.1 Text LLMs
| Option | Free limit | Paid price (per 1M tokens) | Hinglish fit | Commercial / ToS |
|---|---|---|---|---|
| **Claude Haiku 5.5** ✅ | No free API tier ($5 minimum top-up) | $0.10 in / $0.50 out (prompts up to 100K); batch $0.05/$0.25; cache read $0.01 | Good; best tone control | Commercial OK on API |
| **Claude Sonnet 5.5** ✅ | — | $2 / $10; batch $1/$5; cache read $0.10 | Very good; use for planner and reviewer | OK |
| Claude Opus 5.5 ✅ | — | $4 / $20 | Best; use for monthly strategy only | OK |
| Claude subscription (Pro $20 / Max $100) ✅ | Agent SDK/GitHub Actions credit pool, reportedly $20 on Pro and $100 on Max 5x | — | — | ⚠️ "Individual" automation only; shared production should use an API key |
| **Gemini Flash-Lite (2.5 / 3.1 / 3.5)** ✅ price, ⚠️ limits | Free tier exists; RPD not published in public docs (check AI Studio) | 2.5 Flash-Lite $0.10/$0.40; 3.1 Flash-Lite $0.25/$1.50 | OK; decent Hindi | Free tier: Google **may use your prompts and outputs to train and humans may review them**. Don't send client data. Paid tier: no training. |
| Gemini 3.x Flash ✅ | Free tier yes | $0.50–0.75 / $3–3.75 (3.6/3.8 Flash doubles in 2027) | Good | Same as above |
| Groq (Llama, gpt-oss) ⚠️ | Per-model; commonly cited 14,400 RPD for small models, about 1,000 RPD and 200K TPD for gpt-oss-120b | Cheap paid tier | Weak Hinglish voice | OK; good for classification and tagging, not copy |
| OpenRouter `:free` models ✅ | **50 req/day, or 1,000/day after a lifetime $10 credit purchase**, 20 RPM | Pass-through | Varies | Free providers often log prompts. Use for non-client data only. |
| Sarvam LLM | ❓ | ❓ | Strongest Indic-native | Indian company; worth testing for Hindi-script copy |

**Recommendation:** Use Haiku 5.5 for drafts, Sonnet 5.5 as reviewer and claim checker, and Opus 5.5 once a month for strategy. All of it goes through the **API with prompt caching** on the brand-brain file. Use the Gemini free tier only for internal, non-client experiments.

### 2.2 Images
| Option | Free | Paid | Fit | ToS notes |
|---|---|---|---|---|
| **Google Flow / Gemini app (Nano Banana)** ✅ | Images at 0 credits in Flow; free accounts get 50 Flow credits/day | Pro ₹1,950/mo (+1,000 Flow credits) | Excellent product edits | Consumer product. ❓ Automation and resale. OK for GoMax; risky as the scale backbone. |
| **Gemini API Nano Banana 2 Lite** ✅ | **No free tier** | $0.0336 per 1K image; **$0.0168 batch** | Very good | Commercial OK (paid tier, no training) |
| Nano Banana 2 (3.1 Flash Image) ✅ | No | $0.067 per 1K, $0.101 per 2K | Better text rendering | OK |
| Nano Banana Pro ✅ | No | $0.134 per 1K/2K | Hero shots only | OK |
| Nano Banana (2.5 Flash Image) ✅ | No | $0.039; batch $0.0195 | — | **Deprecated, shutdown 15 Mar 2027** |
| Pollinations.ai ❓ | "Free", now moving to API keys; about 1 request per 15 s anonymous (third-party report) | — | Flux-level | ❓ Commercial terms unclear. Hobby use only. |
| Flux schnell (self-hosted) | Free on own GPU (Apache 2.0) | — | OK | Commercial OK. Your Mac is slow for this. |
| **HTML/CSS + headless Chrome templates (what you have)** | Free | — | Best for text-heavy posts, specs and carousels, with exact brand fonts and Hindi text | No issues |
| Canva Connect API autofill ⚠️ | Needs a Canva plan; docs conflict between Enterprise-only and Pro/Teams allowed | Canva Pro or Teams | Good for client-editable templates | Check the changelog. Not needed if Chrome templates work. |
| Figma (connector) | Free tier | — | Design-system and template authoring, not mass rendering | — |

**Rule:** Generate AI images only for the photographic layer (product in scene, character). Put all text, prices, logos and Hindi lettering on top with your **code templates**. That is cheaper, the text is always correct, and the brand look stays consistent.

### 2.3 Video
| Option | Free | Paid | Notes |
|---|---|---|---|
| **Flow (Veo 3.1 Lite / Omni Flash 1.2)** ✅ | 50 credits/day free ≈ 5 Lite clips/day; Pro 1,000 credits/mo ≈ 100 Lite clips | ₹1,950/mo Pro ≈ **₹2.4/s** of 8-s clips | **Veo 3.1 Fast/Quality retire 5 Dec 2026.** Retest prompts on Lite and Omni. |
| Veo 3.1 Fast via Gemini API ⚠️ | No | ~$0.10/s 720p with audio, $0.12 1080p (silent ~$0.08) | Preview IDs; capacity can change |
| Gemini Omni 1.2 Flash ✅ | — | ~$0.07/s 720p | Listed on Google's pricing page |
| Kling ⚠️ | ~66 credits/day free (may be outdated) | API ~$0.084–0.17/s by model | Good motion; check commercial terms per plan |
| Runway / Higgsfield (via claude.ai) | Plan credits | Subscription | Keep for hero pieces only |
| **ffmpeg / Remotion templates (have)** | Free | Remotion needs a company licence above a small team size ❓ | Make 60–70% of reels this way: product photos, kinetic Hinglish text, stock B-roll, TTS or VO |
| **Pexels API** ✅ | 200 req/hr, 20K/mo (raise free on request) | Free | Must link to Pexels; no rate-limit evasion |
| **Pixabay API** ✅ | Free (~100/min ❓) | Free | Cache 24 h; credit the source; **no commercial use of clips showing trademarks or brands**; people in clips may lack releases |

### 2.4 Voice (TTS)
| Option | Free | Paid | Hinglish fit | Commercial |
|---|---|---|---|---|
| **Gemini Flash-Lite TTS / Flash TTS** ✅ | Free tier (data-use caveat) | ~$0.0015 per 10 s (Flash-Lite TTS); ~$0.00225 per 10 s (Flash TTS) | Good Hindi and Hinglish, multi-speaker | Paid tier OK |
| **Sarvam Bulbul v3** ✅ | ₹100 free credits (docs; pricing page says ₹1,000 ⚠️) | **₹30 per 10K characters** (v2 ₹15) | Best Indic-native voices, 10+ Indian languages | Indian vendor, OK |
| ElevenLabs ✅⚠️ | 10K credits/mo, **no commercial rights, attribution required** | Starter ~$6/mo (commercial rights while subscribed) | Very good; voice cloning | Free tier **not usable** for clients |
| Kokoro-82M (local) ✅ | Free, Apache 2.0 | — | English-first; Hindi voice reported ❓; community Hindi fine-tune "goonj" | espeak-ng dependency is GPL (fine for internal use; check if you redistribute) |

**Recommendation:** Use Sarvam Bulbul v3 for Hindi-script and regional voiceovers, Gemini TTS for Hinglish and multi-character dialogue, and one ElevenLabs paid seat for a signature brand-character voice.

### 2.5 Transcription
- **whisper.cpp local** (have): free; fine for Hindi and English. Hinglish code-switching is okay with large-v3.
- Gemini Flash-Lite audio input: $0.30–0.50 per 1M audio tokens. Cheap, and it can return timestamped captions directly.
- Sarvam STT (Saarika): **₹30 per audio hour** ✅. Best for Indic languages.

### 2.6 Posting and scheduling
- **Instagram API with Instagram Login**: free. **100 published posts per 24 h** (current Meta page; an older page says 50) ⚠️; carousel = 1 post; 400 containers per 24 h; containers expire after 24 h. Check usage with `GET /<IG_ID>/content_publishing_limit`. Stories and Reels use the same container flow.
- **Scaling gate:** serving accounts you don't own needs **Advanced Access, which means App Review plus Business Verification (Tech Provider)**. You need at least one successful API call before requesting it. Request only the permissions you use (`instagram_business_basic`, `instagram_business_content_publish`, plus `_manage_comments` and `_manage_messages` if you add replies).

### 2.7 Analytics
- **Instagram Insights API** (with Instagram Login): free. Media insights include **views (Total Views added Apr 2026), reach, saves, shares**, likes and comments. Some metrics are "in development" or available only with Facebook Login ⚠️. **Impressions appear deprecated** according to third-party sources ⚠️; use `views` and `reach`. **Windsor and other paid connectors are not needed.**
- Nightly job: pull insights for posts from the last 30 days into Supabase, then compute a per-brand "what worked" table (hook type, format, character, time) that feeds the planner.

### 2.8 Storage
- **Supabase Free:** 500 MB database, **1 GB file storage**, 5 GB egress, 2 active projects, **pauses after 1 week inactive**. Pro is **$25/mo per org** (8 GB disk, 250 GB bandwidth, no pausing).
- **Cloudflare R2:** **10 GB-month free, zero egress** ✅; about 1M Class A / 10M Class B operations free ⚠️. Paid storage about $0.015/GB-month ❓.
- **Plan:** keep the database in Supabase and put rendered media in R2. Delete renders 60–90 days after posting; Instagram hosts the final copy. One brand produces about 0.3 GB/month of renders, so 10 GB free covers about 30 brand-months.

### 2.9 Jobs, queues, cron
| Option | Free | Notes |
|---|---|---|
| **Supabase pg_cron + Edge Functions** | Included | Best scheduler: "publish due posts every 5 min" |
| GitHub Actions | Private repos: 2,000 min/mo (docs) ⚠️ or a $12 pool (blog); **self-hosted runner on your Mac is free** (the planned $0.002/min charge is postponed) | Run ffmpeg and Chrome renders on the Mac runner |
| Vercel cron | **Hobby: once per day only; Hobby is non-commercial** | Use Pro ($20/seat ❓) or avoid Vercel for cron |
| Inngest | 50K step-executions/mo, 5 concurrent steps | Good durable workflows; paid from ~$75 |
| Trigger.dev | $5 monthly usage credit, 20 concurrent runs ⚠️ | Paid from $10 |

### 2.10 WhatsApp (approvals and client chat)
- Meta charges per message (since Jul 2025). India: **marketing ≈ ₹0.86**, **utility ≈ ₹0.115** ⚠️. Service replies inside the 24-h window have been free; several vendors report **1,000 free service messages/month, then ₹0.115–0.145 from Oct 2026** ⚠️.
- Approval flow cost: one daily digest (utility template) per brand ≈ 30 × ₹0.115 = **₹3.5/month**. Edits and replies inside the window are free or near-free. Direct Cloud API means no BSP markup. BSPs (AiSensy, etc.) add a platform fee.

---

## 3. Target cost per business per month

### Assumptions (one business, one month)
- 30 feed posts: **12 reels + 10 single images + 8 carousels (5 slides)**, plus **30 stories**
- Reels: **8 code-made** (ffmpeg/Remotion, product photos, stock, TTS) and **4 AI-video** (2 × 8-s AI clips each, 2× retries, so 128 s generated)
- AI images: 10 singles + 8 carousel covers + 10 story backgrounds + 2× retries ≈ **56 images**. Everything else is code templates.
- LLM: ~60 items × (8K cached brand-brain input + 1.5K output) on Haiku; Sonnet reviewer over each item (4K in, 0.5K out); one Opus monthly plan (60K in, 15K out); insights analysis.
- Human review: **1 min per item (60 min/brand/month)** at ₹300/hr. This is the real cost; include it.

### Variable cost per business (₹, at ₹88/$)
| Item | Lean (Flow + free tiers, 3 brands) | Scalable (paid APIs, 100 brands) |
|---|---|---|
| Text: Haiku drafts | ₹8 | ₹8 |
| Text: Sonnet reviewer | ₹45 | ₹45 (₹25 with batch) |
| Text: Opus monthly strategy | ₹50 | ₹50 |
| AI images (56) | ₹0 (Flow) | ₹83 (NB2 Lite batch $0.0168) to ₹166 standard |
| AI video (128 s) | ₹0–300 (Flow free/Pro share) | ₹790 (Omni Flash $0.07/s) to ₹1,130 (Veo Fast $0.10/s) |
| TTS (12 reels × 30 s, ~6K chars) | ₹0–18 | ₹18 (Sarvam) or ₹5 (Gemini TTS) |
| Transcription | ₹0 (whisper.cpp) | ₹0 |
| Storage (0.3 GB R2) | ₹0 | ₹0–1 |
| WhatsApp approvals | ₹4 | ₹4 |
| Instagram API + insights | ₹0 | ₹0 |
| **Machine subtotal** | **≈ ₹110–420** | **≈ ₹1,000–1,450** |
| Human review (60 min) | ₹300 | ₹300 (falls to ~₹150 as auto-approve rates rise) |
| **Variable total** | **≈ ₹410–720** | **≈ ₹1,150–1,750** |

### Fixed platform costs (shared)
| Item | 3 brands | 100 brands |
|---|---|---|
| Supabase Pro | $25 | $25 + compute upgrade ≈ $60 |
| Vercel Pro (or $0 on Cloudflare Pages/Workers ❓) | $20 | $20 |
| Claude API (covered in variable) | — | — |
| Google AI Pro (Flow credits) | ₹1,950 | drop (move to API) or keep for R&D |
| ElevenLabs Starter (character voice) | $6 | Creator tier ≈ $22 ❓ |
| Domain, misc | ₹200 | ₹500 |
| **Monthly fixed** | **≈ ₹6,200** | **≈ ₹9,500** |
| **Fixed per brand** | **≈ ₹2,070** | **≈ ₹95** |

### Result
| Scale | Cost per brand/month | At a ₹2,499 (ex-GST) price |
|---|---|---|
| **3 brands** | ₹410–720 variable + ₹2,070 fixed ≈ **₹2,500–2,800** | About break-even. Fine for a pilot. You can cut fixed cost to ≈ ₹700/brand by staying on Supabase Free (daily cron keeps it from pausing) and Cloudflare for the API until revenue starts. |
| **100 brands** | ₹1,150–1,750 + ₹95 ≈ **₹1,250–1,850** | **25–50% gross margin.** Margin grows if AI video drops to 2 reels/month or Flow-class pricing becomes available on the API. |

**Pricing levers:**
- **Sell AI video as the metered item**, the way Scalio's credits do. For example: the base plan includes 2 AI reels and 10 code-made reels, and extra AI reels cost ₹199 each. With that, cost at 100 brands falls to about **₹850–1,100**, and **₹2,499 gives about 55–65% margin**.
- Quote ex-GST: ₹2,499 + GST = ₹2,949. Or price ₹2,118 + GST = ₹2,499 all-in to sit near Scalio Professional's ₹2,359 all-in.
- Keep the human approval step; it is the reason clients would pay more than for Scalio. Cut its cost with auto-approve for low-risk items (stories, reposts) once a brand has more than 90% approval with no edits.

---

## 4. Brand brain: learning each brand's language reliably

Keep it simple: at 30–60 items per brand per month, **a well-structured brand file plus prompt caching works better than a vector database**. Add embeddings only for retrieval across hundreds of approved captions.

### 4.1 Onboarding (about 30 min of client time, one-time)
1. **Website crawl:** product pages, spec sheets, certifications, and the about page, turned into a structured product and claims draft.
2. **Instagram pull** (Instagram Login API, `/me/media`): last **30** posts with caption, media URL, type, timestamp, likes, comments, and insights (views, reach, saves, shares). Pull 30 rather than Scalio's 12, so you can see what *performed* and not just the brand's style.
3. **Photo upload:** up to 30 product, factory, team and site photos, auto-tagged (product, SKU, scene) by a vision model.
4. **10-minute voice-note interview (WhatsApp)** in Hindi or Hinglish. Transcribe with whisper.cpp to get how the owner actually talks about the product. This is the best source of authentic Hinglish.
5. **Competitor handles (3):** pulled from public pages for context only.

### 4.2 Written profile (one file per brand, versioned in Supabase, about 6–10K tokens)
- **Voice:** language mix ratio (for example 60% Hindi / 40% English, Roman script), formality, slang allowed and banned, emoji policy, 10 "sounds like us" and 10 "never say" examples.
- **Audiences:** dealers, masons and contractors, homeowners, architects. Pain points and words for each.
- **Claims register (most important):** each approved claim with its source (test report, IS code, certificate, date) and allowed wording. Plus **banned claims** (for example "100% waterproof" or "lifetime guarantee" unless documented) and required disclaimers.
- **Visual rules:** colours, fonts, logo placement, product must-not-change rules (pack colour, label).
- **Series and characters:** recurring formats (for example "Mistri Raju ke tips", "Tile kyun ukhda?"), each with its own rules.
- The client approves this file once. It is the contract.

### 4.3 Approved-caption memory
- Store every approved item: final caption, the draft it came from, the edit diff, format, and performance 7 days later.
- **Retrieval:** up to about 200 items per brand, paste the 15 best-performing and most recent approved captions into the cached prompt (no embeddings). Beyond that, use **pgvector in Supabase**. Embedding options:
  - **Gemini Embedding 001/2:** free tier "free of charge" ✅ ($0.15–0.20 per 1M paid; paid tier avoids training on your data)
  - **Local bge-m3 or multilingual-e5** (free, handles Hindi and Roman-script mixed text reasonably) ❓ quality on Hinglish; test with 50 pairs
  - Cost is trivial either way: 3,000 captions/month for 100 brands is less than 1M tokens.

### 4.4 Feedback loop
- Every edit is a lesson. A nightly Haiku job diffs draft and final, extracts rules ("client always replaces 'adhesive' with 'chemical'", "never uses 'sir'"), and proposes changes to the profile. **A human approves profile changes**; they never apply silently.
- Rejections are logged with a reason code (off-brand, wrong claim, boring, wrong product look).
- Insights loop: the planner weights hooks, formats and characters by saves+shares per reach for *this* brand.

### 4.5 Reviewer step (before anything reaches a human)
1. **Claim check (Sonnet):** extract every factual statement from the caption, on-screen text and voiceover script. Match each one to the claims register. Unmatched claims get **flagged and blocked**, not rewritten silently.
2. **Brand check:** banned words, language mix, CTA, hashtags limit.
3. **Visual check (vision model):** logo present, product pack matches the reference photo, no garbled Hindi text, no altered product. This fixes Scalio's "full sleeves" failure.
4. **Platform check:** caption length, aspect ratio, duration, music licence. Use original audio or TTS; avoid copyrighted tracks via the API.
5. The output is a score plus reasons shown on the approval card. The human sees only the flags.

---

## 5. Niche and positioning vs Scalio

### Option A: "Dealer-and-mistri marketing for Indian manufacturers"
Building materials, hardware, paints, pipes, electricals, agri-inputs: brands that sell *through* dealers and applicators. Content: trend-led Hinglish reels, recurring characters (a mason, a dealer, a skeptical homeowner), "galti vs sahi" demos, dealer-shareable WhatsApp versions, claim-checked technical copy.
> **Pitch:** "Your brand's own Hinglish reel series that dealers forward and mistris trust, with every technical claim checked before it goes live."

### Option B: Managed AI marketing team with human approval ("done-for-you, not do-it-yourself")
Scalio is a DIY app. You are a monthly plan, strategy, production and approval on WhatsApp, with a named human editor. Clients only tap ✅ or ✏️.
> **Pitch:** "Not another app to learn: an AI marketing team that plans, makes and posts your month, and nothing goes out without your ✅ on WhatsApp."

### Option C: Virality-first series engine ("characters, not templates")
Weekly trend scan (Reels audio and format trends in India), turned into brand-safe adaptations with consistent characters (Flow character tools), story arcs and episodic hooks, measured against saves and shares.
> **Pitch:** "Scalio gives you posts. We give you a show: recurring Hinglish characters riding this week's trends, built to be saved and shared."

**Recommended combination:** sell **A** as the market, deliver it with **B** as the model, and use **C** as the creative engine. Price at ₹2,499–4,999 for manufacturers, who have bigger budgets than shop owners. Do not compete for the ₹999 shop owner.

---

## 6. Immediate actions (this month, 3 accounts)
1. **Before 5 Dec:** re-test GoMax prompts on Veo 3.1 Lite and Omni Flash 1.2 in Flow; Fast and Quality are retiring.
2. Move the production agent calls from the subscription OAuth token to an **Anthropic API key** (Haiku 5.5 drafts, Sonnet 5.5 reviewer). Expected spend is about $5/month for 3 brands.
3. Add accounts 2 and 3 as app roles (Standard Access) now. Start **Business Verification and App Review** for Advanced Access in parallel.
4. Move the scheduler to **Supabase pg_cron** and media to **R2**. Keep Vercel for the dashboard only, and upgrade to Pro when the first client pays (Hobby is non-commercial).
5. Build the **claims register plus reviewer** first. It is the feature that most clearly separates you from Scalio and protects the business.

---

## Sources
- Scalio: https://scalio.app · https://play.google.com/store/apps/details?id=com.scalioai.app · https://apps.apple.com/in/app/id6752993248 · https://cutshort.io/company/jobs-at-scalio-03-ZONJJ4fq · https://peerlist.io/scalio/project/scalio--your-businesss-ai-marketing-partner · https://www.capterra.in/software/1105263/Scalio
- Claude pricing: https://platform.claude.com/docs/en/about-claude/pricing · Agent SDK with plans: https://support.claude.com/en/articles/15036540-use-the-agent-sdk-with-your-claude-plan · https://code.claude.com/docs/en/legal-and-compliance
- Gemini pricing: https://aistudio.google.com/docs/pricing · rate limits: https://ai.google.dev/gemini-api/docs/rate-limits · terms: https://ai.google.dev/terms
- Veo API price: https://wavespeed.ai/blog/cost-and-billing/google-veo-3-pricing/ · https://openrouter.ai/google/veo-3.1-fast
- Flow credits: https://support.google.com/flow/answer/16526234 · India plans: https://gemini.google/in/subscriptions/
- Groq: https://console.groq.com/docs/rate-limits · OpenRouter: https://openrouter.ai/docs/faq · https://openrouter.ai/docs/api/reference/limits.md
- Sarvam: https://sarvam.ai/api-pricing · https://docs.sarvam.ai/api/pricing
- ElevenLabs: https://www.elevenlabs.io/pricing · Kokoro: https://huggingface.co/hexgrad/Kokoro-82M
- Kling: https://eesel.ai/blog/kling-ai-pricing · Pollinations: https://github.com/pollinations/pollinations/blob/master/APIDOCS.md
- Pexels: https://www.pexels.com/api/documentation/ · Pixabay: https://pixabay.com/api/docs/ · https://pixabay.com/service/terms/
- Canva autofill: https://www.canva.dev/docs/connect/autofill-guide/ · https://canva.dev/docs/connect/changelog/
- Instagram publishing: https://developers.facebook.com/docs/instagram-platform/content-publishing/ · limit endpoint: https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit · App Review: https://developers.facebook.com/docs/instagram-platform/app-review · Insights: https://developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights/ · https://developers.facebook.com/blog/post/2026/04/22/instagram-api-updates-for-partnerships-metrics-collaboration-and-engagement/
- Supabase: https://supabase.com/pricing · Cloudflare R2: https://developers.cloudflare.com/r2/pricing · Vercel: https://vercel.com/docs/plans/hobby · https://vercel.com/docs/cron-jobs/usage-and-pricing
- GitHub Actions: https://docs.github.com/en/billing/concepts/product-billing/github-actions · https://resources.github.com/actions/2026-pricing-changes-for-github-actions/
- Inngest / Trigger.dev: https://trigger.dev/pricing · https://www.activepieces.com/blog/inngest-pricing-2026-plans-limits-and-overage-costs
- WhatsApp: https://developers.facebook.com/docs/whatsapp/pricing · https://myoperator.com/blog/whatsapp-business-api-pricing-india-2026
