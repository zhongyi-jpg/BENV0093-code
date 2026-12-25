import pandas as pd,glob,numpy as np
import os,zipfile,json,io
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
f=next(Path('data').glob('*2026.csv'))
d=pd.read_csv(f,encoding='cp1252',encoding_errors='replace',low_memory=False)
d=d.rename(columns={'Technology Type':'T','Development Status':'S','Installed Capacity (MWelec)':'P','Country':'C','X-coordinate':'X','Y-coordinate':'Y','Ref ID':'id','Development Status (short)':'ss'})
for k in ['C','ss','Region','T','County']:d[k]=d[k].str.strip()
for k in ['P','X','Y']:d[k]=pd.to_numeric(d[k].astype(str).str.replace(',','',regex=False),errors='coerce')
import hashlib, sys, platform, importlib.metadata as md
from datetime import datetime, timezone
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
out=Path("checks")
log=[datetime.now(timezone.utc).isoformat(),platform.platform(),sys.version,sys.executable]
for path in [f,Path('data/ukbase.json'),*Path('code').glob('*.py'),*Path('..').glob('*.pdf')]:
    log.append(f"{path}   {sha(path)}")
(out/'versions.txt').write_text('\n'.join(sorted({str(t.name)+'=='+t.version for t in md.distributions()})),encoding='utf8')
def csv(t,name):
    t.to_csv('tables/'+name+'.csv',index=False,encoding='utf-8-sig',float_format='%.6f')
csv(d[d.id.duplicated(False)],'duplicate_rows')
assert len(d)==14968 and d.duplicated().sum()==1
d=d.drop_duplicates()
assert d.id.is_unique
a=d[d.ss=='Operational']; w=d[d['T']=='Wind Onshore']; o=w[w.ss=='Operational']; h=a[a['T']=='Wind Offshore']
cols=['id','Site Name','T','ss','P','X','Y']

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
coast=Path("data/ukbase.json")
uk=transform(Transformer.from_crs(4326,27700,always_xy=True).transform,shape(json.loads(coast.read_bytes())))
navy='#122c42'
muted='#486278'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'font.size':10})
def base(ax):
    ax.set_aspect('equal')
    for land in uk.geoms:
        xx,yy=land.exterior.xy
        ax.fill(np.array(xx)/1000,np.array(yy)/1000,fc='#e7edf0',ec='#a2b4be',lw=.45)
    ax.set(xlim=(-40,750),ylim=(-10,1255))
    ax.axis('off')
    ax.plot([530,630],[44,44],lw=1.6,c=navy)
    ax.text(580,58,'100 km',size=8,ha='center')
    ax.text(700,1160,'N\n↑',ha='center',weight='bold')
def frame(title,sub):
    fig=plt.figure(figsize=(13,8.5),facecolor='white')
    fig.text(.034,.943,title,size=20,weight='bold')
    fig.text(.035,.904,sub,size=11,color=muted)
    return fig
def finish(fig,filename,note):
    fig.text(.035,.065,note,size=9,color=muted)
    fig.text(.035,.032,'Source   DESNZ REPD   /   November 2026 file   •   Project records, including separate phases   •   British National Grid (EPSG:27700)   •   Generalised UK outline',size=8.5,color=muted)
    print('export',filename,flush=True)
    sj.save_figure(fig,Path('figures')/filename)
    fig.savefig(out/(filename+'.png'),dpi=82,bbox_inches='tight')
    plt.close(fig)
states=['Operational','Under Construction','Awaiting Construction','Application Submitted']
v=w[w.ss.isin(states)].copy()
v=v.drop_duplicates('id')
v['mapped']=v.X.between(-40000,750000)&v.Y.between(0,1255000)
def locate(ax):
    for name,xy,label in [('Shetland',(444,1162),(208,1178)),('Highland',(237,869),(6,941)),('S. Scotland',(275,618),(491,695)),('N. Ireland',(82,539),(-27,408)),('Wales',(278,255),(85,244))]:
        ax.annotate(name,xy,xytext=label,fontsize=8.5,color=navy,bbox=dict(fc='white',alpha=.86,ec='none',pad=.8),arrowprops=dict(arrowstyle='-',lw=.65,color=muted))
fig=frame('UK onshore wind by development stage','Each mark represents a project record. Panel totals include records without coordinates. Pending applications are excluded.')
for i,(status,label,c) in enumerate(zip(states,['Operational','Under construction','Consented, awaiting build'],sj.PALETTE[:3])):
    g=v[v.ss==status]
    ax=fig.add_axes([.012+i*.326,.157,.321,.638]);base(ax)
    ax.set_title(label+'\n'+f'{len(g):,} records   /   {g.P.sum()/1000:.2f} GW known',fontsize=12,weight='bold',pad=6)
    z=g[g.mapped].sort_values('P',ascending=False)
    ax.scatter(z.X/1000,z.Y/1000,s=6+.55*z.P,fc=c,alpha=.59,ec='white',lw=.3)
    z=z[z.P.isna()];ax.scatter(z.X/1000,z.Y/1000,s=12,c=c,marker='x',lw=.75)
    if i==0:locate(ax)
handles=[Line2D([],[],linestyle='',marker='o',ms=(6+.55*p)**.5,color=muted,label=str(p)+' MW') for p in [5,50,200,400]]
handles.append(Line2D([],[],linestyle='',marker='x',color=muted,label='Capacity unknown'))
fig.legend(handles=handles,ncol=5,frameon=False,loc='lower center',bbox_to_anchor=(.5,.097))
finish(fig,'Fig1_Status',f"Consented panel   /   {len(g)-int(g.mapped.sum())} record not plotted. {g.P.isna().sum()} lack MW values. Overlapping points may represent separate phases.")
fig=frame('Where wind capacity is concentrated','Operating projects   /   50 × 50 km cells   /   Shared classes within each pair   /   Each project is assigned to its REPD point.')
palette=['#c4e4f6','#73b9e0','#358fc1','#085b8e','#082e4e']
tables=[]
for i,g in enumerate([o,h,o,h]):
    q=g.groupby([g.X//50000,g.Y//50000]).P.agg(['size','sum']).reset_index()
    if i<2:
        q['technology']=g['T'].iloc[0]; tables.append(q)
    ax=fig.add_axes([.007+i*.247,.248,.244,.592]); base(ax)
    ax.set_title(['Onshore','Offshore'][i%2]+'   /   '+['records','MW'][i//2],weight='bold',size=12)
    for x,y,n,p in q[['X','Y','size','sum']].values:
        level=np.searchsorted([1,4,9,19],n) if i<2 else np.searchsorted([50,200,500,1000],p)
        ax.add_patch(Rectangle((50*x,50*y),50,50,fc=palette[level],ec='white',lw=.4))
    ax.text(.5,-.05,f'{len(q)} occupied cells' if i<2 else f'{g.P.sum()/1000:.2f} GW total',ha='center',transform=ax.transAxes,weight='bold')
for j,labels in enumerate([['1','2–4','5–9','10–19','20+'],['≤50','>50–200','>200–500','>500–1k','>1k']]):
    for k,label in enumerate(labels):
        x=.041+.49*j+.089*k
        fig.add_artist(Rectangle((x,.147),.019,.021,fc=palette[k],transform=fig.transFigure))
        fig.text(x+.022,.15,label,size=8.6)
finish(fig,'Fig2_Density','Density per 2,500 km² of grid area, including mixed coastal cells. Blank cells have no recorded projects. Grid origin and resolution affect local peaks.')
groups={'Onshore wind':['Wind Onshore'],'Solar PV':['Solar Photovoltaics'],'Hydropower':['Small Hydro','Large Hydro'],'Dedicated biomass':['Biomass (dedicated)']}
fig=frame('The geography of UK renewable electricity','Operating REPD records   /   Each dot represents one record. Totals use reported MW only. Hydro excludes pumped storage.')
samples=[]
for i,(label,names) in enumerate(groups.items()):
    t=a[a['T'].isin(names)].copy()
    t['group_name']=label
    samples.append(t)
    ax=fig.add_axes([.007+i*.247,.187,.244,.62]);base(ax)
    ax.set_title(label,fontsize=13,weight='bold')
    z=t[t.X.notna() & t.Y.notna()]
    ax.scatter(z.X/1000,z.Y/1000,s=11,alpha=.62,fc=sj.PALETTE[i],lw=.25,ec='white')
    ax.text(.5,-.085,f'{len(t):,} records   /   {t.P.sum()/1000:.2f} GW\n{len(z):,} mapped   •   {t.P.notna().sum():,} with MW',ha='center',transform=ax.transAxes,size=10)
finish(fig,'Fig3_Technologies','Selected technologies only. Point overlap hides some records. The planning register underrepresents small installations, including rooftop PV.')
t=pd.concat(samples)
nations=['Scotland','England','Wales','Northern Ireland']
b=o.groupby('C').P.agg(['size','sum','mean','median','max']).reindex(nations)
b['records_pct']=100*b['size']/len(o);b['mw_pct']=100*b['sum']/o.P.sum()
csv(b.reset_index(),'nations')
fig=frame('Scotland accounts for a larger share of capacity than of projects','UK operational onshore wind   /   785 project records   •   15,508 MW   /   The median is less influenced by a few large developments.')
for j,(fields,labels,title) in enumerate([(['records_pct','mw_pct'],['Project records','Installed capacity'],'A    Share of UK total (%)'),(['mean','median'],['Mean','Median'],'B    Capacity per record (MW)')]):
    ax=fig.add_axes([.145+.454*j,.205,.335,.56])
    for k,fld in enumerate(fields):
        bars=ax.barh(np.arange(4)+k*.32,b[fld],height=.28,color=sj.PALETTE[k],label=labels[k])
        ax.bar_label(bars,fmt='%.1f',padding=4,fontsize=10)
    ax.set_yticks(np.arange(4)+.16,nations,fontsize=10)
    ax.invert_yaxis();ax.set_xlim(0,[80,36][j]);ax.tick_params(which='both',direction='out',top=False,right=False,left=False)
    ax.set_title(title,loc='left',weight='bold',size=13,pad=13)
    ax.legend(loc='upper left',bbox_to_anchor=(0,-.09),ncol=2,frameon=False,fontsize=10)
finish(fig,'Fig4_Scale','A   Each series sums to 100% before rounding.    B   Unweighted project-level statistics. All operational onshore records report capacity.')
import geopandas as gp,shapely,pyogrio
from shapely.geometry import box
gpkg=Path('gis/RQ1.gpkg')
def layer(x,name):
    assert x.geometry.is_valid.all() and x.crs.to_epsg()==27700
    x.to_file(gpkg,driver='GPKG',layer=name,index=False,engine='pyogrio')
    y=gp.read_file(gpkg,layer=name,engine='pyogrio')
    assert len(x)==len(y) and y.crs.to_epsg()==27700 and y.geometry.is_valid.all()
    log.append(f'{name}   {len(y)} valid features EPSG:27700')
def pts(g,name):
    u=g[['id','Site Name','T','C','Region','County','ss','P','X','Y']].dropna(subset=['X','Y']).rename(columns={'Site Name':'site','T':'technology','ss':'status','P':'MW','C':'nation'})
    layer(gp.GeoDataFrame(u,geometry=gp.points_from_xy(u.X,u.Y),crs=27700),name)
pts(v,'wind_land_stages');pts(h,'wind_sea_operating');pts(t,'four_technologies_operating')
layer(gp.GeoDataFrame({'scope':['context only']},geometry=[shapely.make_valid(uk)],crs=27700),'outline')
grid=pd.concat(tables).rename(columns={'X':'E_index','Y':'N_index','size':'records','sum':'MW'})
csv(grid,'grid')
for tech,name in [('Wind Onshore','grid_land'),('Wind Offshore','grid_sea')]:
    u=grid[grid.technology==tech].copy()
    u['MW_per_km2']=u.MW/2500
    layer(gp.GeoDataFrame(u,geometry=[box(x*50000,y*50000,(x+1)*50000,(y+1)*50000) for x,y in zip(u.E_index,u.N_index)],crs=27700),name)
print('GIS checked',flush=True)
csv(v[cols+['C','County','Region','mapped']],'onshore')
csv(o[o.duplicated(['Site Name'],False)|o.duplicated(['X','Y'],False)][cols],'same_name_or_xy')
for nm,g,by in [('stage',v,['ss']),('stage_country',v,['ss','C']),('regional',a,['T','C','Region']),('technology',t,['group_name','C']),('country_tech',a,['T','C']),('county',o,['C','County'])]:
    csv(g.groupby(by,dropna=False).P.agg(records='size',with_MW='count',MW=lambda z:z.sum(min_count=1),avg_MW='mean',median_MW='median').reset_index(),nm)
res=[]
for m in [20,50,100]:
    for n,g in [('UK',o)]+list(o.groupby('C')):
        z=g[g.P>=m];res.append([m,n,len(z),z.P.sum(),100*len(z)/len(g),100*z.P.sum()/g.P.sum()])
sens=pd.DataFrame(res,columns=['threshold_MW','nation','n','MW','n_pct','MW_pct'])
csv(sens,'thresholds')
res=[]
for name,g in [('onshore',o),('offshore',h)]:
    for size in [25000,50000,100000]:
        for dx,dy in [(0,0),(0,.5),(.5,0),(.5,.5)]:
            q=g.groupby([(g.X/size+dx).apply(np.floor),(g.Y/size+dy).apply(np.floor)]).P.agg(['size','sum'])
            assert q['size'].sum()==len(g) and np.isclose(q['sum'].sum(),g.P.sum())
            res.append([name,size,dx,dy,len(q),q['size'].max(),q['sum'].max()])
csv(pd.DataFrame(res,columns=['type','metres','offset_x_fraction','offset_y_fraction','occupied','peak_count','peak_MW']),'sensitivity')
assert len(o)==785 and len(h)==49 and np.isclose(o.P.sum(),15508.05) and np.isclose(h.P.sum(),16011)
assert len(v)==1509 and v.mapped.sum()==1504 and len(grid)==142
assert len(o[o.P>=50])==65 and np.isclose(o[o.P>=50].P.sum(),6734)
for g in [o,h]:
    print(g.P.describe())
print(b,sens,sep='\n')
print(t.groupby('group_name').P.agg(['size','sum','count','median']))
print(v.groupby('ss').P.agg(['size','sum','count']))
print(o[o.duplicated(['Site Name'],False)][cols].to_string())
import pymupdf
from PIL import Image
for p in Path('figures').glob('Fig*.pdf'):
    with pymupdf.open(p) as doc, Image.open(p.with_suffix('.png')) as img:
        assert len(doc)==1 and len(doc[0].get_text())>40 and img.info['dpi'][0]>599 and p.with_suffix('.svg').stat().st_size>5000
        log.append(p.name+'  PDF, SVG and PNG 600 dpi  '+str(img.size))
log.append('PASS: totals, completeness, GIS round-trip, grid mass balance, sensitivity, figure formats.')
(out/'validation.txt').write_text('\n'.join(log),encoding='utf8')
print('\n'.join(log[-11:]))

