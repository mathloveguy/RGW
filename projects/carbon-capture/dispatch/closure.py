"""Return the variable exhaust to both membranes on a common stagger clock."""
import argparse
from collections import defaultdict
import csv
import ctypes as ct
from math import ceil,expm1
from statistics import fmean
from model import (HERE, Duty, OWN, layers, kinetics, unload, arr, GAS_DENSITY, write)
from conditioning import product_film, prepare, Z, Film, MODULE, MEMBRANE
from tandem import integrate, saturation, CO2, H2O, INERT, D, henry
from financed import TRIALS, hardware
from reproduce import parse


def front(t,keep,n):
    sat = saturation(303.15)
    ratio = min(saturation(273.15+t),H2O)
    first = raw = 0.
    for _ in range(8):
        raw = ratio/(1-ratio)*(D-first)
        first = (H2O-raw)*.01801528*henry(t)*(CO2-first)/(D-first+raw)
    assert raw>keep
    film = Film(thickness=5)
    def step(sweep,moist):
        loss = 0.
        for _ in range(16):
            def local(x,l):
                # Start at the wet feed end, where cumulative CO2 loss l = 0.
                a = D-first-l+keep+x
                b = INERT+sweep+moist+x+loss-l
                return ((keep+x)/a-(moist+x)/b,
                        (CO2-first-l)/a-(sweep+loss-l)/b,(keep+x)/a/sat)
            area,updated = integrate(local,raw-keep,film,n,reverse=True)
            if abs(loss-updated)<1e-12:
                return area,updated
            loss = updated
        raise ArithmeticError('front film iteration did not close')
    return step,first,raw


def cycle(row,y,library,m=12,n=512,steps=0,config=None,gas=None,diagnostics=None):
    x = parse(row)
    name = y['case']
    supply = TRIALS[name][1] if name in TRIALS else 22.
    ppm = int(row['ppm'])
    duty = config or hardware(name,x,Duty(supply=supply,void=float(row['void']),product_ppm=ppm))
    f,w,g,target,*_ = prepare(ppm)
    keep = w+Z*target
    dryer,liquid,wet = product_film(ppm,n)
    lower,first,raw = front(20.,keep,n)
    ps = 1e6-ppm
    q = float(y['q'])
    heel = duty.void*GAS_DENSITY
    slot = x.period/x.beds
    a,d = x.cold_slots,x.hot_slots
    bins = ceil((steps or 80*m)/a)
    ticks = a*bins
    step = slot/bins
    ctau,htau = kinetics(x.adsorb,x),kinetics(145.,x)
    cap = 3*duty.retained
    lean = cap/(1+x.drive**(-30))
    cfg = layers(x,duty,m)[1]
    data = arr([v for cell in cfg for v in cell])
    par = arr([f,INERT+keep-Z*f,Z,-expm1(-step/ctau),cap,lean,heel,d*slot,htau,step])
    size = len(cfg)
    work = (ct.c_double*size)()
    trace = (ct.c_double*(ticks*3+size))()
    run = ct.CDLL(str(library.resolve())).varying_feed
    run.argtypes = [ct.c_int]*3+[ct.POINTER(ct.c_double)]*6
    run.restype = ct.c_int
    if gas:
        ptr = ct.POINTER(ct.c_double)
        linked = ct.CDLL(str(gas.resolve())).diffuse_feed
        linked.argtypes = [ct.c_int,ct.c_int,ptr,ptr,ct.c_double,ct.c_double,ptr,ptr,ptr]
        linked.restype = ct.c_int
    # Dose and geometry are frozen at the package point, with no claim of retuning.
    phase = float(y['phase'])
    inlet = [f]*bins
    for iteration in range(1,15):
        mol = arr([q/(target*ticks)]*ticks)
        if gas:
            residuals = arr([0.,0.,0.])
            ok = linked(size,ticks,par,data,q/target,-5.,residuals,arr(inlet*a),trace)
            assert max(residuals[1],residuals[2])<1.e-7
        else:
            ok = run(size,ticks,30,par,data,mol,work,trace,arr(inlet*a))
        assert ok>0
        loaded = trace[3*ticks:]
        def sent(t):
            return sum(c[0]*(b-unload(b,lean,t,htau,c[4])) for c,b in zip(cfg,loaded))
        def cumulative(t):
            return sum(max(0.,sent((t+j)*slot)-heel) for j in range(d))
        lo,hi = 0.,1.
        for _ in range(35):
            middle = (lo+hi)/2
            if sent(middle*slot)<heel:
                lo = middle
            else:
                hi = middle
        edges = sorted({(j/bins-phase)%1 for j in range(bins)}|{0.,1.,hi})
        before = cumulative(0.)
        next_in = [0.]*bins
        sums = defaultdict(float)
        top = defaultdict(float)
        for s,t in zip(edges,edges[1:]):
            width = t-s
            if width<1e-12:
                continue
            b = int((((s+t)/2+phase)%1)*bins)
            residue = fmean(trace[3*(b+j*bins)] for j in range(a))
            moisture = keep-Z*(inlet[b]-residue)
            after = cumulative(t)
            gross = target*(after-before)/(q*width)
            before = after
            rich = gross*(1-liquid)
            pa,loss = dryer(rich,residue,moisture)
            sale = rich-loss
            final = sale*ppm/ps
            sweep = residue+loss
            moist = moisture+wet*rich-final
            fa,cross = lower(sweep,moist)
            next_in[b] += (CO2-first-cross)*(width*bins)
            flows = dict(sale=sale,vent=sweep+cross,drain=first+gross*liquid,
                         water=final+moist+raw-keep+H2O-raw+Z*gross-wet*rich,
                         gross=gross,loss=cross)
            for k,v in flows.items():
                sums[k] += width*v
            for k,v in dict(front=fa,rear=pa,downstream_loss=1-sale/gross if gross>0 else 0.,
                            humidity=1e6*moisture/(INERT+moisture+residue)).items():
                top[k] = max(top[k],v)
        residual = max(abs(p-r) for p,r in zip(inlet,next_in))
        if residual<1e-9:
            break
        inlet = next_in
    else:
        raise ArithmeticError('coupled feed did not converge')
    carbon = sums['sale']+sums['vent']+sums['drain']-CO2
    water = sums['water']-H2O
    assert abs(carbon)<1e-7 and abs(water)<1e-7
    steady = prepare(ppm)[6]
    machine = top['front']*(MODULE*OWN+MEMBRANE)+top['rear']*(200*OWN+MEMBRANE)
    delta = machine-steady-float(y['peak_extra_USD_t'])
    net = sums['sale']/CO2
    cold_inert = duty.void*100/(8.314462618*(273.15+x.adsorb))*trace[3*ticks-1]*INERT
    if diagnostics is not None and gas:
        diagnostics.update(inert=cold_inert,delivered=residuals[0])
    sold_per_kg = q*sums['sale']/target
    mixed = ppm+ps*cold_inert/(cold_inert+sold_per_kg)
    return dict(case=name,bins=bins,cells=m,nodes=n,iterations=iteration,
                residual=residual,CO2_balance=carbon,water_balance=water,
                min_feed=min(inlet),max_feed=max(inlet),mean_feed=fmean(inlet),
                steady_feed=f,front_m2=top['front'],product_m2=top['rear'],
                max_sweep_ppm=top['humidity'],max_CO2_loss_fraction=top['downstream_loss'],
                steady_cost=steady,peak_cost=machine,increment=delta,mean_impurity_ppm=mixed,
                net=net,pass_net=int(net>=.95),one_way=float(y['varying_net']),
                subtotal_film_only=float(y['adjusted_USD_t'])+delta)


def rows(a):
    inputs = {}
    for name in (a.prefix+'inputs.csv','finance_inputs.csv'):
        with (HERE/name).open() as f:
            for row in csv.DictReader(f):
                inputs[row.get('case',row.get('name'))]=row
    with (HERE/(a.prefix+'package.csv')).open() as f:
        samples = {r['case']:r for r in csv.DictReader(f)}
    for name in a.cases:
        r = cycle(inputs[name],samples[name],a.library,n=a.nodes)
        print(name,r['net'],r['max_CO2_loss_fraction'],r['increment'],flush=True)
        yield r


if __name__=='__main__':
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('library',type=Path)
    parser.add_argument('--prefix',default='')
    parser.add_argument('--cases',nargs='+',default=['shift','block','foil','fit','short','fast','bundle','bundle_year','deep'])
    parser.add_argument('--nodes',type=int,default=512)
    args=parser.parse_args()
    write(args.prefix+'closure.csv',rows(args))
