# Rule 24: every reel has a voice, everyone understands it, nothing repeats (Sanidhi, 10 Dec 2026)

Sanidhi: "Test Match wali reel samajh nahi aayi. Sab reels mein audio lagao (ElevenLabs etc.). Yeh sab post kam samajh aa rahe hain. Aisa na ho jo post already Instagram par hai, aap usko repeat kiye jaa rahe ho. Yeh sab study karke kaam karo."

## 1. Every reel has a voice
- Every reel gets a Hinglish voiceover (or a real person speaking). Text on screen alone is not enough.
- Tool: **ElevenLabs** (free tier, good Hindi voices); key `ELEVENLABS_API_KEY` in `.env.local`. Backup: Gemini TTS (free key in `~/.flow-mcp/gemini-key`). Kokoro is English-only, so never use it for GoMax.
- The voice says the one message in plain words; the screen text matches the voice.
- Real-footage reels (Tiku, Manoj, factory) keep the real voice/sound and add a short voice line only where nothing is said.

## 2. A 10-year-old mistri's son should get it in one watch
- One message per reel, said in the first 2 seconds by the voice.
- No inside jokes that need a second idea to make sense (e.g. a cricket "third umpire" game to explain a bag code = too many steps).
- No codes without the plain meaning right next to them ("C2TE = badi tile ke liye zyada pakad").
- Before "ready": play it on mute AND with eyes closed. Both must still make sense.

## 3. Never repeat what's already on Instagram
Before any idea is made, check it against the register below and `cr.py list posts --status posted`. Same topic again = only with a clearly new angle that the client approves, and never within 4 weeks.

### Topics already posted (update every time something goes out)
| Topic | Posted | Don't repeat before |
|---|---|---|
| Bag codes / which bag for which tile (P10/P20/P40, C1 C2 T E S1 S2) | 15 Nov carousel, 20 Nov reel, 21 Nov carousel | mid-Jan, and only as a new format |
| Cement vs adhesive / "cement se chipak jaati hai?" myth | 18 Nov myth reel, 4 Dec "Cement ya Adhesive? Kaun tikega?" | January |
| Hollow tile / coin tap test (khokhli, dhab dhab) | 23 Nov sikka reel, 28 Nov Khokhli | January |
| Bathroom mistakes (Galti Pakdo Ep 1) | 23 Nov | new room only |
| Kitchen mistakes (Galti Pakdo Ep 2) | 5 Dec | new room only |
| Tile on old tile (no breaking) | 26 Nov carousel | January |
| Black grout joints / epoxy grout | 26 Nov team epoxy reel, 30 Nov Tau Ki Adalat 01 | January (except premium finish footage) |
| Fan trend (Pankha) | 24 Nov | done |
| Dealer: one brand, full range | 22 Nov carousel | January |
| Gurpurab / festival greeting | 24 Nov | next festival |
| Tiku ji Ep 1, Ep 2 | 27 Nov, 4 Dec | series continues with NEW topics only |

**Missing:** the full list of all 356 posts on @_gomax_industries (older than 14 Nov). The claude.ai chat (signed-in browser) is asked to write it to `docs/reports/instagram-grid.md`: date, type, topic, views. Until then, also ask in the item chat: "Has GoMax posted this before?"
