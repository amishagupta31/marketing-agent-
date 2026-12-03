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
 "hdr1":'<div class="hdr"><div class="t"><i></i>GoMax की कहानी <b>· Part 1</b></div><img src="/home/claude/bs/logo_white.png"></div>',
 "hdr2":'<div class="hdr"><div class="t"><i></i>GoMax की कहानी <b>· Part 2</b></div><img src="/home/claude/bs/logo_white.png"></div>',
 "ago":'<div class="mid" style="background:#05080d"><div style="font-family:M,H;font-weight:800;font-size:110px">1 साल पहले…</div></div>',
 "cliff":'<div class="mid" style="background:linear-gradient(180deg,rgba(5,8,13,0) 30%,rgba(5,8,13,.88) 62%)"><div style="position:absolute;bottom:430px;left:80px;right:80px"><div style="font-family:M,H;font-weight:800;font-size:96px;color:#E7947B">Part 2 कल</div><div style="font-family:H;font-weight:700;font-size:58px;margin-top:10px">छोटू ने क्या जवाब दिया?</div><div style="font-family:M,H;font-weight:600;font-size:40px;margin-top:26px;opacity:.9">Comment करो: छोटू क्या करेगा?</div></div></div>',
 "s_b1":sub("बड़े भैया","ये… छोटू ने बनाया?"),
 "s_dh1":sub("बड़े भैया","बाऊजी, फैक्टरी भी मेरी, नाम भी मेरा… आप दोनों अपना देख लो।"),
 "s_dh2":sub("छोटू","भैया… ये धोखा है!"),
 "s_sab":sub("छोटू","बाऊजी, सब चला गया… अब?"),
 "s_ba1":sub("बाऊजी","बेटा, कुछ लोग जब ज़िंदगी में सब कुछ खो देते हैं, तो हार मान लेते हैं।"),
 "s_ba2":sub("बाऊजी","लेकिन कुछ लोग उसी जगह से अपनी सबसे बड़ी कहानी लिखना शुरू करते हैं।"),
 "s_ch6a":sub("छोटू","न पुराना नाम, न पुरानी पहचान, न तैयार बाज़ार…"),
 "s_ch6b":sub("छोटू","बस अनुभव, मेहनत और एक नाम — <span style=\"background:none;padding:0;color:#E7947B\">GoMax!</span>"),
 "s_b2":sub("बड़े भैया","क्या नाम रखा है? GoMax? पहले Go तो कर लें, Max बाद में देखेंगे!"),
 "s_c1":sub("चमचा","सर, ये लोग फिर से बिजनेस करेंगे?"),
 "s_b3":sub("बड़े भैया","अरे, बिजनेस करना इतना आसान होता तो हर कोई फैक्टरी खोल लेता!"),
 "s_h1":sub("छोटू","भैया… Go तो कर लिया। अब Max देखो।"),
 "s_c2":sub("चमचा","सर… छोटू तो आपसे भी बड़ा हो गया!"),
 "board2":'<div style="position:absolute;left:170px;top:163px;width:658px;height:258px;background:linear-gradient(180deg,#22406a,#1B3352);border-radius:4px;box-shadow:inset 0 0 0 6px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center"><img src="/home/claude/bs/logo_white.png" style="width:400px"></div>',
 "n_a":nar("आज वही छोटू एक पूरी टीम का कप्तान है।"),
 "n_b":nar("…टीम-भावना और हौसले में सबसे आगे।"),
 "end":'<div style="position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 70%,#2c5280 0%,#1B3352 48%,#0F2036 100%)"></div><img src="/home/claude/bs/logo_white.png" style="position:absolute;left:96px;top:300px;height:44px"><div style="position:absolute;left:96px;right:96px;top:470px;font-family:H;font-weight:800;font-size:132px;line-height:1.02">हौसला<br><span style="color:#E7947B">ईंधन बदला।</span></div><div style="position:absolute;left:0;right:0;top:960px;height:560px"><img src="/home/claude/bs/p10.png" style="position:absolute;left:170px;bottom:0;height:500px"><img src="/home/claude/bs/p40.png" style="position:absolute;left:590px;bottom:0;height:520px"></div><div style="position:absolute;left:0;right:0;top:1560px;text-align:center;font-weight:700;font-size:38px">GoMax — The Adhesive Makers</div>',
 "bags":'<div style="position:absolute;inset:0;background:radial-gradient(90% 60% at 50% 70%,#2c5280 0%,#1B3352 48%,#0F2036 100%)"></div><div style="position:absolute;left:0;right:0;top:1000px;height:600px"><img src="/home/claude/bs/p10.png" style="position:absolute;left:150px;bottom:0;height:560px"><img src="/home/claude/bs/p40.png" style="position:absolute;left:590px;bottom:0;height:580px"></div>',
}
for w in ["ज्ञान","तकनीक","जागरूकता","ब्रांडिंग","डिज़ाइन","टीम-भावना","हौसला"]:
    O["w_"+w]=f'<div style="position:absolute;left:0;right:0;top:470px;text-align:center"><span style="display:inline-block;font-family:H;font-weight:800;font-size:120px;line-height:1.1;padding:10px 46px 18px;background:rgba(15,32,54,.86);border-radius:24px;border-bottom:8px solid #E7947B">{w}</span></div>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for k,v in O.items():
            w,h=(600,390) if k=="board" else (1080,1920)
            pg=await b.new_page(viewport={"width":w,"height":h})
            css=CSS.replace("width:1080px;height:1920px",f"width:{w}px;height:{h}px")
            open(f'/home/claude/bs2/ov/{k}.html','w').write(f'<html><head><meta charset="utf-8"><style>{css}</style></head><body>{v}</body></html>')
            await pg.goto(f'file:///home/claude/bs2/ov/{k}.html'); await pg.wait_for_timeout(250)
            await pg.screenshot(path=f'/home/claude/bs2/ov/{k}.png',omit_background=True); await pg.close()
        await b.close()
asyncio.run(main())
