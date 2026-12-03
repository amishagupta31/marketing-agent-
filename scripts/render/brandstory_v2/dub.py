import numpy as np,librosa,json,sys
from wordcheck import pcm,feat
def dub(clip,ss,d,vo):
    A,ra=feat(pcm(clip,ss,d)); B,rb=feat(pcm(vo))
    v=np.where(rb>rb.max()*0.1)[0]; s0,e0=v[0],v[-1]
    D,wp=librosa.sequence.dtw(X=B,Y=A,metric='cosine'); wp=wp[::-1]
    a=min(j for i,j in wp if i>=s0); b=max(j for i,j in wp if i<=e0)
    # use lip window from clip loudness if DTW end/start fall in silence
    t=(e0-s0)/max(b-a,1); start=a/100-s0/100/t
    return round(start,3),round(t,3),a/100,b/100
if __name__=="__main__":
    out={}
    for spec in sys.argv[1:]:
        k,c,ss,d,v=spec.split(","); out[k]=dub(c,float(ss),float(d),v); print(k,out[k])
    json.dump(out,open("dub.json","w"))
