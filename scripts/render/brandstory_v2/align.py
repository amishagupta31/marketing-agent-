import sys,subprocess,numpy as np,json
def pcm(p,sr=16000,af=None):
    c=["ffmpeg","-nostdin","-v","error","-i",p]+(["-af",af] if af else [])+["-f","f32le","-ac","1","-ar",str(sr),"-"]
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32)
def env(x,f=160):
    e=np.array([np.sqrt((x[i:i+f]**2).mean()) for i in range(0,len(x)-f,f)]); e=np.log1p(e*50); return e
def fit(clip,vo,lo=0.8,hi=1.25):
    a=env(pcm(clip)); v0=pcm(vo); best=(-9,)
    for s in np.arange(lo,hi+1e-9,0.02):
        n=int(len(v0)*s); idx=(np.arange(n)/s).astype(int); v=env(v0[idx])
        for off in range(0,max(1,len(a)-len(v)+1)):
            seg=a[off:off+len(v)]
            if len(seg)<len(v): break
            c=np.corrcoef(seg,v)[0,1]
            if c>best[0]: best=(c,s,off/100)
    return best
if __name__=="__main__":
    out={}
    for pair in sys.argv[1:]:
        c,v=pair.split("=")
        b=fit(c,v); out[c]={"vo":v,"corr":round(float(b[0]),3),"stretch":round(float(b[1]),3),"offset":b[2]}; print(c,out[c])
    json.dump(out,open("align.json","w"),indent=1)
