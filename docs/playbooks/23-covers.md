# Reel covers: clean, minimal, premium (10 Dec 2026)

Studied: Roff (@roff_india, 12.5k followers, Pidilite). Their grid uses one real person or one premium interior per cover, plus ONE short question in a white sticker ("Grout kya cheez hai?"). No clutter, no collage, no long text.

## GoMax cover rule (template: scripts/render/covers/cover.html)
- Background: one real frame (a real person's face, a real site, or real bags on navy). Never AI packaging.
- One white rounded sticker with a 3-6 word question, with the key words in coral (#C96A4E). Font: Familjen Grotesk 700.
- A small navy series chip above it ("TIKU JI KA GYAAN · EP 3"). The GoMax logo is small at the top.
- Keep everything inside y 360-1560 of 1080x1920: the profile grid shows the centre 3:4.
- Same template for every reel, so the grid looks like one premium brand. The face/background changes; the sticker style never does.
- The cover question = the reel's hook (doc 20).


## v2 (10 Dec, Sharad: "design the backgrounds yourself, research other grids")
Studied: CRED (cinematic real photo, small centred logo, short elegant headline), Asian Paints (one series title lockup in serif repeated on every cover + real people), Roff (real person + one question).
GoMax v2 template: `scripts/render/covers/cover_v2.html` (params t=navy|cream|coral, k=cut|card|bags, src, s=series, ep, h with *coral words*).
- Designed background, never a busy video frame: soft radial gradient in navy / cream / coral + faint tile grid + soft glow.
- Rotate navy → cream → coral in posting order, so the 3-column grid reads as a pattern.
- Top centre: small logo, then the series name in Instrument Serif italic (+ EPISODE n in Space Mono), then the headline in Dela Gothic One, 2 lines, key words in coral.
- Bottom: one cut-out person (rembg u2net_human_seg on a real frame) or real bags, fading into the background; for scene videos, a white-bordered photo card tilted -3°.
- Preview of the full grid: control-room/media/covers/grid_preview_v2.jpg.


## v3 (10 Dec, Sharad: "add Unsplash backgrounds and something to make it interesting") = CURRENT
Template: `scripts/render/covers/cover_v3_arch.html`. Solid brand background (navy / cream / coral, rotating) + a thin ring + an ARCH window holding a premium Unsplash interior (marble bathroom, warm marble, teal tiles: `scripts/render/covers/unsplash/`, Unsplash licence = free commercial use, no credit needed) or the real video frame for scene videos. The cut-out person or the real bags stand in front of the arch and may break out of it. Round "EP n" stamp for series. Headline max 2 lines.
Get more Unsplash photos: open the photo's /download?w=1600 link in a browser to get its images.unsplash.com URL (images.unsplash.com downloads work from the workspace; unsplash.com search does not).


## v4 (10 Dec, Sharad: "sabke different banao, series ke same") = CURRENT
Template `scripts/render/covers/cover_v4_series.html`, param `sh` = the series shape. Same shape for every episode of a series, a different shape for each series:
Tiku ji Ka Gyaan = arch · Galti Pakdo = magnifier circle with a brand illustration (scripts/render/covers/ill_*.svg) · Tau Ki Adalat = court portrait frame + "MUKADMA NO. n" plaque · Khokhli = tile grid · Pankha/trends = fan circle · Pure Clean = water drop + sparkles · Kaunsa Adhesive = tilted white card · Wrapped = ticket. New series → pick a new shape and add it here.
Where a real frame looks raw (grimy scene), draw a clean flat illustration in brand colours instead.


## v5 (10 Dec, after Sharad shared 12 reference grids) = CURRENT DEFAULT
See docs/research/2026-12-10-grid-references.md. Template scripts/render/covers/cover_v5_editorial.html. v4 shapes stay as an alternative.
