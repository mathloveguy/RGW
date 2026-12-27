"""Economic screen only, no code design. Run python3 -B model/vessel.py > results/vessel.csv. See VESSEL.md."""
import csv
import sys
from math import ceil, exp, log, pi, sqrt
from statistics import mean

# November 2022 price basis. BLS WPU1072. The correlation is in USD at CEPCI 500.
PPI_02 = mean([129.2, 129.1, 129, 129.2, 130.2, 131.1, 131.5, 131.4, 131.5, 131.9, 132.1, 131.6])
PPI_05 = mean([157.5, 159.6, 160.3, 161, 160.9, 161.9, 162.8, 163.1, 163.2, 163.5, 164.4, 164.7])
PPI_Q106 = mean([165.1, 165.7, 166.1])
PPI_22 = mean([289.597, 294.483, 296.164, 303.971, 311.427, 313.971, 315.886, 316.545,
               317.739, 318.241, 317.907, 317.737])
NOV = 317.907
REPRICE = 816 / 500 * NOV / PPI_22
LB_M3 = .284 / .0254**3               # IDAES carbon steel, lb/m³
KG_LB = .45359237
ANNUAL = 1181467 * .95 * .85
CCF = .0884
UPKEEP = (11089624 + 3548680*1.25 + 5323019) / 671212000
RATE = (CCF + UPKEEP) / ANNUAL
BED = 387145.16440709                 # kg of active solid, 66 bar reference
CYCLES = 231913.82764363 / 10
DENSITY = 320.                        # kg active per m³
BASE = 5.53729385                     # without the $0.25/t allowance
BUDGET = (5.84 - BASE) / RATE
MAX_LB = 920000.


def bare(lb):
    """IDAES SSLW cost_vessel, vertical option 1, no platforms or trays. USD per vessel."""
    if not 1000 <= lb <= MAX_LB:
        raise ValueError(f"{lb:g} lb outside vertical vessel cost correlation")
    w = log(lb)
    return exp(7.0132 + .18255*w + .02297*w*w)*REPRICE


def indexed_pair(ppi, reference_lb):
    """Scale the low 101D pair price by the shape of the same mass curve."""
    return 51375 / 2 * NOV / ppi / bare(reference_lb)


CHEAP = indexed_pair(PPI_05, 52000.)
DRYER_M3 = pi/4*(66*.0254)**2*26*.3048


def barrel_min(bar, kg, stress=140., density=DENSITY):
    """Conditional procurement floor only for the stated cylindrical bed and cost curve."""
    if not (bar > 1 and kg > 0 and stress > 0 and density > 0):
        raise ValueError("Positive mass, stress and density and >1 bar abs required")
    return kg/density * 2*(bar-1)*.1/stress * LB_M3 * bare(MAX_LB)/MAX_LB


def vessel(bar, kg, n=24, stress=140., fill=1., install=1.18, scale=1.,
           aspect=3., density=DENSITY, direct_lb=None):
    """Screen n equal pressure enclosures. bar absolute, kg active, stress index in MPa.

    fill is active volume divided by total cylindrical volume. The installed
    price covers the external vessel only. scale applies only to the mass
    correlation. direct_lb overrides it with a separate November 2022 USD/lb.
    """
    if not (bar > 1 and kg > 0 and n > 0 and n == int(n) and stress > 0 and
            0 < fill <= 1 and aspect > 0 and density > 0 and scale > 0 and install >= 1):
        raise ValueError("Check pressure, module count, volume and costing assumptions")
    if direct_lb is not None and (scale != 1. or direct_lb <= 0):
        raise ValueError("Choose one positive cost basis")
    active = kg/density
    volume = active/fill
    h = .1*(bar-1)/stress
    unit = 2*h*LB_M3*(volume/n)*(1 + .8/aspect)*(1 + h/2)
    buy = n*(bare(unit)*scale if direct_lb is None else unit*direct_lb)
    installed = buy*install
    return dict(bar=bar, n=n, active_m3=active, envelope_m3=volume, stress=stress,
                aspect=aspect, unit_lb=unit, shell_t=unit*n*KG_LB/1000,
                purchase=buy, setting=installed-buy, installed=installed,
                usd_m3=installed/active, capital_t=installed*CCF/ANNUAL,
                burden_t=installed*UPKEEP/ANNUAL, usd_t=installed*RATE)


def steel_GJ_t(shell_t, cold=34., hot=145., annual_cycles=CYCLES):
    """Sensitivity if all shell steel cycles, using NIST TN 1681 Eq. 5.6a."""
    def integral(t):
        return 425*t + .773*t*t/2 - .00169*t**3/3 + 2.22e-6*t**4/4
    return shell_t*1000 * (integral(hot)-integral(cold)) * annual_cycles/ANNUAL/1e9


def cases():
    # Prices at pressures other than 66 bar hold BED fixed and do not reprice the process.
    for p in range(15, 71):
        yield 'reference', vessel(p, BED)
    for n in (8, 12, 16, 36, 48):
        yield 'module_count', vessel(66, BED, n)
    for aspect in (1., 2., 6.):
        yield 'aspect_ratio', vessel(66, BED, aspect=aspect)
    radial = 1.069242
    yield 'radial', vessel(66, BED, fill=1/radial, aspect=3/sqrt(radial))
    yield 'capacity_80pct', vessel(66, BED, fill=.8)
    yield 'lower_stress', vessel(66, BED, stress=100)
    yield 'no_setting', vessel(66, BED, install=1)
    for name, stress, price in [('H2_SA516', 120.7, 70600/36900),
                                ('H2_SA36', 96.55, 82500/46300),
                                ('H2_seamless', 275.9, 2.75)]:
        yield name, vessel(66, BED, stress=stress, direct_lb=price*NOV/PPI_Q106)
    for year, ppi in [(2005, PPI_05), (2002, PPI_02)]:
        for pounds in (52000., 26000.):
            yield f'101D_{year}_{int(pounds)}lb', vessel(66, BED, scale=indexed_pair(ppi, pounds))


def checks():
    assert .18255 + 2*.02297*log(MAX_LB) < 1
    assert 0 < .18255 + 2*.02297*log(1000)
    x = vessel(66, BED)
    assert abs(x['usd_t'] - 1.176) < .001
    assert abs(x['capital_t']+x['burden_t']-x['usd_t']) < 1e-9
    assert abs(barrel_min(66, BED)*RATE-.460524) < 1e-6
    assert abs(steel_GJ_t(x['shell_t'])-1.4858844) < 1e-6
    assert abs(vessel(66, BED, scale=CHEAP)['usd_t']-.292286) < 1e-6
    assert ceil(BED/DENSITY/DRYER_M3) == 70
    assert abs(70*51375/2*NOV/PPI_05*1.18*RATE-.521669) < 1e-6
    assert abs(3*CYCLES*10-695741.48) < .01


if __name__ == '__main__':
    checks()
    writer = None
    for name, result in cases():
        if writer is None:
            writer = csv.DictWriter(sys.stdout, ['case', *result], lineterminator='\n')
            writer.writeheader()
        writer.writerow(dict(case=name, **{k: round(v, 8) for k, v in result.items()}))
