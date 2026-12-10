import asyncio,urllib.parse as u
from playwright.async_api import async_playwright
B='p10.png:520:30:1130:-6,p20.png:600:50:1080:0,p40.png:520:70:1130:6'
J=[('wrapped',dict(bg='k_1787539386309-450647434074.jpg',a='GoMax',b='Wrapped',bsz=180,c='2026, humari list',k='Saal ki No. 1 galti?',ty=470,prod=B)),
 ('pureclean',dict(bg='u_1756079664354-34944e001f6d.jpg',a='Ziddi daag?',b='Pure Clean',bsz=160,c='aur bas chamak',k='Tile · Grout · Stone',ty=470,prod='pureclean.png:560:50:1090:0')),
 ('cement',dict(bg='k_1656147173067-2022b4ab3cc6.jpg',a='Cement ya',b='Adhesive?',bsz=200,c='fark neeche hai',k='Kaunsa tikega?',ty=600)),
 ('galti2',dict(bg='k_1652961221375-6229694d3de9.jpg',a='Is <span class=hl>kitchen</span> mein',b='3 galtiyan',bsz=200,c='kitni pakdi?',k='Galti Pakdo · 02',ty=600)),
 ('galti1',dict(bg='u_1758448018619-4cbe2250b9ad.jpg',a='Is <span class=hl>bathroom</span> mein',b='3 galtiyan',bsz=200,c='kitni pakdi?',k='Galti Pakdo · 01',ty=600)),
 ('khokhli',dict(bg='raw_khokhli.png',op='50% 80%',bs='auto 112%',br=.62,a='Tile',b='Khokhli',c='toh nahi?',k='Sikka bajao, sach suno',ty=1000)),
 ('pankha',dict(bg='pankha_crop.png',op='50% 15%',br=.62,a='Tum',b='Kaunse',c='ho?',k='Mistri · Thekedaar · Ghar wale',ty=1000)),
 ('kaunsa',dict(bg='k_1787539386309-450647434074.jpg',a='Har tile ka',b='Alag bag',bsz=190,c='sahi code, pakki tile',k='Kaunsa adhesive',ty=470,prod=B)),
 ('teamepoxy',dict(bg='k_1669151210121-cf2f17cfde8a.jpg',a='Sundar tile ko',b='Pakka joint',bsz=150,c='chahiye',k='Purepoxy HG 1200',ty=600)),
 ('team823',dict(bg='team823.png',op='50% 40%',blur=2,br=.5,a='Aise',b='Tile',c='lagate ho?',k='Site se, asli kaam',ty=600)),
]
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1920})
    for n,(name,q) in enumerate(J):
      await pg.goto('file:///home/claude/covers/u/u10.html?n=%d&'%n+u.urlencode({k:str(v) for k,v in q.items()}));await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(700)
      await pg.screenshot(path=f'v10_{name}.jpg',type='jpeg',quality=95)
    await b.close()
asyncio.run(m())
