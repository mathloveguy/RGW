"""Compare annual cost with a lower requirement on purchased heating capacity."""
from pathlib import Path
import csv
from collections import defaultdict
from statistics import median
ROOT=Path(__file__).resolve().parent.parent
FX=1.0534
REF=200*FX
MW=.0440095
def read(name):
    with (ROOT/name).open() as f:yield from csv.DictReader(f)
def dump(name,r):
    with (ROOT/'purchase'/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for x in r for k in x)),lineterminator='\n')
        w.writeheader()
        for x in r:w.writerow({k:format(v,'.10g') if type(v)==float else v for k,v in x.items()})
def duty(d):
    return (float(d['warm'])+float(d['hold']))/(3.6*MW*float(d['credit']))
def make(tag,arm,d,energy,base,track="track06"):
    q=duty(d);x=q/7884
    power=float(d[track])/(3.6*MW*float(d['credit']))
    resistance=energy-power+q
    assert power<q
    z=dict(case=tag,arm=arm,site=d['site'],k=float(d['rate']),E=energy,fixed=base,heat=q,
           COP_heat=q/power,resistance=resistance,crossover_MWh=1000*.075*REF*x/(q-power),kW_tpy=x,annual_HP_low=.075*REF*x,annual_HP_high=.075*REF*1.5*x)
    for t,p,res in ((5,4,0),(5,4,1),(5,12,0),(10,12,1),(19,12,1),(19,30,0)):
        key=f'B{t}_P{p}_R{res}'
        room=t-res-base-.001*p*energy
        z[key+'_max_USD_kW']=room/(.075*x)
    for p in (0,4,12,30):
        z[f'low_{p}']=base+.001*p*energy+z['annual_HP_low']
        z[f'high_{p}']=base+.001*p*energy+z['annual_HP_high']
    z['price5_resistance']=(5-base)*1000/resistance
    z['price4_resistance']=(4-base)*1000/resistance
    z['resistance4']=base+.004*resistance
    z['price5_HP']=(5-base-z['annual_HP_low'])*1000/energy
    z['price19_HP']=(19-base-z['annual_HP_low'])*1000/energy
    return z
def rows(with_skin=True):
    for x,r in zip(read('materials/histories.csv'),read('materials/seasons.csv'),strict=True):
        if r['high']=='6':
            yield make('base',r['recipe'],x,float(r['total']),float(r['standing']))
    for tag in ('matched','impaired'):
        bills=(x for x in read('robust/results.csv') if x['case']==tag)
        for d,r in zip(read('robust/'+tag+'.csv'),bills,strict=True):
            if r['arm'] in ('7269','218') and r['status']=='pass':
                assert r['site']==d['site'] and float(r['k'])==float(d['rate'])
                yield make(tag,r['arm'],d,float(r['track']),float(r['subtotal'])-.012*float(r['track']))
    for tag,name,cost in [('hardware','assembled/hardware.csv','assembled/quotes.csv'),
                          ('foil','foil/foil.csv','foil/quotes.csv'),
                          ('joint','foil/jointfoil.csv','foil/joint_quotes.csv')]:
        bills=(r for r in read(cost) if r.get('installed','1.2')=='1.2')
        for d,r in zip(read(name),bills,strict=True):
            if r['arm'] not in ('7269','218'):continue
            assert r['site']==d['site'] and float(r['k'])==float(d['rate'])
            energy=float(r.get('track') or r['total'])
            base=float(r['primary'])-.012*energy
            yield make(tag,r['arm'],d,energy,base,'track06' if tag=='hardware' else 'track12')
    if with_skin:
        charges=defaultdict(list)
        for r in read('skin/ledger.csv'):charges[int(r['arm']),r['site'],float(r['k'])].append(r)
        for j,d in enumerate(read('skin/skin.csv')):
            i=7269 if j<16 else 218
            pack=charges[i,d['site'],float(d['rate'])]
            assert len(pack)==4
            for r in pack:
                if r['status']=='pass':
                    yield make('light_'+r['meter'],i,d,float(r['total'])+float(r['comp_adjust']),float(r['fixed']),r['meter'])
def summary(data):
    groups=defaultdict(list)
    for r in data:groups[r['case'],r['arm']].append(r)
    for (tag,i),r in groups.items():
        z=dict(case=tag,arm=i,passed=len(r))
        if len(r)==16:
            for k in list(r[0])[4:]:
                v=[t[k] for t in r]
                for f in (min,median,max):z[k+'_'+f.__name__]=f(v)
        yield z
if __name__=='__main__':
    data=list(rows())
    dump('allowance.csv',data);dump('envelope.csv',list(summary(data)))
