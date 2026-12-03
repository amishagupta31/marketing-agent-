import sys,subprocess,numpy as np
sys.argv=[sys.argv[0]]
exec(open('/home/claude/bs/mix.py').read().split('V="vo/"')[0])  # helpers: load, build, sfx
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
def starts(lst):
    names=[l.split()[1] for l in open(lst)]; t=0; S={}
    for n in names: k=n.split('/')[1][:-4]; S[k]=(t,dur(n)); t+=dur(n)
    return S,t
def native(clip,ss,d): return load("clips/"+clip,f"atrim={ss}:{ss+d},asetpts=PTS-STARTPTS,highpass=f=70,loudnorm=I=-16:TP=-2")
EL=lambda f,af="": load("/home/claude/bs/vo/"+f,(af+"," if af else "")+"loudnorm=I=-16:TP=-2")
S,T1=starts("list1.txt"); s=lambda k: S[k][0]
P=[(pad(T1,55,0.045),0)]
P+=[(load("vo/b1.mp3","atempo=0.737,loudnorm=I=-16:TP=-2"),s("p1a")+0.0)]
P+=[(tick(),s("p1b")+k*0.25) for k in range(5)]
P+=[(whoosh(),s("p1c")-0.3,0.5),(native("n34.mp4",0,5.95),s("p1c")),(native("n35.mp4",0.6,3.2),s("p1d")),(load("vo/sab.mp3","atempo=0.91,loudnorm=I=-16:TP=-2"),s("p1e")+0.147)]
P+=[(native("n5.mp4",0,6.95),s("p1f")),(native("n6.mp4",0,5.95),s("p1g"))]
P+=[(rumble(2.5),s("p1h")),(boom(),s("p1h")+0.6,0.8)]
P+=[(kick(),s("p1h")+0.6+k*0.5,0.35) for k in range(int((s("p1k")-s("p1h")-0.6)/0.5))]
P+=[(native("n7.mp4",0,8.95),s("p1i")),(pop(),s("p1i")+7.45),(sting(),s("p1i")+7.5,0.6)]
P+=[(native("n31.mp4",0,5.95),s("p1k")),(native("n32.mp4",0,3.95),s("p1l")),(native("n9.mp4",0,5.95),s("p1m"))]
P+=[(boom(),s("p1m")+5.95,0.8),(sting(),s("p1m")+6.0)]
build(T1,P,"part1_mix.wav"); print("p1",round(T1,2))
S,T2=starts("list2.txt")
nar=load("vo/nar.mp3","loudnorm=I=-16:TP=-2")
P=[(whoosh(0.6),0.25,0.6),(boom(),0.7,0.6),(pad(T2,65,0.04),0)]
P+=[(kick(),1.7+k*0.5,0.6) for k in range(int((s("p2c")-1.7)/0.5))]
P+=[(nar,1.75)]
P+=[(pop(),s(k)) for k in ("p2b2","p2b3","p2b4","p2b5","p2b6")]+[(pop(),s("p2b5")+0.65),(pop(),s("p2b6")+1.36)]
P+=[(tak(),s("p2b6")+2.2),(tak(),s("p2b6")+2.45,0.8),(whoosh(0.9),s("p2c")+0.4,0.7)]
P+=[(native("n37.mp4",0,4.95),s("p2d")),(load("vo/b1.mp3","atempo=0.716,loudnorm=I=-16:TP=-2"),s("p2e")+0.0),(native("n12.mp4",0,3.95),s("p2f"))]
P+=[(boom(),s("p2f")+3.95,0.8),(whoosh(),s("p2g")-0.2,0.5),(EL("n6.wav"),s("p2g")+0.4)]
build(T2,P,"part2_mix.wav"); print("p2",round(T2,2))
