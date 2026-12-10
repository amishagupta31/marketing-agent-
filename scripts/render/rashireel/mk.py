import asyncio
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1920})
    for i in range(14):
      await pg.goto(f'file:///home/claude/gomax_marketing_agent/scripts/render/rashireel/r.html?n={i}');await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(400)
      await pg.screenshot(path=f'c{i}.jpg',type='jpeg',quality=92)
    await b.close()
asyncio.run(m())
