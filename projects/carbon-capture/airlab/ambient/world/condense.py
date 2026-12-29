"""External evaporative pad. Never mix sweep air or saline liquid with product gas."""
from math import exp
from fibre import CUT, DROP, POWER, WATER, R_DRY, gaswork
from weather_io import MC, MW, R, X, sat

def thermal(h, sink, drop=DROP):
    """All intensive quantities except compressor work per mol delivered CO2."""
    if sink >= h.k:
        return
    inlet=.80*h.ps
    p=sat(sink)
    pc=CUT+inlet-drop-p
    if pc<=CUT:
        return
    v=inlet/CUT
    reduced=p/pc
    cond=v-reduced
    q=44.*cond+(.037+.0336*v)*(h.k-sink)
    base=gaswork(h.k,CUT,inlet)
    warm=gaswork(h.k,pc,p)
    if warm>=base:
        return
    return dict(PC_out_Pa=pc, PW_out_Pa=p, mol_condensed=cond, kJ=q,
                base_kWh_t=base, saving_kWh_t=base-warm,
                dissolved_fraction=.034*MW*cond*pc/1.e5)

def pad(h, tc, drop=DROP, fan_pa=2., price=POWER, water=WATER):
    r=thermal(h,tc+273.15,drop)
    if r is None:
        return
    tp=tc+273.15-2.
    pw=h.rh*h.ps
    goal=.95*sat(tp)
    if goal<=pw:
        return
    wi=pw/(h.p-pw)
    dw=goal/(h.p-goal)-wi
    # Sensible penalty for both the air and pad water entering at the outdoor temperature.
    able=44.*dw-(h.k-tp)*(.0291+wi*.0336+dw*.0753)
    if able<=0.:
        return
    air=r['kJ']/able
    m3=air*R*h.k/(h.p-pw)
    fan=fan_pa*m3/(.65*3600*MC)
    liquid=air*dw*MW/MC
    value=(r['saving_kWh_t']-fan)*price/1000-liquid*water
    # Keep added intentional air demand within 4% of the nominal capture air per mole.
    f=min(1.,.04/(R_DRY*X*air))
    return dict(**r, outlet_C=tc, air_mol=air, air_m3=m3, pad_fan_kWh_t=fan,
                water_m3_t=liquid, net_USD_t=value, usable_fraction=f,
                restricted_USD_t=value*f, max_water_USD_m3=(r['saving_kWh_t']-fan)*price/1000/liquid)

def best(h, **kwargs):
    candidates=(pad(h,temp,**kwargs) for temp in (25.,27.,29.,31.,33.,35.,37.,39.,41.))
    return max((d for d in candidates if d and d['restricted_USD_t']>0.),
               key=lambda r:r['restricted_USD_t'],default=None)

def reserve(h, tc, water_in, drop=DROP):
    """Cool with the incoming liquid intended for the next operation."""
    ts=tc+273.15
    if water_in + 2. > tc:
        return
    r=thermal(h,ts,drop)
    if not r:
        return
    v=.80*h.ps/CUT
    pw_dew=(CUT+.8*h.ps-drop)*v/(1+v)
    lo,hi=ts,h.k
    for _ in range(25):
        mid=.5*(lo+hi)
        if sat(mid)<pw_dew:
            lo=mid
        else:
            hi=mid
    dew=hi-273.15
    q_dew=r['kJ']-(.037+.0336*v)*(h.c-dew)
    m=max(r['kJ']/(h.c-water_in-2.), q_dew/(dew-water_in-2.))/4.18
    return dict(**r, coolant_kg_mol=m, outlet_C=tc, dew_C=dew,
                warm_liquid_C=water_in+r['kJ']/(4.18*m))

def credit(h, water_in, available_kg_mol, drop=DROP, price=POWER):
    # Optional parallel bypass. Recharge water only once. Pump 10 kPa at 50% efficiency.
    best=None
    for t in range(25,42):
        trial=reserve(h,float(t),water_in,drop)
        if not trial:
            continue
        m=trial['coolant_kg_mol']
        f=min(1.,available_kg_mol/m)
        pump=1.e4*m/1000/(.5*3600*MC)
        net=(trial['saving_kWh_t']-pump)*f
        if net>0. and (best is None or net>best['net_kWh_t']):
            best=dict(**trial, cold_in_C=water_in, pump_kWh_t=pump, usable_fraction=f,
                      net_kWh_t=net, saving_USD_t=net*price/1000,
                      max_parasitic_J_mol=net*3600*MC)
    return best

def cool_hours(a, t, decay=48.):
    """A passive thermostat with a 12 h lookback. No current-hour or future cooling credit."""
    cold=1.e3
    for h in a[max(0,t-12):t]:
        if h.c<5 or h.c>50:
            cold=1.e3
            continue
        cold=min(h.c+3., h.c+(cold-h.c)*exp(-1./decay))
    return cold
