#!/usr/bin/env python3
"""Apply Control Room changes that any Claude left in data/inbox/ (for Claudes without the database key,
e.g. a claude.ai chat or a Claude on another account). Runs automatically on GitHub after every push.

Each file in data/inbox/ is JSON: one change or a list of changes.
  {"op": "merge",   "collection": "posts", "id": "2026-11-24-reel-pankha", "data": {"version": 4, "status": "ready"}}
  {"op": "history", "collection": "posts", "id": "...", "what": "v4: ...", "by": "Claude (claude.ai chat)"}
  {"op": "add",     "collection": "ideas", "data": {...}}
  {"op": "ask",     "collection": "posts", "id": "...", "question": "Confirm: ...?", "by": "Claude"}  -> "Needs your input" + Sharad task
  {"op": "set",     "collection": "reports", "id": "...", "data": {...}}
  {"op": "export",  "collection": "posts"}   -> writes the whole collection to data/export/posts.json (full JSON, read-only; lets keyless Claudes read the Control Room)
Applied files move to data/inbox/applied/. Sharad's decisions (approvals, aiApprovals, fixApprovals, meta/goal) are refused.
"""
import glob, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CR = [sys.executable, os.path.join(HERE, "cr.py")]
INBOX = os.path.join(HERE, "..", "data", "inbox")

def run(*args):
    r = subprocess.run(CR + list(args), capture_output=True, text=True)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout).strip())
    return r.stdout.strip()

def apply(c):
    op, col = c["op"], c["collection"]
    if op == "merge":   return run("merge", col, c["id"], json.dumps(c["data"], ensure_ascii=False))
    if op == "set":     return run("set", col, c["id"], json.dumps(c["data"], ensure_ascii=False))
    if op == "add":     return run("add", col, json.dumps(c["data"], ensure_ascii=False))
    if op == "history": return run("history", col, c["id"], c["what"], "--by", c.get("by") or "Claude")
    if op == "ask":     return run("ask", col, c["id"], c["question"], "--by", c.get("by") or "Claude")
    if op == "export":
        out = run("dump", col)
        d = os.path.join(HERE, "..", "data", "export"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, f"{col}.json"), "w").write(out + "\n")
        return out
    raise RuntimeError(f"unknown op {op}")

def main():
    os.makedirs(os.path.join(INBOX, "applied"), exist_ok=True)
    files = sorted(glob.glob(os.path.join(INBOX, "*.json")))
    if not files: print("inbox empty"); return
    failed = 0
    for f in files:
        name = os.path.basename(f)
        try:
            changes = json.load(open(f)); changes = changes if isinstance(changes, list) else [changes]
            for c in changes: apply(c)
            shutil.move(f, os.path.join(INBOX, "applied", name)); print("applied", name)
        except Exception as e:
            failed += 1
            os.makedirs(os.path.join(INBOX, "failed"), exist_ok=True)
            shutil.move(f, os.path.join(INBOX, "failed", name))
            open(os.path.join(INBOX, "failed", name + ".error.txt"), "w").write(str(e))
            print("FAILED", name, e)
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
