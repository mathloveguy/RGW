"""Replace eleven junctions by one to three. Charge radial dissipation. See COMPACT.md."""
import argparse
from dataclasses import asdict,replace
from math import log,sqrt
from pathlib import Path
from time import monotonic
import csv
from faces import MU,D,PORE,HALF,doses,cell
from model import HERE, Duty, RAW, prepare, load, write, LIMIT, OWN, FLOW, POWER_CW
from integrated import evaluate_joint
from financed import calendar
from plant_cost import choices
from tune_dispatch import design,BOUNDS
from reproduce import parse

LV = 5*D/.65


def spec(n,f,length,volume,margin,ppm,v,ends=False,pore=PORE):
    cuts = {1:(63,95),2:(49,78,95),3:(38,64,82,95)}[n]
    # One solid separator per junction of the full tube length.
    metal = 6/(2*HALF)+(n+2*ends)*(LV/v*1.e6)*(1+f)/length
    return Duty(supply=22.,void=volume,product_ppm=ppm,pore_L_kg=pore,cuts=cuts,
                depth_scale=sqrt(2*pore),support_L_kg=metal,retained=3.8/3,
                ballast=metal*2.7*.935/1.5,conductive_loss=.05,margin=margin,
                cold_steps=160,dead=40.,shell_life=210000)


def route(x,duty,y,room,f,bore,length,v,extra=0.,ends=False):
    n = len(duty.cuts)-1
    q = prepare(duty.product_ppm)[5]*(x.adsorb+273.15)/307.15
    head = max(.01,1000-y['head_pa'])*.8*RAW/q
    head += extra
    unit = y['kg']/x.beds
    speed = (q/x.cold_slots)*length*1.e-6/(f*.001*unit)
    u = speed*f/(1+f)
    dp = 32*MU*speed*(length*1.e-6)/(bore*1.e-6)**2
    # For the end-plate variant, use the edge-to-center difference
    # on every face. Each terminal plate has one adjacent gas space.
    pairs,plates = n+ends,n+2*ends
    available = head-dp-plates*1.25*v*v/2
    if available<=0 or v<=u:
        return None
    F = .5*log(v/u)-.75+u/v-.25*(u/v)**2
    if ends:
        F += .25*(1-u/v)**2
    g = (384*MU**2*LV*v*F*pairs*plates/available**2)**(1/3)
    radius = (8*LV*g**3*plates/(12*v*F*pairs))**.25
    g = max(.7e-6,g)
    links = 1000*plates*q*LV/(x.cold_slots*v*v*unit)
    spaces = (2*pairs*g*1.e6+(0. if ends else 1.4))*(1+f)/length
    face = 12*MU*v*radius**2*F/g**3
    tube = 8*MU*LV/radius**2
    need = dp+pairs*face+plates*(tube+1.25*v*v/2)
    assert need<=head+1.e-6
    return dict(spare=room-f-links-spaces,link_L_kg=links,plenum_L_kg=spaces,
                bore_Pa=dp,head_Pa=head,face_Pa=pairs*face,tubes_Pa=plates*tube,
                speed=speed,link_speed=v,link_length_um=LV/v*1.e6,ballast=duty.ballast,
                opening_um=2*radius*1.e6,spacing_um=2*radius*sqrt(v/u)*1.e6,
                radial_gap_um=g*1.e6,extra_Pa=extra,added_fan=extra*q*POWER_CW/(.7*1000*FLOW))


def optimize(lib,rounds,change,trim=False,season=False,ends=False):
    from scipy.optimize import differential_evolution
    load(lib)
    start = monotonic()
    count,best = 0,1000.
    tag = 'ends' if ends else 'season' if season else 'trim' if trim else 'redistribute' if change else 'compact'
    def score(a):
        nonlocal count,best
        count += 1
        f,bore,length,volume,margin,ppm,v,zones = map(float,a[12:20])
        pore = float(a[24]) if ends else PORE
        duty = spec(round(zones)-1,f,length,volume,margin,5*round(ppm/5),v,ends,pore)
        extra = 0.
        if change:
            i,j,k,extra = map(float,a[20:24])
            cuts = tuple(round(t) for t in (i,j,k)[:round(zones)-1])+(95,)
            duty = replace(duty,cuts=cuts)
        if season:
            duty = replace(duty,supply=27.)
        x = design(a[:12],sqrt(30*cell(f,bore)[0]/duty.pore_L_kg),duty)
        if x.cold_slots<2 or x.hot_slots<2 or x.cold_slots+x.hot_slots>=x.beds:
            return 200.
        try:
            result = evaluate_joint('shift',x,duty,1,14)
        except ArithmeticError:
            return 199.
        if not result:
            return 198.
        r,y,z = result
        shape = route(x,duty,y,r['physical_slack']+r['required_channels'],f,bore,length,v,extra,ends)
        if not shape:
            return 197.
        bill = next(choices(x,duty,z,calendar('weekly' if season else 'coolest'),[500.]))
        proto = dict(varying_net=y['net'],hot_duty=r['hot_GJ'],adjusted_USD_t=bill['cost']+shape['added_fan'],
                     valve_bar=y['drop_bar'],sweep_peak_ppm=y['sweep_max'],sweep_limit_ppm=y['dry_end_limit'])
        pen = (45*max(0.,r['hot_GJ']-LIMIT+.002)+.01*max(0.,y['head_pa']-995)
               +2*max(0.,y['drop_bar']-.72)+.001*max(0.,y['sweep_max']-y['dry_end_limit']+100))
        options = [(row['total']+pen+200*max(0.,.0008-row['spare_L_kg'])+
                    550*max(0.,.9503-row['net'])+20*max(0.,row['k_min']-.095),row)
                   for row in doses(x,duty,y,shape,bore,proto,0.) if row['total'] is not None]
        if not options:
            return 196.
        value,row = min(options,key=lambda z:z[0])
        if value<best:
            best = value
            data = dict(case='shift',evaluation=count,**asdict(x),void=volume,
                  ppm=duty.product_ppm,margin=margin,bore_L_kg=f,bore_um=bore,length_um=length,
                  link_velocity=v,zones=len(duty.cuts))
            if change:
                data.update(extra_Pa=extra,cuts=' '.join(map(str,duty.cuts)))
            if ends:
                data.update(pore=pore)
            write(tag+'_input.csv',[data])
            print(count,round(monotonic()-start,1),round(best,6),len(duty.cuts),row['pass_model'],
                  round(row['total'],5),round(shape['spare'],5),round(r['hot_GJ'],4),flush=True)
        return value
    seed = (8,.50,.25,1870.,4.95,.65,114.,-.68,.08,.28,.89,.795,.031,4.5,680.,.109,.024,95.,2.,2.)
    bounds = BOUNDS+[(.017,.046),(3.,7.2),(350.,1150.),(.08,.169),(.012,.056),(90.,135.),(.6,5.2),(1.51,4.49)]
    if change:
        seed = (9,.555,.222,2000.,5.2,.66,104.,-.45,.04,.22,.89,.79,
                .024,3.0,780.,.087,.019,105.,3.1,3.,50.,79.,88.,1200.)
        bounds = BOUNDS+[(.013,.04),(2.,5.8),(380.,1100.),(.062,.135),(.008,.036),
                         (90.,135.),(1.,7.),(2.51,4.49),(24.,57.),(59.,81.),(83.,91.),(150.,3700.)]
    if trim:
        # Warm-start a second search at the selected three-contact layout.
        with (HERE/'redistribute_input.csv').open() as stream:
            row = next(csv.DictReader(stream))
        base = parse(row)
        n = base.beds
        lift = base.adsorb-22.
        seed = (n,base.cold_slots/n,base.hot_slots/n,base.period,lift,base.rise/lift,
                base.gamma,base.beta,base.bias,base.slope,base.drive,base.throttle,
                *(float(row[k]) for k in ('bore_L_kg','bore_um','length_um','void','margin','ppm','link_velocity')),
                3.,*map(float,row['cuts'].split()[:2]),88.,float(row['extra_Pa']))
        bounds = [(9.51,12.49),(.425,.51),(.235,.302),(1700,2420),(3.65,5.35),(.48,.82),
                  (68,109),(-.55,.05),(-.055,.069),(-.1,.18),(.865,.933),(.8,.8),
                  (.015,.032),(1.8,3.2),(780,1500),(.074,.099),(.009,.021),
                  (95,130),(3.6,8.8),(3.,3.),(32.,53.),(65.,82.),(88.,88.),(1200.,4200.)]
    if season:
        bounds[3:6] = [(1550.,2700.),(3.65,7.5),(.42,.87)]
        bounds[6] = (59.,130.)
        bounds[13] = (1.8,3.9)
    if ends:
        seed = (*seed,PORE)
        bounds[12:16] = [(.011,.035),(1.8,4.5),(950,1900),(.078,.129)]
        bounds[18] = (3.6,12.)
        bounds[23] = (1600.,6800.)
        bounds.append((.006,.03))
    rng = 9967 if ends else 4211 if season else 1773 if trim else 9004 if change else 8652
    differential_evolution(score,bounds,seed=rng,x0=seed,polish=False,
                           popsize=5,maxiter=rounds,tol=.0003,mutation=(.35,.85),recombination=.8)
    print('finished',count,round(monotonic()-start,2),flush=True)


def replay(lib,gas,change,trim=False,season=False,ends=False,mild=False):
    tag = 'ends' if ends else 'season' if season else 'trim' if trim else 'redistribute' if change else 'compact'
    from sweep_check import test
    from closure import cycle
    from backflow import solve
    from foil import RHO, USD_KG
    with (HERE/(tag+'_input.csv')).open() as stream:
        p = next(csv.DictReader(stream))
    if mild:
        tag = 'mild'
        lift = float(p['adsorb'])-27.
        p.update(adsorb=float(p['adsorb'])-1,rise=float(p['rise'])*(lift-1)/lift)
        write(tag+'_input.csv',[p])
    x = parse(p)
    f,bore,length,v = (float(p[k]) for k in ('bore_L_kg','bore_um','length_um','link_velocity'))
    n = int(p['zones'])-1
    duty = replace(spec(n,f,length,float(p['void']),float(p['margin']),int(p['ppm']),v,ends,float(p.get('pore',PORE))),cold_steps=960)
    if change:
        duty = replace(duty,cuts=tuple(map(int,p['cuts'].split())))
    if season:
        duty = replace(duty,supply=27.)
    assert abs(sqrt(30*cell(f,bore)[0]/duty.pore_L_kg)-x.diameter)<2.e-5
    info = {}
    z = test(p,lib,1,20,duty.margin,True,True,config=duty,details=info,before_heat=10.)
    y = info['flow']
    room = z['slack_L_kg']+z['gap_um']*.001*z['support_m2']/y['kg']
    shape = route(x,duty,y,room,f,bore,length,v,float(p.get("extra_Pa",0.)),ends)
    info = {}
    film = cycle(p,dict(case='shift',**z),lib,m=1,steps=960,config=duty,gas=gas,diagnostics=info)
    sale = y['q']/prepare(duty.product_ppm)[2]
    y = dict(y,delivered=info['delivered'],inert_ppm=(1.e6-duty.product_ppm)*info['inert']/(sale+info['inert']))
    z['varying_net'] = film['net']
    z['adjusted_USD_t'] += film['increment']+shape['added_fan']
    metal = duty.support_L_kg*.001*y['kg']*RHO*USD_KG
    leak = solve(gas,x,duty,y['q'],-5.,1,960)
    gross = prepare(duty.product_ppm)[2]
    def rows():
        for dead in (0.,.5,1.):
            for row in doses(x,duty,y,shape,bore,z,dead):
                row['pass_model'] = int(row['pass_model'] and row['k_min']<=.1
                     and film['max_CO2_loss_fraction']<.01 and film['max_sweep_ppm']<z['sweep_limit_ppm'])
                cost = row['total']
                net = .95*gross*(leak['uptake']-row['wash_mol_kg'])/y['q']
                row.update(case=tag,**shape,zones=n+1,raw_metal=metal,
                           thermal_budget=y['thermal']/OWN,leaky_max_net=net,
                           film_add=film['increment'],film_net=film['net'],
                           weekly=cost+z['weekly_USD_t']-z['coolest_USD_t'] if cost else None)
                yield row
    data = list(rows())
    write(tag+'.csv',data)
    for dead in (0.,.5,1.):
        print(dead,min((r['total'] for r in data if r['pass_model'] and r['stagnant']==dead),default=None))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib',type=Path)
    cli.add_argument('--search',action='store_true')
    cli.add_argument('--gas',type=Path)
    cli.add_argument('--redistribute',action='store_true')
    cli.add_argument('--trim',action='store_true')
    cli.add_argument('--season',action='store_true')
    cli.add_argument('--ends',action='store_true')
    cli.add_argument('--mild',action='store_true')
    a=cli.parse_args()
    if a.mild:
        if a.search:
            cli.error('Mild is a fixed correction of the saved season point')
        a.season=True
    if a.season and a.ends:
        cli.error('Choose either the outage or end-plate search')
    if a.season or a.ends:
        a.trim=True
    if a.trim:
        a.redistribute=True
    if a.search:
        optimize(a.lib,36 if a.trim else (42 if a.redistribute else 36),a.redistribute,a.trim,a.season,a.ends)
    else:
        if not a.gas:
            cli.error("Replay requires --gas and the gas solver library")
        replay(a.lib,a.gas,a.redistribute,a.trim,a.season,a.ends,a.mild)
