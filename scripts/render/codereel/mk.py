import asyncio
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1920})
    for i in range(8):
      await pg.goto(f'file:///home/claude/gomax_marketing_agent/scripts/render/codereel/s.html?n={i}');await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(500)
      await pg.screenshot(path=f'sc{i}.png')
    await b.close()
asyncio.run(m())
