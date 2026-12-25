-- Restore the 3 history lines that scripts/cr.py truncated off posts/2026-11-30-reel-galti2 on 18 Dec 2026.
-- NOT RUN. Requires Sharad's approval. Read docs/auth/REMEDIATION_PLAN.md first.
--
-- PREREQUISITE: the 20-entry cap in scripts/cr.py (lines 104, 151) must already be raised to 30,
-- or the next agent write truncates these lines away again.
--
-- This touches data->'history' and nothing else: doc_merge is `data = data || patch`, a single-key
-- merge, not a document replacement. Every other field, and the 20 entries live today, are untouched.
-- The three restored entries go back at the front, in their original order.

begin;

-- Guard: stop unless the document is in exactly the state this patch was built for.
do $$
declare n int;
begin
  select jsonb_array_length(data->'history') into n
  from public.docs where collection = 'posts' and id = '2026-11-30-reel-galti2';
  if n is distinct from 20 then
    raise exception 'history is % entries, expected 20 - rebuild the patch before running this', n;
  end if;
end $$;

select public.doc_merge('posts', '2026-11-30-reel-galti2', jsonb_build_object('history', $hist$[
  {"by": "GoMax / Sharad", "what": "Sharad picked hook 1: Is kitchen mein 3 galtiyan hain. Tum kitni pakdoge? (curiosity)", "when": "3 Dec, 11:12 am"},
  {"by": "Claude", "what": "v3 (Sharad 3 Dec): female voice; GoMax named on answers + logo on cards; cards no longer overlap the header. 38 s. Needs your Approve.", "when": "04 Dec, 01:36 AM IST"},
  {"by": "Reviewer", "what": "Reviewed v3: needs fix, 5 virality gate answers + named visual hook missing.", "when": "04 Dec, 10:40 AM IST"},
  {"by": "watcher", "what": "v3 gate fixed: 5 gate answers written (send-worthy, 1-sec hook, feels like GoMax, series, voice); stale 'kitchen image not made yet' removed; visual hook named in why (frame 0 still to check). Still changes, not sent until Main confirms the hook and the status is set to ready.", "when": "04 Dec, 12:47 PM IST"},
  {"by": "watcher", "what": "Watcher: frame 0 checked (full size). Opens on the real kitchen with a loose tile popping out of the wall (visual hook, doc 19), hook text 'Is kitchen mein 3 galtiyan hain' on screen by 1.2 s. Still changes until Main confirms and sets ready.", "when": "05 Dec, 12:59 AM IST"},
  {"by": "GoMax / Sharad", "what": "Approved by Sharad (v3)", "when": "5 Dec at 7:19 PM"},
  {"by": "Main agent", "what": "Approved, date past: Team task added to post from the phone.", "when": "07 Dec, 06:40 PM IST"},
  {"by": "Claude", "what": "Went out on Instagram 5 Dec: 1,380 views, 13 likes, 0 comments (read 10 Dec)", "when": "10 Dec, 01:23 PM IST"},
  {"by": "Claude", "what": "Live on Instagram 2026-12-05: 1199 views, 1091 reach, 1 saves, 1 shares, 53% skipped in 3 s (Windsor Instagram, pulled 10 Dec 2026 1:45 pm IST).", "when": "10 Dec, 01:48 PM IST"},
  {"by": "Claude", "what": "Cover v2 (clean minimal grid style). Needs your Approve.", "when": "10 Dec, 03:00 PM IST"},
  {"by": "Claude", "what": "Cover v3 (arch window + Unsplash interior). Needs your Approve.", "when": "10 Dec, 04:03 PM IST"},
  {"by": "Claude", "what": "Cover v4 (own design per series, same inside a series). Needs your Approve.", "when": "10 Dec, 04:05 PM IST"},
  {"by": "Claude", "what": "Cover v5 (editorial full-bleed). Choose v4 or v5 and Approve.", "when": "10 Dec, 04:25 PM IST"},
  {"by": "Claude", "what": "Cover v6 (Asian Paints style; v5 called kiddish by Sharad). Needs your Approve.", "when": "10 Dec, 04:31 PM IST"},
  {"by": "Claude", "what": "Cover v7 (premium layered composition + hook). Needs your Approve.", "when": "10 Dec, 06:22 PM IST"},
  {"by": "Claude", "what": "Final cover picked from all versions (one look per series). Needs your Approve.", "when": "10 Dec, 06:24 PM IST"},
  {"by": "Claude", "what": "Final cover picked from all versions (one look per series). Needs your Approve.", "when": "10 Dec, 06:25 PM IST"},
  {"by": "Claude", "what": "Cover v8 (v6 look + Tiku Ep1/Ep2 look + new Tau + bathroom/kitchen highlight). Needs your Approve.", "when": "10 Dec, 06:42 PM IST"},
  {"by": "Claude", "what": "Cover v10: readable on the grid (big text + logo, darker photo). Needs your Approve.", "when": "10 Dec, 09:59 PM IST"},
  {"by": "Claude", "what": "YouTube Short text ready (old Instagram reel, catch-up).", "when": "12 Dec, 01:00 PM IST"},
  {"by": "GoMax / Sharad", "what": "Uploaded on YouTube: https://youtube.com/shorts/yBYZ1Bwf2Nc?feature=share", "when": "15 Dec, 4:39 pm"},
  {"by": "watcher", "what": "Follow-up due: Pin the answer to galti 3 (day after posting). Task added for Sharad (overdue since 1 Dec).", "when": "18 Dec, 06:54 PM IST"},
  {"by": "watcher", "what": "Correction: posting date isn't in the log (post dated 5 Dec, team task 7 Dec). Pin task due set to 8 Dec, to check if still live.", "when": "18 Dec, 06:54 PM IST"}
]$hist$::jsonb));

-- Verify before committing: expect 23, and the first entry back in place.
select jsonb_array_length(data->'history')      as entries,          -- expect 23
       data->'history'->0->>'when'              as first_when,       -- expect 3 Dec, 11:12 am
       data->'history'->22->>'what'             as last_what         -- expect the 18 Dec watcher line
from public.docs where collection = 'posts' and id = '2026-11-30-reel-galti2';

commit;
-- rollback;  -- use this instead if the verification above does not match
