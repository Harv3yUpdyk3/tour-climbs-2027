import json,numpy as np
b=json.load(open('baked.json'))
M=[('GRAND COLOMBIER','GRAND COLOMBIER','Grand Colombier',9,'2027-07-11',7.1),('COLOMBIERE','COLOMBIERE','Col de la Colombière',11,'2027-07-14',7.0),('PRE','COL DU PRE','Col du Pré',11,'2027-07-14',7.8),('BISANNE','BISANNE','Montée de Bisanne',11,'2027-07-14',8.3),('LUSETTE','LUSETTE','Col de la Lusette',14,'2027-07-17',7.3),('SOULOR','SOULOR','Col du Soulor',18,'2027-07-22',7.3),('TOURMALET','TOURMALET','Col du Tourmalet',18,'2027-07-22',7.4),('PORTET','COL DU PORTET','Col du Portet',18,'2027-07-22',8.7),('BURDINCURUTCHETA','BURDINCURUTCHETA','Col de Burdincurutcheta',19,'2027-07-23',9.3),('SOUDET','SOUDET','Col de Soudet',19,'2027-07-23',7.2)]
VW={'GRAND COLOMBIER':('colombier','LAC DU BOURGET'),'COLOMBIERE':('colombiere','CHALET ON TOP'),'PRE':('pre','LAC DE ROSELEND'),'BISANNE':('bisanne','MONT BLANC'),'LUSETTE':('lusette','THE CEVENNES'),'SOULOR':('soulor','PIC DE GABIZOS'),'TOURMALET':('tourmalet','THE GIANT'),'PORTET':('portet','THE HAIRPINS'),'BURDINCURUTCHETA':('burdin','BASQUE COUNTRY'),'SOUDET':('soudet',"PIC D'ANIE")}
import base64
o=[]
for k,s,l,st,dt,p in M:
    km,alt,x,e=b[k];x=np.array(x);e=np.array(e)
    ends=list(range(1,int(km)+1))
    if km-ends[-1]>=.3:ends.append(km)
    else:ends[-1]=km
    g=[];a=0
    for z in ends:g.append(round(float(np.interp(z,x,e)-np.interp(a,x,e))/(z-a)/10,1));a=z
    c=(np.arange(64)+.5)/64*km;h=np.interp(c,x,e);h=np.maximum.accumulate(h)
    h=1+np.round((h-e[0])/(alt-e[0])*12).astype(int)
    o.append('    climb(%s, %s, %d, "%s", %s, %s, %d,\n        %s,\n        %s,\n        %s, "%s"),'%(json.dumps(s),json.dumps(l,ensure_ascii=False),st,dt,km,p,alt,json.dumps(g),json.dumps(h.tolist()),json.dumps(VW[k][1]),base64.b64encode(open('sc/out/%s.webp'%VW[k][0],'rb').read()).decode()))
t=open('template.star').read().replace('#CLIMBS#','\n'.join(o))
open('/mnt/project-files/tour-climbs/app/tour_climbs.star','w').write(t)
