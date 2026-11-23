"""Turn a Control Room JSON export into SQL that loads it into public.docs. Usage:
   python3 scripts/import_export.py data/control-room-export-2026-11-23.json | scripts/sb_query.sh"""
import json, sys
d = json.load(open(sys.argv[1]))["collections"]
def q(s): return "'" + s.replace("'", "''") + "'"
rows = []
for col, items in d.items():
    for it in items:
        it = dict(it); i = str(it.pop("id"))
        rows.append(f"({q(col)},{q(i)},{q(json.dumps(it, ensure_ascii=False))}::jsonb)")
print("insert into public.docs (collection,id,data) values\n" + ",\n".join(rows) +
      "\non conflict (collection,id) do update set data = excluded.data, updated_at = now();")
print("select collection, count(*) from public.docs group by 1 order by 1;")
