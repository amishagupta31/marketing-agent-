# Instagram integration: state, and what may be removed

## 1. What exists in production

Two providers, chosen per account by `provider` on that account's entry in the
`meta/accounts` document:

| Provider | How it connects | Token | Where the token lives | Publishing |
|---|---|---|---|---|
| `uploadpost` | Owner opens an Upload-Post link (`action=upconnect`) | none of ours | — | `upPublish()` → Upload-Post API |
| anything else → Meta | Facebook Login for Business with `config_id` ("Instagram API with Unified Login") | system-user token, **does not expire** | `public.ig_connections.token` | Graph API `media` + `media_publish` |

Accounts as the repo's committed export has them (`data/export/meta.json`,
`meta/accounts`): `main`, `new`, `mehshafa`. Which of them is connected, and
by which provider, is live state — read it before cutover:

```sql
select id, data->'list' from public.docs where collection='meta' and id='accounts';
select account_id, username, account_type, created_at, refreshed_at from public.ig_connections;
```

`index.html` labels the Meta button "when Meta enables it for our app", so the
Meta path has not been in general use for the GoMax accounts; Upload-Post is
the one carrying publishing today. **This is the fact to confirm against the
live data before anything is removed.**

## 2. What the new backend does now

One interface, `backend/services/ig_connection_service.py`:

* `provider_of(account)` reads `meta/accounts`, exactly as production does.
* `get_connection` / `save_connection` use `public.ig_connections`, the table
  production writes — so **every existing connection is found, and no second
  account record is ever created**. The `docs/ig_connections` collection the
  new backend used before is now closed to every caller.
* `connection_status` returns connected / handle / provider. Never a token.
* `update_account` merges one account's entry and leaves the others untouched.
  (`test_instagram.py::test_connecting_one_account_leaves_the_others_untouched`)

`backend/services/publishing_service.py` picks the provider per account, so a
workspace can have one account on Upload-Post and another on Meta while the
migration runs.

Token lifetimes are **not** assumed to be the same: the Unified-Login
system-user token does not expire and is not refreshed; Upload-Post holds its
own credentials and we store none. Nothing in the code refreshes a token on a
schedule, because neither provider needs it. If an account is ever connected
through a path that yields a 60-day token, that is a different token type and
needs its own refresh job — do not reuse this one.

## 3. Workspace isolation

* The OAuth `state` carries the workspace, signed, and the connection is saved
  with it.
* Publishing refuses a post whose `business` is not the requested workspace.
  (`test_publishing.py::test_another_workspace_cannot_publish_this_post`)
* Tokens are never returned by any endpoint, and `public.ig_connections` has
  RLS on with no policies, so no browser session can read it.

## 4. Removing Upload-Post: not yet

Do not delete it. The sequence, in order:

1. Read the live `meta/accounts` and `ig_connections` (queries above).
2. For every account with `provider: "uploadpost"`, connect it through Meta
   and confirm `ig_connections` has a row and the handle matches.
3. Publish one real post per account through Meta, with the owner's approval.
4. Only once no account has `provider: "uploadpost"` and that has held for a
   full publishing week, remove `backend/services/upload_post_service.py`, the
   `UPLOAD_POST_API_KEY` variable and the Upload-Post branch in
   `publishing_service.publish`, and the `upconnect` / `upcheck` actions.
5. `control-room/api/ig.js` goes with the legacy frontend, not before.

## 5. Known gap

Meta's app review has to allow the Unified Login flow for this app before step
2 is possible for the GoMax accounts. Until then both providers stay, which is
what the code supports.
