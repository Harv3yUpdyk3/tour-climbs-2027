import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.compute as pc, pickle, time
from concurrent.futures import ThreadPoolExecutor
B={ # west,south,east,north
'colombier':(5.68,45.78,5.88,45.95),
'alps':(6.30,45.60,6.75,46.10),
'lusette':(3.42,43.92,3.72,44.12),
'pyr_c':(-0.40,42.75,0.45,43.12),
'pyr_w':(-1.25,42.85,-0.50,43.20)}
s=fs.S3FileSystem(anonymous=True,region='us-west-2')
d=ds.dataset('overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment/',filesystem=s,format='parquet')
print(d.schema.names,flush=True)
def go(kv):
    n,(w,so,e,no)=kv;t=time.time()
    f=(pc.field('bbox','xmin')<e)&(pc.field('bbox','xmax')>w)&(pc.field('bbox','ymin')<no)&(pc.field('bbox','ymax')>so)&(pc.field('subtype')=='road')
    r=d.to_table(filter=f,columns=['id','geometry','class','names','connectors','routes']).to_pylist()
    pickle.dump(r,open(n+'.pkl','wb'));print(n,len(r),time.time()-t,flush=True)
with ThreadPoolExecutor(3) as x:list(x.map(go,B.items()))
