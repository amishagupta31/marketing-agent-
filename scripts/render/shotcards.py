import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file:///home/claude/cr/raat/voicetest.html');await pg.wait_for_timeout(1500)
        for i in range(7):
            await pg.evaluate(f'show({i})');await pg.wait_for_timeout(150)
            await pg.screenshot(path=f'/home/claude/cr/raat/card{i}.jpg',type='jpeg',quality=90)
        await b.close()
asyncio.run(main())
