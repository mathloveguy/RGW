"""One bed thickness across adverse states. No free external heat."""
import csv,sys
from pathlib import Path
from collections import Counter
from space import HERE,NAMES
sys.path.insert(0,str(HERE.parent/'amine'))
from score import DENSE,CRF,DENS,BASE,RESEARCH,save
def load(a,b):
    source={}
    for line in Path(a).read_text().splitlines():
        d=dict(zip(NAMES,map(float,line.split())))
        source[int(d['recipe'])]=(d,{},line)
    with Path(b).open() as f:
        for row in csv.DictReader(f):
            d={k:float(v) for k,v in row.items() if v}
            source[int(d['recipe'])][1][int(d['stress'])]=d
    return source
def ledger(d,L,kind='uniform',p=RESEARCH,eta=.50):
    F=1000./d['kg']
    z=L/.008
    face=p.installed*CRF*F/(DENS*L)
    media=p.resin*F/p.years
    fan=F*(d['fan']+d['linear']*z*z+d['quad']*z**3)
    vacuum=F*d['release']/p.pump
    dense=DENSE/p.dense
    thermal=F*d[kind]*.50/eta
    electric=fan+vacuum+dense+thermal
    net=F*d['net_GJ']
    return dict(stress=d['stress'],annual_kg=d['kg'],water_kg_kg=d['water']/d['kg'],
            dry=d['dry'],rec=d['recovery'],hot_GJ_t=F*d['hold_GJ'],net_GJ_t=net,
            fan=fan,vacuum=vacuum,dense=dense,pump_heat=thermal,kWh_t=electric,
            area=face,resin=media,standing=face+media,
            at_12=face+media+.012*electric,at_30=face+media+.030*electric,
            peak_W10=d['peak_W'],peak_L_min10=d['peak_L_min'])
def maxloc(fun):
    a=.006;b=.030
    for j in range(36):
        x=(2*a+b)/3.;y=(a+2*b)/3.
        if fun(x)>fun(y):b=y
        else:a=x
    return max([.006,.030,.5*(a+b)],key=fun)

def price(blocks,kind='uniform',p=RESEARCH,eta=.50,goal=5.,reserve=0.,at=None):
    def margin(i,L):
        a=ledger(blocks[i],L,kind,p,eta)
        room=goal-reserve-a['standing']
        if at is not None:return room-at*.001*a['kWh_t']
        return 1000.*room/a['kWh_t'] if room>=0. else room*1000.
    def score(L):return min(margin(i,L) for i in (0,1))
    thickness=maxloc(score)
    worst=min((0,1),key=lambda i:margin(i,thickness))
    return dict(eta=eta,method=kind,prices=p.name,goal=goal,reserve=reserve,
           opt=at or 'ceiling',depth_mm=thickness*1000,
           value=score(thickness) if at is not None or score(thickness)>=0 else None,
           **ledger(blocks[worst],thickness,kind,p,eta))

def rank(source,folder):
    rows=[]; valid={}; reject=Counter()
    for i,(a,g,line) in source.items():
        if 1 not in g or (not g[1]['code'] and 0 not in g):raise ValueError('incomplete')
        if any(x['code'] for x in g.values()):
            x=next(x for x in g.values() if x['code'])
            reject[x['stress'],x['code']]+=1
            continue
        if max(d['balance'] for d in g.values())>1e-6:raise ValueError('closure')
        valid[i]=(a,g,line)
        rows.append(dict(**a,**price(g)))
    save(folder/'outcomes.csv',[dict(stress=k[0],first_failure=k[1],rejected=n)
                      for k,n in sorted(reject.items())])
    ordered=sorted(rows,key=lambda d:d['value'] or 0.,reverse=True)
    save(folder/'admitted.csv',ordered)
    if not ordered: raise ValueError('no complete design')
    leader=int(ordered[0]['recipe'])
    cases=[]; examples=[]
    for p,kind,eta,goal,reserve,at in [
           (RESEARCH,'uniform',.5,5,0,None),(RESEARCH,'graded',.5,5,0,None),
           (RESEARCH,'no_recovery',.5,5,0,None),(RESEARCH,'uniform',.4,5,0,None),
           (RESEARCH,'uniform',.6,5,0,None),(RESEARCH,'uniform',.5,5,1,None),
           (RESEARCH,'uniform',.5,1.13,0,None),(RESEARCH,'uniform',.5,19,0,None),
           (RESEARCH,'uniform',.5,5,0,12),(RESEARCH,'uniform',.5,5,0,30),
           (BASE,'no_recovery',.5,5,0,30)]:
        prices=[dict(recipe=i,**price(g,kind,p,eta,goal,reserve,at))
                for i,(a,g,line) in valid.items()]
        best=max(prices,key=lambda r:r['value'] if r['value'] is not None else -1e10)
        cases.append(best)
        examples.append(next(d for d in prices if d['recipe']==leader))
    save(folder/'best.csv',cases)
    save(folder/'unchanged_material.csv',examples)
    return leader
def replay(source,folder):
    rows=[]
    for i,(a,g,line) in source.items():
        if len(g)!=2 or any(d['code'] for d in g.values()):raise ValueError('failed refinement')
        with (folder/'admitted.csv').open() as f: L=float(next(csv.DictReader(f))['depth_mm'])/1000.
        for j in [0,1]:
            for kind in ['uniform','graded','no_recovery']:
                rows.append(dict(recipe=i,depth_mm=1000*L,billing=kind,**ledger(g[j],L,kind)))
    save(folder/'detail.csv',rows)
if __name__=='__main__':
    R=Path(sys.argv[1])
    if len(sys.argv)<3:
        raw=load(R/'electric.in',R/'electric.csv')
        j=rank(raw,HERE)
        (R/'confirm.in').write_text(raw[j][2]+'\n')
    else:replay(load(R/'confirm.in',R/'refine.csv'),HERE)
