"""Thermal and pressure hardware targets for finite-time regeneration."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median
import csv,sys
from plan import cases
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'amine'))
from score import DENS,MW,DENSE,YR,CRF,BASE,RESEARCH,save

TYPE={-1:'A',-2:'B',1:'7258 half',2:'7258 wetter'}
def price(d):
    p=RESEARCH if d['type']>0 else BASE
    mass=d['product']*MW
    factor=3.6*mass
    t=p.turnaround*(2.+d['scale'])/3.
    q=YR*mass/(1000.*(d['air_h']+t))
    L=.008 if d['type']>0 else (.012 if d['type']==-1 else .010)
    area=p.installed*CRF/(q*DENS*L)
    medium=p.resin/(q*p.years)
    w=(d['fan_kJ']+(d['purge_kJ']+d['ideal_two'])/p.pump)/factor+DENSE/p.dense
    h=(d['warm_kJ']+d['Q_kJ']+d['negative_kJ']-d['sensible_kJ']*p.fraction)/(1000.*mass)
    choice=w*p.elec*.001+h*p.heat+medium+area
    return dict(contact_h=d['air_h'],turn_h=t,kg_kg_y=q*1000.,mol_kg=d['product'],
                water_mol=d['water'],carbon_early=d['early_C']/d['product'],
                heat_GJ=h,power_kWh=w,subtotal=choice,
                low_tariff=w*.012+h*.40+medium+area if d['type']>0 else None,
                upstream_one=(d['ideal_one']+d['purge_kJ'])/factor,
                upstream_two=(d['ideal_two']+d['purge_kJ'])/factor,
                same_trajectory_kWh_saved=(d['ideal_one']-d['ideal_two'])/factor/p.pump,
                one_suction_L_10g=d['pump_m3']*10.,two_suction_L_10g=d['split_m3']*10.,
                peak_suction_L_min_10g=d['peak_two_Lps']*.6,peak_W_10g=d['peak_Wkg']*.01,
                preheat_avg_W_10g=d['warm_kJ']*10./(1200*p.turnaround),
                minimum_UA_W_K_10g=d['peak_Wkg']*.01/8.,
                terminal_kPa=d['final_kPa'],end_carbon=d['final_C'],end_water=d['final_W'])
def score(d):
    typ=d['type']
    sec=(600 if typ>0 else 900)*d['scale']
    out=dict(id=d['id'],design=TYPE[typ],T=d['T'],RH=d['RH'],rate=d['k'],speed=d['speed'],
             scale=d['scale'],margin=d['margin'],early_fraction=d['early_s']/sec,early_s=d['early_s'])
    if d['fault']:return dict(**out,status='fault '+str(int(d['fault'])))
    q=d['product']/(d['product']+d['inert'])
    r=(d['product']-d['error'])/d['feed']
    out.update(status='dry purity' if q<.995 else ('recovery' if r<.745 else 'pass'),
               recovery=r,dry=q,**price(d))
    return out
def read(path):
    with path.open() as f:
        for row in csv.DictReader(f):
            yield {k:float(v) for k,v in row.items() if v}

def write(name,rows,dir=HERE):
    fields=list(dict.fromkeys(k for row in rows for k in row))
    save(dir/(name+'.csv'),[{k:d.get(k) for k in fields} for d in rows])
def report(path,folder):
    records=list(map(score,read(path)))
    if folder==HERE:assert len(records)==len(list(cases()))
    by=defaultdict(dict)
    for d in records:
        key=tuple(d[x] for x in ('design','rate','speed','scale','margin','T','RH'))
        by[key][d['early_fraction']]=d
    example=[]; compare=[];count=Counter()
    for k,g in by.items():
        i,r,s,a,b,t,h=k
        if len(g)!=6:continue
        z=g[0.]
        for f,x in g.items():
            status='paired' if z['status']==x['status']=='pass' else (
                   'lost' if z['status']=='pass' else 'gained' if x['status']=='pass' else 'neither')
            count[(i,x['status'])]+=1
            if (t,h,a,b,s)==(25.,.5,1.,.05,3.):example.append(x)
            if f==0.:continue
            meta=dict(design=i,rate=r,speed=s,scale=a,margin=b,early_fraction=f,T=t,RH=h,
                      pair=status,baseline=z['status'],trial=x['status'])
            if status=='paired':
                meta.update(benefit=z['subtotal']-x['subtotal'],
                  kWh_diff=z['power_kWh']-x['power_kWh'],
                  productivity_pct=100.*(x['kg_kg_y']/z['kg_kg_y']-1),
                  peak_W=x['peak_W_10g'],peak_L_min=x['peak_suction_L_min_10g'],
                  priced=x['subtotal'],conditional=x['low_tariff'])
            compare.append(meta)
    write('central',example,folder)
    write('exclusions',[dict(design=k[0],result=k[1],n=n) for k,n in sorted(count.items())],folder)
    groups=defaultdict(list)
    for x in compare:
        key=tuple(x[k] for k in ('design','rate','speed','scale','margin','early_fraction'))
        groups[key].append(x)
    stats=[]
    for k,l in groups.items():
        i,r,s,a,b,f=k
        n=Counter(x['pair'] for x in l)
        matched=[x for x in l if x['pair']=='paired']
        row=dict(design=i,rate=r,speed=s,scale=a,margin=b,early_fraction=f,
            matched=n['paired'],gained=n['gained'],lost=n['lost'],failed=n['neither'],
            wins=sum(x['benefit']>0 for x in matched))
        if matched:
            row.update(worst_gain=min(x['benefit'] for x in matched),
               median_gain=median(x['benefit'] for x in matched),
               median_power_saved=median(x['kWh_diff'] for x in matched),
               worst_change_pct=min(x['productivity_pct'] for x in matched),
               peak_W=max(x['peak_W'] for x in matched),
               peak_L_min=max(x['peak_L_min'] for x in matched),
               max_price=max(x['priced'] for x in matched),
               max_low=max(x['conditional'] for x in matched) if i not in ('A','B') else None)
        stats.append(row)
    write('paired',stats,folder)
    write('primary',[x for x in compare if x['scale']==1 and x['margin']==.05
               and x['early_fraction']==.6 and x['speed']==3. and x['rate']==.01],folder)
if __name__=='__main__':report(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE)
