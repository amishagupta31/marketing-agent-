import asyncio
from playwright.async_api import async_playwright
CSS="""@font-face{font-family:M;src:url(manrope-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:M;src:url(manrope-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:M;src:url(manrope-latin-600-normal.woff2);font-weight:600}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:M;-webkit-font-smoothing:antialiased;color:#fff}
.top{position:absolute;left:0;right:0;top:0;height:560px;background:linear-gradient(180deg,rgba(10,20,36,.92),rgba(10,20,36,.6) 55%,rgba(10,20,36,0))}
.bot{position:absolute;left:0;right:0;bottom:0;height:900px;background:linear-gradient(0deg,rgba(10,20,36,.0) 0%,rgba(10,20,36,.0) 22%,rgba(10,20,36,.85) 40%,rgba(10,20,36,.85) 60%,rgba(10,20,36,0) 100%)}
.logo{position:absolute;left:96px;top:230px;height:40px}
.label{position:absolute;left:96px;font-weight:600;font-size:32px;display:flex;align-items:center;gap:18px;color:rgba(255,255,255,.85)}
.label i{display:block;width:44px;height:3px;background:#E7947B}
.title{position:absolute;left:96px;width:888px;font-weight:800;font-size:110px;letter-spacing:-.035em;line-height:1}
.c{color:#E7947B}
.cap{position:absolute;left:96px;width:888px;bottom:560px}
.who{font-weight:700;font-size:34px;color:#E7947B;margin-bottom:12px}
.line{font-weight:800;font-size:60px;line-height:1.12;letter-spacing:-.02em;text-shadow:0 4px 18px rgba(0,0,0,.45)}
.full{position:absolute;inset:0;background:radial-gradient(120% 80% at 80% 100%,#25466d 0%,#1B3352 45%,#0F2036 100%)}
"""
O={
 "title": '<div class="top" style="height:820px"></div><img class="logo" src="logo_white.png"><div class="label" style="top:330px"><i></i>Mukadma No. 01</div><div class="title" style="top:390px">Tau Ki<br><span class="c">Adalat</span></div>',
 "c1a": '<div class="bot"></div><div class="cap"><div class="who">Tau</div><div class="line">"Adalat ki kaarvayi shuru!"</div></div>',
 "c1b": '<div class="bot"></div><div class="cap"><div class="who">Tile Rani</div><div class="line">"Tau, iss Kaale Joint ne meri izzat mitti mein mila di!"</div></div>',
 "c2": '<div class="bot"></div><div class="cap"><div class="who">Kaala Joint</div><div class="line">"Main toh saada cement hoon Tau… paani aata hai, pee leta hoon."</div></div>',
 "c3lab": '<div class="top" style="height:460px"></div><div class="label" style="top:250px"><i></i>Saboot</div>',
 "c3": '<div class="bot"></div><div class="cap"><div class="who">Tau</div><div class="line">"Geeli jagah mein saada cement paani aur gandagi sokhta hai. Isliye kaala!"</div></div>',
 "c4a": '<div class="bot"></div><div class="cap"><div class="who">Faisla</div><div class="line">Bathroom aur kitchen ke joint mein <span class="c">epoxy grout</span>.</div></div>',
 "c4b": '<div class="bot"></div><div class="cap"><div class="who">Tau</div><div class="line">"Koi bhi chalega? <span class="c">Nahi chalega!</span>"</div></div>',
 "seekh": '<div class="full"></div><img class="logo" src="logo_white.png"><div class="label" style="top:700px"><i></i>Aaj ki seekh</div><div class="title" style="top:770px;font-size:92px;line-height:1.05">Geeli jagah ka joint = <span class="c">epoxy grout</span></div><div class="label" style="top:1260px;color:rgba(255,255,255,.6);font-size:30px">GoMax Purepoxy HG 1200 · epoxy grout</div>',
 "end": '<div class="full"></div><img style="position:absolute;left:50%;top:760px;height:96px;transform:translateX(-50%)" src="logo_white.png"><div style="position:absolute;left:0;right:0;top:900px;text-align:center;font-weight:700;font-size:44px">The Adhesive Makers</div><div style="position:absolute;left:0;right:0;top:1000px;text-align:center;font-weight:600;font-size:32px;color:#E7947B">Tau Ki Adalat · agla mukadma jald</div><div style="position:absolute;left:0;right:0;top:1300px;text-align:center;font-weight:600;font-size:28px;color:rgba(255,255,255,.6)">@_gomax_industries</div>',
}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={"width":1080,"height":1920})
        for k,v in O.items():
            open(f'o_{k}.html','w').write(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{v}</body></html>')
            await pg.goto(f'file:///home/claude/tau/o_{k}.html');await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'o_{k}.png',omit_background=True)
        await b.close()
asyncio.run(main())
