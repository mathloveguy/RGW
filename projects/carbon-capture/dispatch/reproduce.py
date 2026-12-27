"""Replay the selected designs. Needs only Python and the compiled trajectory kernel."""
from dataclasses import asdict
from math import sqrt
from pathlib import Path
import argparse
import csv
import sys

from tune_dispatch import CASES, legs
from annual import seasonal
from model import (Design, HERE, prepare, LIMIT, OWN, RAW, STEAM, evaluate,
                   load, ports, prices, recovery, write)
from bores import ID
sys.path.insert(0,str(HERE.parent/'mobile'))
from port_bound import distance


def parse(row):
    return Design(**{k:type(v)(row[k]) for k,v in asdict(Design()).items()})


def design_rows(search_files):
    for path in search_files:
        with open(path) as f:
            row = list(csv.DictReader(f))[-1]
        yield dict(case=row['case'],evaluation=row['evaluation'],**asdict(parse(row)))


def access(x,duty,y,stub):
    """Separate necessary routing volumes under the parallel-slit assumptions."""
    INLET = prepare(duty.product_ppm,duty.precool)[5]
    unit = y['kg']/x.beds
    expansion = max(1.,(273.15+x.adsorb)/307.15)
    actual = (273.15+x.adsorb)/307.15
    qs = [INLET/x.cold_slots,y['tail_m3_s']]
    area = y['area']/x.beds
    d = duty.depth_scale*x.diameter*1e-6/(2*sqrt(5))
    support = y['kg']/(2*d*duty.fit_density)
    packed = unit*(1/duty.fit_density+duty.support_L_kg/1000)
    # Use a short path cap and half-balls on a convex shell. Separate stubs
    # are behind seats outside that shell.
    ducts = 0.
    for q in qs:
        radii = [ID[(i-6)//2]/2000 for i in ports(q*expansion)[3]]
        ducts += distance(packed,radii,.001+d,.5)*q*actual/35
    stubs = area*stub
    available = duty.void*unit/1000-ducts-stubs
    gap = max(0.,available)*x.beds/support
    head = max(0.,1000-y['head_pa'])*RAW/(INLET*actual)
    # Constant inlet flow in a slit is a sizing stress. The inner network
    # itself has been allowed zero pressure loss.
    path = sqrt(max(0.,available)*gap**2*head/(12*17.5e-6*qs[0]*actual))
    purity = duty.void*((500-duty.product_ppm)/999500)/(y['inert_ppm']/(1e6-duty.product_ppm-y['inert_ppm']))
    return dict(stub_m=stub,support_m2=support,coating_um=d*1e6,
                manifold_L_kg=1000*ducts/unit,stub_L_kg=1000*stubs/unit,
                channel_L_kg=1000*available/unit,gap_um=gap*1e6,
                path_screen_mm=min(1.,path*1000),purity_L_kg=purity,
                thermal_USD_m2=y['thermal']/OWN/support)


def replay(row,m,bits):
    name = row['case']
    x = parse(row)
    duty = CASES[name][2]
    ticks = 80*m
    direct = evaluate(x,duty,m,ticks,bits)
    if not direct:
        raise ValueError(name)
    indirect = dict(direct)
    indirect.update(recovery(x,duty,direct,4))
    indirect.update(prices(x,duty,indirect))
    indirect['valid'] = int(direct['valid'] and indirect['required_GJ']<=LIMIT)
    base = dict(case=name,cells=m,ticks=ticks)
    result = dict(**base,**asdict(x),**direct)
    costs,weather,geometry = [],[],[]
    for paths,y in [(2,direct),(4,indirect)]:
        peak = y['subtotal']+y['peak_premium']
        cycle = 210000*x.period/(7446*3600)
        costs.append(dict(**base,legs=paths,optimized=int(paths==legs(name)),valid=y['valid'],
                     heat_GJ=y['required_GJ'],paid_GJ=max(0.,y['required_GJ']-STEAM),
                     recovery=y['recovery'],inerts=y['inert_ppm'],life=y['life'],
                     cycle_cap_years=cycle,subtotal=y['subtotal'],peak_total=peak,
                     share_pct=100*peak/116.8,room_usd=(5.84-peak)/OWN,
                     new_tower=y['new_tower']+y['peak_premium'],
                     standard=y['reference_prices']+y['peak_premium']))
        for site,year in [('MI',2022),('MI',2023),('MI',2024),('IN',2022)]:
            for schedule in ('even','coolest'):
                policy = seasonal(x,duty,y,site,year,schedule)
                weather.append(dict(**base,legs=paths,site=site,year=year,schedule=schedule,
                                    valid=y['valid'],**policy))
    for stub in (0.,.25):
        geometry.append(dict(**base,**access(x,duty,direct,stub)))
    return [result],costs,weather,geometry


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('library')
    ap.add_argument('--cells',type=int,default=12)
    ap.add_argument('--bits',type=int,default=20)
    ap.add_argument('--prefix',default='')
    ap.add_argument('--cases',nargs='+',choices=list(CASES))
    ap.add_argument('--select',nargs='+',help='Build designs.csv from saved search trajectories')
    args = ap.parse_args()
    load(args.library)
    if args.select:
        write(args.prefix+'designs.csv',design_rows(args.select))
    with (HERE/(args.prefix+'designs.csv')).open() as f:
        points = list(csv.DictReader(f))
    groups = {k:[] for k in ('columns','prices','annual','geometry')}
    for row in points:
        if args.cases and row['case'] not in args.cases:
            continue
        outputs = replay(row,args.cells,args.bits)
        for (key,rows),values in zip(groups.items(),outputs):
            rows.extend(values)
            write(args.prefix+key+'.csv',rows)
        print(row['case'],*(round(r['peak_total'],5) for r in outputs[1]),
              round(outputs[0][0]['inert_ppm'],2),flush=True)
