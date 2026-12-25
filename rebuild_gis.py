from pathlib import Path
import pandas as pd, numpy as np, shapely as sh, json, rasterio as rio
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter
from pyproj import Transformer
from shapely.geometry import shape
out=Path('rebuilt');out.mkdir(exist_ok=True)
p=Transformer.from_crs(4326,27700,always_xy=True)
coast=sh.transform(shape(json.load(open('ukbase.json'))),p.transform,interleaved=False).buffer(0)
lines=json.load(open('uk_transmission_lines.geojson',encoding='utf8'))['features']
a=pd.read_csv('onshore_full.csv').dropna(subset=['X','Y'])
with rio.open('NETCDF:"wind_speed_5km.nc":wind_speed_baseline_median') as ds:
 w=ds.read().mean(0)
 x,y=np.meshgrid(np.arange(7500,655000,5000),np.arange(17500,1185000,5000))
 i,j=rio.transform.rowcol(ds.transform,x.ravel(),y.ravel())
 v=uniform_filter(np.nan_to_num(w).astype(float),3)[i,j]
 ok=uniform_filter(np.isfinite(w).astype(float),3)[i,j]>.999
x,y=x.ravel()[ok],y.ravel()[ok]
v=v[ok]
with rio.open('terrain.tif') as ds:
 z=ds.read(1)
 i,j=rio.transform.rowcol(ds.transform,x+1,y-1)
 relief=np.array([np.ptp(z[r-3:r+3,c-3:c+3]) for r,c in zip(i,j)])
pts=sh.points(x,y)
sh.prepare(coast)
land=sh.contains(coast,sh.box(x-7500,y-7500,x+7500,y+7500))
def line(values):
 ls=[shape(f['geometry']) for f in lines if set(str(f['properties'].get('voltage')).split(';'))&values]
 tree=sh.STRtree(sh.transform(np.array(ls),p.transform,interleaved=False))
 return sh.distance(pts,tree.geometries[tree.nearest(pts)])/1000
def clear(a):return cKDTree(a[['X','Y']]).query(np.c_[x,y],p=np.inf)[0]/1000
df=pd.DataFrame(dict(E=x,N=y,wind=v,km=line({'275000','400000'}),relief=relief,clear=clear(a),built=clear(a[a.ss.isin(['Operational','Under Construction'])]),land=land,sub=line({'132000'})))
df['lon'],df['lat']=Transformer.from_crs(27700,4326,always_xy=True).transform(x,y)
df['north']=df.N>=660000
df['wide']=df[['km','sub']].min(axis=1)
df.to_csv(out/'windows.csv',index=False)

from pathlib import Path
p=Path('.')
o=out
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
a=pd.read_csv('onshore_full.csv').dropna(subset=['X','Y'])
ii,jj=np.where(m==5)
dis=cKDTree(a[['X','Y']]).query(np.c_[jj*1000+500,1229500-ii*1000])[0]
q=pd.read_csv(o/'windows.csv')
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

run(25,2000)

from pathlib import Path
import pandas as pd,numpy as np, geopandas as gp,shapely as sh
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.spatial import cKDTree
o=out
z=gp.read_file(next(Path().rglob('GB-SPA*.zip')))
assert z.crs.to_epsg()==27700 and len(z)==270
bad=~z.is_valid
z.loc[bad,'geometry']=z.loc[bad].geometry.make_valid()
assert z.is_valid.all()
z=z.explode(index_parts=False).reset_index(drop=True)
z=z[z.geom_type.isin(['Polygon','MultiPolygon'])].reset_index(drop=True)
t=sh.STRtree(z.geometry.values)
g=gp.read_file(next((Path('.')).glob('EF*.gpkg')))
m=rasterize(zip(g.geometry,g.gridcode.astype('int32')),out_shape=(1230,660),transform=from_origin(0,1230000,1000,1000),dtype='uint8')
a=pd.read_csv('onshore_full.csv').dropna(subset=['X','Y'])
i,j=np.where(m==5)
x,y=j*1000+500,1229500-i*1000
ok=cKDTree(a[['X','Y']]).query(np.c_[x,y])[0]>2000
x,y=x[ok],y[ok]
cells=sh.box(x-500,y-500,x+500,y+500)
left,right=t.query(cells,predicate='intersects')
loss=np.zeros(len(x))
for l in np.unique(left):
 loss[l]=sh.union_all(sh.intersection(cells[l],t.geometries[right[left==l]])).area/1e6
print('cut',len(left),loss.sum(),flush=True)
c=cKDTree(np.c_[x,y])
b=pd.read_csv(o/'land25.csv')[['E','N','lat','lon','wide','wind','relief','conn']]
def area(r):
 ids=c.query_ball_point([r.E,r.N],12500,p=np.inf)
 return len(ids),loss[ids].sum()
b[['before','loss']]=[area(r) for r in b.itertuples()]
b['area']=b.before-b.loss
b['mw']=b.area*5
q=b[['wind','wide','relief']].rank(pct=True)
b['score']=.4*q.wind+.2*(1-q.wide)+.15*(1-q.relief)+.25*(b.area/100).clip(upper=1)
b['pass500']=b.area>=100
b.to_csv(o/'index.csv',index=False)

prev=pd.read_csv('RQ2/audit/index.csv').sort_values(['E','N'])
now=b.sort_values(['E','N'])
for col in ['wind','wide','relief']: now[col]=now[col].rank()
for col in ['E','N','wide','wind','relief','conn','area','score']:
 print(col,len(now),len(prev),abs(prev[col].to_numpy()-now[col].to_numpy()).max(),flush=True)
 assert np.allclose(prev[col],now[col],atol=1e-6)
print('GIS checks passed')
