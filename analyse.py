from pathlib import Path
import pandas as pd, numpy as np
a=pd.read_csv('RQ2/audit/index.csv')
d={(r.E,r.N):r for r in a.itertuples() if r.area>0}
def select(density=5,w=(.4,.2,.15),paired=4):
 q=a[['wind','wide','relief']].rank(pct=True)
 score=w[0]*q.wind+w[1]*(1-q.wide)+w[2]*(1-q.relief)
 sc=score.to_numpy()
 L=[]
 for (x,y),r in d.items():
  for u,v in [(0,0),(25000,0),(0,25000),(25000,25000)][:paired]:
   j=d.get((x+u,y+v))
   if not j:continue
   R=[r,j] if u+v else [r]
   if u*v:
    R+=[d.get((x+u,y)),d.get((x,y+v))]
    if None in R:continue
   A=sum(t.area for t in R)
   if A*density<500:continue
   S=sum(sc[t.Index]*t.area for t in R)/A+.25
   L.append((len(R),-S,x,y,u,v,A))
 def conflict(i,j):
  _,_,x,y,u,v,_=i
  _,_,X,Y,U,V,_=j
  return x<X+25000+U and X<x+25000+u and y<Y+25000+V and Y<y+25000+v
 keep=[]
 for r in sorted(L):
  if not any(conflict(r,t) for t in keep):keep.append(r)
 first=len(keep)
 if len(keep)<20:
  swaps=[]
  for old in keep:
   if old[0]==1:continue
   options=[i for i in L if conflict(i,old) and not any(conflict(i,j) for j in keep if j!=old)]
   for h,i in enumerate(options):
    for j in options[:h]:
     if not conflict(i,j):swaps.append((i[1]+j[1]-old[1],old,i,j))
  if swaps:
   _,old,i,j=min(swaps)
   keep.remove(old);keep.extend([i,j])
 result=sorted(keep)[:20]
 assert not any(conflict(i,j) for i in result for j in result if i!=j)
 return len(L),first,result
from pyproj import Transformer
tr=Transformer.from_crs(27700,4326,always_xy=True)
n,first,L=select()
print(n,first,len(L),flush=True)
rows=[]
for i,(k,s,x,y,u,v,A) in enumerate(L,1):
 X,Y=x+u/2,y+v/2
 lon,lat=tr.transform(X,Y)
 rows.append([i,X,Y,lat,lon,25+u/1000,25+v/1000,A,-s])
out=pd.DataFrame(rows,columns='ID E N lat lon width_km height_km retained_km2 score'.split())
print(out.round(3).to_string(index=False),flush=True)
out.to_csv('areas.csv',index=False)
for den,w in [(3,(.4,.2,.15)),(7,(.4,.2,.15)),(5,(.5,.1,.15)),(5,(.3,.3,.15))]:
 m,h,z=select(den,w)
 print(den,w,m,h,len(z),len({r[2:6] for r in z}&{r[2:6] for r in L}),flush=True)

