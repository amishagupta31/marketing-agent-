"""Baseline UI regression test for the Control Room (main branch behaviour), in OFFLINE TEST MODE.

Runs the real page with tests/ui/mock-shim.js in place of the Supabase layer: export data, no login,
nothing leaves the machine. Fails if any request reaches Supabase, GitHub, Anthropic or Meta.

Usage:  python tests/ui/test_baseline.py [--shots <folder>]
Needs:  pip install playwright && python -m playwright install chromium
"""
import asyncio, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serve_mock import start  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

LIVE_HOSTS = ("supabase.co", "api.github.com", "api.anthropic.com", "graph.facebook.com", "upload-post.com", "vercel.app")
TABS = ["inbox", "calendar", "content", "ideas", "insights", "settings"]
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail and not ok else ""))


async def open_page(browser, base, query="", shots=None):
    pg = await browser.new_page(viewport={"width": 1440, "height": 900})
    pg.errors, pg.live = [], []
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.on("request", lambda r: pg.live.append(r.url) if any(h in r.url for h in LIVE_HOSTS) else None)
    await pg.goto(base + "?reset=1" + query + "#content")
    await pg.wait_for_function("window.mock && document.querySelectorAll('.li').length > 0", timeout=30000)
    return pg


async def open_post(pg, post):
    await pg.locator('#sideNav [data-tab="content"]').click()
    await pg.locator(".li", has_text=post["title"]).first.click()
    await pg.wait_for_timeout(400)


async def main():
    shots = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
    server, base = start()
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        pg = await open_page(browser, base)
        check("page loads in offline test mode", "OFFLINE TEST MODE" in await pg.inner_text("body"))

        for t in TABS:
            await pg.evaluate(f"location.hash = '#{t}'")
            await pg.wait_for_timeout(300)
            panel = pg.locator(f'[data-panel="{t}"]')
            visible = await panel.count() == 1 and await panel.is_visible()
            text = (await panel.inner_text()).strip() if visible else ""
            check(f"tab {t} renders", visible and len(text) > 20, f"visible={visible}, {len(text)} chars")
            if shots:
                await pg.screenshot(path=os.path.join(shots, f"tab-{t}.png"))

        posts = await pg.evaluate("mock.list('posts')")
        ready = next((x for x in posts if x.get("status") == "ready" and x.get("title")), None)
        check("export has a 'ready' post to test with", ready, "none found")
        if ready:
            await open_post(pg, ready)
            check("post detail shows tabs", await pg.locator('[data-a="dtab"]').count() >= 2)
            check("owner sees Approve and Request changes",
                  await pg.locator('[data-a="approve"]:visible').count() >= 1 and await pg.locator('[data-a="requestChanges"]:visible').count() >= 1)

            await pg.locator('[data-a="approve"]:visible').first.click()
            await pg.wait_for_timeout(600)
            appr = await pg.evaluate(f"mock.get('approvals', {ready['id']!r})")
            check("owner Approve stores decision for this exact version",
                  appr and appr.get("decision") == "yes" and appr.get("version") == (ready.get("version") or 1), repr(appr))

        # Change request on another ready post
        other = next((x for x in posts if x.get("status") == "ready" and x.get("title") and x is not ready
                      and x.get("title") != (ready or {}).get("title")), None)
        if other:
            await open_post(pg, other)
            await pg.locator('[data-a="requestChanges"]:visible').first.click()
            await pg.wait_for_timeout(300)
            await pg.locator("textarea[data-draft]:visible").first.fill("Baseline test: make the hook shorter")
            await pg.get_by_role("button", name="Send change request").first.click()
            await pg.wait_for_timeout(600)
            d = await pg.evaluate(f"mock.get('posts', {other['id']!r})")
            check("Request changes sets status 'changes' and saves the note",
                  d.get("status") == "changes" and d.get("changeNote") == "Baseline test: make the hook shorter", repr({k: d.get(k) for k in ("status", "changeNote")}))
            body = await pg.inner_text("body")
            check("changed post shows 'Claude is fixing it'", "Claude is fixing it" in body)

            # Chat message
            before = len(d.get("thread") or [])
            await pg.locator('[data-a="dtab"][data-v="chat"]').first.click()
            await pg.wait_for_timeout(300)
            await pg.locator("textarea[data-draft]:visible").first.fill("Baseline test message")
            await pg.get_by_role("button", name="Send").first.click()
            await pg.wait_for_timeout(600)
            d = await pg.evaluate(f"mock.get('posts', {other['id']!r})")
            thread = d.get("thread") or []
            check("chat message is saved and marks the post for Claude",
                  len(thread) == before + 1 and thread[-1].get("text") == "Baseline test message" and d.get("threadPending") is True,
                  f"thread {before}->{len(thread)}, pending={d.get('threadPending')}")
        else:
            check("export has a second 'ready' post", False, "none found")

        check("owner session: no request to live services", not pg.live, ", ".join(pg.live[:3]))
        check("owner session: no JavaScript errors", not pg.errors, "; ".join(pg.errors[:3]))

        # Team login cannot approve
        tp = await open_page(browser, base, "&team=1")
        if ready:
            await open_post(tp, ready)
            btn = tp.locator('[data-a="approve"]:visible')
            if await btn.count():
                await btn.first.click()
                await tp.wait_for_timeout(600)
            appr = await tp.evaluate(f"mock.get('approvals', {ready['id']!r})")
            exported = await tp.evaluate(f"fetch('/__export/approvals.json').then(r => r.json()).then(a => a[{ready['id']!r}] || null)")
            check("team login cannot create an approval", appr == exported, f"{appr!r} vs export {exported!r}")
        check("team session: no request to live services", not tp.live, ", ".join(tp.live[:3]))
        check("team session: no JavaScript errors", not tp.errors, "; ".join(tp.errors[:3]))
        await browser.close()
    server.shutdown()
    passed = sum(ok for _, ok in results)
    print(f"\n{passed}/{len(results)} passed")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    asyncio.run(main())
