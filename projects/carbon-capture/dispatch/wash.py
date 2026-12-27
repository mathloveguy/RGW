"""Can an explicit low-pressure rinse fund a coarser gas passage? See RINSE.md."""
from dataclasses import asdict
from math import exp,sqrt
import argparse
import csv
from model import (HERE,Duty,ports,valve,prepare,GAS_DENSITY,LIMIT,WORK,POWER_CW,write)
from sweep_check import test
from hybrid import exact
from mixing import shells
from reproduce import parse
from foil import K


def configuration(x,volume,ppm,fraction,margin):
    duration = 10.
    scale = sqrt(2*fraction)
    depth = x.diameter*scale/sqrt(20.)
    foil = 6./(2*16*depth)
    duty = Duty(supply=22.,void=volume,product_ppm=ppm,pore_L_kg=fraction,depth_scale=scale,
                support_L_kg=foil,ballast=foil*2.7*.935/1.5,conductive_loss=.05,
                slit_mm=.20,dead=30.+duration,shell_life=210000,margin=margin)
    return duty


def evaluate(point,lib,volume):
    name = point.get('case',point.get('name'))
    x = parse(point)
    fraction = float(point.get('pore',.02))
    margin = float(point.get('margin',.014))
    duty = configuration(x,volume,int(point['ppm']),fraction,margin)
    info = {}
    z = test(point,lib,12,20,margin,True,True,config=duty,details=info,before_heat=duty.dead-30.)
    for stagnant in (0.,.5,1.):
        yield from screen(name,x,duty,info['flow'],z,stagnant)


def screen(name,x,duty,y,z,stagnant=0.,collector=None):
    duration = duty.dead-30.
    depth = x.diameter*duty.depth_scale/sqrt(20)
    volume,ppm = duty.void,duty.product_ppm
    g = prepare(ppm)[2]
    density = 100/(8.314462618*(x.adsorb+273.15))
    initial = y['q']/g*y['inert_ppm']/(1.e6-ppm-y['inert_ppm'])
    unit = y['kg']/x.beds
    v = y['delivered']
    gap = max(.70,z['gap_um'])
    larger = (gap-z['gap_um'])*.001*z['support_m2']/y['kg']
    tcap = .99*(500-ppm)/999500
    # A 0.25 bar allowance on the product side, as in the blending screen.
    loss = .25*(WORK[65]-WORK[66])*POWER_CW*v/y['q']
    # Keep a fraction of the pore space isolated until hot withdrawal.
    trapped = stagnant*duty.pore_L_kg/volume
    assert 0<=trapped<1 and 0<duration<x.period/x.beds
    half = 16*depth if collector is None else collector
    reach = half*1.e-6*(1+volume)
    conductivity = 1000*x.gamma*reach**2/.05
    foil_area = z['support_m2']/16 if collector is None else y['kg']/(.002*half)
    distance = sqrt(.05*K*6.e-6*foil_area/(x.gamma*y['kg']))
    for j in range(0,25):
        doses = j/10
        wash = doses*volume*density
        q = doses*volume*.001*unit/duration
        if q:
            branch = ports(q)
            charge = x.beds*valve(branch[0],branch[1],x.period)
            stub = .25*branch[5]*1000/unit
        else:
            charge=stub=0.
        room = z['slack_L_kg']-larger-stub
        net = z['varying_net']-.95*g*wash/y['q']
        residue = trapped+(1.-trapped)*exp(-doses/(1.-trapped))
        moles = initial*residue+.0005*volume*density*(1-residue)
        mu = moles/v
        purity = ppm+(1.e6-ppm)*mu/(.99+mu)
        cash = z['adjusted_USD_t']+charge+loss
        cap = cost = total = None
        if mu<tcap:
            h = exact(0,tcap/mu-1)
            cap = 2*h*unit*v/(1000*GAS_DENSITY)
            cost = shells(cap,2)['reference_t']
            if cost!='':
                total = cash+cost
        passed = (room>=0 and net>=.95 and total is not None and y['head_pa']<1000
                  and z['hot_duty']<=LIMIT and z['valve_bar']+.25<=1
                  and z['sweep_peak_ppm']<z['sweep_limit_ppm'])
        yield dict(case=name,volume=volume,stagnant=stagnant,trapped=trapped,voids=doses,
                   kg=y['kg'],q=y['q'],old_fraction=residue,phase=z.get('phase'),
                   k_min=conductivity,foil_run_mm=1000*distance,
                   wash_mol_kg=wash,purge_m3_s=q,net=net,purity_average=purity,
                   hot_GJ=z['hot_duty'],depth_um=depth,gap_um=gap,spare_L_kg=room,
                   inlet_USD_t=charge,receivers_m3=cap,shell_USD_t=cost,
                   before_receivers=cash,total=total,pass_model=int(passed))


def study(a):
    points = {}
    for file in a.inputs:
        with (HERE/file).open() as f:
            for p in csv.DictReader(f):
                points[p.get('case',p.get('name'))]=p
    for case in a.cases:
        for volume in ([float(points[case]['volume'])] if case=='rinse' else (.080,.095)):
            rows = list(evaluate(points[case],a.lib,volume))
            for stagnant in (0.,.5,1.):
                print(case,volume,stagnant,min((r['total'] for r in rows
                      if r['pass_model'] and r['stagnant']==stagnant),default=None),flush=True)
            yield from rows


def optimize(lib,rounds):
    from scipy.optimize import differential_evolution
    from integrated import evaluate_joint
    from plant_cost import choices
    from financed import calendar
    from model import load, Duty
    from tune_dispatch import design, BOUNDS
    from time import monotonic
    start = monotonic()
    load(lib)
    best = 100.
    count = 0
    def score(v):
        nonlocal count,best
        count += 1
        x = design(v[:12],float(v[12]),Duty(supply=22.))
        if x.cold_slots<2 or x.hot_slots<2 or x.cold_slots+x.hot_slots>=x.beds:
            return 100.
        volume,pore,margin,ppm = map(float,v[13:])
        ppm = 5*round(ppm/5)
        duty = configuration(x,volume,ppm,pore,margin)
        try:
            z = evaluate_joint('shift',x,duty,2,14)
        except ArithmeticError:
            return 99.
        if not z:
            return 98.
        r,y,alt = z
        bill = next(choices(x,duty,alt,calendar('coolest'),[500.]))
        proxy = dict(slack_L_kg=r['physical_slack'],gap_um=r['min_gap_um'],
                     support_m2=r['support_m2'],varying_net=y['net'],hot_duty=r['hot_GJ'],
                     adjusted_USD_t=bill['cost'],valve_bar=y['drop_bar'],
                     sweep_peak_ppm=y['sweep_max'],sweep_limit_ppm=y['dry_end_limit'])
        extra = (45*max(0.,r['hot_GJ']-LIMIT+.002)+.01*max(0.,y['head_pa']-995)+
                 2*max(0.,y['drop_bar']-.72)+.001*max(0.,y['sweep_max']-y['dry_end_limit']+100))
        def penalty(row):
            return (extra+220*max(0.,.001-row['spare_L_kg'])+
                    550*max(0.,.95015-row['net']))
        options = [(row['total']+penalty(row),row) for row in screen('rinse',x,duty,y,proxy)
                   if row['total'] is not None]
        if not options:
            return 97.
        value,row = min(options,key=lambda q:q[0])
        if value<best:
            best = value
            write('rinse.csv',[dict(case='rinse',evaluation=count,**asdict(x),void=volume,
                  ppm=ppm,volume=volume,pore=pore,margin=margin)])
            print(count,round(monotonic()-start,1),round(best,6),row['pass_model'],row['voids'],
                  round(row['total'],5),flush=True)
        return value
    seed = (8,.5,.25,1390.,5.4,.56,110.,-.645,.014,.194,.876,.795,235.,.080,.02,.014,110.)
    bounds = BOUNDS+[(180.,475.),(.048,.098),(.008,.035),(.005,.021),(90.,160.)]
    differential_evolution(score,bounds,seed=3792,x0=seed,polish=False,
                           popsize=6,maxiter=rounds,tol=.0003,mutation=(.4,.90),recombination=.75)
    print('finished',count,round(monotonic()-start,2),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib')
    cli.add_argument('--inputs',nargs='+',default=['inputs.csv','finance_inputs.csv','rinse.csv'])
    cli.add_argument('--cases',nargs='+',default=['shift','bundle','rinse'])
    cli.add_argument('--prefix',default='')
    cli.add_argument('--search',action='store_true')
    cli.add_argument('--rounds',type=int,default=31)
    opt=cli.parse_args()
    if opt.search:
        optimize(opt.lib,opt.rounds)
    else:
        write(opt.prefix+'wash.csv',study(opt))
