import sys,subprocess,numpy as np
def win(p):
    x=np.frombuffer(subprocess.run(["ffmpeg","-nostdin","-v","error","-i",p,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,np.float32)
    if len(x)==0: return None
    f=400; r=np.array([np.sqrt((x[i:i+f]**2).mean()) for i in range(0,len(x)-f,f)])
    v=np.where(r>max(0.02,r.max()*0.12))[0]
    return (round(v[0]*f/16000,2),round((v[-1]+1)*f/16000,2),round(len(x)/16000,2)) if len(v) else None
for p in sys.argv[1:]: print(p,win(p))
