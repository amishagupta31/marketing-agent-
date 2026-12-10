import asyncio,json,urllib.parse as u,sys
from playwright.async_api import async_playwright
K3='k_1656147173067-2022b4ab3cc6.jpg';K2='k_1652961221375-6229694d3de9.jpg';K6='k_1787539386309-450647434074.jpg';D='u_1758448018619-4cbe2250b9ad.jpg';A='u_1701251786408-d0320ecaad8d.jpg'
LOGO_N=lambda: {'t':'img','src':'logo_navy.png','css':{'left':'50%','top':'285px','height':'78px','transform':'translateX(-50%)'}}
LOGO_W=lambda: {'t':'img','src':'logo_white.png','css':{'left':'50%','top':'285px','height':'78px','transform':'translateX(-50%)'}}
DOODLE='<path d="M120 1180 C 60 1000, 180 880, 300 900"/><path d="M285 885 l22 14 -24 12"/><path d="M930 760 c40 -40 90 -10 70 40"/><path d="M960 1500 c60 20 70 90 20 120"/><path d="M880 640 l18 -40 M905 655 l38 -26 M915 682 l44 -6"/>'
def tiku(ep,raw,q1,q2,bag):
  return [{'t':'bg','src':'wall_cream.jpg'},LOGO_N(),
   {'t':'ed','html':f'<div style="text-align:center;color:#1B3352"><div style="font:700 178px/0.88 Bodoni;letter-spacing:-.02em">Tiku ji</div><div style="font:400 80px/0.8 Pinyon;color:#B4523B;margin-top:4px">ka Gyaan</div><div style="font:600 22px Familjen Grotesk;letter-spacing:.42em;margin-top:22px">EPISODE {ep}</div></div>','css':{'left':'0','right':'0','top':'385px'}},
   {'t':'svg','col':'#1B3352','w':3,'d':DOODLE},
   {'t':'pol','src':raw,'op':'50% 25%','cap':'Tiku Talsania','css':{'left':'230px','top':'800px','width':'620px','height':'840px','transform':'rotate(2deg)'}},
   {'t':'note','s':q1,'b':q2,'css':{'left':'80px','top':'760px','width':'430px','transform':'rotate(-5deg)'}},
   {'t':'img','src':bag,'css':{'left':'760px','top':'1180px','height':'470px','transform':'rotate(8deg)','filter':'drop-shadow(0 26px 30px rgba(0,0,0,.35))'}}]
def galti(ep,p1,p2,room):
  return [{'t':'bg','src':'wall_navy.jpg'},LOGO_W(),
   {'t':'lock','s':'Galti','b':'Pakdo','k':f'EPISODE {ep} · {room.upper()}','css':{'left':'0','right':'0','top':'395px','color':'#FBF6EE'}},
   {'t':'pol','src':p2,'cap':'','css':{'left':'110px','top':'820px','width':'480px','height':'600px','transform':'rotate(-7deg)'}},
   {'t':'pol','src':p1,'cap':f'Is {room} mein','css':{'left':'420px','top':'900px','width':'540px','height':'700px','transform':'rotate(5deg)'}},
   {'t':'svg','col':'#E0563D','w':7,'d':'<ellipse cx="690" cy="1180" rx="95" ry="70" transform="rotate(-12 690 1180)"/><ellipse cx="840" cy="1400" rx="80" ry="60"/><ellipse cx="300" cy="1080" rx="85" ry="65"/>'},
   {'t':'hand','txt':'3 galtiyan chhupi hain. Dikhi?','css':{'left':'110px','top':'720px','color':'#F07A5E','font-size':'58px'}}]
def ed(bg,html,extra,shade='linear-gradient(180deg,rgba(10,10,10,.55),rgba(10,10,10,.1) 45%,rgba(10,10,10,0))'):
  return [{'t':'bg','src':bg},{'t':'shade','g':shade},LOGO_W(),{'t':'ed','html':html,'css':{'left':'80px','right':'80px','top':'420px'}}]+extra
BAGS=[{'t':'img','src':'p10.png','css':{'left':'150px','top':'1130px','height':'500px','transform':'rotate(-8deg)','filter':'drop-shadow(0 30px 40px rgba(0,0,0,.55))'}},
      {'t':'img','src':'p40.png','css':{'left':'560px','top':'1130px','height':'500px','transform':'rotate(8deg)','filter':'drop-shadow(0 30px 40px rgba(0,0,0,.55))'}},
      {'t':'img','src':'p20.png','css':{'left':'340px','top':'1060px','height':'580px','filter':'drop-shadow(0 30px 40px rgba(0,0,0,.55))'}}]
C={
'tiku1':tiku('01','raw_tiku1.png','Sach batao,','Ghar ka Talented kaun?','p10.png'),
'tiku2':tiku('02','raw_tiku2.png','Raaz khula:','Itna Perfect kaise?','p20.png'),
'tiku3':tiku('03','raw_tiku3.png','Galat bag =','Tile gayi!','p40.png'),
'galti1':galti('01',D,A,'bathroom'),
'galti2':galti('02',K2,'k_1580642320204-a8e77935cc7b.jpg','kitchen'),
'tau':[{'t':'bg','src':'wall_terra.jpg'},LOGO_W(),{'t':'lock','s':'ki Adalat','b':'Tau','k':'MUKADMA NO. 01','css':{'left':'0','right':'0','top':'395px','color':'#FBF6EE'}},
  {'t':'pol','src':'raw_tau.png','op':'50% 35%','cap':'Tile Rani vs Kaala Joint','css':{'left':'200px','top':'780px','width':'680px','height':'860px','transform':'rotate(-2deg)'}},
  {'t':'note','s':'Faisla aa gaya:','b':'Joint Kaala kyun?','css':{'left':'600px','top':'700px','width':'380px','transform':'rotate(6deg)'}},
  {'t':'svg','col':'#FBF6EE','w':3,'d':DOODLE}],
'khokhli':ed(K3,'<div class=sm>Aapki tile bhi</div><div class=bd>Khokhli?</div><div class=sc>sikka bajao</div>',[
  {'t':'pol','src':'raw_khokhli.png','op':'50% 45%','cap':'dhab dhab ya tak tak?','css':{'left':'380px','top':'930px','width':'600px','height':'720px','transform':'rotate(4deg)'}},
  {'t':'hand','txt':'dhab dhab = khatra!','css':{'left':'90px','top':'1500px','color':'#F07A5E'}},
  {'t':'svg','col':'#fff','w':4,'d':'<path d="M260 1480 C 300 1380, 340 1330, 400 1300"/><path d="M385 1290 l22 6 -12 20"/>'}]),
'pankha':[{'t':'bg','src':'wall_cream.jpg'},LOGO_N(),{'t':'ed','html':'<div style="font:500 44px Familjen Grotesk;color:#1B3352;margin-bottom:14px">Comment mein number batao</div><div style="font:700 92px/0.98 Bodoni;color:#1B3352">Mistri.<br>Thekedaar.<br><span style="font:400 120px Pinyon;color:#B4523B">Ghar wale.</span></div>','css':{'left':'80px','top':'420px'}},
  {'t':'pol','src':'pankha_crop.png','op':'50% 30%','cap':'Tum kaunse ho?','css':{'left':'420px','top':'860px','width':'560px','height':'780px','transform':'rotate(4deg)'}},
  {'t':'svg','col':'#B4523B','w':4,'d':'<path d="M360 1180 c-90 -60 -60 -170 20 -130 c80 -40 110 70 20 130 z"/><path d="M300 1420 C 340 1350, 380 1320, 430 1300"/><path d="M414 1290 l22 4 -10 20"/>'}],
'cement':ed(K3,'<div class=sm>Mistri ye nahi batayega:</div><div class=bd>Cement</div><div class=sc>ya</div><div class=bd>Adhesive?</div>',[
  {'t':'hand','txt':'fark neeche hai!','css':{'left':'90px','top':'1180px','color':'#F07A5E','font-size':'80px'}},
  {'t':'chip','c':'#9A948C','n':'P20 · C1TE','code':'DEEWAR TILE','css':{'left':'720px','top':'1300px','transform':'rotate(5deg)'}}]),
'pureclean':ed('wall_navy.jpg','<div class=sm>Ye ziddi daag kaise gaya?</div><div class=sc>Pure</div><div class=bd>Clean</div>',[
  {'t':'img','src':'pureclean.png','css':{'left':'300px','top':'980px','height':'720px','filter':'drop-shadow(0 30px 40px rgba(0,0,0,.5))'}},
  {'t':'hand','txt':'baad mein dhona nahi!','css':{'left':'90px','top':'860px','color':'#F07A5E'}},
  {'t':'chip','c':'#EAF4FB','n':'PURE CLEAN','code':'TILE · GROUT · STONE','css':{'left':'760px','top':'1120px','transform':'rotate(5deg)'}}]),
'kaunsa':ed(K6,'<div class=sm>Galat bag = gayi tile.</div><div class=sc>Har tile ka</div><div class=bd>Alag Bag</div>',BAGS+[
  {'t':'chip','c':'#1B3352','n':'PURE SET P40','code':'C2TE · VITRIFIED','css':{'left':'770px','top':'950px','transform':'rotate(5deg)'}}]),
'wrapped':ed(K6,'<div class=sm>GoMax</div><div class=sc>Wrapped</div><div class=bd>2026</div>',BAGS+[
  {'t':'hand','txt':'saal ki No. 1 galti?','css':{'left':'470px','top':'560px','color':'#F07A5E','font-size':'62px'}}]),
}
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':1080,'height':1920})
    for n,c in C.items():
      if len(sys.argv)>1 and n not in sys.argv[1:]: continue
      await pg.goto(f'file:///home/claude/covers/u/c7.html?n={n}#'+u.quote(json.dumps(c)));await pg.wait_for_timeout(1000)
      await pg.screenshot(path=f'v7_{n}.jpg',type='jpeg',quality=93)
    await b.close()
asyncio.run(m())
