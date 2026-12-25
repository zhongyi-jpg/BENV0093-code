"""Run from the extracted directory using Python 3.12. Costs are real GBP 2023."""
import pandas as pd
import numpy as np
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
base=Path('RQ2/audit')
wind=pd.read_csv(base/'rq1/onshore.csv')
stage=wind.groupby('ss').P.agg(['size','count','sum'])
stage['missing']=stage['size']-stage['count']
print(stage)
assert stage['size'].sum()==1509
grid=pd.read_csv(base/'rq1/grid.csv')
print(grid.groupby('technology').agg({'records':['sum','size','max'],'MW':['sum','max']}))
pts=wind[wind.ss=='Operational'].dropna(subset=['X','Y'])
for dx in [0,25000]:
 peak=pts.groupby([np.floor((pts.X-dx)/50000),np.floor(pts.Y/50000)]).P.sum().max()
 print('Easting shift (m), peak MW:',dx,peak)
a=pd.read_csv(base/'index.csv')
assert len(a)==5945 and (a.area>=100).sum()==36
orig=pd.read_csv(base/'revised.csv')
print('Initial shortlist MW:',orig.mw.clip(upper=500).sum())
print('Original connected patches before SPA overlay:',orig['conn'].head(6).tolist())
import analyse
b=pd.read_csv('areas.csv')
assert len(b)==20 and min(b.retained_km2)>=100
table=b.copy()
for density,loss in [(5,0),(4,0),(4.4,0),(4.9,0),(5,.1)]:
 mw=(b.retained_km2*density*(1-loss)).clip(upper=500)
 table[f'MW_density_{density}_loss_{loss}']=mw
 print(density,loss,mw.sum()/1000,(mw>=500).sum(),b.ID[mw>=500].tolist())
assert round(mw.sum()/1000,2)==9.50 and (mw>=500).sum()==7
table.to_csv('land_checks.csv',index=False)
import finance


import audit_results
