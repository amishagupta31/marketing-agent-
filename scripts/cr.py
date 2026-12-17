#!/usr/bin/env python3
"""Read and update the GoMax Control Room (Supabase table public.docs). For Claude in VS Code and the cloud agents.

Needs SUPABASE_SECRET_KEY in the environment (cloud agents) or in .env.local (Mac / VS Code).

  python3 scripts/cr.py list posts [--status ready]     # id, status, date, title of each doc
  python3 scripts/cr.py get posts <id>                  # full JSON of one doc
  python3 scripts/cr.py merge posts <id> '<json>'       # shallow-merge fields into a doc (like Firestore update)
  python3 scripts/cr.py add ideas '<json>'              # new doc with a generated id
  python3 scripts/cr.py set reports <id> '<json>'       # create or replace a doc
  python3 scripts/cr.py history posts <id> "what happened" [--by "Main agent"]   # append to a doc's history
  python3 scripts/cr.py thread posts <id>                # show the 💬 Talk to Claude thread
  python3 scripts/cr.py reply posts <id> "message"       # Claude's reply in the thread (clears "Claude is on it")
  python3 scripts/cr.py ask posts <id> "one question"    # Claude can't go on without a person: shows "Needs your input", adds a Sharad task
  python3 scripts/cr.py waiting                          # one number: how many things wait for Claude (quick watcher)
  python3 scripts/cr.py pending                          # every post / AI reel / idea waiting for a thread reply
  python3 scripts/cr.py waiting [--agent watcher|watcher-full|reviewer|main]   # number of items that need that agent (0 = skip Claude)
  python3 scripts/cr.py agent <agent-id> "note"         # stamp an agent's lastRun/lastNote (shows in Team tab)
  python3 scripts/cr.py beat "note" [--working "x,y"]   # Control Room heartbeat ("Claude checked …")

Sharad's decisions are read-only here: approvals, aiApprovals, fixApprovals and meta/goal can never be written.
"""
import json, os, sys, uuid, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

URL = "https://dmpyizhgwuogusqoftxr.supabase.co/rest/v1"
PROTECTED = {"approvals", "aiApprovals", "fixApprovals"}
IST = timezone(timedelta(hours=5, minutes=30))

def key():
    k = os.environ.get("SUPABASE_SECRET_KEY")
    if not k:
        p = os.path.join(os.path.dirname(__file__), "..", ".env.local")
        if os.path.exists(p):
            for line in open(p):
                if line.startswith("SUPABASE_SECRET_KEY="):
                    k = line.split("=", 1)[1].strip()
    if not k:
        sys.exit("SUPABASE_SECRET_KEY is not set (cloud: environment variable; Mac: .env.local)")
    return k

def call(method, path, body=None, prefer=None):
    h = {"apikey": key(), "Authorization": "Bearer " + key(), "Content-Type": "application/json"}
    if prefer: h["Prefer"] = prefer
    req = urllib.request.Request(URL + path, method=method, headers=h, data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = r.read().decode(); return json.loads(t) if t else None
    except urllib.error.HTTPError as e:
        sys.exit(f"Supabase error {e.code}: {e.read().decode()[:400]}")

def guard(col, i=None):
    if col in PROTECTED or (col == "meta" and i == "goal"):
        sys.exit(f"Refused: {col}{'/' + i if i else ''} is Sharad's decision and is read-only for Claude.")

def now_ist(): return datetime.now(IST).strftime("%d %b, %I:%M %p IST")

def get(col, i):
    r = call("GET", f"/docs?collection=eq.{col}&id=eq.{urllib.parse.quote(i)}&select=data")
    return r[0]["data"] if r else None

def merge(col, i, patch):
    guard(col, i)
    n = call("POST", "/rpc/doc_merge", {"c": col, "i": i, "patch": patch})
    if not n: sys.exit(f"No doc {col}/{i}")

def setdoc(col, i, data):
    guard(col, i)
    call("POST", "/docs?on_conflict=collection,id", [{"collection": col, "id": i, "data": data, "updated_at": datetime.now(timezone.utc).isoformat()}],
         prefer="resolution=merge-duplicates")

def opt(args, name, default=None):
    if name in args:
        j = args.index(name); v = args[j + 1]; del args[j:j + 2]; return v
    return default

def main():
    import urllib.parse  # noqa
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    cmd = a.pop(0)
    if cmd == "list":
        status = opt(a, "--status"); col = a[0]
        rows = call("GET", f"/docs?collection=eq.{col}&select=id,data&order=id")
        for r in rows:
            d = r["data"]
            if status and d.get("status") != status: continue
            print(f'{r["id"]}\t{d.get("status","")}\t{d.get("date","")}\t{d.get("format") or d.get("type") or ""}\t{d.get("title") or d.get("name") or ""}')
    elif cmd == "dump":
        rows = call("GET", f"/docs?collection=eq.{a[0]}&select=id,data&order=id")
        print(json.dumps({r["id"]: r["data"] for r in rows}, ensure_ascii=False, indent=1))
    elif cmd == "get":
        print(json.dumps(get(a[0], a[1]), ensure_ascii=False, indent=2))
    elif cmd == "merge":
        merge(a[0], a[1], json.loads(a[2])); print("ok")
    elif cmd == "add":
        guard(a[0]); i = uuid.uuid4().hex[:20]; setdoc(a[0], i, json.loads(a[1])); print(i)
    elif cmd == "set":
        setdoc(a[0], a[1], json.loads(a[2])); print("ok")
    elif cmd == "history":
        by = opt(a, "--by"); col, i, what = a[0], a[1], a[2]
        d = get(col, i) or sys.exit(f"No doc {col}/{i}")
        h = (d.get("history") or []) + [{"when": now_ist(), "what": what, "by": by}]
        merge(col, i, {"history": h[-20:]}); print("ok")
    elif cmd == "thread":
        d = get(a[0], a[1]) or sys.exit("No such doc")
        for m in d.get("thread") or []:
            print(f'[{m.get("when","")}] {"Claude" if m.get("who")=="claude" else m.get("name","You")}: {m.get("text","")}'
                  + (f'  (attachments: {", ".join("https://gomax-control-room.vercel.app/_blob/"+x["id"] for x in m.get("attachments") or [])})' if m.get("attachments") else ""))
        print("PENDING" if d.get("threadPending") else "answered")
    elif cmd == "reply":
        col, i, text = a[0], a[1], a[2]
        d = get(col, i) or sys.exit("No such doc")
        t = (d.get("thread") or []) + [{"who": "claude", "text": text, "when": now_ist()}]
        merge(col, i, {"thread": t[-60:], "threadPending": False}); print("ok")
    elif cmd == "pending":
        for col in ("posts", "aiReels", "ideas"):
            for r in call("GET", f"/docs?collection=eq.{col}&select=id,data&data->>threadPending=eq.true"):
                print(col, r["id"], (r["data"].get("thread") or [{}])[-1].get("text", "")[:80])
    elif cmd == "waiting":
        # Cheap check for the quick watcher: chats waiting, change requests, cover requests, Make-it presses.
        n = 0
        for col in ("posts", "aiReels", "ideas"):
            n += len(call("GET", f"/docs?collection=eq.{col}&select=id&data->>threadPending=eq.true"))
        for col in ("posts", "aiReels"):
            n += len(call("GET", f"/docs?collection=eq.{col}&select=id&data->>status=eq.changes&data->>claimedBy=is.null&data->>needsInput=is.null"))
        n += len(call("GET", "/docs?collection=eq.posts&select=id&data->cover->>status=eq.changes"))
        n += len(call("GET", "/docs?collection=eq.ideas&select=id&data->>status=eq.making&data->>threadPending=eq.true"))
        agent = opt(a, "--agent", "watcher")
        # Per-agent cheap checks so Claude only runs when there is real work (saves tokens).
        if agent == "watcher-full":
            n += len([r for r in call("GET", "/docs?collection=eq.ideas&select=id,data&data->>status=eq.idea") if not r["data"].get("note")])
            n += len([r for r in call("GET", "/docs?collection=eq.tasks&select=id,data") if str(r["data"].get("owner", "")).lower() == "claude" and not r["data"].get("done")])
        elif agent == "reviewer":
            n = 0
            for r in call("GET", "/docs?collection=eq.posts&select=id,data&data->>status=eq.ready"):
                d = r["data"]; h = " ".join(x.get("what", "") for x in (d.get("history") or [])[-6:])
                if f"Reviewed v{d.get('version', 1)}" not in h: n += 1
        elif agent == "main":
            from datetime import date, timedelta
            today = date.today(); soon = (today + timedelta(days=3)).isoformat()
            for r in call("GET", "/docs?collection=eq.posts&select=id,data"):
                d = r["data"]; st = d.get("status")
                if st == "changes" and not d.get("claimedBy") and not d.get("needsInput"): n += 1
                elif st == "planned" and today.isoformat() <= str(d.get("date", "")) <= soon and not (d.get("caption") and d.get("virality")): n += 1
        print(n)
    elif cmd == "ask":
        col, i, q = a[0], a[1], a[2]
        d = get(col, i) or sys.exit(f"No doc {col}/{i}")
        h = (d.get("history") or []) + [{"when": now_ist(), "what": "Needs your input: " + q, "by": opt(a, "--by", "Claude")}]
        merge(col, i, {"needsInput": q, "history": h[-20:]})
        title = d.get("title") or i
        dup = [r for r in call("GET", "/docs?collection=eq.tasks&select=id,data") if r["data"].get("postId") == i and not r["data"].get("done") and r["data"].get("kind") == "input"]
        if not dup:
            setdoc("tasks", "input-" + i[:80], {"title": f"Claude needs your input: {title}"[:200], "detail": q, "owner": "Sharad", "done": False,
                                               "order": 10, "postId": i, "kind": "input", "added": now_ist()})
        print("ok")
    elif cmd == "agent":
        merge("agents", a[0], {"lastRun": now_ist(), "lastNote": a[1]}); print("ok")
    elif cmd == "beat":
        working = opt(a, "--working", "")
        setdoc("meta", "agent", {**(get("meta", "agent") or {}), "lastCheck": now_ist(), "lastNote": a[0] if a else "",
                                 "working": [w.strip() for w in working.split(",") if w.strip()]}); print("ok")
    else:
        sys.exit("Unknown command. Run with --help.")

if __name__ == "__main__":
    import urllib.parse
    main()
