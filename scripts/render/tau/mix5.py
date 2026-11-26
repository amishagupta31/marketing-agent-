import numpy as np, subprocess
SR=48000; D=38.24; N=int(D*SR)
def load(p, sr=SR):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(sr),"-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
mix=np.zeros(N,np.float32)
def put(x,t,g=1.0):
    i=int(t*SR); x=x[:max(0,N-i)]; mix[i:i+len(x)]+=x*g
t=lambda d: np.arange(int(d*SR))/SR
def env(x,a=0.005,r=0.1):
    n=len(x); e=np.ones(n); ia=int(a*SR); ir=min(int(r*SR),n)
    if ia: e[:ia]=np.linspace(0,1,ia)
    e[-ir:]*=np.linspace(1,0,ir); return x*e
rng=np.random.default_rng(1)
def gavel():
    s=t(0.35); x=np.sin(2*np.pi*180*s)*np.exp(-s*18)+0.6*rng.standard_normal(len(s))*np.exp(-s*60)
    return env(x,0.001,0.05)*0.9
def whoosh(d=0.45):
    n=rng.standard_normal(int(d*SR)); f=np.convolve(n,np.ones(30)/30,'same')
    e=np.sin(np.linspace(0,np.pi,len(f)))**2; return f*e*1.6
def boing():
    s=t(0.6); fr=300+250*np.exp(-s*6)*np.sin(2*np.pi*9*s); ph=2*np.pi*np.cumsum(fr)/SR
    return env(np.sin(ph)*np.exp(-s*4),0.002,0.1)*0.5
def pop():
    s=t(0.12); fr=900-600*s/0.12; ph=2*np.pi*np.cumsum(fr)/SR
    return env(np.sin(ph),0.001,0.05)*0.35
def ding():
    s=t(1.2); x=np.sin(2*np.pi*1320*s)+0.4*np.sin(2*np.pi*2640*s); return env(x*np.exp(-s*3),0.001,0.2)*0.3
def knock():
    s=t(0.12); return env(np.sin(2*np.pi*120*s)*np.exp(-s*50)+0.3*rng.standard_normal(len(s))*np.exp(-s*90),0.001,0.03)*0.8
def sting():
    s=t(1.6); x=sum(np.sin(2*np.pi*f*s) for f in (110,130.8,155.6,220))/4
    x+= 0.5*rng.standard_normal(len(s))*np.exp(-s*25)
    return env(x*np.exp(-s*1.6),0.003,0.4)*0.7
def drumroll(d=0.85):
    out=np.zeros(int(d*SR)); step=int(0.035*SR)
    for k,i in enumerate(range(0,len(out)-step,step)):
        s=t(0.05); h=rng.standard_normal(len(s))*np.exp(-s*70)*(0.3+0.7*i/len(out))
        out[i:i+len(h)]+=h[:len(out)-i]
    return out*0.6
def wahwah():
    out=[]
    for f,d in ((392,0.32),(370,0.32),(349,0.32),(330,0.9)):
        s=t(d); vib=f*(1+0.012*np.sin(2*np.pi*6*s)*(s>0.3)); ph=2*np.pi*np.cumsum(vib)/SR
        x=np.sin(ph)+0.5*np.sin(2*ph)+0.3*np.sin(3*ph); out.append(env(x,0.02,0.08))
    return np.concatenate(out)*0.22
def claps(d=2.2):
    out=np.zeros(int(d*SR))
    for _ in range(90):
        i=rng.integers(0,len(out)-3000); s=t(0.03); out[i:i+len(s)]+=rng.standard_normal(len(s))*np.exp(-s*150)
    return env(out,0.2,0.6)*0.25
# clip audio from Flow: only where nobody speaks (it has its own AI voices)
VW=[(0.5,2.95),(2.95,8.08),(8.5,14.64),(16.2,23.52),(24.09,29.25),(29.49,32.48)]
vm=np.zeros(N,np.float32)
for a,b in VW: vm[int((a-0.12)*SR):int((b+0.12)*SR)]=1
k=int(0.15*SR); vm=np.convolve(vm,np.ones(k)/k,'same'); gate=1-np.clip(vm,0,1)
clipbus=np.zeros(N,np.float32); cuts=[0,7.93,15.86,23.79]
for i,(c,g) in enumerate((("c1",0.32),("c2",0.0),("c3",0.28),("c4",0.34))):
    a=load(f"{c}.mp4"); j=int(cuts[i]*SR); a=a[:N-j]; clipbus[j:j+len(a)]+=a*g
mix+=clipbus*gate
# soft room tone so muted parts are not dead silent
rt=np.convolve(rng.standard_normal(N),np.ones(200)/200,'same'); mix+=rt/np.max(np.abs(rt))*0.02
# voices
for v,tt in (("T1",0.5),("R1",2.95),("K1",8.5),("T2",16.2),("T3",24.09),("T4",29.49)):
    put(load(f"vo/{v}.wav"),tt,1.0)
# sfx
def tuck(f=1100):
    q=t(0.07); fr=f-500*q/0.07; ph=2*np.pi*np.cumsum(fr)/SR
    return env(np.sin(ph),0.001,0.03)*0.3
def bubble():
    q=t(0.16); fr=420+900*q/0.16; ph=2*np.pi*np.cumsum(fr)/SR
    return env(np.sin(ph)*np.exp(-q*10),0.002,0.05)*0.45
for st in (3.2,10.93,17.06,25.79,30.39):
    for j,f in enumerate((900,1100,1300)): put(tuck(f),st+0.13*j)
    put(bubble(),st+0.42)
put(gavel(),0.1); put(whoosh(),7.7,0.5); put(whoosh(),15.6,0.5); put(whoosh(),32.7,0.5); put(whoosh(),35.5,0.4)
put(boing(),11.4,0.8); put(wahwah(),14.75)
put(sting(),15.9); put(knock(),18.3); put(knock(),18.65)
put(drumroll(),22.95); put(gavel(),23.82); put(gavel(),24.0,0.7)
put(gavel(),30.85,0.8); put(claps(),30.9); put(ding(),35.75)
pk=np.max(np.abs(mix)); mix=mix/pk*0.95 if pk>0.95 else mix
import wave; w=wave.open("mix_v5.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
