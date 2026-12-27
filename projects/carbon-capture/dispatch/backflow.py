"""Continuous bores with finite axial gas diffusion and no isolating plates."""
import argparse
from dataclasses import replace
import csv
import ctypes as ct
from math import expm1,log,sqrt
from pathlib import Path
from model import HERE, Z, INERT, GAS_DENSITY, FLOW, ELEC, prepare, kinetics, layers, arr, write
from lattice import setup, PORE
from faces import MU
from axial import D, limit
from reproduce import parse


def open_bore(space,diameter):
    """Redistribute ALL remaining space using the favorable equal-area annulus."""
    def aperture(pore):
        f = space-pore
        a2 = .25
        m = a2*(1+1/f)
        low = (m*m*log(m/a2)/4-m*(m-a2)/2+(m*m-a2*a2)/8)/(m-a2)
        return diameter*sqrt(pore/(30*low))
    lo,hi = .01*space,.99*space
    for _ in range(60):
        a,b = (2*lo+hi)/3,(lo+2*hi)/3
        if aperture(a)>aperture(b):
            hi = b
        else:
            lo = a
    pore = .5*(lo+hi)
    return pore,aperture(pore)


def solve(library,x,duty,q,pe,m,ticks):
    run = ct.CDLL(str(library.resolve())).diffuse
    ptr = ct.POINTER(ct.c_double)
    run.argtypes = [ct.c_int,ct.c_int,ptr,ptr,ct.c_double,ct.c_double,ptr]
    run.restype = ct.c_int
    f,w,g,target = prepare(duty.product_ppm)[:4]
    cfg = layers(x,duty,m)[1]
    data = arr([e for c in cfg for e in c])
    cap = 3*duty.retained
    lean = cap/(1+x.drive**(-30))
    tc,th = kinetics(x.adsorb,x),kinetics(145.,x)
    dt = x.period*x.cold_slots/(x.beds*ticks)
    par = arr([f,INERT+w+Z*(target-f),Z,-expm1(-dt/tc),cap,lean,
               duty.void*GAS_DENSITY,x.hot_slots*x.period/x.beds,th,dt])
    output = arr([0.,0.,0.])
    cycles = run(len(cfg),ticks,par,data,q/target,pe,output)
    got,balance,err = output
    if cycles<1 or balance>1.e-6 or err>1.e-6:
        raise ArithmeticError((cycles,balance,err))
    return dict(zones=len(cfg),ticks=ticks,cycles=cycles,uptake=got,
                removal_on_bed_feed=got*target/(q*f),balance=balance,max_flux_error=err)


def rows(library,tests):
    for tag in tests:
        with (HERE/(tag+'_input.csv')).open() as f:
            point = next(csv.DictReader(f))
        with (HERE/(tag+'.csv')).open() as f:
            options = list(csv.DictReader(f))
        faces = tag=='faces'
        r = options[0]
        if faces:
            r = min((z for z in options if z['pass_model']=='1' and float(z['stagnant'])==0),
                    key=lambda z:float(z['total']))
        x = parse(point)
        duty = replace(setup(float(point['void']),int(point['ppm'])),retained=3.8/3)
        q = float(r['q'])
        # Remove the interstage hardware, retain manifold, seat, and any purge stub.
        space = float(point['bore_L_kg'])
        if faces:
            space += .015+sum(float(r[k]) for k in ('link_L_kg','plenum_L_kg','spare_L_kg'))
        else:
            space += PORE+float(r['spare'])
        pressure = float(r['head_Pa' if faces else 'head_available'])
        pore,diameter = open_bore(space,x.diameter)
        pe = pressure*(diameter*1.e-6)**2/(32*MU*D)
        analytic = limit(x,duty,q,pe*D)
        gas = prepare(duty.product_ppm)[5]*(x.adsorb+273.15)/307.15
        head_target = pressure*analytic['Pe_min']/pe
        blower = max(0.,head_target-1000)*gas*ELEC/(.7*1000*FLOW)
        for test,m,ratio in [('nominal',1,1.),('nominal',4,1.),('no_dispersion',1,1.),
                             ('no_dispersion',8,1.),('resized',4,.90)]:
            target = ratio*q
            used = 1.e7 if test=='no_dispersion' else pe
            sol = solve(library,x,duty,target,used,m,960)
            # Allow more mass at fixed dose rate in a separate uptake test.
            # Hold nominal pressure and inlet flow. No cost credit or claim
            # of global monotonicity from the bracketing calculation.
            crossing = None
            if test=='resized':
                lo,hi = pe,1.e5
                if sol['uptake']>=target:
                    crossing = pe
                elif solve(library,x,duty,target,hi,m,960)['uptake']>=target:
                    for _ in range(14):
                        mid = sqrt(lo*hi)
                        if solve(library,x,duty,target,mid,m,960)['uptake']>=target:
                            hi = mid
                        else:
                            lo = mid
                    crossing = hi
            yield dict(case=tag,test=test,space=space,pore=pore,diameter_um=diameter,head=pressure,
                       original_q=q,test_q=target,test_Pe=used,original_min_Pa=head_target,
                       blower_USD_t=blower,Pe_cross=crossing,
                       solid_factor=crossing/pe if crossing else None,**analytic,**sol)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('library',type=Path)
    cli.add_argument('--cases',nargs='+',default=['rich','faces'])
    a=cli.parse_args()
    write('backflow.csv',rows(a.library,a.cases))
