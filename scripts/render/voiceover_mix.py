import subprocess
M='/home/claude/gomax_marketing_agent/control-room/media/full/'
def build(video,lines,pad,sfx,out):
  srcs=sorted(set(l[0] for l in lines)); ins=['-i',M+video]
  for s in srcs: ins+=['-i',s]
  fc=[f'[0:v]tpad=stop_mode=clone:stop_duration={pad}[v]',f'[0:a]apad=pad_dur={pad},volume=0.12[bg]']
  cnt={s:sum(1 for l in lines if l[0]==s) for s in srcs}; used={s:0 for s in srcs}
  for k,s in enumerate(srcs): fc.append(f'[{k+1}:a]asplit={cnt[s]}'+''.join(f'[x{k}_{i}]' for i in range(cnt[s])))
  for i,(s,a,b,st,tp) in enumerate(lines):
    k=srcs.index(s); lab=f'x{k}_{used[s]}'; used[s]+=1
    a=max(0,a-0.05);b=b+0.12; t=f',atempo={tp}' if tp!=1 else ''
    fc.append(f'[{lab}]atrim={a}:{b},asetpts=PTS-STARTPTS,highpass=f=90,acompressor=threshold=0.1:ratio=3:attack=5:release=80,aecho=0.8:0.6:28:0.1{t},afade=t=out:st={(b-a)/tp-0.08}:d=0.08,adelay={int(st*1000)}|{int(st*1000)},volume=1.9[l{i}]')
  fc.append(''.join(f'[l{i}]' for i in range(len(lines)))+f'amix=inputs={len(lines)}:normalize=0,apad[vo0]')
  fc.append('[vo0]asplit[vo][vk]')
  sl=[]; base=len(srcs)+1
  for j,(f,t,vol) in enumerate(sfx):
    ins+=['-i',f]; fc.append(f'[{base+j}:a]adelay={int(t*1000)}|{int(t*1000)},volume={vol*0.55:.2f}[s{j}]'); sl.append(f'[s{j}]')
  fc.append('[bg]'+''.join(sl)+f'amix=inputs={len(sl)+1}:normalize=0:duration=first[fx]')
  fc.append('[fx][vk]sidechaincompress=threshold=0.02:ratio=10:attack=10:release=350[duck]')
  fc.append('[duck][vo]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]')
  subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error']+ins+['-filter_complex',';'.join(fc),'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k',out],check=True)
F='vo5_factory.mp3';P='vo6_p.mp3'
build('2026-12-14-reel-factory_v2.mp4',[(F,0.00,2.36,0.15,1),(F,3.50,5.42,2.55,1),(F,6.55,8.21,4.75,1),(P,0.00,3.78,8.05,1),(F,14.18,15.92,13.25,1),(F,16.53,17.96,16.45,1),(P,5.45,11.31,19.65,1)],3.6,
 [('belt.mp3',0,0.45),('thud.mp3',2.45,0.6),('stitch.mp3',4.65,0.5),('thud.mp3',12.2,0.6),('truck.mp3',13.15,0.55),('whoosh.mp3',19.3,0.5)],'factory_v6_full.mp4')
S='vo5_sampling.mp3'
ss=[(0.00,2.10),(3.50,4.98),(6.43,8.77),(10.09,11.40),(12.72,14.68),(15.95,17.68),(18.95,20.24),(21.45,22.79),(24.02,25.46),(26.60,32.68)]
st=[0.15,3.2,6.0,8.8,11.85,14.7,17.7,20.75,23.4,26.65]
build('2026-12-13-reel-sampling_v1.mp4',[(S,a,b,t,1) for (a,b),t in zip(ss,st)],3.3,
 [('lid.mp3',5.9,0.6),('scrape.mp3',8.7,0.55),('scrape.mp3',14.57,0.55),('sponge.mp3',17.6,0.6),('sparkle.mp3',20.63,0.5),('whoosh.mp3',26.3,0.5)],'sampling_v5_full.mp4')
