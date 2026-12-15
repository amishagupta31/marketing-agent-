# 13. Mistakes we made, and the rule that stops each one

Every GoMax run reads this before making or changing anything. Each line is a real mistake from the first week (18–20 Nov 2026), followed by the rule. Add new ones at the top of the right section, same day.

**Update the rules every time (Sharad, 24 Nov):** every piece of feedback, approval or complaint from Sharad becomes a line here (or in doc 18 for looks) the same day, before the work continues. No feedback lives only in a chat.

## THE ONE GOAL (Sharad, 21 Nov): virality, followers, reach
GoMax is not making content to sell a product today. The only goal: **go viral, gain followers, and make as many masons, contractors, architects and homeowners as possible know GoMax.** Before making anything, run this gate in your head, every single time:
1. **Would a mistri, contractor or architect send this to someone?** If not, it's "normal content". Don't make it; make it funnier, more surprising or more useful.
2. **Does second 1 stop the scroll?** (face, shock, question, sound)
3. **Does it feel like GoMax?** Real logo, navy and coral, the "GoMax — The Adhesive Makers" end card. A borrowed look (newspaper, meme, talking veggies) must still carry the GoMax name and colours in the masthead or title.
4. **Is it a series, a game or a character people come back for?**
5. **Can a voice, a character or a game make it better?** If yes, suggest it to Sharad (he can link other tools if Higgsfield is too costly).
Don't restrict the formats: funny and non-funny, small clips, random stories that aren't tied to the day's post, talking-object (onion / tomato / tile / cement) dramas if people love them. Whatever gets reach.

**Karnal (21 Nov, final):** don't put "Karnal" or "Karnal & Germany" on posts by default. Only when the content itself needs the place (e.g. "Karnal mein bana"), write it as "Karnal & Germany". (I first added it everywhere; Sharad said no, take care going forward.)

**Instagram research (23 Nov):** Sharad will share many screenshots of how others market and go viral. What people claim on Instagram may or may not be true. Claude is the judge: keep what's backed by evidence or our own numbers, and say plainly when a claim is doubtful.

**Tell before you make (23 Nov):** before generating anything (any tool, even free credits), tell Sharad in a few lines what it is, which tool, and the cost, then wait for his yes.

**Virality first (24 Nov):** every post starts from a live trend/format with a proof link, copying its exact mechanic (model: the Pankha fan reel). The Viral Scout runs daily; every post carries a virality score; under 6/10 doesn't reach Sharad.

**Make everything that's free, straight away (24 Nov):** when Sharad says "make all the posts possible", make every item that is free (code, ffmpeg, Flow images at 0 credits) without asking again; only paid generation (video credits) waits for a quote and a yes.

## Before you send anything: the 9-point check
1. **Did I change only what Sharad asked?** Compare the new version with the previous one side by side. Anything that changed and wasn't asked = undo it.
2. **Is anything worse than the last version?** Lost sound, lost line, lost laugh, lost a design he liked. If yes, fix it before sending.
3. **Every Hindi word right?** Read every on-screen word letter by letter. For voice, run speech-to-text phrase by phrase (method in doc 12).
4. **Script words untouched?** No added words (we added "अब"), no dropped words (we dropped "तड़क").
5. **Sync:** every line starts just after its own visual (about 0.2 s after the cut), never before.
6. **No dead gaps:** no slide or shot holds longer than it needs.
7. **Frames looked at:** check 3–4 full-size frames (start, busiest, end) before sending.
8. **Files open and play:** the right size, the right length, under 20 MB for the Control Room.
9. **GoMax is visible; no "Karnal" added unless the content needs it (then "Karnal & Germany").**

## Changing things
- **Studio tab (22 Nov):** Sharad shared a creator's reel to show how neatly her tool is organised (sidebar, Preview / Files / History, numbered slides). I built a brand-new "Studio" tab next to everything else. He wanted that organisation applied to the Control Room we already had, not one more tab.
  **Rule: a reference Sharad shares is a pattern to apply to what exists, not a new feature to add. If it isn't clear what he likes about it, ask in one line first.**
- **Dealer Sunday, 22 Nov (posted late, from the phone):** approved at 6:58 pm for 7:30 pm with no posting plan, and the Instagram connection in Windsor had silently dropped. Found out only at 8:15 pm.
  **Rule: check the Windsor Instagram connection every morning (get_connectors). The moment a same-day approval lands, post or schedule it straight away and confirm in one line.**
- **Bag Code carousel, 21 Nov (missed the 7:30 pm slot):** Sharad had approved v3 at 2:10 pm. At 2:49 pm he asked for "Karnal & Germany" everywhere. I made v4, which cancelled the approval, and I didn't tell him it needed one more tap before 7:30 or who would post it (it needed the phone for Instagram music). The post didn't go out.
  **Rule: if a change reopens an approved post on posting day, tell Sharad straight away in one line: "v_N needs your Approve again before <time>, and <who> posts it." Every approved post needs a posting plan (Claude scheduled task, or phone person with a reminder) set the same day.**
- **Stories v2 (20 Nov):** Sharad asked for two small changes: remove "आज 7:30 PM" and add "थोड़ी देर में सही जवाब". I redesigned all four frames, changed the fonts, and switched the Hinglish to all-Hindi script. He liked the original look.
  **Rule: change only what is asked. If you think something else should change, write it as a suggestion and wait for his yes. Never redesign without being asked.**
- **"Something feels off, I can't tell what"** is not a licence to rebuild. Make the asked changes. List your suspicions as suggestions, and change nothing until he picks one.
- **Khokhli v6 (19 Nov):** to remove clutter I also removed the THUK burst and the bag thud, which he liked.
  **Rule: when cleaning up, keep everything he praised. Ask if unsure.**
- **When Sharad says stop ("don't generate, crop it"), stop that second.** One extra take was generated after he said so.

## Design
- **Not professional (24 Nov):** the first batch (covers in heavy all-caps Dela Gothic, P20 carousel with a mustard sunburst and halftone, stories with grids, dashed borders and chips, Test Match with a fake "THIRD UMPIRE" TV screen, "SWIPE →" and "LINE 1/5" labels) was rejected: "make better, cleaner, professional content, covers also professional". **Rule: every visual follows the GoMax Pro style (doc 18): calm, premium, one idea per frame, one clean font, real photos large, coral on one word only. When changing a look, show a small sample first, then roll out.**
- **Covers (24 Nov):** every reel gets a cover in the doc 18 template (series label + episode, 2-line title, logo same spot, inside the 3:4 grid crop). Sharad approves covers in the Cover tab.
- **Control Room redesign (24 Nov):** shipped a layout that broke at laptop width (squeezed post page, sideways scroll, tabs hidden) because it was never looked at on screen. **Rule: check every Control Room change at ~1280 px and phone width before calling it done; size panels by their own width (container queries).** Sharad liked the old warm look but wanted it cleaner: keep the brand feel, remove clutter.
- **Control Room clicks/scroll (24 Nov):** opening a reel reset the type filter to All; every live update redrew the page, losing taps mid-press, restarting videos and jumping the scroll. **Rule: a click never changes a filter the person set; live updates redraw only when data changed and never during a tap, an open menu or a playing video; scroll positions are kept.**
- **Test before telling Sharad it works (2 Dec):** run `node scripts/test/ui-test.js` (needs jsdom and a data.json snapshot from `sb_query`) after every Control Room change. It draws every tab for every client and clicks the main controls; it must say NO ERRORS and show no GoMax data on other clients.
- **Blank Control Room (2 Dec):** a find-and-replace turned the account filter into a function that called itself; picking any account froze the page blank. **Rule: after any bulk find-and-replace in the page, re-read every replaced line; run the page logic once with each filter value before shipping.**
- **Control Room review (26 Nov):** a code review found 15 more: a new to-do didn't appear (updates dropped while a box had focus), phone Back jumped to the top or left the site, tab clicks lost on heartbeat redraws, stale data after the phone slept, picked files and typed text wiped by redraws, pausing a video reset it, Paused posts flipped the Archived view, cover vs post change mix-up, mic state/keyboard on iPhone. All fixed. **Rule: redraws are delayed, never dropped; never rebuild what didn't change; keep every form value, file choice, video position and scroll across redraws; phone Back must close the open post.**
- **Control Room (23 Nov):** too text-heavy and too many tabs (10). Now 6 tabs, with long text folded behind taps. **Rule: when adding to the Control Room, add to an existing tab and keep text short; hide detail behind a tap.**
- **Galti Pakdo "The Mistri Times" (21 Nov):** a good look, but GoMax was missing (plain newspaper masthead, red accent, no logo). Sharad: it didn't feel like GoMax. **Rule: every borrowed look carries GoMax in the title ("The GoMax Mistri Times"), the real logo and the navy/coral colours.**
- GoMax's look that works: Hinglish mix (Hindi headline in Rozha One, Roman Hinglish lines, Dela Gothic for big words, Space Mono chips), navy and coral, real bag photos. Keep it.
- Don't put fixed times ("आज 7:30 PM") on designs. Posting times slip, so put the time in the countdown sticker or the caption instead.
- Premium means minimal: no boxes, markers, stamps or pop sounds on every line (Khokhli v6 was cluttered).
- Overlay PNGs must be screenshotted with a transparent background (omit_background), or they come out white.

## Reels and video
- **Pankha role names (24 Nov):** v4 removed the role tags; Sharad wants them: "add the name, like mistri, then thekedaar". v6 shows "1 Mistri, 2 Thekedaar, 3 Architect, 4 Ghar wale", numbered to match the end card's "comment 1, 2, 3 ya 4". **Rule: in role/character trend reels, name each role on screen, numbered when there's a comment game.** Audio is added later by Sharad.
- **Tiku Ep 1 v1 "feels half way" (24 Nov):** a 12.5 s cut from the middle of his ad started and ended mid-thought. **Rule: a clip from real footage must start at the start of a thought and end on a payoff (laugh, punchline, product moment). Find sentence boundaries first (silences, captions, transcript).**
- **Tiku v3, wrong fix (24 Nov):** Sharad liked v1's full-screen portrait look; "half way" meant it ENDED mid-thought. I changed the framing to a boxed landscape layout, which he disliked ("the old portrait one was so good, what did you do"). **Rule: when Sharad says something feels off, fix only that thing; keep every part he liked. If unsure which part he means, ask one line first.** v4: portrait as before, his complete lines ("Ek baar GoMax lag gaya… koi stress nahi hai") with captions of his real words (whisper-cpp transcript), then bag card and end card.
- **Pankha v1 (23 Nov): the fan stood still.** Each photo had its own frozen fan and I only added a blade wipe at the cuts. In the original trend the fan spins the whole time and he changes exactly as a blade passes over him. **Rule: before building a trend, watch the original and list what moves and what triggers each change; copy that mechanic exactly. For the fan trend: remove the fan from the photos, draw one spinning fan on top, and swap the outfit along the blade's edge (render_v2.py in /cr/fan).**
- **Fan trend in Google Flow (23 Nov):** one 8 s Veo 3.1 Lite clip asked for 4 looks with blade-wipe changes. Both versions mixed the props, morphed instead of wiping, and changed the man's face; one lost the fan at the end. **Rule: AI video can't do several clean outfit changes in one clip. Make each look as a separate still (free in Flow) or shoot it for real, then build the transitions in the edit.**
- **Khokhli v1:** the concept was missed. Read the brief and script again before building.
- **Scenes must flow:** scene 1 and scene 2 of Khokhli weren't connected and the cut was abrupt. One story with connected scenes, and a transition on every cut.
- **Lines cut off:** the boy's "khokhli hai" was lost at the clip end and under a crossfade. Put dialogue on its own audio track (L-cut) and check the last word of every line.
- **Reel 1:** the real voice came before its visual because lines were placed by guessed timing. Detect the scene cuts and start each line about 0.2 s after its cut.
- **Reel 1:** the P10 slide held too long. Trim holds to what the line needs.
- **File too big (477 MB):** grain plus CRF 14. Use CRF 18 -tune grain; the Control Room copy is CRF 21–22 with maxrate 4M.

## Voices and Hindi
- Wrong words we shipped or nearly shipped: "masala" said wrong (मसाला), "khokli khokli khokli" repeated, "6 महीने" garbled (fixed by saying "six months").
  **Rule: speech-to-text every phrase before Sharad hears it.**
- Robotic voices: no breaks, laughs or emotion. Voices must sound like people chatting, not a speech.
- Pauses go between thoughts, never inside a sentence, and their lengths vary. v2 had a "(pause)" inside sentences and every pause the same 0.8 s.
- Lines too slow (34–44 s). Use speech_rate +15 to +25 and "chatting, not a speech".
- Compare each new voice take with the previous one, and keep the best parts of each. v1 had better emotion than v2.

## Credits (Higgsfield / Runway / Google Flow)
- **Google Flow agent panel, 25 Nov:** I asked the new Flow chat agent (right-hand panel) for *images* with a reference photo attached via "Add to prompt". It made Veo *videos* instead and used up the rest of the day's free credits. **Rule: for images, never use the Flow agent panel. Use the bottom prompt bar with the settings set to Image + Nano Banana and check it says "0 credits" before pressing Start. For video, check the credit number on screen matches what Sharad approved.**
- **Google Flow, 23 Nov:** I started a 20-credit test (free daily credits) before telling Sharad what it was. **Rule: say what, which tool and how many credits first; generate only after his yes.**
- About 400 Higgsfield credits went on takes with wrong words and broken continuity.
  **Rules:**
  - Nothing goes to Higgsfield until the script is approved in the Control Room (Content → AI reels).
  - Make the voice elsewhere (real person, ElevenLabs or Sarvam) and use Higgsfield only for video.
  - Quote the cost first.
  - Get it right in one go.
- Higgsfield is **paused** by Sharad until he says go. Google Flow (50 free credits a day, signed in on Sharad's Mac in the Claude desktop browser) is the free option.

## Replies from the Control Room
- **Slow chat replies (24 Nov):** Sharad's messages sat on "Claude is on it…" for over an hour: ⚡ Instant was never switched on (no GitHub dispatch token) and GitHub ran the 2-hourly watcher late. **Rule: whenever a Claude session is open on the Mac, check `cr.py pending` at the start and after every task and answer it directly; keep reminding until ⚡ Instant is set up (`bash scripts/setup-instant.sh`).**

## Posting and tracking (from 20 Nov, first story and reel day)
- Nothing is posted without Sharad's approval of that exact version, song included.
- After anything goes live, track it. **Stories disappear from Instagram's numbers after 24 hours,** so story numbers must be pulled the same day.
  - Stories: reach, views, taps forward, exits, replies, shares, quiz taps.
  - Reels and posts: views, reach, skip rate, average watch time, saves, shares, comments, follows.
  - Read the comments: do people like it or not?
- Report to Sharad in plain words: what worked, what didn't, and what we change next time. Log it in 05-post-log.md.

## Follow-ups (25 Nov)
- Galti Pakdo Ep 1 promised "Kal answer pin karenge" but no task was made to pin the 3rd answer. Rule: any promise in a post (pin answer, part 2, DM, poll result) becomes a `followUps` entry on the post + a dated task for Sharad with the exact text, made when the post is made. Main agent checks follow-ups every run (agents/_common.md).

## Tech
- The Control Room is published by several sessions. On a 409 conflict, retry with the live version and never republish an old index.html.
- db_write needs ifVersion; on a mismatch, read again and retry.
- Control Room collections: posts (now also hold `hooks`, `picked`, `messages`), aiReels, ideas, reports, tasks, growth (MASLA board), agents, approvals/aiApprovals/fixApprovals (owner only). The old `studio` collection is gone.

## Voice lines cut off (Khokhli v10, 28 Nov)
- The boy's line stopped after "Mumma": I cut the original audio using transcript times that were relative to an extract starting at 1.7 s, not to the clip. Rule: transcript/word times are relative to the file you sent; add the extract's start offset before cutting.
- Rule (automatic): before any reel is sent, run `python3 scripts/qa/voice_check.py <video> <lines.json>` (one entry per spoken line: name, start, file, shot_end, min_dur). It fails if a line is mostly silent or shorter than expected (cut-off words), if the video is quiet in that window, if a line runs past its shot, or if lines overlap. A FAIL means fix it, never send it.

## Brand Story v1 was "very very broken" (3 Dec 2026)
What went wrong: I only ran the audio voice check and never watched the video shot by shot. It was narration over unrelated B-roll with no real conversations, Bade Bhaiya's face changed from shot to shot, one clip was reused twice, word cards overlapped, and the ending showed Bade Bhaiya smiling.
Rules from now on:
- Story videos are told through conversations: two or more characters in the same frame talking to each other. Narration only for a short montage.
- Lock the cast: make one reference photo per character and use it as the image reference for every start frame. Check faces side by side before making video.
- After lip-sync generation, check each clip's own audio against the voice file (`scripts/render/brandstory_v2/wordcheck.py`). Where words are missing, lay the clean ElevenLabs line over it, timed with `dub.py`.
- Before sending, an independent checker agent (one that didn't make the video) reviews every shot against the script and the client's past complaints. Not sent until it says ready, or every remaining issue is listed for Sharad.
- No clip appears twice in one part. Word cards switch hard, never crossfade into each other.


## Reels built product-first, with no single goal (Sharad, 4 Dec)
Numbers to 21 Nov: 84–87% skip in 3 s, 0 saves, 0 comments, followers flat. Rule: every script follows doc 20: one goal → text + verbal hook from the audience's own problem in 0–1.5 s → value → one solution → ONE CTA matched to the goal. No logo or product before second 2. Log 24 h / 72 h numbers for every post (link required) or we can't learn.


## Videos never asked people to share, save or comment (Sharad, 10 Dec)
Reels got views but no saves, shares or comments. Rule: doc 21. Every reel builds in a save moment, share arrows and a comment game. Designs must be clean, minimal and premium (doc 22).

## 10 Dec 2026: no auto-posting
Sanidhi said "no auto posting". Do not build or turn on the publish scheduler (publish.yml / cron to api/ig?action=due). Posting only by a person: phone, or "Post now" in the Control Room after Approve.

## 10 Dec 2026: Control Room out of date / bugs (Sanidhi: "many bugs, fix all")
- The calendar placed posts on the PLANNED day, so a reel posted 5 Dec showed on 30 Nov. Posted items now show on `postedOn` (real day). **When marking something posted, write `postedOn: YYYY-MM-DD` (the real Instagram day).**
- The header showed 866 followers because it read the old goal record. It now shows the newest count from `growth/stats.followers`. **Every new follower count goes into growth/stats.followers.** Real upload day: `postedDate` (from the Instagram sync) wins over `postedOn`.
- 31 plans whose date passed were never made and cluttered every tab; 4 ideas showed "In progress" for 16 days with nothing made. **Weekly: archive passed plans, move unposted ready work to the next free days, never leave an idea in "making" without work happening.**
- 13 code bugs fixed (stale approvals overriding archived/changes, cover approvals of posted posts in the Inbox, "script" AI reels invisible, ideas with odd status invisible, idea box not clearing → duplicates, series filter kept across clients, "Make it" re-sent on "On it", search counts, "Date passed" hiding "Needs review", image thumbnails, follower chart guards).
- **Test Match reel not understood; reels without voice; repeats (Sanidhi, 10 Dec):** the Test Match reel used a cricket third-umpire game to explain C2TE, two ideas deep, so nobody got it. It also repeated the bag-code topic for the 4th time. **Rule 24: every reel has a voice, one message understood in one watch, check the posted-topics register before making anything.**
- **Design rejected (10 Dec):** "yeh sab nahi achha lag raha, make good things and good designs" about the flat navy end card + plain gradient text. New standard: sticker style v2 (doc 22, scripts/render/sticker/).


## Covers looked kiddish (Sharad, 10 Dec)
Heavy rounded fonts, gradient big words, cartoon illustrations and stickers read as kiddish. Rule: covers and posts follow the Asian Paints look in doc 23 v6 (full-bleed real photo + Playfair serif + spaced caps + paint-chip cards).

## Voice-over didn't match the on-screen text (Sharad, 10 Dec)
The girl's voice said different words from the stickers/subtitles, at different times. Sharad: "every time I have to tell you this". Rule, for every reel with a voice-over, every Claude and every agent:
1. **The voice says the on-screen text word for word.** Read each sticker from the frames first (grab a frame per sticker). Make a table: start time, end time, exact text. The script IS that table. No extra lines, no rewording. Fillers ("chalo", "na") only if they are on screen too.
2. **Each line starts when its sticker appears** (+0.1–0.2 s) and ends before the next sticker. If a line is too long for its slot, shorten the sticker AND the line together, or speed it up at most 1.12×. Never let the voice run behind the picture.
3. **Generate one take with all lines split by [long pause]**, split at the silences, check the count matches the table, then place each line at its sticker time.
4. **Check before sending:** transcribe the final mix (ElevenLabs transcribe) and compare it line by line with the sticker table. Any mismatch → fix before Sharad sees it.
5. **Sound human, not AI:** casual Hinglish delivery (ElevenLabs v4, chatty young voice like "Neerja M", tags like [casually]), natural pace, light room feel, never a formal announcer voice.
6. **Voice on top (Sharad, 10 Dec):** background audio and SFX stay low. Bed at about 0.12, SFX about 0.3, voice compressed and loud, strong ducking. Voice must sit about 10 dB above the bed. Script: `scripts/render/voiceover_mix.py`. Product codes are always said in full: "P10, P40, P100" (write "P ten, P forty, P hundred" in the TTS text so none get dropped).

## Cover text not readable in the grid (Sharad, 10 Dec, phone screenshot)
The factory cover's thin serif text sat at the bottom over a bright, busy photo: on the phone grid it was unreadable, the logo was invisible, and the view count covered it. Rule for every cover:
1. Put all text and the logo inside the grid crop (1080x1440, centred: y 240–1680), never in the bottom 300 px (the view count sits there).
2. Darken the photo (about brightness 0.55 + navy scrim) so white text has strong contrast. The headline is at least 200 px Bodoni bold, the logo at least 90 px tall.
3. Check it at phone-grid size (390 px wide crop) before sending. If you can't read it in one second, it fails.
Template: `scripts/render/covers/f10.html`.

## Every reel must have audio (Sharad, 11 Dec)
No silent reels, no silent gaps (Tiku Ep 3 had a silent stretch). Every reel gets a voice-over (ElevenLabs, voice = sticker text) and/or SFX and real ambient sound, plus a trending IG song added at posting. Also: never show a dealer's identity. Crop GPS-camera stamps (addresses) and leave out dealer shop boards, because competitors would use it. Real photos and videos beat AI. Engine: `scripts/render/reelengine/` (reel.py + st.html, specs from specs.py).
- **Free Hindi voice licence (13 Dec):** Galti 3 v2 used the Piper voice "pratham", whose licence is CC BY-NC-SA (non-commercial); replaced in v3. **Rule: check a voice model's licence before using it in any GoMax post. Allowed free voices: Kokoro `hf_beta` (female, Apache 2.0, kokoro-onnx; use this by default) and Piper `hi_IN-rohan-medium` (IIT Madras Indic TTS licence, royalty-free, commercial OK). Not allowed: `pratham`, `priyamvada` (non-commercial).** Setup: `pip install piper-tts`, voices from the sherpa-onnx `tts-models` GitHub release; word check with the offline Whisper in `/home/claude/asr/stt.py`.
- **Control Room froze in YouTube/WhatsApp mode (15 Dec):** Claude wrote `youtube.date` / `whatsapp.date` instead of `plan` on 4 posts; the calendar's day loop ran forever, so nothing could be clicked. Fixed the code (falls back to `date`, ignores bad keys, loop capped) and the data. **Rule: the scheduled day is always `plan` (YYYY-MM-DD); `date` only means the day it was actually uploaded/sent. Before pushing a page change or new post shapes, run the local click test with live data (`data/export` via an `export` inbox op) in all three platform modes.**
