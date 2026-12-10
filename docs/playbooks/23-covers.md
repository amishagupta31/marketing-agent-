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
