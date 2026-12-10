import asyncio,os
from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':1080,'height':1920})
    await pg.goto('file:///home/claude/wrap/w2.html');await pg.wait_for_timeout(800)
    tot=await pg.evaluate('TOTAL');n=int(tot*30);os.makedirs('fr',exist_ok=True)
    import sys
    only=sys.argv[1:] 
    rng=[int(float(x)*30) for x in only] if only else range(n)
    for i in rng:
      await pg.evaluate(f'seek({i/30})');await pg.screenshot(path=f'fr/{i:05d}.jpg',type='jpeg',quality=92)
    print(n)
    await b.close()
asyncio.run(m())
