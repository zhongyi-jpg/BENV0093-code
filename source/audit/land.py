from pathlib import Path
p=Path('.')
o=Path(__file__).parent
import numpy as np,pandas as pd,geopandas as gp,shapely as sh
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.spatial import cKDTree
from scipy.ndimage import label
from pyproj import Transformer
from shapely.geometry import shape
import json
g=gp.read_file(next(p.glob('EF_onshore*.gpkg')))
g.columns=[k.lower() for k in g.columns]
m=rasterize(zip(g.geometry,g.gridcode.astype('int32')),out_shape=(1230,660),transform=from_origin(0,1230000,1000,1000),dtype='uint8')
print('area check',g.geometry.area.groupby(g.gridcode).sum()/1e6,np.bincount(m.ravel()),flush=True)
a=pd.read_csv('rq1 output/tables/onshore.csv').dropna(subset=['X','Y'])
ii,jj=np.where(m==5)
dis=cKDTree(a[['X','Y']]).query(np.c_[jj*1000+500,1229500-ii*1000])[0]
q=pd.read_csv(o/'eco.csv')
coast=sh.transform(shape(json.load(open('ukbase.json'))),Transformer.from_crs(4326,27700,always_xy=True).transform,interleaved=False).buffer(0)
sh.prepare(coast)
def run(k,buffer):
 h=k*500
 ok=sh.contains(coast,sh.box(q.E-h,q.N-h,q.E+h,q.N+h))
 b=q[ok&(q.relief>0)&(q.wide<=30)].copy()
 z=m.copy()
 z[ii[dis<=buffer],jj[dis<=buffer]]=6
 def f(x,y):
  l,n=label(z[y:y+k,x:x+k]==5)
  return max(np.bincount(l.ravel())[1:],default=0)
 b['conn']=[f(x,y) for x,y in zip((b.E-h)//1000,(1230000-b.N-h)//1000)]
 P=b[['wind','wide','relief']].rank(pct=True)
 b['s']=.5*P.wind+.3*(1-P.wide)+.2*(1-P.relief)
 b=b.sort_values('s',ascending=False,kind='stable')
 if buffer==2000:b.to_csv(o/('land%d.csv'%k),index=False)
 for den in [3,5,7]:
  c=b[b.conn>=500/den]
  ids=[]
  for r in c.itertuples():
   if all(np.hypot(r.E-u,r.N-v)>=max(k*1500,30000) for _,u,v in ids):ids.append((r.Index,r.E,r.N))
  sub=b.loc[[v[0] for v in ids]][:20]
  print(k,buffer,den,len(b),len(c),len(ids),sub.north.sum(),flush=True)
  if den==5 and buffer==2000:sub.to_csv(o/('selected%d.csv'%k),index=False)
for k in [15,25,35]:run(k,2000)
for b in [0,5000]:run(25,b)

