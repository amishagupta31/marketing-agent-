# 30. Voice-over rule (Sharad, 13 Dec 2026) — applies to every agent, every reel

1. **Every generated voice is a human-sounding FEMALE voice.** Not robotic, not male, unless Sharad asks for a specific character voice (e.g. Tau recorded by the team) or real people's own voices (Tiku ji's real clips).
2. **Order of preference:** (a) real human recording from the team; (b) ElevenLabs female voice (when credits exist); (c) free: Kokoro `hf_beta` via `python3 scripts/voice/say.py` (Apache 2.0, commercial use OK). Never use voices whose licence is non-commercial (Piper `pratham`, `priyamvada`, MMS, XTTS).
3. **Pronunciation check before rendering:** read the phonemes `say.py` prints for every line. Brand and site words must sound right: balcony = *baal-ka-ni*, adhesive = *ad-hee-siv*, flexible = *flex-ible* (f, not ph), GoMax = *go-max*. Add every fix to the `FIX` list in `say.py`. Then transcribe the wav (offline Whisper) and compare word by word.
4. Voice = on-screen text, word for word, in sync (doc 13). Voice on top, music ducked under it.
5. If no human-like female voice is available, say so to Sharad before making the reel; don't ship a robotic voice.
