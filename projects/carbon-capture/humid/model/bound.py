"""Optimistic cost relaxation for common-header, sharp-step, isothermal sections."""
import csv
from math import ceil,log,sqrt
from paths import HERE
from burden import EXTRA, LABOR
from cost import (K, M, ANNUITY, HEAT, STEAM, POWER, charge, pressure)
from drying import D, CO2, C, SPEC
from staged import MASS, R
from utilities import KILN as FEED_DUTY, DENSE, CAPITAL, UPKEEP, AUX, COOLING_DUTY
from search import MAX_GAS

PENALTY=(AUX+CAPITAL+UPKEEP)/COOLING_DUTY
def primitive(x):
    return x*log(x)-x


# Best possible dry outlet composition as infinitesimal cuts tend to zero.
MEAN=(primitive(D)-primitive(D-C)-primitive(CO2)+primitive(CO2-C))/C


def minimize(h,s,hot,cold,base,cooling,price,max_heat):
    """Min over v = unrecovered sensible fraction in (0,1]."""
    rx=h/M
    cap=MASS*1.5
    unit=price*ANNUITY*(1+EXTRA)
    fixed=base+unit*K*h*(1/hot+1/cold)+rx*cooling
    link=unit*cap
    end=min(1.,(max_heat-rx)/s)
    if end<=0:
        return None
    kink=(STEAM-rx)/s
    # Piecewise convex in v. Consider the kink, maximum and both stationary points.
    vals=[end]
    if 0<kink<end:
        vals.append(kink)
    for k in (cooling,cooling+HEAT):
        if k>0:
            vals.append(min(end,sqrt(link/(k*s))))
    value,v=min((fixed+link*(1/v-1)+s*v*cooling+HEAT*max(0.,rx+s*v-STEAM),v)
                for v in vals)
    return dict(cost=value,hot_duty=rx+s*v,v=v,react=rx)


def screen(step=.25,phi=.80,drive=.8,cooling=PENALTY,net=FEED_DUTY+DENSE,price=500.,
           speed=360.,max_heat=STEAM+MAX_GAS,staff=LABOR):
    """Lower bound over boxes with 1 bar width. All gas supplied at the same header."""
    floor=None
    boxes=0
    for p in range(1,70):
        b=pressure(p+1,SPEC)
        fixed=staff+sum(charge(MASS*speed,SPEC).values())
        fixed+=b['power']+b['compression']*(1+EXTRA)+cooling*(net+.0036*POWER[p+1])
        factor=R*(log(phi*p/(drive*drive))+MEAN)
        for i in range(ceil(35/step)):
            a0=30+i*step
            a1=min(65.,a0+step)
            for j in range(ceil(61.04/step)):
                t0=90+j*step
                t1=min(151.04,t0+step)
                h=factor/(1/(273.15+a0)-1/(273.15+t1))
                s=1.5*(t0-a1)/(M*2.42)
                result=minimize(h,s,151.04-t0,a1-30,fixed,cooling,price,max_heat)
                if not result:
                    continue
                boxes+=1
                if floor is None or result['cost']<floor['cost']:
                    floor=dict(p_lo=p,c_lo=a0,t_lo=t0,**result)
    return dict(step=step,feasible_boxes=boxes,**floor)


def variants():
    yield 'full',{}
    yield 'free_solid',dict(speed=0.)
    yield 'no_feed_cooling',dict(net=DENSE)
    yield 'free_solid_no_feed_cooling',dict(net=DENSE,speed=0.)
    yield 'heat_plus_power_only',dict(net=0.)
    yield 'shared',dict(cooling=AUX/COOLING_DUTY)
    yield 'shared_no_feed_cooling',dict(cooling=AUX/COOLING_DUTY,net=DENSE)
    yield 'no_cooling',dict(cooling=0.)
    yield 'no_step_margin',dict(drive=1.)
    yield 'no_extra_heat_limit',dict(max_heat=20.)
    yield 'reference_exchanger',dict(price=2062.43)
    yield 'cheap_exchanger',dict(price=250.)
    yield 'high_lift',dict(phi=.7)
    yield 'no_staffing',dict(staff=0.)
    yield 'half_degree',dict(step=.5)
    yield 'one_degree',dict(step=1.)
    yield 'eighth_degree',dict(step=.125)
    yield 'no_feed_eighth_degree',dict(step=.125,net=DENSE)


if __name__=='__main__':
    print('continuous mean',MEAN,'cooling burden',PENALTY)
    with (HERE/'bound.csv').open('w',newline='') as f:
        for i,(tag,params) in enumerate(variants()):
            x=dict(tag=tag,**screen(**params))
            if i==0:
                writer=csv.DictWriter(f,x.keys(),lineterminator='\n')
                writer.writeheader()
            writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in x.items()})
            f.flush()
