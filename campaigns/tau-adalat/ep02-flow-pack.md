# Tau Ki Adalat · Mukadma 02 · Google Flow pack (ready to run)

Sharad, 15 Dec: "make new videos from Google Flow for this Tau one". v1 (stills + Mukadma 01 clips) is in the Control Room; this pack makes v2 with real moving Veo clips.

**Needs:** the Mac's Claude desktop app open (Flow is signed in only in its built-in browser). **Cost:** 4 clips × 10 credits = 40 of the 50 free daily Flow credits (Veo 3.1 Lite, 9:16, 8 s, 720p). Ask Sharad once before generating (he asked for it on 15 Dec).

**Consistency:** in Flow, add these as Ingredients (right-click image → Add to prompt) for every clip: `ref_ep01_wide.jpg` (court + characters), `ref_ep01_tau.jpg` (Tau), `ref_ep02_tile.jpg` (crying wall tile). Same court, same Tau (white turban, white kurta, glasses, moustache), same white tile character, same grey cement-lump character.

**Voices:** let Veo speak the lines in the clip (human voices, lip-sync). Tile = young woman's voice (rule 30); Tau = old Haryanvi man; Masala = smug man. Check every word by ear + offline Whisper; voice = on-screen text.

**Rule 31:** second 1 must move (gavel bang), total 20–24 s, one share CTA ("Mistri ko bhejo").

| # | Clip prompt (Veo, 9:16, 8 s) | Spoken line (exact) |
|---|---|---|
| 1 | Same Indian district courtroom as the reference. Close-up: the old village judge Tau (white turban, white kurta, glasses, white moustache) bangs his wooden gavel hard on the desk, dust jumps, crowd behind falls silent, camera pushes in fast. Then he points to the left witness box. 3D animated film look, warm light. | Tau: "Adalat ki kaarvayi shuru! Mukadma number do." |
| 2 | The cute white square wall-tile character with big crying eyes (as reference) clings to a small tiled wall in the witness box and slowly slides down, leaving a grey wet mortar streak; it sobs and talks to the judge. Crowd gasps. | Tile (young woman's voice, crying): "Tau, iss Masale ne mujhe deewar pe lagaya, aur main neeche sarak gayi!" |
| 3 | The grey lumpy cement-mortar character (as reference) leans back in the right witness box, arms folded, smug, shrugs and talks; crowd murmurs; Tau frowns. | Masala (smug man): "Tau, main toh floor pe bhi lagta hoon. Koi bhi chalega!" |
| 4 | Tau stands, taps the slipped tile on the wall with his wooden lathi, it slides a little more; he turns to camera and bangs the gavel; crowd claps and cheers; the Masala sulks. | Tau: "Deewar pe tile ka wazan neeche khinchta hai. Faisla: deewar ke liye GoMax P20! Koi bhi chalega? Nahi chalega!" |

**Edit (code, free):** clips 1–4 trimmed to the speech (≈22 s) + real P20 bag card (2 s, "C1TE · deewar ke liye") between 3 and 4 + share end card "Mistri ko bhejo ↗". Stickers = spoken words. Music bed low under voices, gavel/applause SFX. AI label on. Push as v2 of `2026-12-20-reel-tau-adalat-ep02`.

**Download trick (Flow):** in the edit view read `document.querySelector('video').currentSrc`, open it in the tab (redirects to googlevideo), request access for that host once, then `fetch(location.href)` → blob → `<a download>`; file lands in ~/Downloads.
