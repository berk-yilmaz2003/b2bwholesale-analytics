"""Generate the README graphic from monthly sales and margin-eligible sales."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
root = Path(__file__).resolve().parents[1]
m = pd.read_csv(root / 'results/monthly.csv')
order = pd.read_csv(root / 'results/products.csv').query("group == 'Labels / bulk order'").iloc[0]
cur = m[m.year==2025].copy()
prior = m[m.year==2024]
adjusted = cur.copy()
for col in ['sales','profit','matched_sales']:
    adjusted.loc[adjusted.month==3,col] -= order[col]
ink,green,orange,gray = '#163440','#02786a','#c45626','#98aeb7'
fig,axs = plt.subplots(2,1,figsize=(11,6.3),sharex=True)
fig.subplots_adjust(left=.085,right=.97,bottom=.11,top=.76,hspace=.38)
fig.text(.04,.91,'One order accounted for 90% of the increase in sales',color=ink,weight='bold',size=20)
fig.text(.04,.85,'Monthly performance   /   B2B office supplies',color=ink,size=12)
for pos,c,name in [(.57,gray,'2024'),(.67,green,'2025'),(.77,orange,'Bulk order in March')]:
    fig.text(pos,.85,'■',color=c,size=13)
    fig.text(pos+.021,.85,name,color=ink,size=10)
a,b=axs
a.bar(prior.month-.19,prior.sales,width=.36,color=gray)
a.bar(cur.month+.19,adjusted.sales,width=.36,color=green)
a.bar(3.19,order.sales,width=.36,bottom=adjusted.iloc[2].sales,color=orange)
a.text(3.65,22600,'€25,300 in sales\n€500 in gross profit',color=orange,weight='bold',va='center')
a.set_yticks([0,10000,20000,30000],['€0','€10k','€20k','€30k'])
for d,c in [(prior,gray),(cur,green)]:
    b.plot(d.month,100*d.profit/d.matched_sales,color=c,lw=2.4,marker='o',ms=5)
b.scatter(3,100*adjusted.iloc[2].profit/adjusted.iloc[2].matched_sales,s=65,color=orange,zorder=4)
b.text(4.95,17,'March excluding order · 23.1%',color=orange,fontsize=10,weight='bold',va='top')
b.text(3.27,5,'5.2% including order',color=green,fontsize=10,weight='bold',va='center')
b.set_yticks([0,10,20,30],['0%','10%','20%','30%'])
b.set_ylim(0,39)
b.set_xticks(range(1,13),'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())
for ax,title in zip(axs,['Revenue','Gross margin']):
    ax.set_title(title,loc='left',color=ink,weight='bold')
    ax.set_xlim(.5,12.5)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,colors=ink,pad=7)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#e4eaec')
fig.savefig(root/'figures/performance.png',dpi=155)
