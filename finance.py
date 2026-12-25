import csv,math
from pathlib import Path
def pv(t):return (1-1.058**(-t))/.058
E=500*8760*.381
I,O=794e6,20.05e6
cost=(I/pv(35)+O)/E
strike=35+(I-(35*E-O)*pv(35))/(pv(20)*E)
print(cost,strike,(strike-35)*E*20, (I/pv(35)+O)/45/(500*8760))
with open('returns.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['MW','net_CF','GBP_per_MWh','MWh_year','CAPEX_GBP','OPEX_GBP_year','Revenue_GBP_year','NPV_GBP','LCOE_GBP_MWh'])
 for mw in [500,3000,6694.359189213566,10000]:
  for cf in [.33,.381,.413]:
   for p in [35,45,55]:
    n=mw/500;e=mw*8760*cf
    w.writerow([mw,cf,p,e,I*n,O*n,p*e,(p*e-O*n)*pv(35)-I*n,(I/pv(35)+O)*n/e])
    if cf==.381 and p==45:print(mw,e,I*n,p*e,(p*e-O*n)*pv(35)-I*n)
assert round(cost,2)==44.07 and round(strike,2)==46.54

