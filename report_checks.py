"""Report-level checks. Run after run.py. All currency is real GBP 2023."""
from pathlib import Path
import pandas as pd
import numpy as np

root=Path(__file__).resolve().parent
a=pd.read_csv(root/'RQ2/audit/index.csv')
orig=pd.read_csv(root/'RQ2/audit/revised.csv')
active=a.loc[a.area>=100]
print('centres / positive land / over threshold / also connected before SPA',
      len(a), (a.area>0).sum(),len(active),(active.conn>=100).sum())
assert (len(a),(a.area>0).sum(),len(active),(active.conn>=100).sum())==(5945,4836,36,5)
assert len(orig[orig.mw>=500])==6 and len(orig[(orig.mw>=500)&(orig.conn>=100)])==1
gb=pd.read_csv(root/'RQ2/audit/rq1/nations.csv').set_index('C')['sum'].drop('Northern Ireland')
assert round(100*gb.Scotland/gb.sum(),1)==71.4
print('GB share in Scotland (%)',100*gb.Scotland/gb.sum())
grid=pd.read_csv(root/'RQ2/audit/rq1/grid.csv')
print('Mean capacity per occupied square',grid.groupby('technology').MW.mean())
# Inspect the approximate centres in Table 3 and the national boundaries in Figure 4.
nation_groups={'Scotland':{1,12,15}, 'Wales':{18}}
print('Approximate centres in England',len(set(range(1,21))-set.union(*nation_groups.values())))
r=pd.read_csv(root/'robustness.csv')
assert set(r.ID[r.stable & r['pass_4_0']])=={1,5}
n=500*8760*.381
discount=sum(1.058**(-t) for t in range(1,36))
for p in [35,45,55]:
    x=n*p-20050000
    print('Price, NPV (£m)',p,(x*discount-794e6)/1e6)
low=(794e6/discount+20050000)/(500*8760*.33)
assert round(low,2)==50.88
print('At 33%, break-even price',low)
print('PASS: figures, fragmentation, priority and price checks')

