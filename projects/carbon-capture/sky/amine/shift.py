"""Compare a warm preliminary draw to sealed heating using matched weather cells."""
from pathlib import Path
from collections import Counter,defaultdict
import csv, math, statistics,sys
from score import MW, BASE, RESEARCH, YR,DENSE,DENS,CRF,save
HERE=Path(__file__).resolve().parent


def metrics(d,grade=1.,lines=3,p=BASE):
    w=['','one','two','three'][lines]
    m=d['Y']*MW
    h=d['high'+str(lines)]/(1000*m)
    a=d['ext'+str(lines)]/(1000*m)
    low=max(0.,a-h)
    fw=d['fan']/(m*3.6)
    pw=d[w]/(m*3.6*p.pump)
    dw=DENSE/p.dense
    money=(fw+pw+dw)*p.elec*.001
    time=d['hours']+p.turnaround
    ton=m*YR/(1000*time)
    depth=.012 if d['design']=='A' else .010
    fixed=(p.resin/p.years+CRF*p.installed/(depth*DENS))/ton
    return dict(Y=d['Y'],water=d['molW'],warm_Y=d['Y_mid'],warm_water=d['molW_mid'],
               peak_kPa=d['pmax'],air_hours=d['hours'],capture=d['recovery'],
               high=h,low=low,external=a,fan=fw,pump=pw,dense=dw,
               electricity=money,heat=h*p.heat+low*grade,fixed=fixed,
               cycle_h=time,subtotal=money+h*p.heat+low*grade+fixed)


def diff(base,d,grade=1.,lines=3,p=BASE):
    a,b=(metrics(t,grade,lines,p) for t in [base,d])
    gain=a['subtotal']-b['subtotal']
    extra=b['low']-a['low']
    return dict(saved_USD=gain,high_saved_GJ=a['high']-b['high'],
               low_added_GJ=extra,added_pump_kWh=b['pump']-a['pump'],
               added_mins_max=gain*b['cycle_h']*60./b['fixed'],
               parity_low_price=(grade+gain/extra if extra>1.e-6 else None),
               gain_uniform_USD=gain-extra*(p.heat-grade))


def parse(path):
    with open(path) as f:
        for d in csv.DictReader(f):
            name=d.pop('design')
            yield dict(design=name,**{k:float(x) for k,x in d.items() if x is not None})


def summarise(path,dest):
    refs={}
    groups=defaultdict(list)
    central=[]
    candidates=[]
    for d in parse(path):
        n=d['design']
        v,t,a,p,m=(d[k] for k in ('v','T','a','p1','mid'))
        key=(n,v,t,a)
        if p==0:refs[key]=d
        r=refs[key]
        if t==25 and a==.5 and not d['fault'] and (p==0 or (m==65 and p in (3,5,8,10,12))):
            for i in [1,2,3]:
                central.append(dict(design=n,model=int(v),mid=m,cut=p,headers=i,
                              **metrics(d,lines=i),**diff(r,d,lines=i)))
        if p==0:continue
        groups[n,m,p].append((d,r))
        if not r['fault'] and not d['fault'] and m==65 and p==(3 if n=='A' else 10):
            candidates.append(dict(design=n,model=int(v),T_C=t,RH=a,triggered=int(d['split']),
                              **metrics(d),**diff(r,d)))
    assert len(refs)==200 and all(len(c)==100 for c in groups.values())
    scores=[]
    for (n,m,p),rows in sorted(groups.items()):
        ok=[(d,r) for d,r in rows if not d['fault'] and not r['fault']]
        valid=[(d,r) for d,r in ok if d['split']]
        dx=[diff(r,d) for d,r in valid]
        gains=[x['saved_USD'] for x in dx]
        # When either setting fails do not book a gain, even if the comparison
        # setting would have run. Report losses of coverage separately.
        scores.append(dict(design=n,mid=m,cut=p,paired=len(ok),triggered=len(valid),
            lost=sum(1 for d,r in rows if d['fault'] and not r['fault']),
            positive=sum(g>0. for g in gains),mean_USD_all=sum(gains)/len(rows),
            median_USD_triggered=statistics.median(gains) if gains else None,
            worst_USD_triggered=min(gains) if gains else None,
            positive_same_price=sum(x['gain_uniform_USD']>0 for x in dx),
            mean_USD_same_price=sum(x['gain_uniform_USD'] for x in dx)/len(rows)))
    save(dest/'shift_center.csv',central)
    save(dest/'shift_controls.csv',scores)
    save(dest/'shift_65.csv',candidates)


if __name__=='__main__':
    summarise(sys.argv[1],HERE)
