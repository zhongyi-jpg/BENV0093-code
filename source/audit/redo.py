from pathlib import Path
import pandas as pd, numpy as np, shapely as sh, json, rasterio as rio
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter
from pyproj import Transformer
from shapely.geometry import shape
out=Path(__file__).parent
p=Transformer.from_crs(4326,27700,always_xy=True)
coast=sh.transform(shape(json.load(open('ukbase.json'))),p.transform,interleaved=False).buffer(0)
lines=json.load(open('uk_transmission_lines.geojson',encoding='utf8'))['features']
a=pd.read_csv('rq1 output/tables/onshore.csv').dropna(subset=['X','Y'])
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
exec((out/'rank.py').read_text('utf8'))

