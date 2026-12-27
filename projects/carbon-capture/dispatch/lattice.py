"""Counterfactual triangular array of round feed passages. See LATTICE.md."""
from dataclasses import asdict
from math import sqrt, pi, log
from pathlib import Path
import argparse
import csv
from model import HERE, Duty, RAW, prepare, load, LIMIT, write
from integrated import evaluate_joint
from financed import calendar
from plant_cost import choices
from tune_dispatch import design, BOUNDS
from reproduce import parse

BORE = .70      # diameter in micrometres
LENGTH = 50.    # gas path length in micrometres
HALF = 176.     # solid per side of a collector, equivalent micrometres
PORE = .0047    # L/kg in the 1 L/kg particle envelope


def cell(f,diameter=BORE):
    """Upper bound on D times the spatial mean response time, in square microns."""
    a = diameter/2
    h2 = pi*a*a*(1+1/f)/(2*sqrt(3))
    m2 = a*a*(1+1/f)
    m4 = h2*h2*(1+1/9)*2*sqrt(3)/pi
    m6 = h2**3*(1+2/9+1/45)*2*sqrt(3)/pi
    # Jensen with weights R^4. The angular moments are analytic.
    logmax = .5*log(m6/(m4*a*a))
    upper = 2*(m4*(logmax/4-3/16)+m2*a*a/4-a**4/16)/(m2-a*a)
    return upper,2*sqrt(h2)


def equivalent(f,pore=PORE):
    return sqrt(30*cell(f)[0]/pore)


def setup(volume,ppm):
    foil = 6/(2*HALF)
    return Duty(supply=22.,void=volume,product_ppm=ppm,pore_L_kg=PORE,
                depth_scale=sqrt(2*PORE),support_L_kg=foil,
                ballast=foil*2.7*.935/1.5,conductive_loss=.05,margin=.001,
                dead=30.,shell_life=210000)


def screen(x,duty,y,room,f):
    q = prepare(duty.product_ppm)[5]*(x.adsorb+273.15)/307.15
    head = max(.01,1000-y['head_pa'])*.8*RAW/q
    unit = y['kg']/x.beds
    # Total flow area per vessel from bore volume divided by length.
    area = f*.001*unit/(LENGTH*1e-6)
    speed = q/(area*x.cold_slots)
    dp = 32*17.5e-6*speed*(LENGTH*1e-6)/(BORE*1e-6)**2
    reach = HALF*(1+duty.void)*1e-6
    kmin = 1000*x.gamma*reach**2/.05
    return dict(spare=room-f,head_available=head,pressure_Pa=dp,
                length_max=LENGTH*sqrt(head/dp),velocity=speed,k_min=kmin,
                bores_per_bed=area/(pi*(BORE*.5e-6)**2))


def search(lib,rounds,staged,rich,weekly,tag):
    from dataclasses import replace
    from axial import isolation
    from scipy.optimize import differential_evolution
    from time import monotonic
    start = monotonic()
    counts = calendar('weekly' if weekly else 'coolest')
    if tag=='temperate':
        from stops import cover
        from collections import Counter
        with (HERE.parent/'weather'/'chronology.csv').open() as f:
            series = [float(r['wet_C']) if r['wet_C'] else 25.7
                      for r in csv.DictReader(f) if r['year']=='2024']
        counts = Counter(max(15.6,t+4.8) for t in cover(series,19.6)[1])
    load(lib)
    best = 100.
    count = 0
    def score(v):
        nonlocal best,count
        count += 1
        f,volume,ppm = map(float,v[12:])
        duty = setup(volume,5*round(ppm/5))
        if staged:
            duty = replace(duty,cold_steps=160)
        if rich:
            duty = replace(duty,retained=3.8/3)
        if weekly:
            duty = replace(duty,supply=27.)
        if tag=='temperate':
            duty = replace(duty,supply=24.)
        x = design(v[:12],equivalent(f),duty)
        if x.cold_slots<2 or x.hot_slots<2 or x.cold_slots+x.hot_slots>=x.beds:
            return 100.
        try:
            result = evaluate_joint('shift',x,duty,1 if staged else 2,14)
        except ArithmeticError:
            return 99.
        if not result:
            return 98.
        r,y,z = result
        shape = screen(x,duty,y,r['physical_slack']+r['required_channels'],f)
        bill = next(choices(x,duty,z,counts,[500.]))
        # Replace the slit test. Preserve the routing, stub and power charges.
        imp = y['inert_ppm']+duty.product_ppm
        penalty = (200*max(0.,.00040-shape['spare'])+
                   .003*max(0.,shape['pressure_Pa']-.95*shape['head_available'])+
                   20*max(0.,shape['k_min']-.095)+.015*max(0.,imp-486.)+
                   .001*max(0.,y['sweep_max']-y['dry_end_limit']+100)+
                   45*max(0.,r['hot_GJ']-LIMIT+.002)+2*max(0.,y['drop_bar']-.72)+
                   .01*max(0.,y['head_pa']-995))
        if staged:
            iso = isolation(x,duty,y,shape,12)
            if not iso['link_min_m3']:
                return 96.
            remaining = iso['link_room_m3']-iso['link_min_m3']
            penalty += 240*max(0.,.0001-1000*remaining*x.beds/y['kg'])
        merit = bill['cost']+penalty
        if merit<best:
            best = merit
            write(tag+'_input.csv',[dict(case='shift',evaluation=count,**asdict(x),
                  void=volume,ppm=duty.product_ppm,bore_L_kg=f)])
            print(count,round(monotonic()-start,1),round(best,6),round(bill['cost'],6),
                  round(shape['spare'],6),round(imp,2),round(shape['length_max'],1),flush=True)
        return merit
    seed = (14,.50,.214,1602.,5.172,.54,99.437,-.5281,.02089,.2698,.8810,.795,.0054,.03023,105.)
    bounds = BOUNDS+[(.003,.010),(.027,.034),(90.,145.)]
    if rich:
        seed = (14,.50,.214,1720.,5.172,.54,112.,-.56,.024,.28,.881,.795,.006,.034,110.)
        bounds = BOUNDS+[(.003,.014),(.028,.042),(90.,145.)]
    if weekly:
        seed = (13,.537,.236,1560.,8.3,.875,129.,-.74,.04,.28,.88,.795,.006,.034,105.)
    random_seed = 6840 if weekly else 6832 if rich else 6721 if staged else 5829
    if tag=='temperate':
        random_seed = 3981
        seed = (8,.5,.25,1538.,5.35,.57,110.,-.32,.00,.14,.859,.795,.0073,.03587,95.)
    differential_evolution(score,bounds,seed=random_seed,x0=seed,polish=False,
                           popsize=6,maxiter=rounds,tol=.00025,mutation=(.38,.88),recombination=.75)
    print('finished',count,round(monotonic()-start,2),flush=True)


def replay(lib,staged,rich,weekly,tag,capacity=None):
    from dataclasses import replace
    from sweep_check import test
    from closure import cycle
    from delay import design as blending
    from hybrid import size
    from mixing import shells
    from foil import K
    from model import OWN
    from axial import isolation,limit
    with (HERE/(tag+'_input.csv')).open() as stream:
        p = next(csv.DictReader(stream))
    x = parse(p)
    f = float(p['bore_L_kg'])
    assert abs(equivalent(f)-x.diameter)<2.e-5
    upper,pitch = cell(f)
    a2 = (BORE/2)**2
    w = a2*(1+1/f)
    lower = (w*w*log(w/a2)/4-w*(w-a2)/2+(w*w-a2*a2)/8)/(w-a2)
    assert lower<=upper<=1.05*lower
    opt = replace(setup(float(p['void']),int(p['ppm'])),cold_steps=960)
    if rich:
        opt = replace(opt,retained=3.8/3)
    if weekly:
        opt = replace(opt,supply=27.)
    if tag=='temperate':
        opt = replace(opt,supply=24.)
    if capacity is not None:
        opt = replace(opt,retained=capacity/3)
    out = []
    for m in ([1] if staged else [12,1,2]):
        inputs = {}
        s = test(p,lib,m,20,opt.margin,True,True,config=opt,details=inputs)
        y = inputs['flow']
        # Cancel the dummy slit volume. Only the same port/manifold test carries over.
        room = s['slack_L_kg']+s['gap_um']*.001*s['support_m2']/s['kg']
        shape = screen(x,opt,y,room,f)
        if weekly:
            s['adjusted_USD_t'] = s['weekly_USD_t']
        pkg = dict(case='shift',**s)
        film = cycle(p,pkg,lib,m=m,steps=960,config=opt)
        mix = blending(pkg,p)
        ripple = mix['allowed_ripple']-1.e-9
        extra = total = installed = None
        if ripple>0 and 'cycle_m3' in mix:
            hold = size(6,.0025,.01,ripple)
            cap = mix['cycle_m3']
            pipe = .5025*1.01*(1-2.**(-6))*cap
            extra = (mix['compression_add']+shells(pipe,1)['reference_t']
                     +shells(2*hold*cap,2)['reference_t'])
            total = film['subtotal_film_only']+extra
            installed = (5.84-total)/OWN
        ok = (shape['spare']>=0 and shape['pressure_Pa']<=shape['head_available']
              and shape['k_min']<=.1 and y['head_pa']<1000 and film['net']>=.95
              and s['valve_bar']+.25<=1 and s['hot_duty']<=LIMIT
              and film['max_CO2_loss_fraction']<.01 and total is not None
              and film['max_sweep_ppm']<s['sweep_limit_ppm'])
        collector = s['kg']/(2*HALF*1.e-6*1000)
        run = sqrt(.05*K*6.e-6*collector/(x.gamma*s['kg']))
        # A continuous straight passage and isolated perfectly stirred stages
        # are distinct idealizations. Price neither separation nor distributors.
        direct = limit(x,opt,s['q'],shape['velocity']*LENGTH*1.e-6)
        stage = isolation(x,opt,y,shape,12*m)
        media = y['first']+y['replacement']
        unit_price = 6*(1+(5.84-total)/media) if total else None
        by_capacity = total+media*(opt.retained-1) if total else None
        delta = film['increment']+extra if total else None
        r = dict(zones=12*m,capacity=3*opt.retained,media=media,max_price=unit_price,
                 coolest=s['coolest_USD_t']+delta if total else None,
                 weekly=s['weekly_USD_t']+delta if total else None,
                 even=s['even_USD_t']+delta if total else None,
                 same_heat=total+s['same_heat_charge'] if total else None,
                 same_heat_direct=s['same_heat_direct'],
                 tower=total+s['tower_floor'] if total else None,
                 reference=total+s['price_stress'] if total else None,
                 effective_UA=s['installed_UA'],thermal=s['thermal'],
                 same_price_per_mole=by_capacity,equivalent_um=x.diameter,pitch_um=pitch,
                 lower_um2=lower,upper_um2=upper,kg=s['kg'],q=s['q'],
                 hot_GJ=s['hot_duty'],raw_GJ=s['raw_duty'],net=film['net'],
                 film_loss=film['max_CO2_loss_fraction'],impurity=film['mean_impurity_ppm'],
                 **shape,collector_m2=collector,run_mm=run*1e3,controls=extra,
                 before_mixing=film['subtotal_film_only'],subtotal=total,budget=installed,
                 preliminary_ok=int(ok),**direct,**stage)
        out.append(r)
        if capacity is None:
            write(tag+'.csv',out)
        print(m*12,ok,total,shape['spare'],film['net'],flush=True)
    return out


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib',type=Path)
    cli.add_argument('--search',action='store_true')
    cli.add_argument('--staged',action='store_true')
    cli.add_argument('--rich',action='store_true',help='12 zones, 3.8 mol/kg capacity')
    cli.add_argument('--weekly',action='store_true',help='12 zones, 3.8 mol/kg and weekly downtime limits')
    cli.add_argument('--temperate',action='store_true',help='12 zones, 3.8 mol/kg, 19.6 C weather calendar')
    cli.add_argument('--rounds',type=int,default=32)
    opt=cli.parse_args()
    rich = opt.rich or opt.weekly or opt.temperate
    staged = rich or opt.staged
    tag = 'weekly' if opt.weekly else 'temperate' if opt.temperate else 'rich' if rich else 'staged' if staged else 'lattice'
    if opt.search:
        search(opt.lib,opt.rounds,staged,rich,opt.weekly,tag)
    else:
        replay(opt.lib,staged,rich,opt.weekly,tag)
