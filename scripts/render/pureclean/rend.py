import subprocess,sys
exec(open('/home/claude/bs2/rend2.py').read().split('only=sys.argv')[0].replace('C="clips/"; O="ov/"','C="clips/"; O="ov/"'))
only=sys.argv[1:]; go=lambda n: not only or n in only
if go("a"): seg("a","g1.mp4",2.4,ss=0,sharp=True,layers=[("s1",0.3,2.35)])
if go("b"): seg("b","d2.mp4",3.97,sharp=True,layers=[("s2",0.35,3.9)])
if go("c"): seg("c","g3.mp4",3.0,ss=0.5,sharp=True,layers=[("s3",0.35,2.95)])
if go("d"):
    run(["-i","img/t4.png","-frames:v","1","-vf","scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=18,eq=brightness=-0.08","seg/d_bg.png"])
    D=1.8
    fc=("[0:v]format=yuv420p,fps=30[b];[1:v]scale=-1:1040,format=rgba[p];"
        "[b][p]overlay=x=(W-w)/2:y='if(lt(t,0.35),-1100+(1100+560)*t/0.35,560-40*abs(sin((t-0.35)*9))*exp(-(t-0.35)*4))':eval=frame,"
        f"fade=t=in:st=0:d=0.05,trim=duration={D}[v]")
    run(["-loop","1","-t",str(D),"-i","seg/d_bg.png","-loop","1","-t",str(D),"-i","pureclean.png","-filter_complex",fc,"-map","[v]"]+ENC+["seg/d.mp4"]); print("d")
if go("e"): seg("e","d4.mp4",3.97,sharp=True,layers=[("s4",0.25,3.6)])
if go("f"): seg("f","g5.mp4",4.4,ss=0,sharp=True,layers=[("s5",0.5,2.9),("c1",0.3,1.6,0),("c2",1.6,2.9,0),("c3",2.9,4.4,0)])
if go("g"): seg("g","d6.mp4",3.97,sharp=True,layers=[("s6",0.2,3.6)])
if go("h"): card("h","end",4.6)
if go("bt"): seg("bt","bt.mp4",3.97,sharp=True,layers=[("s4",0.25,3.6)])
