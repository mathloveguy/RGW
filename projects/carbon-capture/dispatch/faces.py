"""Larger round channel, interstage spaces and a charged product rinse. See FACES.md."""
import argparse
import csv
from dataclasses import asdict,replace
from math import log,sqrt
from pathlib import Path
from time import monotonic
from model import HERE, Duty, RAW, prepare, load, write, LIMIT, OWN
from axial import D
from integrated import evaluate_joint
from financed import calendar
from plant_cost import choices
from tune_dispatch import design,BOUNDS
from reproduce import parse
from lattice import cell,HALF
from wash import screen as wash

PORE = .015
GAP = .70
MU = 17.5e-6
N = 11


def make(f,length,volume,ppm,margin):
    # A full 6 micrometre aluminum separator per junction plus longitudinal foil.
    metal = 6/(2*HALF)+N*6*(1+f)/length
    return Duty(supply=22.,void=volume,product_ppm=ppm,pore_L_kg=PORE,
                depth_scale=sqrt(2*PORE),support_L_kg=metal,retained=3.8/3,
                ballast=metal*2.7*.935/1.5,conductive_loss=.05,margin=margin,
                cold_steps=160,dead=40.,shell_life=210000)


def geometry(x,duty,y,room,f,length,bore):
    q = prepare(duty.product_ppm)[5]*(x.adsorb+273.15)/307.15
    head = max(.01,1000-y['head_pa'])*.8*RAW/q
    unit = y['kg']/x.beds
    inlet = q/x.cold_slots
    area = f*.001*unit/(length*1.e-6)
    speed = inlet/area
    dp = 32*MU*speed*(length*1.e-6)/(bore*1.e-6)**2
    left = max(.1,head-dp)
    # One velocity head plus ideal circular friction for length/diameter one.
    # Design for downstream flow as low as 65% of the inlet velocity.
    product = log(1+N/1.e-4)*D/.65
    factor = 1.25/2+32*MU/product
    velocity = sqrt(left/(N*factor))
    tube = product/velocity
    links = 1000*N*inlet*tube/(velocity*unit)
    plenums = 2*(N+1)*GAP*(1+f)/length
    spare = room-f-links-plenums
    return dict(spare=spare,link_L_kg=links,plenum_L_kg=plenums,
                bore_Pa=dp,head_Pa=head,speed=speed,link_speed=velocity,
                link_length_um=tube*1.e6,ballast=duty.ballast)


def doses(x,duty,y,shape,bore,z,stagnant):
    z.update(gap_um=bore,support_m2=0.,slack_L_kg=shape['spare'])
    yield from wash('faces',x,duty,y,z,stagnant,collector=HALF)


def optimize(lib,rounds):
    from scipy.optimize import differential_evolution
    start = monotonic()
    load(lib)
    best = 1.e6
    count = 0
    def score(v):
        nonlocal best,count
        count += 1
        f,bore,length,volume,margin,ppm = map(float,v[12:])
        duty = make(f,length,volume,5*round(ppm/5),margin)
        x = design(v[:12],sqrt(30*cell(f,bore)[0]/PORE),duty)
        if x.cold_slots<2 or x.hot_slots<2 or x.cold_slots+x.hot_slots>=x.beds:
            return 100.
        try:
            flow = evaluate_joint('shift',x,duty,1,14)
        except ArithmeticError:
            return 99.
        if not flow:
            return 98.
        r,y,z = flow
        shape = geometry(x,duty,y,r['physical_slack']+r['required_channels'],f,length,bore)
        bill = next(choices(x,duty,z,calendar('coolest'),[500.]))
        proxy = dict(varying_net=y['net'],hot_duty=r['hot_GJ'],adjusted_USD_t=bill['cost'],
                     valve_bar=y['drop_bar'],sweep_peak_ppm=y['sweep_max'],sweep_limit_ppm=y['dry_end_limit'])
        pen = (45*max(0.,r['hot_GJ']-LIMIT+.002)+.01*max(0.,y['head_pa']-995)
               +2*max(0.,y['drop_bar']-.72)+.001*max(0.,y['sweep_max']-y['dry_end_limit']+100))
        options = [(row['total']+pen+200*max(0.,.0008-row['spare_L_kg'])+
                    550*max(0.,.95015-row['net'])+20*max(0.,row['k_min']-.095),row)
                   for row in doses(x,duty,y,shape,bore,proxy,0.) if row['total'] is not None]
        if not options:
            return 97.
        value,row = min(options,key=lambda z:z[0])
        if value<best:
            best = value
            write('faces_input.csv',[dict(case='shift',evaluation=count,**asdict(x),void=volume,
                  ppm=duty.product_ppm,margin=margin,bore_L_kg=f,bore_um=bore,length_um=length)])
            print(count,round(monotonic()-start,1),round(best,6),row['pass_model'],row['voids'],
                  round(row['total'],5),round(shape['link_length_um'],2),flush=True)
        return value
    seed = (9,.555,.222,1630.,4.9,.64,117.,-.4,.05,.27,.88,.795,.028,4.25,710.,.092,.018,105.)
    bounds = BOUNDS+[(.015,.041),(2.6,5.8),(390.,1050.),(.075,.126),(.008,.032),(90.,150.)]
    differential_evolution(score,bounds,seed=7918,x0=seed,polish=False,
                           popsize=6,maxiter=rounds,tol=.0003,mutation=(.35,.85),recombination=.8)
    print('finished',count,round(monotonic()-start,2),flush=True)


def replay(lib):
    from sweep_check import test
    from closure import cycle
    from foil import RHO,USD_KG
    with (HERE/'faces_input.csv').open() as stream:
        p = next(csv.DictReader(stream))
    x = parse(p)
    f,bore,length = (float(p[k]) for k in ('bore_L_kg','bore_um','length_um'))
    duty = replace(make(f,length,float(p['void']),int(p['ppm']),float(p['margin'])),cold_steps=960)
    assert abs(sqrt(30*cell(f,bore)[0]/PORE)-x.diameter)<2.e-5
    info = {}
    z = test(p,lib,1,20,duty.margin,True,True,config=duty,details=info,before_heat=10.)
    y = info['flow']
    room = z['slack_L_kg']+z['gap_um']*.001*z['support_m2']/y['kg']
    shape = geometry(x,duty,y,room,f,length,bore)
    film = cycle(p,dict(case='shift',**z),lib,m=1,steps=960,config=duty)
    z['varying_net'] = film['net']
    z['adjusted_USD_t'] += film['increment']
    metal = duty.support_L_kg*.001*y['kg']*RHO*USD_KG
    media = y['first']+y['replacement']
    gate = N*1.25/2*(log(1+N/1.e-4)*D/(.65*6.e-6))**2
    def rows():
        for dead in (0.,.5,1.):
            for row in doses(x,duty,y,shape,bore,z,dead):
                row['pass_model'] = int(row['pass_model'] and row['k_min']<=.1
                     and shape['bore_Pa']<shape['head_Pa'] and film['max_CO2_loss_fraction']<.01
                     and film['max_sweep_ppm']<z['sweep_limit_ppm'])
                cost = row['total']
                row.update(**shape,media=media,raw_metal=metal,thermal_budget=y['thermal']/OWN,
                           film_add=film['increment'],film_net=film['net'],gate_only_Pa=gate,
                           weekly=cost+z['weekly_USD_t']-z['coolest_USD_t'] if cost else None,
                           capacity_price=cost+media*(duty.retained-1) if cost else None)
                yield row
    data = list(rows())
    write('faces.csv',data)
    for dead in (0.,.5,1.):
        print(dead,min((r['total'] for r in data if r['pass_model'] and r['stagnant']==dead),default=None))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib',type=Path)
    cli.add_argument('--search',action='store_true')
    cli.add_argument('--rounds',type=int,default=35)
    a=cli.parse_args()
    if a.search:
        optimize(a.lib,a.rounds)
    else:
        replay(a.lib)
