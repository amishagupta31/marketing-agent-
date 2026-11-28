import numpy as np, subprocess, wave
SR=48000; D=38.9; N=int(D*SR); rng=np.random.default_rng(7)
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).copy()
mix=np.zeros(N,np.float32)
def put(x,t,g=1.0):
    i=int(t*SR); x=x[:max(0,N-i)]; mix[i:i+len(x)]+=x*g
T=lambda d: np.arange(int(d*SR))/SR
def env(x,a=0.005,r=0.1):
    n=len(x); e=np.ones(n); ia=int(a*SR); ir=min(int(r*SR),n)
    if ia: e[:ia]=np.linspace(0,1,ia)
    e[-ir:]*=np.linspace(1,0,ir); return x*e
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
def thuk():  # hollow knock
    s=T(0.45); x=np.sin(2*np.pi*95*s)*np.exp(-s*14)+0.5*np.sin(2*np.pi*190*s)*np.exp(-s*22)+0.4*lp(rng.standard_normal(len(s)),8)*np.exp(-s*45)
    return env(x,0.001,0.1)*0.9
def tak():   # solid knock
    s=T(0.12); x=np.sin(2*np.pi*420*s)*np.exp(-s*70)+0.5*rng.standard_normal(len(s))*np.exp(-s*120)
    return env(x,0.001,0.03)*0.6
def coin():
    s=T(0.9); x=sum(np.sin(2*np.pi*f*s)*np.exp(-s*d) for f,d in ((3150,7),(4720,9),(6100,12)))/3
    return env(x,0.001,0.2)*0.25
def whoosh(d=0.4):
    f=lp(rng.standard_normal(int(d*SR)),25); return f*np.sin(np.linspace(0,np.pi,len(f)))**2*1.4
def thud():
    s=T(0.4); x=np.sin(2*np.pi*70*s)*np.exp(-s*12)+0.6*lp(rng.standard_normal(len(s)),20)*np.exp(-s*30)
    return env(x,0.001,0.1)*1.0
def pop():
    s=T(0.14); ph=2*np.pi*np.cumsum(420+700*s/0.14)/SR; return env(np.sin(ph)*np.exp(-s*10),0.002,0.04)*0.35
def ding():
    s=T(1.0); return env((np.sin(2*np.pi*1320*s)+0.4*np.sin(2*np.pi*1980*s))*np.exp(-s*3.5),0.001,0.2)*0.22
def drone(d):
    s=T(d); x=(np.sin(2*np.pi*55*s)+0.5*np.sin(2*np.pi*82.5*s))*0.5+0.3*lp(rng.standard_normal(len(s)),400)*8
    return env(x*(0.6+0.4*np.sin(2*np.pi*0.25*s)),0.8,0.6)*0.12
def scrape(d):
    n=rng.standard_normal(int(d*SR)); x=n-lp(n,6); x=lp(x,3)
    am=0.5+0.5*np.abs(np.sin(2*np.pi*1.6*np.arange(len(x))/SR)); return env(x*am,0.2,0.4)*0.08
# room tone
rt=lp(rng.standard_normal(N),300); mix+=rt/np.max(np.abs(rt))*0.018
# voices
for n,t in (("boy",2.75),("mummy",8.37),("tau1",11.73),("xray",17.1),("koibhi",22.05),("tau2",24.77),("trowel",29.82),("boyend",34.47)):
    put(load(f"vo/{n}.wav"),t,1.0)
# sfx
put(thuk(),0.62); put(coin(),0.64)
put(tak(),5.65); put(tak(),5.95,0.8); put(thuk(),6.25,0.8)
for c in (5.267,10.433,16.9,24.467,29.667,34.067): put(whoosh(),c-0.2,0.45)
put(drone(7.5),16.9); put(pop(),17.5); put(pop(),19.5); put(pop(),22.0)
put(thud(),24.467+0.57)
put(scrape(1.8),29.7); put(ding(),32.3)
put(pop(),34.27); put(tak(),35.3,0.6); put(thuk(),35.65,0.6)
pk=np.max(np.abs(mix)); mix=mix/pk*0.95 if pk>0.95 else mix
w=wave.open("mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); w.close()
