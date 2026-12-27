"""Joint thermal, capacity, vessel and switching screen. No validated process design."""
from dataclasses import dataclass
from functools import lru_cache
from math import ceil, floor, log, log1p, sqrt, pi
from common import OWN, M, FLOW, HEAT, STEAM, K, TARGET, ANNUAL, ANNUITY
from lifetime import cost, YEAR
from temperatures import FUG, DENSITY, R, split, contact, CO2, Film, membranes, Pinch
from drying import SPEC
from cost import pressure
from utilities import account, AUX, COOLING_DUTY
from burden import LABOR, MEMBRANE, MODULE
from search import MAX_GAS
from front import saturation
from switching import switching
from vessel import vessel, CHEAP, steel_GJ_t, LB_M3, KG_LB
from routing import circuits
from inlet import exchange
from blowdown import extra as bleed
from switching import COLD, HOT

LIMIT = STEAM+MAX_GAS
COOL = AUX/COOLING_DUTY
Z = .0352


@dataclass(frozen=True)
class Train:
    # N=-1 is relaxed. N=0 is isolated. N>=1 uses a hot equalization ladder.
    N: int = -1
    void: float = 2.125          # L free gas per kg active material
    turns: int = 210000
    retain: float = 1.          # remaining fraction of initial equilibrium swing
    price: float = 6.
    clean_swing: float = 3.
    speedup: float = 1.         # kinetic rate factor
    gamma: float = 143.1        # specific conductance W/(kg K)
    thermal: float = 300.       # installed USD/(kW/K)
    approach: float = .8
    seconds: float = 0.         # extra seconds per complete cycle
    shell: float = 1.           # vessel price multiplier
    steel: float = 0.           # fraction of outer wall thermally cycled
    basis: str = 'lean'
    units: int = 24
    life: int = 1000000         # valve actuations in full open and close pairs
    external: float = 0.
    enhance: float = 1.4
    precool: float = 20.
    staff: float = 1.
    gas_heat: float = 0.        # external kJ per mol transferred
    resistance_heat: float = 0. # additional thermal mass relative to active solid
    surface: float = 0.         # installed USD/m2, optional conduction check
    conductivity: float = .56
    fill: float = 1.            # volume left for active bed
    extra_void: float = 0.      # plenums within spare shell volume, L/kg
    chiller: bool = False
    cooling: bool = False
    thickness: float = 5.
    contacts: int = 12
    divert: float = 0.      # K maximum raw gas cooling in a separate preheater
    drop: float = 500.      # Pa additional raw gas drop
    gas_unit: float = 6000. # installed USD per kW/K on gas preheating
    multiplier: float = 3.  # delay from lower wall-to-bed heat transfer
    coolprice: float = COOL
    other: float = 0.
    joint: float = 0.       # MPa stress proxy for a common heat and pressure surface
    usd_lb: float = 0.      # installed metal cost lower estimate when joint
    coolant: float = 0.     # rise in K, zero preserves ideal sink with no routing charge
    head: float = 85.       # ft
    dynamic: bool = False   # resize gas valves to contact durations
    discharge: int = 0      # separate lower pressure inlets in addition to high header
    transfer: float = 0.    # extra transfer legs at the ideal pressure credit, if any
    returns: float = 1.     # cycles per gas transfer leg
    duty_share: float = 0.  # reserve part of the bed cycle for transfers



@lru_cache(maxsize=8192)
def feed(p,z,external,enhance,precool,chiller,cooling,thickness,contacts):
    try:
        d=membranes(p,z,t=precool,tail_ppm=2000.,lo=Film(thickness=5.),
                    hi=Film(thickness=thickness,external=external),enhance=enhance,n=512)
    except Pinch:
        return None
    split.cache_clear()
    mean,cuts=split(contacts,95,z,True,CO2-d['feed_co2'],d['gross'],d['tail_water'])
    fa,pa=d['feed_m2'],d['product_m2']
    pack=pressure(p,SPEC)
    dry=(pa+fa)*MEMBRANE+(MODULE*fa+200*pa)*OWN
    comp=pack['power']+pack['compression']*OWN/ANNUITY
    # Whole-plant rejection is affine in purchased and host heat.
    data=dict(d,partial=0.,power=pack['power'],heat_GJ_t=0.)
    h=account(data,t=precool,carnot_fraction=1/3 if chiller else None)
    key='including_cooling' if cooling else 'shared'
    c=account(dict(data,heat_GJ_t=1.),t=precool,carnot_fraction=1/3 if chiller else None)
    return d['gross'],mean/95,dry,comp,h[key],c[key]-h[key],d['capture']


@lru_cache(maxsize=100000)
def contact_time(a,t,f,speed):
    x,y=contact(0.,0.,f,cold=273.15+a,hot=273.15+t)
    return x/speed,y/speed


def terms(b,p,a,t,z=Z,q=2.42,wet=None):
    """Fixed pressure, temperatures and delivered swing. Return None for infeasible states."""
    prep=wet[:7] if wet else feed(p,z,b.external,b.enhance,b.precool,b.chiller,b.cooling,b.thickness,b.contacts)
    if not prep or p*z/(1+z)>=saturation(t+273.15):
        return None
    gross,mean,dry,comp,utility,slope,capture=prep
    h=R*(log(FUG[t,p]/b.approach**2)+mean)/(1/(273.15+a)-1/(273.15+t))
    # Cold and terminal void are credited pure CO2 even before allowing for purge.
    coldgas=.039334742*(307.15/(273.15+a))
    rise=(DENSITY[t,p]-coldgas)*(b.void+b.extra_void)
    hw=47.
    if wet:
        h,hw,dc=wet[7:]
        rise=dc*(b.void+b.extra_void)
        assert not b.discharge and b.N in (-1,0)
    lost=0. if b.N<0 else rise/(1+b.N)
    if b.discharge:
        route=bleed(p,t,a,b.void+b.extra_void,q,max(b.N,0),b.discharge,gross)
        if route is None:
            return None
        comp+=route['incremental_cost']
        lost=0.
    required=(q+lost)/(b.clean_swing*b.retain)
    if required>=1:
        return None
    flow=K*gross/q
    extra=(rise-lost)*b.gas_heat
    reaction=flow*((h+hw*z)*(q+lost)+extra)
    duty=reaction*.0036/FLOW
    if duty>=LIMIT:
        return None
    density=1000/(1+b.void)
    cap=1.5*flow*(1+b.resistance_heat)
    if b.joint:
        pressure_metal=2*(p-1)*.1*LB_M3*KG_LB/(b.joint*density*b.fill)
        specific=steel_GJ_t(1,a,t,1)*ANNUAL*1000/(t-a)
        cap+=flow*pressure_metal*specific
    elif b.steel:
        wall=vessel(p,flow*1200,n=b.units,density=density,fill=b.fill,scale=b.shell)
        cap+=b.steel*steel_GJ_t(wall['shell_t'],a,t,YEAR/1200)*FLOW/.0036/(t-a)
    delta=cap*(t-a)*.0036/FLOW
    high=min(1.,(LIMIT-duty)/delta)
    if high<=.0001:
        return None
    hot,cold=151.04-t,a-30
    if b.coolant:
        if b.coolant>=cold:
            return None
        cold=b.coolant/log(cold/(cold-b.coolant))
    factor=1000/(b.gamma*flow)
    ta,td=contact_time(a,t,required,b.speedup)
    amin,dmin=factor*reaction/cold,factor*reaction/hot
    if ta<amin or td<dmin:
        x,y=contact(amin*b.speedup,dmin*b.speedup,required,cold=273.15+a,hot=273.15+t)
        ta,td=x/b.speedup,y/b.speedup
    return (gross,dry,comp,utility,slope,capture,h,rise,lost,flow,reaction,duty,density,cap,
            delta,high,hot,cold,factor,ta,td)


def occupancy(b,p,a,t,params):
    """Separate flow, with the nominal 8 inch extra branch at 30 m/s."""
    extra=b.duty_share
    if b.dynamic and (b.N>0 or b.discharge):
        count=max(0,b.N)
        hot=DENSITY[t,p]
        cold=.039334742*307.15/(273.15+a)
        left=(hot-cold)/(1+count)
        through=0.
        if count:
            through+=log(hot/(cold+left))+log((hot-left)/cold)
        if b.discharge:
            through+=log((cold+left)/cold)
        extra+=through*params[9]*(b.void+b.extra_void)/(1000*b.units*30*pi*(.0254*8)**2/4)
    return extra


def evaluate(b,p,a,t,z,q,params,v,hold=0.):
    """At fixed unrecovered fraction v, charge the complete bed inventory once."""
    (gross,dry,comp,utility,slope,capture,h,rise,lost,flow,reaction,duty,density,cap,
     delta,high,hot,cold,factor,ta,td)=params
    reserve=occupancy(b,p,a,t,params)
    if v<=0 or v>high+1.e-9 or reserve>=1.:
        return None
    energy=duty+delta*v
    rec,trim,delay,external,fan=exchange(b,a,t,v,cap,hot,cold)
    rated=rec+trim+reaction*(1/hot+1/cold)
    seconds=max(360.,hold,(ta+td+b.seconds+(2*rec+trim+delay)*factor)/(1-reserve))
    mass=flow*seconds
    volume=mass/density
    metal=0.
    if b.joint:
        metal=2*(p-1)*.1*LB_M3*volume*b.usd_lb*OWN/(b.joint*b.fill)
    try:
        pv=dict(usd_t=0.) if b.joint else vessel(p,mass,n=b.units,fill=b.fill,scale=b.shell,density=density)
    except ValueError as error:
        if 'outside' in str(error):
            return None
        raise
    # The fixed reference count and exposure fractions make the switches a price proxy.
    ca,cd=(ta/seconds,td/seconds) if b.dynamic else (COLD,HOT)
    if ca*b.units<1 or cd*b.units<1:
        return None
    branches=(0 if b.N<=0 else 2)+b.transfer+b.discharge
    sv=switching(volume,p,legs=branches,basis=b.basis,units=b.units,
                 events=max(1,b.N,b.returns),life=b.life,period=seconds,cold=ca,hot=cd)
    if b.discharge and b.N>1:
        def low(e):
            return switching(volume,p,legs=b.discharge,basis=b.basis,units=b.units,
                       events=e,life=b.life,period=seconds,cold=ca,hot=cd)['usd_t']
        sv['usd_t']+=low(1)-low(max(1,b.N,b.returns))
    if b.dynamic:
        if (min(cold*sv['ads'],hot*sv['des'])*mass*b.gamma/(1000*b.units)
                < reaction-1.e-7):
            return None
        if b.N>0 and b.units-sv['ads']-sv['des']<2:
            return None
        if b.N>0 or b.discharge:
            assert sv['leg']=='1x8'
    utility_switch=pump=0.
    if b.coolant:
        utility_switch,pump=circuits(reaction,sv['ads'],sv['des'],b.coolant,b.head,b.units)
    life,n,first,later=cost(mass,seconds,b.turns,b.price)
    area=sqrt(volume*1000*rated/(6*b.conductivity))
    hx=max(b.thermal*rated*OWN,b.surface*area*OWN,metal)+b.gas_unit*external*OWN
    heat=max(0.,energy-STEAM)*HEAT
    cooling=utility+energy*slope+fan
    nohardware=comp+dry+cooling+b.staff*LABOR+heat+hx+first+later
    total=nohardware+pv['usd_t']+sv['usd_t']+b.other+utility_switch+pump
    return dict(bar=p,cold=a,hot=t,z=z,q=q,units=b.units,levels=b.N,void=b.void,
                rise=rise,reload=lost,mean_heat=h,rec=1-v,heat_GJ=energy,
                seconds=seconds,ta=ta,td=td,bed_capture=capture,mass=mass,volume=volume,
                UA=rated,area=area,life_y=life,renewals=n,compression=comp,membranes=dry,
                staff=b.staff*LABOR,utility=cooling,heat=heat,hx=hx,initial=first,
                later=later,subtotal=nohardware,vessel=pv['usd_t'],switch=sv['usd_t'],
                flow_fraction=reserve,other=b.other,total=total,room=TARGET-total,utility_switch=utility_switch,extra_pump=pump)


def score(b,p,a,t,z=Z,q=2.42,detail=0,wet=None):
    """Optimize sensible heat recovery. detail 0 for ranking, 1 for dense local checks."""
    params=terms(b,p,a,t,z,q,wet)
    if not params:
        return None
    reserve=occupancy(b,p,a,t,params)
    high=params[15]
    kink=(STEAM-params[11])/params[14]
    best=None

    def attempt(v,hold=0.):
        nonlocal best
        row=evaluate(b,p,a,t,z,q,params,v,hold)
        if row and (best is None or row['total']<best['total']):
            best=row
        return row

    for frac in (1.,.9,.75,.6,.4,.2,.1):
        attempt(high*frac)
    attempt(kink)
    if high>.12:
        attempt(.06)
        attempt(.09)
    if best is None or not detail:
        return best
    # Calendar purchases jump just before a renewal at year 30.
    # Test those kinks and an optional dwell to reach the same replacement date.
    for i in range(1,51):
        attempt(high*i/50)
    for n in range(3,10):
        threshold=30*YEAR/(n*b.turns)
        lo,hi=.00001,high
        def length(v):
            c,hot,cold,f=params[13],params[16],params[17],params[18]
            rec,trim,delay,_,_=exchange(b,a,t,v,c,hot,cold)
            return max(360.,(params[19]+params[20]+b.seconds+f*(
                2*rec+trim+delay))/(1-reserve))
        if length(hi)<threshold<=length(lo):
            for _ in range(40):
                mid=(lo+hi)/2
                if length(mid)>threshold:
                    lo=mid
                else:
                    hi=mid
            attempt(lo)
            for v in (high,1-best['rec'],kink):
                if lo<v<=high:
                    attempt(v,threshold)
    for step in (.002,.0002,.00002,.000002):
        center=1-best['rec']
        for k in range(-6,7):
            attempt(center+step*k)
    return best
