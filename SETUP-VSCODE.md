# Setup: VS Code + auto mode + the Control Room off claude.ai

## Phase 1: VS Code on the Mac (10 minutes, Sharad)
1. Install VS Code, then the **Claude Code** extension (by Anthropic). Sign in with your Claude account.
2. Clone this repo: `git clone https://github.com/Sanidhiaitest/gomax_marketing_agent.git`, then open the folder in VS Code.
3. **Auto mode:** VS Code > Settings > Claude Code > turn auto mode on. Then pick **Auto** in the mode menu at the bottom of the Claude panel.
   To start every session in auto mode, add this to `~/.claude/settings.json` (your user settings, not this repo; Claude Code ignores `"auto"` in project settings):
   ```json
   { "permissions": { "defaultMode": "auto" } }
   ```
4. Safety stays on in auto mode: `.claude/settings.json` in this repo holds **ask** rules for posting and paid generation, and ask rules still stop and ask in every mode.
5. **Connectors:** add the same apps you use in claude.ai (Windsor, Google Drive, Canva, Higgsfield, Netlify) as MCP servers in Claude Code. Each app's own docs give its MCP URL; run `claude mcp add` or use the extension's MCP settings. Sign in yourself; never paste passwords into a chat.
6. **Git, so changes sync:** Claude commits and pushes after each piece of work. Before you start a session, pull (`git pull`), or ask Claude "pull the latest".

## Phase 2: the Control Room as its own website (Claude builds, Sharad creates 1 account)
Goal: any Claude, on any model or plan, and the cloud agents can read and update the Control Room. Nothing depends on claude.ai artifacts.
- **Website:** the `control-room/` page, hosted on Netlify, rebuilt automatically on every push to this repo.
- **Database + login:** Supabase. Tables: posts, aiReels, ideas, reports, tasks, growth, agents, approvals, aiApprovals, fixApprovals, meta. Only Sharad's login can write approvals.
- **Migration:** open the old Control Room > Team tab > **Export all data (JSON)**, put the file in `data/`. Claude imports it into Supabase.
- **Media:** Supabase storage or Google Drive.
- Sharad: create the Supabase account (GoMax email) and send the team emails that should log in.

## Phase 3: agents read from this repo
The cloud scheduled tasks (daily maker, tracker, Viral Scout, weekly planner, watcher) get this repo attached, so every run reads the latest docs and skills and commits its output back. They keep running when the Mac is off.
