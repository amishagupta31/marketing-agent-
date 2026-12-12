# YouTube (Sharad, 12 Dec 2026)

Channel: https://www.youtube.com/@gomaxindustries. We post the **same videos** as Instagram, as YouTube Shorts. Instagram and YouTube are two platforms in one Control Room (switch at the top left: Instagram | YouTube). Research behind this: YouTube Help pages on tags, hashtags, AI disclosure, Shorts music and made-for-kids, plus vidIQ and Ahrefs (links at the bottom).

## What every video gets (in `posts/<id>.youtube`)
| Field | Rule |
|---|---|
| `title` | ≤100 chars, main keyword in the first 40. Formula: `<Hinglish problem/keyword> \| <English keyword>`, e.g. "Tile ab bhi cement se? \| Tile Adhesive". No hashtags in the title. |
| `description` | Line 1: the hook + one CTA ("Comment karo …"). Line 2: a one-line Devanagari Hindi summary. Then the body (product name + only claims from the brand guide). Then helpline +91-92158-44410, www.gomaxindustries.com, Instagram @_gomax_industries, "GoMax — The Adhesive Makers". Last line: 3–5 hashtags, ending with #Shorts. |
| `tags` | Made with **RapidTags** (rapidtags.io/generator?q=<keyword>). Keep the relevant tags, delete other brands (Roff, Mapei, Spectralock…), creator names and junk. Add GoMax, GoMax Industries, the product name (Pure Set P40, Purepoxy…). Order: main keyword → product → brand → Hindi variants. Total 200–420 characters (hard cap 500). Saved runs: `docs/youtube/rapidtags-*.json`. Free plan = 5 runs a day, so reuse saved sets for similar videos. |
| `pinned` | Same CTA as the description, plus the WhatsApp number. Post it as the first comment and pin it. |
| `playlist` | One of: Tile Adhesive kaise lagaye · Epoxy Grout / Tile Joint · Mistri Meets & Tips · Tiku ji ka Gyaan · Mistri Masti · Tile & Stone Cleaning · GoMax Factory & Quality. |
| `category` | Howto & Style. |
| `aiLabel` | true when the video has realistic AI-made people or scenes. Studio → "Altered or synthetic content" = Yes. Not needed for AI scripts/captions only. |
| `thumb`, `thumbWide` | Thumbnails. `thumb` = the reel's 9:16 cover (grid-readable cover template). `thumbWide` = 1280×720 made with `scripts/render/covers/ytw.html` (big Bodoni line left, the cover as a tilted card right, white logo). Files in `control-room/media/yt/`. |
| `plan`, `time` | YouTube posting day (YYYY-MM-DD) and time ("8:30 am" / "7:30 pm"). The Control Room's YouTube Calendar and "Upload today" are built from these. |
| `status` | `ready` → `uploaded` (the team taps "Mark as uploaded" and pastes the link; saves `url`, `date`). |

## Schedule (Sharad, 12 Dec)
- Started 12 Dec with the factory reel. Then every reel already posted on Instagram, oldest first, then new reels.
- Catch-up: 2 Shorts a day (8:30 am and 7:30 pm IST). Once caught up: 1 a day, always the day after it goes on Instagram.
- ⚠️ Inbox `merge` is shallow: it replaces the whole `youtube` object. Always write the full object (title, description, tags, pinned, playlist, category, aiLabel, status, plan, time).
- The YouTube view hides Ideas and Insights (Instagram-only).

## Upload rules (the Control Room shows these on every video)
- Upload the clean file from the Control Room (`media/full/…`), never a video saved from Instagram.
- Made for kids: **No**. Language: Hindi. Visibility: Public (or the scheduled time).
- Music: keep the sound already in our video. Instagram library songs are licensed for Meta only, so never add them on YouTube. If a video needs a song, use the YouTube Audio Library.
- Remove anything that only makes sense on Instagram: "link in bio", arrows to IG's share/save buttons.
- Times to start testing: 7–9 am or 7–9 pm IST. After 2 weeks use Studio → Analytics → "When your viewers are on YouTube". One Short per Instagram reel.
- The Tiku Talsania rules, the no-dealer rule, the no-place-name rule and the allowed-claims list all apply on YouTube exactly as on Instagram.
- Never post without Sharad's approval of that exact video. A video approved for Instagram is approved for YouTube only if the YouTube text is in the Control Room.

## Who does what
- Claude: writes the `youtube` fields for every finished reel (inbox JSON `op:merge` on `posts/<id>` with `{youtube:{…}}`), runs RapidTags, keeps this doc current.
- Team: downloads the video and cover, uploads in YouTube Studio, pastes the fields, posts and pins the comment, taps **Mark as uploaded**.

## Sources
YouTube Help, tags: https://support.google.com/youtube/answer/146402 · hashtags: https://support.google.com/youtube/answer/6390658 · AI disclosure: https://support.google.com/youtube/answer/14328491 · Shorts music: https://support.google.com/youtube/answer/13486873 · made for kids: https://support.google.com/youtube/answer/9527654 · vidIQ Shorts titles: https://vidiq.com/blog/post/youtube-shorts-titles/ · Ahrefs tags: https://ahrefs.com/blog/youtube-tags
