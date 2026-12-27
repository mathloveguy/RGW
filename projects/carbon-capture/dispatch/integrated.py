"""Joint search for feasible mobile volume, drying and raw heat recovery."""
import argparse
import csv
from dataclasses import asdict
from math import sqrt
from time import monotonic
from annual import seasonal
from assist_heat import profile, reprice
from model import (HERE, LIMIT, STEAM, HEAT, OWN, RAW, Duty, evaluate, load, prepare, write)
from reproduce import access,parse
from tune_dispatch import design, BOUNDS

# Heat path count, schedule, slit length in mm, extra cost per chiller kW.
CASES = {
    'year': (2,'even',.2,0.),
    'shift': (2,'coolest',.2,0.),
    'fluid': (4,'even',.2,0.),
    'long': (2,'even',1.,0.),
    'chiller': (2,'coolest',.2,100.),
    'fluid_shift': (4,'coolest',.2,0.),
}
# First-stage fraction, raw gas drop before and after the junction.
ASSISTS = ((.5,0,0),(.3,25,0),(.15,25,35),(.3,35,25),(.3,40,20),
           (.4,50,10),(.5,60,0),(.6,60,0),(.7,60,0))


def geometry(x,duty,y,mm):
    a = access(x,duty,y,.25)
    q = prepare(duty.product_ppm,duty.precool)[5]*(x.adsorb+273.15)/307.15
    head = max(.01,1000-y['head_pa'])*.8*RAW/q
    # V = support area times gap. Allow 20% of residual fan head for fittings.
    gap = (12*17.5e-6*q/x.cold_slots*(mm*.001)**2*x.beds/
           (head*a['support_m2']))**(1/3)
    channels = gap*a['support_m2']*1000/y['kg']
    needed = duty.pore_L_kg+channels+1.1*a['manifold_L_kg']+a['stub_L_kg']
    return dict(min_gap_um=gap*1e6,required_channels=channels,
                manifold=a['manifold_L_kg'],stub=a['stub_L_kg'],
                min_volume=needed,physical_slack=duty.void-needed,
                support_m2=a['support_m2'],allowed_thermal_m2=a['thermal_USD_m2'])


def evaluate_joint(case,x,duty,m,bits,unit=2062,dp=250,history=None):
    legs,schedule,mm,capital = CASES[case]
    y = evaluate(x,duty,m,duty.cold_steps or 80*m,bits,legs,history)
    if not y:
        return None
    mm = duty.slit_mm or mm
    g = geometry(x,duty,y,mm)
    candidates = []
    for cut,d1,d2 in ASSISTS:
        r = profile(x,duty,y,legs,cut,d1,d2)
        if r:
            z = reprice(y,r,unit,dp)
            candidates.append((z['subtotal'],cut,d1,d2,r,z))
    if not candidates:
        return None
    _,cut,d1,d2,r,z = min(candidates,key=lambda t:t[0])
    peak = z['subtotal']+z['peak_premium']
    annual = seasonal(x,duty,z,schedule=schedule,capital=capital)
    penalty = (200*max(0.,.00045-g['physical_slack'])+
               .02*max(0.,z['inert_ppm']+duty.product_ppm-495)+
               .001*max(0.,z['sweep_max']-z['dry_end_limit']+100)+
               45*max(0.,r['hot_GJ']-LIMIT+.002)+max(0.,z['drop_bar']-.98))
    valid = (g['physical_slack']>=0 and z['inert_ppm']+duty.product_ppm<=500 and
             z['sweep_max']<z['dry_end_limit'] and r['hot_GJ']<=LIMIT and
             z['net']>=.95 and z['drop_bar']<=1 and z['head_pa']<1000)
    return dict(merit=annual['priced']+penalty,pass_screen=int(valid),legs=legs,
                schedule=schedule,path_mm=mm,chiller_usd_kW=capital,unit=unit,
                extra_Pa=dp,cut=cut,d1=d1,d2=d2,**r,**g,preheat_peak=peak,**annual),y,z


def optimize(case,prefix,rounds,seed,m):
    from scipy.optimize import differential_evolution
    start = monotonic()
    best = 100.
    trace = []
    n = 0

    def score(v):
        nonlocal best,n
        n += 1
        # Rebalance the two membranes for every choice of product humidity.
        duty = Duty(supply=22.,void=float(v[13]),product_ppm=int(5*round(v[14]/5)))
        x = design(v[:12],float(v[12]),duty)
        if x.cold_slots<2 or x.hot_slots<1 or x.cold_slots+x.hot_slots>=x.beds:
            return 99.
        try:
            result = evaluate_joint(case,x,duty,m,14)
        except ArithmeticError:
            return 98.
        if not result:
            return 97.
        a,y,z = result
        value = a['merit']
        if value<best:
            best = value
            trace.append(dict(case=case,evaluation=n,**asdict(x),void=duty.void,
                              ppm=duty.product_ppm,**a))
            write(prefix+case+'.csv',trace)
            print(case,n,round(monotonic()-start,1),round(value,5),
                  a['pass_screen'],round(a['priced'],5),flush=True)
        return value

    seed_point = (12,.5,.25,1500.,8.6,.82,116.,-.76,.05,.31,.872,.799,
                  440. if case=='long' else 300.,.030,100)
    differential_evolution(score,BOUNDS+[(135.,560.),(.020,.034),(90.,180.)],
                           seed=seed,x0=seed_point,popsize=6,maxiter=rounds,
                           polish=False,tol=.0005,mutation=(.35,.90),recombination=.75)
    print('finished',case,n,round(monotonic()-start,2),flush=True)


def summarize(prefix,m,selected):
    out,profiles,sensitivity = [],[],[]
    with (HERE/(prefix+'inputs.csv')).open() as f:
        for row in csv.DictReader(f):
            case = row['case']
            if selected and case not in selected:
                continue
            x = parse(row)
            duty = Duty(supply=22.,void=float(row['void']),product_ppm=int(row['ppm']))
            a,y,z = evaluate_joint(case,x,duty,m,20)
            out.append(dict(case=case,cells=m,**a))
            profiles.append(dict(case=case,**asdict(x),void=duty.void,**y))
            for unit,dp in ((2062,250),(6000,500)):
                b,_,alt = (a,y,z) if unit==2062 else evaluate_joint(case,x,duty,m,20,unit,dp)
                capital = CASES[case][3]
                for site,year in [('MI',2022),('MI',2023),('MI',2024),('IN',2022)]:
                    for schedule in ('even','coolest'):
                        raw = seasonal(x,duty,y,site,year,schedule,capital)
                        val = seasonal(x,duty,alt,site,year,schedule,capital)
                        amt = max(0.,b['hot_GJ']-STEAM)
                        overlap = HEAT*(max(0.,b['hot_GJ']+b['gas_GJ']-STEAM)-amt)
                        sensitivity.append(dict(case=case,unit=unit,site=site,year=year,
                            schedule=schedule,unassisted=raw['priced'],assisted=val['priced'],
                            saving=raw['priced']-val['priced'],full_overlap=val['priced']+overlap,
                            overlap_heat=b['hot_GJ']+b['gas_GJ'],pass_screen=b['pass_screen'],
                            overlap_direct_ok=int(b['hot_GJ']+b['gas_GJ']<=LIMIT),capital=capital,
                            headroom=(5.84-val['priced'])/OWN,peak_MW=val['chill_peak_MW'],
                            allowed_usd_kW=val['max_usd_kW']))
            write(prefix+'joint.csv',out)
            write(prefix+'duties.csv',profiles)
            write(prefix+'sensitivity.csv',sensitivity)
            print(case,a['pass_screen'],round(a['priced'],5),flush=True)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib')
    cli.add_argument('--search',nargs='+',choices=list(CASES))
    cli.add_argument('--select',nargs='+',help='Collect the last saved search points')
    cli.add_argument('--cases',nargs='+',choices=list(CASES))
    cli.add_argument('--rounds',type=int,default=34)
    cli.add_argument('--cells',type=int)
    cli.add_argument('--seed',type=int,default=2412)
    cli.add_argument('--prefix',default='')
    args = cli.parse_args()
    load(args.lib)
    if args.search:
        for case in args.search:
            optimize(case,'joint_search_',args.rounds,args.seed,args.cells or 3)
    else:
        if args.select:
            points = []
            for file in args.select:
                with open(file) as f:
                    row = list(csv.DictReader(f))[-1]
                points.append(dict(case=row['case'],evaluation=row['evaluation'],
                              **asdict(parse(row)),void=row['void'],ppm=row['ppm']))
            write(args.prefix+'inputs.csv',points)
        summarize(args.prefix,args.cells or 12,args.cases)
