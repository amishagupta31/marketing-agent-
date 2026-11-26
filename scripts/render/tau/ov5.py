import asyncio, re
from playwright.async_api import async_playwright
exec(open('ov4.py').read().split('async def main')[0])  # reuse CSS, O
O["seekh"]=O["seekh"].replace('<span class="c">epoxy grout</span>','<span class="c">GoMax epoxy grout</span>')
# thought bubbles: name -> (text, bubble left, top, dots [(x,y,r)...] from thinker's head toward bubble)
B={
 "p1":("Izzat ka <b>sawaal!</b>",110,760,[(300,1110,13),(322,1030,19),(348,945,25)]),
 "p2":("Joint hai ya <b>sponge?</b>",60,520,[(715,415,13),(690,470,19),(655,530,25)]),
 "p3":("Kaala <b>sach!</b>",600,880,[(800,630,13),(830,710,19),(858,800,25)]),
 "p4":("Pyaas band,<br><b>joint tight!</b>",-60,300,[(590,530,13),(628,490,19),(670,445,25)]),
 "p5":("Case <b>sealed!</b>",-60,330,[(590,530,13),(628,490,19),(670,445,25)]),
}
GL=""".bub{position:absolute;padding:22px 40px 24px;border-radius:64px;font-weight:800;font-size:54px;line-height:1.12;letter-spacing:-.02em;color:#fff;text-align:center;
 background:linear-gradient(160deg,rgba(255,255,255,.30),rgba(27,51,82,.30) 55%,rgba(27,51,82,.38));border:2.5px solid rgba(255,255,255,.75);
 box-shadow:inset 0 2px 0 rgba(255,255,255,.7),inset 0 -10px 24px rgba(255,255,255,.08),0 14px 36px rgba(0,0,0,.28);text-shadow:0 2px 14px rgba(10,20,36,.8),0 0 2px rgba(10,20,36,.6)}
.bub b{color:#FFD9CC;font-weight:800}
.bub:before{content:"";position:absolute;left:38px;right:38px;top:7px;height:16px;border-radius:12px;background:linear-gradient(180deg,rgba(255,255,255,.55),rgba(255,255,255,0))}
.dot{position:absolute;border-radius:50%;background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.95),rgba(255,255,255,.55) 45%,rgba(255,255,255,.32));border:2.5px solid #fff;box-shadow:0 6px 16px rgba(0,0,0,.25)}
.mask .bub{background:#fff;border-color:#fff;color:#fff;box-shadow:none;text-shadow:none}.mask .bub b{color:#fff}.mask .bub:before{display:none}
"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={"width":1080,"height":1920})
        async def shot(name,body,bg=False,cls=""):
            open(f'q_{name}.html','w').write(f'<html><head><meta charset="utf-8"><style>{CSS}{GL}</style></head><body class="{cls}" style="{"background:#000" if bg else ""}">{body}</body></html>')
            await pg.goto(f'file:///home/claude/tau/q_{name}.html');await pg.wait_for_timeout(150)
            await pg.screenshot(path=f'q_{name}.png',omit_background=not bg)
        await shot("seekh",O["seekh"])
        for k,(txt,l,t,dots) in B.items():
            pos=f'right:{-l}px' if l<0 else f'left:{l}px'
            bub=f'<div class="bub" style="{pos};top:{t}px">{txt}</div>'
            await shot(f"{k}b",bub); await shot(f"{k}m",bub,bg=True,cls="mask")
            for i,(x,y,r) in enumerate(dots):
                await shot(f"{k}d{i}",f'<div class="dot" style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px"></div>')
        await b.close()
asyncio.run(main())
