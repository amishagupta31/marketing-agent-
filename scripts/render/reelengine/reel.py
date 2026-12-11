import subprocess,json,sys,os,asyncio,urllib.parse as U
from playwright.async_api import async_playwright
def run(c): subprocess.run(c,check=True)
async def stickers(stk,out,spec):
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1080,'height':1920})
    for i,s in enumerate(stk):
      await pg.goto('file:///home/claude/newcontent/eng/st.html?'+U.urlencode({**{k:str(v) for k,v in s.items() if k not in('t0','t1')},**spec.get('font',{})}));await pg.evaluate('document.fonts.ready');await pg.wait_for_timeout(300)
      await pg.screenshot(path=f'{out}/s{i}.png',omit_background=True)
    await b.close()
def build(spec):
  name=spec['name'];out=f'/home/claude/newcontent/out/{name}';os.makedirs(out,exist_ok=True)
  asyncio.run(stickers(spec['stickers'],out,spec))
  parts=[];T=0;thaks=[]
  for i,s in enumerate(spec['shots']):
    o=f'{out}/p{i}.mp4';d=s['dur']
    if s['kind']=='img':
      vf=f"scale=1080:1920,format=yuv420p" + (f",scale=w='1080*(1+0.04*t/{d})':h=-2:eval=frame,crop=1080:1920" if d>1.2 else '')
      run(['ffmpeg','-y','-v','error','-framerate','30','-loop','1','-t',str(d),'-i',s['src'],'-f','lavfi','-t',str(d),'-i','anullsrc=r=48000:cl=stereo','-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','19','-r','30','-pix_fmt','yuv420p','-c:a','aac','-shortest',o])
      if s.get('thak'): thaks.append(T)
    else:
      rot='transpose=2,' if s.get('rot') else ''
      pre=rot+(f"crop=iw*{s['crop'][2]}:ih*{s['crop'][3]}:iw*{s['crop'][0]}:ih*{s['crop'][1]}," if s.get('crop') else '')
      if s.get('land'):
        fc=f"[0:v]{pre}split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5,eq=brightness=-0.15[bg];[b]scale=1080*{s.get('lz',1)}:-2,crop=1080:min(ih\\,1920)[fg];[bg][fg]overlay=0:(H-h)/2,format=yuv420p[v]"
      else:
        fc=f"[0:v]{pre}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.04:saturation=1.05,format=yuv420p[v]"
      run(['ffmpeg','-y','-v','error','-ss',str(s['start']),'-t',str(d),'-i',s['src'],'-filter_complex',fc+f';[0:a]volume={s.get("vol",0.14)},aresample=48000,aformat=channel_layouts=stereo[a2]','-map','[v]','-map','[a2]','-c:v','libx264','-preset','veryfast','-crf','19','-r','30','-c:a','aac',o])
    parts.append(o);T+=d
  open(f'{out}/l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
  run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{out}/l.txt','-c:v','copy','-c:a','aac',f'{out}/base.mp4'])
  # overlays
  ins=['-i',f'{out}/base.mp4'];fc=[];last='[0:v]'
  for i,s in enumerate(spec['stickers']):
    ins+=['-i',f'{out}/s{i}.png'];fc.append(f"{last}[{i+1}:v]overlay=0:0:enable='between(t,{s['t0']},{s['t1']})'[o{i}]");last=f'[o{i}]'
  # audio
  n=len(spec['stickers'])+1;vo=spec['vo'];ins+=['-i',vo];vi=n;n+=1
  fc.append(f"[{vi}:a]asplit={len(spec['lines'])}"+''.join(f'[x{j}]' for j in range(len(spec['lines']))))
  mix=[]
  for j,(t,a,b) in enumerate(spec['lines']):
    a0=max(0,a-0.05);b0=b+0.12;ms=int(t*1000)
    fc.append(f'[x{j}]atrim={a0}:{b0},asetpts=PTS-STARTPTS,highpass=f=90,acompressor=threshold=0.1:ratio=3:attack=5:release=80,aecho=0.8:0.6:28:0.1,afade=t=out:st={b0-a0-0.08}:d=0.08,adelay={ms}|{ms},volume=2.6[l{j}]');mix.append(f'[l{j}]')
  fc.append(''.join(mix)+f'amix=inputs={len(mix)}:normalize=0[voa]');fc.append('[voa]asplit[vo][vk]')
  sfx=[]
  for (f,t,v) in [('/home/claude/newcontent/au/thak.mp3',t,0.3) for t in thaks]+spec.get('sfx',[]):
    ins+=['-i',f];ms=int(t*1000);fc.append(f'[{n}:a]adelay={ms}|{ms},volume={v}[f{n}]');sfx.append(f'[f{n}]');n+=1
  if spec.get('bed'):
    ins+=['-stream_loop','-1','-i',spec['bed']];fc.append(f"[{n}:a]volume={spec.get('bedvol',0.10)},afade=t=in:d=0.3,afade=t=out:st={T-0.6}:d=0.6[mus]");sfx.append('[mus]');n+=1
  fc.append('[0:a]'+''.join(sfx)+f'amix=inputs={len(sfx)+1}:normalize=0:duration=first[bed]')
  fc.append('[bed][vk]sidechaincompress=threshold=0.015:ratio=14:attack=8:release=280:makeup=1[duck]')
  fc.append('[duck][vo]amix=inputs=2:normalize=0:duration=first,volume=3.2,alimiter=limit=0.84:level=false,aresample=48000[a]')
  run(['ffmpeg','-y','-v','error']+ins+['-filter_complex',';'.join(fc),'-map',last,'-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','5M','-bufsize','10M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(T),f'{out}/{name}.mp4'])
  for p in parts: os.remove(p)
  print(name,T)
if __name__=='__main__':
  build(json.load(open(sys.argv[1])))
