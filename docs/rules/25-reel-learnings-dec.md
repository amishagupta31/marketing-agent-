# Reel learnings, Dec 2026 (every agent reads this before making a reel)
Sharad's feedback from 10–11 Dec. These apply to every Claude: VS Code, cloud tasks, claude.ai.

1. **Every reel has audio, with POWER.** Use a voice (ElevenLabs, voice = sticker text, word for word, in sync), an energetic beat bed (dhol, drums, bass: `assets/audio/power_*.mp3`), impact hits on cuts, and real ambient sound. Never a silent gap. Add a trending IG song at posting if Sharad wants. Use the brand song "GoMax, majbooti ka vaada" when we have the file.
2. **Voice on top.** The voice sits about 10 dB above the bed and is ducked into it. Casual young Hindi voice ("Neerja M", ElevenLabs v4), never an announcer. Product codes always said in full: "P10, P40, P100".
3. **Length 18–22 s.** Hook ≤1.5 s, then 1–2 extra B-roll clips (with no text) so the reel breathes and the beat carries it.
4. **Real beats AI.** Real photos and videos from sites, godowns and meets get the most love. AI only for backgrounds, and only when nothing real exists.
5. **Never reveal dealers.** Crop GPS-camera stamps (addresses), leave out dealer shop boards and venue signs, and never show competitor products (check every frame, including end-card backgrounds).
6. **Typography varies per reel.** Covers follow the cover system (doc 23 v10: big, readable, inside the grid crop). Inside the reel, each reel gets its own font pair (e.g. Bodoni + Cormorant, Playfair + Caveat, Fraunces + Familjen, Gloock + Instrument Serif, Rozha One + Mukta for Hindi). Never the same look on every reel.
7. **CTAs people act on.** One clear ask per reel, keyword style: "Comment karo MEET / GOMAX / JOINT / DEALER", "rashi + emoji", "tag your mistri dost", "screenshot to story". Each keyword gets a DM follow-up (Sharad approves).
8. **Viral mechanics that worked:** the bag-code reel (people loved it); the pause-at-your-sign rashifal; the thak-thak photo montage; step-by-step how-to (save-worthy); community proof (meets).
9. **Reviewer agent on every batch.** After making reels, a second agent checks frames, audio levels, rules, dealer leaks and "will people like it", then fix before Sharad sees them.
10. **Content mix:** Real · Education · Masti (Tiku ji, Tau ki Adalat, Galti Pakdo).
11. **Mix numbers that work** (`scripts/render/reelengine/reel.py`): music bed 0.10 + sidechain duck (threshold 0.015, ratio 14), voice ×2.6 compressed, thak SFX 0.3, final ×3.2 → limiter 0.84. That puts the voice about 9 dB above the music. Keep the music full until the last 0.6 s (no dead air on the end card).
12. **Reviewer agent found these in the 1st/2nd pass, so check them yourself first:** competitor products in a montage photo or an end-card background, venue/event signs, text over faces, landscape clips with big blurred bands (zoom them in), shaky clips, two CTAs on one end card.
