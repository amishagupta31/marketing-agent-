# Security audit (Phase 0)

Audited 17 Dec 2026 on `main` @ `6b22082`, plus read-only queries of the deployed database catalog (`pg_policies`, triggers, grants, Vault names, Storage buckets). No secret values are recorded in this file.

Severity: Critical, High, Medium, Low. Nothing below was exploited or tested against production; each item is from code or catalog evidence.

## Findings

| # | Severity | Finding | Evidence | Recommendation |
|---|---|---|---|---|
| S01 | High | **Agents hold the Supabase secret key with unrestricted Bash and web access.** The key bypasses RLS, so the "never write approvals" rule is only an instruction and a client-side check in `cr.py`. Agents also run `WebFetch`/`WebSearch` on untrusted pages, a prompt-injection path to that key. | `agents.yml` env and `--allowedTools "Bash,...,WebFetch"`; `cr.py` PROTECTED set | Give agents a scoped database role or a backend API that enforces protected collections server-side. Remove web tools from runs that hold write credentials, or separate them. |
| S02 | High | **Unclaimed team accounts can be claimed by anyone who knows the email.** First login is a self-service `signUp` limited only by the email being on `members`. Email confirmation is **off** (confirmed 17 Dec: `mailer_autoconfirm: true`), so the claimer gets a session immediately. No exposure today (the only member already has a login); every member added later is exposed until they sign up. | `cr-shim.js` loginForm; `only_members_signup` trigger [live]; Auth config [live] | Turn email confirmation on before adding any member. Replace with invitation links (one-time, expiring). |
| S03 | High | **The inbox workflow writes to production for anyone who can push to `main`.** Any collaborator, or a leaked token with contents write, can change any non-protected data with no review. | `control-room-inbox.yml` on push to `data/inbox/*.json` | Branch protection on `main`; restrict inbox ops by collection; audit log. |
| S04 | Medium | **Feedback attachments are public.** Bucket `attachments` is public; anyone with the URL can read files, with no expiry. | [live] bucket public = true; `getPublicUrl` in cr-shim.js | Private bucket, workspace-scoped paths, short-lived signed URLs. |
| S05 | Medium | **All client data and media are in git.** `data/export/*.json` and `data/inbox/applied/*` copy database content (posts, chats, tasks) into the repo and every clone. | 117 applied inbox files; 10 export files | Treat the repo as sensitive; stop committing data snapshots; keep exports in a private backup bucket. |
| S06 | Medium | **One role (`team`) can edit and delete any post, idea or task**, including status and captions. Only approvals, goal and fix approvals are owner-only. | `can_write` [live] | Finer roles in PHASE 3 (Editor, Viewer). Repo fix plan item 2 already proposes this. |
| S07 | Medium | **Instagram tokens are stored in plain text** in `ig_connections.token`. RLS on with no policies (good), but no encryption. | `supabase/ig_connections.sql` | Encrypt (Vault or pgsodium) or keep in a secrets store; per-workspace. |
| S08 | Medium | **`SUPABASE_ACCESS_TOKEN` is a full account-level admin token** used for ad-hoc SQL from laptops. | `scripts/sb_query.sh` | Limit to named people; rotate; prefer migrations run in CI. |
| S09 | Medium | **Keys have been shared outside the client's systems** (over chat to a contractor during this audit). | Audit context | Rotate the secret key and access token after the handover; use per-person access instead. |
| S10 | Low | `authenticated` holds `TRUNCATE`, `REFERENCES`, `TRIGGER` on `docs`, `members`, `ig_connections`; `anon` holds them on `ig_connections`. Not reachable through PostgREST, but `TRUNCATE` ignores RLS. | [live] `role_table_grants` | Revoke privileges not needed. |
| S11 | Low | `/api/reply` reports whether `ANTHROPIC_API_KEY` is set before validating the caller's token. | `api/reply.js` order of checks | Validate the user first. |
| S12 | Low | HMAC `state` and `x-cron-secret` compared with `!==` (not constant time); HMAC truncated to 128 bits. | `api/ig.js` | Use `crypto.timingSafeEqual`. |
| S13 | Low | `api/ig.js` `mergeDoc` does read-modify-write of whole documents; a concurrent edit can be lost. | `api/ig.js` | Use `doc_merge` RPC. |
| S14 | Low | Supabase JS loaded from a CDN without Subresource Integrity. | `index.html` | Add `integrity` or self-host. |
| S15 | Low | Login gate inserts the session email and raw Auth error messages into HTML without escaping. | `cr-shim.js` gate(...) | Escape before insert. |
| S17 | Low | All six public functions are executable by `PUBLIC` (so also `anon`), although `schema.sql` revokes `doc_merge` from `anon`. Harmless today: `anon` has no table access and `doc_merge` runs with the caller's rights. | [live] `routine_privileges`, captured in backup `schema.sql` | Revoke from `PUBLIC`, grant to `authenticated` and `service_role` only. |
| S16 | Info | No Content-Security-Policy or security headers configured. | `vercel.json` | Add headers in the new frontend. |

## What is in good shape

- `anon` has no access to `docs` or `members` [live].
- Approvals, AI approvals, fix approvals and the goal are owner-only in RLS [live], and publishing requires approval of the exact version.
- `doc_merge` is `security invoker`, so it runs under the caller's RLS.
- `ig_connections` has RLS on with no policies, so browsers cannot read tokens.
- The DB trigger ignores service_role writes, preventing agent loops.
- `.env` and `.env.*` are in `.gitignore`; a pattern scan of tracked files (Supabase secret and access tokens, Anthropic keys, GitHub tokens, Meta tokens) and of git history (Supabase secret keys) found no matches. Only the publishable key is committed, which is meant to be public.
- Instagram OAuth uses a signed, expiring `state`.

## Multi-tenant readiness

Not ready. There is no tenant boundary in the database: every member reads every row. `business` is an optional JSON field (9 of 118 posts carry it) and is not used by RLS. Agents, storage, Instagram accounts and keys are shared across brands. PHASE 3 must add `workspace_id` to every tenant-owned row and enforce it in RLS and in the backend.
