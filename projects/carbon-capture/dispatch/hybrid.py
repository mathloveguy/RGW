"""Delay splitting followed by two mixed stages. No waveform model needed."""
import csv
import argparse
from math import pi, sin, sqrt, fsum, exp, expm1
from functools import lru_cache
from mixing import shells
from model import HERE, OWN, write

TERMS = 4096


@lru_cache(None)
def attenuations(levels,split,timing):
    """Largest possible magnitude of each harmonic under static branch errors."""
    vals = []
    for k in range(1,TERMS+1):
        size = 1.
        for j in range(1,levels+1):
            freq = k/2**j
            gap = max(0.,abs(freq-round(freq))-freq*timing)
            size *= sqrt(max(0.,1-(1-4*split**2)*sin(pi*gap)**2))
        vals.append((size,(2*pi*k)**2))
    return vals


def ripple(coeff,h):
    """Twice the sum over positive modes plus an integral bound on the tail."""
    return 2*fsum(a/(1+b*h*h) for a,b in coeff)+2/((2*pi*h)**2*TERMS)


def size(levels,split,timing,allow):
    coeff = attenuations(levels,split,timing)
    lo,hi = 0.,1.
    while ripple(coeff,hi)>allow:
        hi *= 2
    for j in range(26):
        mid = (lo+hi)/2
        if ripple(coeff,mid)<=allow:
            hi = mid
        else:
            lo = mid
    return hi


def exact(levels,allow):
    # Maximum response to a periodic impulse of unit mean after two equal stages.
    def excess(a):
        return a*exp(a/expm1(a)-1)/(-expm1(-a))-1
    low,high = 0.,1.
    while excess(high)<allow:
        high *= 2
    for _ in range(42):
        mid = (low+high)/2
        if excess(mid)>allow:
            high = mid
        else:
            low = mid
    return 1/(2**levels*low)


def study(prefix):
    with (HERE/(prefix+'delay.csv')).open() as f:
        for row in csv.DictReader(f):
            if not row['cycle_m3']:
                continue
            allow = float(row['allowed_ripple'])-1.e-9
            v = float(row['cycle_m3'])
            cost = 5.84-OWN*float(row['hardware_cap'])
            for k,err,shift in [(0,0.,0.),(4,0.,0.),(4,.0025,.01),(6,.0025,.01),(6,.01,.03)]:
                h = size(k,err,shift,allow)
                delay = (.5+err)*(1+shift)*(1.-2.**(-k))*v
                mixing = 2*h*v
                pipe = shells(delay,1)['reference_t']
                tanks = shells(mixing,2)['reference_t']
                ideal_h = ideal_m3 = ideal_total = None
                if err==shift==0:
                    ideal_h = exact(k,allow)
                    assert ideal_h<=h+1.e-7
                    ideal_m3 = 2*ideal_h*v
                    ideal_total = cost+pipe+shells(ideal_m3,2)['reference_t']
                yield dict(exact_h=ideal_h,exact_tanks_m3=ideal_m3,exact_cost=ideal_total,case=row['case'],levels=k,split_error=err,delay_error=shift,
                           ripple_max=allow,stage_h=h,branch_m3=delay,mixed_m3=mixing,
                           combined_m3=delay+mixing,pipe_proxy=pipe,vessels=tanks,
                           subtotal=cost+tanks+pipe,three_pipe=cost+tanks+3*pipe,
                           available_USD=(5.84-cost-tanks)/OWN)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    a = cli.parse_args()
    write(a.prefix+'hybrid.csv',study(a.prefix))
