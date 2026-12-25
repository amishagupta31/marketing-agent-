# Deployment checklist and rollback

Nothing in this work has been deployed. The live Control Room is unchanged and
is still served by `control-room/` on Vercel.

## 0. Before anything

- [ ] Take a database backup: `python scripts/backup/backup_supabase.py`. Record the id.
- [ ] Confirm the live site answers: `/`, `/new`, a media file, `/api/nudge` (401 without a token).
- [ ] Read the live Instagram state and keep the output:
      `select id, data->'list' from public.docs where collection='meta' and id='accounts';`
      `select account_id, username, created_at, refreshed_at from public.ig_connections;`
- [ ] Record the current `members` rows: `select email, role, name from public.members order by email;`
      This is the proof that no role changed.

## 1. Database (additive, reversible)

- [ ] Apply `supabase/publish_claim.sql` on **staging** first, then production.
      It creates two functions. It touches no table, no row, no policy, no role.
- [ ] Verify: `select proname from pg_proc where proname in ('claim_publish','release_publish_claim');`
      → two rows.
- [ ] Verify the grants: `authenticated` and `anon` must have **no** execute on either.
- **Rollback:** `supabase/publish_claim_rollback.sql` (drops both functions and
  clears any leftover `publishing` key). Nothing else is affected.

## 2. Backend (Railway)

Set, from `backend/.env.example`:

- [ ] `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `SUPABASE_ANON_KEY`
- [ ] `SUPABASE_JWT_SECRET` — **only** if this Supabase project still signs with HS256.
      On an asymmetric project leave it empty: verification goes through JWKS.
- [ ] `ENVIRONMENT=production`, `SITE_URL`, `ALLOWED_ORIGINS`
- [ ] `CRON_SECRET` — the **same value** as the Vercel one, so the existing scheduler works against either backend.
- [ ] `META_APP_ID`, `META_APP_SECRET`, `META_CONFIG_ID`, `META_GRAPH_VERSION`, `META_REDIRECT_URI`
- [ ] `UPLOAD_POST_API_KEY`
- [ ] `GITHUB_TOKEN` (fine-grained: this repo only, Actions read/write), `GITHUB_OWNER`, `GITHUB_REPO=gomax_marketing_agent`, `GITHUB_WORKFLOW`
- [ ] `REQUIRE_PUBLISH_CLAIM=1`
- [ ] Deploy, then `GET /health` → `{"ok": true, "missing_config": []}`.
- **Rollback:** redeploy the previous Railway image. The backend holds no state.

## 3. Frontend (Vercel, new project — not the live one)

- [ ] `BACKEND_URL` = the Railway URL. **Server-side variable.**
- [ ] `NEXT_PUBLIC_API_BASE` — leave empty, so the browser calls its own origin
      and the session cookies stay first-party.
- [ ] Remove `NEXT_PUBLIC_BACKEND_URL` if it is set.
- [ ] `npm run build` must pass (it does here).
- **Rollback:** Vercel "promote previous deployment", or just keep using the
  legacy Control Room, which is a different project and is untouched.

## 4. Supabase Auth settings (manual, one-time)

- [ ] **Turn email confirmation on** before adding any new member
      (finding S02). Until it is on, anyone who knows a team e-mail that has
      never signed in can claim that login on the legacy page.
- [ ] Add the new frontend's URL to Auth → URL Configuration → Redirect URLs,
      so invitation and recovery links come back to it.
- [ ] Leave the existing redirect URLs in place: the legacy page still uses them.

## 5. Meta app

- [ ] If the backend is to handle OAuth, add its callback to the Meta app's
      valid redirect URIs — **in addition to**, not instead of, the existing
      `https://gomax-control-room.vercel.app/api/ig?action=callback`.
- [ ] Do not change `META_CONFIG_ID` or the app secret.

## 6. Verify, in this order

- [ ] `GET /health`.
- [ ] Sign in as the owner on the new frontend. Cookies `cr_at` and `cr_rt` are
      present and marked HttpOnly; `localStorage` holds no token.
- [ ] `GET /api/auth/me` → role `owner`, the permission list.
- [ ] Sign in as a team member (staging) → no Admin tab; a direct
      `PUT /api/data/approvals/<id>` returns 403.
- [ ] A Supabase login that is not in `members` → 403 everywhere.
- [ ] `select email, role, name from public.members order by email;` matches step 0 exactly.
- [ ] Publishing, on a real post, with the owner present:
      an unapproved post → 409; approve it → publishes; publish again → `already: true`.
- [ ] The scheduler: `POST /api/ig/due` with the right `x-cron-secret` → `{"ok": true, …}`;
      with a wrong one → 403.
- [ ] The agents still run: `data/inbox` workflow and `agents.yml` are untouched.

## 7. Cutover (not yet)

The new Control Room is **not** ready to replace the live one: it is still a
read-only viewer for most of the product (`docs/migration/NEW_STACK_READINESS_AUDIT.md`).
Run the two stacks side by side; the legacy site stays the product until the
readiness audit is clear.

## Rollback summary

| Step | How to undo | Data risk |
|---|---|---|
| Database functions | `supabase/publish_claim_rollback.sql` | None. Two functions; no row is changed by the rollback except clearing an inert `publishing` key. |
| Backend | Redeploy the previous image | None. Stateless. |
| Frontend | Promote the previous deployment | None. |
| Auth settings | Turn email confirmation back off; remove the added redirect URL | None, but leaving confirmation on is the safer state. |
| Meta redirect URI | Remove the added URI | None, as long as the original one stays. |
| `control-room/api/*.js` hardening | `git revert` that commit and push | None. Behaviour-identical either way. |

Nothing in this work deletes a user, a membership, a role, a post, an approval
or a connection, so no rollback has to restore data. If one is ever needed:
`docs/migration/ROLLBACK_PROCEDURES.md` and `BACKUP_AND_RESTORE.md`.
