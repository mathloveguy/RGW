"""Reprice the paired weather search. Use training climates only to choose settings."""
import csv, math, sys
from dataclasses import dataclass,replace
from pathlib import Path
from collections import Counter
from design import pairs,GRID

HERE=Path(__file__).resolve().parent
MW=.0440095
YR=8760.*.9
DENS=476.
CRF=.075
MAXP=250.
LEVELS=['one','two','three','var']


@dataclass(frozen=True)
class Prices:
    name:str='engineering'
    elec:float=30.
    heat:float=3.50
    fraction:float=.50
    pump:float=.60
    dense:float=.70
    turnaround:float=.75
    resin:float=7.64
    years:float=2.
    installed:float=30.
    area_extra:float=0.


BASE=Prices()
RESEARCH=Prices('stretch',30.,1.,.80,.70,.75,.50,.30,5.,5.)
RAW=replace(BASE,name='energy',installed=0.,resin=0.,fraction=0.)
SCENARIOS=(BASE,RESEARCH,RAW)
# All pricing assumptions are in USD, no escalation or discount on resin stock.
# 25 C intercooled reference for delivery work in the design grid.
DENSE=61.99102695


def num(d):
    return {k:float(v) for k,v in d.items() if v is not None}


def gate(d):
    code=int(d['fault'])
    if code: return 'solver_'+str(code)
    if d['wAds']>=13.75:return 'uncertified_water'
    if d['peak_C']>65.:return 'peak_above_65'
    if d['closed_kPa']>MAXP or d['closed_c_kPa']>100:return 'outside_pressure'
    if d['purity']<.995:return 'dry_spec'
    if d['Y']-d['error'] < .745*d['feed']:return 'carbon_balance'
    if d['Q_kJ']<d['sensible_kJ'] or d['fan_lin']<0:return 'energy'
    return 'accepted'


def components(d,p):
    # Positive, dry CO2 sold point equivalent. Price drying and polishing separately.
    mass=d['Y']*MW
    tpa=YR*mass/1000./(d['hours']+p.turnaround)
    z=mass*3.6
    f0=(d['fan_kJ']-d['fan_lin']-d['fan_quad'])/z
    l=d['fan_lin']/z
    q=d['fan_quad']/z
    release=[d[x+'_kJ']/z/p.pump for x in LEVELS]
    h=(d['Q_kJ']-d['sensible_kJ']*p.fraction)/(mass*1000.)
    return (tpa,f0,l,q,h,*release)


def group(data,p):
    # Equal duration of 25 artificial conditions per material assumption.
    good=[components(d,p) for d in data if d['status']=='accepted']
    if not good:return None
    n=len(data)
    total=sum(row[0] for row in good)
    av=[sum(r[0]*r[j] for r in good)/total for j in range(1,len(good[0]))]
    return [total/n,len(good)/n,*av]


def ledger(g,p,level,L):
    rate,coverage,f0,l,q,h,*cuts=g
    z=L/.010
    fan=f0+l*z*z+q*z**3
    sep=cuts[LEVELS.index(level)]
    dense=DENSE/p.dense
    electric=(fan+sep+dense)*p.elec*.001
    heat=h*p.heat
    resin=p.resin/p.years/rate
    area=CRF*(p.installed+p.area_extra)/(DENS*L*rate)
    return dict(coverage=coverage,annual_kg_kg=rate*1000,fan_kWh=fan,release_kWh=sep,
                dense_kWh=dense,heat_GJ=h,electric=electric,heat=heat,resin=resin,
                area=area,utility=electric+heat,subtotal=electric+heat+resin+area)


def robust(gs,p,level):
    # All variants use the same physical depth. Cost is a maximum of convex
    # functions of depth. Minimize over the same [6,30] mm range for all.
    def cost(L):
        return max(ledger(g,p,level,L)['subtotal'] for g in gs)
    lo,hi=.006,.030
    if p.installed+p.area_extra>0:
        for _ in range(35):
            a=(2*lo+hi)/3
            b=(lo+2*hi)/3
            if cost(a)<cost(b):hi=b
            else:lo=a
    else: hi=lo
    L=.5*(lo+hi)
    v=max(range(len(gs)),key=lambda j:ledger(gs[j],p,level,L)['subtotal'])
    d=ledger(gs[v],p,level,L)
    return dict(depth_mm=L*1000,worst=v,min_coverage=min(g[1] for g in gs),**d)


def save(path,rows):
    rows=list(rows)
    if not rows:return
    with Path(path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for d in rows:
            w.writerow({k:f'{x:.10g}' if type(x)==float else x for k,x in d.items()})


def process(path,limit=None):
    counts=Counter()
    winners={}
    records=[]
    with open(path) as f:
        it=csv.DictReader(f)
        for j,s,hot,end,factor,turn in pairs():
            if limit is not None and j>=limit:break
            data=[]
            for g,(t,rh) in enumerate(GRID):
                for v in range(4):
                    d=num(next(it))
                    assert int(d['id'])==j*100+4*g+v
                    status=gate(d)
                    counts[status]+=1
                    data.append(dict(model=v,T_C=t,RH=rh,status=status,**d))
            for p in SCENARIOS:
                gs=[group(data[v::4],p) for v in range(4)]
                if any(g is None or g[1]<.8 for g in gs):continue
                for level in ['one','three','var']:
                    result=robust(gs,p,level)
                    control='fixed' if not (j%2) else 'throttle'
                    info=dict(case=p.name,header=level,control=control,design=j,
                              ratio_s_inv=s,hot_C=hot,end_kPa=end,late=factor,trigger=turn,
                              **result)
                    key=(p.name,level,control)
                    records.append(info)
                    if key not in winners or info['subtotal']<winners[key][0]['subtotal']:
                        winners[key]=info,data
        if limit is None:assert next(it,None) is None
    return counts,winners,records
def report(path,dest):
    counts,winners,records=process(path)
    save(dest/'cases.csv', [dict(classification=k,runs=n) for k,n in sorted(counts.items())])
    save(dest/'selection.csv',[a[0] for _,a in sorted(winners.items())])
    ratecards=[]
    full=[]
    for p in SCENARIOS:
        for control in ('fixed','throttle'):
            a,data=winners[(p.name,'three',control)]
            for v in range(4):
                g=group(data[v::4],p)
                for level in LEVELS:
                    d=ledger(g,p,level,a['depth_mm']/1000.)
                    ratecards.append(dict(case=p.name,control=control,model=v,design=a['design'],
                                          level=level,**d))
            if p.name=='stretch' and control=='throttle':full=data
    save(dest/'same_bed.csv',ratecards)
    keys=sorted(set().union(*full))
    save(dest/'selected_grid.csv',[{k:d.get(k,'') for k in keys} for d in full])
    # Avoid distributing machine-sized trajectories while keeping the ranking.
    picks=[]
    for key in sorted(winners):
        k=[r for r in records if (r['case'],r['header'],r['control'])==key]
        picks.extend(sorted(k,key=lambda r:r['subtotal'])[:5])
    save(dest/'shortlist.csv',picks)


if __name__=='__main__':
    report(Path(sys.argv[1]),HERE if len(sys.argv)==2 else Path(sys.argv[2]))
