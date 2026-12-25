from pathlib import Path
p=Path('.')
o=Path(__file__).parent
import numpy as np,pandas as pd,geopandas as gp,shapely as sh
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.spatial import cKDTree
import json,zipfile
g=gp.read_file(next(p.glob('EF_onshore*.gpkg')))
print(g.crs,len(g),g.columns,g.total_bounds,flush=True)
g.columns=[k.lower() for k in g.columns]
print(g.groupby('gridcode').type.first(),g.geometry.is_valid.sum(),flush=True)
print('different formats',len(pd.read_csv(next(p.glob('EF_onshore*.csv')))),len(json.load(open(next(p.glob('EF_onshore*.geojson')),encoding='utf-8-sig'))['features']),len(json.load(open(next(p.glob('EF_onshore*.txt')),encoding='utf-8-sig'))['layers'][0]['featureSet']['features']),len(gp.read_file(next(p.glob('EF_onshore*.zip')),read_geometry=False)),flush=True)
a=pd.read_excel(next(p.glob('uk-national*.xlsx')),sheet_name='SPA site details',header=3)
f=pd.read_excel(next(p.glob('uk-national*.xlsx')),sheet_name='SPA interest features',header=3)
print(a.columns,len(a),len(f),flush=True)
a=a.dropna(subset=['X_coord','Y_coord','SITE_CODE']).reset_index(drop=True)
print(len(a),a.iloc[:,2].value_counts(),flush=True)
q=pd.read_csv(o/'windows.csv')
q=q[q.land].copy()
ds,ii=cKDTree(a[['X_coord','Y_coord']]).query(q[['E','N']])
q['spa_km']=ds/1000
q['SPA']=a.SITE_NAME.values[ii]
q['code']=a.SITE_CODE.values[ii]
q['birds']=q.code.map(f.groupby('SITE_CODE').Common_name.apply(lambda x:', '.join(sorted(set(x.dropna().astype(str))))))
def counts(h):
 m=rasterize(zip(g.geometry,g.gridcode.astype('int32')),out_shape=(1230000//h,660000//h),transform=from_origin(0,1230000,h,h),dtype='uint8')
 i,j=(1230000-q.N-7500)//h,(q.E-7500)//h
 l=15000//h
 return np.array([np.bincount(m[y:y+l,x:x+l].ravel(),minlength=6) for y,x in zip(i,j)])*(h/1000)**2
cols=['gap','physical','policy','high','medium','opp']
q[cols]=counts(500)
print('validation',abs(q[cols].values-counts(250)).max(),flush=True)
assert (q[cols].sum(axis=1)==225).all()
q.to_csv(o/'eco.csv',index=False)
def attach(n):
 r=pd.read_csv(o/(n+'.csv'))[['E','N','score']].merge(q,on=['E','N'])
 r.insert(0,'position',np.arange(1,len(r)+1))
 r.to_csv(o/(n+'_check.csv'),index=False)
 return r
r=attach('base')
for n in ['wind','relax','hybrid','terrain','power132','existing','base_rank']:attach(n)
print(r[['position','opp','high','medium','gap','spa_km','SPA']].round(1).to_string(index=False))
print('old',r.opp.describe())
print(q[q.north].nlargest(4,'opp')[['opp','lat','lon']])
