"""Counterfactual design requirements. No material is claimed to meet them."""
from functools import lru_cache
from math import expm1, log, log1p
from cost import (LOW, ANNUITY, FLOW, HEAT, STEAM, TARGET, K, GAS,
                  pressure, charge)
from front import R, saturation, ldf

CO2 = .3075
H2O = .0595
COLD = 313.15
HOT = 413.15
Z = .03
Q = 2.42
SPEED = 360
LIFT = R/(1/COLD-1/HOT)
MASS = K/Q



def tail(cut, z=Z, dry_feed=False, leak=0., gross=1., residual=0.):
    """Cut in percentage points of original kiln CO2, after water transfer."""
    water = z*CO2*gross*(95-cut)/100 if dry_feed else H2O-z*CO2*gross*cut/100
    water += residual
    gas = 1-H2O-CO2*gross*cut/100+water-leak
    return (CO2*(1-gross*cut/100)-leak)/gas, water/gas


@lru_cache(None)
def split(n, end=95, z=Z, dry_feed=False, leak=0., gross=1., residual=0.):
    """Weighted minimum over strict series splits in whole percentage points."""
    endpoint = -log(tail(end,z,dry_feed,leak,gross,residual)[0])
    if n == 1:
        return end*endpoint, (end,)
    return min((split(n-1,i,z,dry_feed,leak,gross,residual)[0]+(end-i)*endpoint, split(n-1,i,z,dry_feed,leak,gross,residual)[1]+(end,))
               for i in range(n-1,end))


def design(n, bar, z=Z, drive=.8, void=0., cold=COLD, ideal=False, cp=1.5, dry_feed=False, leak=0., gross=1., residual=0.):
    """A different tunable sharp isostere per stage, common discharge header."""
    area, cuts = split(n,95,z,dry_feed,leak,gross,residual)
    assert 0 <= tail(95,z,dry_feed,leak,gross,residual)[1] < saturation(cold)
    assert z*bar/(1+z) < saturation(HOT)
    # Pure CO2 approximation at the header pressure for the hot chemical potential.
    f = bar if ideal else float(GAS[bar]['fugacity_bar_140C'])
    lift = R/(1/cold-1/HOT)
    h = lift*(log(f/(drive*drive))+area/95)
    heats = [lift*log(f/(drive*drive*tail(k,z,dry_feed,leak,gross,residual)[0])) for k in cuts]
    calc = sum((j-i)*a for i,j,a in zip((0,)+cuts,cuts,heats))/95
    assert abs(h-calc) < 1e-10
    # Hold *delivered* capacity fixed. Additional gas must be adsorbed internally.
    refill = void*float(GAS[bar]['mol_L_140C'])/Q
    reaction = K*gross*(h+47*z)*(1+refill)
    cap = cp*MASS*gross
    delta = HOT-cold
    # Exchanger for heat recovery, heater at 151.04 C, coolers with 30 C water.
    def surface(r):
        residual = (1-r)*delta
        rec = cap*r/(1-r)
        up = reaction/11.04 + cap*log(1+residual/11.04)
        down = reaction/(cold-303.15) + cap*log(1+residual/(cold-303.15))
        heat = (reaction+residual*cap)*.0036/FLOW
        return rec,up,down,heat
    return h, heats, surface, reaction


def contact(a_min, d_min, required, diameter=.000525, porosity=.5, cold=COLD, hot=HOT):
    """Minimum paired isothermal seconds for a specified fraction of the ideal swing."""
    assert 0 < required < 1
    ta, td = [-1/log1p(-ldf(t,1,porosity,diameter)[0]) for t in (cold,hot)]
    total = 1/required-1
    # Loss variables x=1/(exp(t/tau)-1) add to the inverse utilization penalty.
    def loss(t, tau):
        if t == 0:
            return float('inf')
        return 1/expm1(min(700,t/tau))
    a, d = loss(a_min,ta), loss(d_min,td)
    if a+d <= total:
        return a_min, d_min
    lo, hi = max(0.,total-d), min(a,total)
    for _ in range(55):
        x = (lo+hi)/2
        y = total-x
        if ta*y*(1+y) > td*x*(1+x):
            lo = x
        else:
            hi = x
    return max(a_min,ta*log1p(1/x)), max(d_min,td*log1p(1/y))


def best(n, bar, s=LOW, reserve=0., metric='cost', gamma=None, kinetics=False,
         equipment_adder=0., duty_limit=None, heat_penalty=0., **params):
    """minimize subtotal or maximize the installed budget per kW/K for all duties."""
    assert not s.oil, 'Direct thermal link only'
    h, heats, surface, react = design(n,bar,**params)
    delivery = pressure(bar,s)
    base = sum(delivery.values())+equipment_adder*(delivery['compression']+delivery['dryer'])
    mass = MASS*params.get('gross',1.)
    media = sum(charge(mass,s).values())
    factor = 1000/(gamma*mass) if gamma else 0.
    cold = params.get('cold',COLD)
    t1, t2 = react*factor/(cold-303.15), react*factor/11.04
    extra = 0.
    if kinetics:
        assert cold == COLD
        required = (Q+params.get('void',0.)*float(GAS[bar]['mol_L_140C']))/3
        if required >= 1:
            return None
        extra = sum(contact(t1,t2,required))-t1-t2
    price = s.unit*s.install
    top = None
    # 0.1 percentage point grid plus the point at which paid heat disappears.
    full, zero = surface(0)[3], surface(0)[3]-mass*params.get('cp',1.5)*(HOT-params.get('cold',COLD))*.0036/FLOW
    special = max(0,min(.999,(full-STEAM)/(full-zero)))
    bound = max(0.,(full-duty_limit)/(full-zero)) if duty_limit else 0.
    if bound > .999:
        return None
    for r in [i/1000 for i in range(int(bound*1000),1000)]+[special,bound]:
        if r < bound:
            continue
        rec,up,down,heat = surface(r)
        cycle = max(SPEED,(2*rec+up+down)*factor+extra)
        fixed = base + HEAT*max(0., heat-STEAM) + cycle*media
        rated = rec+up+down
        cap = ANNUITY*rated*(1+equipment_adder)
        budget = (TARGET-fixed-reserve)/cap
        if metric == 'price' and budget <= 0:
            continue
        subtotal = fixed+cap*price
        first = fixed+rec*price*ANNUITY*(1+equipment_adder)
        rank = {'cost': subtotal+heat*heat_penalty, 'price': -budget, 'partial': first}[metric]
        if top is None or rank < top[0]:
            g = 1000*(rated+rec)/(mass*cycle)  # simultaneous sides, W/kg/K
            top = rank, dict(n=n,bar=bar,h=h,r=r,heat=heat,rec=rec,heater=up,cooler=down,
                             partial=first,total=subtotal,price=budget,gamma=g,base=fixed,
                             seconds=cycle,sorbent=media*cycle,
                             cuts='-'.join(map(str,split(n,95,params.get('z',Z),params.get('dry_feed', False),params.get('leak',0.),params.get('gross',1.),params.get('residual',0.))[1])))
    return top[1] if top else None
