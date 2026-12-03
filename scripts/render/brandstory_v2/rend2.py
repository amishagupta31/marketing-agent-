import subprocess, sys, json
C="clips/"; O="ov/"
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -an".split()
NORM="scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,setsar=1,eq=contrast=1.03:saturation=1.04"
SHARP=",unsharp=5:5:0.7:5:5:0.0"
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y"]+a,check=True)
def seg(out,src,D,ss=0,layers=(),hdr=None,tpad=0,sharp=False):
    ins=["-ss",str(ss),"-i",C+src]; fc=[]; n=1
    fc.append(f"[0:v]setpts=PTS-STARTPTS,{NORM}"+(SHARP if sharp else "")+(f",tpad=stop_mode=clone:stop_duration={tpad}" if tpad else "")+f",trim=duration={D},setpts=PTS-STARTPTS[v0]")
    cur="v0"; k=0; L=list(layers)
    if hdr: L=[(hdr,0,D-0.02,0.18)]+L
    for it in L:
        png,st,en=it[:3]; fd=it[3] if len(it)>3 else 0.18
        ins+=["-loop","1","-t",str(D),"-i",O+png+".png"]; k+=1
        f=f"format=rgba"+(f",fade=t=in:st={st}:d={fd}:alpha=1,fade=t=out:st={max(st,en-fd)}:d={fd}:alpha=1" if fd else f",trim=start={st}:end={en},setpts=PTS-STARTPTS")
        if fd: fc.append(f"[{n}:v]{f}[o{k}];[{cur}][o{k}]overlay[v{k}]")
        else: fc.append(f"[{n}:v]{f}[o{k}];[{cur}][o{k}]overlay=enable='between(t,{st},{en})':eof_action=pass,setpts=PTS-STARTPTS[v{k}]") if False else fc.append(f"[{n}:v]format=rgba[o{k}];[{cur}][o{k}]overlay=enable='between(t,{st},{en-0.001})'[v{k}]")
        cur=f"v{k}"; n+=1
    fc.append(f"[{cur}]trim=duration={D}[v]")
    run(ins+["-filter_complex",";".join(fc),"-map","[v]"]+ENC+[f"seg/{out}.tmp.mp4"]); subprocess.run(["mv",f"seg/{out}.tmp.mp4",f"seg/{out}.mp4"]); print(out,flush=True)
def card(out,png,D,layers=()):
    ins=["-loop","1","-t",str(D),"-i",O+png+".png"]; fc=["[0:v]format=yuv420p,fps=30[v0]"]; cur="v0"; n=1; k=0
    for (p,st,en) in layers:
        ins+=["-loop","1","-t",str(D),"-i",O+p+".png"]; k+=1
        fc.append(f"[{n}:v]format=rgba[o{k}];[{cur}][o{k}]overlay=enable='between(t,{st},{en-0.001})'[v{k}]"); cur=f"v{k}"; n+=1
    fc.append(f"[{cur}]trim=duration={D}[v]")
    run(ins+["-filter_complex",";".join(fc),"-map","[v]"]+ENC+[f"seg/{out}.mp4"]); print(out,flush=True)
only=sys.argv[1:]; go=lambda n: not only or n in only
# PART 1  (name, D) order matters for timeline
if go("p1a"): seg("p1a","n1.mp4",3.95,ss=0,sharp=True,layers=[("s_b1",0.1,3.85)])
if go("p1b"): card("p1b","ago",1.4)
if go("p1c"): seg("p1c","n34.mp4",5.95,sharp=True,hdr="hdr1",layers=[("s_dh1",0.15,5.5)])
if go("p1d"): seg("p1d","n35.mp4",3.2,ss=0.6,sharp=True,hdr="hdr1",layers=[("s_dh2",0.3,3.1)])
if go("p1e"): seg("p1e","n4.mp4",3.95,sharp=True,hdr="hdr1",layers=[("s_sab",0.25,3.6)])
if go("p1f"): seg("p1f","n5.mp4",6.95,sharp=True,hdr="hdr1",layers=[("s_ba1",0.2,6.7)])
if go("p1g"): seg("p1g","n6.mp4",5.95,sharp=True,hdr="hdr1",layers=[("s_ba2",0.08,5.9)])
if go("p1h"): seg("p1h","s202.mp4",3.0,ss=2.0,hdr="hdr1")
if go("p1i"): seg("p1i","n7.mp4",8.95,sharp=True,layers=[("s_ch6a",0.35,4.65),("s_ch6b",4.7,8.75),("board2",7.45,8.95,0.12)])
if go("p1j"):
    D0=5.875; w0,w1=430,580; cx0,cx1=695,653; cy0,cy1=415,453
    ins=["-i",C+"s203.mp4","-loop","1","-t",str(D0),"-i","logo_white.png"]
    fc=(f"[0:v]{NORM}[b];[1:v]format=rgba,scale=w='{w0}+({w1}-{w0})*t/{D0}':h=-1:eval=frame,colorchannelmixer=aa=0.95[l];"
        f"[b][l]overlay=x='{cx0}+({cx1}-{cx0})*t/{D0}-w/2':y='{cy0}+({cy1}-{cy0})*t/{D0}-h/2':eval=frame,trim=duration={D0}[v]")
    run(ins+["-filter_complex",fc,"-map","[v]"]+ENC+["clips/board_raw.mp4"])
    seg("p1j","board_raw.mp4",3.8,ss=2.0,hdr="hdr1")
if go("p1k"): seg("p1k","n31.mp4",5.95,sharp=True,hdr="hdr1",layers=[("s_b2",0.35,5.9)])
if go("p1l"): seg("p1l","n32.mp4",3.95,sharp=True,hdr="hdr1",layers=[("s_c1",0.6,3.9)])
if go("p1m"): seg("p1m","n9.mp4",8.95,tpad=3.1,sharp=True,hdr="hdr1",layers=[("s_b3",0.12,5.8),("cliff",6.0,8.9)])
# PART 2
if go("p2a"):
    ins=["-loop","1","-t","1.7","-i","s202_last.png","-ss","2.5","-i",C+"s207.mp4"]
    fc=(f"[0:v]{NORM},trim=duration=1.7[a];[1:v]{NORM},trim=duration=1.7,setpts=PTS-STARTPTS[b];[a][b]xfade=transition=wipeleft:duration=0.5:offset=0.45,trim=duration=1.7[v]")
    run(ins+["-filter_complex",fc,"-map","[v]"]+ENC+["seg/p2a.mp4"]); print("p2a")
if go("p2b1"): seg("p2b1","s106.mp4",2.0,ss=0,hdr="hdr2",layers=[("n_a",0.05,2.0,0)])
if go("p2b1b"): seg("p2b1b","s204.mp4",1.65,ss=0,hdr="hdr2",layers=[("n_a",0,1.6,0)])
if go("p2b2"): seg("p2b2","s206.mp4",0.64,ss=0.8,hdr="hdr2",layers=[("w_ज्ञान",0,0.64,0)])
if go("p2b3"): card("p2b3","bags",0.88,layers=[("w_तकनीक",0,0.88)])
if go("p2b4"): seg("p2b4","s207.mp4",0.91,ss=0.8,hdr="hdr2",layers=[("w_जागरूकता",0,0.91,0)])
if go("p2b5"): card("p2b5","bags",1.45,layers=[("w_ब्रांडिंग",0,0.65),("w_डिज़ाइन",0.65,1.45)])
if go("p2b6"): seg("p2b6","s204.mp4",3.37,ss=2.0,hdr="hdr2",layers=[("w_टीम-भावना",0,1.36,0),("w_हौसला",1.36,3.37,0),("n_b",0.05,3.3)])
if go("p2c"): seg("p2c","s208_logo.mp4",1.8,ss=0,hdr="hdr2")
if go("p2d"): seg("p2d","n37.mp4",4.95,sharp=True,hdr="hdr2",layers=[("s_h1",0.15,4.65)])
if go("p2e"): seg("p2e","n36.mp4",3.95,sharp=True,hdr="hdr2",layers=[("s_b1",0.6,3.88)])
if go("p2f"): seg("p2f","n12.mp4",5.25,tpad=1.3,sharp=True,hdr="hdr2",layers=[("s_c2",0.05,3.45)])
if go("p2g"): card("p2g","end",3.3)
