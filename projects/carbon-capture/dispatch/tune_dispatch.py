"""Optional search. Each scenario optimizes its own bed, with the stated costs."""
import argparse
from dataclasses import asdict, replace
from time import monotonic
from model import Design, Duty, LIMIT, evaluate, load, write
from annual import seasonal

STRESS = Duty(retained=.95, void=.0225, ballast=.10, dead=30., fit_density=940.,
              shell_life=210000)
# The last three arguments are equivalent diffusion diameter (microns), price field, duty.
CASES = {
    'fixed': (525.,'subtotal',Duty()),
    'thin': (300.,'subtotal',Duty()),
    'warm': (300.,'subtotal',Duty(supply=24.8)),
    'aged': (300.,'subtotal',STRESS),
    'thin_limit': (150.,'subtotal',Duty()),
    'standard': (300.,'reference_prices',Duty()),
    'mean': (300.,'flow_price',Duty()),
    'warm_aged': (300.,'subtotal',replace(STRESS,supply=24.8)),
    'cool': (300.,'subtotal',Duty(supply=11.)),
    'broader': (300.,'subtotal',Duty(order=20)),
    'season': (300.,'even',Duty(supply=22.)),
    'loop': (300.,'even',Duty(supply=22.)),
    'coolest': (300.,'coolest',Duty(supply=22.)),
    'reserve': (300.,'coolest',Duty(supply=22.)),
    'loop_cold': (300.,'peak',Duty()),
    'loop_cool': (300.,'peak',Duty(supply=11.)),
    'loop_thin': (150.,'peak',Duty(supply=11.)),
    'loop_aged': (300.,'peak',STRESS),
}

# Relative lengths are rounded to whole stagger intervals, with one or more
# intervals for recovery. A continuous vector lets the search also change n.
BOUNDS = [(5,16),(.25,.59),(.16,.42),(900,2950),(4.5,15.),(.35,.92),
          (40.,165.),(-1.,.65),(-.14,.19),(-.28,.35),(.805,.949),(.6,.8)]
SEED = (9,.55556,.22222,1710.,8.,.7,88.,-.30,0.,.08,.90,.7)


def design(v,diameter,duty):
    n,a,b,time,lift,rise,gamma,beta,bias,slope,drive,throttle = map(float,v)
    n = round(n)
    return Design(n,round(a*n),round(b*n),time,max(20.,duty.supply+lift),
                  min(100/9,lift*rise),gamma,beta,bias,slope,drive,
                  round(throttle,1),diameter)


def legs(name):
    return 4 if name.startswith('loop') else 2


def merit_cost(name,x,duty,y):
    key = CASES[name][1]
    if key in ('even','coolest'):
        return seasonal(x,duty,y,schedule=key,capital=100. if name=='reserve' else 0.)['priced']
    if key=='peak':
        return y['subtotal']+y['peak_premium']
    return y[key]


def optimize(name, rounds, m, seed, out):
    from scipy.optimize import differential_evolution
    start = monotonic()
    diameter,key,duty = CASES[name]
    best = float('inf')
    count = 0
    progress = []

    def score(v):
        nonlocal best, count
        count += 1
        x = design(v,diameter,duty)
        if x.cold_slots<2 or x.hot_slots<1 or x.cold_slots+x.hot_slots>=x.beds:
            return 99.
        try:
            y = evaluate(x,duty,m,80*m,14,legs(name))
        except ArithmeticError:
            return 98.
        if not y:
            return 97.
        # Avoid searching along the purity cutoff without numerical margin.
        merit = (merit_cost(name,x,duty,y)+35*max(0.,y['required_GJ']-LIMIT+.001)+
                 .025*max(0.,y['inert_ppm']-298)+max(0.,y['drop_bar']-.98))
        if merit < best:
            best = merit
            progress.append(dict(case=name,evaluation=count,objective=best,
                                 **asdict(x),**y))
            write(out,progress)
            print(name,count,round(monotonic()-start,2),round(best,6),
                  round(y['subtotal'],6),round(y['inert_ppm'],1),flush=True)
        return merit

    differential_evolution(score,BOUNDS,x0=SEED,seed=seed,polish=False,
                           popsize=6,maxiter=rounds,tol=.0005,atol=0,
                           mutation=(.4,.9),recombination=.75)
    print('finished',name,count,round(monotonic()-start,2),flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library')
    parser.add_argument('cases',nargs='+',choices=list(CASES))
    parser.add_argument('--rounds',type=int,default=45)
    parser.add_argument('--cells',type=int,default=3)
    parser.add_argument('--seed',type=int,default=2812)
    parser.add_argument('--prefix',default='search_')
    a = parser.parse_args()
    load(a.library)
    for case in a.cases:
        optimize(case,a.rounds,a.cells,a.seed,a.prefix+case+'.csv')
