from pathlib import Path
import numpy as np,pandas as pd
out=Path(__file__).parent
df=pd.read_csv(out/'windows.csv')
def rerank(title,grid='km',clear='clear',rel=400,wt=(.5,.3,.2),lim=30):
 keep=np.ones(len(df),bool)
 steps=[]
 for m in [keep,df.land,df[clear]>7.5,df[grid]<=lim,(df.relief>0)&(df.relief<=rel)]:
  keep=keep&m
  steps.append((int(keep.sum()),int((keep&df.north).sum())))
 b=df[keep].copy()
 q=b[['wind',grid,'relief']].rank(pct=True)
 b['score']=wt[0]*q.wind+wt[1]*(1-q[grid])+wt[2]*(1-q.relief)
 b=b.sort_values('score',ascending=False,kind='stable')
 ids=[]
 for row in b.itertuples():
  if all(np.hypot(row.E-x0,row.N-y0)>=30000 for _,x0,y0 in ids):ids.append((row.Index,row.E,row.N))
  if len(ids)==20:break
 r=b.loc[[k for k,_,_ in ids]]
 print(title,steps,'north20',r.north.sum(),'windMed',round(b[b.north].wind.median(),3),'best',round(b[b.north].score.max(),3),'last',round(r.iloc[-1].score,3))
 b.to_csv(out/(title+'_rank.csv'),index=False)
 r.to_csv(out/(title+'.csv'),index=False)
 return r
r=rerank('base')
assert np.array_equal(r[['E','N']].values,pd.read_csv(out.parent/'WindPaper/areas.csv')[['E','N']].values)
rerank('wind',wt=(.7,.2,.1))
rerank('power132',grid='wide')
rerank('existing',clear='built')
rerank('terrain',rel=800)
rerank('hybrid',grid='wide',wt=(.7,.2,.1))
rerank('relax',grid='wide',clear='built',rel=800,wt=(.7,.2,.1))

