# How GoMax reels get made + 3 checked scripts (19 Nov 2026)

## How Claude makes reels (3 ways)
| Way | What | Cost | Status |
|---|---|---|---|
| **A. Motion-graphic reels** | Claude designs and animates everything: text, bag photos, icons, transitions. Rendered frame by frame at 1080x1920, 30 fps | Free, no watermark, unlimited | ✅ **Working.** Reel 1 v2 "Ek adhesive sab jagah? GALAT" is made |
| **B. Real footage + Claude edit** | The team shoots 10–30 sec on a phone. Claude cuts it and adds motion text, captions, the logo and the end card | Free | ✅ Ready as soon as footage is in Drive. **Best for reach** (Instagram favours original footage) |
| **C. AI video clips** | AI-generated shots (tile cracking, trowel combing, tile pressed in), edited by Claude with real bag photos and an end card | See below | ⏳ Needs a 1-time test |

**Sound:** Instagram's trending music can only be added in the app when posting. A voiceover can be a team member's phone recording (Hindi, Haryanvi or Punjabi). Runway's AI voice needs its paid plan.

### Testing AI video (way C) today
1. **ImagineArt (free, Claude drives it directly):** 100 free credits a day, and its video uses Seedance 2.0 (up to 10-sec clips). No card needed, per their FAQ. Connect it at Settings → Connectors → Add custom connector → name **ImagineArt**, URL **https://mcp.imagine.art** → sign in. Then Claude makes the test clips. Still unverified: whether free credits cover video, and the watermark.
2. **Google Flow (free, by hand):** labs.google/flow gives 50 credits a day, about 5 Veo 3.1 Lite clips of 4–8 sec each. Claude writes the prompts (below); you generate, then upload to Drive "Site and Application Photos-Videos". Free users can get blocked around 7:30–10:30 pm IST, so generate in the morning.
3. **Later, paid:** Runway Standard is $15/month (about ₹1,300) for about 10–20 short clips a month, and it's already connected. Or Google AI Plus at ₹399/month for more Flow clips.
4. ⚠️ Kling and Hailuo free clips are watermarked and **not licensed for commercial use**. Only use them for testing.

---

## Language rule
- **Base:** simple Hindi in Roman script, which everyone in North India understands.
- **Focus now:** Haryana + Punjab. Every reel gets **3 hook versions: Hindi, Haryanvi, Punjabi**. Test them against each other and keep what wins.
- **Later:** pan-India (other languages as subtitles or separate versions).

---

## Script 1 · Khokhli Tile (way B: real phone footage)
**Hook score (English version):** 64 OK · **Length:** about 22 sec at 160 wpm (beats.py) · **Loop:** the last line ends on "khokhli", which echoes the hook

| Hook versions | |
|---|---|
| Hindi | Tile khokhli bajti hai? Koi nahi batata kyun. |
| Haryanvi | Tile khokhli baje se? Koi na batata kyun. |
| Punjabi | Tile khokhli wajdi ae? Koi nahi dasda kyon. |

| Time | Voiceover (Hindi) | On screen | Shot |
|---|---|---|---|
| 0:00 | Tile khokhli bajti hai? Koi nahi batata kyun. | KHOKHLI TILE? | A coin taps a tile; hollow "dhab" sound |
| 0:03 | Cement ki moti, oonchi-neechi layer lagayi thi. | MOTI CEMENT LAYER | Side view of the tile edge / a thick mortar bed |
| 0:05 | Sookh ke sikudi, peeche gap reh gaya. | PEECHE GAP | Motion graphic: a gap under the tile |
| 0:08 | Aage chal ke crack ho sakti hai, ya ukhad sakti hai. | CRACK · UKHAD KA KHATRA | A cracked or lifted tile (any site) |
| 0:11 | Sahi tarika: adhesive, notch trowel se kanghi karke. | NOTCH TROWEL | The trowel combing adhesive |
| 0:14 | Tile dabao, thoda ghumao. Poori pakad. (Badi tile par peeche bhi adhesive.) | DABAO · GHUMAO | A tile pressed and twisted in |
| 0:17 | Ab suno, solid tile ki awaaz. | SOLID ✓ | The coin taps a solid tile |
| 0:19 | Apni tile baja ke dekho. Comment karo: solid ya khokhli? | SOLID YA KHOKHLI? | End card: GoMax — The Adhesive Makers |


### Script 1 as an AI reel (Sharad asked for this on 19 Nov)
All shots are AI. The end card uses real bag photos. Keyframes are made in Runway (free); animating them needs video (ImagineArt connector or Runway paid). Use each keyframe as `startFrame.taskId`.

| Time | Shot | Keyframe (Runway task) | Animation prompt | Voiceover (Hindi) | On screen |
|---|---|---|---|---|---|
| 0:00–0:03 | A coin tapping a floor tile | 51523ad1-15f4-4f43-8d01-2cee06af5837 | the hand taps the coin on the tile 3 times, slight camera push-in, hollow tapping sound | Tile khokhli bajti hai? Koi nahi batata kyun. | KHOKHLI TILE? |
| 0:03–0:08 | Cutaway: thick mortar with air pockets | cd90e8ab-282c-4ee8-ba2c-3f4477e541d0 | slow orbit around the cross-section, air pockets subtly highlighted, mortar shrinking slightly | Cement ki moti, oonchi-neechi layer. Sookh ke sikudi, peeche gap. | PEECHE GAP |
| 0:08–0:11 | Tile lifting and cracking | (prompt AI 1 in Script 3) | edge lifts, a crack runs across, dust | Aage chal ke crack ho sakti hai, ya ukhad sakti hai. | CRACK · UKHAD KA KHATRA |
| 0:11–0:14 | Notch trowel combing | 418485e5-c151-43fe-915f-0d8a0beb3fcf | the trowel sweeps across, ridges form, top-down | Sahi tarika: adhesive, notch trowel se kanghi karke. | NOTCH TROWEL |
| 0:14–0:17 | Tile pressed and twisted | (prompt AI 3 in Script 3) | press, small twist, adhesive spreads evenly | Tile dabao, thoda ghumao. Poori pakad. | DABAO · GHUMAO |
| 0:17–0:20 | Cutaway: full contact, no gaps | c3499c25-6f4d-4164-ac31-148d5848988f | slow orbit, a solid tap sound | Ab koi gap nahi. Tile solid. | SOLID ✓ |
| 0:20–0:23 | End card (real P10/P20/P40 bags, motion graphic) | — | — | Apni tile baja ke dekho. Comment karo: solid ya khokhli? | GoMax — The Adhesive Makers |

## Script 2 · Galti Pakdo bathroom (way A or C: AI image or clip + motion graphics)
**Hook score:** 81 STRONG · **Length:** about 21 sec · **Loop:** ends on "3", which echoes the hook

| Hook versions | |
|---|---|
| Hindi | Is bathroom mein 3 galtiyan hain. Pakad paoge? |
| Haryanvi | Is bathroom mai 3 galti sain. Pakad lyoge? |
| Punjabi | Is bathroom vich 3 galtiyan ne. Labh lavoge? |

| Time | Voiceover | On screen | Visual |
|---|---|---|---|
| 0:00 | Is bathroom mein 3 galtiyan hain. Pakad paoge? | 3 GALTIYAN · PAKDO | The bathroom image (already made, in your Runway library), slow zoom |
| 0:03 | *(2 sec pause, ticking sound)* | ⏳ 3…2…1 | |
| 0:05 | Pehli: paani kone mein ruk gaya. Nali ki taraf dhalaan nahi. | ❶ DHALAAN GALAT | A circle pops on the puddle |
| 0:09 | Doosri: tile ukhad rahi hai, peeche khaali jagah. | ❷ KHOKHLI TILE | A circle on the lifted tile |
| 0:12 | Teesri: joint kaale, joint mein sirf saada cement bhara tha. | ❸ KAALE JOINT | A circle on the dark joints |
| 0:15 | Sahi: nali ki taraf dhalaan, waterproofing, adhesive, epoxy grout. | SAHI TARIKA ✓ | Four icons (generic waterproofing icon, not Pure Proof) + Purepoxy HG 1200 photo |
| 0:18 | Comment karo, kitni pakdi: 1, 2 ya 3? | KITNI PAKDI? | End card: GoMax — The Adhesive Makers |

## Script 3 · AI video test reel (way C)
_Reviewed by an independent agent: no invented numbers, dialect lines corrected._
**Hook score:** about 81 (English structure) · **Length:** about 13 sec of voice over a 15-sec cut

| Hook versions | |
|---|---|
| Hindi | Koi nahi batata, nayi tile jaldi kyun ukhad jaati hai. |
| Haryanvi | Koi na batata, nayi tile jaldi kyun ukhad jaave se. |
| Punjabi | Koi ni dasda, navi tile chheti kyon ukhad jandi ae. |

| Time | Voiceover | On screen | Shot (AI clip prompt below) |
|---|---|---|---|
| 0:00 | Koi nahi batata, nayi tile jaldi kyun ukhad jaati hai. | TILE JALDI KYUN UKHADTI HAI? | AI 1: a tile lifting and cracking (8 sec) |
| 0:04 | Aksar galti tile ki nahi, tarike ki hoti hai. | GALTI TARIKE KI | AI 1 continues, slow push-in |
| 0:07 | Adhesive notch trowel se lagao. | NOTCH TROWEL | AI 2: trowel combing |
| 0:10 | Tile dabao, ghumao, pakad pakki. | PAKKI PAKAD | AI 3: tile pressed and twisted |
| 0:13 | GoMax. The Adhesive Makers. | GoMax — The Adhesive Makers | Real P40 / IS100 bag photos (for big vitrified tiles), moved as whole photos only |

**AI clip prompts** (9:16 vertical, 4–6 sec each; no people's faces, no logos, no text, no brand names):
1. *(8 seconds)* *"Vertical 9:16 close-up of a beige ceramic floor tile in an Indian home slowly lifting at one edge and cracking, fine dust rising, slow cinematic push-in, soft daylight from a window, realistic, shallow depth of field, no people, no text, no logos."*
2. *"Vertical 9:16 top-down shot of a mason's gloved hands combing grey cement-based tile adhesive on a concrete floor with a notched steel trowel, clear parallel ridges forming, realistic construction site light, no faces, no text, no logos."*
3. *"Vertical 9:16 slow-motion close-up of gloved hands pressing a large beige vitrified tile onto combed grey adhesive and twisting it slightly into place, adhesive squeezing evenly, realistic, warm daylight, no faces, no text, no logos."*

Rules: AI is used only for generic scenes. Products always appear as **real bag photos**. Never AI content of Tiku ji.
