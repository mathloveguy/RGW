"""Independent replay of an integer-slot 66 bar design. No optimizer imports.

Usage: python3 delivery_check.py rows.csv [--index -1] [--cells 3] [--ticks 240]
Use the exact cell and tick counts of the input simulation. The input row
must retain the dispatch search columns and a scenario name in 'case'.
"""
import argparse
import csv
from math import exp, log, sqrt

# Fixed dryer outlet and gross requirement inherited from the 66 bar design.
R = .008314462618
I, F, W, Z = .633, .30724052308120486, .0012970005310669569, .0352
G = 1.0031228346728023
C = .95*.3075*G
CUTS = (0,14,27,39,49,58,66,73,79,84,88,92,95)
FLOW = 1181467*.95/8760
K = FLOW*1e6/(3600*44.0095)
OWN = (.0884+(11089624+3548680*1.25+5323019)/671212000)/(FLOW*7446)


def temperature_time(k, micron):
    return ((micron*1e-6)**2/(30*4.11e-12*sqrt(k)) +
            exp(23.21/R*(1/k-1/318))/.0136)


def check(row, cells, ticks, aged=False, order=30):
    x = {k:float(v) for k,v in row.items() if k in {
        'drive','period','adsorb','rise','beta','bias','slope','diameter',
        'gamma','throttle','cold_lmtd','q','drop_bar','subtotal'}}
    n, a, d = (int(float(row[k])) for k in ('beds','cold_slots','hot_slots'))
    void = .0225 if aged else .020
    capacity = 2.85 if aged else 3.
    slot = x['period']/n
    dt = a*slot/ticks
    cold_k = x['adsorb']+273.15
    lift = R*cold_k*418.15/(418.15-cold_k)
    qmin = capacity*x['drive']**order/(1+x['drive']**order)
    heel = 2.0473877388*void
    cold_tau = temperature_time(cold_k,x['diameter'])
    hot_tau = temperature_time(418.15,x['diameter'])
    approach = 1-exp(-dt/cold_tau)
    mol = x['q']/(C*ticks)
    cfg = []
    for i,j in zip(CUTS,CUTS[1:]):
        u = j/95-.5
        c, w = F-C*j/95, W+Z*C*(1-j/95)
        total = I+c+w
        step = c/total*x['drive']*exp(-x['bias']-u*x['slope'])
        h = (lift*log(57.65985/step/x['drive'])+
             Z*max(47.,lift*log(1.78390*total/(w*x['drive']**2))))
        cfg.extend([(exp(x['beta']*u)*(j-i),step,h)]*cells)
    weights = [r[0]/sum(b[0] for b in cfg) for r in cfg]
    cold_lim = [.001*x['gamma']*x['cold_lmtd']*dt/r[2] for r in cfg]
    hot_lim = [.001*x['gamma']*6.04*x['throttle']/r[2] for r in cfg]

    def release(i, initial, t):
        excess = initial-qmin
        constant = max(0.,excess/hot_lim[i]-hot_tau)
        if t<=constant:
            return t*hot_lim[i],hot_lim[i]
        left = (excess-hot_lim[i]*constant)*exp((constant-t)/hot_tau)
        return excess-left,left/hot_tau

    def denom(co2):
        return co2+I+W+Z*(co2-F+C)

    # Bisection on change in solid loading, not on outlet mole flow.
    start = [qmin+heel]*len(cfg)
    for _ in range(60):
        loaded = start.copy()
        trace = []
        for j in range(ticks):
            inlet = F
            nitro = 0.
            for idx,(_,step,_) in enumerate(cfg):
                per = weights[idx]/mol
                initial = loaded[idx]
                low = -approach*initial
                high = min(inlet/per, cold_lim[idx],approach*(capacity-initial))
                for _ in range(39):
                    mid = (low+high)/2
                    out = inlet-mid*per
                    eq = capacity/(1+(step*denom(out)/out)**order)
                    if mid > approach*(eq-initial):
                        high = mid
                    else:
                        low = mid
                delta = (low+high)/2
                inlet -= delta*per
                loaded[idx] += delta
                nitro += weights[idx]*I/denom(inlet)
            trace.append(inlet)
        new = [z-release(i,z,d*slot)[0]+heel for i,z in enumerate(loaded)]
        if max(abs(u-v) for u,v in zip(new,start))<1.e-9:
            break
        start = new
    else:
        raise ValueError("cyclic iteration failed")
    delivered = mol*sum(F-r for r in trace)
    inert = void*.1/(R*cold_k)*nitro
    rate = K*G/x['q']
    kg = rate*x['period']

    def total(t):
        moles = power = flow = 0.
        for i,z in enumerate(loaded):
            value,derivative = release(i,z,t)
            moles += weights[i]*value
            flow += weights[i]*derivative
            power += weights[i]*value*cfg[i][2]
        return moles,flow,power

    hot_moles,_,heat = total(d*slot)
    assert abs(hot_moles-heel-delivered)<1e-7
    values = dict(kg=kg,delivered=delivered,net=.95*delivered/x['q'],
                  reaction_kW=rate*heat, inert_ppm=999800*inert/(inert+x['q']/G),
                  thermal=x['gamma']*kg*.001*150*OWN)
    for key,v in values.items():
        expected = float(row[key])
        if abs(v-expected)>2e-6*max(1.,abs(v)):
            raise ValueError(f'{key} {v} vs {expected}. Check discretization and duty.')
    items = ('drying compression labor cooling_fan heat thermal shell shell_rep gas_switch '
             'fluid_switch accumulator buffer_switch first replacement').split()
    assert abs(sum(float(row[key]) for key in items)-x['subtotal'])<1e-6

    # A hot bed first fills the void. Sum all beds after their individual delays.
    lo,hi = 0.,d*slot
    for _ in range(44):
        mid = (lo+hi)/2
        if total(mid)[0]<heel:
            lo = mid
        else:
            hi = mid
    delay = hi
    assert delay<slot
    def merged(t):
        mass = flow = 0.
        for k in range(d):
            age = t+k*slot
            m,r,_ = total(age)
            mass += max(0.,m-heel)
            if age>=delay:
                flow += r
        return mass,flow
    mean = (hot_moles-heel)/slot
    peak = merged(delay)[1]/mean
    # Monotone rate between events. Check extrema of cumulative mass-minus-mean.
    points = [0.,delay,slot]
    for lo,hi in ((0.,delay),(delay,slot)):
        for _ in range(35):
            mid = (lo+hi)/2
            if merged(mid)[1]>mean:
                lo = mid
            else:
                hi = mid
        points.append(mid)
    residual = [merged(t)[0]-mean*t for t in points]
    buffer_mol = (max(residual)-min(residual))*kg/n
    # Reprice only the initial compressor plus upkeep using the existing linear transfer.
    work = (3.54392492+x['drop_bar']*(3.67570533-3.54392492))*12490/162.862/53.55780011
    cost = work*FLOW*1.10*550*(347.15/254.8)*2*OWN
    extra = cost*(peak-1)

    # Average residual sweep humidity per stagger phase at the converged cold profile.
    # Exact time-step weighting even when slots are not an integer count of ticks.
    wet = []
    for r in range(ticks):
        v = sum(trace[(r+k*ticks)//a] for k in range(a))/a
        wet.append(1e6*(W+Z*(v-F+C))/denom(v))
    # A direct partition uses the whole available temperature difference.
    # A fluid loop with two equal series resistances needs twice the conductance
    # on each leg. Hold the same installed surface and solve the new time budget.
    cp = 1.65 if aged else 1.5
    swing = 145.-x['adsorb']
    idle = slot*(n-a-d)-(30. if aged else 0.)
    norm = idle*x['gamma']/(1000*cp)
    def duty(legs):
        def need(s):
            return (legs*(1/s-1)+log(1+s*swing/6.04)+
                    log(1+s*swing/x['cold_lmtd']))
        if need(1)>norm:
            raise ValueError('not enough time for trim heating and cooling')
        lo,hi = 0.,1.
        for _ in range(46):
            residual = (lo+hi)/2
            if need(residual)>norm:
                lo = residual
            else:
                hi = residual
        return 1-hi,(rate*(heat+cp*swing*hi))*.0036/FLOW
    base_recovery,base_heat = duty(2)
    loop_recovery,loop_heat = duty(4)
    assert abs(base_recovery-float(row['recovery']))<2.e-6
    assert abs(base_heat-float(row['required_GJ']))<2.e-6
    steam = 327628*1162*1.055056e-6*(3/7)/FLOW
    cooling = ((674328+581474)/7446+2120*.06728)/(632*1.055056)
    extra_heat = (4.61/1.055056*(max(0.,loop_heat-steam)-max(0.,base_heat-steam))+
                  cooling*(loop_heat-base_heat))
    return dict(**values, peak_ratio=peak, delay_s=delay, buffer_mol=buffer_mol,
                buffer_kg=buffer_mol*.0440095, peak_premium=extra,
                peak_subtotal=x['subtotal']+extra, loop_recovery=loop_recovery,
                loop_heat_GJ_t=loop_heat,loop_subtotal=x['subtotal']+extra_heat,
                loop_and_peak_subtotal=x['subtotal']+extra_heat+extra,
                min_sweep_ppm=min(wet),max_sweep_ppm=max(wet))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('rows')
    cli.add_argument('--index',type=int,default=-1)
    cli.add_argument('--cells',type=int,default=3)
    cli.add_argument('--ticks',type=int,default=240)
    args = cli.parse_args()
    with open(args.rows) as f:
        row = list(csv.DictReader(f))[args.index]
    print('case',row['case'])
    values = check(row,args.cells,args.ticks,'aged' in row['case'],
                   20 if row['case']=='broader' else 30)
    for key,value in values.items():
        print(key,round(value,7))
