"""Shared drawing helpers for the later scenes."""
from lib import *
YY,XX=np.mgrid[0:H,0:W]; N=48
SKY={'day':([(0,'2060c4'),(1,'2c74d0')],[(0,'a4d0f4'),(1,'b4dcf8')]),
'sunset':([(0,'2c62b8'),(.5,'36408c'),(1,'161640')],[(0,'c4d8ec'),(.45,'ffb070'),(.8,'e85c50'),(1,'703458')]),
'sunrise':([(0,'161a44'),(.45,'4860a4'),(1,'2e72cc')],[(0,'74405c'),(.4,'ffa070'),(1,'b8daf4')]),
'dusk':([(0,'32408c'),(.5,'14183c'),(1,'050818')],[(0,'f08058'),(.4,'74385c'),(1,'1a2444')])}
SUN={'day':[(0,'fff0d8'),(1,'fff6e8')],'sunset':[(0,'ffecc8'),(.5,'ffa458'),(1,'e8483c')],'sunrise':[(0,'e8504c'),(.4,'ff9a58'),(1,'fff0d8')],'dusk':[(0,'ff8850'),(.5,'5c3858'),(1,'2a3054')]}
AMB={'day':[(0,'7088b4'),(1,'7890b8')],'sunset':[(0,'6c80a8'),(1,'44386c')],'sunrise':[(0,'383c6c'),(1,'7088b4')],'dusk':[(0,'544870'),(1,'20284c')]}
def skyt(mode,t,hor): a,b=SKY[mode]; return sky(ramp(a,t),ramp(b,t),horizon=hor)
def rc(d,mode,t): return ramp(d[mode],t)/255
def clouds(im,cl,f,c='ffffff',th=.55,k=.85,ymax=16,sp=4):
    m=np.clip((np.roll(cl,-(f//sp),1)[:,:W]-th)*5,0,1)*np.clip(1.15-YY/float(ymax),0,1); return mix(im,c,m*k)
def tscene(im,v,base,saz,salt,mode,t,haze=30000,amb=.6,gain=1.35,lit=None):
    L=light(v,saz,salt)[...,None]; L=L if lit is None else L*lit[...,None]
    col=C(base)*(L*rc(SUN,mode,t)*gain+rc(AMB,mode,t)*amb); col=mix(col,ramp(SKY[mode][1],t),(1-np.exp(-v['dist']/haze))*.7); return onto(im,v,np.clip(col,0,255))
def ridge(im,fn,c,y1=H,tex=None):
    for x in range(W):
        y=fn(x); y0=int(math.floor(y)); a=1-(y-y0)
        for yy in range(max(0,y0),y1):
            q=C(c)*(1 if tex is None else .72+.56*tex[yy%H,x]); im[yy,x]=im[yy,x]*(1-(a if yy==y0 else 1))+q*(a if yy==y0 else 1)
def water(im,y0,top,bot,f,gl='ffffff',k=.18,y1=H,xs=None,sp=2):
    for y in range(y0,y1):
        d=(y-y0)/max(1,H-y0); q=np.sin(XX[y]*(.9-.5*d)+y*2.3-f//sp*.35)+np.sin(XX[y]*(.43-.2*d)-y*1.7+f//sp*.22)
        r=mix(mix(top,bot,d)[None,:].repeat(W,0),gl,np.clip(q*k,0,1)); xx=slice(None) if xs is None else xs(y); im[y,xx]=r[xx]
def mirror(im,y0,k=.62,tint='08182c',f=0,st=1.8):
    for y in range(y0,H): im[y]=np.roll(im[max(0,int(y0-1-(y-y0)*st))],int(round(.7*math.sin(y*1.9+f//2*.3))),0)*k+C(tint)
def fir(im,x,b,h,c='16341f',d='24502e',w=.3):
    for y in range(int(b-h),int(b)):
        q=(y-(b-h))*w
        for i in range(int(x-q),int(x+q)+1): px(im,i,y,C(c) if (i+y)%3 else C(d))
def blob(im,x,y,r,c,d,tx,sy=1.):
    m=((XX-x)/r)**2+((YY-y)/(r*sy))**2+(tx-.5)*1.1<1; im[m]=mix(d,c,np.clip(.55-(YY-y)/(2.2*r)+(tx-.5),0,1))[m]
def starfield(im,st,f,a,ymax=99):
    for x,y,b,p in st:
        if y<ymax: add(im,x,y,'e0e8ff' if b>.25 else 'ffdcb8',a*(.25+.75*b)*(.8+.2*math.sin(p+f//3*.8)))
def bird(im,x,y,f,c='0a0a10',s=2):
    u=[-1,0,1,0][(f//4)%4]; px(im,x,y,c)
    for i in range(1,s+1): px(im,x-i,y-u*(1 if i>1 or s==1 else 0)-(1 if u>0 else 0)*0,c); px(im,x+i,y-u*(1 if i>1 or s==1 else 0),c)
def spires(L,tx):
    """L: (cx,top,width,phase,capheight) back to front; returns list of (mask,shade)"""
    S=4; Y,X=np.mgrid[0:H*S,0:W*S]/float(S); out=[]
    for cx,tp,wd,ph,kn in L:
        prof=wd*(.44+.09*np.sin(Y*1.9+ph)+.06*np.sin(Y*4.1+ph*2)+np.clip((Y-tp)/18.,0,1)*.4); prof=np.where(Y<tp+kn,prof*1.35,prof); prof=np.where((Y>=tp+kn)&(Y<tp+kn+.7),prof*.72,prof)
        d=(X-cx-.2*np.sin(Y*.9+ph))/prof; m=(np.abs(d)<1)&(Y>tp+.3*wd*d*d); out.append((down(m[...,None].astype(float))[...,0],down(np.where(m,d,0)[...,None])[...,0]))
    return out
QUAD={'deer':(["K.K....",".KB....",".BB....","..BBBBB","..BBBBB","..B...B","..B...B"]),'elk':(["K..K.....",".KKK.....","..BB.....",".BBD.....","...DBBBBW","...BBBBBB","...BBBBBB","...B.B..B","...B.B..B"]),
'moose':(["KK.KK......",".KKK..BB...","..BBBBBBBB.",".BBBBBBBBBB","BBB.BBBBBBB","BB..BBBBBBB","....BB...BB","....B....B.","....B....B."]),'bison':(["...BB...",".BBBBB..","DBBBBBBB","DDBBBBB.",".D.B..B."]),'caribou':(["K.K...","KK....",".WB...",".WBBBB","..BBBB","..B..B"])}
def beast(im,x,y,k,f,pal,walk=True,flip=False):
    r=[list(s) for s in QUAD[k]]
    if walk and (f//4)%2:
        for j in(-1,): r[j]=(['.']+r[j][:-1])
    spr(im,x,y,[''.join(s) for s in r],pal,flip)
