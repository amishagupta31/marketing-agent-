import asyncio,sys,os
from playwright.async_api import async_playwright
html, out, ts = sys.argv[1], sys.argv[2], sys.argv[3]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file://'+html); await pg.wait_for_timeout(1500)
        os.makedirs(out,exist_ok=True)
        times=[float(x) for x in ts.split(',')] if ts!='all' else [k/30 for k in range(750)]
        for i,t in enumerate(times):
            await pg.evaluate(f"seek({t})")
            await pg.screenshot(path=f'{out}/{i:04d}.jpg',type='jpeg',quality=92)
        await b.close()
asyncio.run(main())
