// Restores a GoMax backup into an in-memory Postgres (PGlite) and runs the security baseline against it.
// Usage: node tests/restore/pglite_restore.mjs <restore.sql> <out.json>
// Called by tests/restore/run_restore_test.py, which builds restore.sql and checks the rows against the backup manifest.
import { PGlite } from "@electric-sql/pglite";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const [, , restorePath, outPath] = process.argv;
const here = dirname(fileURLToPath(import.meta.url));
const db = new PGlite();
await db.exec(readFileSync(join(here, "supabase_stubs.sql"), "utf8"));
// Extensions are platform-provided on Supabase; the stubs above stand in for them.
const sql = readFileSync(restorePath, "utf8").split("\n").filter(l => !/^create extension/i.test(l)).join("\n");
await db.exec(sql);

const counts = {};
for (const { t } of (await db.query("select tablename t from pg_tables where schemaname='public'")).rows)
  counts[t] = (await db.query(`select count(*)::int n from public."${t}"`)).rows[0].n;
const docs = (await db.query("select collection, id, data from public.docs")).rows;

// ---- security baseline: each case runs in a transaction that is rolled back ----
const results = [];
async function as(claims, fn) {
  await db.exec("begin");
  try {
    if (claims) {
      await db.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify(claims)]);
      await db.exec(`set local role ${claims.role}`);
    }
    return await fn();
  } finally { await db.exec("rollback"); }
}
async function check(name, expect, fn) {
  let got;
  try { got = await fn(); } catch (e) { got = "error: " + String(e.message).split("\n")[0]; }
  const pass = typeof expect === "function" ? expect(got) : JSON.stringify(got) === JSON.stringify(expect);
  results.push({ name, pass, got });
}
const owner = (await db.query("select email from public.members where role='owner' limit 1")).rows[0].email;
await db.exec("insert into public.members (email, role, name) values ('team@test.local','team','Test team')");
const OWNER = { role: "authenticated", email: owner }, TEAM = { role: "authenticated", email: "team@test.local" };
const STRANGER = { role: "authenticated", email: "stranger@test.local" }, ANON = { role: "anon" }, SVC = { role: "service_role" };
const n = async q => (await db.query(q)).rows[0].n;
const post = (await db.query("select id from public.docs where collection='posts' order by id limit 1")).rows[0].id;
const merge = (c, i, p) => `select public.doc_merge('${c}','${i}','${JSON.stringify(p)}'::jsonb) n`;

await check("anon cannot read docs", v => String(v).startsWith("error: permission denied"), () => as(ANON, () => n("select count(*)::int n from public.docs")));
await check("non-member reads 0 docs", 0, () => as(STRANGER, () => n("select count(*)::int n from public.docs")));
await check("team reads all docs", counts.docs, () => as(TEAM, () => n("select count(*)::int n from public.docs")));
await check("team can edit a post", 1, () => as(TEAM, () => n(merge("posts", post, { auditProbe: true }))));
await check("team cannot write approvals", v => String(v).startsWith("error:"), () => as(TEAM, () =>
  n(`insert into public.docs (collection,id,data) values ('approvals','__probe','{"decision":"yes"}') returning 1 n`)));
await check("team cannot change meta/goal", 0, () => as(TEAM, () => n(merge("meta", "goal", { probe: 1 }))));
await check("owner can write approvals", 1, () => as(OWNER, () =>
  n(`insert into public.docs (collection,id,data) values ('approvals','__probe','{"decision":"yes"}') returning 1 n`)));
await check("team sees only own member row", 1, () => as(TEAM, () => n("select count(*)::int n from public.members")));
// Every real member in the backup, plus the test team member inserted above.
await check("owner sees all member rows", counts.members + 1, () => as(OWNER, () => n("select count(*)::int n from public.members")));
await check("browser roles cannot read ig_connections", v => String(v).startsWith("error: permission denied"), () => as(TEAM, () => n("select count(*)::int n from public.ig_connections")));
await check("restored kick_watcher is disabled", "D", async () => (await db.query("select tgenabled from pg_trigger where tgname='kick_watcher'")).rows[0].tgenabled);
await check("change request on restored copy sends nothing", 0, () => as(null, async () => {
  await db.query("insert into vault.secrets values ('github_dispatch_token','test-token')");
  await db.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify(TEAM)]);
  await db.exec("set local role authenticated");
  await db.query(merge("posts", post, { status: "changes", changeNote: "probe" }));
  await db.exec("reset role");
  return n("select count(*)::int n from net.calls");
}));
// Production behaviour, with the trigger switched on inside the rolled-back transaction:
await check("[prod behaviour] change request dispatches the client repo watcher", v => /Sanidhiaitest\/gomax_marketing_agent/.test(v), () => as(null, async () => {
  await db.exec("alter table public.docs enable trigger kick_watcher");
  await db.query("insert into vault.secrets values ('github_dispatch_token','test-token')");
  await db.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify(TEAM)]);
  await db.exec("set local role authenticated");
  await db.query(merge("posts", post, { status: "changes", changeNote: "probe 2" }));
  await db.exec("reset role");
  return (await db.query("select url from net.calls order by id desc limit 1")).rows[0]?.url || "none";
}));
await check("[prod behaviour] agent (service_role) writes never dispatch", 0, () => as(null, async () => {
  await db.exec("alter table public.docs enable trigger kick_watcher");
  await db.query("insert into vault.secrets values ('github_dispatch_token','test-token')");
  await db.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify(SVC)]);
  await db.exec("set local role service_role");
  await db.query(merge("posts", post, { status: "changes", changeNote: "probe 3" }));
  await db.exec("reset role");
  return n("select count(*)::int n from net.calls");
}));

writeFileSync(outPath, JSON.stringify({ counts, docs, results }));
console.log(`restored: ${JSON.stringify(counts)}; security checks: ${results.filter(r => r.pass).length}/${results.length} pass`);
