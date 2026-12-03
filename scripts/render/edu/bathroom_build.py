"""Bathroom carousel (6 slides, 1080x1350 design, 2160x2700 render). Usage: python3 bathroom_build.py <workdir>
workdir must hold manrope-latin-{600,700,800}-normal.woff2, p10/p20/p40.png, logo_navy.png, logo_coral.png."""
import asyncio, sys, os
from playwright.async_api import async_playwright
W = os.path.abspath(sys.argv[1])
CSS = """
@font-face{font-family:M;src:url(manrope-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:M;src:url(manrope-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:M;src:url(manrope-latin-600-normal.woff2);font-weight:600}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;font-family:M,sans-serif}
body{position:relative;background:#F5F3EF;color:#1B3352}
body.dark{background:radial-gradient(120% 80% at 80% 100%,#25466d 0%,#1B3352 45%,#0F2036 100%);color:#fff}
.logo{position:absolute;left:96px;top:96px;height:40px}
.handle{position:absolute;right:96px;top:104px;font-weight:600;font-size:24px;color:#5E6B7B}
.dark .handle{color:rgba(255,255,255,.7)}
.num{position:absolute;right:96px;bottom:96px;font-weight:600;font-size:24px;color:#8A93A0}
.dark .num{color:rgba(255,255,255,.55)}
.block{position:absolute;left:96px;top:236px;width:888px}
.label{font-weight:600;font-size:30px;display:flex;align-items:center;gap:20px;color:#5E6B7B}
.dark .label{color:rgba(255,255,255,.75)}
.label i{display:block;width:44px;height:3px;background:#E7947B}
.title{margin-top:30px;font-weight:800;font-size:84px;letter-spacing:-.035em;line-height:1.02}
.title.big{font-size:104px}
.c{color:#E7947B}
.body{margin-top:40px;font-weight:600;font-size:38px;line-height:1.38;color:#5E6B7B;max-width:560px}
.body.wide{max-width:860px}
.dark .body{color:rgba(255,255,255,.82)}
.grey{position:absolute;left:96px;bottom:96px;font-weight:600;font-size:26px;color:#8A93A0}
.dark .grey{color:rgba(255,255,255,.6)}
.prod{position:absolute;right:50px;bottom:60px;filter:drop-shadow(0 30px 40px rgba(27,51,82,.3))}
.tag{position:absolute;left:96px;bottom:96px;font-weight:700;font-size:30px;color:#fff}
"""
S = [
 dict(dark=1, label="Bathroom guide", big=1, title='Bathroom ki tile:<br>kaunsa <span class="c">adhesive</span>, kaunsa <span class="c">joint</span>?', body="Bag par likha code padho, phir bathroom banao.", body_wide=1),
 dict(label="Floor ki tile", title='<span class="c">P10</span> · C1T', body="Normal floor tiles ke liye. Code bag par likha hai.", grey="GoMax Pure Tile P10", prod=("p10.png", 620)),
 dict(label="Badi tile", title='<span class="c">P40</span> · C2TE', body="Vitrified aur badi tile ke liye.", grey="GoMax Pure Set P40", prod=("p40.png", 620)),
 dict(label="Deewar ki tile", title='<span class="c">P20</span> · C1TE', body="Deewar aur medium / badi tile ke liye.", grey="GoMax Pure Tile P20", prod=("p20.png", 620)),
 dict(dark=1, label="Joint", title='Cement ka joint kaala kyun padta hai?', body='Cement ka joint paani aur gandagi pakadta hai. Bathroom ke liye <span class="c">Purepoxy HG 1200</span>, 22 sparkle shades.', body_wide=1),
 dict(dark=1, label="Ghar ka kaam chal raha hai?", title='Save karo, apne <span class="c">mistri ko bhejo</span>', body="Sawaal ho to comment mein likho.", tag="GoMax — The Adhesive Makers", body_wide=1),
]
def html(i, s):
    d = s.get('dark')
    b = f'<img class="logo" src="{"logo_coral.png" if d else "logo_navy.png"}"><div class="handle">@_gomax_industries</div>'
    b += f'<div class="block"><div class="label"><i></i>{s["label"]}</div><div class="title{" big" if s.get("big") else ""}">{s["title"]}</div>'
    b += f'<div class="body{" wide" if s.get("body_wide") else ""}">{s["body"]}</div></div>'
    if s.get('prod'): b += f'<img class="prod" src="{s["prod"][0]}" style="height:{s["prod"][1]}px">'
    if s.get('grey'): b += f'<div class="grey">{s["grey"]}</div>'
    if s.get('tag'): b += f'<div class="tag">{s["tag"]}</div>'
    else: b += f'<div class="num">{i}/{len(S)}</div>' if not s.get('prod') else ''
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{"dark" if d else ""}">{b}</body></html>'
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={"width":1080,"height":1350}, device_scale_factor=2)
        for i, s in enumerate(S, 1):
            open(f'{W}/s{i}.html', 'w').write(html(i, s))
            await pg.goto(f'file://{W}/s{i}.html'); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{W}/s{i}.png')
            print(i, await pg.evaluate("(()=>{const b=document.querySelector('.block').getBoundingClientRect();const p=document.querySelector('.prod');return [Math.round(b.bottom), p?Math.round(p.getBoundingClientRect().top):null]})()"))
        await br.close()
asyncio.run(main())
