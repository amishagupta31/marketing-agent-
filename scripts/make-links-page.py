"""Turn LINKS.md into ~/Desktop/GoMax Links.html (double-click to open; bookmark it). Run after editing LINKS.md."""
import html, os, re
src = open(os.path.join(os.path.dirname(__file__), "..", "LINKS.md")).read()
out, sec = [], None
for line in src.splitlines():
    if line.startswith("## "):
        if sec: out.append("</div>")
        sec = line[3:]; out.append(f'<h2>{html.escape(sec)}</h2><div class="list">')
    elif line.startswith("|") and not re.match(r"^\|\s*-", line) and not line.startswith("| What"):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2: continue
        name, link = cells[0], cells[1]
        m = re.search(r"https?://\S+", link)
        if m:
            u = m.group(0).rstrip(")")
            out.append(f'<a class="row" href="{html.escape(u)}" target="_blank"><b>{html.escape(name)}</b><span>{html.escape(link)}</span></a>')
        elif link.startswith("~") or link.startswith("docs/") or link.endswith(".md"):
            p = os.path.expanduser(link.split(" (")[0]) if link.startswith("~") else os.path.expanduser("~/Desktop/Gomax content and marketing/" + link)
            out.append(f'<a class="row" href="file://{html.escape(p)}"><b>{html.escape(name)}</b><span>{html.escape(link)}</span></a>')
        else:
            out.append(f'<div class="row"><b>{html.escape(name)}</b><span>{html.escape(link)}</span></div>')
if sec: out.append("</div>")
page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GoMax Links</title>
<style>body{{margin:0;background:#f5f2ec;color:#141a26;font:15px/1.5 -apple-system,system-ui,sans-serif}}.w{{max-width:820px;margin:0 auto;padding:32px 20px 60px}}
h1{{font-size:30px;margin:0 0 6px}}p{{color:#6b7280;margin:0 0 20px}}h2{{font-size:18px;margin:28px 0 10px}}
.list{{background:#fff;border:1px solid #e6dfd3;border-radius:14px;overflow:hidden}}.row{{display:flex;flex-direction:column;gap:2px;padding:12px 16px;border-top:1px solid #efe9df;text-decoration:none;color:inherit}}
.row:first-child{{border-top:0}}a.row:hover{{background:#faf7f1}}.row span{{color:#8b93a3;font-size:13px;word-break:break-all}}a.row b{{color:#1B3352}}</style></head>
<body><div class="w"><h1>GoMax Links</h1><p>Everything in one place. Made from LINKS.md in the GoMax folder.</p>{''.join(out)}</div></body></html>"""
dest = os.path.expanduser("~/Desktop/GoMax Links.html")
open(dest, "w").write(page); print(dest)
