import subprocess
segs=[(0.00,3.87),(5.50,7.93),(9.37,12.99),(14.26,16.41),(17.78,20.11),(21.31,27.22),(28.48,30.82),(31.88,34.77)]
dur=[round(b-a+0.55,2) for a,b in segs]; dur[-1]+=1.2
st=[0];[st.append(st[-1]+d) for d in dur[:-1]]
parts=[]
for i,d in enumerate(dur):
  import os
  if os.path.exists(f'p{i}.mp4'): parts.append(f'p{i}.mp4'); continue
  o=f'p{i}.mp4';parts.append(o)
  subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-loop','1','-t',str(d),'-i',f'sc{i}.png','-vf',
   f"scale=w='1080*(1+0.035*t/{d})':h=-2:eval=frame,crop=1080:1920,fade=t=in:st=0:d=0.18,format=yuv420p",'-c:v','libx264','-preset','veryfast','-crf','18','-r','30',o],check=True)
open('l.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','l.txt','-c','copy','v.mp4'],check=True)
T=sum(dur)
fc=[];ins=['-i','v.mp4','-i','vo.mp3','-i','/home/claude/sfx/whoosh.mp3','-i','/home/claude/sfx/sparkle.mp3']
fc.append(f'[1:a]asplit={len(segs)}'+''.join(f'[x{i}]' for i in range(len(segs))))
for i,(a,b) in enumerate(segs):
  a0=max(0,a-0.05);b0=b+0.12;t=int((st[i]+0.18)*1000)
  fc.append(f'[x{i}]atrim={a0}:{b0},asetpts=PTS-STARTPTS,highpass=f=90,acompressor=threshold=0.1:ratio=3:attack=5:release=80,aecho=0.8:0.6:28:0.1,afade=t=out:st={b0-a0-0.08}:d=0.08,adelay={t}|{t},volume=1.9[l{i}]')
fc.append(f'[2:a]asplit={len(segs)-1}'+''.join(f'[w{i}]' for i in range(1,len(segs))))
for i in range(1,len(segs)):
  t=int(max(0,st[i]-0.35)*1000); fc.append(f'[w{i}]adelay={t}|{t},volume=0.18[s{i}]')
t=int((st[6]+0.1)*1000); fc.append(f'[3:a]adelay={t}|{t},volume=0.25[sp]')
fc.append(''.join(f'[l{i}]' for i in range(len(segs)))+''.join(f'[s{i}]' for i in range(1,len(segs)))+f'[sp]amix=inputs={2*len(segs)}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]')
subprocess.run(['ffmpeg','-y','-v','error']+ins+['-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(T),'codereel_v1.mp4'],check=True)
print(T,st)
