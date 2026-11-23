# Builds a dark-wood ceiling fan template (seen from just above, very close to the lens), like the trend reference.
import numpy as np, math
from PIL import Image, ImageFilter, ImageDraw
N=4600; C=N/2
rng=np.random.default_rng(3)
def blade_tex(L=1950, W=720):
    y=np.arange(L)[:,None]; x=np.arange(W)[None,:]
    u=(x-W/2)/(W/2)                         # across, -1..1
    t=y/L                                    # along, 0 hub .. 1 tip
    half=0.50+0.50*np.clip(t*2.2,0,1)**0.6   # width taper (narrow root)
    tipr=np.clip((1-t)/0.06,0,1)             # rounded tip
    shape=(np.abs(u)<=half*np.sqrt(np.clip(1-(np.clip(t-0.94,0,1)/0.06)**2,0,1))).astype(np.float32)
    # walnut grain: long wavy streaks along the blade
    n=rng.standard_normal((L//6+2,W//2+2)); n=np.array(Image.fromarray(((n-n.min())/(np.ptp(n))*255).astype(np.uint8)).resize((W,L),Image.BICUBIC))/255.0
    grain=0.5+0.5*np.sin((u*26+np.sin(t*7+u*3)*1.8+n*3.0))
    base=np.array([52,30,19],np.float32); light=np.array([104,64,40],np.float32)
    mix=0.25+0.45*grain*(0.7+0.3*n)
    col=base*(1-mix[...,None])+light*mix[...,None]
    # soft lengthwise shading: darker at the trailing edge, warm sheen on the leading edge
    sh=(0.78+0.30*np.clip(-u,0,1)**1.5)[...,None]
    col=col*sh + np.array([60,38,22])*np.exp(-((u+0.75)/0.18)**2)[...,None]*0.35
    a=shape*255
    rgba=np.dstack([np.clip(col,0,255),a]).astype(np.uint8)
    return Image.fromarray(rgba,'RGBA')
B=blade_tex()
tpl=Image.new('RGBA',(N,N),(0,0,0,0))
for k in range(3):
    ang=90+120*k                              # blade 0 points right (angle 90 in our convention)
    # blade texture points down (+y) from its top edge; rotate so it points along ang
    im=B.rotate(-(ang), resample=Image.BICUBIC, expand=True, center=(B.width/2,0))
    # paste so the blade root sits at the hub: compute where the root point lands after rotation
    # simpler: build a full canvas per blade
    can=Image.new('RGBA',(N,N),(0,0,0,0)); can.paste(B,(int(C-B.width/2),int(C+150)),B)
    can=can.rotate(ang, resample=Image.BICUBIC, center=(C,C))   # PIL rotates counter-clockwise
    tpl.alpha_composite(can)
# metal arms (dark bronze) under the hub
d=ImageDraw.Draw(tpl)
# hub: warm cream light with gold ring
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); r=np.hypot(xx-C,yy-C)
hub=np.zeros((N,N,4),np.float32)
ring=(r<390)&(r>=330); disc=r<330
g=np.clip((xx-C+390)/780,0,1)
gold=np.stack([196+40*(1-g),150+30*(1-g),88+20*(1-g)],-1)
hub[ring,:3]=gold[ring]; hub[ring,3]=255
cream=np.stack([243-30*(r/330),236-34*(r/330),224-40*(r/330)],-1)
hub[disc,:3]=cream[disc]; hub[disc,3]=255
rim=(r<400)&(r>=390); hub[rim,:3]=[120,84,48]; hub[rim,3]=255
H=Image.fromarray(np.clip(hub,0,255).astype(np.uint8),'RGBA')
tpl.alpha_composite(H)
tpl.save('woodfan_tpl_sharp.png')
tpl.filter(ImageFilter.GaussianBlur(16)).save('woodfan_tpl.png')
v=Image.new('RGBA',(N,N),(200,190,175,255)); v.alpha_composite(Image.open('woodfan_tpl.png')); v.convert('RGB').resize((700,700)).save('woodfan_view.jpg')
