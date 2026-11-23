---
name: "gomax-higgsfield-video"
description: "Plan, script and generate GoMax AI reels on Higgsfield (only reels that truly need AI people): script approval before credits, scenes that flow, every Hindi word checked."
---

# GoMax: AI video on Higgsfield

Rules set by Sharad (20 Nov 2026). Higgsfield credits are paid monthly credits, so think first and generate once. Also read project doc `claude/12-playbook-formats-audiences-ai-video.md` and the brand guide.

## Claude reel or AI reel? Decide first
Every reel is tagged "Reel (Claude)" or "Reel (AI)" in the Control Room. Higgsfield is not necessary for most reels.
- **Claude reel (default):** explainers, product facts, diagrams, demos, memes, Tiku clip edits, team footage, real product photos. Made with Claude's own pipeline (HTML motion graphics, animated text, real GoMax photos, ffmpeg), Canva, and free AI inserts from **Google Flow** (Veo 3.1, free 50 credits a day, about 10 a Lite clip; runs in the team's Google account in the browser) or Runway's free tier. Normal Calendar approval; this skill's credit gate doesn't apply, but the continuity rules below do.
- **AI reel:** only when the idea needs real-looking people acting and speaking that we can't shoot. Use this whole skill; say in the plan why it needs AI.

## The workflow (never skip a step)
1. **Think with Sharad first.** Before anything goes to Higgsfield, agree the idea, the audience (mason / contractor / architect / dealer / homeowner), the situation, the emotion and the full script. Ask what you need. Thinking is the most important step.
2. **Write the script and shot list as a DOP director** (method below). If the `dop-ad-director` skill is listed, load it too.
3. **Get the script approved in the Control Room's AI Reels tab** (artifact slug 044bc9e0-91b4-4b70-a337-b1a17988074a). Write the whole reel to `aiReels/<id>` with db_write: title, audience, logline, situation, emotion, virality, story, script, shots[] (time, emotion, idea, angle, movement, lens, light, composition, effects, why, model, prompt), model, questions, status "ready", version. Tell Sharad it's waiting there. **Do not call ANY Higgsfield tool for this reel, not even a cost estimate, until `aiApprovals/<id>` exists with decision "yes" and the same version** (only Sharad's account can write it). On "changes", read changeNote and changeAttachments, fix the script, bump the version, set "ready" and wait again.
4. **Only after approval:** quote credits, set status "generating", run the voice test (below), generate the first take straight at 720p as a test and show it, then the rest. Set status "review" with the result.
5. **Assemble in the workspace with ffmpeg:** join the takes, add animated on-screen text, dialogue captions with key words highlighted, motion graphics, real GoMax bags composited in, sound design and an animated logo end card ("GoMax — The Adhesive Makers"). **No music** (Sharad adds Instagram music himself; a tune inside a video only if it truly needs one, at about 3 credits). Export: 1080x1920, x264 high, preset slow, CRF 10-14, upscale with lanczos if a clip is smaller.
6. **Changes after generation:** ask exactly which part changes. Regenerate only that part, then cut and merge it into the existing video here. A single wrong word is fixed with a voice clone (below), never a new video.

## Claude first, Higgsfield last
Higgsfield only makes footage that truly needs AI (real-looking people acting and speaking). Claude does everything else: edit, text, motion graphics, cutaway diagrams, real bag compositing, reused clips, colour, sound design, end card.

## Continuity: scenes must flow, never abrupt (Sharad, 20 Nov)
The Khokhli reel's shots each had a different room, background and light, and each started cold, so it felt like "frame, cut, frame, cut". Never again. A reel can be one scene or several scenes, but it must play as one connected story where people walk in, sit down, react and talk naturally (e.g. the mother hears the boy, walks over and kneels beside him), and every scene change is joined smoothly, never abrupt.
- **Set reference + continuity bible:** make one image of each location (room, floor, doors, props, time of day, light) and pass it in every take of that scene along with each character's reference. Write in the script: room, light, time, wardrobe, props, where each person stands or sits.
- **Fewer, longer takes:** Seedance 2.5 does 4-30 s and costs the same per second, so make 10-15 s takes holding several beats, not 5 s fragments.
- **Chain takes:** start each take from the previous take's last frame (`start_image`), or continue it with `video_extension` (forward).
- **Block every prompt:** who enters from where, who walks to whom, who sits where, eyelines, consistent screen direction, what each person does while the other speaks.
- **Between scenes, a motivated transition written in the shot list:** a character walking out and into the next scene, a match cut (coin on the floor to the tile in the X-ray), a push into an object and out of the next, a sound bridge (next scene's sound starts first), a look or line leading to the next place, or a time cue over a smooth move.
- **Cut on action** (a look, a turn, a gesture, a sound), use J-cuts and L-cuts and reaction shots from the same take. No flashes to hide jumps.
- **Storyboard first:** a still per beat and per transition from the set + character references (cheap image credits), shown in the AI Reels item, checked for matching room, people and light before any video credits.

## Voices and Hindi words: every word right (Sharad, 20 Nov)
- Write every spoken line in Devanagari in the prompt (खोखली, मसाला, छह महीने) with the English in brackets. Spelling: खोखली = khokhli, never khokhi.
- **Speak like a human, not read like a statement (Sharad, 20 Nov).** Every line needs breaks and emotion: breaths, gasps, pauses between ideas, hesitations, a chuckle or giggle where it fits, a beat before the punchline. Write them into every voice prompt as performance directions, e.g. "(gasp) हे राम... (one-second pause while she listens) कौन है?", and use "..." and (pause) marks. In the edit, add or stretch pauses and breaths wherever a take still sounds read out. Check every line for this before sending it to Sharad. Applies to every voice: AI characters, voice-overs, Claude reels.
- **Voice test before video:** say each line once with Seed Audio (0.5 credit); check no word is missing, repeated or slurred and the pace is natural. Swap any word that keeps failing for a simple one that works (e.g. "6 months" for छह महीने).
- **Check every line after video:** compare each line's sound with the expected words (syllables, length). Speech-to-text can't run here, so if in doubt send Sharad the clip to listen before assembling.
- **Fix one wrong word without a new video:** clone the character's own voice from the clip (Seed Audio with the clip as audio reference), say the phrase in Devanagari, speed it to natural pace (clones often come out slow), place it on the lips; slow the picture slightly only if needed.

## Pre-generation gate (set by Sharad, 20 Nov): all must pass before ANY credits
1. **Make exactly the approved script.** If any part can't be done as written (a voice, a character, a line, a shot), STOP and ask Sharad. Never quietly drop or change anything.
2. **On-screen text is always added in the edit** (free, never generated): the hook and key lines as big readable text, as an extra layer on top of the story. Never spend credits on text.
3. **Hook in the first 2 seconds uses all three together:** voice/sound + a reaction + on-screen text.
4. **Every shot carries an emotion** shown by faces, light and pace. Characters can speak their own lines with natural voices where it makes the scene better; that's a creative choice, not a must in every shot, but the result must feel real and good.
5. **No AI narrator** unless Sharad has heard and approved that exact voice.
6. **Characters and set:** a reference image for every recurring person and for the location.
6b. **Continuity plan (with every scene transition) and voice test done** (sections above).
7. **No 480p draft step:** generate straight at the approved resolution (720p default). Seedance 2.5 with audio, per 5 s shot: 720p = 35 credits, 480p = 15, 480p draft + 720p finish = 50, so drafting wastes credits. Use 480p only if Sharad chooses it to save credits (sharpened and upscaled by us, and only if it still looks sharp on a phone).
8. **Self-check after assembly** before showing Sharad: frames, every spoken line heard, text correct, and no cut that feels abrupt.

## Prompt rules (every prompt)
- **NATURAL.** Every expression, gesture, situation, movement, light and sound must look real. No plastic skin, no over-acting, no impossible physics.
- **The situation drives everything after natural.** Fearful moment: light, camera, pace, sound and faces are all fearful. Happy: all happy. Emotional: all emotional. Build the situation first, then the shot.
- Real Indian settings: Haryana / Punjab homes, under-construction sites, real tools, tiles, clothes, dust and daylight.
- Be specific so it works the first time: subject, action, lens, camera move, light direction, what changes over the clip, mood, duration.
- Products only from real GoMax bag photos, composited by Claude in the edit (keep empty floor space in the shot for the bag). Check every frame for garbled bag text. No invented packaging, logos or claims, and no fake customers or testimonials.
- **Never Tiku Talsania** in any AI image, video, voice or lip-sync. His real ad clips are only cut and edited, never generated.
- **End every prompt pack with the model to use and why** (for example "Seedance 2.5: realistic human motion", "Kling 3.0: multi-shot / stylised", "Veo 3.1: lighting and environment realism, 8 s max"). Check the model list the Higgsfield MCP gives at run time; names change.
- **Resolution:** 720p by default. 480p only if Sharad chooses it and it still looks sharp after export. Never post a blurry clip.
- Log every generation in `05-post-log.md`: model, resolution, seconds, credits, usable yes/no. If one fails, note why in `06-what-works.md` so the mistake isn't repeated.

## DOP director method (from Sharad's dop-ad-director skill)
Think like a Cannes-winning director of photography. Never a boring or default shot.

**Step 0, extract the brief (silently):** product, genre, target emotion (fear, curiosity, desire, love, trust, urgency, joy, aspiration, rebellion), audience, scene function (hook 0-3 s / build / transition / climax / product reveal / emotional close), tone, duration (default 15-30 s). State assumptions if the brief is thin.

**Step 1, for each shot:** the core emotion the viewer must feel, the character's mindset, the scene's purpose, the contrast opportunity (dark/light, still/motion, macro/wide, silence/sound), and how the camera serves the product without feeling like a product shot.

**Step 2, the toolkit:**
- Angles: low (power), high (vulnerability), top shot (graphic), worm's eye, Dutch tilt (tension), POV, reverse POV, ECU, wide; creative: inside-object POV (inside the bag, under a tile), reflection (wet floor, glossy tile), through-obstruction, frame-within-frame, floor-level tracking, ceiling angle, overhead rotation.
- Lens: 14-24 mm dramatic / immersive, 35 mm natural, 50 mm honest, 85 mm emotional portrait, 100-200 mm compression and voyeur; macro for texture (adhesive ridges, grout sparkle); shallow depth for emotion, deep focus for environment.
- Movement: slow push-in (tension), pull-out (reveal), dolly zoom, handheld (raw), steadicam, tracking, whip pan, crane, 360 orbit (hero), static (weight), snap zoom, rack focus, hyperlapse.
- Light: low key, high key, backlight, rim, practical, hard, soft, colour (navy / coral brand wash), motivated, single source.
- Composition: thirds, symmetry, leading lines (tile joints!), negative space, layered depth, centre framing, diagonal.
- Effects, max 1-3 per shot and only to serve the emotion: speed ramp, freeze frame, match cut, dust particles, light rays, film grain, bloom, reflection.

**Step 4, sequence:** Hook 0-3 s (stop the scroll: ECU, unexpected angle, motion or dead silence) > Build 3-10 s (push-in, atmosphere) > Climax 10-15 s (orbit, freeze, speed ramp, bold cut) > Close (static hold, product, brand line). Consecutive shots must look different.

**Step 5, output each shot as:** Scene emotion · Shot idea · Camera angle (and why) · Movement · Lens · Lighting · Composition · Effects (and why) · Why this is powerful. Then the Higgsfield prompt for that shot, the duration, and the model to use.

**Step 6, quality gate before showing any shot:** Is the angle unexpected or justified? Does it serve this emotion? Is there one thing a generic DOP would miss? Does the product feel elevated? Is it natural and true to the situation? If not, rework it before showing.

**Never (unless subverting):** plain eye-level talking head, static product on a table, purposeless walk-away, flat over-shoulder dialogue, drone opener with no edit point, product dissolving to white.

## Output to Sharad
1. Concept + audience + situation + emotion (3 lines).
2. Script (Hinglish, timed) and the DOP shot list.
3. Credit estimate and recommended model per shot.
4. "It's in the Control Room's AI Reels tab. Approve it there, or request changes by voice or text." Generate only after the approval exists.