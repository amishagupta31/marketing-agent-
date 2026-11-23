import asyncio,sys,os
from playwright.async_api import async_playwright
D={'s1':3.2,'s2':3.6,'s3':4.4,'s4':4.4,'s5':4.4,'s6':3.6,'s7':3.4}
FPS=30
async def main(sid):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=2)
        await pg.goto('file:///home/claude/cr/reel2.html'); await pg.wait_for_timeout(1500)
        os.makedirs(f'fr2/{sid}',exist_ok=True)
        await pg.evaluate(f"show('{sid}')"); await pg.wait_for_timeout(150)
        n=int(round(D[sid]*FPS))
        for k in range(n):
            f=f'fr2/{sid}/{k:04d}.jpg'
            if os.path.exists(f): continue
            await pg.evaluate(f"seek({k*1000/FPS})")
            await pg.screenshot(path=f,type='jpeg',quality=95)
        print(sid,'done',flush=True)
        await b.close()
asyncio.run(main(sys.argv[1]))
