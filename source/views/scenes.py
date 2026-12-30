"""One iconic view for each climb. Terrain, roads and peaks are real; statue, chalet and animals are drawn."""
import json,sys
from kit import *
def road(k,w=2.6):
    P=json.load(open(f'/tmp/w/{k}.road.json'));S=4;m=Image.new('L',(W*S,H*S));d=ImageDraw.Draw(m);seg=[];cur=[]
    for a,b in zip(P,P[1:]):
        if a[2] and b[2] and abs(a[1]-b[1])<3: d.line((a[0]*S,a[1]*S,b[0]*S,b[1]*S),fill=255,width=int(round(np.clip(w*1500/a[3],2,4)))); cur.append(a[:2])
        elif cur: seg.append(cur);cur=[]
    if cur: seg.append(cur)
    return down(np.asarray(m,float)[...,None]/255)[...,0],max(seg,key=len) if seg else []
JER=['ffe000','ff3030','ffffff','30a0ff','ff60c0','40e060','ff9020']
def riders(im,path,f,n=7,gap=1.7,speed=.3,start=6):
    a=np.array(path);s=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))];h=start+f*speed
    for i in range(n)[::-1]:
        q=h-i*gap-(1.2 if i else 0)
        if 0<=q<=s[-1]: px(im,np.interp(q,s,a[:,0])-.5,np.interp(q,s,a[:,1])-1,JER[i])
def base(k,tree=1700,grass='5f9a3c',wood='2c5a2c',rock='a39a90',steep=(.75,1.15),snow=None,seed=1,gv=.35):
    v=terrain(k);tx=np.kron(noise(W*2,H*2,5,seed),np.ones((2,2)))
    r=np.clip((v['slope']-steep[0])/(steep[1]-steep[0]),0,1);wd=np.clip((tree-v['elev'])/150,0,1)*np.clip((tx-.46)*7,0,1)
    c=mix(C(grass)[None,None]*(1-gv/2+gv*tx[...,None]),wood,wd);c=mix(c,C(rock)[None,None]*(.8+.4*tx[...,None]),r)
    if snow: c=mix(c,'f8faff',np.clip((v['elev']-snow+(tx-.5)*500)/300,0,1)*np.clip(1.9-v['slope'],.25,1))
    return v,c
def paint(k,v,c,saz,salt,mode,t,f,hz=30000,amb=.6,gain=1.35,rd=None,cl=None,hor=16,cy=14,rc_='d8d0c0',cth=.55,shade=True):
    s=skyt(mode,t,hor)
    if cl is not None: s=clouds(s,cl,f,ramp([(0,'ffffff'),(1,'ffffff')],t) if mode=='day' else 'ffc098',th=cth,ymax=cy,sp=3)
    lit=None
    if shade and cl is not None:
        q=np.roll(cl,-(f//2)-40,1)[:,:W]; lit=1-.38*np.kron(np.clip((q-.55)*6,0,1),np.ones((4,4)))
    im=tscene(s,v,c,saz,salt,mode,t,hz,amb,gain,lit)
    if rd is not None: im=mix(im,rc_,np.clip(rd*1.5,0,1)*.88)
    return im
RN=np.random.default_rng(7).random((H,W))
RID=["....P..","..YYY..","..Y..P.",".WP..W.","W.WPW.W",".W...W."]
RP={'Y':'ffd800','W':'ffffff','P':'e8a070'}
def colombier():
    k='colombier';v,c=base(k,tree=2500,grass='7c9a4c',wood='3c6438',steep=(.5,1));cl=noise(256,H,16,5);F=[]
    # Lac du Bourget lies at 231 m and the Rhone below it
    lake=(v['elev']<233.5)&(v['slope']<.02)&(v['dist']>7000)
    Y,X=np.mgrid[0:H*4,0:W*4]/4.
    for f in range(N):
        cc=np.where(lake[...,None],C('a8dcf8'),c);im=paint(k,v,cc,95,42,'day',.3,f,24000,.7,1.2,cl=cl,shade=False,cy=9)
        a=down((lake).astype(float)[...,None])[...,0]
        im=mix(im,'d4f0ff',a*(.75+.2*np.sin(XX*1.3+YY*2+f*.35)))
        # the hairpin bend in front
        e=24.2+.9*np.sin(np.arange(W)*.11+1)
        for x in range(W):
            for y in range(int(e[x])-1,H):
                d=y-e[x]
                if d<0: 
                    if (x*7)%5<2: im[y,x]=mix('5c7a34','86a044',(x*13%7)/7)
                elif d<1: im[y,x]=C('7c9440')
                else: im[y,x]=C('8c8890')*(.88+.2*RN[y,x])
        for x,h in((3,3),(5,2),(56,3),(58,4),(61,3)):
            for j in range(h): px(im,x,e[x]-1-j,'34502a');px(im,x+1,e[x]-j,'2a4424')
        for i,(o,j) in enumerate(((0,'ffd800'),(-10,'ff4040'),(-19,'50a8ff'))):
            x=20+o+f*.75; yb=24+(i%2)
            for q in range(7): px(im,x+q,yb+6,'5c5860',.7)
            spr(im,x,yb,RID if (f//2+i)%2 else RID[:4]+["W.PWW.W",".W...W."],{**RP,'Y':j})
        F.append(im)
    save(k,F)
def colombiere():
    k='colombiere';v,c=base(k,tree=1500,grass='5c9238',rock='c0b8ac',steep=(.55,.85),gv=.5);rd,p=road(k);cl=noise(256,H,18,8);F=[]
    end=p[-1];print(k,'road end',end,len(p))
    for f in range(N):
        im=paint(k,v,c,110,36,'day',.4,f,40000,.5,1.3,rd,cl)
        x,y=end[0],end[1]-1       # the chalet on the pass
        x,y=int(round(x))+1,int(round(y))
        im[y,x:x+6]=C('f0e6d0'); im[y-2:y,x:x+6]=C('7a4420'); im[y-3,x-1:x+7]=C('8c9cac'); im[y-4,x+1:x+5]=C('a0b0c0'); px(im,x+1,y,'e04020');px(im,x+4,y,'e04020');px(im,x+2,y-1,'f0d890')   # Bar Restaurant La Colombiere: timber, slate-blue roof, red parasols
        riders(im,p,f,speed=.28,start=9);F.append(im)
    save(k,F)
def pre():
    k='pre';v,c=base(k,tree=1900,grass='78a848',snow=3000,steep=(.7,1.1));cl=noise(256,H,16,3);F=[]
    lake=(np.abs(v['elev']-np.median(v['elev'][(v['slope']<.01)&(v['elev']>1500)&(v['elev']<1600)]))<4)&(v['slope']<.05);a=down(lake.astype(float)[...,None])[...,0];print(k,'lake px',a.sum())
    for f in range(N):
        im=paint(k,v,c,190,42,'day',.4,f,32000,.62,1.3,cl=cl,cy=9)
        wv=np.sin(XX*.9+YY*2.3-f*.3)+np.sin(XX*.4-YY*1.7+f*.22);w=mix(mix('28b8c4','1478a4',np.clip((YY-14)/16,0,1)),'d8fff8',np.clip(wv*.2-.12,0,1))
        im=im*(1-a[...,None])+w*a[...,None]
        # sailing cloud light on the water and a pair of soaring birds
        bird(im,34+f*.35,17-2*math.sin(f*.08),f,'ffffff');F.append(im)
    save(k,F)
def bisanne():
    k='bisanne';v,c=base(k,tree=1900,grass='6c9444',snow=2700,rock='8c8484',steep=(.7,1.2));cl=noise(256,H,20,9);F=[]
    for f in range(N):
        t=.25+.45*f/N; im=paint(k,v,c,262,16,'sunset',t,f,60000,.62,1.5,cl=cl,cy=8,cth=.6,shade=False)
        # cow pasture on the summit in front
        for x in range(W):
            y0=28+1.2*math.sin(x*.09+2)
            for y in range(int(y0),H): im[y,x]=C('24401e')*(.8+.45*RN[y,x])
        for x,i in((9,0),(17,3),(50,1)):
            h=(f//8+i)%3==0
            spr(im,x,23 if x!=17 else 24,["....." if h else "B...." ,"BBWBB","B.WBB" if h else ".BWBB",".B..B"],{'B':'c8703c','W':'f0dcc0'},flip=x==50)
        F.append(im)
    save(k,F)
def lusette():
    k='lusette';v,c=base(k,tree=2500,grass='5c7c44',wood='2c4c34',steep=(.9,1.4));cl=noise(256,H,22,4);F=[]
    q=np.log(np.clip(v['dist'],900,60000)/900)/math.log(60000/900); L=light(v,215,14); R=np.array([hx(z) for z in('18342c','2c5250','4a6c84','8088ac','c89ca4','f4b890')])
    p=q*5;a=np.clip(p.astype(int),0,4);col=R[a]*(1-(p-a))[...,None]+R[a+1]*(p-a)[...,None]; col=col*(.55+.95*L[...,None]**.8)
    for f in range(N):
        t=.35+.3*f/N; im=onto(clouds(skyt('sunset',t,15),cl,f,'ffc098',th=.58,ymax=12,sp=3),v,np.clip(col*mix('ffffff','ffc8b0',f/N)/255,0,255))
        # chestnut and beech branches frame the view from the forest road
        for x,b,h in((2,33,17),(6,33,12),(58,33,13),(62,33,19)): fir(im,x,b,h,'101c18','1a2c22',.24)
        for y in range(29,H): im[y]=mix(im[y],C('6a6468') if 10<0 else C('5a545c'),.95)
        im[28]=mix(im[28],'2a3c24',.9)
        for i,j in enumerate(('ffd800','ff4040')):
            x=8+f*.8-i*10; spr(im,x,24,RID if (f//2+i)%2 else RID[:4]+["W.PWW.W",".W...W."],{**RP,'Y':j})
        F.append(im)
    save(k,F)
def soulor():
    k='soulor';v,c=base(k,tree=1250,grass='74ac44',rock='aaa29a',steep=(.75,1.1),gv=.45);rd,p=road(k);cl=noise(256,H,16,12);F=[];print(k,len(p),p[0],p[-1])
    for f in range(N):
        im=paint(k,v,c,95,42,'day',.4,f,30000,.62,1.3,rd,cl,cy=11)
        riders(im,p,f,speed=.25,start=8)
        for x,y,w,i in((8,26,'e8e0d4',0),(17,28,'b08050',2),(48,27,'6a4028',1)):   # horses and cows graze at the pass
            h=(f//9+i)%3!=0
            spr(im,x,y,["......","BBBBB.","BBBBBB" if h else "BBBBB.","B...BB" if h else "B..B.."] if h else ["....BB","BBBBB.","BBBBB.","B...B."],{'B':w},flip=i==1)
        F.append(im)
    save(k,F)
GEANT=["......SS....",
"......SS....",
".....SSS....",
"...SSSSSSS..",
"..SSSS...S..",
"..SSS....SS.",
"...SSS...D..",
"....SSS..DD.",
".DDD.SS.DDDD",
"D...DSSD...D",
"D...DSDD...D",
"D...DDDD...D",
".DDD....DDD."]
def tourmalet():
    k='tourmalet';v,c=base(k,tree=1500,grass='7c9c48',rock='9c948c',steep=(.6,1.0),snow=None);rd,p=road(k);cl=noise(256,H,18,6);F=[]
    for f in range(N):
        t=.4; im=paint(k,v,c,150,36,'day',t,f,28000,.42,1.05,rd,cl,cy=12)
        for y in range(27,H):
            for x in range(34,W):
                if x>=36-(y-27)*.8: im[y,x]=C('8c8078')*(.78+.4*RN[y,x])
        sh=C('f4f6ff')
        g=(f*1.2)%34-6
        X0,Y0=43,11
        for y in range(24,27): im[y,X0+1:X0+11]=C('6c6460')*(1.1-.12*(y-24))
        for j,r in enumerate(GEANT):
            for i,q in enumerate(r):
                if q!='.':
                    b=.78+.22*(i/11)+(.35 if abs(i+j-g)<1.5 else 0); px(im,X0+i,Y0+j,np.minimum(255,(C(sh) if q=='S' else C('b0b8c4'))*b))
        F.append(im)
    save(k,F)
def portet():
    k='portet';v,c=base(k,tree=1750,grass='6c9640',rock='a8a096',steep=(.75,1.05),gv=.5);rd,p=road(k,2.6);cl=noise(256,H,16,15);F=[];print(k,len(p),p[0],p[-1])
    for f in range(N):
        im=paint(k,v,c,60,38,'day',.4,f,40000,.5,1.25,rd,cl,cy=8,rc_='f4ecdc')
        riders(im,p,f,speed=.95,start=30);F.append(im)
    save(k,F)
def burdin():
    k='burdin';v,c=base(k,tree=850,grass='58b03c',wood='245a2a',rock='90a070',steep=(.9,1.4),gv=.45);rd,p=road(k);cl=noise(256,H,16,18);F=[];print(k,len(p))
    for f in range(N):
        im=paint(k,v,c,100,44,'day',.4,f,18000,.64,1.25,rd,cl,cy=9,rc_='f0e8d8')
        riders(im,p,f,speed=.42,start=8)
        for x,y,i in((46,24,0),(51,26,1),(56,24,2),(49,29,3),(58,28,4)):   # black-faced Basque sheep
            q=(f//10+i)%4==0; spr(im,x+(f//16 if i%2 else 0),y,["WWW.","WWWK","K.K."] if not q else ["WWW.","WWW.","K.KK"],{'W':'f4f0e4','K':'181410'})
        F.append(im)
    save(k,F)
def soudet():
    k='soudet';v,c=base(k,tree=1500,grass='7c9c50',wood='24502e',rock='d8d4cc',steep=(.28,.62),gv=.4);rd,p=road(k);cl=noise(256,H,18,21);cl2=noise(256,H,9,22);F=[];print(k,len(p))
    # pale limestone pavement above the trees
    tx=np.kron(noise(W*2,H*2,3,40),np.ones((2,2))); c=mix(c,'dcd8d0',np.clip((tx-.5)*8,0,1)*np.clip((v['elev']-1550)/200,0,1)*.85)
    for f in range(N):
        im=paint(k,v,c,70,34,'day',.4,f,45000,.6,1.35,rd,cl,cy=9)
        for y in range(27,H):
            for x in range(W):
                e=27.6+.6*math.sin(x*.15); im[y,x]=mix('8a9a5c','e0dcd4',float(RN[y,x]>.6)) if y<e+1 else C('807c84')*(.88+.2*RN[y,x])
        for i,j in enumerate(('ffd800','ffffff','ff4040')):
            x=26+f*.7-i*10; spr(im,x,24,RID if (f//2+i)%2 else RID[:4]+["W.PWW.W",".W...W."],{**RP,'Y':j})
        bird(im,24-f*.25,14+1.5*math.sin(f*.12),f//2,'2a1c14',2)   # griffon vulture
        F.append(im)
    save(k,F)
ALL=dict(colombier=colombier,colombiere=colombiere,pre=pre,bisanne=bisanne,lusette=lusette,soulor=soulor,tourmalet=tourmalet,portet=portet,burdin=burdin,soudet=soudet)
def go(k): ALL[k]()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    ks=sys.argv[1:] or list(ALL)
    with ProcessPoolExecutor(5) as x: list(x.map(go,ks))
    S=8;Z=Image.new('RGB',(3*(64*S+8),(len(ks)+2)//3*(32*S+8)),(70,70,70))
    for i,k in enumerate(ks):
        im=Image.open(f'out/{k}.webp');im.seek(24);Z.paste(im.convert('RGB').resize((64*S,32*S),0),(i%3*(64*S+8),i//3*(32*S+8)))
    Z.save('out/_all.png')
