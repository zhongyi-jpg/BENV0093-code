from pathlib import Path
import pandas as pd,numpy as np, geopandas as gp,shapely as sh
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.spatial import cKDTree
o=Path(__file__).parent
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
a=pd.read_csv('rq1 output/tables/onshore.csv').dropna(subset=['X','Y'])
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
def select(w):
 ids=[]
 for r in w.sort_values(['pass500','score'],ascending=False).itertuples():
  if all(np.hypot(r.E-x,r.N-y)>=37500 for _,x,y in ids):ids.append((r.Index,r.E,r.N))
  if len(ids)==20:break
 return w.loc[[k for k,x,y in ids]].copy()
r=select(b[b.area>0])
print('count',len(b),b.pass500.sum(),len(r),r.pass500.sum(),sum(r.mw.clip(upper=500)),flush=True)
def detail(r):
 p=sh.Point(r.E,r.N)
 box=sh.box(r.E-12500,r.N-12500,r.E+12500,r.N+12500)
 j=t.nearest(p)
 ids=t.query(box,predicate='intersects')
 overlaps=sh.union_all(sh.intersection(box,t.geometries[ids])).area/1e6
 return z.SITENAME.iloc[j],p.distance(t.geometries[j])/1000,box.distance(t.geometries[t.nearest(box)])/1000,overlaps
for name,df in [('revised',r),('prior',pd.read_csv(o/'review20.csv')[['E','N','lat','lon']].merge(b,on=['E','N'],suffixes=('','_b')))]:
 df.insert(0,'id',range(1,len(df)+1))
 df[['nearest','centreKm','edgeKm','spaArea']]=[detail(h) for h in df.itertuples()]
 assert len(df)==20 and (df.loss<=df.spaArea+1e-5).all()
 print(name,(df.spaArea>0).sum(),(df.loss>0).sum(),df.loss.sum(),flush=True)
 print(df[['id','lat','lon','area','loss','centreKm','edgeKm','nearest']].round(2).head(7).to_string(index=False))
 df.to_csv(o/(name+'.csv'),index=False)
z[['SITECODE','SITENAME','geometry']].to_file(o/'fixed.gpkg',driver='GPKG')
