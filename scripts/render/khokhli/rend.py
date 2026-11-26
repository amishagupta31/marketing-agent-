import subprocess
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -an".split()
R="raw/"
def base(clip,D,slow,zoom0,zoom1):
    # slow-down, slight push-in (Ken Burns), warm grade + grain
    return (f"[0:v]setpts={slow}*PTS,scale=1080:1920:flags=lanczos,fps=30,"
            f"tpad=stop_mode=clone:stop_duration=3,trim=duration={D},setpts=PTS-STARTPTS,"
            f"scale=w='1080*({zoom0}+({zoom1}-{zoom0})*t/{D})':h=-2:eval=frame:flags=bicubic,crop=1080:1920,"
            f"eq=contrast=1.04:saturation=1.05,noise=alls=5:allf=t,setsar=1[v0]")
def shot(out,clip,D,slow,layers,z=(1.0,1.06)):
    ins=["-i",R+clip]; fc=[base(clip,D,slow,*z)]; cur="v0"; n=1; k=0
    for L in layers:
        png=L[0]; ins+=["-loop","1","-t",str(D),"-i",png]; i=n; n+=1; k+=1
        kind=L[1]
        if kind=="fade":
            _,_,st,en=L[:4]; x,y=(L[4] if len(L)>4 else (0,0))
            fc.append(f"[{i}:v]format=rgba,fade=t=in:st={st}:d=0.2:alpha=1,fade=t=out:st={en}:d=0.2:alpha=1[o{k}];[{cur}][o{k}]overlay={x}:{y}[v{k}]")
        elif kind=="pop":   # scale pop (THUK)
            _,_,st,en,cx,cy,w0=L
            fc.append(f"[{i}:v]format=rgba,scale=w='max(2,{w0}*if(lt(t-{st},0.12),0.3+0.9*(t-{st})/0.12,if(lt(t-{st},0.22),1.2-2*(t-{st}-0.12),1)))':h=-1:eval=frame,fade=t=in:st={st}:d=0.04:alpha=1,fade=t=out:st={en}:d=0.15:alpha=1[o{k}];[{cur}][o{k}]overlay=x='{cx}-w/2':y='{cy}-h/2'[v{k}]")
        elif kind=="ring":  # growing fading ripple
            _,_,st,cx,cy=L
            fc.append(f"[{i}:v]format=rgba,scale=w='max(2,60+900*max(0,t-{st}))':h=-1:eval=frame,fade=t=in:st={st}:d=0.03:alpha=1,fade=t=out:st={st+0.1}:d=0.6:alpha=1[o{k}];[{cur}][o{k}]overlay=x='{cx}-w/2':y='{cy}-h/2'[v{k}]")
        elif kind=="drop":  # bag drops in with bounce
            _,_,st,x,y=L
            fc.append(f"[{i}:v]format=rgba,fade=t=in:st={st}:d=0.08:alpha=1[o{k}];[{cur}][o{k}]overlay=x={x}:y='{y}-if(lt(t-{st},0.22),520*(1-(t-{st})/0.22)^2,if(lt(t-{st},0.36),18*sin(PI*(t-{st}-0.22)/0.14),0))'[v{k}]")
        elif kind=="slide": # slide up + fade
            _,_,st,en=L
            fc.append(f"[{i}:v]format=rgba,fade=t=in:st={st}:d=0.25:alpha=1,fade=t=out:st={en}:d=0.2:alpha=1[o{k}];[{cur}][o{k}]overlay=x=0:y='if(lt(t-{st},0.35),80*(1-(t-{st})/0.35)^2,0)'[v{k}]")
        elif kind=="scan":
            _,_,st,en=L
            fc.append(f"[{i}:v]format=rgba,fade=t=in:st={st}:d=0.2:alpha=1,fade=t=out:st={en}:d=0.3:alpha=1[o{k}];[{cur}][o{k}]overlay=x=0:y='mod((t-{st})*900,2100)-100'[v{k}]")
        cur=f"v{k}"
    fc.append(f"[{cur}]trim=duration={D}[v]")
    subprocess.run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[v]",*ENC,out+".tmp.mp4"],check=True)
    subprocess.run(["mv",out+".tmp.mp4",out+".mp4"]); print(out)
H=("q_hdr.png","fade",0,99)
import sys
only=sys.argv[1:]
_shot=shot
def shot(o,*a,**k):
    if not only or o in only: _shot(o,*a,**k)
shot("k1","213206_adc0f1dc.mp4",5.25,1.0,[H,("q_ring.png","ring",0.62,560,1500),("q_ring.png","ring",0.82,560,1500),("q_burst.png","pop",0.62,2.0,600,1290,460),("q_s_boy.png","fade",1.35,5.1)],z=(1.0,1.08))
shot("k2","213206_7ec9a293.mp4",4.25,1.0,[H,("q_ring.png","ring",0.95,640,1640),("q_s_mum.png","fade",1.35,4.1)])
shot("k3","211414_855c2c1b.mp4",6.45,1.07,[H,("q_s_t1.png","fade",0.25,6.3)])
shot("k4","202319_80a68c95.mp4",6.05,1.49,[H,("q_scan.png","scan",0.0,5.8),("q_x1.png","slide",1.0,5.85),("q_x2.png","slide",3.4,5.85),("q_s_x.png","fade",0.15,5.9)],z=(1.0,1.04))
shot("k5","213206_ddad84a4.mp4",7.25,1.43,[H,("q_bag.png","drop",3.3,770,1200),("q_nahi.png","slide",1.2,3.1),("q_s_kb.png","fade",0.2,3.05),("q_s_t2.png","fade",3.3,7.1)])
shot("k6","202319_0734cbca.mp4",4.4,1.08,[H,("q_chk.png","slide",1.0,4.25),("q_s_t3.png","fade",0.3,4.25)])
