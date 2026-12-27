"""How many shutdowns would the price target require? See STOPS.md."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
from functools import lru_cache
import argparse
import csv
from model import HERE, load, write, evaluate
from plant_cost import choices, shutdown
from allocate_heat import solutions
from assist_heat import reprice
from lattice import setup
from reproduce import parse

ON = 7446


def cover(data,threshold):
    """For unrestricted intervals, keep the shortest internal gaps off first."""
    bad = [j for j,x in enumerate(data) if x>threshold]
    off = len(data)-ON
    assert 0<len(bad)<=off
    gaps = sorted((b-a-1,a+1,b) for a,b in zip(bad,bad[1:]) if b>a+1)
    mask = set(bad)
    for length,a,b in gaps:
        if len(mask)+length>off:
            break
        mask.update(range(a,b))
    # The remaining hours cannot join two intervals. Extend toward warmer hours.
    def edge(i):
        return 0<=i<len(data) and i not in mask
    edges = {j for i in mask for j in (i-1,i+1) if edge(j)}
    while len(mask)<off:
        i = max(edges,key=lambda j:(data[j],-j))
        mask.add(i)
        edges.remove(i)
        edges.update(j for j in (i-1,i+1) if edge(j))
    starts = sorted(j for j in mask if j-1 not in mask)
    ends = sorted(j+1 for j in mask if j+1 not in mask)
    service = [v for j,v in enumerate(data) if j not in mask]
    assert len(service)==ON and max(service)<=threshold
    return list(zip(starts,ends)),service


def ledger(tag):
    def get(name):
        with (HERE/(name+'.csv')).open() as f:
            return next(csv.DictReader(f))
    p = get(tag+'_input')
    r = get(tag)
    x = parse(p)
    duty = replace(setup(float(p['void']),int(p['ppm'])),cold_steps=960,
                   retained=float(r['capacity'])/3,supply=27. if tag=='weekly' else 24. if tag=='temperate' else 22.)
    y = evaluate(x,duty,1,960,20,2)
    assert abs(y['q']-float(r['q']))<1.e-6
    rows = solutions(x,y,2,ballast=duty.ballast)
    z = min((reprice(y,h,2062,250) for h in rows),key=lambda h:h['subtotal'])
    def price(counts):
        return next(choices(x,duty,z,counts,[500.]))
    def water(temperature):
        return max(15.6,temperature+4.8)
    def count(values):
        return Counter(map(water,values))
    data = {}
    with (HERE.parent/'weather'/'chronology.csv').open() as f:
        for row in csv.DictReader(f):
            year = int(row['year'])
            a = data.setdefault(year,[])
            assert len(a)==int(row['local_hour'])
            a.append(float(row['wet_C']) if row['wet_C'] else None)
    for yr in data:
        worst = max(x for x in data[yr] if x is not None)
        data[yr] = [x if x is not None else worst for x in data[yr]]
    # Receiver and membrane prices are independent of calendar at this fixed bed.
    offset = float(r['coolest'])-price(count(sorted(data[2024])[:ON]))['cost']
    assert abs(price(shutdown('MI',2024,'weekly'))['cost']+offset-float(r['weekly']))<1.e-6
    for yr,a in data.items():
        coolest = sorted(a)[:ON]
        win = price(count(coolest))
        base = win['cost']+offset
        weekly = price(shutdown('MI',yr,'weekly'))['cost']+offset
        fixed = price(shutdown('MI',yr,'fixed_weekly' if yr!=2022 else 'weekly'))['cost']+offset
        @lru_cache(None)
        def lower(peak):
            return price(count(coolest[:-1]+[peak]))['cost']+offset
        choices_t = sorted(set(t for t in a if t>=coolest[-1]))
        lo,hi = -1,len(choices_t)
        while hi-lo>1:
            j = (lo+hi)//2
            if lower(choices_t[j])<=5.84:
                lo = j
            else:
                hi = j
        limit = necessary = achieved = cost = installed = peak_value = setting = None
        windows = []
        if lo>=0:
            limit = choices_t[lo]
            if limit<max(a):
                necessary = len(cover(a,limit)[0])
            else:
                necessary = 1
            for t in reversed(choices_t[:lo+1]):
                if t==max(a):
                    continue
                periods,supply = cover(a,t)
                bill = price(count(supply))
                if bill['cost']+offset<=5.84:
                    achieved = len(periods)
                    cost = bill['cost']+offset
                    installed = bill['peak_MW']
                    peak_value = max(supply)
                    setting = bill['minimum_rise']
                    windows = [dict(case=tag,year=yr,start=i,end=j) for i,j in periods]
                    break
        yield dict(case=tag,year=yr,coolest=base,weekly=weekly,fixed=fixed,
                   eligible_peak_C=limit,first_excluded=choices_t[hi] if hi<len(choices_t) else None,
                   lower_excluded=lower(choices_t[hi]) if hi<len(choices_t) else None,
                   minimum_stops=necessary,witness_stops=achieved,witness_peak=peak_value,
                   witness_MW=installed,witness_min_rise=setting,witness_USD_t=cost),windows


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib',type=Path)
    args = cli.parse_args()
    load(args.lib)
    rows,plans = [],[]
    for tag in ('staged','rich','weekly','temperate'):
        for result,windows in ledger(tag):
            print(result,flush=True)
            rows.append(result)
            plans.extend(windows)
    write('stops.csv',rows)
    write('windows.csv',plans)
