"""Cross-check by parsing the supplied snapshot independently with csv and Decimal."""
from pathlib import Path
from decimal import Decimal as D
from datetime import datetime
from collections import defaultdict
from statistics import median
import csv,os
os.chdir(Path(__file__).resolve().parent.parent)
with next(Path('data').glob('*2026.csv')).open(encoding='cp1252',errors='replace',newline='') as f:
    data=list(csv.DictReader(f))
seen={};groups=defaultdict(list);stages=defaultdict(list);pipeline=[]
for r in data:
    if r['Ref ID'] in seen:
        assert r==seen[r['Ref ID']]
        continue
    seen[r['Ref ID']]=r
    if r['Technology Type'].strip()!='Wind Onshore':continue
    p=r['Installed Capacity (MWelec)'].strip()
    status=r['Development Status (short)'].strip()
    stages[status].append(D(p) if p else None)
    if status in ['Under Construction','Awaiting Construction','Application Submitted','Operational']:
        pipeline.append((r['Country'].strip(),status,D(p) if p else None))
    if status!='Operational':continue
    n=r['Country'].strip()
    try:
        yr=datetime.strptime(r['Operational'].strip(),'%d/%m/%Y').year
        group='through 2014' if yr<2015 else ('2015-2023' if yr<2024 else '2024 onwards')
    except ValueError:group='date unknown'
    groups[n,group].append(D(p));groups[n,'all'].append(D(p))
with open('tables/cohorts.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f);w.writerow(['nation','operational_date','records','MW','median_MW'])
    for (n,group),ps in sorted(groups.items()):
        w.writerow([n,group,len(ps),sum(ps),median(ps)])
        print(n,group,len(ps),sum(ps),median(ps))
assert len(seen)==14967
with open('tables/denominators.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f);w.writerow(['territory','included','records','missing_MW','known_MW','scotland_MW','scotland_pct'])
    for area in ['UK','GB']:
        for scope in ['pipeline','operational','both','under construction']:
            subset=[(n,p) for n,s,p in pipeline if (area=='UK' or n!='Northern Ireland') and
               (scope=='both' or (scope=='pipeline' and s!='Operational') or (scope=='operational' and s=='Operational') or (scope=='under construction' and s=='Under Construction'))]
            total=sum(p for n,p in subset if p is not None)
            sc=sum(p for n,p in subset if n=='Scotland' and p is not None)
            w.writerow([area,scope,len(subset),sum(p is None for n,p in subset),total,sc,round(100*sc/total,4)])
with open('tables/stage.csv',encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        ps=stages[row['ss']]
        assert len(ps)==int(row['records']) and sum(p for p in ps if p is not None)==D(row['MW'])
with open('tables/nations.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        ps=groups[r['C'],'all']
        assert sum(ps)==D(r['sum']) and len(ps)==int(r['size']) and median(ps)==D(r['median'])
Path('checks/cross_check.txt').write_text('PASS. UK onshore stage totals and national counts, capacity and medians matched independent CSV/Decimal calculations. Cohorts use only records still operational, not historic gross additions.',encoding='utf8')

