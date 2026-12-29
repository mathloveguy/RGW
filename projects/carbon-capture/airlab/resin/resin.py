"""Dry resin inventory and bead-scale bounds at 25 °C. Python standard library."""
import csv
import math
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).parent
RT, M = 8.314462618 * 298.15, 0.0440095  # J/mol and kg/mol
P = (100000 - .8 * 3170) * 420e-6
C = P / RT  # mol/m³ humid gas
YEAR = 365 * 86400 * .90
LIFE, IDLE, TAR = 5 * YEAR, 1800, 70  # seconds and USD/MWh
EPS, MU, RHO, ETA = .36, 1.85e-5, 1.17, .65  # external void, Pa s, kg/m³, fan efficiency


class Target(NamedTuple):
    name: int
    q: float       # mol/kg dry finished resin
    water: float
    half_pa: float
    half_min: float
    speed: float   # m/s
    depth: float   # m


# Values from sky/materials/picks.csv, rounded beyond material precision.
T218 = Target(218, 2.361344975, 1.616980805, 9.707865665, 9.452968174, .09422768, .00649823)
T7269 = Target(7269, 2.511459652, .479904842, 6.973217785, 5.294572536, .07798069, .00785677)
PEI, BZ, EG = .420, .035, .015  # PEI mass fraction, modifiers mol/mol N
N = 1000 * PEI / 43.069
b, e = N * BZ * .13418, N * EG * .17420
s = 1 - PEI - b - e
N_VBA = 10000 / (10 * 133.19 + 130.19)
N_ME = 5.6 * (10 * 133.19 + 130.19) / (10 * 147.22 + 130.19)


def write(file, rows):
    rows = list(rows)
    with (HERE / file).open("w", newline="") as out:
        w = csv.DictWriter(out, rows[0], lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: f"{v:.8g}" if isinstance(v, float) else v for k, v in row.items()})


def network(mn, dispersion, fraction):
    z = 2 * EG * fraction * mn / 43.069
    k = 1 / (dispersion - 1)
    lo, hi = 0., 1. if z*dispersion > 1 else 0.
    for _ in range(60):
        g = (lo + hi) / 2
        if 1 - (1 + z*g/k)**(-1-k) > g:
            lo = g
        else:
            hi = g
    z95 = k * (.05**(-1/(1+k))-1) / .95
    return dict(Mn_g_mol=mn, Mw_over_Mn=dispersion, bridge_fraction=fraction,
                mean_degree=z, connected_mass=lo, EGDE_per_N_for_95=z95*EG/z)


def chemistry(target):
    qmax = target.q * (1 + target.half_pa/P)
    hot_c, heat = (85.698857, 114.505578) if target.name == 218 else (89.604, 107.154)
    khot = target.half_pa*math.exp(heat*1000/RT*(1-298.15/(273.15+hot_c)))
    return dict(target=target.name, one_site_saturation=qmax, paired_N_needed=2*qmax,
                hot_C=hot_c, heat_kJ_mol=heat, hot_half_Pa=khot,
                residual_6000=qmax*6000/(khot+6000), residual_1500=qmax*1500/(khot+1500),
                Pal_eff_needed=target.q/5.6, methyl_eff_needed=target.q/N_ME,
                PEI_eff_needed=target.q/N, water_per_N_max=target.water/N,
                allowance_after_1_water_per_OH=target.water/N - BZ - 2*EG,
                fraction_of_Hua25=target.q/(.130/M*PEI/.50))


def price(label, pei, solids, support, bz, eg, retain, process, accept):
    # Assume a common retention of all coating components. Dry support unaffected.
    dry_charge = s + (1-s)/retain
    raw = s*support + (PEI*pei/solids + b*bz + e*eg)/retain
    return dict(case=label, PEI_USD_kg=pei, PEI_solids=solids, PS_dry_USD_kg=support,
                BZ_USD_kg=bz, EGDE_USD_kg=eg, coat_retention=retain,
                processing_per_kg_before_rejection=process, pass_fraction=accept,
                kg_feed_dry_per_kg=dry_charge/accept, raw_per_kg_before_rejection=raw,
                USD_finished_kg=(raw+process)/accept)


PRICES = [
    price('PEI_only', 22, 1, 0, 0, 0, 1, 0, 1),
    price('PEI_plus_support', 22, 1, 3, 0, 0, 1, 0, 1),
    price('illustration', 22, .95, 5.25, 20, 4, .95, 1.5, .90),
    price('if_wet', 22, .95, 5.25/.39, 20, 4, .95, 1.5, .90),
    price('price_break', 4, 1, 1, 3, 4, .95, .5, .95),
]


def geometry(t, vp, d0, swelling, support=s):
    volume = 1/1.05 + vp  # mL/g original dry support
    coat = (1-support)/(1.05*support)
    open_v = vp - coat - swelling*(M*t.q + .018015*t.water)/support
    assert 0 < open_v < vp
    por = open_v / volume
    rho = 1000/(support * volume)  # kg dry composite/m³ particle
    pore = d0 * math.sqrt(open_v/vp)
    diff = por*pore*1e-9/3 * math.sqrt(8*RT/(math.pi*M))
    return dict(target=t.name, bare_mL_g=vp, bare_nm=d0, displacement_mL_g=swelling,
                free_mL_g_support=open_v, free_porosity=por, open_nm=pore,
                particle_kg_m3=rho, bed_kg_m3=rho*(1-EPS), D_K_eff_m2_s=diff)


def drop(t, d):
    """Ergun estimate. d in mm, returns Pa and USD/t at complete recovery."""
    x = (1-EPS)/(d/1000)
    dp = t.depth*t.speed/EPS**3 * (150*MU*x*x + 1.75*RHO*t.speed*x)
    fan = dp*1000/(C*M)*TAR/(ETA*3.6e9)
    return dp, fan


def moment(f):
    x = (1-f)**(1/3)
    return (1-x)**2 * (1+2*x) / 6


def speed_screen(t, p):
    rho = p['particle_kg_m3']
    # q is a homogeneous equilibrium cap. Omitting nonnegative gas
    # inventory weakens the necessary time bound.
    a = rho*t.q*(.5e-3)**2 / (C*p['D_K_eff_m2_s'])
    sec = a*moment(.5)
    d = math.sqrt(t.half_min*60/sec)
    dp, fan = drop(t, d)
    return dict(**p, min_half_min_1mm=sec/60, max_mm_at_half=d,
                ergun_Pa_at_max_mm=dp, fan_USD_t_at_max_mm=fan,
                max_mm_if_local_cap_N_over_2=math.sqrt(t.half_min*60/
                    (a*N/(2*t.q)*moment(t.q/N))))


def cycle_bound(t, geom, price_kg, d_diff, d_fan):
    """Joint minimum media and fan cost in the relaxed model. Bead sizes in mm."""
    a = geom['particle_kg_m3']*t.q*(d_diff/2000)**2 / (C*geom['D_K_eff_m2_s'])
    full = geom['bed_kg_m3']*t.depth*t.q/(t.speed*C)
    fan = drop(t, d_fan)[1]
    m = 1000*price_kg/(LIFE*t.q*M)
    lo, hi = 0., 1.
    if a/6 <= full:
        lo = 1.
    else:
        for _ in range(50):
            f = (lo + hi)/2
            x = (1-f)**(1/3)
            rising = (m+fan/full)*a*(f*(1-x)/(3*x) - moment(f)) > m*IDLE
            if rising and a*moment(f) > full*f:
                hi = f
            else:
                lo = f
    sec = max(lo*full, a*moment(lo))
    media = m*(IDLE+sec)/lo
    power = fan*sec/(lo*full)
    return dict(mm=d_diff, fraction=lo, exposure_s=sec, full_feed_s=full,
                kg_kg_y=YEAR*t.q*M*lo/(IDLE+sec), media=media, fan=power, total=media+power)


def economics(t, geom, case):
    # For each diameter interval use smaller diffusion length and lower
    # pressure from the larger end. This brackets the continuous optimum.
    grid = [i/1000 for i in range(300, 1251, 5)]
    pk = case['USD_finished_kg']
    lo = min(cycle_bound(t, geom, pk, x, y)['total'] for x,y in zip(grid,grid[1:]))
    best = min((cycle_bound(t, geom, pk, x, x) for x in grid), key=lambda z: z['total'])
    assert lo <= best['total'] + 1e-9
    return dict(target=t.name, case=case['case'], bare_mL_g=geom['bare_mL_g'],
                bare_nm=geom['bare_nm'], displacement_mL_g=geom['displacement_mL_g'],
                price_kg=pk, model_lower=lo, **best,
                max_price_no_fan=5*LIFE*t.q*M/(1000*(IDLE+best['full_feed_s'])),
                full_cycles_for_5=1000*pk/(5*t.q*M))


def main():
    assert abs(s+b+e+PEI-1) < 1e-12
    print('C_gas, theoretical VBA N, corrected alpha-Me N:', C, N_VBA, N_ME)
    print('PEI, BZ, EGDE, support mass fractions and nominal N:', PEI, b, e, s, N)
    print('Dry coat mL/g support:', (1-s)/(1.05*s))
    write('sites.csv', (chemistry(t) for t in (T218, T7269)))
    write('links.csv', (network(mn, 2.5, f) for mn in (600,1800,10000) for f in (.3,.6,1.)))
    write('materials.csv', PRICES)
    pores = [(1.22,4*1000*1.22/550), (1.22,29.5), (1.90,29.5), (1.90,100.)]
    cases = [(t,geometry(t,v,d,w)) for t in (T218,T7269) for v,d in pores for w in (0,1)]
    write('transport.csv', (speed_screen(t,p) for t,p in cases))
    write('trade.csv', (economics(t,p,c) for t,p in cases for c in PRICES))


if __name__ == '__main__':
    main()
