"""Matched 66 bar series-bed screen. Run from the carbon-capture tree."""
import csv
import ctypes as ct
import sys
from dataclasses import dataclass
from functools import lru_cache
from math import exp, expm1, log, log1p, pi
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'pressure' / 'model'))
from common import ANNUAL, ELEC, FLOW, HEAT, HOURS, K, OWN, STEAM, read
from bed import CUTS, FW, INERT, WET, Z, unload
from conditioning import prepare, FACTOR
from bores import RHO_IN, RHO_OUT, RAW, UPLIFT, renewal, select
from switching import bank
from cost import POWER as WORK
from front import R, ldf
from lifetime import cost
from plant import LIMIT
from qualified import HOT as GAS_DENSITY, humid
from routing import circuits
from staged import tail
from storage import chord
from vessel import CHEAP, vessel
from blowdown import VARIABLE

BASE = humid(drive=.9)
WATER = {float(r['f']): {k: float(v) for k,v in r.items()} for r in read('water')}
CW = (60-32)*5/9
TOWER = 632*1.055056                         # GJ/h, whole B6 tower
VARIABLE_CW = ((674328+581474)/ANNUAL+(1310+690+120)*ELEC/FLOW)/(TOWER/FLOW)
POWER_CW = ELEC+.0036*VARIABLE_CW
OLD_CW = BASE[5]
CAPITAL_CW = (14799000*671212/480070)*OWN/(TOWER/FLOW)


@dataclass(frozen=True)
class Design:
    beds: int = 9
    cold_slots: int = 5
    hot_slots: int = 2
    period: float = 1780.
    adsorb: float = 34.
    rise: float = 1.5
    gamma: float = 143.1                     # W/(kg K)
    beta: float = -.2875
    bias: float = 0.
    slope: float = .08
    drive: float = .9
    throttle: float = .7
    diameter: float = 525.                   # equivalent kinetic diameter in microns


@dataclass(frozen=True)
class Duty:
    supply: float = CW
    head: float = 100.
    void: float = .020
    product_ppm: int = 200
    precool: float = 20.
    margin: float = 0.                       # reduce feed per kg, resize the bed
    retained: float = 1.
    support_L_kg: float = 0.
    conductive_loss: float = 0.
    pore_L_kg: float = 0.      # part of the particle envelope AND of total gas
    depth_scale: float = 1.    # preserve diffusion time on changing pore volume
    slit_mm: float = 0.        # 0 selects the case default
    order: int = 30
    cuts: tuple = ()       # empty selects the reference twelve cuts
    cold_steps: int = 0     # isolate chamber count from time resolution
    ballast: float = 0.                      # additional sensible mass fraction
    dead: float = 0.                         # seconds for transfers and settling
    heel_full: bool = True
    shell_life: int = 0                      # 0 grants 30 years
    fit_density: float = 1000.               # active solid before gas, kg/m³


def load(path):
    global run
    run = ct.CDLL(str(Path(path).resolve())).trajectory
    run.argtypes = [ct.c_int]*3+[ct.POINTER(ct.c_double)]*5
    run.restype = ct.c_int


def arr(data):
    return (ct.c_double*len(data))(*data)


def layers(x, duty, m):
    # Keep the hot step and water ratio common. Tilt only the dry cold step.
    args = prepare(duty.product_ppm,duty.precool)[4]
    lift = R/(1/(273.15+x.adsorb)-1/418.15)
    dt = x.adsorb-duty.supply
    cold = x.rise/log(dt/(dt-x.rise))
    rows = []
    cuts = duty.cuts or CUTS
    for i,j in zip((0,)+cuts, cuts):
        p,w = tail(j,*args)
        u = j/95-.5
        onset = p*x.drive*exp(-x.bias-x.slope*u)
        h = lift*log(WET/(onset*x.drive)) + Z*max(47.,lift*log(FW/(w*x.drive**2)))
        rows.append(((j-i)*exp(x.beta*u), onset, h))
    total = sum(r[0] for r in rows)
    return cold, [(wt/total/m, onset, h, .001*x.gamma*cold/h,
                   .001*x.gamma*6.04*x.throttle/h)
                  for wt,onset,h in rows for _ in range(m)]


def kinetics(t, x):
    return -1/log1p(-ldf(t+273.15,1,.5,x.diameter*1e-6)[0])


def column(x, duty, m, ticks, bits, history=None):
    """One cold hold, a closed hot return, then cyclic steady state per solid kg."""
    F,W,G,TARGET,_,INLET,_,_ = prepare(duty.product_ppm,duty.precool)
    spacing = x.period/x.beds
    ta,td = spacing*x.cold_slots,spacing*x.hot_slots
    cold,cfg = layers(x,duty,m)
    cap = 3*duty.retained
    lean = cap/(1+x.drive**(-duty.order))
    tc,th = kinetics(x.adsorb,x),kinetics(145.,x)
    dt = ta/ticks
    density = 100/(8.314462618*(x.adsorb+273.15))
    heel = duty.void*(GAS_DENSITY-(0 if duty.heel_full else density/(1+Z)))
    data = arr([v for row in cfg for v in row])
    params = arr([F,INERT+W+Z*(TARGET-F),Z,-expm1(-dt/tc),cap,lean,heel,td,th,dt])
    n = len(cfg)
    work = (ct.c_double*n)()
    trace = (ct.c_double*(ticks*3+n))()

    def balance(q, save=False):
        mol = arr([q/(TARGET*ticks)]*ticks)
        count = run(n,ticks,duty.order,params,data,mol,work,trace if save else None)
        if not count:
            raise ArithmeticError("no periodic solution")
        return sum(row[0]*v for row,v in zip(cfg, work))

    # Locate the service boundary. Check the final cycle itself.
    lo,hi = .45,cap
    for _ in range(bits):
        q = (lo+hi)/2
        if balance(q)>=q:
            lo = q
        else:
            hi = q
    q = lo*(1-duty.margin)
    delivered = balance(q,True)
    if delivered < q-2.e-8:
        return None
    loaded = trace[3*ticks:]
    if history is not None:
        history.extend(trace)
    rate = K*G/q
    kg = rate*x.period
    unit = kg/x.beds
    sale = q/G
    inert = duty.void*density*trace[3*ticks-1]*INERT
    flows = trace[:ticks*3:3]
    peak_tail = max(flows)
    sweep = max(sum(flows[(r+k*ticks)//x.cold_slots] for k in range(x.cold_slots))
                for r in range(ticks))/x.cold_slots
    moisture = W+Z*(sweep-F+TARGET)
    sweep_max = 1e6*moisture/(INERT+sweep+moisture)
    tail_flow = (INLET/x.cold_slots*(INERT+W+Z*(TARGET-F)+peak_tail*(1+Z))
                 /(INERT+W+Z*TARGET+F))
    cold_peak = unit*max(trace[1:3*ticks:3])
    # The hot duty and release rate are nonincreasing within each hot hold.
    def hot(t):
        amount = heat = gas = power = 0.
        for (wt,_,h,_,limit),start in zip(cfg,loaded):
            b = unload(start,lean,t,th,limit)
            r = wt*min(limit,(b-lean)/th)
            amount += wt*(start-b)
            heat += h*wt*(start-b)
            gas += r
            power += h*r
        return amount,heat,gas,power
    left,right = 0.,td
    for _ in range(28):
        mid = (left+right)/2
        if hot(mid)[0]<heel:
            left = mid
        else:
            right = mid
    h = hot(td)
    assert abs(h[0]-heel-delivered)<2e-6
    reaction = rate*h[1]
    starts = [hot(i*spacing) for i in range(x.hot_slots)]
    peak = unit*sum(s[3] for s in starts)
    if not right < spacing:
        return None
    peak_ratio = sum(hot(right+i*spacing)[2] for i in range(x.hot_slots))*spacing/delivered
    # Over one stagger interval find the maximum deficit at supply=demand.
    left2,right2 = 0.,spacing
    for _ in range(20):
        mid = (left2+right2)/2
        shifted = [hot(mid+i*spacing) for i in range(x.hot_slots)]
        if unit*sum(s[3] for s in shifted)>reaction:
            left2 = mid
        else:
            right2 = mid
    deficit = unit*sum(a[1]-b[1] for a,b in zip(shifted,starts))-mid*reaction
    return dict(peak_ratio=peak_ratio,water_ppm=duty.product_ppm,sweep_max=sweep_max,
                dry_end_limit=66*duty.product_ppm/FACTOR,q=q, delivered=delivered, net=.95*delivered/q, kg=kg,
                cold_lmtd=cold, hot_gas=heel, inert_ppm=(1e6-duty.product_ppm)*inert/(inert+sale),
                cold_kW=cold_peak, steam_kW=unit*starts[0][3], tail_m3_s=tail_flow,
                peak_m3_s=unit*hot(right)[2]/(1000*GAS_DENSITY),
                reaction_kW=reaction, peak_kW=peak, buffer_GJ=deficit/1e6,
                gas_contact_s=right, cold_tau=tc, hot_tau=th)


def recovery(x, duty, y, legs=2):
    """Minimum unrecovered fraction fitting the idle window, plus UA accounting."""
    cp = 1.5*(1+duty.ballast)
    dt = 145-x.adsorb
    c, h = y['cold_lmtd'], 6.04
    idle = x.period*(1-(x.hot_slots+x.cold_slots)/x.beds)-duty.dead
    def cycles(v):
        return legs*(1/v-1)+log1p(v*dt/h)+log1p(v*dt/c)
    available = idle*x.gamma/(1000*cp)
    if cycles(1)>available:
        return None
    left,right = 0.,1.
    for _ in range(45):
        v = (left+right)/2
        if cycles(v)>available:
            left = v
        else:
            right = v
    v = right
    cap = cp*y['kg']/x.period
    trim = cap*(log1p(v*dt/h)+log1p(v*dt/c))
    rec = cap*(1/v-1)
    avg = trim+rec+y['reaction_kW']*(1/h+1/c)
    fixed = .001*y['kg']*x.gamma
    thermal = y['reaction_kW']+cap*v*dt
    return dict(recovery=1-v, required_GJ=thermal*.0036/FLOW, ua_mean=avg,
                ua_fixed=fixed, ua_rec=rec, ua_trim=trim, free_s=idle)


def storage(x, y):
    top = WATER[1.]
    low = WATER[x.throttle]
    liquid = 2e6*y['buffer_GJ']/(top['h']-low['h'])
    steam = (y['peak_kW']-y['reaction_kW'])/low['latent']
    if steam < 1.e-6:
        return 0.,0.
    area = steam*3600/(220*low['p'])
    candidates = []
    for n in range(1,25):
        for fill in (.5,.6,.7,.8,.85,.9):
            v = liquid/top['rho']/fill
            free = n*3*chord(fill)*(v/(n*.75*pi))**(2/3)
            try:
                pv = vessel(top['p'],v*max(1.,(area/free)**1.5),n=n,density=1.)
            except ValueError:
                continue
            candidates.append(pv['usd_t'])
    if not candidates:
        raise ArithmeticError('buffer outside price correlation')
    branch = bank(steam/2.50,2.50,300,'lean',30.,.5)
    return min(candidates),2*valve(branch[0],branch[5],x.period/x.beds)


def valve(usd,torque,period):
    return usd*(UPLIFT*OWN+renewal(HOURS*3600/period,1e6)/ANNUAL) + (
        torque*pi*POWER_CW/(.15*period*1000*FLOW))


@lru_cache(maxsize=4096)
def ports(q):
    return select(q,True,35.)


def prices(x, duty, y):
    _,_,_,_,_,INLET,dry,cooling = prepare(duty.product_ppm,duty.precool)
    n = x.beds
    # Keep the existing 34 C sizing allowance on colder gas. Scale volume
    # on hotter gas while retaining the 34 C density for a pressure-loss stress.
    expansion = max(1.,(x.adsorb+273.15)/307.15)
    f = ports(expansion*INLET/x.cold_slots)
    e = ports(expansion*y['tail_m3_s'])
    p = bank(y['peak_m3_s'],93.,600,'lean',30.,.5)
    dp = p[6]/1e5
    extra_work = (WORK[65]-WORK[66])*dp
    eq = (f[2]*INLET*RHO_IN+e[2]*y['tail_m3_s']*x.cold_slots*RHO_OUT)*expansion/RAW
    extra_fan = max(0.,eq-1000)*RAW/1000/.7/FLOW
    routes = n*valve(f[0]+e[0]+p[0],f[1]+e[1]+p[5],x.period)
    pulse = y['steam_kW']
    cold = y['cold_kW']
    switches = circuits(cold,1.,cold/pulse,x.rise,duty.head,n)[0]
    # Replace the imputed pump on reaction heat if hydraulic duty is higher.
    kw = y['reaction_kW']*9.80665*duty.head*.3048/(.8*4180*x.rise)
    pump = max(0.,kw-1310*y['reaction_kW']*.0036/TOWER)
    avg_heat = y['required_GJ']
    fan_power = RAW/.7/FLOW
    rejection = (cooling+avg_heat*OLD_CW-fan_power*ELEC)/OLD_CW
    rejection += .0036*(extra_work+extra_fan+pump/FLOW)
    utility = rejection*VARIABLE_CW+(fan_power+extra_fan+pump/FLOW)*ELEC
    shell = vessel(66,y['kg'],n=n,scale=CHEAP,
                   density=1000/(1000/duty.fit_density+duty.support_L_kg+duty.void-duty.pore_L_kg))['usd_t']
    rep = shell/OWN*renewal(HOURS*3600/x.period,duty.shell_life)/ANNUAL
    life,_,first,rest = cost(y['kg'],x.period,210000)
    buffer, steam_valves = storage(x,y)
    lines = dict(drying=dry, compression=BASE[3]+extra_work*(VARIABLE-.0036*OLD_CW),
                 labor=1066625*1.25/ANNUAL, cooling_fan=utility,
                 heat=HEAT*max(0.,avg_heat-STEAM), thermal=y['ua_fixed']*150*OWN/(1-duty.conductive_loss),
                 shell=shell,shell_rep=rep, gas_switch=routes, fluid_switch=switches,
                 accumulator=buffer,buffer_switch=steam_valves,first=first,replacement=rest)
    subtotal = sum(lines.values())
    new_cooling = CAPITAL_CW*rejection
    premium = (y['peak_ratio']-1)*(lines['compression']-(WORK[66]+extra_work)*ELEC)
    return dict(**lines, peak_premium=premium, head_pa=eq, drop_bar=dp, life=life, rejected_GJ=rejection,
                pump_kW=pump, area=n*(f[5]+e[5]), subtotal=subtotal,
                flow_price=subtotal+(y['ua_mean']-y['ua_fixed'])*150*OWN,
                new_tower=subtotal+new_cooling, reference_prices=subtotal+lines['thermal']
                +(shell+rep)*(1/CHEAP-1), room=5.84-subtotal)


def evaluate(x,duty,m=3,ticks=240,bits=14,legs=2,history=None):
    if x.adsorb<=duty.supply+x.rise or x.hot_slots+x.cold_slots>=x.beds:
        return None
    y = column(x,duty,m,ticks,bits,history)
    if not y:
        return None
    energy = recovery(x,duty,y,legs)
    if not energy:
        return None
    y.update(energy)
    try:
        price = prices(x,duty,y)
    except (ValueError,ArithmeticError):
        return None
    return dict(**y,**price,valid=int(y['required_GJ']<=LIMIT and
                y['inert_ppm']+duty.product_ppm<=500 and y['net']>=.95 and price['drop_bar']<=1.))


def write(file, rows):
    with (HERE/file).open('w',newline='') as stream:
        out = None
        for row in rows:
            if out is None:
                out = csv.DictWriter(stream,fieldnames=list(row),lineterminator='\n')
                out.writeheader()
            out.writerow({k: round(v,10) if isinstance(v,float) else v for k,v in row.items()})
            stream.flush()
