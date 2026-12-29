"""Fiban A1 in a thin mat. Counterfactual response, hourly inlet chemistry and thermal gate."""
from math import log, pi
from contact import dry, wet, inventory
from weather_io import P_ATM, K, G, T, X, R, MC, MW, sat

R_DRY = .80
CUT = 5000.             # Pa CO2
FILL = .00335/9.e-6    # kg/m3
AREA_MASS = FILL*.001   # kg/m2 of face for 1 mm
VOLUME = .586/FILL      # m3/kg communicating pore gas
AIR_END = 1000.         # Pa residual dry inert partial pressure
REF_SPEED = 85.e-6/60 / (pi*(.0107/2)**2)
STRUCTURE = 5.          # USD/m2 installed scenario
RATE = .095             # 7.5% capital plus 2% upkeep
POWER = 85.10           # USD/MWh
WATER = 1.              # USD/m3 comparison
ETA = .70
DROP = 250.             # Pa condenser loss

def feasible(h):
    return 25.<=h.c<=45.

def calendar(a, n=1, dry_rh=.13):
    # At most one bed operation per hour. Earliest finish maximizes slot count.
    t=0
    while t+n < len(a):
        if (feasible(a[t+n]) and
              all(feasible(a[j]) and a[j].rh<=dry_rh for j in range(t,t+n))):
            yield t,t+n
            t+=n+1
        else:
            t+=1

def dry_eq(h):
    # Use a 420 ppm dry inlet, but evaluate equilibrium at depleted air.
    return dry(h.c,X*(1-R_DRY)*(h.p-.15*h.ps))

def gaswork(temp, pc, pw):
    """Wet gas compressed isothermally with continuous drainage, then dense at 25 C."""
    rh=pw/sat(temp)
    assert 0<rh<=1+1.e-7 and (pc+pw)/rh<P_ATM
    wet=K*temp/T*(log(P_ATM/pc)+pw/pc*log(1/rh))
    return (G+wet)/ETA  # kWh/t

def drying(h, gathered, dwater, hours):
    """Order-of-magnitude check on latent heat, throughput and pressure."""
    dry=gathered/(R_DRY*X)
    pw=h.rh*h.ps
    win=dry*pw/(h.p-pw)
    wout=win+dwater
    v=dry*R*h.k/(h.p-pw)
    pout=h.p*wout/(dry-gathered+wout)
    sensible=.0291*dry+.0336*wout
    need=45.*dwater-60.*gathered
    exit_k=h.k-need/sensible
    # Bulk exit at 80% RH or below. A cool outlet does not certify a dry bed.
    lo,hi=273.15,333.15
    for _ in range(22):
        mid=.5*(lo+hi)
        if .80*sat(mid)<pout: lo=mid
        else: hi=mid
    additional=max(0.,sensible*(hi-exit_k))
    return dict(air_m3=v, feed_C=gathered/R_DRY,
                face_m_s=v*AREA_MASS/(3600*hours), outlet_C=exit_k-273.15,
                extra_heat_kJ=additional, fan_J=5.*v/.65)

def events(a, n=1, dry_rh=.13, approach=.90, wet_scale=1., header_shift=0., displacement=None):
    tail_c=tail_w=0.
    for start,stop in calendar(a,n,dry_rh):
        d,r=a[stop-1],a[stop]
        # Full dry and wet step equilibrium approached separately, retaining the previous tail.
        loaded=tail_c+approach*(dry_eq(d)-tail_c)
        residual=loaded-approach*(loaded-wet(r.c))
        hold=CUT*VOLUME/(R*r.k)
        product=loaded-residual-hold
        inert=AIR_END*VOLUME/(R*d.k)
        purity=product/(inert+product) if product>0 else 0.
        assert .0 < product and purity>=.995
        captured=loaded-tail_c
        dry_w=inventory(d.c,.15)
        next_w=wet_scale*inventory(r.c,.80+header_shift/r.ps)
        if displacement:
            next_w-=displacement(r.c)
        dose=next_w-dry_w
        demand=dose+hold*.80*r.ps/CUT
        vapor=dose+(product+hold)*.80*r.ps/CUT
        assert dose>0.
        s=AIR_END/d.p
        evac=d.p*VOLUME*(1-s+s*log(s))/.5
        w0=gaswork(r.k,CUT,.80*r.ps)
        yield dict(start=start, stop=stop, Td=d.c, Tw=r.c, capture_C=captured,
                   released_C=product, retained_C=residual, void_C=hold, purity=purity,
                   evaporated_water=tail_w-dry_w, charge_water=demand, wet_inventory=next_w, total_vapor=vapor,
                   gross_wet_kWh_t=w0,
                   vacuum_J=evac, **drying(d,captured,tail_w-dry_w,n))
        tail_c,tail_w=residual,next_w
