# Nepal micro silica: Click-to-WhatsApp ads (Dec 2026)

**Ads only. Never post these on the GoMax Instagram or Facebook page.** They run only as Meta ads (Facebook, Instagram, WhatsApp) aimed at Nepal. In the Control Room they sit under Content → **Extras · ads** (posts with `adsOnly: true`), so they stay off the calendar and the Inbox.

Made 11 Dec 2026 in a claude.ai chat, then merged here into the GoMax Content Agent.

## What Sharad asked for
- Lead generation in Nepal: the ad opens WhatsApp. Targets are Nepali importers (YAK Trading, "Readata" Pvt Ltd, "Global Exim" Pvt Ltd and more), dealers, and hydro/tunnel contractors.
- Core message: high strength means micro silica. Concrete above M50 (tunnels, hydropower, highways, flyovers, high-rise). People don't know "pozzolanic"; they know "high strength → add micro silica".
- Reel: two engineers at a Nepal tunnel site. One pours GoMax micro silica from a GoMax bag into the mix. Lines: add GoMax for high-strength concrete; silica above 92%; pure; strength guaranteed. One Nepali version and one English version, made with Google Flow.
- Show micro silica powder (the grey "sand" particles) all around the bag.
- Premium, not childish. His words: "blue on blue looks like kids' work, GoMax is a reputed brand".
- Use the **real GoMax logo** (approved: white, without tagline) and put it on the bag too.
- **WhatsApp number: +91 92158 44406 only.** 92158 44410 was removed on Sharad's instruction.

## Files (in `control-room/media/ads-nepal/`)
| File | What |
|---|---|
| GoMax_MicroSilica_Nepal_Reel_Nepali.mp4 | 27 s · hook (bag + powder burst) → engineers talk (Veo) → pour (Veo) → end card with Nepali VO (ElevenLabs, Rabin). Nepali + English subtitles |
| GoMax_MicroSilica_Nepal_Reel_English.mp4 | 16 s · English VO (ElevenLabs, Kaanha), hook → pour → tunnel still → end card |
| GoMax_Feed_Hero_EN / _NE.jpg | 4:5 · "Concrete above M50? Add GoMax Micro Silica." |
| GoMax_Feed_Importer_EN.jpg | 4:5 · "For importers & dealers in Nepal" |
| GoMax_Story_Hero_EN / _NE.jpg, GoMax_Story_Tunnel_EN.jpg | 9:16 stories |
| GoMax_Carousel_1–4.jpg | 1:1 · hook / where it goes / why GoMax / WhatsApp CTA |

The design is premium dark concrete with a kraft-gold accent (#D8B07A), Inter Display type, a white WhatsApp pill and the white GoMax logo at top left.

## Nepali reel script
- **Scene 1 · Hook (0–3 s):** GoMax bag with a micro silica powder burst. Text: M50 भन्दा माथिको कंक्रीट?
- **Scene 2 · Tunnel (3–11 s), Engineer 1:** "सर, सुरुङको लाइनिङका लागि M50 भन्दा बलियो कंक्रीट चाहिन्छ। के गर्ने?"
- **Scene 3 · Pour (11–19 s), Engineer 2:** "यसमा GoMax माइक्रो सिलिका हाल्नुहोस्। हाई स्ट्रेन्थ कंक्रीट पक्का पाउनुहुन्छ।"
- **Scene 4 · End card (19–27 s), VO:** "सिलिका बयानब्बे प्रतिशतभन्दा बढी। एकदम शुद्ध, बलियो कंक्रीटको ग्यारेन्टी। दर जान्न अहिले नै WhatsApp गर्नुहोस्।"

## Ad text
**English:** Concrete above M50? Add GoMax Micro Silica. SiO₂ above 92% · densified · factory-direct. For tunnels, hydropower and bridges in Nepal. Tap WhatsApp for rate, TDS & COA. 📲 +91 92158 44406

**Nepali:** सुरुङ, जलविद्युत, पुल र अग्लो भवनका लागि M50 भन्दा माथिको कंक्रीट? GoMax माइक्रो सिलिका: सिलिका 92% भन्दा बढी, एकदम शुद्ध, फ्याक्ट्रीबाट सिधै। दर, TDS र COA का लागि तलको बटन थिचेर WhatsApp गर्नुहोस्। 📲 +91 92158 44406

## Still open (ask Sharad)
- Have a Nepali speaker check the Veo dialogue audio in scenes 2–3. Flow generated it and nobody has verified it.
- Claims to confirm: "SiO₂ 92%+", "Delivered to Birgunj" (Importer feed), "COA with every lot".
- Flow video credits ran out. Still missing: Nepali scene 3 (a third dialogue shot) and English dialogue scenes. The bags in the moving engineer scenes still carry the old AI "GOMAX" print; regenerate them with the real-logo bag when credits are back.
- Music: none added. Pick from Instagram's library at upload.

## Sources and how it was made
- Google Flow project "Dec 11 - 15:24" on gomaxindustries2272@gmail.com: https://flow.google.com/project/f1e22a9e-00f3-4938-a2a1-312f228aa273. It holds the Nano Banana 3 bag image (0 credits), the Omni 1.2 Flash powder hook, two Veo 3.1 Lite dialogue scenes, and the tunnel/pallet image.
- Scripts are in `scripts/` here: `statics.py` (ads), `reel_ne.py` / `reel_en.py` + `video.py` (reels), `relogo.py` (swaps the AI bag print for the real logo), `hook_relogo.py` (does the same on every frame of the hook video, with template-match tracking), `mix.sh` (audio). Paths point at the chat workspace (`/home/claude/v2`), so adjust them before re-running.
- Plan doc (research, market, payment rules): Claude Doc "GoMax micro silica: Nepal Click-to-WhatsApp ad plan" https://claude.ai/artifact/PFtYrFBQYYR5cfYnm1MafU. Its contact number still needs updating to 44406.
