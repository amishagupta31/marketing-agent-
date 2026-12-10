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


## v6 (10 Dec, Sharad: "yours look kiddish, Asian Paints looks very premium, make it like Asian Paints") = CURRENT DEFAULT, replaces v2-v5
Template `scripts/render/covers/cover_v6_asianpaints.html`.
- NEVER: rounded heavy display fonts (Dela Gothic), gradient/coloured big words, cartoons/clip-art illustrations, stickers, outlined circles with emoji, busy colours. Those read as kiddish.
- ALWAYS: one full-bleed real photo (the person's real frame, a premium interior from Unsplash in scripts/render/covers/unsplash/, or the product on dark marble/stone), lightly warm-graded.
- Type: Playfair Display only for the headline, three lines = small italic (72px) / ONE big word in 700 (130-150px) / small italic. Then a thin coral rule and a spaced-caps label (Familjen Grotesk 22px, letter-spacing .42em) for the series and episode. Text cream #FBF6EE with a soft shadow, centred.
- Text sits where the photo is calm: at the bottom over a soft dark gradient for people, at the top for rooms and products.
- Products: real bags on dark marble with a soft shadow + an Asian Paints style paint-chip card (white card, colour block, PRODUCT NAME, CODE).
- Galti Pakdo: a premium real room + thin white numbered rings (no cartoon).
- Zoom/crop frames so no baked-in text, logos or subtitles show.
Series stay recognisable by the label + photo type, while every cover shares the same premium lockup (like Asian Paints).


## v7 (10 Dec evening) = CURRENT DEFAULT. "Asian Paints ka design + Sanjeev Jain jaise hooks"
Sharad: v6 was a copy-paste of Asian Paints; go one level up. Template `scripts/render/covers/c7.html` + configs in `scripts/render/covers/mk7.py` (layers: bg, img, pol(aroid), note, lock(up), hand, ed(itorial text), chip, svg doodles).
1. **Font pair:** Bodoni Moda 700 (big word) + Pinyon Script (flowing script line) + Cormorant Garamond italic (captions) + Familjen Grotesk spaced caps (labels). Red handwritten call-out in Caveat for the one shocking line. (fonts2.css)
2. **The word is the subject** (WOOD / Pinks / Reds): our words are TILE, JOINT, GROUT, ADHESIVE, KHOKHLI, and the photo shows exactly that thing.
3. **Layered composition, not bg + image + text:** wall/texture background -> a polaroid of the real frame -> a pinned notepad note with the hook -> a second element (the real bag, a second polaroid, a paint-chip card) -> thin hand-drawn doodle lines/arrows/heart -> series lockup like "The Home We Make" (Pinyon "Tiku ji ka" + Bodoni "Gyaan").
4. **GoMax logo big** (78 px tall, top centre) on every cover.
5. **Hooks (from Sanjeev Jain's grid: "TOYOTA REJECTED HIM", "DANGER", "CHOCOLATE STORY", "Don't ignore these 5"), but in our premium design and always true:** curiosity ("Raaz khula: Itna Perfect kaise?"), warning ("Galat bag = Tile gayi!"), secret ("Mistri ye nahi batayega"), challenge ("3 galtiyan chhupi hain. Dikhi?"), self-check ("Aapki tile bhi Khokhli?"), verdict ("Faisla aa gaya"). Never invent numbers or claims (no "99%", no "1 minute"); only claims from the brand guide (Pure Clean = rinse-free -> "baad mein dhona nahi!").
6. Series look: Tiku ji = cream wall + polaroid + note + bag; Galti Pakdo = navy wall + two polaroids + red circles; Tau = terracotta wall + court polaroid + verdict note; Khokhli/Cement = full-bleed tile photo + editorial serif; products = dark marble + bags + paint chip; Pankha/trends = cream wall + "Mistri. Thekedaar. Ghar wale." list + polaroid.


## FINAL (10 Dec, Sharad: "sab ek jaise mat rakho; har series ka ek pick karo, main cheez highlight karo") = USE THIS
One look per series, the same for every episode; different looks across series so the grid has variety. Main subject is the biggest word.
| Series | Look (source) | Hero |
|---|---|---|
| Tiku ji Ka Gyaan | v7 cream wall + polaroid + pinned hook note + real bag (mk7.py `tiku`) | "Tiku ji" big Bodoni, "ka Gyaan" small script |
| Tau Ki Adalat | v7 terracotta wall + polaroid + verdict note | "Tau" big, "ki Adalat" script |
| Galti Pakdo | v6 simple: full-bleed premium room + thin numbered rings + serif (c6.html) | "3 galtiyan" |
| Khokhli Tile | v3 arch window (c3.html) | the boy in the arch |
| Trends (Pankha) | v7 cream list "Mistri. Thekedaar. Ghar wale." + polaroid | the list |
| Kaunsa Adhesive / Cement | v7 full-bleed tile + editorial serif + red hand note + chip | "Cement ya Adhesive?" |
| Products (bags, Wrapped) | v6 dark marble + real bags + paint chip | product |
| Pure Clean | v7 navy + bottle + chip + hand note | "Pure Clean" |
Final files: control-room/media/covers/cover_<name>_final.jpg, grid: grid_preview_final.jpg.

## v10 (10 Dec, night): readable on the grid, the current standard
Sharad's phone screenshot showed the thin-text covers couldn't be read on the grid. All posted reel covers were remade on `scripts/render/covers/u10.html` (`r10.py`): darker photo (brightness 0.55–0.62 + navy scrim), Bodoni bold headline 150–220 px, Cormorant italic lines 92 px, white logo 96 px at y 330, everything inside the grid crop (y 240–1680), the subject's face kept clear of the text. Series looks stay: Tiku Ep 1/2 and Tau = polaroid look (finals), Galti = room word in coral, Kaunsa/Wrapped = dark marble + real bags, Pure Clean = bottle. Team reels get covers too (team epoxy, the 823K reel). Grid: `control-room/media/covers/grid_preview_v10.jpg`.
