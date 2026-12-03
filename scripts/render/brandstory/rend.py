import subprocess, sys
C="clips/"; O="ov/"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -an".split()
NORM="scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1,eq=contrast=1.03:saturation=1.04"
def run(args): subprocess.run(["ffmpeg","-nostdin","-v","error","-y"]+args,check=True)
def seg(out, src, D, ss=0, slow=1.0, layers=(), extra="", hdr=None, tpad=0):
    ins=["-ss",str(ss),"-i",C+src]; fc=[]; n=1
    pre=f"[0:v]setpts={slow}*(PTS-STARTPTS),{NORM}"+(f",tpad=stop_mode=clone:stop_duration={tpad}" if tpad else "")+(","+extra if extra else "")+f",trim=duration={D},setpts=PTS-STARTPTS[v0]"
    fc.append(pre); cur="v0"; k=0
    L=list(layers)
    if hdr: L=[(hdr,0,D-0.05)]+L
    for (png,st,en) in L:
        ins+=["-loop","1","-t",str(D),"-i",O+png+".png"]; k+=1
        fc.append(f"[{n}:v]format=rgba,fade=t=in:st={st}:d=0.18:alpha=1,fade=t=out:st={max(st,en-0.18)}:d=0.18:alpha=1[o{k}];[{cur}][o{k}]overlay[v{k}]"); cur=f"v{k}"; n+=1
    fc.append(f"[{cur}]trim=duration={D}[v]")
    run(ins+["-filter_complex",";".join(fc),"-map","[v]"]+ENC+["seg/"+out+".tmp.mp4"]); subprocess.run(["mv","seg/"+out+".tmp.mp4","seg/"+out+".mp4"]); print(out)
def card(out, png, D, layers=()):
    ins=["-loop","1","-t",str(D),"-i",O+png+".png"]; fc=["[0:v]format=yuv420p,fps=30,fade=t=in:st=0:d=0.2[v0]"]; cur="v0"; n=1; k=0
    for (p,st,en) in layers:
        ins+=["-loop","1","-t",str(D),"-i",O+p+".png"]; k+=1
        fc.append(f"[{n}:v]format=rgba,fade=t=in:st={st}:d=0.15:alpha=1[o{k}];[{cur}][o{k}]overlay[v{k}]"); cur=f"v{k}"; n+=1
    fc.append(f"[{cur}]trim=duration={D}[v]")
    run(ins+["-filter_complex",";".join(fc),"-map","[v]"]+ENC+["seg/"+out+".mp4"]); print(out)
only=sys.argv[1:]
def go(name): return not only or name in only
# ---- PART 1 ----
if go("p1a"): seg("p1a","s101.mp4",3.95,layers=[("s_b1",0.45,3.9)],extra="zoompan=z='1+0.0015*on':d=1:s=1080x1920:fps=30")
if go("p1b"): card("p1b","ago",1.5)
if go("p1c"): seg("p1c","s201.mp4",5.85,hdr="hdr1",layers=[("n1",0.35,5.6)])
if go("p1d"): seg("p1d","s202.mp4",5.85,hdr="hdr1",layers=[("n2",0.25,5.7)])
if go("p1e"):
    # logo on the blank board (camera slowly zooms): interpolate size/position over the clip's own 5.875 s, then slow down
    D0=5.875; w0,w1=430,580; cx0,cx1=695,653; cy0,cy1=415,453
    ins=["-i",C+"s203.mp4","-loop","1","-t",str(D0),"-i","logo_white.png"]
    fc=(f"[0:v]{NORM}[b];[1:v]format=rgba,scale=w='{w0}+({w1}-{w0})*t/{D0}':h=-1:eval=frame,colorchannelmixer=aa=0.95[l];"
        f"[b][l]overlay=x='{cx0}+({cx1}-{cx0})*t/{D0}-w/2':y='{cy0}+({cy1}-{cy0})*t/{D0}-h/2':eval=frame,trim=duration={D0}[v]")
    run(ins+["-filter_complex",fc,"-map","[v]"]+ENC+["seg/p1e_raw.mp4"])
    seg("p1e","../seg/p1e_raw.mp4",11.45,slow=1.95,hdr="hdr1",layers=[("n3a",0.2,5.75),("n3b",5.9,11.35)])
if go("p1f"): seg("p1f","s102.mp4",5.9,hdr="hdr1",layers=[("s_b2",0.4,5.85)])
if go("p1g"): seg("p1g","s104.mp4",3.95,hdr="hdr1",layers=[("s_c1",0.3,3.85)])
if go("p1h"): seg("p1h","s103.mp4",9.1,tpad=3.3,hdr="hdr1",layers=[("s_b3",0.2,5.85),("cliff",5.95,9.05)])
# ---- PART 2 ----
if go("p2a"):
    ins=["-loop","1","-t","1.7","-i","img/s202_last.png","-i",C+"s106.mp4"]
    fc=(f"[0:v]{NORM},trim=duration=1.7[a];[1:v]{NORM},trim=duration=1.7,setpts=PTS-STARTPTS[b];[a][b]xfade=transition=wipeleft:duration=0.5:offset=0.45,trim=duration=1.7[v]")
    run(ins+["-filter_complex",fc,"-map","[v]"]+ENC+["seg/p2a.mp4"]); print("p2a")
if go("p2b1"): seg("p2b1","s206.mp4",2.4,ss=0.6,hdr="hdr2",layers=[("w_ज्ञान",0.1,2.35),("n4",0.15,2.35)])
if go("p2b2"): card("p2b2","bags",2.0,layers=[("w_तकनीक",0.1,2.0)])
if go("p2b3"): seg("p2b3","s207.mp4",2.4,ss=0.6,hdr="hdr2",layers=[("w_जागरूकता",0.1,2.35)])
if go("p2b4"): card("p2b4","bags",1.6,layers=[("w_ब्रांडिंग",0.05,0.8),("w_डिज़ाइन",0.8,1.6)])
if go("p2b5"): seg("p2b5","s204.mp4",3.6,ss=0.2,hdr="hdr2",layers=[("w_टीम-भावना",0.1,1.8),("w_हौसला",1.8,3.55),("n5",0.1,3.55)])
if go("p2c"): seg("p2c","s208.mp4",5.0,hdr="hdr2",layers=[("echo",1.6,4.4)])
if go("p2d"): seg("p2d","s106.mp4",3.95,ss=1.0,hdr="hdr2",layers=[("s_h1",0.1,3.9)])
if go("p2e"): seg("p2e","s101.mp4",3.95,hdr="hdr2",layers=[("s_b1",0.45,3.9)])
if go("p2f"): seg("p2f","s105.mp4",3.95,hdr="hdr2",layers=[("s_c2",0.6,3.9)])
if go("p2g"): seg("p2g","s205.mp4",5.85,hdr="hdr2")
if go("p2h"): card("p2h","end",3.3)
