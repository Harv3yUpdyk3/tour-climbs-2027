import pickle,math,networkx as nx,numpy as np,shapely,requests,os,io,json
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
Z=14
C=[ # name,region,start(lat,lon),summit,km,pct,vias
('GRAND COLOMBIER','colombier',(45.84866,5.78313),(45.90346,5.76166),17.4,7.1,1501),
('COLOMBIERE','alps',(46.0600,6.5790),(45.99223,6.47569),15.9,7.0,1613),
('PRE','alps',(45.7190,6.5730),(45.6903,6.59797),12.6,7.8,1703),
('BISANNE','alps',(45.7245,6.5300),None,12.4,8.3,None),
('LUSETTE','lusette',(43.9900,3.6050),(44.06795,3.592),11.6,7.3,1351),
('SOULOR','pyr_c',(43.0900,-0.2540),(42.96062,-0.26113),11.8,7.3,1474),
('TOURMALET','pyr_c',(42.8720,-0.0030),(42.90839,0.1453),19.0,7.4,2115),
('PORTET','pyr_c',(42.8170,0.3230),(42.83311,0.2365),16.0,8.7,2215),
('BURDINCURUTCHETA','pyr_w',(43.1250,-1.1400),None,8.7,9.3,1135),
('SOUDET','pyr_w',(43.0640,-0.8750),None,15.1,7.2,1540)]
def hav(a,b):
    la=math.radians((a[1]+b[1])/2);return math.hypot((a[0]-b[0])*math.cos(la),a[1]-b[1])*111195
W={'motorway':9,'trunk':1,'primary':1,'secondary':1,'tertiary':1.05,'unclassified':1.3,'residential':1.5,'living_street':2}
cacheT={}
def tile(x,y):
    p=f'tiles/{Z}_{x}_{y}.png'
    if not os.path.exists(p):
        for k in range(6):
            try:
                r=requests.get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',timeout=20);r.raise_for_status();break
            except requests.RequestException:
                if k==5:raise
        open(p,'wb').write(r.content)
    a=np.asarray(Image.open(p).convert('RGB')).astype(float);return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def px(lon,lat):
    n=256*2**Z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def ele(pts):
    q=[px(*p) for p in pts];need={(int((x+dx)//256),int((y+dy)//256)) for x,y in q for dx in(-1,1) for dy in(-1,1)}-set(cacheT)
    with ThreadPoolExecutor(12) as e:
        for k,t in zip(need,e.map(lambda k:tile(*k),need)):cacheT[k]=t
    def v(i,j):return cacheT[(i//256,j//256)][j%256,i%256]
    o=[]
    for x,y in q:
        x-=.5;y-=.5;i,j=int(x),int(y);f,g=x-i,y-j
        o.append(v(i,j)*(1-f)*(1-g)+v(i+1,j)*f*(1-g)+v(i,j+1)*(1-f)*g+v(i+1,j+1)*f*g)
    o=np.array(o);b=o<-100;idx=np.arange(len(o));o[b]=np.interp(idx[b],idx[~b],o[~b]);return o
G={}
def graph(n):
    if n in G:return G[n]
    g=nx.Graph();rows=pickle.load(open(n+'.pkl','rb'))
    for r in rows:
        w=W.get(r['class']);
        if not w:continue
        c=list(shapely.from_wkb(r['geometry']).coords)
        nm=(r['names'] or {}).get('primary');rt=[z.get('ref') for z in r['routes'] or []]
        k=[(round(a,6),round(b,6)) for a,b,*_ in c]
        for a,b in zip(k,k[1:]):
            if a!=b:g.add_edge(a,b,w=hav(a,b)*w,nm=nm,ref=rt)
    G[n]=g;return g
def near(g,p):return min(g,key=lambda k:hav(k,(p[1],p[0])))
def path(reg,s,t):
    g=graph(reg);return nx.shortest_path(g,near(g,s),near(g,t),'w'),g
def sample(p,step=20):
    d=[0]
    for a,b in zip(p,p[1:]):d.append(d[-1]+hav(a,b))
    x=np.arange(0,d[-1],step);return x,list(zip(np.interp(x,d,[a[0] for a in p]),np.interp(x,d,[a[1] for a in p]))),d[-1]
if __name__=='__main__':
    V={'SOUDET':(43.0010,-0.8180),'BISANNE':(45.7373,6.5055)}
    for n,reg,s,t,km,pct,alt in C:
        over=not t
        if over:t={'BISANNE':(45.7466,6.5417),'BURDINCURUTCHETA':(43.0364,-1.0346),'SOUDET':(42.9780,-0.7470)}[n]
        p,g=path(reg,s,t) if n not in V else (path(reg,s,V[n])[0]+path(reg,V[n],t)[0][1:],graph(reg));x,q,L=sample(p);e=ele(q)
        if over:
            m=int(np.argmax(e if n!='BURDINCURUTCHETA' else e[:int(np.argmax((e>1125)&(np.arange(len(e))*0.02>8)))+60]));print('  max at',[round(v,4) for v in q[m]],m*.02,'km');x,q,e=x[:m+1],q[:m+1],e[:m+1]
        json.dump({'x':list(x),'e':list(e),'q':q},open(n+'.json','w'))
        names=[]
        for a,b in zip(p,p[1:]):
            z=g[a][b];k=(z['nm'],tuple(sorted({str(i) for i in z['ref'] if i})))
            if not names or names[-1]!=k:names.append(k)
        i=max(0,len(x)-int(km*50))
        print(f"{n}: path {L/1000:.1f}km start {e[0]:.0f} top {e[-1]:.0f} (official {alt}); last {km}km from {e[i]:.0f} => {(e[-1]-e[i])/km/10:.1f}% vs {pct}")
        print('   ',[z[0] or z[1] for z in names][:30])
