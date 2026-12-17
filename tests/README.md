# Control Room tests

All suites run offline. None of them reads or writes production, wakes an agent or spends credits.

| Suite | Command | What it proves | Time |
|---|---|---|---|
| Static | `python tests/static/check_static.py` | `index.html` = `new.html`; functions, shim and page script parse; Python scripts compile; export JSON parses; every media file an active post points to exists; no secret values committed | ~5 s |
| UI baseline | `python tests/ui/test_baseline.py [--shots <dir>]` | Real page with the mock data layer: every tab renders; owner approves the exact version; Request changes and chat save correctly; team login cannot approve; no request to live services; no JS errors | ~30 s |
| Restore | `python tests/restore/run_restore_test.py <backup dir>` | A backup rebuilds in Postgres with identical rows; 14 RLS and trigger checks pass on the restored copy | ~20 s |

## Setup (once)

```
pip install playwright
python -m playwright install chromium
cd tests && npm install          # PGlite for the restore suite
```

## Offline test mode by hand

`python tests/ui/serve_mock.py` then open http://127.0.0.1:8081/. An orange bar says OFFLINE TEST MODE. `?team=1` logs in as a team member, `?reset=1` reloads the export data. `tests/ui/mock-shim.js` is for tests only and must never be deployed.

## Data used

`data/export/*.json` (committed snapshot of the Control Room) for the UI suite; a backup folder from `scripts/backup/backup_supabase.py` for the restore suite. Both contain client data: do not copy them anywhere public.
