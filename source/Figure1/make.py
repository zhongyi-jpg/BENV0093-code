from pathlib import Path
s=Path("original_run.py").read_text(encoding="utf8")
prefix='''from pathlib import Path
import pandas as pd, numpy as np, os, json
os.chdir(Path(__file__).resolve().parent)
w=pd.read_csv('onshore.csv')
out=Path('.')
'''+s[s.index('import matplotlib'):s.index('def finish')].replace('data/ukbase','ukbase').replace("navy='#122c42'","navy='#101820'").replace("muted='#486278'","muted='#394754'").replace('size=8,','size=10,').replace('size=11,color=muted','size=12,color=muted')
prefix+=s[s.index('states='):s.index('def locate')]
prefix+="""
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
"""
prefix+=s[s.index('for i,(status'):s.index("finish(fig,'Fig1_Status'")].replace('if i==0:locate(ax)','locate(ax,i)').replace("    z=g[g.mapped]", "    assert (len(g),round(g.P.sum()/1000,2),int(g.mapped.sum()))==[(785,15.51,785),(37,2.04,37),(400,7.50,399)][i]\n    z=g[g.mapped]").replace("fig.legend(handles=handles,ncol=5","handles.append(Line2D([],[],lw=1.2,color='#59636a',label='National boundary'))\nfig.legend(handles=handles,ncol=6,fontsize=10.7")
prefix+="""
fig.text(.035,.073,'One consented record lacks coordinates. Capacity is unknown for 36 consented records. Totals include all known capacity.',size=10.5)
fig.text(.035,.044,'Source: DESNZ REPD, November 2026 extract. British National Grid (EPSG:27700). Generalised borders: Click That Hood, UK.',size=10)
fig.savefig('preview.png',dpi=94,bbox_inches='tight')
sj.save_figure(fig,Path('Fig1_Status'))
"""
Path('figure1.py').write_text(prefix,encoding='utf8')
