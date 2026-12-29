"""Continuous vacuum package screens. All pressures absolute. See README for scope."""
from math import ceil, isfinite, log

R = 8.314462618  # kPa m3/(kmol K)
MC, MW = 44.0095, 18.01528
ATM = 101.325
NETL2025 = 16568139.673
TPC_FACTOR = NETL2025 / (7236000 * 251.68766667 / 224.966)
ASK_FACTOR = 251.68766667 / 272.613  # 2025 mean / Nov 2026 pump PPI
# Approximate readings from the manufacturer curves in README. No extrapolation.
# kPa, actual m3/h, electrical input kW, coolant L/min at 20–25 C
DV = [
    (.5, 800, 8.2, 7.), (1., 796, 9., 7.), (1.5, 790, 9.6, 7.),
    (2., 785, 10.5, 7.), (3., 774, 11.7, 7.), (4.5, 763, 13.2, 7.),
    (6., 753, 14.3, 7.), (8., 742, 15.7, 7.), (10., 736, 16.7, 7.),
    (12., 731, 18.1, 7.), (15., 725, 19.4, 7.), (18., 722, 20.4, 7.),
    (24., 717, 20.9, 7.), (40., 712, 21.6, 7.), (60., 706, 22., 7.),
    (75., 705, 22.2, 7.)]
# Torr, actual ft3/min, brake hp, seal water US gal/min at 60 F
LR = [
    (25., 100, 7.6, 4.1), (30., 110, 7.65, 4.05), (40., 122, 7.75, 4.),
    (50., 128, 7.9, 3.95), (60., 132, 8.05, 3.88), (70., 134, 8.2, 3.82),
    (80., 135, 8.35, 3.79), (90., 135, 8.47, 3.76), (100., 135, 8.6, 3.7),
    (200., 131, 9.2, 3.5), (300., 127, 9.5, 3.35), (400., 125, 9.65, 3.25),
    (500., 124, 9.7, 3.15), (600., 123, 9.7, 3.1)]
LR_SI = [(t * ATM / 760, cfm * .3048**3 * 60, hp * .745699872 / .91,
          gpm * 3.785411784) for t, cfm, hp, gpm in LR]
# MM1142 BV dry air at 70 F, Torr, ACFM. Motor input proxy only, see README.
MM = [(60, 62), (70, 75), (85, 84), (90, 86), (100, 89), (120, 93),
      (150, 97), (175, 98.5), (200, 100), (250, 102), (300, 102.5),
      (400, 103), (600, 103)]
MM_SI = [(t*ATM/760, cfm*.3048**3*60, 4.8/.90, 0.) for t,cfm in MM]
# Indicative unit ask USD, capacity allowance, curve
MODELS = {'DV800': (52304., .95, DV), 'DA3': (7839. + 1668.78, .90, LR_SI),
          'MM1142': (13337.15, .90, MM_SI)}


def psat(c):
    """Water saturation pressure in kPa, NIST fits, bridge the one-kelvin gap."""
    t = c + 273.15
    if not 273.15 <= t <= 333.:
        raise ValueError('condenser temperature must be 0 to 59.85 C')
    def low(k):
        return 100 * 10**(5.40221 - 1838.675/(k - 31.737))
    def high(k):
        return 100 * 10**(5.20389 - 1733.926/(k - 39.485))
    if t <= 303.:
        return low(t)
    if t >= 304.:
        return high(t)
    return (304.-t)*low(303.) + (t-303.)*high(304.)


def curve(p_kpa, tech='DV800'):
    """Interpolated rated air speed, estimated kW (MM1142 motor proxy) and utility water L/min."""
    table = MODELS[tech][2]
    for a, b in zip(table, table[1:]):
        if a[0] <= p_kpa <= b[0]:
            f = log(p_kpa/a[0]) / log(b[0]/a[0])
            return tuple(x + f*(y-x) for x, y in zip(a[1:], b[1:]))
    raise ValueError(f'{tech} pressure outside {table[0][0]:.4g}–{table[-1][0]:.4g} kPa')


def bank(p_kpa, mean_m3_s, design_m3_s=None, tech='DV800', spare=0.,
         capacity_factor=None, installed_factor=TPC_FACTOR):
    """Actual post-knockout suction volume. One pressure header, one dry-air curve."""
    design = mean_m3_s if design_m3_s is None else design_m3_s
    price, factor, _ = MODELS[tech]
    if capacity_factor is not None:
        factor = capacity_factor
    if not (0 < mean_m3_s <= design and 0 < factor <= 1 and 0 <= spare
            and installed_factor >= 1 and all(map(isfinite, [design, spare, installed_factor]))):
        raise ValueError('invalid volume or costing factor')
    rated, kw, water = curve(p_kpa, tech)
    q = rated * factor / 3600.
    equiv = mean_m3_s / q
    duty = ceil(design / q)
    n = duty + ceil(duty * spare)
    purchase = n * price * ASK_FACTOR
    return dict(tech=tech, p_kPa=p_kpa, mean_m3_s=mean_m3_s, design_m3_s=design,
                rated_m3_h=rated, allowed_m3_s=q, unit_kW=kw, duty=duty, installed_n=n,
                running_equiv=equiv, mean_kW=equiv*kw, online_n=ceil(equiv),
                online_nominal_kW=ceil(equiv)*kw, design_kW=duty*kw,
                utility_water_m3_h=equiv*water*.06, purchased_USD=purchase,
                installed_USD=purchase*installed_factor)


def size_train(co2_kg_h, water_kg_h, p_kpa, cond_c, tech='DV800',
               dry_y=1., inlet_c=None, headroom=1., spare=0., **kw):
    """Incoming water is desorbed steam before the suction condenser. Constant flow."""
    if not (isfinite(co2_kg_h) and isfinite(water_kg_h) and co2_kg_h > 0
            and water_kg_h >= 0 and 0 < dry_y <= 1 and 0 < p_kpa < ATM):
        raise ValueError('invalid inlet properties')
    if inlet_c is None:
        inlet_c = cond_c
    if tech == 'MM1142' and inlet_c > 40.:
        raise ValueError('MM1142 inlet above 40 C')
    if not inlet_c >= cond_c:
        raise ValueError('use the coldest temperature upstream of the knockout')
    s = psat(cond_c)
    co2 = co2_kg_h / MC
    dry = co2 / dry_y
    vapor = water_kg_h / MW
    if s < p_kpa:
        vapor = min(vapor, dry * s / (p_kpa - s))
    pw = p_kpa * vapor / (dry + vapor)
    q = (dry + vapor) * R * (inlet_c + 273.15) / p_kpa / 3600.
    result = bank(p_kpa, q, q*headroom, tech, spare, **kw)
    equiv = result['running_equiv']
    unit_water = vapor * MW / equiv
    # Dilution conditional on mixing into collected dry product. 0 C normal volume.
    to_slm = R*273.15/ATM * 1000/60
    seal = 22 * ceil(equiv) / to_slm
    room = (co2/.995 - dry) * to_slm/ceil(equiv)
    ideal = q * p_kpa * log(ATM/p_kpa)
    return dict(**result, co2_kg_h=co2_kg_h, water_kg_h=water_kg_h, cond_C=cond_c,
                inlet_C=inlet_c, dry_in=dry_y, pH2O_kPa=pw,
                condensed_kg_h=max(0., water_kg_h-vapor*MW), vapor_kg_h=vapor*MW,
                vapor_per_running_kg_h=unit_water, fixed_vapor_iso_kW=ideal,
                pump_kWh_t=result['mean_kW']*1000/co2_kg_h,
                online_nominal_kWh_t=result['online_nominal_kW']*1000/co2_kg_h,
                water_limits_exceeded=(int(pw>6.+1.e-9 or unit_water>30.) if tech=='DV800' else None),
                room_slm_per_pump_995=room,
                dry_if_seal_mixes=(co2/(dry+seal) if tech=='DV800' else None))
