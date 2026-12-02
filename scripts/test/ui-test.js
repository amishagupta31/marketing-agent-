// Automated UI test: renders every tab for every client, clicks the main controls, reports any JS error.
const { JSDOM } = require("jsdom");
const fs = require("fs");
const PAGE = "/Users/sanidhi/Desktop/Gomax content and marketing/control-room/index.html";
let html = fs.readFileSync(PAGE, "utf8");
html = html.replace(/<script src="[^"]*supabase[^"]*"><\/script>/, "").replace(/<script src="cr-shim[^"]*"><\/script>/, "");
const rows = JSON.parse(fs.readFileSync(__dirname + "/data.json", "utf8"));
const by = {};
rows.forEach(r => (by[r.collection] = by[r.collection] || []).push(r));
const errors = [];
const dom = new JSDOM(html, { runScripts: "outside-only", pretendToBeVisual: true, url: "https://test.local/" });
const w = dom.window;
w.matchMedia = () => ({ matches: false, addListener() {}, removeListener() {} });
w.scrollTo = () => {};
w.HTMLElement.prototype.scrollIntoView = function () {};
w.console.error = (...a) => errors.push("console.error: " + a.join(" "));
const snap = c => ({ docs: (by[c] || []).map(r => ({ id: r.id, data: () => r.data, exists: true })), size: (by[c] || []).length, metadata: { fromCache: false } });
const db = {
  collection: c => ({ onSnapshot: cb => { setTimeout(() => cb(snap(c)), 0); return () => {}; }, get: async () => snap(c), add: async () => {} }),
  doc: p => { const [c, id] = p.split("/"); const r = (by[c] || []).find(x => x.id === id);
    return { onSnapshot: cb => { setTimeout(() => cb({ exists: !!r, data: () => r && r.data }), 0); return () => {}; }, update: async () => {}, set: async () => {}, delete: async () => {} }; },
};
w.claude = { use: async k => { if (k === "db") return db; if (k === "user") return { me: async () => ({ id: "test", email: "owner@test", isOwner: true }) }; throw new Error("n/a"); } };
const scripts = [...w.document.querySelectorAll("script")].filter(s => !s.src).map(s => s.textContent);
try { scripts.forEach(js => w.eval(js)); } catch (e) { errors.push("boot: " + e.stack); }
const wait = ms => new Promise(r => setTimeout(r, ms));
const $ = s => w.document.querySelector(s), $$ = s => [...w.document.querySelectorAll(s)];
const click = el => { if (el) el.dispatchEvent(new w.MouseEvent("click", { bubbles: true, cancelable: true })); };
(async () => {
  await wait(400);
  const report = [];
  for (const biz of ["gomax", "mehshafa"]) {
    const sel = $("[data-bizf]");
    if (!sel) { errors.push("no client switcher in header"); break; }
    sel.value = biz; sel.dispatchEvent(new w.Event("change", { bubbles: true })); await wait(80);
    for (const tab of ["inbox", "calendar", "content", "ideas", "insights", "settings"]) {
      try {
        click($(`[data-tab="${tab}"]`)); await wait(40);
        const panel = $(`[data-panel="${tab}"]`);
        const txt = panel.textContent.replace(/\s+/g, " ");
        const leak = biz !== "gomax" && /866|Galti|Tiku|Pankha/.test(txt) ? " | GOMAX DATA SHOWN: " + txt.match(/866|Galti|Tiku|Pankha/)[0] : "";
        report.push(`${biz}/${tab}: ${panel.hidden ? "HIDDEN" : "shown"}, ${txt.length} chars, title "${$("#ptitle").textContent.slice(0, 30)}"${leak}`);
        if (tab === "content") {
          const li = $$(".li")[0];
          if (li) {
            click(li); await wait(20);
            for (const v of ["details", "cover", "caption", "chat", "history"]) { click($(`[data-a="dtab"][data-v="${v}"]`)); await wait(10); }
            click($('[data-a="ctype"][data-v="reel"]')); await wait(10);
            const li2 = $$(".li")[0]; if (li2) { click(li2); await wait(10); }
            const kept = $("[data-a='ctype'][aria-pressed='true']");
            report.push(`  ${biz}: Reels filter kept after opening a reel: ${kept ? kept.dataset.v : "none"}`);
            click($('[data-a="ctype"][data-v="all"]')); await wait(10);
          }
        }
        if (tab === "ideas") for (const c of $$("[data-a='ifl']")) { click(c); await wait(5); }
        if (tab === "calendar") { click($("[data-a='cal'][data-v='1']")); await wait(5); click($("[data-a='cal'][data-v='0']")); }
        if (tab === "insights") { const ms = $$("[data-a='mstep']"); if (ms[1]) click(ms[1]); }
      } catch (e) { errors.push(`${biz}/${tab}: ${String(e.stack).split("\n").slice(0, 3).join(" | ")}`); }
    }
    report.push(`  ${biz} Settings: accounts [${$$("[data-acchandle]").map(i => i.dataset.acchandle).join(", ")}], connect buttons ${$$("[data-a='igConnect']").length}, profile fields ${$$("[data-biz]").length}`);
  }
  console.log(report.join("\n"));
  console.log(errors.length ? "ERRORS:\n" + [...new Set(errors)].join("\n") : "NO ERRORS");
  process.exit(0);
})();
