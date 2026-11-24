# GoMax Creative Lab: self-evolving design system (v1, 19 Nov 2026)

Every post must look fresh. The agents never repeat a look on back-to-back posts, keep testing new fonts, colours and layouts, and keep what performs. Sharad shouldn't have to teach design each time.

## 1. What never changes (brand anchors)
- The GoMax logo (coral for dark backgrounds, navy for light) and the handle @_gomax_industries
- The brand family: navy #1B3352 + coral #E7947B. Each look can add **one** accent colour.
- End card or sign-off: "GoMax — The Adhesive Makers"
- Real bag photos for products, never altered: no filters on bags showing Tiku ji, pan/zoom only. Never AI content of Tiku ji.
- Facts only from the brand guide

Everything else changes.

## 2. Look library v1 (rendered 19 Nov; see lookbook)
| ID | Look | Fonts | Colours / texture | Best for |
|---|---|---|---|---|
| L1 | **Blueprint / tech sheet** | Space Grotesk + Space Mono | navy blueprint grid, white line drawings | specs, product codes, "how it works" |
| L2 | **Editorial magazine** | Fraunces / Instrument Serif + Familjen Grotesk | cream paper, navy block | premium explainers, homeowners, architects |
| L3 | **Desi truck art** | Yatra One / Rozha One (Devanagari) + Baloo 2 | navy, coral, mustard, teal; dashed borders, diamonds | Hindi/Haryanvi/Punjabi hooks, mass appeal, masons |
| L4 | **Brutalist bold** | Dela Gothic One + Archivo Black | coral field, black blocks, stickers | myth-busting, strong opinions |
| L5 | **Glass gradient** | Anton + Inter Display | navy radial gradient, tile grid, glow | product reels, launches |
| L6 | **Newspaper "The Mistri Times"** | Playfair Display + Young Serif + Lora + Space Mono | newsprint grain, red BREAKING tag | Galti Pakdo, news-style reveals, topical posts |
| L7 | **Swiss minimal** | Familjen Grotesk | white, one coral dot, big numbers | data, comparisons, dealer posts |
| L8 | **Site notes / mistri diary** | Permanent Marker + Caveat | cement texture, tape, marker strokes | tips, checklists, mason collabs |
| L9 | **Retro Bollywood poster** | Big Shoulders Display + Teko | mustard halftone, offset shadow | series launches, Tau Ki Thapki, fun posts |
| L10 | **Photo-led hero** | any display font | full-bleed photo (Unsplash / AI / GoMax site) + dark gradient | emotion, homes, real sites |

**30 font families are installed** (incl. Hindi Devanagari: Rozha One, Yatra One, Tiro Devanagari Hindi, Eczar, Mukta, Baloo 2, Khand). They're in /home/claude/fontlib, reinstalled with `npm i @fontsource/<name>` in a fresh session.

## 3. Rotation rules
1. No look repeats on two posts in a row; at most 2 uses per week.
2. Every post logs **Look ID + fonts + accent colour + layout + motion** in the post log, next to its numbers.
3. **Every week: invent one new look** (L11, L12…), inspired by current design references (Pinterest, Behance, Canva templates, Indian brand campaigns, the Viral Scout notes). Add it to this table.
4. **Every 2 weeks: keep the top 3 looks by saves + shares per reach, and retire the bottom 2** (move them to "archive").
5. Match the look to the content: Hindi hooks → L3 or L9; technical → L1 or L7; news-style → L6.

## 4. Photos and imagery
- **Unsplash and Pexels** (free for commercial use; credit when possible): blocked from Claude's workspace until Sharad allows the domains (see section 7).
- **AI images:** Runway (free plan: images only). Needs its file domain allowed so Claude can use them in designs.
- **Canva:** connected. Use it for some posts so the team can edit them in Canva. Canva has its own stock photos.
- **GoMax's own photos and videos** (Drive): always preferred for reach (original content ranks higher).
- Photos can be colour-graded, cropped and duotoned to the look. Never alter Tiku ji or the bag artwork.

## 5. Motion and animated carousels
- Instagram and Facebook carousels can **mix image and video slides** (up to 20 slides, each video up to 60 sec). So: **animated carousels** = some slides as short MP4 loops (3–6 sec, 1080x1350), e.g. the cover animating in, a code popping up, a bag sliding in.
- Reels: motion graphics (text reveals, bag sweeps, stamps, counters), real footage, AI clips (once Higgsfield or another video tool is connected).
- Vary the motion style too: snappy cuts, smooth glides, typewriter text, kinetic type, stop-motion.

## 6. Resolution and export (no more blur)
| Format | Export spec |
|---|---|
| Carousel / post images | Designed at 1080x1350, **rendered at 2x = 2160x2700 PNG**, delivered as high-quality JPEG (q 95) |
| Animated carousel slides | 1080x1350 MP4, H.264, CRF 16, 30 fps, 3–6 sec loops |
| Reels | 1080x1920, H.264 high profile, CRF 16, 30 fps, AAC audio |
| Reel cover | 1080x1920 PNG at 2x |

**Posting tip:** in Instagram, go to Settings → Data usage and media quality → turn on **"Upload at highest quality"**. Without it, Instagram compresses uploads and they look blurry.

## 7. Domains Sharad needs to allow (Settings → Capabilities → allowed domains)
These unlock photos and AI images inside Claude's workspace: `images.unsplash.com`, `api.unsplash.com`, `images.pexels.com`, `dnznrvs05pmza.cloudfront.net` (Runway output files), plus the Higgsfield and Canva download domains once connected (Claude will name them on first use).

## 8. How the agent teaches itself (the learning loop)
- **Daily post agent:** picks the look by the rotation rules, renders, and logs it.
- **Viral Scout (Saturday):** also studies design trends (what looks are getting saves and shares in India this week) and proposes 1 new look.
- **Weekly planner (Sunday):** ranks looks by performance, keeps or retires them, and assigns looks to next week's posts.
- This file is the memory. Update it every week, with the date.
