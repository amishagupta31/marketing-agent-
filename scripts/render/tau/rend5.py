import subprocess
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -an".split()
# shot: clip, dur, pad, band, layers [(png,start,end,fadein)], puns [(name,start,end)]
S={
 "t1":("c1",7.93,0,False,[("q_hdr.png",0,7.8,.3),("q_s_t1.png",.5,2.75,.18),("q_s_r1.png",2.95,7.7,.18)],[("p1",3.2,5.6)]),
 "t2":("c2",7.93,0,True,[("q_hdr.png",0,7.8,.2),("q_s_k1.png",.6,7.6,.18)],[("p2",3.0,5.4)]),
 "t3":("c3",7.93,0,False,[("q_hdr.png",0,7.8,.2),("q_s_t2.png",.4,7.7,.18)],[("p3",1.2,3.6)]),
 "t4":("c4",9.13,1.2,False,[("q_hdr.png",0,9.0,.2),("q_s_t3.png",.3,5.5,.18),("q_s_t4.png",5.7,9.0,.18)],[("p4",2.0,4.8),("p5",6.6,8.9)]),
}
for out,(clip,D,pad,band,layers,puns) in S.items():
    ins=["-i",clip+".mp4"]; n=1; fc=[]
    def add(p):
        global n
        ins.extend(["-loop","1","-t",str(D),"-i",p]); n+=1; return n-1
    base=f"[0:v]scale=1080:1920:flags=lanczos,fps=30,setsar=1"+(f",tpad=stop_mode=clone:stop_duration={pad}" if pad else "")
    if band:
        i=add("o_band.png"); fc.append(base+f"[b0];[b0][{i}:v]overlay,drawbox=y=1600:h=220:w=iw:color=0x0B1525@1:t=fill[v0]")
    else: fc.append(base+"[v0]")
    cur="v0"; k=0
    def ov(png,st,en,fi):
        global cur,k
        i=add(png); k+=1
        fc.append(f"[{i}:v]format=rgba,fade=t=in:st={st}:d={fi}:alpha=1,fade=t=out:st={en}:d=0.18:alpha=1[o{k}];[{cur}][o{k}]overlay[v{k}]"); cur=f"v{k}"
    for (pn,st,en) in puns:
        # dots tuck-tuck-tuck, then frosted glass bubble
        for j in range(3): ov(f"q_{pn}d{j}.png",st+0.13*j,en,0.06)
        m=add(f"q_{pn}m.png"); k+=1; bs=st+0.42
        fc.append(f"[{cur}]split[a{k}][c{k}];[c{k}]boxblur=18:2[bl{k}];[{m}:v]format=gray,fade=t=in:st={bs}:d=0.12,fade=t=out:st={en}:d=0.18[mk{k}];[bl{k}][mk{k}]alphamerge[g{k}];[a{k}][g{k}]overlay[v{k}]"); cur=f"v{k}"
        ov(f"q_{pn}b.png",bs,en,0.12)
    for L in layers: ov(*L)
    fc.append(f"[{cur}]trim=duration={D}[v]")
    cmd=["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[v]",*ENC,out+".tmp.mp4"]
    subprocess.run(cmd,check=True); subprocess.run(["mv",out+".tmp.mp4",out+".mp4"])
    print(out)
