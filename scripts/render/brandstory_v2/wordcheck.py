import librosa,numpy as np,subprocess,sys,json
def pcm(p,ss=0,d=None):
    c=["ffmpeg","-nostdin","-v","error","-ss",str(ss)]+(["-t",str(d)] if d else [])+["-i",p,"-f","f32le","-ac","1","-ar","16000","-"]
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).copy()
def feat(y):
    m=librosa.feature.mfcc(y=y,sr=16000,n_mfcc=20,hop_length=160); return (m-m.mean(1,keepdims=True))/(m.std(1,keepdims=True)+1e-6), librosa.feature.rms(y=y,hop_length=160)[0]
def check(clip,ss,d,vo,n=4):
    A,ra=feat(pcm(clip,ss,d)); yb=pcm(vo); B,rb=feat(yb)
    v=np.where(rb>rb.max()*0.1)[0]; s0,e0=v[0],v[-1]
    D,wp=librosa.sequence.dtw(X=B,Y=A,metric='cosine'); wp=wp[::-1]; bad=[]
    for k in range(n):
        s=s0+(e0-s0)*k//n; e=s0+(e0-s0)*(k+1)//n
        idx=[(i,j) for i,j in wp if s<=i<e]
        cost=np.mean([1-np.dot(B[:,i],A[:,j])/(np.linalg.norm(B[:,i])*np.linalg.norm(A[:,j])+1e-9) for i,j in idx])
        js=[j for i,j in idx]; ld=np.mean(ra[min(js):max(js)+1])/max(np.mean(rb[s:e]),1e-6)
        ok=cost<0.6 and ld>0.4
        if not ok: bad.append(k)
        print(f"   part {k+1}/{n} vo {s/100:.2f}-{e/100:.2f} -> clip {min(js)/100:.2f}-{max(js)/100:.2f} cost {cost:.2f} loud-ratio {ld:.2f} {'ok' if ok else 'MISSING?'}")
    return bad
if __name__=="__main__":
    for spec in sys.argv[1:]:
        c,ss,d,v=spec.split(","); print(c,v); check(c,float(ss),float(d),v)
