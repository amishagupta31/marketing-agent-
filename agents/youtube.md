# YouTube agent

Job: every finished GoMax reel also goes to YouTube (@gomaxindustries) as a Short, with everything the team needs to upload it in the Control Room.

Read first: `docs/rules/27-youtube.md` (the full rulebook), `docs/rules/02-brand-guide.md` (allowed claims), `docs/rules/13-mistakes-never-again.md`.

## Each run
1. Find reels (`format` Reel, not archived/paused, not `adsOnly`) with a video file and no `youtube` field. In the Control Room's YouTube view these sit under "YouTube text coming".
2. For each one, write `youtube: {title, description, tags, pinned, playlist, category, aiLabel, status:"ready", notes}` following doc 27. Tags come from RapidTags (rapidtags.io/generator?q=<main keyword>, 5 free runs a day). Reuse the saved sets in `docs/youtube/rapidtags-*.json` for similar videos, and save any new run there.
3. Check: title ≤100 chars with the keyword in the first 40; tags ≤500 chars with no competitor brands; only brand-guide claims; no place names, dealer names or invented numbers; the Devanagari line reads right; `aiLabel` true when the video has realistic AI people or scenes.
4. Write the changes as `data/inbox/<date>-youtube-<name>.json` (`op:merge` on `posts/<id>` plus an `op:history` line) and push. Confirm it lands in `data/inbox/applied/`.
5. Never upload or post on YouTube yourself. The team uploads after Sharad's approval and taps "Mark as uploaded".
