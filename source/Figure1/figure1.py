from pathlib import Path
import pandas as pd, numpy as np, os, json
os.chdir(Path(__file__).resolve().parent)
w=pd.read_csv('onshore.csv')
out=Path('.')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
import scientific_plotting as sj
sj.configure()
from matplotlib import patches
coast=Path("ukbase.json")
uk=transform(Transformer.from_crs(4326,27700,always_xy=True).transform,shape(json.loads(coast.read_bytes())))
navy='#101820'
muted='#394754'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'font.size':10})
def base(ax):
    ax.set_aspect('equal')
    for land in uk.geoms:
        xx,yy=land.exterior.xy
        ax.fill(np.array(xx)/1000,np.array(yy)/1000,fc='#e7edf0',ec='#a2b4be',lw=.45)
    ax.set(xlim=(-40,750),ylim=(-10,1255))
    ax.axis('off')
    ax.plot([530,630],[44,44],lw=1.6,c=navy)
    ax.text(580,58,'100 km',size=10,ha='center')
    ax.text(700,1160,'N\n↑',ha='center',weight='bold')
def frame(title,sub):
    fig=plt.figure(figsize=(13,8.5),facecolor='white')
    fig.text(.034,.943,title,size=20,weight='bold')
    fig.text(.035,.904,sub,size=12,color=muted)
    return fig
states=['Operational','Under Construction','Awaiting Construction','Application Submitted']
v=w[w.ss.isin(states)].copy()
v=v.drop_duplicates('id')
v['mapped']=v.X.between(-40000,750000)&v.Y.between(0,1255000)

from matplotlib.collections import LineCollection
from matplotlib import patheffects as pe
T=Transformer.from_crs(4326,27700,always_xy=True)
lines=np.array(json.loads(Path('borders.json').read_text()))
x,y=T.transform(lines[:,:,0],lines[:,:,1])
borders=np.stack([x,y],axis=-1)/1000
def locate(ax,i):
    parts=[('England',(441,337),(751,424),'right'),('Wales',(272,256),(10,220),'left'),('Scotland',(242,811),(15,938),'left'),('Northern Ireland',(84,534),(-50,405),'left')]
    if i==0:
        parts += [('Shetland',(443,1160),(153,1180),'left'),('Highlands',(238,869),(669,1020),'right'),('Southern Scotland',(287,620),(746,715),'right')]
    for name,xy,label,ha in parts:
        small=name in ['Highlands','Shetland','Southern Scotland']
        ax.annotate(name,xy,xytext=label,ha=ha,va='center',fontsize=10 if small else 11,weight='normal' if small else 'bold',color='black',bbox=dict(fc='white',alpha=.94,ec='none',pad=.65),arrowprops=dict(arrowstyle='-',lw=.75,color='#404b54',shrinkB=1),zorder=8)
    lc=LineCollection(borders,colors='#59636a',linewidths=1.1,zorder=5,capstyle='round')
    lc.set_path_effects([pe.Stroke(linewidth=2.1,foreground='white'),pe.Normal()])
    ax.add_collection(lc)
fig=frame('UK onshore wind by development stage','Each symbol represents one REPD record. Separate phases can share a site. Undecided applications are excluded.')
for i,(status,label,c) in enumerate(zip(states,['Operational','Under construction','Consented, awaiting build'],sj.PALETTE[:3])):
    g=v[v.ss==status]
    ax=fig.add_axes([.012+i*.326,.157,.321,.638]);base(ax)
    ax.set_title(label+'\n'+f'{len(g):,} records   /   {g.P.sum()/1000:.2f} GW known',fontsize=12,weight='bold',pad=6)
    assert (len(g),round(g.P.sum()/1000,2),int(g.mapped.sum()))==[(785,15.51,785),(37,2.04,37),(400,7.50,399)][i]
    z=g[g.mapped].sort_values('P',ascending=False)
    ax.scatter(z.X/1000,z.Y/1000,s=6+.55*z.P,fc=c,alpha=.59,ec='white',lw=.3)
    z=z[z.P.isna()];ax.scatter(z.X/1000,z.Y/1000,s=12,c=c,marker='x',lw=.75)
    locate(ax,i)
handles=[Line2D([],[],linestyle='',marker='o',ms=(6+.55*p)**.5,color=muted,label=str(p)+' MW') for p in [5,50,200,400]]
handles.append(Line2D([],[],linestyle='',marker='x',color=muted,label='Capacity unknown'))
handles.append(Line2D([],[],lw=1.2,color='#59636a',label='National boundary'))
fig.legend(handles=handles,ncol=6,fontsize=10.7,frameon=False,loc='lower center',bbox_to_anchor=(.5,.097))

fig.text(.035,.073,'One consented record lacks coordinates. Capacity is unknown for 36 consented records. Totals include all known capacity.',size=10.5)
fig.text(.035,.044,'Source: DESNZ REPD, November 2026 extract. British National Grid (EPSG:27700). Generalised borders: Click That Hood, UK.',size=10)
fig.savefig('preview.png',dpi=94,bbox_inches='tight')
sj.save_figure(fig,Path('Fig1_Status'))
