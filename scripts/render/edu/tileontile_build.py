import asyncio
from playwright.async_api import async_playwright
CSS="""
@font-face{font-family:M;src:url(manrope-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:M;src:url(manrope-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:M;src:url(manrope-latin-600-normal.woff2);font-weight:600}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden;font-family:M,sans-serif;-webkit-font-smoothing:antialiased}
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
.title.big{font-size:112px}
.c{color:#E7947B}
.body{margin-top:40px;font-weight:600;font-size:38px;line-height:1.38;color:#5E6B7B;max-width:860px}
.dark .body{color:rgba(255,255,255,.82)}
.grey{position:absolute;left:96px;bottom:96px;font-weight:600;font-size:26px;color:#8A93A0}
.dark .grey{color:rgba(255,255,255,.6)}
.prod{position:absolute;right:70px;bottom:70px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.35))}
ol{margin-top:44px;list-style:none;counter-reset:s}
ol li{counter-increment:s;display:flex;gap:26px;align-items:baseline;font-weight:700;font-size:42px;line-height:1.2;padding:20px 0;border-bottom:2px solid rgba(255,255,255,.14)}
ol li:before{content:counter(s);font-weight:800;color:#E7947B;font-size:42px;width:40px}
.big-n{position:absolute;right:60px;bottom:-60px;font-weight:800;font-size:640px;letter-spacing:-.06em;line-height:1;color:rgba(27,51,82,.06)}
.photo{position:absolute;inset:0;background-size:cover;background-position:center}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,20,36,.94) 0%,rgba(10,20,36,.82) 34%,rgba(10,20,36,.35) 58%,rgba(10,20,36,0) 72%)}
.shade.full{background:linear-gradient(180deg,rgba(10,20,36,.93) 0%,rgba(10,20,36,.8) 55%,rgba(10,20,36,.25) 85%,rgba(10,20,36,.1) 100%)}
.shade.bot{background:linear-gradient(180deg,rgba(10,20,36,.94) 0%,rgba(10,20,36,.75) 40%,rgba(10,20,36,.25) 62%,rgba(10,20,36,.15) 80%,rgba(10,20,36,.7) 100%)}
.ph .body{color:rgba(255,255,255,.9);text-shadow:0 2px 12px rgba(0,0,0,.4)}
.ph .title{text-shadow:0 4px 24px rgba(0,0,0,.35)}
.tag{position:absolute;left:96px;bottom:96px;font-weight:700;font-size:30px;color:#fff}
"""
S=[
 dict(photo="cover.png",shade="bot",label="Renovation guide",title='Purani tile<br><span class="c">todo mat</span>',big=1,body="Tile ke upar nayi tile lag sakti hai. Sahi tarika andar."),
 dict(photo="rubble.png",label="Kyun?",title='Todphod matlab malba, dhool aur <span class="c">double kharcha</span>',body="Purana base mazboot hai? To bina tode bhi naya bathroom ho sakta hai."),
 dict(photo="tap.png",label="Step 1 · Thapthapa ke dekho",title='Khokhli tile pehle <span class="c">nikaalo</span>',body="Har tile ko thokiye. Khokhli awaaz wali tile hatao, wahan masala bhar ke level karo."),
 dict(photo="wipe.png",label="Step 2 · Saaf karo",title='Chikni tile par <span class="c">grease nahi</span> chahiye',body="Wax, sabun ki parat aur tel poori tarah saaf karo, phir sookhne do."),
 dict(dark=1,label="Step 3 · Sahi adhesive",title='Saada cement nahi, <span class="c">C2TES1</span> adhesive',body="Purani glazed tile chikni hoti hai aur thoda hilti hai. Isliye strong (C2) aur flexible (S1) adhesive.",grey="GoMax Pure Flex P100 · C2TES1",prod=("p100.png",560)),
 dict(photo="trowel.png",label="Step 4 · Poora maal",title='Dot-dot nahi, <span class="c">poori parat</span>',body="Daantedaar trowel se poori parat. Badi tile ke peeche bhi patli parat."),
 dict(photo="grout.png",label="Step 5 · Joint",title='Dono tiles ke beech mein jagah chhodo, aur <span class="c">epoxy grout</span> bharo',body="Bathroom aur kitchen mein epoxy grout, joint kaale nahi padenge."),
 dict(photo="after.png",shade="full",label="Screenshot lo",title='Tile ke upar tile: <span class="c">5 steps</span>',ol=["Khokhli tile nikaalo","Grease poori tarah saaf karo","C2TES1 adhesive lagao","Poori parat, dot-dot nahi","Tiles ke beech jagah chhodo, epoxy grout bharo"]),
 dict(dark=1,label="Ghar ka kaam chal raha hai?",title='Save karo, apne <span class="c">mistri ko bhejo</span>',body='Sawaal ho to comment mein likho <span class="c">TILE</span>. Hum batayenge kaunsa maal lagega.',tag="GoMax — The Adhesive Makers",prod=("p100.png",400)),
]
def html(i,s):
    d=s.get('dark') or s.get('photo')
    b=''
    if s.get('photo'): b+=f'<div class="photo" style="background-image:url({s["photo"]})"></div><div class="shade {s.get("shade","")}"></div>'
    b+=f'<img class="logo" src="{"logo_white.png" if d else "logo_navy.png"}"><div class="handle">@_gomax_industries</div>'
    b+=f'<div class="block"><div class="label"><i></i>{s["label"]}</div><div class="title{" big" if s.get("big") else ""}">{s["title"]}</div>'
    if s.get('body'): b+=f'<div class="body">{s["body"]}</div>'
    if s.get('ol'): b+='<ol>'+''.join(f'<li>{x}</li>' for x in s['ol'])+'</ol>'
    b+='</div>'
    if s.get('step') and not s.get('prod'): b+=f'<div class="big-n">{s["step"]}</div>'
    if s.get('prod'): b+=f'<img class="prod" src="{s["prod"][0]}" style="height:{s["prod"][1]}px">'
    if s.get('grey'): b+=f'<div class="grey">{s["grey"]}</div>'
    if s.get('tag'): b+=f'<div class="tag">{s["tag"]}</div>'
    if not s.get('prod'): b+=f'<div class="num">{i}/9</div>'
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{"dark" if d else ""} {"ph" if s.get("photo") else ""}">{b}</body></html>'
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch();pg=await br.new_page(viewport={"width":1080,"height":1350},device_scale_factor=2)
        for i,s in enumerate(S,1):
            open(f's{i}.html','w').write(html(i,s))
            await pg.goto(f'file:///home/claude/edu/s{i}.html');await pg.wait_for_timeout(300)
            await pg.screenshot(path=f's{i}.png')
            ov=await pg.evaluate("(()=>{const b=document.querySelector('.block').getBoundingClientRect();const p=document.querySelector('.prod');const g=document.querySelector('.grey,.tag,.num');return {blockBottom:Math.round(b.bottom),prodTop:p?Math.round(p.getBoundingClientRect().top):null,prodLeft:p?Math.round(p.getBoundingClientRect().left):null,footTop:g?Math.round(g.getBoundingClientRect().top):null}})()")
            print(i,ov)
        await br.close()
asyncio.run(main())
