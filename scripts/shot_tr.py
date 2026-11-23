import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file:///home/claude/cr/ai/overlays.html'); await pg.wait_for_timeout(1500)
        for i in ['o1','o2','o3','o4','o5']:
            await pg.locator('#'+i).screenshot(path=f'{i}.png',omit_background=True)
        await pg.locator('#e1').screenshot(path='e1.png')
        await b.close()
asyncio.run(main())
