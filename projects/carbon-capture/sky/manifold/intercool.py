"""Replace only the hot-vacuum bill. Keep each compared calendar's actual delivery."""
from phase import HERE,table,save
from pathlib import Path
import csv,sys
from collections import defaultdict
from statistics import median
sys.path.insert(0,str(HERE.parent/'thermal'))
from summary import read,MW
REGIMES=('four','six','loss','warm')
def offers(path):
    for d,x in zip(read(path),table_str('costs.csv'),strict=True):
        assert d['site']==x['site'] and d['rate']==float(x['k'])
        assert d['n']==float(x['n']) and d['fault']==0 and x['status']=='pass'
        assert abs(d['credit']/d['feed']-float(x['recovery']))<1.e-8
        A=d['type']<0
        mass=d['credit']*MW
        t=.030 if A else .012
        base=d['base_wet']/(mass*3.6)
        original=base/(.60 if A else .70)
        assert 0<=d['base_wet']<=d['vacuum']
        for kind in REGIMES:
            def val(f):return d[kind+'_'+f]
            assert abs(val('wet')-d['W'])<.0001
            k=val('energy')/(mass*3.6)
            subtotal=float(x['primary'])+t*(k-original)
            yield dict(bed=x['bed'],site=x['site'],mode=x['model'],rate=d['rate'],case=kind,bill=subtotal,
                kWh=k,ideal=base,power_replaced=original,effective=base/k,peak_C=val('Tmax'),
                high_m3_t=val('high')*1000/mass,low_m3_t=val('low')*1000/mass,
                high_L_min=val('highpeak'),low_L_min=val('lowpeak'),
                condensed_pct=100*val('liquid')/val('wet'),USD_m2_factor=float(x['CO2_kg_m2'])/75.)
def table_str(name):
    with (HERE.parent/'choice'/name).open() as f:yield from csv.DictReader(f)
def compare(rows):
    grouped=defaultdict(dict)
    for d in rows:grouped[d['bed'],d['site'],d['rate'],d['case']][d['mode']]=d
    for (b,site,k,h),g in grouped.items():
        v=g['split']
        for rival in ('single','large'):
            c=g[rival]
            diff=c['bill']-v['bill']
            price=.03 if b=='A' else .012
            # Minimum split eta_is with fixed 92% motor and unchanged stages and efficiencies on the rival.
            # Ideal gas enthalpy work scales as 1/eta when the inlet is reset at each stage.
            spend=price*v['kWh']
            threshold=.72*spend/(spend+diff) if spend+diff>0 else None
            yield dict(bed=b,site=site,k=k,case=h,control=rival,delta=diff,
                       capital=v['USD_m2_factor']*diff,electric_saving=c['kWh']-v['kWh'],
                       eta_min=threshold,Tmax=v['peak_C'],high_L_min=v['high_L_min'],low_L_min=v['low_L_min'])
def summarized(pairs):
    g=defaultdict(list)
    for d in pairs:g[d['bed'],d['case'],d['control']].append(d)
    for (b,case,r),h in g.items():
        yield dict(bed=b,case=case,ref=r,n=len(h),wins=sum(d['delta']>0 for d in h),
                   minimum=min(d['delta'] for d in h),median=median(d['delta'] for d in h),
                   capital=min(d['capital'] for d in h),Tmax=max(d['Tmax'] for d in h),
                   high_L_min=max(d['high_L_min'] for d in h),low_L_min=max(d['low_L_min'] for d in h),
                   worst_eta=max(d['eta_min'] for d in h) if all(d['eta_min'] for d in h) else None)
if __name__=='__main__':
    rows=list(offers(HERE/'intercool.csv'))
    pairs=list(compare(rows))
    save('offers.csv',rows);save('effects.csv',pairs);save('summary.csv',list(summarized(pairs)))
