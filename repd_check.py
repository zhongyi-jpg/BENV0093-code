import pandas as pd,numpy as np,sys
from pathlib import Path
# Optional independent national check from the November extract
raw=pd.read_csv(sys.argv[1],encoding='cp1252',encoding_errors='replace',low_memory=False)
d=raw.rename(columns={'Technology Type':'T','Development Status (short)':'ss','Installed Capacity (MWelec)':'P','Country':'C','X-coordinate':'X','Y-coordinate':'Y','Ref ID':'id'})
for k in ['C','ss','Region','T','County']:d[k]=d[k].str.strip()
for k in ['P','X','Y']:d[k]=pd.to_numeric(d[k].astype(str).str.replace(',','',regex=False),errors='coerce')
d=d.drop_duplicates()
assert d.id.is_unique
w=d[(d['T']=='Wind Onshore') & d.ss.isin(['Operational','Under Construction','Awaiting Construction','Application Submitted'])].sort_values('id')
v=pd.read_csv('RQ2/audit/rq1/onshore.csv')
assert np.allclose(w.P,v.P,equal_nan=True)
assert w.ss.tolist()==v.ss.tolist()
a=d[d.ss=='Operational']
for tech,c in [(['Solar Photovoltaics'],'England'),(['Small Hydro','Large Hydro'],'Scotland'),(['Wind Onshore'],'Scotland'),(['Wind Offshore'],'England')]:
 f=a[a['T'].isin(tech)]
 print(tech,c,len(f),f.P.sum(),f[f.C==c].P.sum()/f.P.sum()*100)
print('REPD cross-check passed')
