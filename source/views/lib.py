import numpy as np, math, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0,'/home/user/work/sc')
from terr import light
from tv import V
W,H=64,32
def hx(s): return np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
def C(s): return hx(s) if isinstance(s,str) else np.asarray(s,float)
def mix(a,b,t):
    t=np.clip(t,0,1); t=t[...,None] if isinstance(t,np.ndarray) and t.ndim else t
    return C(a)*(1-t)+C(b)*t
def ramp(stops,t):
    """stops [(t,color)...]"""
    if t<=stops[0][0]: return C(stops[0][1])
    for (a,c),(b,d) in zip(stops,stops[1:]):
        if t<=b: return mix(c,d,(t-a)/(b-a))
    return C(stops[-1][1])
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def sky(top,bot,h=H,w=W,horizon=None):
    horizon=horizon or h
    y=np.clip(np.arange(h)/horizon,0,1)[:,None]
    return np.repeat((C(top)*(1-y)+C(bot)*y)[:,None,:],w,1)
def down(a,s=4):
    h,w=a.shape[:2]; return a.reshape(h//s,s,w//s,s,-1).mean((1,3))
def px(im,x,y,c,a=1.):
    x,y=int(round(x)),int(round(y))
    if 0<=x<W and 0<=y<H: im[y,x]=im[y,x]*(1-a)+C(c)*a
def add(im,x,y,c,a=1.):
    x,y=int(round(x)),int(round(y))
    if 0<=x<W and 0<=y<H: im[y,x]=np.minimum(255,im[y,x]+C(c)*a)
def spr(im,x,y,rows,pal,flip=False,a=1.):
    for j,r in enumerate(rows):
        if flip: r=r[::-1]
        for i,c in enumerate(r):
            if c in pal: px(im,x+i,y+j,pal[c],a)
def poly(pts,s=8):
    """anti-aliased coverage mask from 64x32 coordinates"""
    m=Image.new('L',(W*s,H*s)); ImageDraw.Draw(m).polygon([(x*s,y*s) for x,y in pts],fill=255)
    return down(np.asarray(m,float)[...,None]/255,s)[...,0]
def comp(im,m,c): return im*(1-m[...,None])+C(c)*m[...,None]
def noise(w,h,sc,seed,wrap=True):
    r=np.random.default_rng(seed); out=np.zeros((h,w)); amp=1;tot=0
    for o in range(4):
        gw,gh=max(2,int(w/sc*2**o)),max(2,int(h/sc*2**o))
        g=r.random((gh+1,gw)); X=np.arange(w)/w*gw; Y=np.arange(h)/h*gh
        x0=X.astype(int);y0=Y.astype(int);fx=smooth(X-x0);fy=smooth(Y-y0)[:,None]
        a=g[y0][:,x0%gw]*(1-fx)+g[y0][:,(x0+1)%gw]*fx; b=g[y0+1][:,x0%gw]*(1-fx)+g[y0+1][:,(x0+1)%gw]*fx
        out+=amp*(a*(1-fy)+b*fy);tot+=amp;amp/=2
    return out/tot
def terrain(k):
    v=dict(np.load(f'/tmp/w/{k}.npz')); v['mask']=~np.isnan(v['dist'])
    for q in('dist','elev','nx','ny'): v[q]=np.nan_to_num(v[q])
    v['slope']=np.hypot(v['nx'],v['ny']); return v
def onto(skyim,v,col):
    """blend supersampled terrain colours over a 1x sky"""
    a=down(v['mask'][...,None].astype(float)); return skyim*(1-a)+down(col*v['mask'][...,None])
def project(k,lat,lon,elev):
    p=V[k]; ml=111320.; e=(lon-p['lon'])*ml*math.cos(math.radians(p['lat'])); n=(lat-p['lat'])*ml
    az=math.atan2(e,n)-math.radians(p['az']); r=math.hypot(e,n); f=32/math.tan(math.radians(p['fov']/2))
    from terr import elev as E
    e0=float(E(np.array([p['lat']]),np.array([p['lon']]),p['z'])[0])+p.get('eye',3)
    return 32+f*math.tan(az),16-f*((elev-e0-r*r*.87/12742000)/(r*math.cos(az))-math.tan(math.radians(p['pitch'])))
def stars(n,seed,ymax=20):
    r=random.Random(seed); return [(r.randrange(W),r.randrange(ymax),r.random(),r.random()*6.28) for _ in range(n)]
def save(name,frames,ms=100):
    from PIL import Image
    frames=[np.round(np.clip(f,0,255)/6)*6 for f in frames]
    for i,f in enumerate(frames): f[0,0,2]=min(f[0,0,2],252)+i%2   # keeps WebP from merging identical frames
    fr=[Image.fromarray(np.clip(f+.5,0,255).astype('uint8')) for f in frames]
    p=f'/home/user/work/sc/out/{name}.webp'; fr[0].save(p,save_all=True,append_images=fr[1:],duration=ms,loop=0,lossless=True,quality=100,method=6,minimize_size=True)
    import os
    n=len(fr); idx=[0]+[int(n*q) for q in(.2,.3,.42,.5,.6,.7,.8,.9)]
    sh=Image.new('RGB',(3*W*8+16,3*H*8+16),(70,70,70))
    for i,j in enumerate(idx): sh.paste(fr[min(j,n-1)].resize((W*8,H*8),0),(i%3*(W*8+8),i//3*(H*8+8)))
    sh.save(f'/home/user/work/sc/out/{name}.png'); print(name,n,os.path.getsize(p))
