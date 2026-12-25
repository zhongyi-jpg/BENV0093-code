from pathlib import Path
import csv,zipfile,shutil,textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import fitz
root=Path.cwd()
d=root/'RQ3'
d.mkdir(exist_ok=True)
I,O,E,r,T,H=794,20.05,1.66878,.058,35,20
def af(t,r=r):return (1-(1+r)**-t)/r
L=(I/af(T)+O)/E
K=35+(L-35)*af(T)/af(H)
def npv(p,k=None,e=E,b=r):
 return -I+(p*e-O)*af(T,b)+((k or p)-p)*e*af(H,b)
def irr(p):
 a,b=.000001,.5
 for _ in range(70):
  m=(a+b)/2
  if npv(p,b=m)>0:a=m
  else:b=m
 return 100*m
def export(name,rows):
 with (d/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
rows=[['market_GBP_MWh','strike_GBP_MWh','year','energy_TWh','market_income_GBP_m','support_GBP_m','opex_GBP_m','capex_GBP_m','cashflow_GBP_m','PV_GBP_m','cumulative_PV_GBP_m']]
for p,k in [(35,None),(45,None),(55,None),(35,K),(45,K),(55,K)]:
 v=0
 for t in range(36):
  e=E if t else 0
  s=((k or p)-p)*e if t<=H else 0
  c=e*p+s-O if t else -I
  v+=c/(1+r)**t
  rows.append([p,k,t,e,p*e,s,O if t else 0,0 if t else I,c,c/(1+r)**t,v])
 assert abs(v-npv(p,k))<1e-6
export('Cashflows.csv',rows)
export('Sensitivity.csv',[['net_CF','discount_rate','price_GBP_MWh','LCOE','NPV_GBP_m']]+[[cf,b,p,(I/af(T,b)+O)/(4.38*cf),npv(p,e=4.38*cf,b=b)] for cf in [.33,.37,.381,.413] for b in [.05,.058,.076,.089] for p in [35,45,55]])
navy='#15334b';teal='#007c76';rust='#b4492e'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'axes.labelcolor':navy,'font.size':10,'pdf.fonttype':42})
def plot(ax):
 xs=list(range(30,61))
 for cf,col in [(.33,rust),(.381,teal),(.413,navy)]:
  ax.plot(xs,[npv(p,e=4.38*cf) for p in xs],label=f'{cf:.1%} net capacity factor',lw=2.2,color=col)
 ax.axhline(0,color='#697986',lw=.9)
 ax.scatter([L],[0],color=teal,zorder=4)
 ax.annotate('£44.07/MWh',(L,0),(45,-225),arrowprops={'arrowstyle':'->','color':teal},color=teal)
 ax.set(xlabel='Real captured price (£/MWh)',ylabel='Project NPV (£ million)',xlim=(30,60))
 ax.grid(axis='y',alpha=.18);ax.spines[['top','right','left']].set_visible(False)
 ax.legend(frameon=False,fontsize=8,loc='upper left')
fig,ax=plt.subplots(figsize=(8,3.8));plot(ax);fig.tight_layout()
for ext in ['png','pdf']:fig.savefig(d/('Figure_RQ3.'+ext),dpi=300)
plt.close(fig)
intro="""Can 10 GW of new onshore wind support the UK's 2050 electricity transition at a return acceptable to investors? The assessment treats the 20 areas in RQ2 as potential locations for 500 MW each. A common cost model allows comparison at the proposed scale. It does not establish that every area can accommodate this capacity or obtain a grid connection."""
methods="""The analysis uses Arup's (2025, Table 3) central UK estimates for projects entering operation in 2025–29. These provide a current-cost benchmark in real 2023 pounds. Each farm costs £1,588/kW to build and £40,100/MW per year to operate, including baseline network charges. A net capacity factor of 38.1% gives annual output of 500 × 8,760 × 0.381 = 1,668,780 MWh."""
method2="""Capital expenditure occurs at year zero. Annual receipts and operating costs fall at each year-end for 35 years. The model discounts pre-tax cash flows before financing at Arup's real hurdle rate of 5.8%. The Treasury's social discount rate serves a different purpose, the appraisal of public welfare (HM Treasury, 2026). Construction timing, taxes, residual value and decommissioning are excluded."""
method3="""Three constant prices represent the average amount earned per MWh of wind output. The £45 case lies close to Arup's £45.80/MWh cost estimate (Table 5). Prices £10 either side test downside and upside risk. They are scenarios, not forecasts. A positive net present value (NPV) indicates a return above the hurdle rate."""
res=f"""Each farm requires £794 million upfront and £20.05 million annually. At £45/MWh, revenue reaches £75.10 million and annual operating cash flow is £55.05 million. The internal rate of return is {irr(45):.2f}%, only slightly above 5.8%. Across 20 farms, investment totals £15.88 billion, annual generation reaches 33.38 TWh and annual revenue is £1.50 billion. This is a conditional contribution to the 2050 transition. The valuation covers the full asset life beyond 2050."""
risk=f"""The levelised cost of electricity (LCOE) is £44.07/MWh. This is also the break-even price under constant output and costs. If the net capacity factor falls to 33%, the threshold rises to £50.88/MWh. At £45/MWh, a farm then loses £{abs(npv(45,e=4.38*.33)):.1f} million in present value. With output unchanged, raising the discount rate to 7.6% increases LCOE to £{(I/af(35,.076)+O)/E:.2f}/MWh. This separate test uses the DESNZ 2035 central rate (Table 6), holding current costs fixed."""
policy=f"""At £35/MWh the project cannot earn its required return. A simplified two-way contract for difference (CfD) could close this gap. Following the 20-year term for onshore wind in Allocation Round 7 (DESNZ, 2025), the model fixes income per MWh for 20 years and assumes £35/MWh for the remaining 15. The minimum strike price is £{K:.2f}/MWh. This exceeds lifetime LCOE because support ends before the asset retires."""
policy2=f"""If the reference price equals the captured price and all output qualifies, the annual top-up is £{(K-35)*E:.2f} million per farm, or £{(K-35)*E*20:.1f} million across 20 farms during the contract. Above the strike price, generators pay back the difference. These estimates illustrate transfers under a hypothetical contract. Actual payments depend on generation and market prices."""
end="""I recommend phased investment, starting with sites where wind yield and grid access can be verified. Competitive, time-limited support is justified where it enables additional generation at a lower overall cost than alternative low-carbon supply. The small surplus at £45/MWh gives little protection against weaker winds or curtailment. A positive project NPV alone cannot establish public value, so grid reinforcement and balancing costs should also inform procurement."""
table=[['Price','Revenue / yr','Cash flow / yr','IRR','NPV / farm','NPV / 20 farms']]+[[f'£{p}/MWh',f'£{p*E:.2f}m',f'£{p*E-O:.2f}m',f'{irr(p):.2f}%',f'{npv(p):+.2f}m',f'{npv(p)*.02:+.3f}bn'] for p in [35,45,55]]
refs=['Arup (2025). Renewable Energy Generation Cost and Technical Assumptions 2024 – Onshore Wind and Solar PV. 14 July. Tables 3 and 5, PDF pp. 11, 13.','DESNZ (2026). Electricity Generation Costs 2025. Section 6, PDF p. 35.','DESNZ (2025). CfD Allocation Round 7: Administrative Strike Prices Methodology Note, p. 12.','HM Treasury (2026). The Green Book. Social discounting, p. 46.']
urls=['','https://assets.publishing.service.gov.uk/media/69ba657326909a14239612e3/electricity-generation-costs-report-2025.pdf','https://assets.publishing.service.gov.uk/media/6880d6f8f47abf78ca1d3550/cfd-ar7-administrative-strike-prices-methodology-note.pdf','https://assets.publishing.service.gov.uk/media/698dbcd17da91680ad7f4308/The_Green_Book_2026.pdf']
eq='A(n) = [1 − (1 + r)^(−n)] / r     •     NPV = (pE − O) A(35) − I     •     LCOE = [I / A(35) + O] / E'
key='I = initial investment, O = annual operating cost, E = annual MWh, p = captured price, r = real discount rate.'
md='\n\n'.join(['# RQ3 | Financial viability of UK onshore wind',intro,'## Methods',methods,method2,method3,eq,key,'## Results',res,'Table 1. Unsubsidised returns in real 2023 GBP. Revenue and cash flow refer to one farm.','\n'.join([' | '.join(table[0]),' | '.join(['---']*6)]+[' | '.join(a) for a in table[1:]]),risk,'![Figure 1. Price and wind yield sensitivity](Figure_RQ3.png)','## Policy implications',policy,policy2,end,'## References']+[a+' '+b for a,b in zip(refs,urls)])
(d/'RQ3.md').write_text(md,encoding='utf8')
print(table,refs[1],K,load if False else len(md.split()))
def page(n,title):
 global f
 f=plt.figure(figsize=(8.27,11.69))
 def label(x,y,s,size=10,c=navy):f.text(x,y,s,fontsize=size,color=c,weight='bold',va='top')
 label(.075,.95,'BENV0093     /     UK ONSHORE WIND                                         FINANCIAL APPRAISAL     0'+str(n),9,teal)
 label(.075,.91,title,21)
 label(.075,.049,'RQ3     /     REAL 2023 GBP                                      500 MW PER FARM     •     20 FARM SCENARIO',8,teal)
def para(y,s,w=94,size=10.2,c=navy):
 lines=textwrap.wrap(s,w)
 f.text(.075,y,'\n'.join(lines),fontsize=size,linespacing=1.35,color=c,va='top')
 return y-len(lines)*size*1.35/842-.017
def head(y,s):
 f.text(.075,y,s,fontsize=13,color=teal,weight='bold',va='top')
 return y-.033
def save():
 pdf.savefig(f);plt.close(f)
with PdfPages(d/'RQ3.pdf') as pdf:
 page(1,'Can 10 GW earn its required return?')
 y=para(.85,intro)
 y=head(y,'01    Investment assumptions')
 for s in [methods,method2,method3]:y=para(y,s)
 y=para(y,eq,112,9.6,teal);y=para(y,key,115,8.6)
 y=head(y,'02    Returns without price support')
 y=para(y,res)
 ax=f.add_axes([.075,y-.125,.85,.12]);ax.axis('off')
 tab=ax.table(cellText=table,bbox=[0,0,1,1],colWidths=[.15,.18,.19,.1,.17,.21],cellLoc='center')
 tab.auto_set_font_size(False);tab.set_fontsize(9)
 for (i,j),cell in tab.get_celld().items():
  cell.set_facecolor(navy if not i else '#d9f3ef' if i==2 else '#edf2f6');cell.set_edgecolor('white');cell.get_text().set_color('white' if not i else navy)
 print('table bottom',y-.125)
 para(y-.137,'Table 1. Annual revenue and cash flow per farm. Both NPV columns use pounds. The middle row is the central price test.',116,8.5)
 save()
 page(2,'How much support would be needed?')
 ax=f.add_axes([.175,.617,.72,.223]);plot(ax)
 y=para(.551,'Figure 1. Unsubsidised NPV at three net capacity factors, using Arup (2025) and a 5.8% real discount rate.',118,8.5,teal)
 y=para(y,risk)
 y=head(y,'03    A two-way contract in the low-price case')
 for s in [policy,policy2,end]:y=para(y,s,100,9.7)
 print('page2',y);save()
 page(3,'Calculation notes and sources')
 y=head(.85,'A    Reconciliation per 500 MW farm')
 for s in [f'Initial outlay = 500,000 kW × £1,588/kW = £794m. Annual operating cost = 500 MW × £40,100/MW = £20.05m. The annual output of 1.66878 million MWh already includes baseline losses.',f'At 5.8%, the 35-year annuity factor is {af(35):.5f}. At £45/MWh, NPV = (45 × 1.66878 − 20.05) × {af(35):.5f} − 794 = £{npv(45):.2f}m. IRR is the discount rate at which NPV equals zero.',f'For price p and strike K, supported NPV = merchant NPV + (K − p) × E × A(20). Solving for zero NPV gives K = 35 + (LCOE − 35) × A(35) / A(20) = £{K:.4f}/MWh. The unrounded value is used in the annual schedule.',f'At this same strike and a £55 market price, annual repayments reach £{(55-K)*E:.2f}m per farm for 20 years. No payments occur in years 21–35. The model excludes negative-price rules, basis risk and changes in financing costs.', 'The simplified LCOE is below Arup’s £45.80/MWh. All expenditure is placed at commissioning here, while Arup includes development and construction periods. The published figure is a benchmark.']:y=para(y,s)
 y=head(y,'B    References and audit trail')
 for a,b in zip(refs,urls):
  y=para(y,a,104,9.4)
  if b:f.text(.075,y+.012,'Open government publication',fontsize=8,color=teal,url=b);y-=.024
 print('page3',y);save()
doc=fitz.open(d/'RQ3.pdf')
for p in doc:
 print('bounds',max(x[2] for x in p.get_text('blocks')),p.rect.width)
 p.get_pixmap(matrix=fitz.Matrix(.45,.45)).save('check'+str(p.number)+'.png')
doc.close()
(d/'Model.html').write_text("""<!doctype html><meta charset="utf-8"><title>RQ3 | Wind investment</title>
<style>body{max-width:840px;margin:5% auto;font:17px/1.6 system-ui;color:#15334b;padding:12px}label{display:inline-grid;width:45%;margin:1%}input{font:inherit;color:#0753ad;padding:6px}section{background:#e0f4f0;padding:18px}td{padding:4px 15px}button{padding:8px}</style>
<h1>RQ3 · 陆上风电投资测算</h1>2023 年不变英镑 · 单场 500 MW · 35 年运营 · 前 20 年双向差价结算
<form id="inputs"></form><button onclick="document.querySelector('form').reset();calc()">恢复基准</button>
<section id="out"></section><p>负的支持额表示项目返还差价。最低执行价按前 20 年使全期 NPV 为零反推。市场价高于度电成本时，无需支持即可满足回报要求。修改只影响此页面，报告和 CSV 保留基准值。</p>
<script>
let box=document.querySelector('form');
['市场捕获价 £/MWh','净容量因子 %','税前实际折现率 %','建设成本 £/kW','年运营成本 £/MW','假设执行价 £/MWh'].forEach((s,i)=>box.innerHTML+='<label>'+s+'<input type=number step=any value="'+[45,38.1,5.8,1588,40100,46.54378643896209][i]+'"></label>');
function calc(){let [p,c,r,i,o,k]=Array.from(box.elements,x=>x.valueAsNumber),out=document.querySelector('#out');
if([...box.elements].some(x=>!Number.isFinite(x.valueAsNumber))||c<=0||c>100||r<0||i<0||o<0){out.innerText='请填写有效数值，容量因子应在 0 到 100% 之间。';return}
let a=n=>r?(1-(1+r/100)**(-n))*100/r:n,e=4.38*c/100,I=i*.5,O=o/2000,L=(I/a(35)+O)/e,v=(p*e-O)*a(35)-I,s=(k-p)*e;
out.innerHTML='<b>单场结果 · 金额为百万英镑</b><table>'+[['初始投资',I],['年发电量 TWh',e],['年售电收入',p*e],['年运营净现金流',p*e-O],['无支持 NPV',v],['LCOE £/MWh',L],['盈亏平衡执行价 £/MWh',p-v/e/a(20)],['前20年每年净支持额',s],['有合约 NPV',v+s*a(20)],['20场无支持 NPV',20*v]].map(([s,x])=>'<tr><td>'+s+'</td><td>'+x.toFixed(3)+'</td></tr>').join('')+'</table>'}
box.oninput=calc;calc()</script>""",encoding='utf8')
(d/'README.txt').write_text("""先读 RQ3.pdf（前两页为英文正文，第三页为计算附录）。RQ3.md 可编辑，Figure_RQ3.pdf 可直接插入 Overleaf。
Model.html 用浏览器离线打开，蓝色数字可改。Cashflows.csv 为六个情景的年度现金流，执行价为空表示无支持，金额单位百万英镑。Sensitivity.csv 为单场敏感性测试，比例用小数。
20 个场址按统一成本放大，尚未验证逐场容量。35、45、55 均为假设实值电价。合约执行价由低价情景倒推，并非实际中标价。英国政府公开链接见 RQ3.md，成本报告见 Sources。
复算可将 build_rq3.py 放入空目录，安装 matplotlib 与 pymupdf 后运行 python build_rq3.py。原始报告仅在同目录或新建文件夹内存在时随包附上。""",encoding='utf8')
shutil.copy(__file__,d/'build_rq3.py')
with zipfile.ZipFile('RQ3_Wind.zip','w',zipfile.ZIP_DEFLATED) as z:
 for x in d.iterdir():z.write(x,x.name)
 for name in ['onshore-wind-and-solar-pv-cost-electricity-report-update-2024.pdf','electricity-generation-costs-report-2025.pdf','Wholesale-Electricity-Prices-Generation-Costs-and-Revenues-in-Great-Britain-From-2010-to-2025-Final.pdf','Techno-financial analysis of 100 % renewable electricity for the south west.pdf']:
  for path in [root/name,root/'新建文件夹'/name]:
   if path.exists():z.write(path,'Sources/'+name);break
with zipfile.ZipFile('RQ3_Wind.zip') as z:print(z.testzip(),len(z.namelist()),Path('RQ3_Wind.zip').stat().st_size)
