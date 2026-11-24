import sys,asyncio
from playwright.async_api import async_playwright
async def main(html,ids,w,h,prefix,scale):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':w,'height':h},device_scale_factor=scale)
        await pg.goto('file://'+html); await pg.wait_for_timeout(1500)
        for i in ids: await pg.locator('#'+i).screenshot(path=f"{prefix}{i}.png",omit_background=True)
        await b.close()
a=sys.argv; asyncio.run(main(a[1],a[2].split(','),int(a[3]),int(a[4]),a[5],float(a[6])))
