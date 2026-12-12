import asyncio,urllib.parse as u,json,shutil,os,sys
from playwright.async_api import async_playwright
C='/home/claude/gomax_marketing_agent/control-room/media/covers/'
T={
"2026-12-14-reel-factory":("factory_v10","Factory ke andar","Tile adhesive<br>kaise banta hai?",104),
"2026-11-20-reel-kaunsa":("kaunsa_final","Ek adhesive, har tile?","Galat!<br>P10 · P20 · P40",104),
"2026-11-23-reel-khokhli":("khokhli_final","Dhab dhab awaaz?","Tile khokhli<br>kyun hoti hai?",104),
"2026-11-24-reel-galtipakdo":("galti1_final","Galti Pakdo · Bathroom","3 galtiyan.<br>Kitni pakdi?",112),
"2026-11-24-reel-pankha":("pankha_final","Pankha ghooma…","Tum kaunse<br>ho? 😄",118),
"2026-11-27-reel-tiku1":("tiku1_final","Tiku ji ka Gyaan","Ep 1:<br>tile ka sahi gyaan",100),
"2026-11-30-reel-galti2":("galti2_final","Galti Pakdo · Kitchen","3 galtiyan.<br>Kitni pakdi?",112),
"2026-11-30-reel-tau-adalat-ep01":("tau_final","Tau Ki Adalat","Joint kaala<br>kyun padta hai?",100),
"2026-12-04-reel-cement-vs-adhesive":("cement_final","Same tile, same deewar","Cement ya<br>Adhesive?",118),
"2026-12-04-reel-pureclean-talking-tile":("pureclean_final","Tile pe ziddi daag?","Pure Clean<br>se saaf",112),
"2026-12-04-reel-tiku2":("tiku2_final","Tiku ji ka Gyaan","Ep 2:<br>sahi tareeka",108),
"2026-12-11-reel-tiku3":("tiku3_final","Tiku ji ka Gyaan","Kaunsi tile,<br>kaunsa bag?",108),
"2026-12-22-reel-meet-green-hall":("green_v11","Mistri meet","Hall bhara<br>hua tha 💪",112),
"2026-12-13-reel-sampling":("sampling_v10","Epoxy grout","Sampling,<br>live 👀",118),
"2026-12-15-reel-gomax-har-jagah":("harjagah_v11","Dukaan, godown, site","GoMax<br>har jagah",118),
"2026-12-17-reel-meet-kanak":("kanak_v11","Mistri meet","Ek hall,<br>saare mistri",108),
"2026-12-18-reel-bag-code":("bagcode_v1","Bag pe C2TE likha hai?","Code ka<br>matlab samjho",104),
"2026-12-20-reel-meet-stage-demo":("stage_v11","Mistri meet · live demo","Stage pe,<br>haath se",112),
"2026-12-26-reel-lucky-draw":("lucky_v11","Mistri meet","Lucky draw!<br>Kiska naam?",104),
"2026-12-24-reel-meet-banquet":("banquet_v11","Kaam ke baad","Ek shaam<br>apne liye",112),
"2026-12-23-reel-tile-sahi-tareeka":("tile_tareeka_v11","Tile ab bhi","Cement se?<br>Sahi tareeka",104),
"2026-12-19-reel-epoxy-sampling-site":("epoxysite_v11","Asli site pe","Epoxy grout,<br>step by step",100),
"2026-12-23-reel-ai-tile-recipe":("ai_recipe_v11","Aaj ki recipe","Mazboot<br>tile 🧑‍🍳",118),
}
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1280,'height':720})
    for pid,(cv,a,bb,bs) in T.items():
      if len(__import__('sys').argv)>1 and pid not in __import__('sys').argv[1:]: continue
      src=C+'cover_'+cv+'.jpg'; assert os.path.exists(src),src
      q=dict(img='file://'+src,a=a,b=bb,bsz=bs)
      await pg.goto('file:///home/claude/covers/u/ytw.html?'+u.urlencode(q));await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(350)
      await pg.screenshot(path=f'/home/claude/covers/yt/{pid}.jpg',type='jpeg',quality=92)
    await b.close()
asyncio.run(main())
json.dump({k:v[0] for k,v in T.items()},open('/home/claude/covers/yt/map.json','w'))
