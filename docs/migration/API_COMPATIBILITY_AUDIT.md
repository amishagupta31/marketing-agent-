# GoMax API Compatibility Audit
**Date:** 2026-12-18

Compares `control-room/api/*.js` (production) against `backend/routers/*.py` (new).

---

## 1. POST /api/reply

### Request payload
| Field | Old (reply.js) | New (reply.py + schemas.py) | Compatible? |
|---|---|---|---|
| `col` | Required string | ❌ Not in schema | BREAKING |
| `id` | Required string | ✅ Present | OK |
| `collection` | Not present | Required string | BREAKING |
| `thread` | Not in request (fetched from DB) | Required `list[dict]` — client must send | BREAKING |
| `post` | Not in request | Optional dict | — |

**Old call site (cr-shim.js:167):** `fetch("/api/reply", {body: JSON.stringify({col, id})})`  
**New endpoint expects:** `{collection, id, thread, post}`  
**Result:** Every existing call will get a 422 Validation Error.

### Response payload
| Field | Old | New | Compatible? |
|---|---|---|---|
| `ok` | ✅ bool | ✅ bool | OK |
| `needs_agent` | ✅ bool | ❌ absent | BREAKING |
| `woke` | ✅ bool | ❌ absent | BREAKING |
| `text` | ❌ absent | ✅ string | — |
| `skipped` | ✅ when nothing to do | ❌ absent | Behavioral change |

### Thread message format
| Field | Old (writes to DB) | New (writes to DB) | Compatible? |
|---|---|---|---|
| `who` | `"claude"` | `"cl"` | ❌ BREAKING |
| `text` | ✅ string, max 3000 | ✅ string | OK |
| `when` | IST datetime string | Python `datetime.now()` | Minor difference |

**Impact of `who` mismatch:** Old reply.js checks `thread[last].who === "claude"` to skip re-answering. With `"cl"`, Claude replies to its own messages in an infinite loop.

### Authentication
| | Old | New |
|---|---|---|
| Method | `Authorization` header forwarded to Supabase `/auth/v1/user` | `verify_token()` calls `sb.auth.get_user(token)` |
| Effect | Same JWT accepted | ✅ Compatible |

### Business logic gaps
| Behavior | Old | New |
|---|---|---|
| Fetches post from DB for context | ✅ Always | ❌ Relies on client sending `post` |
| Checks `threadPending` before responding | ✅ Skips if false | ❌ Always responds |
| Re-reads thread before writing (TOCTOU safe) | ✅ | ❌ |
| Handles concurrent messages | ✅ Detects newer messages | ❌ Overwrites |
| Sets `threadPending` based on `needs_agent` | ✅ | ❌ Always `false` |
| Writes `captionSuggestion` | ✅ | ❌ |
| GoMax-specific system prompt with hard rules | ✅ Full rules (18 lines) | ⚠️ Different shorter prompt |

---

## 2. POST /api/nudge

### Request payload
| Field | Old | New | Compatible? |
|---|---|---|---|
| Body | Empty (`{}`) | `{agent?, payload?}` optional | ✅ Compatible (optional fields) |

### Response payload
| Field | Old | New | Compatible? |
|---|---|---|---|
| `ok` | ✅ | ✅ | OK |
| `queued` | ✅ when already running | ❌ | BREAKING (behavior change) |
| `status` | ✅ GitHub status code | ❌ | BREAKING |
| HTTP 502 on failure | ❌ Always 200 | ✅ 502 | Minor difference |

### Business logic gaps
| Behavior | Old | New |
|---|---|---|
| 45-second per-instance cooldown | ✅ | ❌ MISSING |
| Check if workflow already running | ✅ Queries GitHub runs API | ❌ MISSING |
| Dispatches specific agent | ✅ Always dispatches `watcher` | ✅ Passes `agent` input |

**Impact:** Without stacking prevention, rapid tab switches or message sends in the old frontend could queue 10+ simultaneous agent runs. The new backend makes this worse (no cooldown).

---

## 3. POST/GET /api/ig

### Actions comparison
| Action | Old | New | Compatible? |
|---|---|---|---|
| `upconnect` | POST — Upload-Post connect | POST — routes to Meta OAuth | ❌ BREAKING — different provider |
| `upcheck` | POST — Upload-Post status check | POST — returns connection check | ⚠️ Similar but different provider |
| `start` | POST — HMAC-signed Meta OAuth start | POST — unsigned Meta OAuth start | ⚠️ PARTIAL (security regression) |
| `callback` | GET — Redirect to app | POST — returns JSON | ❌ BREAKING — OAuth broken |
| `publish` | POST — with approval check | POST — without approval check | ❌ CRITICAL |
| `due` | POST — cron scheduled publish | ❌ MISSING | ❌ MISSING |
| `fetchaccounts` | ❌ Not in old | POST — new addition | — |
| `fetchinsights` | ❌ Not in old | POST — new addition | — |

### OAuth state security
| | Old | New |
|---|---|---|
| State format | `${acc}.${exp}.${HMAC(acc+exp)}` | `${acc}:${workspace_id}` |
| CSRF protection | ✅ HMAC-verified | ❌ NONE |
| Expiry | ✅ 15 minutes | ❌ NONE |
| **Risk** | — | State parameter can be forged |

### OAuth callback (CRITICAL)
| | Old | New |
|---|---|---|
| Method | `GET ?action=callback` | Included in `POST /api/ig?action=callback` |
| Response | 302 redirect to `${SITE}/?ig=connected#settings` | JSON `{"ok": true}` |
| Browser behaviour | User redirected back to app | Browser shows raw JSON — user stuck |

**This breaks the entire Instagram connect flow.**

### Instagram connection storage
| | Old | New |
|---|---|---|
| Table | `ig_connections` (Postgres table) | `docs` collection (id=`workspace:account`) |
| Existing connections | Readable | ❌ NOT READABLE by new backend |

Existing production connections in `ig_connections` will not be found by the new backend. Accounts will appear disconnected and owners will need to reconnect.

### Publishing — approval check (CRITICAL)
| | Old | New |
|---|---|---|
| Approval check | `approvedNow(p, appr)` — exact version match | ❌ NONE |
| Core rule | "Nothing goes live without Sharad's approval" | Violated |

### Environment variables
| Var | Old (Vercel) | New (backend/.env.example) | Note |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | ✅ | ✅ | OK |
| `ANTHROPIC_MODEL` | ✅ | ✅ | Different default model |
| `GITHUB_DISPATCH_TOKEN` | ✅ | ❌ Uses `GITHUB_TOKEN` | Name mismatch |
| `GITHUB_REPO` | `Sanidhiaitest/gomax_marketing_agent` | Defaults to `gomax-control-room` | BUG-01 |
| `META_APP_SECRET` | ✅ | ✅ | OK |
| `META_APP_ID` | ✅ | ✅ | OK |
| `META_CONFIG_ID` | ✅ Used for Unified Login | ❌ NOT in backend | Missing feature |
| `SUPABASE_SECRET_KEY` | ✅ | Renamed `SUPABASE_SERVICE_KEY` | Name mismatch |
| `CRON_SECRET` | ✅ Protects `due` action | ❌ Not in backend | Missing |
| `UPLOAD_POST_API_KEY` | ✅ | ❌ | Missing integration |

---

## Breaking Change Summary

| API | Change | Severity |
|---|---|---|
| reply | Payload field `col` → `collection` | HIGH |
| reply | Thread not fetched from DB; client must send | HIGH |
| reply | Response missing `needs_agent`, `woke` | MEDIUM |
| reply | Thread `who: "claude"` → `who: "cl"` | HIGH (infinite loop) |
| reply | `threadPending` always `false` | HIGH |
| nudge | Missing cooldown + run-stacking check | MEDIUM |
| ig callback | JSON response instead of redirect | CRITICAL |
| ig OAuth | No HMAC state signing | HIGH (security) |
| ig publish | No approval check | CRITICAL |
| ig `due` | Missing action | HIGH |
| ig connections | Different storage table | HIGH |
| env | `GITHUB_DISPATCH_TOKEN` → `GITHUB_TOKEN` | HIGH |
| env | `SUPABASE_SECRET_KEY` → `SUPABASE_SERVICE_KEY` | HIGH |
| env | Default `GITHUB_REPO` wrong | HIGH |
