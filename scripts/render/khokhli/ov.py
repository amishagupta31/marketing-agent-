import asyncio
from playwright.async_api import async_playwright
CSS="""@font-face{font-family:M;src:url(manrope-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:M;src:url(manrope-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:M;src:url(manrope-latin-600-normal.woff2);font-weight:600}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:M;-webkit-font-smoothing:antialiased;color:#fff}
.hdr{position:absolute;left:0;right:0;top:0;height:420px;background:linear-gradient(180deg,rgba(10,20,36,.88),rgba(10,20,36,.55) 55%,rgba(10,20,36,0))}
.hdr .t{position:absolute;left:96px;top:240px;font-weight:700;font-size:30px;display:flex;align-items:center;gap:16px;text-shadow:0 2px 10px rgba(0,0,0,.5)}
.hdr .t i{display:block;width:34px;height:3px;background:#E7947B}.hdr .t b{color:#E7947B;font-weight:700}
.hdr img{position:absolute;right:96px;top:236px;height:34px}
.sub{position:absolute;left:100px;right:100px;bottom:BOTpx;text-align:center}
.sub span{display:inline;font-weight:700;font-size:46px;line-height:1.32;padding:4px 14px;background:rgba(10,20,36,.62);border-radius:10px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.sub em{font-style:normal;color:#E7947B}
.burst{position:absolute;left:0;top:0;width:520px;height:340px;display:flex;align-items:center;justify-content:center}
.burst svg{position:absolute;inset:0}.burst b{position:relative;font-weight:800;font-size:96px;letter-spacing:-.03em;color:#1B3352;transform:rotate(-8deg)}
.ring{position:absolute;left:0;top:0;width:400px;height:400px;border-radius:50%;border:6px solid rgba(255,255,255,.85);box-shadow:0 0 30px rgba(255,255,255,.4)}
.xl{position:absolute;left:96px;font-weight:800;font-size:58px;letter-spacing:-.03em;line-height:1.1;text-shadow:0 3px 18px rgba(0,0,0,.8)}
.xl small{display:flex;align-items:center;gap:16px;font-weight:600;font-size:30px;letter-spacing:0;color:rgba(255,255,255,.85);margin-bottom:10px}
.xl small i{display:block;width:44px;height:3px;background:#E7947B}.xl em{font-style:normal;color:#E7947B}
.scan{position:absolute;left:0;right:0;top:0;height:90px;background:linear-gradient(180deg,rgba(231,148,123,0),rgba(231,148,123,.22) 70%,rgba(255,220,205,.85) 96%,rgba(231,148,123,0))}
.chk{position:absolute;left:96px;top:420px;font-weight:800;font-size:72px;letter-spacing:-.03em;text-shadow:0 3px 18px rgba(0,0,0,.6);display:flex;align-items:center;gap:22px}
.chk span{display:inline-flex;width:84px;height:84px;border-radius:50%;background:#E7947B;align-items:center;justify-content:center}
.nahi{position:absolute;left:96px;top:430px;font-weight:800;font-size:76px;letter-spacing:-.035em;line-height:1.02;text-shadow:0 3px 18px rgba(0,0,0,.6)}
.nahi small{display:block;font-weight:600;font-size:32px;letter-spacing:0;color:rgba(255,255,255,.85);margin-bottom:12px}
.full{position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 72%,#2c5280 0%,#1B3352 48%,#0F2036 100%)}
"""
def sub(who,line,bot=330,r=100): return f'<div class="sub" style="bottom:{bot}px;right:{r}px"><span><em>{who}:</em> {line}</span></div>'
burst_svg='<svg viewBox="0 0 520 340"><polygon fill="#F5D76E" stroke="#1B3352" stroke-width="8" stroke-linejoin="round" points="260,6 300,92 392,30 368,124 508,110 404,180 500,262 372,240 386,330 300,268 250,336 214,262 120,322 140,236 12,250 110,178 20,96 146,120 140,26 214,98"/></svg>'
O={
 "hdr":'<div class="hdr"><div class="t"><i></i>Khokhli Tile <b>· Sikka test</b></div><img src="logo_white.png"></div>',
 "burst":f'<div class="burst">{burst_svg}<b>THUK!</b></div>',
 "ring":'<div class="ring"></div>',
 "s_boy":sub("Beta","Mumma, ye tile toh <em>khokhli</em> bolti hai!"),
 "s_mum":sub("Mummy","Abhi chhe mahine pehle hi toh lagwayi thi…"),
 "s_t1":sub("Tau","Behenji… neeche masala poora nahi laga. Khaali jagah reh gayi… yahin se tile tootegi."),
 "s_x":sub("Tau","Cement ki moti, oonchi-neechi layer… sookh ke sikudi, <em>peeche gap.</em>"),
 "s_kb":sub("Tau","Koi bhi chalega? <em>Nahi chalega!</em>"),
 "s_t2":sub("Tau","GoMax Tile Adhesive. Kanghi karke lagao… poori pakad, koi <em>khaali jagah nahi.</em>",330,330),
 "s_t3":sub("Tau","Sahi tarika: adhesive, <em>notch trowel</em> se kanghi karke."),
 "x1":'<div class="xl" style="top:430px"><small><i></i>Tile ke neeche</small>Moti, oonchi-neechi layer</div>',
 "x2":'<div class="xl" style="top:600px">Sookh ke sikudi = <em>peeche gap</em></div>',
 "scan":'<div class="scan"></div>',
 "nahi":'<div class="nahi"><small>Koi bhi masala?</small>Nahi <span style="color:#E7947B">chalega.</span></div>',
 "chk":'<div class="chk"><span><svg width="46" height="46" viewBox="0 0 24 24"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span>Poori pakad</div>',
 "end_bg":'<div class="full"></div><img src="logo_white.png" style="position:absolute;left:96px;top:328px;height:40px"><div style="position:absolute;right:96px;top:334px;font-weight:600;font-size:24px;color:rgba(255,255,255,.75)">@_gomax_industries</div>',
 "end_t":'<div style="position:absolute;left:96px;right:96px;top:520px"><div style="display:flex;align-items:center;gap:18px;font-weight:600;font-size:30px;color:rgba(255,255,255,.85)"><i style="display:block;width:44px;height:3px;background:#E7947B"></i>Sikka baja ke dekho</div><div style="margin-top:26px;font-weight:800;font-size:96px;letter-spacing:-.035em;line-height:1.02">Aapki tile <span style="color:#E7947B">khokhli</span> ya solid?</div></div>',
 "end_bags":'<div style="position:absolute;left:0;right:0;top:880px;height:560px"><div style="position:absolute;left:50%;bottom:0;width:640px;height:60px;transform:translateX(-50%);background:radial-gradient(closest-side,rgba(0,0,0,.45),rgba(0,0,0,0))"></div><img src="p10.png" style="position:absolute;left:170px;bottom:20px;height:470px"><img src="p40.png" style="position:absolute;left:590px;bottom:20px;height:490px"></div>',
 "end_c":'<div style="position:absolute;left:0;right:0;top:1470px;text-align:center"><div style="font-weight:600;font-size:32px;color:rgba(255,255,255,.85)">Comment karo: <b style="color:#fff;font-weight:800">khokhli</b> ya <b style="color:#fff;font-weight:800">solid</b></div><div style="margin-top:22px;font-weight:800;font-size:46px;color:#E7947B;letter-spacing:-.02em">Rates ke liye DM karo</div><div style="margin-top:12px;font-weight:600;font-size:30px;color:#fff">Architect, mason ya contractor? Aapke liye special offers</div></div>',
 "bag":'<img src="p40.png" style="position:absolute;left:0;top:0;height:470px;filter:drop-shadow(0 18px 18px rgba(0,0,0,.45))">',
}
SIZES={"burst":(520,340),"ring":(400,400),"bag":(300,480),"scan":(1080,90)}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for k,v in O.items():
            w,h=SIZES.get(k,(1080,1920))
            pg=await b.new_page(viewport={"width":w,"height":h})
            css=CSS.replace("html,body{width:1080px;height:1920px",f"html,body{{width:{w}px;height:{h}px")
            open(f'q_{k}.html','w').write(f'<html><head><meta charset="utf-8"><style>{css}</style></head><body>{v}</body></html>')
            await pg.goto(f'file:///home/claude/kh10/q_{k}.html');await pg.wait_for_timeout(200)
            await pg.screenshot(path=f'q_{k}.png',omit_background=True); await pg.close()
        await b.close()
asyncio.run(main())
