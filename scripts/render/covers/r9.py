import asyncio,urllib.parse as u
from playwright.async_api import async_playwright
J=[('factory',dict(bg='fr_factory2.png',op='50% 30%',z='1.0',a='Aapki site tak',b='Yahin se',c='har GoMax bag',k='Made at GoMax · Factory',pos='bottom',ty='300')),
   ('sampling',dict(bg='fr_sampling.png',op='50% 20%',z='1.6',zo='68% 0%',a='Epoxy ka',b='Sampling',c='kaise hota hai?',k='Site pe · Step by step',pos='top'))]
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1920})
    for n,(name,q) in enumerate(J):
      await pg.goto('file:///home/claude/covers/u/c8.html?n=%d&'%n+u.urlencode(q));await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(700)
      await pg.screenshot(path=f'v9_{name}.jpg',type='jpeg',quality=95)
    await b.close()
asyncio.run(m())
