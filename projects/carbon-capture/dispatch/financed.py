"""Search with chiller cost in the objective and a feed-per-kg reserve."""
from dataclasses import asdict,replace
from functools import lru_cache
from time import monotonic
import argparse
import csv
from integrated import evaluate_joint, CASES
from plant_cost import choices, hours, shutdown
from model import HERE, Duty, load, write, HEAT, LIMIT, STEAM
from tune_dispatch import design, BOUNDS
from reproduce import parse

# Set the cold-side mean temperature difference using a nominal water inlet.
# Hourly control subsequently varies both water flow and inlet temperature.
TRIALS = {
    'flat': ('year', 27., 'even'),
    'summer': ('shift', 22., 'coolest'),
    'block': ('year', 27., 'weekly'),
    'transfer': ('fluid', 27., 'even'),
    'foil': ('shift', 22., 'coolest'),
    'bridge': ('fluid_shift', 22., 'coolest'),
    'worn': ('shift', 22., 'coolest'),
    'warm_foil': ('year', 27., 'weekly'),
}


# Path in mm and effective pore diffusivity relative to the reference law.
LINKS = {'short':(.010,1.), 'medium':(.050,25.), 'fast':(.20,400.)}
TRIALS.update({k:TRIALS['summer'] for k in (*LINKS,'fit')})
BUNDLE = {'bundle':16,'bundle_loop':16,'bundle_year':16,'deep':32}
LINKS.update({k:(.010,1.) for k in BUNDLE})
TRIALS.update(deep=TRIALS['summer'],bundle=TRIALS['summer'],bundle_loop=TRIALS['bridge'],bundle_year=TRIALS['block'])


def hardware(name,x,duty):
    if name in LINKS:
        path,boost = LINKS[name]
        duty = replace(duty,pore_L_kg=.003,depth_scale=(.003*boost/.5)**.5,slit_mm=path)
    elif name not in ('foil','bridge','worn','warm_foil','fit'):
        return duty
    gauge = 12. if name=='worn' else 6.
    thickness = duty.depth_scale*x.diameter/(20**.5)
    volume = gauge/(2*thickness)*1000/duty.fit_density
    if name in BUNDLE:
        volume /= BUNDLE[name]
        duty = replace(duty,conductive_loss=.05)
    ballast = volume*2.7*.935/1.5
    return replace(duty,support_L_kg=volume,ballast=ballast,dead=30.,
                   retained=.95 if name=='worn' else 1.,
                   shell_life=210000)


@lru_cache(None)
def calendar(rule):
    if rule in ('even','coolest'):
        return hours('MI',2024,rule)
    return shutdown('MI',2024,rule)


def value(name,x,duty,m,bits):
    case,_,rule = TRIALS[name]
    duty = hardware(name,x,duty)
    ans = evaluate_joint(case,x,duty,m,bits)
    if not ans:
        return None
    a,y,z = ans
    bill = next(choices(x,duty,z,calendar(rule),[500.]))
    merit = a['merit']-a['priced']+bill['cost']
    if name in BUNDLE:
        merit += 180*max(0.,.0011-a['physical_slack'])+.02*max(0.,z['inert_ppm']+duty.product_ppm-487)
    if name=='deep':
        reach = BUNDLE[name]*x.diameter*1e-6*duty.depth_scale*(1+duty.void)/20**.5
        needed = 1000*x.gamma*reach**2/.05
        merit += 20*max(0.,needed-.10)
        if needed>.10:
            a['pass_screen'] = 0
    return dict(merit=merit,pass_screen=a['pass_screen'],hot_GJ=a['hot_GJ'],
                gas_GJ=a['gas_GJ'],physical_slack=a['physical_slack'],
                inerts=z['inert_ppm'],sweep=z['sweep_max'],proxy_net=z['net'],
                **bill),a,y,z


def optimize(name,rounds,m):
    from scipy.optimize import differential_evolution
    start = monotonic()
    count = 0
    best = 100.
    history = []
    def score(v):
        nonlocal best,count
        count += 1
        duty = Duty(supply=TRIALS[name][1],void=float(v[13]),
                    product_ppm=5*round(float(v[14])/5),margin=.001)
        x = design(v[:12],float(v[12]),duty)
        if x.cold_slots<2 or x.hot_slots<1 or x.cold_slots+x.hot_slots>=x.beds:
            return 99.
        try:
            result = value(name,x,duty,m,14)
        except ArithmeticError:
            return 98.
        if not result:
            return 97.
        a = result[0]
        if a['merit']<best:
            best = a['merit']
            history.append(dict(name=name,evaluation=count,**asdict(x),void=duty.void,
                                ppm=duty.product_ppm,**a))
            write('finance_search_'+name+'.csv',history)
            print(name,count,round(monotonic()-start,1),round(best,5),
                  a['pass_screen'],round(a['cost'],5),flush=True)
        return a['merit']
    seed = (13,.537,.236,1370.,8.3,.875,121.,-.74,.04,.28,.88,.795,255.,.0305,100)
    if name in ('foil','bridge','worn'):
        seed = (8,.5,.25,1540.,5.5,.55,116.,-.645,.014,.194,.876,.795,235.,.03025,105)
    bounds = BOUNDS+[(145.,435.),(.023,.034),(90.,155.)]
    if name in LINKS:
        seed = (10,.50,.20,1830.,5.55,.55,128.,-.65,.02,.255,.88,.795,310.,.0310,100)
        bounds = BOUNDS+[(150.,660.),(.024,.034),(90.,155.)]
    if name in BUNDLE:
        seed = (10,.50,.20,1530.,5.4,.53,115.,-.65,.02,.255,.88,.795,285.,.0305,100)
        if name=='bundle_year':
            seed = (13,.537,.236,1470.,8.3,.875,124.,-.74,.04,.28,.88,.795,285.,.0305,100)
    if name=='deep':
        # Initialize near the two-cell 16-depth result. Limit the effective-k target.
        seed = (14,.50,.214,1602.,5.172,.54,99.437,-.5281,.02089,.2698,.8810,.795,244.2,.03023,110)
    differential_evolution(score,bounds,seed=1904,x0=seed,polish=False,
                           popsize=6,maxiter=rounds,tol=.0004,mutation=(.4,.90),recombination=.75)
    print('finished',name,count,round(monotonic()-start,2),flush=True)


def report(points,m):
    out,tests = [],[]
    for row in points:
        name = row['name']
        case,t,rule = TRIALS[name]
        duty = Duty(supply=t,void=float(row['void']),product_ppm=int(row['ppm']),margin=.001)
        x = parse(row)
        bill,a,y,z = value(name,x,duty,m,20)
        out.append(dict(name=name,case=case,rule=rule,supply=t,cells=m,**bill))
        for year in (2022,2023,2024):
            for key in ('even','coolest','weekly','fixed_weekly'):
                if year==2022 and key=='fixed_weekly':
                    continue
                count = hours('MI',year,key) if key in ('even','coolest') else shutdown('MI',year,key)
                for opt in choices(x,duty,z,count):
                    tests.append(dict(name=name,year=year,schedule=key,**opt))
        write('financed.csv',out)
        write('calendar_cost.csv',tests)
        print(name,bill['pass_screen'],bill['cost'],flush=True)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('lib')
    cli.add_argument('--search',nargs='+',choices=list(TRIALS))
    cli.add_argument('--select',nargs='+')
    cli.add_argument('--cells',type=int)
    cli.add_argument('--rounds',type=int,default=38)
    args = cli.parse_args()
    load(args.lib)
    if args.search:
        for name in args.search:
            optimize(name,args.rounds,args.cells or 2)
    else:
        if args.select:
            rows = []
            for file in args.select:
                with open(file) as f:
                    row = list(csv.DictReader(f))[-1]
                rows.append(dict(name=row['name'],evaluation=row['evaluation'],
                                 **asdict(parse(row)),void=row['void'],ppm=row['ppm']))
            write('finance_inputs.csv',rows)
        with (HERE/'finance_inputs.csv').open() as f:
            report(list(csv.DictReader(f)),args.cells or 12)
