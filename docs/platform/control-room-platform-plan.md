# Control Room as a product: plan (25 Nov 2026)

Sharad sells the **system**, not GoMax. GoMax is client #1 (test). Sharad's own brand (website + AI agents business) is client #2, its Instagram account still to be created by Sharad. The product has four parts: sales website, onboarding, a Control Room per client, and Sharad's HQ console (switch clients and agents on/off).

## Decisions so far
- Fast replies without extra cost: the Control Room wakes the client's Claude agent the moment they send something (`control-room/api/nudge.js`, runs on the client's own Claude subscription). Replies take about 2–4 minutes. Claude API keys are an optional upgrade later (replies in under 30 s for text-only chat); decide after the trial.
- No Make.com / Zapier needed: the wiring is Supabase (data + logins) → Vercel (pages + instant API) → GitHub Actions (agents run on the client's Claude) → back to Supabase. Fewer moving parts, no extra monthly bill.
- The HQ code moves to its own GitHub repo, separate from GoMax (GoMax is a client repo). It is now only on Sanidhi's Mac in `~/Desktop/08_Control Room Product`.
- Each client brings their own Claude account, and optionally Runway or Higgsfield (for AI video) and Windsor (Instagram numbers). Keys stay in the client's name.

## Done today
- Phone version fixed: cards overflowed the screen; now a 2-up grid that fits every page.
- Watcher checks every 15 min and runs Claude only when something waits (saves the weekly limit); plus the instant wake-up above.
- "Make one like this" on the Ideas page: paste a reel link or upload a video; Claude studies the hook and edit, and replies with our version, tool and cost.
- Client deck with the how-it-works diagram and real GoMax numbers: https://claude.ai/artifact/EWUB9s2wFwJTvz1FBSXqJA

## What Sharad needs to do (each takes a few minutes)
1. **Vercel → gomax-control-room → Settings → Environment Variables:** add `GITHUB_DISPATCH_TOKEN` = a fine-grained GitHub token for `Sanidhiaitest/gomax_marketing_agent` with "Actions: Read and write". Then redeploy. This turns on instant replies.
2. Create an empty GitHub repo for the product (e.g. `Sanidhiaitest/control-room-hq`) and share the name; connect the Mac folder `08_Control Room Product` once so Claude can copy the code in.
3. Install Windsor and connect GoMax Instagram (pending).
4. Create the Instagram account for client #2 and share the handle.

## Build order
1. **Multi-client Control Room.** One codebase, one row per client (`clients` table: name, slug, brand colours, logo, which agents are on, keys status). Every doc gets a `client` field; the page shows a client switcher for Sharad and only their own brand for a client. Each client gets a `clients/<slug>/` folder in the agents repo with their rules, brand guide, voice and plans (GoMax's docs become the template).
2. **Auto mode for approved series.** When Sharad finalises a series (Tau Ki Adalat, Pankha), the morning agent makes the next item by itself. If AI credits are out, the job waits in a queue (`jobs` collection: what, tool, credits needed, status) and runs when credits are back; the Inbox shows "waiting for credits".
3. **Onboarding flow** (in the HQ site): Day 0 uploads (logo, real product photos, provable claims, 10 best posts, 3 competitors, connect Instagram, add their Claude token / Runway / Higgsfield keys); Days 1–2 the system writes the brand guide, voice, rules and a two-week plan; Day 3 it runs daily.
4. **HQ console:** list of clients, on/off per client and per agent, last run, credits left, errors.
5. **Proof numbers:** a GoMax 30-day results page from real Instagram data (needs Windsor) for the sales deck.

## All links
| What | Link |
|---|---|
| GoMax Control Room | https://gomax-control-room.vercel.app |
| Client pitch deck | https://claude.ai/artifact/EWUB9s2wFwJTvz1FBSXqJA |
| Sales page | https://control-room-hq.vercel.app |
| Client onboarding guide | https://control-room-hq.vercel.app/onboarding |
| HQ console | https://control-room-hq.vercel.app/console |
| Vercel keys (ANTHROPIC_API_KEY, GITHUB_DISPATCH_TOKEN) | https://vercel.com/sanidhiaitests-projects/gomax-control-room/settings/environment-variables |
| Repo | https://github.com/Sanidhiaitest/gomax_marketing_agent |
| Agent runs | https://github.com/Sanidhiaitest/gomax_marketing_agent/actions |
| Database | https://supabase.com/dashboard/project/dmpyizhgwuogusqoftxr |
Full list: LINKS.md in the repo, and Control Room → Settings → Links.
