import asyncio,urllib.parse as u
from playwright.async_api import async_playwright
J=[('harjagah',dict(bg='stack_37.jpg',a='Aaj kal har godown mein',b='GoMax.',c='dekha?',k='Real · Dealer godown',ty=600,bsz=220)),
 ('kanak',dict(bg='cv_kanak.png',op='50% 70%',a='Ek hall,',b='Saare mistri',bsz=170,c='ek saath',k='GoMax mistri meet',ty=520)),
 ('epoxysite',dict(bg='cv_epoxy.jpg',op='50% 50%',a='Epoxy ka',b='Asli sampling',bsz=150,c='site pe dekho',k='Step by step',ty=520)),
 ('stage',dict(bg='trainer_26.jpg',op='50% 40%',a='Stage pe',b='Mistri',c='ne khud try kiya',k='GoMax mistri meet',ty=1000)),
 ('green',dict(bg='green_43.jpg',a='Hall',b='Bhara hua',bsz=190,c='sirf seekhne ke liye',k='GoMax mistri meet',ty=520)),
 ('banquet',dict(bg='cv_banq.png',op='50% 50%',a='Kaam ke baad,',b='Ek shaam',c='apne liye',k='GoMax mistri meet',ty=520)),
 ('lucky',dict(bg='cv_lucky.png',op='50% 40%',a='Mistri meet ka',b='Lucky draw!',bsz=170,c='inaam kisko mila?',k='Real · Meet',ty=1000))]
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1920})
    for n,(name,q) in enumerate(J):
      await pg.goto('file:///home/claude/covers/u/u10.html?n=%d&'%n+u.urlencode({k:str(v) for k,v in q.items()}));await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(700)
      await pg.screenshot(path=f'v11_{name}.jpg',type='jpeg',quality=95)
    await b.close()
asyncio.run(m())
