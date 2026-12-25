from pathlib import Path
import numpy as np, pandas as pd, geopandas as gp,json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
o=Path(__file__).parent
b=pd.read_csv(o/'index.csv')
r=pd.read_csv(o/'revised.csv')
z=gp.read_file(o/'fixed.gpkg')
co=transform(Transformer.from_crs(4326,27700,always_xy=True).transform,shape(json.load(open('ukbase.json'))))
plt.rcParams.update({'font.size':9,'pdf.fonttype':42})
def base(a):
 for h in co.geoms:
  x,y=h.exterior.xy
  a.fill(np.asarray(x)/1000,np.asarray(y)/1000,facecolor='#ecefec',edgecolor='#789190',lw=.32)
 a.set(aspect='equal',xlim=(-15,680),ylim=(0,1230))
 a.axis('off')
fig,axs=plt.subplots(2,3,figsize=(8,9),layout='constrained')
for a,k,s in zip(axs.flat,['wind','wide','relief','SPA','area','score'],['a   Wind index (m/s)','b   Line distance (km)','c   Relief (m)','d   SPA polygons','e   Land after exclusions (km²)','f   Suitability (0–1)']):
 base(a);a.set_title(s)
 if k=='SPA':
  zz=z.copy();zz.geometry=zz.scale(.001,.001,origin=(0,0));zz.plot(ax=a,color='#a64326',edgecolor='#a64326',linewidth=.12)
  a.set(xlim=(-15,680),ylim=(0,1230))
 else:
  t=b.sort_values(k)
  v=a.scatter(t.E/1000,t.N/1000,c=t[k],s=1.65,marker='s',linewidths=0,cmap='viridis',vmin=0 if k=='score' else None,vmax=1 if k=='score' else None)
  fig.colorbar(v,ax=a,orientation='horizontal',shrink=.82,pad=.01,aspect=25)
def save(n):
 fig.savefig(o/(n+'.pdf'),bbox_inches='tight')
 fig.savefig(o/(n+'.png'),bbox_inches='tight',dpi=360)
 im=Image.open(o/(n+'.png'));im.thumbnail((390,425));im.save(o/(n+'qa.png'))
save('Factors')
fig,(a,c)=plt.subplots(1,2,figsize=(8,6),gridspec_kw={'width_ratios':[1.2,1]},layout='constrained')
base(a)
for x in r.itertuples():
 col='#006c76' if x.pass500 else '#b34621'
 a.text(x.E/1000,x.N/1000,str(x.id),color='white',fontsize=7,weight='bold',ha='center',va='center',bbox=dict(boxstyle='circle,pad=.21',fc=col,ec='none'))
a.set_title('a   Ranked search centres')
c.barh(r.id,r.area,color=np.where(r.pass500,'#006c76','#b34621'))
c.axvline(100,color='#222',ls='--',lw=1)
c.set(yticks=r.id,xlabel='Retained area (km²)',ylabel='Area ID',title='b   Land available in the screen')
c.invert_yaxis()
save('Targets')
