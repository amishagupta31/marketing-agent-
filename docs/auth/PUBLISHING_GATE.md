# The publishing approval gate

> Nothing goes live without Sharad's Approve on that exact version.
> — CLAUDE.md, and `approvedNow()` in `control-room/api/ig.js`

One implementation: `backend/services/approval_service.py`.
One way to Instagram: `backend/services/publishing_service.py`.
Every caller goes through both.

## Flow

```
publish request  (owner "Post now" · scheduler ?action=due · retry · any future endpoint)
  │
  ├─ require_publisher()        an owner, or the scheduler's x-cron-secret (constant time)
  ├─ validate_publish()
  │    post exists ....................................... else 404
  │    not archived ...................................... else 409
  │    the account is on the post ........................ else 409
  │    the post's workspace matches ...................... else 403
  │    already published on this account? ................ return that record, send nothing
  │    an approval record exists ......................... else 409
  │    decision == "yes" ................................. else 409
  │    approval.version == post.version .................. else 409
  │    claim_publish()  ← one atomic UPDATE in Postgres .. else 409 "already being published"
  │    re-read post and approval after the claim ......... else release the claim, 409
  │
  ├─ provider: Meta (public.ig_connections token) or Upload-Post
  ├─ on any failure: release the claim, 502 — the post can be retried
  └─ record_publish()           published record + one history line, claim cleared
```

## The claim

`supabase/publish_claim.sql` adds `public.claim_publish()` and
`public.release_publish_claim()`. The claim is one `UPDATE … WHERE`, which
Postgres applies atomically, so of two callers racing for the same post and
account exactly one wins. The `WHERE` also pins the version and refuses an
account that is already published, so a claim can never be taken for a post
that changed between the read and the write.

A claim expires after `PUBLISH_CLAIM_TTL_SECONDS` (default 900), so a crashed
publish cannot block an account.

**The backend refuses to publish at all if those functions are missing**
(503, "Apply supabase/publish_claim.sql"). Failing closed is deliberate: a
silent fallback would be a publish without a lock.

## What each caller gets

| Caller | Authenticated by | Gate | Recorded as |
|---|---|---|---|
| Owner, "Post now" | session cookie → `members.role = 'owner'` | yes | the member's name |
| Scheduler, `?action=due` | `x-cron-secret`, constant time | yes, per post | `Claude (scheduled)` |
| Retry after a failure | as above | yes, in full, again | as above |
| A team member | — | rejected before the gate (403) | — |
| Anyone unauthenticated | — | rejected (401) | — |

## Covers

A reel's cover is used only when `approvals/<postId>__cover` says `yes` —
the same rule as production. (`test_publishing.py::test_an_unapproved_cover_is_not_used`)

## Tests

`backend/tests/test_publishing.py`, 23 tests: approved current version
publishes; unapproved, refused, missing, stale and post-edited approvals are
all rejected and nothing is sent; wrong account, wrong workspace and archived
are rejected; team members, anonymous callers and a wrong cron secret are
rejected; duplicate publishing returns the first record and sends once; a live
claim blocks a second publisher; a failed publish releases the claim and can
be retried, but a retry still needs the approval; a missing database lock
refuses the publish.
