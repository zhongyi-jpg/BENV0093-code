import numpy as np, pandas as pd
from analyse import select, a, d
from finance import pv, E, I, O, strike, cost
from pathlib import Path
import math
assert len(a)==5945 and len(d)==4836
assert not a.duplicated(['E','N']).any()
q=a[['wind','wide','relief']].rank(pct=True)
s=.4*q.wind+.2*(1-q.wide)+.15*(1-q.relief)+.25*(a.area/100).clip(upper=1)
assert np.allclose(s,a.score)
initial=[]
for r in a[a.area>0].sort_values(['pass500','score'],ascending=False).itertuples():
 if all(math.hypot(r.E-t.E,r.N-t.N)>=37500 for t in initial): initial.append(r)
 if len(initial)==20:break
assert len(initial)==20 and sum(t.area>=100 for t in initial)==6
assert abs(sum(min(500,t.area*5) for t in initial)-6694.35919)<.001
counts=[0,0,0]
for (x,y),r in d.items():
 counts[0]+=int(r.area>=100)
 X=d.get((x+25000,y)); Y=d.get((x,y+25000)); Z=d.get((x+25000,y+25000))
 for t in (X,Y):
  if t and r.area+t.area>=100: counts[1]+=1
 if X and Y and Z and r.area+X.area+Y.area+Z.area>=100: counts[2]+=1
assert counts==[36,522,769], counts
areas=pd.read_csv('areas.csv')
base={(t.E-(t.width_km-25)*500,t.N-(t.height_km-25)*500,(t.width_km-25)*1000,(t.height_km-25)*1000):t.ID for t in areas.itertuples()}
rows=[];stable=set(base)
for wind,grid,n0,n1,n2 in [(.4,.2,19,20,20),(.5,.1,17,18,9),(.3,.3,17,18,14)]:
 m,h,L=select(w=(wind,grid,.15))
 keys={r[2:6] for r in L}
 assert (m,h,len(L),len(keys & set(base)))==(1327,n0,n1,n2)
 stable &= keys
 for k,neg,x,y,u,v,A in L:
  rows.append([wind,grid,h,len(L),base.get((x,y,u,v)),x+u/2,y+v/2,25+u/1000,25+v/1000,A,-neg])
pd.DataFrame(rows,columns='wind_weight grid_weight first_count final_count baseline_ID E N width_km height_km km2 score'.split()).to_csv('weight_runs.csv',index=False)
ids=sorted(base[key] for key in stable)
assert ids==[1,2,3,5,12,15,17]
areas['stable']=areas.ID.isin(ids)
for density,loss,expected,gw in [(5,0,20,10),(5,.1,7,9.50),(4,0,3,8.68),(4.4,0,7,9.36),(4.9,0,12,9.96)]:
 cap=(areas.retained_km2*(1-loss)*density).clip(upper=500)
 assert (cap>=500).sum()==expected and round(cap.sum()/1000,2)==gw
 areas[f'pass_{density}_{loss}']=cap>=500
areas['single_patch_pre_SPA']=[d[t.E,t.N].conn if t.width_km==t.height_km==25 else None for t in areas.itertuples()]
areas.to_csv('robustness.csv',index=False)
assert areas.loc[areas.stable & areas['pass_4_0'],'ID'].tolist()==[1,5]
for t in pd.read_csv('returns.csv').itertuples():
 cf=t.MWh_year*t.GBP_per_MWh-t.OPEX_GBP_year
 assert abs(sum(cf/1.058**y for y in range(1,36))-t.CAPEX_GBP-t.NPV_GBP)<.001
gap=I-(35*E-O)*pv(35)
assert abs(gap-(strike-35)*E*pv(20))<.001
pd.DataFrame([[35,strike,strike-35,(strike-35)*E,(strike-35)*E*20,cost, cost*.381/45]],columns='market_GBP_MWh strike_GBP_MWh topup_GBP_MWh one_GBP_year twenty_GBP_year LCOE break_even_CF'.split()).to_csv('support.csv',index=False)
print('PASS',counts,ids,strike)
