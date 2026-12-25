"""Revised figures 2-4. Builds on plot.py, source/audit/maps26.py and the RQ1 grid in run.py.
Run after run.py. Never use the public rank columns as measured wind speeds.
"""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
import scientific_plotting as sp
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle, Patch
from matplotlib import patheffects as pe
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
P=Path
cli=argparse.ArgumentParser()
cli.add_argument('--coast',type=P,required=True,help='UK MultiPolygon, WGS84 JSON')
cli.add_argument('--borders',type=P,required=True,help='WGS84 [segment][end][lon,lat] JSON')
cli.add_argument('--measurements',type=P,help='original index.csv incl. raw values and before')
cli.add_argument('--spa',type=P,help='GB SPA shapefile, March 2026')
cli.add_argument('--out',type=P,default=P('plots'))
args=cli.parse_args()
sp.configure()
plt=sp.plt
ink='#132e43'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.titlecolor':ink,'font.size':10})
T=Transformer.from_crs(4326,27700,always_xy=True)
land=transform(T.transform,shape(json.loads(args.coast.read_bytes())))
lines=np.array(json.loads(args.borders.read_bytes()))
borders=np.stack(T.transform(lines[:,:,0],lines[:,:,1]),axis=-1)/1000
def base(a,lim=(-55,765,-20,1250)):
    for p in land.geoms:
        x,y=p.exterior.xy
        a.fill(np.array(x)/1000,np.array(y)/1000,fc='#edf1f3',ec='#889ba5',lw=.38,zorder=0)
    a.set_aspect('equal')
    a.axis(lim)
    a.axis('off')
    a.add_collection(LineCollection(borders,color='#344957',lw=.55,zorder=3))
def label(a,txt,anchor,pt,size=10):
    a.annotate(txt,anchor,pt,fontsize=size,weight='bold',ha='center',va='center',zorder=6,
        path_effects=[pe.withStroke(linewidth=2.5,foreground='white')],
        arrowprops=dict(arrowstyle='-',color=ink,lw=.7,shrinkA=1,shrinkB=1))
def scale(a,x,y):
    a.plot([x,x+100],[y,y],lw=1.6,color=ink)
    a.text(x+50,y+16,'100 km',ha='center',size=9)
def save(f,n):
    sp.save_figure(f,args.out/n)
    plt.close(f)
grid=pd.read_csv('RQ2/audit/rq1/grid.csv')
fig,axs=plt.subplots(1,4,figsize=(13,6.45))
fig.subplots_adjust(left=.01,right=.99,top=.89,bottom=.18,wspace=.015)
colors=['#c5e3f6','#77bde1','#388fc6','#135e94','#082f50']
for i,a in enumerate(axs):
    tech=['Onshore','Offshore'][i%2]
    t=grid.loc[grid.technology=='Wind '+tech]
    base(a)
    values=t.records if i<2 else t.MW
    levels=np.searchsorted([2,5,10,20] if i<2 else [50,200,500,1000],values,side='right' if i<2 else 'left')
    for x,y,k in zip(t.E_index,t.N_index,levels):
        a.add_patch(Rectangle((50*x,50*y),50,50,fc=colors[k],ec='white',lw=.5))
    a.set_title(tech+(' records' if i<2 else ' capacity'),weight='bold',size=13,pad=6)
    a.text(.5,-.035,f'{len(t)} cells   /   '+(f'{t.records.sum()} records' if i<2 else f'{t.MW.sum()/1000:.2f} GW'),transform=a.transAxes,ha='center',weight='bold',size=11)
    if i in (0,2):
        label(a,'Scotland',(265,800),(60,1000))
        label(a,'England',(410,325),(630,405))
        label(a,'Wales',(264,255),(76,214))
        label(a,'Northern Ireland',(96,542),(140,410),9)
    else:
        label(a,'North Sea',(605,670),(572,860))
        label(a,'Irish Sea',(282,434),(102,340))
    scale(a,558,22)
    a.text(664,1135,'N\n↑',ha='center',weight='bold')
for x,labs in [(.25,['1','2–4','5–9','10–19','20+']),(.75,['≤50','>50–200','>200–500','>500–1,000','>1,000'])]:
    fig.legend(handles=[Patch(fc=c,label=l) for c,l in zip(colors,labs)],title='Records per 50 km square' if x<.5 else 'Installed MW per 50 km square',loc='lower center',bbox_to_anchor=(x,.003),frameon=False,ncol=5,columnspacing=1,handlelength=1,fontsize=10,title_fontsize=11)
save(fig,'Fig2_Density')
b=pd.read_csv('areas.csv').merge(pd.read_csv('area_names.csv'),on='ID',validate='one_to_one')
assert list(b.ID)==list(range(1,21))
fig,(ax,t)=plt.subplots(1,2,figsize=(11,7.65),gridspec_kw={'width_ratios':[1.23,1]},layout='constrained')
base(ax,(50,680,0,1015))
ax.text(610,927,'N\n↑',ha='center',fontsize=13)
scale(ax,90,142)
ax.set_title('Search areas in Great Britain',fontsize=13,weight='bold')
t.set_title('Retained land (km²)',fontsize=13,weight='bold')
group=['#00675d','#006da3','#ac490b']
for r in b.itertuples():
    x,y=r.E/1000,r.N/1000
    w,h=r.width_km,r.height_km
    c=group[int(w+h-50)//25]
    ax.add_patch(Rectangle((x-w/2,y-h/2),w,h,fc=c,ec='white',lw=.5,zorder=4))
    ax.text(x,y,str(r.ID),ha='center',va='center',fontsize=7.4,color='white',weight='bold',zorder=5)
    t.barh(r.ID,r.retained_km2,height=.55,color=c)
    t.text(r.retained_km2+2,r.ID,f'{r.retained_km2:.1f}',ha='left',va='center',fontsize=10)
label(ax,'Scotland',(264,775),(450,860),12)
label(ax,'England',(408,425),(280,503),12)
label(ax,'Wales',(282,282),(154,328),12)
t.set(yticks=range(1,21),yticklabels=[f'{r.ID}   {r.Location}' for r in b.itertuples()],ylim=(20.7,.3),xlim=(0,175),xticks=[0,50,100,150])
t.tick_params(axis='y',length=0,pad=6,labelsize=10.5)
t.minorticks_off()
t.axvline(100,ls='--',lw=1,color=ink)
for i in [6.5,13.5]:t.axhline(i,color='#9db0b2',lw=.55)
ax.legend(handles=[Patch(fc=c,label=l) for c,l in zip(group,['1 window','2 windows','4 windows'])],loc='lower center',bbox_to_anchor=(.5,-.05),ncol=3,frameon=False,fontsize=10,handlelength=1.2)
save(fig,'Portfolio')
if args.measurements and args.spa:
    import geopandas as gp
    raw=pd.read_csv(args.measurements)
    assert 'before' in raw and len(raw)==5945 and raw.wide.max()<=30
    spas=gp.read_file(args.spa).to_crs(27700)
    spas.geometry=spas.geometry.scale(.001,.001,origin=(0,0))
    fig,axs=plt.subplots(2,3,figsize=(9,10.35),layout='constrained')
    for a,k,s in zip(axs.flat,['wind','wide','relief','SPA','area','score'],['a   Wind index (m/s)','b   Distance to line (km)','c   Relief (m)','d   Special Protection Areas','e   Retained land (km²)','f   Suitability score']):
        base(a,(-40,715,-10,1235))
        a.set_title(s,weight='bold',fontsize=12)
        if k=='SPA':
            spas.plot(ax=a,color='#aa4329',edgecolor='#aa4329',linewidth=.1,aspect=None)
            a.axis((-40,715,-10,1235))
            a.text(.5,-.06,'Red shading shows SPA boundaries',transform=a.transAxes,ha='center',fontsize=9)
        else:
            g=raw.pivot(index='N',columns='E',values=k).sort_index().sort_index(axis=1)
            g=g.reindex(index=np.arange(g.index.min(),g.index.max()+1,5000),columns=np.arange(g.columns.min(),g.columns.max()+1,5000))
            v=a.pcolormesh(g.columns/1000,g.index/1000,g.values,shading='nearest',edgecolors='none',rasterized=True,cmap='viridis',vmin=0 if k=='score' else None,vmax=1 if k=='score' else None)
            cb=fig.colorbar(v,ax=a,orientation='horizontal',pad=.015,aspect=26,shrink=.85)
            cb.ax.minorticks_off()
        if k in ('wind','SPA'):
            label(a,'Scotland',(255,790),(507,900))
            label(a,'England',(415,337),(600,445))
            label(a,'Wales',(260,245),(82,195))
        if k=='relief':label(a,'Highlands',(265,820),(538,927))
        if k=='area':label(a,'East of England',(560,264),(539,93),9)
        if k=='score':
            a.text(615,1090,'N\n↑',ha='center',weight='bold')
            scale(a,535,23)
    save(fig,'Criteria')
