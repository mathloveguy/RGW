"""Summarize without adding snapshots to form tonnes or annual income."""
import csv
import sys
from statistics import mean

with open('replay.csv') as f:
    data=list(csv.DictReader(f))
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['reading','visits','rule','period','cutoffs','mean_panel_scfm','mean_shortfall_share_pct','mean_oracle_share_pct','wins_vs_reference','missing'])
for method in ('first','median'):
    for k in (5,10,20):
        selected=[r for r in data if r['reading']==method and int(r['budget'])==k]
        for rule in ('reference','latest_drop','average_drop','two_visit','peer_adjusted'):
            for period,n in [('all',13),('last_six',6)]:
                rows=[r for r in selected if r['rule']==rule][-n:]
                control=[float(r['next_shortfall_scfm']) for r in selected if r['rule']=='reference'][-n:]
                assert len(rows)==len(control)==n
                totals=[float(x['next_shortfall_scfm']) for x in rows]
                def ratio(key):
                    return round(mean(100*v/float(r[key]) for r,v in zip(rows,totals)),2)
                out.writerow([method,k,rule,period,n,round(mean(totals),3),
                  ratio('group_shortfall_scfm'),ratio('ideal_top_scfm'),
                  sum(v>b for v,b in zip(totals,control)),sum(int(r['missing_selected']) for r in rows)])
