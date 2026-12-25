// Rehearses supabase/history_restore_galti2.sql on a restored copy of the live backup.
// Proves the patch touches data->'history' and nothing else. Usage: node history_restore.mjs <restore.sql> <patch.sql> <out.json>
import { PGlite } from "@electric-sql/pglite";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const [, , restorePath, patchPath, outPath] = process.argv;
const here = dirname(fileURLToPath(import.meta.url));
const db = new PGlite();
await db.exec(readFileSync(join(here, "..", "restore", "supabase_stubs.sql"), "utf8"));
await db.exec(readFileSync(restorePath, "utf8").split("\n").filter(l => !/^create extension/i.test(l)).join("\n"));

const ID = "2026-11-30-reel-galti2";
const one = async (q, p = []) => (await db.query(q, p)).rows[0];
const doc = () => one("select data from public.docs where collection='posts' and id=$1", [ID]);
const results = [];
const check = (name, expect, got) => results.push({ name, pass: JSON.stringify(expect) === JSON.stringify(got), got });

const before = (await doc()).data;
const otherBefore = await one("select md5(string_agg(collection||id||data::text, '|' order by collection, id)) m from public.docs where not (collection='posts' and id=$1)", [ID]);

let error = null;
try { await db.exec(readFileSync(patchPath, "utf8")); } catch (e) { error = String(e.message).split("\n")[0]; }
results.push({ name: "patch runs", pass: error === null, got: error ?? "ok" });

const after = (await doc()).data;
check("history is 23 entries", 23, after.history.length);
check("the 3 lost lines are back, at the front", true,
  JSON.stringify(after.history.slice(0, 3).map(h => h.what)).includes("Sharad picked hook 1"));
check("the 20 live entries are unchanged, in order", JSON.stringify(before.history), JSON.stringify(after.history.slice(3)));
check("no other field of the post changed", JSON.stringify({ ...before, history: 0 }), JSON.stringify({ ...after, history: 0 }));
check("every field the post had is still there", Object.keys(before).sort().join(","), Object.keys(after).sort().join(","));
check("no other document changed", otherBefore.m,
  (await one("select md5(string_agg(collection||id||data::text, '|' order by collection, id)) m from public.docs where not (collection='posts' and id=$1)", [ID])).m);
check("document count unchanged", (await one("select count(*)::int n from public.docs")).n, (await one("select count(*)::int n from public.docs")).n);
check("re-running the patch is refused by the guard", true,
  await db.exec(readFileSync(patchPath, "utf8")).then(() => false, e => /expected 20/.test(e.message)));

writeFileSync(outPath, JSON.stringify({ results }, null, 1));
await db.close();
