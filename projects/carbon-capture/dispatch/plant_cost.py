"""Joint choice of summer operating point, chiller capacity and water valve size."""
import csv
from math import expm1
from annual import (RISES, RANGE, TOWER, POWER_CW, FLOW, OWN, circuits, hours, weather)


def capacity_curve(x,duty,y,counts):
    """Enumerate nondominated cooling choices by sweeping capacity thresholds."""
    n = sum(counts.values())
    reaction = y['reaction_kW']
    peak = max(reaction,x.cold_slots*y['cold_kW'])  # Include the mean cost of heel return.
    other = y['rejected_GJ']*FLOW/.0036-reaction-y['pump_kW']
    base = y['subtotal']+y['peak_premium']-y['pump_kW']*POWER_CW/FLOW-y['fluid_switch']
    env = [(w,h,*weather(w,duty.precool)) for w,h in counts.items()]
    levels = []
    for r in reversed(RISES):
        valve = circuits(y['cold_kW'],1.,y['cold_kW']/y['steam_kW'],r,duty.head,x.beds)[0]
        inlet = x.adsorb+r/expm1(-r/y['cold_lmtd'])
        ev = inlet-5
        pump = max(0.,reaction*(9.80665*duty.head*.3048/(4180*r*.80)-1310*.0036/TOWER))
        for i,(water,h,cond,raw,w1,w2) in enumerate(env):
            frac = min(1.,max(0.,(water-inlet)/r))
            aux = max(0.,other-raw)*max(0.,water-25.6)/RANGE
            load = raw+aux+peak*frac
            kw = pump+raw*w1+aux*w2+reaction*frac*3*(cond-ev)/(273.15+ev)
            levels.append((load,i,kw*h))
        # Increasing chiller capacity adds eligible settings. Record only
        # events at which some bin becomes cheaper or feasible.
        best = {}
        total = 0.
        for load,i,cost in sorted(levels):
            if i in best and best[i]<=cost:
                continue
            total += cost-best.get(i,0.)
            best[i] = cost
            if len(best)==len(env):
                yield load,base+valve+POWER_CW*total/(n*FLOW),r


def choices(x,duty,y,counts,prices=(0.,100.,500.)):
    raw = sorted(capacity_curve(x,duty,y,counts))
    keep = []
    for z in raw:
        if not keep or z[1]<keep[-1][1]:
            keep.append(z)
    ceiling = max(((5.84-bill)/(load*OWN) for load,bill,_ in keep if load>0),default=None)
    for price in prices:
        def total(z):
            return z[1]+price*z[0]*OWN
        win = min(keep,key=total)
        yield dict(chiller_USD_kW=price,capital_t=price*win[0]*OWN,peak_MW=win[0]/1000,
                   minimum_rise=win[2],before_capital=win[1],cost=total(win),
                   budget_USD_kW=ceiling,spare_USD=(5.84-total(win))/OWN,
                   cost_minimum_MW=keep[0][0]/1000)


def shutdown(site,year,rule,gaps=True):
    from collections import Counter
    from model import HERE
    counts = Counter()
    station = {'MI':'USW00094849','IN':'USW00093819'}[site]
    with (HERE.parent/'weather'/'shutdown.csv').open() as f:
        for r in csv.DictReader(f):
            if int(r['year'])!=year or r['station']!=station or not r[rule]:
                continue
            if r['kind']=='gap' and not gaps:
                continue
            counts[max(15.6,4.8+float(r['wet_C']))] += int(r[rule])
    counts = +counts
    if gaps:
        assert sum(counts.values())==7446
    return counts
