---
name: "gomax-ig-create"
description: "Make a GoMax Instagram or Facebook item (reel, carousel, story set, Threads post, broadcast message, Tiku clip, caption, alt text) in GoMax's Hinglish voice for one of five audiences, checked before Sharad sees it."
---

# GoMax: create a post

Adapted from github.com/Jakeschincariol/instagram-agent-skill (ig-reel, ig-carousel, ig-caption, ig-human, MIT).

## Before writing
1. Read the GoMax Content Agent project docs: playbook `12-playbook-formats-audiences-ai-video.md`, brand guide, voice profile, creative lab, current week plan, post log. Decide the one target audience (mason, contractor, architect/designer, dealer or homeowner) and write the hook for that one person. Never invent numbers, customers or test results. Only use claims in the brand guide. Where a number is missing, write {{number from Sharad}}.
2. Get the tools: `git clone https://github.com/Jakeschincariol/instagram-agent-skill.git /tmp/ig` (skip if /tmp/ig exists).
3. Assets: Google Drive folder `GoMax Instagram/01 Brand Assets` (logo, product bags, ambassador, site and application videos). Use the real logo and real bags, never AI packaging.

## Reel (15 to 45 seconds)
- ALSO apply doc 21 (save moment, share arrows, comment game in every video) and doc 22 (clean, minimal, premium).
- FIRST apply `docs/playbooks/20-reel-script-framework.md`: write the ONE goal (followers/comments/saves/shares/leads) at the top; pick one audience and one item from `docs/brands/gomax-audience-research.md` (their problem + their words); HOOK = on-screen text hook + spoken/sound hook together in 0–1.5 s; VALUE (make them feel understood) → SOLUTION (one clear action, product as the tool) → exactly ONE CTA matched to the goal. Run the doc 20 gate before showing Sharad.
- VISUAL HOOK FIRST (Sharad, 27 Nov): every video opens with a visual hook in 0–1.5 s from the list in `docs/rules/19-visual-hook.md`, on top of the voice and text hook. No visual hook = not sent.
- Shape: HOOK 0-2s (spoken line and on-screen line written separately) > STAKE to 7s > one idea per beat, frame changes every beat > PAYOFF and one ask > last line echoes a hook word so it loops.
- Write 3 hooks from 3 different formulas in /tmp/ig/skills/ig-reel/hooks.json. Score the English version: `python3 /tmp/ig/skills/ig-reel/hookscore.py hooks.txt`. Use the top one if it scores 50 or more, then write it in Hinglish with the same structure. The scorer is English-tuned, so don't score the Hinglish line.
- Time it: `python3 /tmp/ig/skills/ig-reel/beats.py script.txt --target 30 --wpm 160`. Fix any hook over 3s or beat over 4s.
- On-screen cards: 6 words max. Keep them in the safe zone of a 1080x1920 frame (y 230 to 1440, right 230px clear). Burn in captions.
- If footage exists in Drive, cut the reel (ffmpeg, H.264 -preset veryfast). Otherwise write a shot list for the site team.

## Carousel (6 to 10 slides, 1080x1350)
COVER (6 words, big) > STAKE (works as a second cover) > one idea per slide (3-7 word headline, at most 25 words) > RECAP (screenshot slide) > one CTA. Number the slides, put the handle on every slide, navy and coral brand colours, text at least 32px. Get Sharad to approve the copy first, then design in Canva and export PNGs.

## Story set (daily, 1080x1920)
3-5 frames: hook frame > value or behind-the-scenes > proof or reshare of today's reel > interactive sticker (poll / quiz / slider / Add Yours) at frame 4 > CTA (link sticker to WhatsApp, or "comment DEALER"). Text in the safe zone, big and short. Mirror to Facebook stories.

## Threads, broadcast channel, Notes, Instants
- Threads: 1-3 short lines, an opinion, tip or poll; same voice, no hashtag stuffing.
- Broadcast channel: tip, product news or poll for followers.
- Notes: 60 characters max.
- Instants: the team takes a real photo in the app (dispatch, lab, site); you give them the caption idea only.

## Tiku ji clips
Cut and crop only from GoMax's real Tiku ad videos in Drive: 9:16 reframe, text card before and after, burned-in captions, product card, end card. Never AI, never re-splice his words into new sentences, never put new claims in his mouth.

## AI video
Any Higgsfield video goes through skill `gomax-higgsfield-video` (script FINAL from Sharad before any generation).

## Dec learnings (doc 25)
Before any reel read `docs/rules/25-reel-learnings-dec.md`: audio with power (beat bed + impacts + voice), 18–22 s, real footage first, hide dealer identity, vary typography per reel, one keyword CTA, then run a reviewer agent and fix before Sharad sees it. Engine: `scripts/render/reelengine/`.

## Voice-over (any reel with narration)
Follow doc 13 "Voice-over didn't match the on-screen text": the voice says the sticker text word for word, each line starts when its sticker appears, transcribe the final mix and compare with the sticker table before Sharad sees it. Human, casual voice (ElevenLabs v4), never an announcer.

## Caption
- Job A (reel): the video is the hook, so the caption gives context, search words and the ask. Job B (carousel or photo): line 1 is the hook, under 125 characters, ending on a cliff.
- One ask (save / comment a keyword like DEALER or TILE / DM). At most 5 specific hashtags at the bottom, always including #gomax. No links in the caption. Put the search phrase (e.g. "tile adhesive", "epoxy grout") in a normal sentence.
- Write alt text for carousels and images.

## Checks (always)
1. `python3 /tmp/ig/skills/ig-human/humanize.py draft.txt -o clean.txt --report`, then rewrite any flagged structures by hand.
2. `python3 /tmp/ig/skills/ig-human/detect.py clean.txt`. VOICE is English-tuned, so a low VOICE score on Hinglish is expected. Everything else must pass.
3. `python3 /tmp/ig/skills/ig-caption/caption.py clean.txt --keywords "<search phrase>"`. Fix every FAIL. The checker doesn't recognise Hindi asks, so check those by eye.

## Output
Export at high quality (reels: 2x frames downscaled to 1080x1920, CRF 10; images 2160x2700 JPEG q95). Save the files to Drive `03 Drafts - Awaiting Approval` as YYYY-MM-DD_format_topic and put the item in the GoMax Marketing Control Room (artifact slug 044bc9e0-91b4-4b70-a337-b1a17988074a) with format and audience. Show Sharad the preview, the caption in a copy block and a short receipt (hook formula and score, length, checker verdicts), then: "Reply YES to post, or tell me what to change." Never post without his YES for that post (chat YES or his Approve in the Control Room).