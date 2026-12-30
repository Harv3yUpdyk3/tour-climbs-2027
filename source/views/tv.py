"""Real viewpoints for each climb, with the real road drawn on the terrain."""
import math,json,sys,os,numpy as np
from terr import view,light,elev
from concurrent.futures import ProcessPoolExecutor
def at(lat,lon,tlat,tlon,fov,z=14,pitch=0,eye=5,near=60,far=40000,off=0,road=None,vex=1.):
    az=math.degrees(math.atan2((tlon-lon)*math.cos(math.radians(lat)),tlat-lat))%360
    return dict(lat=lat,lon=lon,az=az+off,fov=fov,z=z,pitch=pitch,eye=eye,near=near,far=far,road=road,vex=vex)
V={
'colombier':at(45.8655,5.7850,45.7600,5.8500,50,13,-5,150,150,60000,0),
'colombiere':at(45.9975,6.4850,45.9922,6.4757,66,14,2,60,60,15000,0,'COLOMBIERE'),
'pre':at(45.6835,6.6150,45.7000,6.6500,58,13,-2.5,250,120,60000,-2),
'bisanne':at(45.7474,6.5069,45.8326,6.8652,24,12,2.8,60,1500,60000),
'lusette':at(44.0660,3.5930,44.0000,3.7500,34,13,0,120,900,90000),
'soulor':at(42.9760,-0.2680,42.9606,-0.2650,58,14,6,150,100,15000,6,'SOULOR'),
'tourmalet':at(42.9092,0.1440,42.9000,0.0900,60,13,-1,15,80,30000,0,'TOURMALET'),
'portet':at(42.8260,0.2850,42.8310,0.2680,36,14,-2.5,500,150,20000,-1,'PORTET'),
'burdin':at(43.0790,-1.0990,43.0650,-1.0895,40,14,-3,260,200,12000,0,'BURDINCURUTCHETA'),
'soudet':at(42.9920,-0.7700,42.9490,-0.7190,26,13,3,250,300,20000,0,'SOUDET')}
def project(p,lat,lon,h):
    ml=111320.;e=(lon-p['lon'])*ml*math.cos(math.radians(p['lat']));n=(lat-p['lat'])*ml
    r=np.hypot(e,n);a=np.arctan2(e,n)-math.radians(p['az']);f=32/math.tan(math.radians(p['fov']/2))
    e0=float(elev(np.array([p['lat']]),np.array([p['lon']]),p['z'])[0])+p['eye']
    pr=r*np.cos(a)
    return np.where(pr>1,32+f*np.tan(a),-999),16-f*(p['vex']*(h-e0-r*r*.87/12742000)/np.where(pr>1,pr,1)-math.tan(math.radians(p['pitch']))),r
def run(k):
    p=V[k];q={a:b for a,b in p.items() if a!='road'};v=view(**q)
    np.savez_compressed(f'/tmp/w/{k}.npz',**v)
    pts=[]
    if p['road']:
        d=json.load(open(f'/home/user/work/{p["road"]}.json'));Q=np.array(d['q']);h=elev(Q[:,1],Q[:,0],p['z'])
        x,y,r=project(p,Q[:,1],Q[:,0],h+2)
        for i in range(len(x)):
            a,b=int(x[i]*4),int(y[i]*4);ok=False
            if 0<=a<256 and 0<=b<128:
                D=v['dist'][max(0,b-1):b+3,a];D=D[~np.isnan(D)]
                ok=len(D)>0 and D.max()>r[i]*.96-15
            pts.append((float(x[i]),float(y[i]),bool(ok),float(r[i])))
    json.dump(pts,open(f'/tmp/w/{k}.road.json','w'))
    from PIL import Image,ImageDraw
    n=np.isnan(v['dist']);w={a:np.nan_to_num(b) for a,b in v.items()};L=light(w,p['az']+110,38)
    im=np.stack([90+150*L,100+150*L,80+130*L],-1);im=im*(np.exp(-w['dist']/25000)[...,None]*.6+.4)+np.array([120,160,210])*(1-np.exp(-w['dist']/25000)[...,None])*.6
    im[n]=(120,170,235);I=Image.fromarray(np.clip(im,0,255).astype('uint8')).resize((768,384));D=ImageDraw.Draw(I)
    for a,b in zip(pts,pts[1:]):
        if a[2] and b[2]:D.line((a[0]*12,a[1]*12,b[0]*12,b[1]*12),fill=(255,40,40),width=3)
    D.text((5,5),k,fill='yellow');I.save(f'/tmp/w/{k}.t.png');return k
if __name__=='__main__':
    from PIL import Image
    ks=sys.argv[1:] or list(V)
    with ProcessPoolExecutor(5) as x:list(x.map(run,ks))
    W=Image.new('RGB',(1540,(len(ks)+2)//3*260))
    for i,k in enumerate(ks):W.paste(Image.open(f'/tmp/w/{k}.t.png').resize((510,255)),(i%3*514,i//3*260))
    W.save('/tmp/w/t.png')
