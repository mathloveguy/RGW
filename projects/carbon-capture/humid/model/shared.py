"""Price relaxation for shared cooling under specified media and thermal constraints."""
import csv
from math import ceil, log, log1p, sqrt
from bound import (HERE, EXTRA, LABOR, K, M, ANNUITY, HEAT, STEAM, POWER, charge, pressure,
                   SPEC, MASS, R, FEED_DUTY, DENSE, AUX, COOLING_DUTY, MAX_GAS, MEAN)
from staged import split

def lower(step=.25, count=12, z=.0352, gamma=143.1, price=500., phi=.8,
          net=FEED_DUTY+DENSE, drive=.8, min_approach=True):
    """As in bound.py. Enforce finite thermal contact and the stated cycling water load."""
    cool=AUX/COOLING_DUTY
    cap=MASS*1.5
    sales=price*ANNUITY*(1+EXTRA)
    inventory=sum(charge(1000./gamma,SPEC).values())
    react=sales+inventory
    link=cap*(sales+2*inventory)
    mean=split(count,95,0.,True)[0]/95 if count else MEAN
    best=None
    for p in range(1,70):
        b=pressure(p+1,SPEC)
        base=LABOR+b['power']+b['compression']*(1+EXTRA)+cool*(net+.0036*POWER[p+1])
        lift=R*(log(phi*p/(drive*drive))+mean)
        for j in range(ceil(35/step)):
            a=30+j*step
            cold=min(65.,a+step)-30
            for k in range(ceil(61.04/step)):
                t=90+k*step
                hot=151.04-t
                span=t-30-cold
                h=lift/(1/(273.15+a)-1/(273.15+min(151.04,t+step)))+47*z
                rx=h/M
                if rx>=STEAM+MAX_GAS:
                    continue
                s=1.5*span/(M*2.42)
                fixed=base+react*K*h*(1/hot+1/cold)+cool*rx
                # log(1+v x) >= v log(1+x) on v in [0,1].
                slope=cool*s
                if min_approach:
                    slope+=cap*react*(log1p(span/hot)+log1p(span/cold))
                end=min(1.,(STEAM+MAX_GAS-rx)/s)
                kink=(STEAM-rx)/s
                candidates=[end,min(end,sqrt(link/slope)),min(end,sqrt(link/(slope+s*HEAT)))]
                if 0<kink<end:
                    candidates.append(kink)
                value,v=min((fixed+link*(1/r-1)+r*slope+HEAT*max(0.,rx+r*s-STEAM),r)
                           for r in candidates)
                if best is None or value<best[0]:
                    best=(value,p,a,t,v,h)
    return dict(floor=best[0],p_lo=best[1],cold_lo=best[2],hot_lo=best[3],
                unrecovered=best[4],kJ_mol=best[5],mean=mean)


def tests():
    yield '12_sections',{}
    yield '5_sections',dict(count=5)
    yield 'infinite_sections',dict(count=0)
    yield 'dry_12',dict(z=0.)
    yield 'no_feed_cooling',dict(net=DENSE)
    yield 'no_trim_charge',dict(min_approach=False)
    yield 'higher_fugacity',dict(phi=.88)
    yield 'smaller_margin',dict(drive=.90)
    yield 'stronger_transfer',dict(gamma=286.2)
    yield 'cheaper_exchanger',dict(price=250.)
    yield 'one_eighth',dict(step=.125)


if __name__=='__main__':
    with (HERE/'shared.csv').open('w',newline='') as f:
        for i,(name,params) in enumerate(tests()):
            row=dict(tag=name,**lower(**params))
            if not i:
                writer=csv.DictWriter(f,row.keys(),lineterminator='\n')
                writer.writeheader()
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
            f.flush()
