import json,numpy as np,prof
F={'GRAND COLOMBIER':(17.4,1501),'COLOMBIERE':(15.9,1613),'PRE':(12.6,1703),'BISANNE':(12.4,1723),'LUSETTE':(11.6,1351),'SOULOR':(11.8,1474),'TOURMALET':(19.0,2115),'PORTET':(16.0,2215),'BURDINCURUTCHETA':(8.7,1135),'SOUDET':(15.1,1540)}
PCT={c[0]:c[5] for c in prof.C}
out={}
for n,(km,alt) in F.items():
    d=json.load(open(n+'.json'));e=np.array(d['e']);q=d['q']
    if n=='TOURMALET':
        z=prof.ele(q); 
        raw=[prof.cacheT[(int((x-.5)//256),int((y-.5)//256))][int(y-.5)%256,int(x-.5)%256] for x,y in (prof.px(*p) for p in q)]
        bad=np.array(raw)<-100;print('missing samples',bad.sum(),'of',len(bad),'last at km',np.where(bad)[0].max()*.02)
        k=int(np.where(bad)[0].max())+1
        # valley town has no data: run straight from the published foot (705 m) to first good sample
        e[:k]=np.interp(np.arange(k),[0,k],[705,e[k]])
    if n=='SOUDET': 
        m=int(np.argmax(e>=1540));e=e[:m+1]
    N=min(int(km*50),len(e)-1);e=e[-N-1:]
    x=np.linspace(0,km,N+1)
    # 300 m median takes out pixels that land on the slope beside the road
    k=15;pad=np.pad(e,k//2,'edge');s=np.median(np.lib.stride_tricks.sliding_window_view(pad,k),1)
    s=s+(alt-s[-1])
    print(f"{n:17} foot {s[0]:5.0f} avg {(alt-s[0])/km/10:.1f} vs {PCT[n]} |",' '.join('%.0f'%((np.interp(min(i+1,km),x,s)-np.interp(i,x,s))/(min(1,km-i))/10) for i in range(int(np.ceil(km-.3)))))
    out[n]=(km,alt,x.tolist(),s.tolist())
json.dump(out,open('baked.json','w'))
