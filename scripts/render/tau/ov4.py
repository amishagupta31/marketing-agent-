import asyncio
from playwright.async_api import async_playwright
CSS="""@font-face{font-family:M;src:url(manrope-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:M;src:url(manrope-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:M;src:url(manrope-latin-600-normal.woff2);font-weight:600}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:M;-webkit-font-smoothing:antialiased;color:#fff}
.hdr{position:absolute;left:0;right:0;top:0;height:330px;background:linear-gradient(180deg,rgba(10,20,36,.75),rgba(10,20,36,0))}
.hdr .t{position:absolute;left:96px;top:236px;font-weight:700;font-size:30px;letter-spacing:.01em;display:flex;align-items:center;gap:16px;text-shadow:0 2px 10px rgba(0,0,0,.5)}
.hdr .t i{display:block;width:34px;height:3px;background:#E7947B}
.hdr .t b{color:#E7947B;font-weight:700}
.hdr img{position:absolute;right:96px;top:232px;height:34px;opacity:.95}
.sub{position:absolute;left:110px;right:110px;bottom:330px;text-align:center}
.sub span{display:inline;font-weight:700;font-size:46px;line-height:1.32;padding:4px 14px;background:rgba(10,20,36,.62);border-radius:10px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.sub em{font-style:normal;color:#E7947B}
.pun{position:absolute;font-weight:800;font-size:58px;letter-spacing:-.02em;color:#fff;background:#E7947B;padding:10px 26px;border-radius:16px;transform:rotate(-4deg);box-shadow:0 10px 30px rgba(0,0,0,.35)}
.pun.n{background:#1B3352;color:#fff}
.full{position:absolute;inset:0;background:radial-gradient(120% 80% at 80% 100%,#25466d 0%,#1B3352 45%,#0F2036 100%)}
.logo{position:absolute;left:96px;top:230px;height:40px}
.label{position:absolute;left:96px;font-weight:600;font-size:32px;display:flex;align-items:center;gap:18px;color:rgba(255,255,255,.85)}
.label i{display:block;width:44px;height:3px;background:#E7947B}
.title{position:absolute;left:96px;width:888px;font-weight:800;font-size:92px;letter-spacing:-.035em;line-height:1.05}
.c{color:#E7947B}
"""
def sub(who,line): return f'<div class="sub"><span><em>{who}:</em> {line}</span></div>'
O={
 "hdr": '<div class="hdr"><div class="t"><i></i>Tau Ki Adalat <b>· Mukadma 01</b></div><img src="logo_white.png"></div>',
 "s_t1": sub("Tau","Adalat ki kaarvayi shuru!"),
 "s_r1": sub("Tile Rani","Tau, iss Kaale Joint ne meri izzat mitti mein mila di!"),
 "s_k1": sub("Kaala Joint","Main toh saada cement hoon, Tau… paani aata hai, toh pee leta hoon!"),
 "s_t2": sub("Tau","Geeli jagah mein saada cement paani aur gandagi sokhta hai. Isliye kaala!"),
 "s_t3": sub("Tau","Faisla! Bathroom aur kitchen mein GoMax epoxy grout."),
 "s_t4": sub("Tau","Koi bhi chalega? <em>Nahi chalega!</em>"),
 "p1": '<div class="pun" style="right:90px;top:520px">Izzat ka sawaal!</div>',
 "p2": '<div class="pun n" style="left:90px;top:520px;transform:rotate(3deg)">Joint hai ya sponge?</div>',
 "p3": '<div class="pun" style="right:90px;top:560px">Kaala sach!</div>',
 "p4": '<div class="pun n" style="left:90px;top:540px;transform:rotate(3deg)">Pyaas band, joint tight!</div>',
 "p5": '<div class="pun" style="right:90px;top:520px">Case sealed!</div>',
 "seekh": '<div class="full"></div><img class="logo" src="logo_white.png"><div class="label" style="top:700px"><i></i>Aaj ki seekh</div><div class="title" style="top:770px">Geeli jagah ka joint = <span class="c">epoxy grout</span></div><div class="label" style="top:1260px;color:rgba(255,255,255,.6);font-size:30px">GoMax Purepoxy HG 1200 · epoxy grout</div>',
 "end": '<div class="full"></div><img style="position:absolute;left:50%;top:700px;height:96px;transform:translateX(-50%)" src="logo_white.png"><div style="position:absolute;left:0;right:0;top:840px;text-align:center;font-weight:700;font-size:44px">The Adhesive Makers</div><div style="position:absolute;left:0;right:0;top:960px;text-align:center;font-weight:800;font-size:64px;letter-spacing:-.02em">Tau Ki <span style="color:#E7947B">Adalat</span></div><div style="position:absolute;left:0;right:0;top:1050px;text-align:center;font-weight:600;font-size:32px;color:rgba(255,255,255,.75)">Agla mukadma jald · Follow karo</div><div style="position:absolute;left:0;right:0;top:1300px;text-align:center;font-weight:600;font-size:28px;color:rgba(255,255,255,.6)">@_gomax_industries</div>',
}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={"width":1080,"height":1920})
        for k,v in O.items():
            open(f'q_{k}.html','w').write(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{v}</body></html>')
            await pg.goto(f'file:///home/claude/tau/q_{k}.html');await pg.wait_for_timeout(200)
            await pg.screenshot(path=f'q_{k}.png',omit_background=True)
        await b.close()
asyncio.run(main())
