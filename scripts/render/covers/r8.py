import asyncio,sys,urllib.parse as u
from playwright.async_api import async_playwright
J=[('galti1',dict(bg='u_1758448018619-4cbe2250b9ad.jpg',a='Is <span class=hl>bathroom</span> mein',b='3 galtiyan',c='kitni pakdi?',k='Galti pakdo · 01',rings='414|1245|180,640|1520|150,249|1494|140')),
   ('galti2',dict(bg='k_1652961221375-6229694d3de9.jpg',a='Is <span class=hl>kitchen</span> mein',b='3 galtiyan',c='kitni pakdi?',k='Galti pakdo · 02',rings='570|1095|160,330|1395|160,696|1449|150'))]
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1920})
    for n,(name,q) in enumerate(J):
      await pg.goto('file:///home/claude/covers/u/c8.html?n=%d&'%n+u.urlencode(q));await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(700)
      await pg.screenshot(path=f'v8_{name}.jpg',type='jpeg',quality=95)
    await b.close()
asyncio.run(m())
