# Running Control Room for 2–3 client accounts (26 Nov 2026)

## From Sanidhi (accounts, keys, decisions)
1. **HQ on/off console:** say "yes, put HQ in the GoMax database" (or free a Supabase slot), then sign in at control-room-hq.vercel.app/console.
2. **Instant chat keys in Vercel** (Settings → Environment Variables of each dashboard):
   - `ANTHROPIC_API_KEY`: from console.anthropic.com, pay-as-you-go, needed for replies within seconds
   - `GITHUB_DISPATCH_TOKEN`: a fine-grained GitHub token (repo: Actions read/write), so a chat request wakes the agent at once
3. **Upgrade the paid plans** in the table below (Vercel Pro, Supabase Pro, Claude, GitHub minutes).
4. **For each client, collect:**
   - Instagram Business/Creator account linked to a Facebook Page
   - Windsor connection for numbers
   - the approver's email, team emails
   - brand kit: logo, colours, real product photos
   - allowed claims
   - goal and deadline
5. **Paperwork:** a simple contract (data ownership, switch-off clause, minimum term, AI labels), terms and a privacy policy.

## From Claude (build work, about 3–4 days)
- **Multi-client:** one dashboard code base, a `clients` table, the brand, rules and goal read from settings (nothing GoMax-specific hardcoded), a client switcher for Sanidhi, and each client login seeing only its own data.
- **Per-client agent folders:** `clients/<slug>/` holds the rules and plan for each client, and each agent run takes the client as input.
- **Licence check** wired into every dashboard and agent run (HQ switch).
- **Media off git:** move media into Supabase Storage. The repo is ~570 MB now and grows ~100 MB a week.
- **Tighter team permissions:** team logins can chat, add ideas and add to-dos; only the owner approves or deletes.

## Subscriptions
| Service | Why | Plan | Approx. cost / month |
|---|---|---|---|
| Vercel | Hosts the dashboards + sales page. Hobby is for non-commercial use only. | Pro | $20 per member |
| Supabase | Database, logins, files. Free plan: 2 projects and 1 GB of files. | Pro | $25 (org) + compute per extra project |
| Claude for the agents | 6 agents × 3 clients. The weekly limit has already been hit once on one account. | Run agents on Anthropic API keys (pay per use), billed into each client's plan; Max $100–200 as a stopgap | Usage-based |
| Anthropic API (instant chat) | Replies in seconds | Pay-as-you-go | About ₹1–2 a reply |
| GitHub | Agents run on Actions. The free plan has 2,000 min a month (private repo), about 1 client. | Paid minutes ($0.008/min) or a self-hosted runner on the Mac (free) | ~$25–30 for 3 clients |
| AI images/video | Reels and photos | Google AI Pro for Flow (free tier is 50 credits/day), and/or Runway (Standard) | ~$20 each, scale with output |
| Windsor.ai | Instagram numbers into Insights | Plan covering 3+ IG accounts | Check windsor.ai pricing |

## Known limits until the build is done
- Flow and the live chat bridge need Sanidhi's Mac awake with VS Code open. For clients, move image and video to API tools (Runway, Veo or Higgsfield on the client's own account).
- Posting stays manual (from the phone) until a Meta app is approved for Instagram publishing.
