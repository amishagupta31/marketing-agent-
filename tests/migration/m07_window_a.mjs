// Tests Phase-2 WINDOW A (M-01 … M-07) against a real backup restored into in-memory Postgres (PGlite).
// Staging does not exist yet, so this stands in for it: same SQL, same data, nothing remote is touched.
// Usage: node tests/migration/m07_window_a.mjs <restore.sql> <window_a.sql> <auth_users.json> <out.json>
import { PGlite } from "@electric-sql/pglite";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const [, , restorePath, migrationPath, authPath, outPath, rollbackPath] = process.argv;
const here = dirname(fileURLToPath(import.meta.url));
const db = new PGlite();
await db.exec(readFileSync(join(here, "..", "restore", "supabase_stubs.sql"), "utf8"));
const restore = readFileSync(restorePath, "utf8").split("\n").filter(l => !/^create extension/i.test(l)).join("\n");
await db.exec(restore);

// Seed auth.users from the backup so M-03 (members -> workspace_members) is exercised for real.
for (const u of JSON.parse(readFileSync(authPath, "utf8")))
  await db.query("insert into auth.users (id, email, created_at) values ($1,$2,$3)", [u.id, u.email, u.created_at]);

const results = [];
const check = async (name, expect, fn) => {
  let got;
  try { got = await fn(); } catch (e) { got = "error: " + String(e.message).split("\n")[0]; }
  const pass = typeof expect === "function" ? expect(got) : JSON.stringify(got) === JSON.stringify(expect);
  results.push({ name, pass, got });
};
const n = async q => (await db.query(q)).rows[0].n;
const rows = async q => (await db.query(q)).rows;
async function tx(fn) {                      // a probe that must leave no trace
  await db.exec("begin");
  try { return await fn(); } finally { await db.exec("rollback"); }
}
async function as(claims, fn) {              // run one case as a logged-in role, then roll it back
  await db.exec("begin");
  try {
    await db.query("select set_config('request.jwt.claims', $1, true)", [JSON.stringify(claims)]);
    await db.exec(`set local role ${claims.role}`);
    return await fn();
  } finally { await db.exec("rollback"); }
}
const cols = async t => rows(`select column_name, data_type, is_nullable from information_schema.columns
                              where table_schema='public' and table_name='${t}' order by column_name`);

// ---------------------------------------------------------------- before --
const before = {
  ig_cols: await cols("ig_connections"),
  counts: {
    docs: await n("select count(*)::int n from public.docs"),
    members: await n("select count(*)::int n from public.members"),
    ig_connections: await n("select count(*)::int n from public.ig_connections"),
  },
  docs_digest: await n("select count(*)::int n from public.docs where data is not null"),
  fingerprint: (await rows("select md5(string_agg(collection||'|'||id||'|'||data::text, '~' order by collection, id)) m from public.docs"))[0].m,
  members: (await rows("select md5(string_agg(email||'|'||role, '~' order by email)) m from public.members where email <> 'team@test.local'"))[0].m,
  docs_policy: (await rows("select coalesce(with_check,'') w from pg_policies where tablename='docs' and policyname='docs_insert'"))[0].w,
};
const owner = (await rows("select email from public.members where role='owner' order by email limit 1"))[0].email;
const OWNER = { role: "authenticated", email: owner };
const TEAM  = { role: "authenticated", email: "team@test.local" };
await db.exec("insert into public.members (email, role, name) values ('team@test.local','team','Test team')");
const post = (await rows("select id from public.docs where collection='posts' order by id limit 1"))[0].id;

// P-1: today's production shape — api/ig.js:205 sends workspace_id, the column does not exist.
await check("BEFORE: ig.js INSERT with workspace_id is rejected (column missing)",
  v => String(v).startsWith("error:"), () => tx(() => n(
  `insert into public.ig_connections (account_id, ig_user_id, username, account_type, token, workspace_id)
   values ('main','1','gomax','BUSINESS','tok','gomax') returning 1 n`)));

// --------------------------------------------------------------- migrate --
let migrationError = null;
try { await db.exec(readFileSync(migrationPath, "utf8")); }
catch (e) { migrationError = String(e.message).split("\n")[0]; }
results.push({ name: "WINDOW A applies cleanly", pass: migrationError === null, got: migrationError ?? "ok" });

// ----------------------------------------------------------------- after --
const after = {
  ig_cols: await cols("ig_connections"),
  counts: {
    docs: await n("select count(*)::int n from public.docs"),
    members: await n("select count(*)::int n from public.members"),
    ig_connections: await n("select count(*)::int n from public.ig_connections"),
  },
};

// --- schema -----------------------------------------------------------------
await check("M-07: ig_connections.workspace_id exists and is NOT NULL", [{ column_name: "workspace_id", data_type: "text", is_nullable: "NO" }],
  () => rows(`select column_name, data_type, is_nullable from information_schema.columns
              where table_schema='public' and table_name='ig_connections' and column_name='workspace_id'`));
await check("M-07: the 7 original ig_connections columns are unchanged",
  JSON.stringify(before.ig_cols), async () => JSON.stringify((await cols("ig_connections")).filter(c => c.column_name !== "workspace_id")));
await check("M-07: workspace_id has a foreign key to public.workspaces", 1, () => n(
  `select count(*)::int n from information_schema.table_constraints tc
     join information_schema.key_column_usage k using (constraint_name, table_schema)
   where tc.table_name='ig_connections' and tc.constraint_type='FOREIGN KEY' and k.column_name='workspace_id'`));

// --- data preservation ------------------------------------------------------
await check("data: docs row count unchanged", before.counts.docs, () => Promise.resolve(after.counts.docs));
await check("data: members row count unchanged (+1 test member)", before.counts.members + 1, () => Promise.resolve(after.counts.members));
await check("data: ig_connections still empty", 0, () => Promise.resolve(after.counts.ig_connections));
await check("data: no doc lost its data payload", before.docs_digest, () => n("select count(*)::int n from public.docs where data is not null"));
await check("data: every doc got workspace_id = gomax except businesses/mehshafa", 0, () => n(
  `select count(*)::int n from public.docs
   where workspace_id is distinct from case when collection='businesses' and id in (select id from public.workspaces) then id else 'gomax' end`));

// --- RLS on the token table -------------------------------------------------
await check("RLS: ig_connections still has row-level security on with no policies", { rls: true, policies: 0 }, async () => ({
  rls: (await rows("select relrowsecurity r from pg_class where relname='ig_connections'"))[0].r,
  policies: await n("select count(*)::int n from pg_policies where tablename='ig_connections'") }));
await check("RLS: a team login still cannot read Instagram tokens",
  v => String(v).startsWith("error: permission denied"), () => as(TEAM, () => n("select count(*)::int n from public.ig_connections")));
await check("RLS: an owner login still cannot read Instagram tokens",
  v => String(v).startsWith("error: permission denied"), () => as(OWNER, () => n("select count(*)::int n from public.ig_connections")));

// --- application compatibility ----------------------------------------------
await check("app: api/ig.js:205 INSERT (workspace_id 'gomax') now succeeds", 1, () => tx(() => n(
  `insert into public.ig_connections (account_id, ig_user_id, username, account_type, token, workspace_id)
   values ('main','1','gomax','BUSINESS','tok','gomax') returning 1 n`)));
await check("app: an INSERT without workspace_id still works, defaulting to gomax", "gomax", () => tx(async () => {
  await db.query(`insert into public.ig_connections (account_id, ig_user_id, username, account_type, token)
                  values ('new','2','x','BUSINESS','tok')`);
  return (await rows("select workspace_id w from public.ig_connections where account_id='new'"))[0].w; }));
await check("app: an INSERT naming an unknown workspace is rejected (foreign key)",
  v => String(v).startsWith("error:"), () => tx(() => n(
  `insert into public.ig_connections (account_id, ig_user_id, username, account_type, token, workspace_id)
   values ('new','2','x','BUSINESS','tok','nope') returning 1 n`)));
await check("app: doc_merge (cr.py / index.html edit path) still works", 1, () => as(TEAM, () =>
  n(`select public.doc_merge('posts','${post}','{"auditProbe":true}'::jsonb) n`)));
await check("app: cr.py setdoc / ig.js mergeDoc create a NEW doc without workspace_id", "gomax", () => tx(async () => {
  await db.query(`insert into public.docs (collection, id, data) values ('tasks','__m07_probe','{"t":1}')`);
  return (await rows("select workspace_id w from public.docs where collection='tasks' and id='__m07_probe'"))[0].w; }));
// PostgREST turns Prefer: resolution=merge-duplicates into INSERT ... ON CONFLICT DO UPDATE.
// NOT NULL is checked on the proposed tuple, so even updating a document that already exists fails.
await check("app: upserting an EXISTING doc without workspace_id still works", 1, () => tx(() => n(
  `insert into public.docs (collection, id, data) values ('posts','${post}','{"t":1}')
   on conflict (collection, id) do update set data = excluded.data returning 1 n`)));
// The Approve button: cr-shim.js .set() on approvals/<id>, as the owner, sending no workspace_id.
await check("app: the Approve button still works (owner .set() on approvals, no workspace_id)", "gomax", () => as(OWNER, async () => {
  await db.query(`insert into public.docs (collection, id, data)
                  values ('approvals','${post}','{"decision":"yes","version":1}')
                  on conflict (collection, id) do update set data = excluded.data`);
  return (await rows(`select workspace_id w from public.docs where collection='approvals' and id='${post}'`))[0].w; }));
await check("app: a team login still cannot approve after the migration",
  v => String(v).startsWith("error:"), () => as(TEAM, () => n(
  `insert into public.docs (collection, id, data) values ('approvals','__probe','{"decision":"yes"}') returning 1 n`)));
await check("app: an explicit NULL workspace_id is still refused",
  v => String(v).startsWith("error:"), () => tx(() => n(
  `insert into public.docs (collection, id, data, workspace_id) values ('tasks','__null_probe','{"t":1}',null) returning 1 n`)));
await check("app: service role creating a new doc WITH workspace_id succeeds", 1, () => tx(() => n(
  `insert into public.docs (collection, id, data, workspace_id) values ('tasks','__m07_probe2','{"t":1}','gomax') returning 1 n`)));

// --- existing authorisation baseline still holds ----------------------------
await check("baseline: team can still read all docs", after.counts.docs, () => as(TEAM, () => n("select count(*)::int n from public.docs")));
await check("baseline: team still cannot write approvals", v => String(v).startsWith("error:"), () => as(TEAM, () =>
  n(`insert into public.docs (collection,id,data,workspace_id) values ('approvals','__probe','{"decision":"yes"}','gomax') returning 1 n`)));
await check("baseline: owner can still write approvals", 1, () => as(OWNER, () =>
  n(`insert into public.docs (collection,id,data,workspace_id) values ('approvals','__probe','{"decision":"yes"}','gomax') returning 1 n`)));
await check("baseline: team still cannot change meta/goal", 0, () => as(TEAM, () =>
  n(`select public.doc_merge('meta','goal','{"probe":1}'::jsonb) n`)));

// --- M-03 member migration ---------------------------------------------------
await check("M-03: every real member reached workspace_members", true, async () => {
  const m = await n("select count(*)::int n from public.members where email <> 'team@test.local'");
  const w = await n("select count(*)::int n from public.workspace_members");
  return m === w; });
await check("M-03: roles map owner -> workspace_owner, team -> team_member", [], () => rows(
  `select m.email, m.role, wm.role wrole from public.members m
     join auth.users u on lower(u.email)=lower(m.email)
     left join public.workspace_members wm on wm.user_id = u.id
   where wm.role is distinct from case when m.role='owner' then 'workspace_owner' else 'team_member' end`));

// --- rollback ----------------------------------------------------------------
// Window A is additive, so the rollback must put the database back exactly as it was.
if (rollbackPath) {
  let rbError = null;
  try { await db.exec(readFileSync(rollbackPath, "utf8")); } catch (e) { rbError = String(e.message).split("\n")[0]; }
  results.push({ name: "ROLLBACK applies cleanly", pass: rbError === null, got: rbError ?? "ok" });

  await check("rollback: workspace_id is gone from both tables", 0, () => n(
    `select count(*)::int n from information_schema.columns
     where table_schema='public' and column_name='workspace_id' and table_name in ('docs','ig_connections')`));
  await check("rollback: the four new tables are gone", 0, () => n(
    `select count(*)::int n from pg_tables where schemaname='public'
     and tablename in ('workspaces','workspace_members','invitations','audit_log')`));
  await check("rollback: ig_connections is back to its original 7 columns",
    JSON.stringify(before.ig_cols), async () => JSON.stringify(await cols("ig_connections")));
  await check("rollback: every document is byte-identical to before the migration", before.fingerprint,
    async () => (await rows("select md5(string_agg(collection||'|'||id||'|'||data::text, '~' order by collection, id)) m from public.docs"))[0].m);
  await check("rollback: real members are untouched", before.members,
    async () => (await rows("select md5(string_agg(email||'|'||role, '~' order by email)) m from public.members where email <> 'team@test.local'"))[0].m);
  await check("rollback: docs_insert is back to the original rule", before.docs_policy,
    async () => (await rows("select coalesce(with_check,'') w from pg_policies where tablename='docs' and policyname='docs_insert'"))[0].w);
  await check("rollback: the Approve button works again", 1, () => as(OWNER, () => n(
    `insert into public.docs (collection,id,data) values ('approvals','__rb_probe','{"decision":"yes"}') returning 1 n`)));
  await check("rollback: a team login still cannot approve", v => String(v).startsWith("error:"), () => as(TEAM, () => n(
    `insert into public.docs (collection,id,data) values ('approvals','__rb_probe','{"decision":"yes"}') returning 1 n`)));
  await check("rollback: team can still read all docs", after.counts.docs, () => as(TEAM, () => n("select count(*)::int n from public.docs")));
}

writeFileSync(outPath, JSON.stringify({ before, after, results }, null, 1));
await db.close();
