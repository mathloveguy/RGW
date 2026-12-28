"""Price one hardware challenge. No temporal storage, no plant-cost claims."""
from pathlib import Path
from statistics import median
from collections import defaultdict
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'robust'))
from score_robust import stress,baseline,cards,read,MW,save
def records():
    original={(r['arm'],r['site'],r['k']):r for r in baseline()}
    path=HERE/'hardware.csv'
    for d,r in zip(read(path),stress(path),strict=True):
        tag=(r['arm'],r['site'],r['k'])
        b=original[tag]
        z={k:r[k] for k in ('arm','site','k','status','fault','rejected','last_h','cycles','dry')}
        if r['status']=='pass':
            kg=d['credit']*MW
            cold=d['cold_duty']/(3.6*kg)
            heat=r['heat']+cold*.0036
            body=r['kg_kg_y']
            a=d['type']<0
            depth=.012 if a else .001*float(cards()[int(r['arm'])]['depth_mm'])
            face=body*476*depth/1.05
            ratio=body/b['kg_kg_y']
            standby=d['cold_seconds']/d['n']
            cap=d['cold_worst']
            power=r['power']
            track=power+(d['track06']+d['gap_heat'])/(3.6*kg)+cold
            wall=3820/body+2250/face
            cheap=60/body+375/face
            cost=wall+.03*power+3.50*heat if a else cheap+.012*track
            z.update(kg_kg_y=body,kg_m2_y=face,recovery=r['recovery'],time_pct=100*d['cold_seconds']/31536000,
                delay_s=standby,max_delay_s=cap,purge_L_10g=10*d['cold_volume']/d['n'],
                purge_kWh=cold,heat=heat,power=power,track=track,
                primary=cost,base=b['subtotal'],movement=cost-b['subtotal'],yield_change_pct=100*(ratio-1),
                expensive=wall+.012*track,expensive30=wall+.030*track,
                mechanism=power-61.99102695/(.70 if a else .75)*d['delivered']/d['credit'])
            if not a:
                z['fixed']=cheap
                z['tariff5']=(5.-cheap)*1000/track;z['tariff4']=(4.-cheap)*1000/track
                for budget,p,reserve in ((5,4,1),(10,12,1),(19,12,1)):
                    gap=budget-reserve-cheap-.001*p*track
                    z[f'spare{budget}']=gap
                    z[f'USD_tpy{budget}']=gap/.075
                    z[f'USD_m2{budget}']=gap*face/75.
                    z[f'USD_m2_plate{budget}']=gap*face/75.*1.05*.002/(2*depth)
        yield z
def report(rows):
    g=defaultdict(list)
    for d in rows:g[d['arm']].append(d)
    for a,allr in g.items():
        ok=[d for d in allr if d['status']=='pass']
        z=dict(arm=a,passed=len(ok),records=len(allr),rejects=sum(d['rejected'] for d in allr))
        if ok:
            for k,v in ok[0].items():
                if type(v) in (int,float):
                    r=[x[k] for x in ok]
                    for fn in (min,median,max):z[k+'_'+fn.__name__]=fn(r)
        yield z
def contrasts(rows):
    g=defaultdict(dict)
    for r in rows:g[r['site'],r['k']][r['arm']]=r
    for (site,k),h in g.items():
        z=dict(site=site,k=k)
        for a,b in [('single','split'),('7269','218')]:
            x,y=h[a],h[b]
            if x['status']==y['status']=='pass':
                for key in ('primary','expensive','expensive30'):
                    z[a+'_minus_'+b+'_'+key]=x[key]-y[key]
        yield z
if __name__=='__main__':
    r=list(records())
    save(HERE/'quotes.csv',r)
    save(HERE/'bounds.csv',list(report(r)))
    save(HERE/'comparisons.csv',list(contrasts(r)))
