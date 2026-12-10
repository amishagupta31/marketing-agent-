# Rule 24: GoMax premium design system (Sharad, 10 Dec 2026)
"I need this level of designing on my whole GoMax page. It should look premium and nice like Asian Paints. You can generate the backgrounds on your own as well."

Applies to EVERY format: reel covers, carousels, single posts, stories, highlights, ads. Read with doc 22 (clean minimal) and doc 23 (covers).

## The look
- **Palette:** navy #1B3352 (deep #0F1F33), coral #E7947B (text-coral #C96A4E), cream #F7F1E8 / #EFE6D8, white. Nothing else.
- **Type (updated 10 Dec after 'kiddish' feedback):** Playfair Display serif headline: small italic line / one big 700 word / small italic line; spaced-caps label in Familjen Grotesk; no Dela Gothic, no gradient words, no cartoons or stickers. Hinglish, 2-6 words.
- **Layout:** centred, symmetrical, top 25% for the lockup (logo, label, headline), bottom 60% for ONE hero (real bag cut-out, a real person cut-out, or a framed photo). Lots of empty space.
- **Backgrounds:** soft radial gradient + faint tile grid + soft glow, OR a generated premium interior (see below). Never a busy frame, never a collage, never clip-art, never ✅ lists.
- **Rotation:** navy → cream → coral in posting order, so the grid reads as a pattern.
- **Captions** stay short Hinglish (doc 06); no 7-9 hashtag English feature lists.

## Templates (scripts/render/)
- Reel covers: `covers/cover_v2.html`
- Single product post 4:5: `premium/post.html` (example: media/premium/post_p40_premium.jpg)
- Highlight covers: `premium/hl.html` (done: Products, Adhesive, Epoxy, Tiku ji, Galti Pakdo, Dealers, in media/premium/hl_*.jpg)
- Carousels: same lockup on slide 1; inner slides cream with one idea each; last slide navy with the CTA.

## Generated backgrounds (Google Flow, Nano Banana, 0 credits; VS Code runs flow-mcp; ask Sharad before each batch)
Premium, empty, no people, no text, no logos, soft daylight, 9:16 and 4:5:
1. "Minimal luxury living room, large grey vitrified floor tiles, warm afternoon light, beige walls, empty space in upper half, architectural photography, 9:16"
2. "Modern bathroom with large white marble-look wall tiles and clean dark epoxy grout lines, soft daylight, minimal, empty"
3. "Premium modular kitchen with glossy wall tiles and sparkle grout, warm light, minimal, empty"
4. "Close-up of a notch trowel combing grey tile adhesive on a wall, shallow depth of field, soft light, premium product photography"
5. "Clean industrial warehouse floor with polished concrete finish, soft light, wide, empty"
6. "Navy blue seamless studio backdrop with soft spotlight and floor shadow, for product photography"
7. "Warm cream seamless studio backdrop with a faint tile pattern and soft shadow"
8. "Coral-peach seamless studio backdrop with soft spotlight"
Use: place the REAL bag cut-out or person on top (never AI packaging, never AI Tiku ji). Turn on Instagram's AI label for posts with AI backgrounds.
