"""Optimal continuous allocation of a specified raw gas duty at fixed steam trim.

Only the allocation subproblem is solved globally. The outer search is a grid.
"""
from math import log1p, sqrt
import argparse
import csv

from assist_heat import CP, inverse_lmtd, reprice
from model import HERE, FLOW, OWN, STEAM, HEAT, LIMIT, write
from annual import seasonal
from integrated import CASES
from reproduce import parse


def curve(s,L,r,b,k):
    """Return knots (distance from hot end in K, cumulative gas heat / C)."""
    # Affine lower bounds, upper bounds, and stationary point, in that order.
    lines = ((0.,0.),(b-L,1.),(b,0.),(0.,1.),(r*(10+s),r),
             ((15+s-k*s)/(1/r+k),1/(1/r+k)))
    if L<b or b>r*(10+s+L):
        raise ValueError('infeasible endpoint')
    knots = {0.,L}
    for j,(a,u) in enumerate(lines):
        for c,v in lines[:j]:
            if u!=v:
                x = (c-a)/(u-v)
                if 1.e-10<x<L-1.e-10:
                    knots.add(x)
    out = []
    last = None
    for x in sorted(knots):
        lo = max(0.,b-L+x)
        hi = min(b,x,r*(10+s+x))
        z = min(hi,max(lo,lines[-1][0]+lines[-1][1]*x))
        if out and x-out[-1][0]<1.e-10:
            continue
        if out:
            slope = (z-out[-1][1])/(x-out[-1][0])
            if last is not None and abs(slope-last)<1.e-9:
                out.pop()
            last = slope
        out.append((x,z))
    return out


def evaluate_curve(s,r,points):
    rec = gas = 0.
    pinch = 15+s
    for (x,a),(y,b) in zip(points,points[1:]):
        dg = b-a
        dl = y-x-dg
        assert min(dg,dl)>-1.e-8
        p = 15+s+x-a/r
        change = y-x-dg/r
        pinch = min(pinch,p,p+change)
        rec += dl*inverse_lmtd(s+a,dg)
        gas += dg*inverse_lmtd(p,change)
    assert pinch>4.999999
    return rec,gas,pinch


def at_trim(s,span,ratio,drop,legs,cold,time):
    """Cheapest gas surface in the available time at a fixed trim."""
    length = span-s
    b = drop*ratio
    if length<b:
        return None
    trim = log1p(s/6.04)+log1p((s+b)/cold)
    def trial(k):
        pts = curve(s,length,ratio,b,k)
        rec,gas,gap = evaluate_curve(s,ratio,pts)
        return legs*rec+3*gas+trim,gas,rec,gap,k,pts,trim

    low = sqrt(3/legs)
    chosen = trial(low)
    if chosen[0]>time:
        return None
    high = (15+span)/s+1
    pure = trial(high)
    if pure[0]<=time:
        return pure
    for _ in range(27):
        mid = sqrt(low*high)
        result = trial(mid)
        if result[0]<=time:
            low,chosen = mid,result
        else:
            high = mid
    return chosen


def solutions(x,y,legs,step=5,minimum=.01,maximum=60,ballast=0.):
    cp = 1.5*(1+ballast)
    capacity = cp*y['kg']/x.period
    r = CP/capacity
    assert 0<r<1
    span = 145-x.adsorb
    time = y['free_s']*x.gamma/(1000*cp)
    # It is sufficient to scan up to the unassisted steam span for cost.
    original = span*(1-y['recovery'])
    for drop in range(0,maximum+1,step):
        def candidate(s):
            return at_trim(s,span,r,drop,legs,y['cold_lmtd'],time)
        # Locate the least feasible s. For the chosen duty range there is
        # room to truncate the cold end and shift the source towards the hot end.
        lo,hi = minimum,original+1.e-6
        if not candidate(hi):
            continue
        for _ in range(25):
            s = (lo+hi)/2
            if candidate(s) is None:
                lo = s
            else:
                hi = s
        kink = (STEAM*FLOW/.0036-y['reaction_kW'])/capacity
        tests = {hi+(original+1.e-6-hi)*j/20 for j in range(21)}
        if hi<kink<original:
            tests.add(kink)
        for s in sorted(tests):
            z = candidate(s)
            if z is None:
                continue
            t,g,h,p,k,pts,trim = z
            yield dict(drop=drop,steam_span=s,gas_GJ=CP*drop*.0036/FLOW,
                       hot_GJ=(y['reaction_kW']+capacity*s)*.0036/FLOW,
                       gas_UA=g*capacity,rec_UA=h*capacity,trim_UA=trim*capacity,
                       approach=p,time_s=t*1000*cp/x.gamma,weight=k,
                       knots=' '.join(f'{a:.7f}/{b:.7f}' for a,b in pts))


def rows(prefix):
    with (HERE/(prefix+'joint.csv')).open() as f:
        old = {r['case']:r for r in csv.DictReader(f)}
    with (HERE/(prefix+'duties.csv')).open() as f:
        for row in csv.DictReader(f):
            name = row['case']
            legs,schedule,mm,capital = CASES[name]
            x = parse(row)
            y = {k:float(v) for k,v in row.items() if k!='case'}
            from model import Duty
            duty = Duty(supply=22.,void=y['void'],product_ppm=int(y['water_ppm']))
            options = list(solutions(x,y,legs))
            for usd,dp in ((2062.,250.),(6000.,500.)):
                def price(r):
                    return reprice(y,r,usd,dp)
                r = min(options,key=lambda o:price(o)['subtotal'])
                z = price(r)
                a = seasonal(x,duty,z,schedule=schedule,capital=capital)
                gross = r['hot_GJ']+r['gas_GJ']
                debit = HEAT*(max(0.,gross-STEAM)-max(0.,r['hot_GJ']-STEAM))
                yield dict(case=name,legs=legs,unit=usd,dp=dp,
                           original=float(old[name]['priced']) if usd==2062 else None,
                           total=a['priced'],remaining=(5.84-a['priced'])/OWN,
                           overlap=a['priced']+debit,overlap_allowed=int(gross<=LIMIT),
                           heat_ok=int(r['hot_GJ']<=LIMIT),**r)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prefix',default='')
    args = parser.parse_args()
    write(args.prefix+'allocation.csv',rows(args.prefix))
