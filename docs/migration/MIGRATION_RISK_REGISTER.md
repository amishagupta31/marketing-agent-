# Migration risk register (Phase 0)

Created 17 Dec 2026. Likelihood and impact: H, M, L. Owner = who must act ("Client" = the founder or owner; "Eng" = the engineer doing the migration).

| # | Risk | Likelihood | Impact | Mitigation | Owner | Phase |
|---|---|---|---|---|---|---|
| R01 | Supabase keeps no backups for this project (confirmed 17 Dec: none listed, PITR off). | H | H | Done in PHASE 1: logical backup tool, verified local restore (BACKUP_AND_RESTORE.md). Open: scheduled backups and encrypted off-site storage; Pro plan for daily backups is a client decision. | Eng + Client | 1 |
| R02 | Only one environment exists: every test touches live data, wakes agents, spends credits. | H | H | Staging Supabase project, staging Vercel, agents disabled or pointed at staging. Offline mock mode already exists locally. | Eng | 1 |
| R03 | Two agent fleets write the same database (client repo + any copy with Actions on). | M | H | Keep Actions off in every copy; one writer at a time; no dual writes during migration. | Eng + Client | 0-4 |
| R04 | 109 of 118 posts (and most tasks, ideas, reports) have no `business`; wrong workspace assignment would leak a brand's content to another. | H | H | Manual mapping report in PHASE 4; nothing ambiguous is assigned automatically. | Client decides | 4 |
| R05 | 2.46 GiB of media in git; one file at 94.76 MB (GitHub limit 100 MB). A larger file blocks every push, including agent pushes. | M | H | Move new media to Storage first (small, reversible change); keep path mapping; then history clean-up with approval. | Eng | 1-2 |
| R06 | The page is one 1,280-line file used daily; a Next.js rewrite can drift from its behaviour. | H | M | Feature-by-feature parity checklist from FEATURE_INVENTORY; old page stays live until each feature passes. | Eng | 2-4 |
| R07 | Hard-coded project, repo and Meta IDs across page, functions, SQL and scripts. | H | M | Move to config before any second environment; grep list in API_INTEGRATION_MATRIX section 4. | Eng | 1-2 |
| R08 | Media generation depends on a personal Mac, browser automation and consumer accounts. Terms for automated, resold use of Flow are unverified. | H | H | PHASE 5 provider APIs with per-workspace keys; keep Mac path until parity. | Client (accounts, budget) | 5 |
| R09 | One Claude subscription runs all agents for all brands; weekly limits already hit once (repo test report, 25 Nov). | M | M | Per-workspace API keys and usage tracking; queue with limits. | Client (billing) | 5 |
| R10 | Instagram publishing is broken today (DB grants) and the Meta app belongs to the client. | H | M | Fix grants on staging first; agree app ownership; per-workspace social accounts. | Client + Eng | 3-5 |
| R11 | Auto-posting could be switched on by accident: two accounts are already set to "claude posts". | L | H | Keep `due` without a caller; require explicit owner setting and audit log before any scheduler. | Client | 5+ |
| R12 | Security gaps S01-S03 (agents with full DB key and web access, claimable accounts, push-to-prod inbox). | M | H | Fix in PHASE 3 design; S02 check (email confirmation) can be done now. | Client + Eng | 0-3 |
| R13 | Secrets already shared over chat. | M | M | Rotate after handover; move to per-person access. | Client | 1 |
| R14 | The "stuck in changes" bug (13 posts) blocks content today; its fix is on an unmerged branch. | H | M | Review and merge the fix independently of the migration. | Client | now |
| R15 | Unknowns: Vercel env and plan, Actions secrets and runs, Auth settings, Mac setup. Decisions based on guesses would break things. | H | M | Get read access (see report "Missing information") before PHASE 1. | Client | 0 |
| R16 | Vercel Hobby plan (if used) is non-commercial; Render and a worker add new monthly costs. | M | M | Cost plan approved before PHASE 2. | Client | 2 |
| R17 | Realtime on all of `docs` sends every change to every member; with tenants this leaks across workspaces if copied as-is. | M | H | Realtime filtered by workspace and RLS in the new schema. | Eng | 3 |
| R18 | `data/export` and `data/inbox` keep client data in git; the migration could copy it into new repos. | M | M | Exclude from new repos; private backup storage instead. | Eng | 1 |

## Proposed migration sequence

1. **Now, independent of migration:** merge the stuck-posts fix (R14); confirm Auth email confirmation (S02); keep Actions off in every copy (R03).
2. **PHASE 1:** access to Vercel, Actions and Supabase settings (R15); full backup and tested restore (R01); staging project (R02); config instead of hard-coded IDs (R07); regression tests from BASELINE_TEST_REPORT.
3. **PHASE 2:** new API (FastAPI) and worker beside the old system; new media to Storage with path mapping (R05). Old Control Room untouched.
4. **PHASE 3:** workspaces, roles, RLS, audit log on staging; server-side protection of approvals (S01).
5. **PHASE 4:** data mapping with manual review of untagged records (R04); idempotent migration; Control Room reads through the compatibility layer.
6. **PHASE 5:** provider abstraction; move Flow, ElevenLabs and Claude subscription work to APIs one at a time (R08, R09).
7. Instagram (R10) and any scheduler (R11) only after explicit owner decisions.
