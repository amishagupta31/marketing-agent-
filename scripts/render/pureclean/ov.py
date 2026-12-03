import asyncio
from playwright.async_api import async_playwright
F="/home/claude/bs/fonts/"
CSS=f"""@font-face{{font-family:H;src:url({F}mukta-devanagari-800-normal.woff2);font-weight:800}}
@font-face{{font-family:H;src:url({F}mukta-devanagari-700-normal.woff2);font-weight:700}}
@font-face{{font-family:H;src:url({F}mukta-devanagari-600-normal.woff2);font-weight:600}}
@font-face{{font-family:M;src:url({F}manrope-latin-800-normal.woff2);font-weight:800}}
@font-face{{font-family:M;src:url({F}manrope-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:M;src:url({F}manrope-latin-600-normal.woff2);font-weight:600}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:M,H;color:#fff;-webkit-font-smoothing:antialiased}}
.sub{{position:absolute;left:90px;right:90px;bottom:330px;text-align:center}}
.sub span{{font-family:H,M;font-weight:700;font-size:50px;line-height:1.35;padding:4px 16px;background:rgba(10,20,36,.62);border-radius:12px;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.sub em{{font-style:normal;color:#E7947B}}
.hdr{{position:absolute;left:0;right:0;top:0;height:400px;background:linear-gradient(180deg,rgba(10,20,36,.8),rgba(10,20,36,0))}}
.hdr .t{{position:absolute;left:96px;top:240px;font-weight:700;font-size:30px;display:flex;align-items:center;gap:16px}}
.hdr .t i{{display:block;width:34px;height:3px;background:#E7947B}}.hdr .t b{{color:#E7947B;font-weight:700}}
.hdr img{{position:absolute;right:96px;top:236px;height:34px}}
.mid{{position:absolute;left:0;right:0;top:0;bottom:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.word{{position:relative;top:-300px;font-family:H;font-weight:800;font-size:150px;letter-spacing:-.01em;text-shadow:0 8px 40px rgba(0,0,0,.7)}}
"""
def sub(who,line): return f'<div class="sub"><span><em>{who}:</em> {line}</span></div>'
def nar(line): return f'<div class="sub"><span>{line}</span></div>'
O={
 "s1":sub("टाइल","बचाओ! मेरी चमक कहाँ गई?"),
 "s2":sub("टाइल","साबुन का मैल, तेल, फफूंद… सब मुझ पे चिपक गया!"),
 "s3":sub("ब्रश","रोज़ घिसता हूँ, फिर भी नहीं जाता!"),
 "s4":sub("Pure Clean","अरे पगले! GoMax Pure Clean लगाओ!"),
 "s5":sub("टाइल","हीहीही… गुदगुदी हो रही है!"),
 "s6":sub("टाइल","देखा? धोने की भी ज़रूरत नहीं… चमक वापस!"),
 "c1":'<div style="position:absolute;left:0;right:0;top:470px;text-align:center"><span style="display:inline-block;font-family:M,H;font-weight:800;font-size:84px;padding:12px 44px 18px;background:rgba(15,32,54,.88);border-radius:24px;border-bottom:8px solid #E7947B">Rinse-free</span></div>',
 "c2":'<div style="position:absolute;left:0;right:0;top:470px;text-align:center"><span style="display:inline-block;font-family:H,M;font-weight:800;font-size:84px;padding:12px 44px 18px;background:rgba(15,32,54,.88);border-radius:24px;border-bottom:8px solid #E7947B">नींबू की खुशबू</span></div>',
 "c3":'<div style="position:absolute;left:0;right:0;top:470px;text-align:center"><span style="display:inline-block;font-family:M,H;font-weight:800;font-size:84px;padding:12px 44px 18px;background:rgba(15,32,54,.88);border-radius:24px;border-bottom:8px solid #E7947B">Superior shine</span></div>',
 "end":'<div style="position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 62%,#2c5280 0%,#1B3352 50%,#0F2036 100%)"></div><img src="/home/claude/bs/logo_white.png" style="position:absolute;left:96px;top:250px;height:44px"><div style="position:absolute;left:96px;right:96px;top:360px;font-family:H,M;font-weight:800;font-size:92px;line-height:1.05">टाइल साफ़ करनी है?<br><span style="color:#E7947B">GoMax Pure Clean</span></div><img src="/home/claude/pc/pureclean.png" style="position:absolute;left:50%;transform:translateX(-50%);top:640px;height:820px"><div style="position:absolute;left:80px;right:80px;top:1490px;text-align:center;font-family:H,M;font-weight:700;font-size:44px">मैल · फफूंद · तेल के दाग़ · Rinse-free</div><div style="position:absolute;left:80px;right:80px;top:1570px;text-align:center"><span style="display:inline-block;font-family:H,M;font-weight:800;font-size:46px;padding:10px 34px;background:#E7947B;color:#0F2036;border-radius:40px">Comment करो CLEAN · rate भेजेंगे</span></div><div style="position:absolute;left:0;right:0;top:1690px;text-align:center;font-weight:700;font-size:34px;opacity:.9">GoMax — The Adhesive Makers</div>',
}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for k,v in O.items():
            w,h=(600,390) if k=="board" else (1080,1920)
            pg=await b.new_page(viewport={"width":w,"height":h})
            css=CSS.replace("width:1080px;height:1920px",f"width:{w}px;height:{h}px")
            open(f'/home/claude/pc/ov/{k}.html','w').write(f'<html><head><meta charset="utf-8"><style>{css}</style></head><body>{v}</body></html>')
            await pg.goto(f'file:///home/claude/pc/ov/{k}.html'); await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'/home/claude/pc/ov/{k}.png',omit_background=True); await pg.close()
        await b.close()
asyncio.run(main())
