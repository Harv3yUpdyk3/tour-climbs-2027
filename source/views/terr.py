"""Ray-cast real terrain (Terrain Tiles, terrarium) as seen from a real viewpoint."""
import time, numpy as np, io, os, math, urllib.request
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
C='/tmp/w/tiles'; os.makedirs(C,exist_ok=True); mem={}
def tile(z,x,y):
    k=(z,x,y)
    if k in mem: return mem[k]
    p=f'{C}/{z}_{x}_{y}.png'
    if not os.path.exists(p):
        for i in range(6):
            try: d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=20).read(); break
            except Exception:
                if i==5: raise
                time.sleep(.5+i)
        q=f'{p}.{os.getpid()}'; open(q,'wb').write(d); os.replace(q,p)
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    mem[k]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
    return mem[k]
def elev(lat,lon,z):
    n=2**z*256
    px=(lon+180)/360*n-.5; s=np.radians(lat)
    py=(1-np.log(np.tan(s)+1/np.cos(s))/np.pi)/2*n-.5
    x0=np.floor(px).astype(int); y0=np.floor(py).astype(int); fx=px-x0; fy=py-y0
    need={(int(a)//256,int(b)//256) for dx in(0,1) for dy in(0,1) for a,b in np.unique(np.stack([(x0+dx).ravel()//256*256,(y0+dy).ravel()//256*256],1),axis=0)}
    with ThreadPoolExecutor(16) as e: list(e.map(lambda t:tile(z,*t),need))
    def g(X,Y):
        out=np.zeros(X.shape); tx,ty=X//256,Y//256
        for a,b in need:
            m=(tx==a)&(ty==b)
            if m.any(): out[m]=mem[(z,a,b)][Y[m]%256,X[m]%256]
        return out
    return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
def view(lat,lon,az,fov,W=64,H=32,ss=4,eye=3,pitch=0,vex=1.0,z=12,near=60,far=60000,n=900,ground=None):
    """returns dict of arrays H*ss x W*ss: dist, elev, normal(e,n,u); nan where sky"""
    w,h=W*ss,H*ss; f=(w/2)/math.tan(math.radians(fov/2))
    r=np.geomspace(near,far,n)
    a=np.radians(az)+np.arctan((np.arange(w)+.5-w/2)/f)
    R,A=np.meshgrid(r,a)   # w x n
    ml=111320.; la=lat+R*np.cos(A)/ml; lo=lon+R*np.sin(A)/(ml*math.cos(math.radians(lat)))
    E=elev(la,lo,z); d=30.
    ex=(elev(la,lo+d/(ml*math.cos(math.radians(lat))),z)-elev(la,lo-d/(ml*math.cos(math.radians(lat))),z))/(2*d)
    ny=(elev(la+d/ml,lo,z)-elev(la-d/ml,lo,z))/(2*d)
    e0=ground if ground is not None else float(elev(np.array([lat]),np.array([lon]),z)[0]); e0+=eye
    drop=R**2*(1-.13)/(2*6371000)
    persp=R*np.cos(A-math.radians(az))
    yy=h/2-f*(vex*(E-e0-drop)/persp-math.tan(math.radians(pitch)))
    out={k:np.full((h,w),np.nan) for k in('dist','elev','nx','ny','az')}
    for i in range(w):
        top=h
        for j in range(n):
            y=yy[i,j]
            if y<top:
                t=max(0,int(math.ceil(y-.5)))
                if t<top:
                    out['dist'][t:top,i]=R[i,j];out['elev'][t:top,i]=E[i,j];out['nx'][t:top,i]=-ex[i,j];out['ny'][t:top,i]=-ny[i,j]
                    top=t
                if top==0:break
    return out
def light(v,saz,salt,vex=1):
    n=np.sqrt(v['nx']**2+v['ny']**2+1); s,c=math.radians(saz),math.radians(salt)
    return np.clip((v['nx']*math.sin(s)*math.cos(c)+v['ny']*math.cos(s)*math.cos(c)+math.sin(c))/n,0,1)
