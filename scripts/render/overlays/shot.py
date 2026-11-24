import sys,asyncio
from playwright.async_api import async_playwright
async def main(html,ids,w,h,prefix):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':w,'height':h})
        await pg.goto('file://'+html); await pg.wait_for_timeout(800)
        for i in ids:
            await pg.locator('#'+i).screenshot(path=f'{prefix}{i}.png')
        await b.close()
html=sys.argv[1]; ids=sys.argv[2].split(','); w,h=int(sys.argv[3]),int(sys.argv[4]); prefix=sys.argv[5]
asyncio.run(main(html,ids,w,h,prefix))
