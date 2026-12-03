import sys,subprocess,numpy as np
exec(open('/home/claude/bs/mix.py').read().split('V="vo/"')[0])
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
S={};t=0
for l in open("list.txt"):
    n=l.split()[1]; S[n.split('/')[1][:-4]]=t; t+=dur(n)
TT=t
V=lambda f,af="": load("vo/"+f,(af+"," if af else "")+"loudnorm=I=-16:TP=-2")
nat=lambda c,ss,d: load("clips/"+c,f"atrim={ss}:{ss+d},asetpts=PTS-STARTPTS,highpass=f=70,loudnorm=I=-16:TP=-2")
def scrub(d):
    x=lp(rng.standard_normal(int(d*SR)),6); am=(0.5+0.5*np.sign(np.sin(2*np.pi*5*T_(d))))
    return env(x*am,0.01,0.1)*0.18
T_=lambda d: np.arange(int(d*SR))/SR
def fizz(d): x=rng.standard_normal(int(d*SR)); x=x-lp(x,3); return env(x*(0.5+0.5*rng.random(len(x))>0.97)*1.0+x*0.05,0.2,0.4)*0.25
def ding():
    s=T_(1.2); return env(sum(np.sin(2*np.pi*f*s)*np.exp(-s*4) for f in (1318,1976,2637))/3,0.002,0.3)*0.5
def chime():
    out=np.zeros(int(1.2*SR))
    for k,f in enumerate((1568,2093,2637,3136)):
        s=T_(0.8); x=np.sin(2*np.pi*f*s)*np.exp(-s*6); i=int(k*0.08*SR); out[i:i+len(x)]+=x[:len(out)-i]
    return out*0.15
def bed(d,bpm=112):
    out=np.zeros(int(d*SR)); beat=60/bpm; notes=[523,659,784,659,587,698,880,698]
    for k in range(int(d/ (beat/2))):
        s=T_(0.22); f=notes[k%8]; x=np.sin(2*np.pi*f*s)*np.exp(-s*14)*0.06; i=int(k*beat/2*SR); out[i:i+len(x)]+=x[:len(out)-i]
        if k%2==0:
            kk=kick()*0.5; out[i:i+len(kk)]+=kk[:len(out)-i]
    return out
P=[(bed(S["h"])*0.8,0),(whoosh(),0,0.6)]
P+=[(V("L1.mp3"),S["a"]+0.35),(load("vo/L2.mp3","atempo=0.747,loudnorm=I=-16:TP=-2"),S["b"]+0.34)]
P+=[(scrub(2.6),S["c"]+0.2),(V("L3.mp3"),S["c"]+0.5)]
P+=[(whoosh(0.4),S["bt"]-0.15,0.7),(ding(),S["bt"]),(boom(),S["bt"],0.3)]
P+=[(nat("bt.mp4",0,3.97),S["bt"]),(fizz(4.2),S["f"]),(V("L5.mp3"),S["f"]+0.5)]
P+=[(pop(),S["f"]+t,0.8) for t in (0.3,1.6,2.9)]
P+=[(nat("d6.mp4",0,3.97),S["g"]),(chime(),S["g"]+2.6),(whoosh(),S["h"]-0.2,0.5),(V("L7.mp3"),S["h"]+0.35),(sting(),S["h"]+0.1,0.5)]
build(TT,P,"mix.wav"); print(round(TT,2),S)
