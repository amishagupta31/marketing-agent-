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
