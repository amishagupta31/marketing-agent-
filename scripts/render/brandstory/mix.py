import numpy as np, subprocess, wave, sys
SR=48000; rng=np.random.default_rng(3)
def load(p, af=None):
    cmd=["ffmpeg","-nostdin","-v","error","-i",p]+(["-af",af] if af else [])+["-f","f32le","-ac","1","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).copy()
T=lambda d: np.arange(int(d*SR))/SR
def env(x,a=0.005,r=0.1):
    n=len(x); e=np.ones(n); ia=min(int(a*SR),n); ir=min(int(r*SR),n)
    if ia: e[:ia]=np.linspace(0,1,ia)
    if ir: e[-ir:]*=np.linspace(1,0,ir)
    return x*e
lp=lambda x,k: np.convolve(x,np.ones(k)/k,'same')
def whoosh(d=0.5): f=lp(rng.standard_normal(int(d*SR)),25); return f*np.sin(np.linspace(0,np.pi,len(f)))**2*1.3
def boom(): s=T(1.6); return env((np.sin(2*np.pi*48*s)+0.5*np.sin(2*np.pi*72*s))*np.exp(-s*2.2)+0.4*lp(rng.standard_normal(len(s)),40)*np.exp(-s*6),0.002,0.3)*0.9
def kick(): s=T(0.3); ph=2*np.pi*np.cumsum(110*np.exp(-s*18)+45)/SR; return env(np.sin(ph)*np.exp(-s*9),0.001,0.05)*0.55
def tick(): s=T(0.05); return env(rng.standard_normal(len(s))*np.exp(-s*120),0.001,0.02)*0.35
def pop(): s=T(0.14); ph=2*np.pi*np.cumsum(420+700*s/0.14)/SR; return env(np.sin(ph)*np.exp(-s*10),0.002,0.04)*0.35
def tak(): s=T(0.12); return env(np.sin(2*np.pi*420*s)*np.exp(-s*70)+0.5*rng.standard_normal(len(s))*np.exp(-s*120),0.001,0.03)*0.6
def jingle():
    out=np.zeros(int(0.9*SR))
    for _ in range(9):
        i=rng.integers(0,int(0.5*SR)); s=T(0.35); f=rng.uniform(2500,5200)
        x=np.sin(2*np.pi*f*s)*np.exp(-s*14); out[i:i+len(x)]+=x[:len(out)-i]
    return out*0.12
def rumble(d): x=lp(rng.standard_normal(int(d*SR)),180); x=x/np.abs(x).max(); am=0.6+0.4*np.sin(2*np.pi*7*T(d)); return env(x*am,0.3,0.5)*0.25
def pad(d,base=55,amp=0.06):
    s=T(d); x=sum(np.sin(2*np.pi*f*s+ph) for f,ph in ((base,0),(base*1.5,1),(base*2,2),(base*3,.5)))/4
    x*=0.7+0.3*np.sin(2*np.pi*0.1*s); return env(x,1.5,1.5)*amp
def sting(): s=T(2.2); x=sum(np.sin(2*np.pi*f*s) for f in (110,130.8,164.8,220))/4; return env(x*np.exp(-s*1.2),0.004,0.6)*0.5
def build(D, items, out):
    N=int(D*SR); mix=np.zeros(N,np.float32)
    def put(x,t,g=1.0):
        i=int(t*SR)
        if i>=N: return
        x=x[:N-i]; mix[i:i+len(x)]+=x*g
    for it in items: put(*it)
    mix+=lp(rng.standard_normal(N),300)/30*0.4
    pk=np.abs(mix).max(); mix=mix/pk*0.95 if pk>0.95 else mix
    w=wave.open(out,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
V="vo/"
n12=load(V+"n12.wav"); n3=load(V+"n3.wav"); b2=load(V+"b2.wav")
sl=lambda x,a,b: x[int(a*SR):int(b*SR) if b else None]
def tempo(x,t):
    import tempfile,os
    f=tempfile.mktemp(suffix=".wav"); w=wave.open(f,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
    y=load(f,f"atempo={t}"); os.remove(f); return y
b1=load(V+"b1.wav","atempo=0.835")
P1=[(b1,0.5),(pad(47.8,55,0.05),0)]
P1+=[(tick(),3.97+k*0.25) for k in range(6)]
P1+=[(whoosh(),5.3,0.5),(sl(n12,0,5.1),5.82),(sl(n12,6.15,None),11.58),(rumble(4.2),12.4),(boom(),12.8)]
P1+=[(kick(),12.8+k*0.5,0.5) for k in range(32)]
P1+=[(tempo(sl(n3,0,5.75),1.04),17.4),(tempo(sl(n3,6.25,None),1.04),23.1),(whoosh(),28.45,0.5)]
P1+=[(load(V+"b2.wav","atempo=1.055"),29.07),(load(V+"c1.wav"),34.93),(load(V+"b3.wav","atempo=1.06"),38.8),(boom(),44.55,0.8),(sting(),44.6)]
build(47.8,P1,"part1_mix.wav")
P2=[(whoosh(0.6),0.25,0.6),(boom(),0.7,0.6),(pad(39.8,65,0.045),0)]
P2+=[(kick(),1.7+k*0.5,0.6) for k in range(24)]
P2+=[(load(V+"n45.wav","atempo=1.056"),1.75)]
P2+=[(pop(),t) for t in (1.8,4.2,6.2,8.55,9.3,10.2,11.9)]
P2+=[(tak(),12.3),(tak(),12.55,0.8),(whoosh(0.9),14.4,0.7)]
echo=load(V+"b2.wav","atrim=1.3:4.15,aecho=0.8:0.7:180:0.4,volume=0.55")
P2+=[(echo,15.3),(load(V+"h1.wav","atempo=1.35"),19.3),(load(V+"b1.wav","atempo=0.835"),23.17),(load(V+"c2.wav","atempo=0.93"),27.28)]
P2+=[(jingle(),32.2),(jingle(),33.0,0.7),(whoosh(),36.3,0.5),(boom(),36.5,0.8),(load(V+"n6.wav"),36.9)]
build(39.8,P2,"part2_mix.wav")
