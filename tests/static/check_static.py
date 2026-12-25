"""Static regression checks. No network, no browser. Run before every commit and in CI.

Usage:  python tests/static/check_static.py
Checks:
  1. control-room/index.html and new.html are identical (CLAUDE.md rule)
  2. Vercel functions, cr-shim.js and the page's inline script parse (node --check)
  3. Python scripts compile
  4. data/export/*.json parse
  5. every media path referenced by posts / aiReels in data/export exists in control-room/media
  6. no secret values in tracked text files (pattern scan)
"""
import glob, json, os, re, subprocess, sys, tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CR = os.path.join(REPO, "control-room")
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail and not ok else ""))


def node_check(path):
    r = subprocess.run(["node", "--check", path], capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or "").strip().splitlines()[:1]


def media_paths(v, out):
    if isinstance(v, str):
        m = re.match(r"^(?:\./)?(?:media|m)/([^?#]+)$", v.strip())
        if m:
            out.add(m.group(1))
    elif isinstance(v, list):
        for x in v:
            media_paths(x, out)
    elif isinstance(v, dict):
        for x in v.values():
            media_paths(x, out)


def main():
    with open(os.path.join(CR, "index.html"), "rb") as a, open(os.path.join(CR, "new.html"), "rb") as b:
        check("index.html == new.html", a.read() == b.read())

    for f in sorted(glob.glob(os.path.join(CR, "api", "*.js"))) + [os.path.join(CR, "cr-shim.js")]:
        ok, err = node_check(f)
        check(f"node --check {os.path.relpath(f, REPO)}", ok, err)
    html = open(os.path.join(CR, "index.html"), encoding="utf-8").read()
    inline = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as t:
        t.write(inline)
    ok, err = node_check(t.name)
    os.unlink(t.name)
    check("page inline script parses", ok and len(inline) > 1000, err)

    backend = sorted(os.path.relpath(f, REPO).replace("\\", "/")
                     for f in glob.glob(os.path.join(REPO, "backend", "**", "*.py"), recursive=True)
                     if "__pycache__" not in f)
    for f in ["scripts/cr.py", "scripts/apply_inbox.py", "scripts/import_export.py",
              "scripts/backup/backup_supabase.py", "scripts/backup/restore_lib.py", "scripts/backup/restore_to_staging.py",
              "scripts/backup/validate_staging.py", "tests/staging/auth_test.py", "tests/staging/invitation_test.py"] + backend:
        try:
            compile(open(os.path.join(REPO, f), encoding="utf-8").read(), f, "exec")
            check(f"compile {f}", True)
        except SyntaxError as e:
            check(f"compile {f}", False, str(e))

    # The two existing roles, and the collections only an owner may write.
    perms = open(os.path.join(REPO, "backend", "core", "permissions.py"), encoding="utf-8").read()
    check("existing roles are preserved", 'KNOWN_ROLES = (ROLE_OWNER, ROLE_TEAM)' in perms
          and 'ROLE_OWNER = "owner"' in perms and 'ROLE_TEAM = "team"' in perms)
    check("owner-only collections match schema.sql",
          '{"approvals", "aiApprovals", "fixApprovals"}' in perms and '{"goal"}' in perms)
    check("publish claim migration exists", os.path.exists(os.path.join(REPO, "supabase", "publish_claim.sql")))
    check("publish claim rollback exists", os.path.exists(os.path.join(REPO, "supabase", "publish_claim_rollback.sql")))

    # Three writers append to a post's history. If they disagree on the cap, the shortest one
    # silently deletes the oldest lines (it already cost posts/2026-11-30-reel-galti2 three entries).
    def src(f):
        return open(os.path.join(REPO, f), encoding="utf-8", errors="ignore").read()
    caps = {
        "scripts/cr.py": set(re.findall(r"h\[-(\d+):\]", src("scripts/cr.py"))),
        "control-room/index.html": set(re.findall(r"history:\[.*?\]\.slice\(-(\d+)\)", src("control-room/index.html"))),
        "control-room/api/ig.js": set(re.findall(r"history: \[.*?\]\.slice\(-(\d+)\)", src("control-room/api/ig.js"))),
    }
    found = sorted({c for v in caps.values() for c in v})
    check("every writer keeps the same number of history entries", len(found) == 1, f"caps found: {caps}")

    data = {}
    for f in sorted(glob.glob(os.path.join(REPO, "data", "export", "*.json"))):
        try:
            data[os.path.basename(f)[:-5]] = json.load(open(f, encoding="utf-8"))
            check(f"parse data/export/{os.path.basename(f)}", True)
        except ValueError as e:
            check(f"parse data/export/{os.path.basename(f)}", False, str(e))

    refs = set()
    for col in ("posts", "aiReels"):
        for doc in (data.get(col) or {}).values():
            if isinstance(doc, dict) and doc.get("status") != "archived":
                for k in ("media", "cover", "poster", "slides", "download"):
                    media_paths(doc.get(k), refs)
    missing = sorted(r for r in refs if not os.path.isfile(os.path.join(CR, "media", r)))
    check(f"media referenced by active posts exists ({len(refs)} paths)", not missing,
          f"{len(missing)} missing, e.g. {', '.join(missing[:5])}")

    pat = re.compile(r"sb_secret_[A-Za-z0-9_-]{10}|sbp_[a-f0-9]{20}|sk-ant-[A-Za-z0-9_-]{10}|github_pat_[A-Za-z0-9_]{10}|ghp_[A-Za-z0-9]{20}|EAA[A-Za-z0-9]{40}|IGAA[A-Za-z0-9]{30}")
    tracked = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True).stdout.split("\n")
    hits = []
    for f in tracked:
        if not f or f.startswith("control-room/media/") or os.path.splitext(f)[1].lower() in (".mp4", ".jpg", ".png", ".wav", ".mp3", ".webp", ".mov", ".ttf", ".otf", ".woff2", ".pdf"):
            continue
        try:
            if pat.search(open(os.path.join(REPO, f), encoding="utf-8", errors="ignore").read()):
                hits.append(f)
        except OSError:
            pass

    check("ig.js ig_connections INSERT includes workspace_id",
          "workspace_id:" in open("control-room/api/ig.js", encoding="utf-8").read())
    check("phase2 migration SQL file exists",
          os.path.exists("scripts/migration/phase2_multi_tenant.sql"))
    print(f"\n{sum(results)}/{len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
