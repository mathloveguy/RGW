"""Search the tandem design under heat rejection costs. Writes group minima and counts."""
from math import ceil
from dataclasses import replace
from tandem import Film, C, D, H2O, HOT, K, GPU, PRESS, SPEC, design, saturation
from utilities import account, CAPITAL, UPKEEP, COOLING_DUTY, AUX
from cost import LOW, U_HIGH
from report import write

PENALTY = (AUX+CAPITAL+UPKEEP)/COOLING_DUTY


def candidate(p,z,t,stages,film=5.,heel=2000.,divisions=128,**kw):
    comp = dict(lo=Film(thickness=film),hi=Film(thickness=film),tail_ppm=heel)
    comp.update(kw)
    x = design(p,z,stages,t=t,n=divisions,heat_penalty=PENALTY,**comp)
    if x is None:
        return None
    g = account(x,t)
    chill = account(x,t,carnot_fraction=1/3)
    nppm = x['product_m2']*1/film*GPU*PRESS/K*1.e6
    return dict(t=t,film=film,heel_ppm=heel,**x,**g,with_chiller=chill['including_cooling'],
                N2_ppm_if_one_barrer=nppm)


def grid(t,stages,film=5.,heel=2000.,step=.002,bars=range(9,71),lower=0.,upper=1.,
         divisions=128,**kw):
    ps = min(H2O,saturation(t+273.15))
    zs = range(ceil(max(lower,ps/(1-ps)*.8)/step),
               ceil(min(upper,D*ps/(1-ps)/C)/step))
    winners = {}
    evaluated = feasible = 0
    for i in zs:
        z=i*step
        for p in bars:
            if z*p/(1+z)>=saturation(HOT):
                continue
            evaluated += 1
            x = candidate(p,z,t,stages,film,heel,divisions,**kw)
            if x is None:
                continue
            feasible += 1
            for k in ('including_cooling','shared','partial'):
                if k not in winners or x[k]<winners[k][k]:
                    winners[k]=x
    print(t,stages,film,heel,step,evaluated,feasible,flush=True)
    if not winners:
        return
    for metric,x in winners.items():
        yield dict(rank=metric,dz=step,attempts=evaluated,eligible=feasible,**x)


def explore():
    for t in (20.,25.,30.,40.):
        for stages in (5,12):
            items = list(grid(t,stages))
            if items:
                x=items[0]
                for row in items:
                    yield row
                yield from grid(t,stages,step=.0002,bars=range(x['p']-2,x['p']+3),
                                lower=x['z']-.003,upper=x['z']+.003,divisions=256)


def studies():
    scenarios = {'thin':{},'thicker':dict(film=15.),'thick':dict(film=50.),
                 'dry_sweep':dict(heel=0.),'wet_sweep':dict(heel=3000.),
                 'higher_water':dict(enhance=1.8),'low_water':dict(enhance=1.),
                 'drier_product':dict(ppm=120),'wetter_product':dict(ppm=350),
                 'expensive_modules':dict(low_cost=100.,high_cost=400.),
                 'reference_exchanger':dict(prices=replace(SPEC,u=U_HIGH)),
                 'two_year_life':dict(prices=replace(SPEC,life=2)),
                 'solid_30':dict(prices=replace(SPEC,solid=30.)),
                 'pressure_package':dict(prices=replace(SPEC,compressor=1087.,package=3.)),
                 'gas_return_5pct':dict(void=.10625),'thermal_mass':dict(cp=2.46),
                 'reference_combined':dict(cp=2.46,void=.10625,film=50.,
                                           prices=replace(LOW,compressor=1087.,package=3.))}
    for p,n in ((28,5),(32,12)):
        for tag,args in scenarios.items():
            x=candidate(p,.036,20.,n,divisions=4096,**args)
            if x is not None:
                yield dict(test=tag,**x)
            else:
                print(tag,p,n,'no candidate')
        a = candidate(p,.036,20.,n,divisions=4096)
        b = candidate(p,.036,20.,n,divisions=8192)
        for k in ('feed_m2','product_m2','capture','partial','including_cooling'):
            assert abs(a[k]/b[k]-1)<.00001


if __name__=='__main__':
    write('sensitivity.csv',studies())
    write('tandem.csv',explore())
