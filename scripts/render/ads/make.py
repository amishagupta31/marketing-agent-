import sys, asyncio
from playwright.async_api import async_playwright
FONTS=open('/home/claude/fontlib/fonts.css').read()

BUBBLE='''<svg viewBox="0 0 48 48" width="1em" height="1em"><path fill="#fff" d="M24 4C12.95 4 4 12.4 4 22.8c0 5.6 2.6 10.6 6.8 14L9 44l8.1-4.2c2.2.7 4.5 1 6.9 1 11.05 0 20-8.4 20-18.8S35.05 4 24 4z"/><path fill="#25D366" d="M17 15.5c.6-.6 1.6-.6 2 .1l2.2 3.6c.4.6.2 1.4-.3 1.9l-1.3 1.1c1 2.4 3 4.4 5.4 5.4l1.1-1.3c.5-.6 1.3-.7 1.9-.3l3.6 2.2c.7.4.7 1.4.1 2l-1.6 1.6c-1 1-2.5 1.3-3.8.8C21 31 17 27 15.4 21.8c-.4-1.3-.1-2.8.8-3.8z"/></svg>'''
CSS='''*{margin:0;box-sizing:border-box}html,body{width:1080px;height:%dpx;overflow:hidden}
body{background:#1B3352;font-family:Archivo,sans-serif;color:#fff;position:relative}
.grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);background-size:54px 54px}
.glow{position:absolute;width:900px;height:900px;border-radius:50%%;background:radial-gradient(circle,rgba(231,148,123,.30),rgba(231,148,123,0) 65%%)}
.top{position:absolute;left:72px;right:72px;top:%dpx;display:flex;justify-content:space-between;align-items:center}
.top img{height:54px}.chip{font:600 24px 'Space Mono',monospace;letter-spacing:.06em;color:#E7947B;border:2px solid rgba(231,148,123,.6);padding:8px 18px;border-radius:40px;text-transform:uppercase}
.h{position:absolute;left:72px;right:72px;font-weight:900;letter-spacing:-.03em;line-height:.98}
.h em{font-style:normal;color:#E7947B}
.sub{position:absolute;left:72px;right:72px;font-weight:600;font-size:38px;line-height:1.25;color:rgba(255,255,255,.88)}
.cta{position:absolute;left:72px;right:72px;height:128px;border-radius:70px;background:#25D366;display:flex;align-items:center;justify-content:center;gap:22px;font-weight:800;font-size:44px;color:#fff;box-shadow:0 18px 50px rgba(37,211,102,.35)}
.cta svg{font-size:66px}
.foot{position:absolute;left:72px;right:72px;display:flex;justify-content:space-between;font:600 26px Archivo;color:rgba(255,255,255,.7)}
.foot b{color:#fff}
.bags{position:absolute;display:flex;align-items:flex-end;gap:26px}
.bag{text-align:center}.bag img{display:block;margin:0 auto;filter:drop-shadow(0 24px 30px rgba(0,0,0,.45))}
.tag{margin-top:16px;background:#fff;color:#1B3352;border-radius:16px;padding:10px 14px;font-weight:800;font-size:28px;line-height:1.1}
.tag small{display:block;font-weight:600;font-size:22px;color:#4a5d75}
.row{position:absolute;left:72px;right:72px;display:flex;gap:22px}
.box{flex:1;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.14);border-radius:28px;padding:30px 24px;text-align:center}
.box svg{width:120px;height:120px}.box div{font-weight:800;font-size:34px;margin-top:14px;line-height:1.1}
.ticks{position:absolute;left:72px;right:72px;display:flex;flex-direction:column;gap:20px;font-weight:700;font-size:38px}
.ticks span{color:#E7947B;margin-right:16px}
.disc{position:absolute;right:40px;font:500 18px Archivo;color:rgba(255,255,255,.35)}
'''
def page(H, body):
    tall = H>1500
    return f"<html><head><meta charset=utf-8><style>{FONTS}{CSS % (H, 270 if tall else 64)}</style></head><body><div class=grid></div>{body}</body></html>"

def Y(H, a, b): return a if H==1350 else b   # positions for 4:5 vs 9:16

def foot(H):
    return f'<div class=foot style="top:{Y(H,1272,1500)}px"><span><b>GoMax</b> — The Adhesive Makers</span><span>+91 92158 44410</span></div>'
def top(H, chip, logo='logo_coral.png'):
    return f'<div class=top><img src="{logo}"><div class=chip>{chip}</div></div>'
def cta(H, text, y=None):
    return f'<div class=cta style="top:{y if y else Y(H,1110,1340)}px">{BUBBLE}<span>{text}</span></div>'

def ad_epoxy(H):
    return page(H, f'''<div class=glow style="right:-300px;top:{Y(H,250,500)}px"></div>{top(H,"Epoxy grout")}
<div class=h style="top:{Y(H,170,380)}px;font-size:{Y(H,128,150)}px">Kaale joint?<br><em>Ab nahi.</em></div>
<div class=sub style="top:{Y(H,450,730)}px;width:560px">Purepoxy HG 1200 epoxy grout.<br>22 shades, sab sparkle.<br>Kitchen, bathroom, floor.</div>
<img src=purepoxy_t.png style="position:absolute;right:50px;top:{Y(H,420,640)}px;height:{Y(H,620,640)}px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.5))">
{cta(H,"WhatsApp pe shade card mangao")}{foot(H)}''')

def ad_tile(H):
    s=Y(H,330,380)
    bags=''.join(f'<div class=bag><img src={f} style="height:{int(s*k)}px"><div class=tag>{n}<small>{u}</small></div></div>' for f,n,u,k in
        [('p10.png','P10 · C1T','Floor tile',1),('p20.png','P20 · C1TE','Deewar tile',1.03),('p40.png','P40 · C2TE','Badi vitrified',1.06)])
    return page(H, f'''<div class=glow style="left:-300px;top:{Y(H,500,800)}px"></div>{top(H,"Tile adhesive")}
<div class=h style="top:{Y(H,160,380)}px;font-size:{Y(H,104,108)}px">Tile khokhli?<br><em>Masala galat tha.</em></div>
<div class=sub style="top:{Y(H,395,640)}px">Har tile ka alag code. Sahi bag, tile pakki.</div>
<div class=bags style="left:72px;right:72px;justify-content:space-between;top:{Y(H,500,760)}px">{bags}</div>
{cta(H,"Apni site ka bag poochho")}{foot(H)}''')

ICON_H='<svg viewBox="0 0 120 120"><rect x="10" y="78" width="100" height="22" rx="4" fill="#E7947B"/><path d="M30 70 L78 52 L92 64 L44 82Z" fill="#fff"/><rect x="76" y="20" width="10" height="40" rx="5" transform="rotate(20 81 40)" fill="#fff"/></svg>'
ICON_P='<svg viewBox="0 0 120 120" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"><path d="M20 40c20-10 30 10 50 0s25-8 30-4"/><path d="M18 62c22-8 34 8 52-2s24-6 32-2"/><path d="M22 84c18-8 30 10 48 0s26-6 30-2"/><path d="M30 30l60 64" stroke="#E7947B"/></svg>'
ICON_S='<svg viewBox="0 0 120 120" fill="none" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><path d="M18 44h10l6-8h52l6 8h10" stroke="#fff"/><path d="M18 70h10l6-8h52l6 8h10" stroke="#E7947B"/><path d="M18 96h10l6-8h52l6 8h10" stroke="#fff"/></svg>'
def ad_floor(H):
    return page(H, f'''<div class=glow style="right:-350px;top:{Y(H,120,300)}px"></div>{top(H,"Industrial floor")}
<div class=h style="top:{Y(H,160,380)}px;font-size:{Y(H,100,120)}px">Factory ya<br>warehouse ka<br><em>floor bana rahe ho?</em></div>
<div class=row style="top:{Y(H,560,850)}px">
<div class=box>{ICON_H}<div>Floor<br>hardener</div></div><div class=box>{ICON_P}<div>PP<br>fibre</div></div><div class=box>{ICON_S}<div>Steel<br>fibre</div></div></div>
<div class=sub style="top:{Y(H,930,1200)}px">Site ki details bhejo, GoMax team baat karegi.</div>
{cta(H,"WhatsApp pe site details bhejo")}{foot(H)}''')

def ad_dealer(H):
    s=Y(H,270,300)
    return page(H, f'''<div class=glow style="left:-250px;top:{Y(H,150,350)}px"></div>{top(H,"Dealer wanted")}
<div class=h style="top:{Y(H,160,380)}px;font-size:{Y(H,108,112)}px">Apne area mein<br><em>GoMax dealer</em><br>banein.</div>
<div class=ticks style="top:{Y(H,560,900)}px"><div><span>●</span>Tile adhesive, epoxy grout, waterproofing</div><div><span>●</span>Since 2006 · ISO 9001:2015</div><div><span>●</span>IS 15477 licence</div></div>
<div class=bags style="right:60px;top:{Y(H,770,1030)}px;gap:0">
<img src=p40.png style="height:{s}px;margin-right:-40px;filter:drop-shadow(0 20px 30px rgba(0,0,0,.5))"><img src=purepoxy_t.png style="height:{int(s*.8)}px;filter:drop-shadow(0 20px 30px rgba(0,0,0,.5))"></div>
{cta(H,"DEALER likh ke WhatsApp karo")}{foot(H)}''')

def ad_export(H):
    return page(H, f'''<div class=glow style="right:-300px;top:{Y(H,200,450)}px"></div>{top(H,"Export")}
<div class=h style="top:{Y(H,160,380)}px;font-size:{Y(H,104,124)}px">Micro silica &amp;<br>epoxy grout,<br><em>made in India.</em></div>
<div class=ticks style="top:{Y(H,560,880)}px;font-size:36px"><div><span>●</span>For importers &amp; distributors</div><div><span>●</span>Manufacturer since 2006 · ISO 9001:2015</div><div><span>●</span>Specs &amp; quote on WhatsApp</div></div>
<img src=purepoxy_t.png style="position:absolute;right:70px;top:{Y(H,780,1020)}px;height:{Y(H,300,340)}px;filter:drop-shadow(0 20px 30px rgba(0,0,0,.5))">
{cta(H,"Chat on WhatsApp for a quote")}{foot(H)}''')

ADS={'epoxy':ad_epoxy,'tile':ad_tile,'floor':ad_floor,'dealer':ad_dealer,'export':ad_export}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
        for name,f in ADS.items():
            for H,tag in [(1350,'feed'),(1920,'story')]:
                pg=await b.new_page(viewport={'width':1080,'height':H},device_scale_factor=2)
                open(f'_{name}_{tag}.html','w').write(f(H))
                await pg.goto(f'file:///home/claude/ads/_{name}_{tag}.html'); await pg.wait_for_timeout(400)
                await pg.screenshot(path=f'out/{name}_{tag}_2x.png'); await pg.close()
        await b.close()
import os;os.makedirs('out',exist_ok=True);asyncio.run(main())
