import scientific_plotting as sp, json
import pandas as pd,numpy as np
from matplotlib.patches import Rectangle
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
sp.configure()
co=transform(Transformer.from_crs(4326,27700,always_xy=True).transform,shape(json.load(open('ukbase.json'))))
b=pd.read_csv('areas.csv')
fig,(ax,t)=sp.plt.subplots(1,2,figsize=(7.25,5.95),gridspec_kw={'width_ratios':[1.1,1]},layout='constrained')
for p in co.geoms:
 x,y=p.exterior.xy
 ax.fill(np.array(x)/1000,np.array(y)/1000,fc='#edf1f2',ec='#71888b',lw=.45)
ax.set(aspect='equal',xlim=(65,670),ylim=(0,995))
ax.axis('off')
ax.text(620,915,'N\n↑',ha='center',fontsize=11)
ax.plot([100,200],[190,190],lw=1.6,color='black')
ax.text(150,207,'100 km',ha='center')
for a in (ax,t):a.set_title('Search areas in Great Britain' if a==ax else 'Retained land (km²)',fontsize=11)
for r in b.itertuples():
 x,y=r.E/1000,r.N/1000
 w,h=r.width_km,r.height_km
 c=['#00675d','#006da3','#ac490b'][int(w+h-50)//25]
 ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fc=c,ec='white',lw=.5))
 ax.text(x,y,str(r.ID),ha='center',va='center',fontsize=6.5,color='white',fontweight='bold')
 t.barh(r.ID,r.retained_km2,height=.58,color=c)
 t.text(r.retained_km2+2,r.ID,f'{r.retained_km2:.1f}',ha='left',va='center',fontsize=8)
t.set(yticks=range(1,21),ylim=(20.7,.3),xlim=(0,172),xticks=[0,50,100,150])
t.tick_params(axis='y',length=0,pad=5)
t.minorticks_off()
t.axvline(100,ls='--',lw=.9,color='#202021')
for i,s in [(6.5,' '),(13.5,' ')]:t.axhline(i,color='#9db0b2',lw=.55)
sp.save_figure(fig,'Portfolio')

