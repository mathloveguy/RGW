"""Necessary cold uptake under axial gas diffusion. See AXIAL.md for assumptions."""
import argparse
import csv
from math import log, sqrt
from model import (HERE, GAS_DENSITY, INERT, Z, Duty, kinetics, layers, prepare, write)
from financed import hardware, TRIALS, LINKS
from reproduce import parse

D = 1.65e-5            # m²/s, ambient binary gas proxy, distinct from solid transport


def limit(x,duty,q,uL):
    """A necessary bound in a single uniform straight path, cyclic steady state."""
    phi,w,g,target = prepare(duty.product_ppm)[:4]
    ta = x.period*x.cold_slots/x.beds
    cap = 3*duty.retained
    heel = GAS_DENSITY*duty.void + cap/(1+x.drive**(-duty.order))
    cold = kinetics(x.adsorb,x)
    _,cuts = layers(x,duty,1)
    n = duty.order
    base = INERT+w+Z*(target-phi)
    total = base+(1+Z)*phi
    tail = (phi-target)/(base+(1+Z)*(phi-target))
    switch = (cap-q)/(cap+heel)
    assert 0<switch<1 and 0<tail<1

    # Integral from s to 1 of an upper bound on the mean local CO2 flow
    # divided by inlet total molar flow. Allow release of the hot heel and lean equilibrium loading.
    def amount(s):
        t = max(s,switch)
        return ((1-s)*phi-(target/q)*(
            -heel*(t*t-s*s)/2 + (1-t)*(q-cap*(1-t)/2)))/total

    s = 0.
    records = []
    for weight,step,_,k,_ in cuts:
        # The largest rate per unit mole fraction is at the first of
        # saturation by heat and the unconstrained maximum of Hill(y)/y.
        occ = min((n-1)/n,k*cold/cap)
        tangent = step*(occ/(1-occ))**(1/n)
        slope = cap*occ/(cold*tangent)
        records.append((weight,min(cap,k*ta),slope*ta,amount(s)))
        s += weight
    assert abs(s-1.)<1.e-12
    def upper(pe):
        return sum(m*min(qmax,b*(tail+pe*integral)) for m,qmax,b,integral in records)
    lo,hi = 0.,100.
    if upper(hi)<q:
        raise ValueError('Uptake capacity below the requested dose')
    for _ in range(50):
        mid = (lo+hi)/2
        if upper(mid)<q:
            lo = mid
        else:
            hi = mid
    pe = uL/D
    return dict(mean_exit_max=tail,uL_micro_m2_s=uL*1.e6,Pe=pe,Pe_min=hi,
                D_max_micro_m2_s=uL*1.e6/hi,upper_at_proxy=upper(pe),upper_at_tenth=upper(10*pe),
                single_path_fails=int(upper(pe)<q))


def isolation(x,duty,y,shape,stages):
    """Optimistic separate flow-interruption budget, nominal inlet volume."""
    n = stages-1
    pe = log(1+n/1.e-4)
    q = prepare(duty.product_ppm)[5]*(x.adsorb+273.15)/(307.15*x.cold_slots)
    # Assume one velocity head per link with density 1.25 kg/m^3.
    # Use the full remaining channel head and no additional loss.
    density = 1.25
    pressure = max(0.,shape['head_available']-shape['pressure_Pa'])
    unit = y['kg']/x.beds
    available = max(0.,shape['spare'])*.001*unit
    minimum = n*n*q*pe*D*density/(2*pressure) if pressure else None
    velocity = sqrt(2*pressure/(n*density))
    return dict(link_Pe=pe,link_head=pressure,link_speed=velocity,
                link_min_m3=minimum,link_room_m3=available,
                link_fits=int(minimum is not None and minimum<=available))


def samples(prefix,paths):
    points = {}
    for path in paths:
        with (HERE/path).open() as f:
            for p in csv.DictReader(f):
                points[p.get('case',p.get('name'))] = p
    with (HERE/(prefix+'package.csv')).open() as stream:
        for y in csv.DictReader(stream):
            name = y['case']
            if name not in LINKS:
                continue
            x = parse(points[name])
            duty = hardware(name,x,Duty(supply=TRIALS[name][1],
                            void=float(y['void']),product_ppm=int(y['water_ppm'])))
            ud = prepare(duty.product_ppm)[5]*(x.adsorb+273.15)/(307.15*x.cold_slots)
            length = LINKS[name][0]*.001
            area = float(y['support_m2'])/x.beds
            volume = area*float(y['gap_um'])*1.e-6
            uL = ud*length*length/volume
            need = float(y['q'])
            yield dict(case=name,target=need,**limit(x,duty,need,uL))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    cli.add_argument('--inputs',nargs='+',default=['inputs.csv','finance_inputs.csv'])
    a = cli.parse_args()
    write(a.prefix+'axial.csv',samples(a.prefix,a.inputs))
