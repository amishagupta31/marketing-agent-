# Handover, 10 Dec 2026: SFX for the factory and sampling reels + Wrapped redesign

Sharad asked for three things: "kadak" factory sounds on the Made at GoMax reel, sounds on the epoxy sampling reel, and a Wrapped reel redesign that uses stock video from the internet with audio.

## Status
- 9 ElevenLabs SFX are generated (17 credits each, 153 total) in flow `e03yBZnNvXaUTY1yNf3e` (ElevenLabs → Flows).
- The claude.ai container can't download them (elevenlabsusercontent.com is not on its allowlist). **Mix them on the Mac (VS Code).**
- Fetch each file's signed URL with the ElevenLabs MCP: `creative_get_generations(flow_id, [ids])`. Or download them from the flow page in the browser.

| Sound | generation_id | Use |
|---|---|---|
| stitching machine kadak-kadak | W6MJ1l2TFuRWIJgtcfP2 | factory 5.0–8.0 s |
| conveyor belt clack | P1CuoWKzBdRoONdNIkUq | factory 0.0–2.0 s |
| bag thud | 8URPV59ou0qYzSIyFuiF | factory 2.2 s (filling) and 11.5 s (lift/drop) |
| truck loading thumps | 6Cn61eHKerfXXw94X6cR | factory 13.2 s |
| whoosh | VFMaprGxw5JXt56u97St | factory 19.8 s, sampling 26.8 s |
| lid pop + pouch tear | KqEkrAJP6nAFRsyXK2bt | sampling 6.0 s |
| trowel scrape | 9FHMWKSbTJFISz4oPz8R | sampling 9.0 s and 15.0 s |
| sponge wipe | Fw0Z5PNbNG8O3jcQUsmn | sampling 18.0 s |
| shine sparkle | v6KPYRKIi8qSvak8aer8 | sampling 21.0 s |

## Mix recipe (ffmpeg)
- Keep the reel's existing audio. Add each SFX with `adelay=<ms>|<ms>` and duck it about -6 dB under the music bed. Combine with `amix=normalize=0`, then `loudnorm=I=-14:TP=-1.5`.
- Use `-c:v copy` (video unchanged).
- Factory → `control-room/media/2026-12-14-reel-factory_v3.mp4`, plus a `full/` copy and a poster.
- Sampling → `control-room/media/2026-12-13-reel-sampling_v2.mp4`, plus a `full/` copy and a poster.
- Control Room: merge version/status `ready`/media, history "v3/v2: added ElevenLabs SFX (factory kadak / sampling ASMR). Needs your Approve."

## Wrapped reel redesign (VS Code)
- Restyle to the premium v7 system in doc 24 / covers FINAL: Bodoni + Pinyon script, big GoMax logo, layered cards, clean minimal.
- Add free-licence stock clips (Pexels/Mixkit) of tiling, construction sites and modern rooms. Only clips that don't show other brands. Credit the source in `docs/log`.
- Add ElevenLabs SFX (whoosh, bag thud) plus a share/save/comment moment (doc 21).
- Tell Sharad the plan and the cost first. Push as `wrapped_v2` with status `ready`.

## Added 10 Dec, 18:45: girl narrating in the background (Sharad chose: factory + epoxy sampling reels)
- Voice: ElevenLabs, warm young Hindi/Hinglish female voice (pick one from `creative_list_voices`, say which). Model multilingual v2/v3. One take per line.
- Mix: voice on top at about -16 LUFS. Duck the music bed and the SFX about 8 dB under the voice. Final loudness -14 LUFS. Keep the burned-in stickers as they are.
- Do it together with the SFX above. The result is factory v3 and sampling v2, each with history "SFX + female narration. Needs your Approve."

**Factory (22.7 s), each line starts at its time:**
- 0.3 s: "Aapki site tak pahunchne se pehle…"
- 2.2 s: "har GoMax bag, yahan dhyaan se bhara jaata hai."
- 5.2 s: "Pakka sila jaata hai."
- 8.2 s: "P10, P40, P100… sab yahin bante hain."
- 13.2 s: "Aur phir… seedha aapki site tak."
- 16.3 s: "Apne dealer bhai ko bhejo!"
- 20.2 s: "Comment karo, aapka favourite kaunsa? P10, P40 ya P100?"

**Epoxy sampling (29.7 s):**
- 0.3 s: "Epoxy ka sampling kaise hota hai? Step by step dekho."
- 3.2 s: "Pehle, ek tile ka sample rakho."
- 6.2 s: "Epoxy ka pack kholo, thoda sa nikaalo."
- 9.2 s: "Tile pe sample lagao."
- 12.2 s: "Malik aur contractor, dono saath dekhein."
- 15.2 s: "Pasand aaye, toh joint mein bharo."
- 18.2 s: "Sponge se saaf karo."
- 21.2 s: "Ab result dekho!"
- 23.4 s: "Ye video apne contractor ko bhejo."

## Added 10 Dec, 20:10: Google Flow videos (Sharad: "make google flow videos as well")
Use Google Flow (flow-mcp on the Mac) instead of internet stock video for the Wrapped redesign. Before generating, tell Sharad the Flow credit cost and wait for his yes (CLAUDE.md rule).
AI makes the backgrounds only. Real GoMax bag photos are composited on top (never AI bags or packaging). Turn on the Instagram AI label.
Clips (8 s, 9:16, Veo, no people's faces, no brand logos):
1. Slow dolly across a premium white-marble bathroom, warm morning light, clean grout lines, minimal.
2. Macro: steel notched trowel spreading grey tile adhesive on a concrete floor in even ridges, soft side light.
3. Large porcelain tile lowered and pressed onto an adhesive bed, hands in work gloves only, close-up.
4. Modern Indian kitchen, matte teal cabinets, glossy navy tile backsplash, evening light, slow push-in.
5. Dark Italian marble wall with a gold-veined slab, slow parallax, luxury showroom mood (for the end card behind the bags).
Then build Wrapped v2 in the premium style (doc 24) with these clips, the real bags, the ElevenLabs voice following the doc 13 voice-over rule (voice = sticker text), and SFX. Push as ready.
