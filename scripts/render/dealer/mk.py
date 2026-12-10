import asyncio,json,urllib.parse as u
from playwright.async_api import async_playwright
R=lambda img,b,s,chip: f'<div class=row>{f"<img src={img}>" if img else ""}<div><b>{b}</b><span>{s}</span></div>{f"<i>{chip}</i>" if chip else ""}</div>'
SL=[
 dict(k='Dealer Sunday · 01',n='1 / 5',html='<div class=s style="margin-top:40px">Customer puchhe</div><div class=h>3 sawaal</div><div class=s style="margin-top:14px">aapka jawab ready?</div><div class=rule></div><div style="display:flex;justify-content:center;align-items:flex-end;gap:0;margin-top:40px"><img src=p10.png style="height:500px;transform:rotate(-8deg) translateX(40px)"><img src=p20.png style="height:580px;z-index:2;position:relative"><img src=p40.png style="height:500px;transform:rotate(8deg) translateX(-40px)"></div>'),
 dict(k='Sawaal 1',n='2 / 5',html='<div class=h style="font-size:96px">Kaam kaunsa?</div><div class=rule></div>'+R('','Floor','Normal floor tile','')+R('','Deewar','Wall tile, medium/large','')+R('','Badi tile','Vitrified, large format','')+'<div style="text-align:center;font:italic 400 40px Corm;margin-top:30px">Pehle kaam poocho, phir bag do.</div>'),
 dict(k='Sawaal 2',n='3 / 5',html='<div class=h style="font-size:96px">Bag kaunsa?</div><div class=rule></div>'+R('p10.png','Floor','Pure Tile P10','C1T')+R('p20.png','Deewar','Pure Tile P20','C1TE')+R('p40.png','Badi vitrified','Pure Set P40','C2TE')),
 dict(k='Sawaal 3',n='4 / 5',html='<div class=h style="font-size:96px">Joint kaunsa?</div><div class=rule></div><div class=row style="flex-direction:column;align-items:flex-start;padding:40px"><b style="font-size:60px">Purepoxy HG 1200</b><span style="font-size:34px;margin-top:10px">Epoxy grout · 22 shades · sab sparkle mein</span></div><div style="text-align:center;font:italic 400 44px Corm;margin-top:40px">Code bag par likha hai.<br>Padho, aur sahi jawab do.</div>'),
 dict(k='Dealer ho?',n='5 / 5',html='<div class=s style="margin-top:60px">Comment karo</div><div class=h style="font-size:150px">DEALER</div><div class=rule></div><div style="text-align:center;font:500 40px Familjen Grotesk;line-height:1.5">ya WhatsApp karo<br><b style="font:700 64px Bodoni">+91-92158-44410</b></div><div style="text-align:center;font:italic 400 42px Corm;margin-top:60px">Save karo. Counter pe kaam aayega.</div>'),
]
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1350},device_scale_factor=2)
    for i,s in enumerate(SL):
      await pg.goto('file:///home/claude/gomax_marketing_agent/scripts/render/dealer/slide.html?n=%d&d='%i+u.quote(json.dumps(s)));await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(600)
      await pg.screenshot(path=f'/home/claude/gomax_marketing_agent/control-room/media/dealer_sunday_01_s{i+1}.jpg',type='jpeg',quality=95)
    await b.close()
asyncio.run(m())
