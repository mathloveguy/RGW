"""Formed CALF-20 inventory and a separate variable-gap economic screen."""
import csv
from math import exp, pi, sqrt
from pathlib import Path
import sys
from port_bound import bounds

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'pressure'
sys.path.insert(0, str(ROOT / 'model'))
from vessel import CHEAP, RATE, vessel
from switching import FEED, RAW, POWER, FLOW, ANNUAL


def row(table, index=-1):
    with (ROOT / 'results' / (table + '.csv')).open() as src:
        return {k: float(v) for k, v in list(csv.DictReader(src))[index].items() if k != 'model'}


pulse, calendar = row('pulse'), row('calendar')
inert = row('inerts', -4)
wet, ideal = row('wet', 1), row('wet', 13)
assert pulse['m'] == inert['cells'] == calendar['cells'] == 20
assert abs(pulse['actual'] - inert['swing']) < 1e-6
assert abs(wet['water'] - .0352 / 1.0352) < 1e-9 and wet['water'] == ideal['water']
GAS = 8.314462618  # J/mol/K
TARGET = 5.84
KG = pulse['kg']
BED = KG / pulse['units']
GOAL = pulse['q']  # mol/kg gross CO2 to the dryer
KG_T = KG / pulse['seconds'] * 3600 / FLOW  # kg solid cycled per tonne of kiln CO2 sold
SALE = 1e6 / 44.0095 / KG_T  # mol/kg sold
MARGIN = 1 - .95 / pulse['net']  # allowable fractional loss of sale
assert abs(GOAL / SALE - 1.003123) < 1.e-6


def cold_fit():
    # Nguyen et al. Table S2. b_i [m3/mol] times C [mol/m3].
    rt = GAS * 307.15
    q = 0.
    for sat, b0, energy in ((2.387, 5.519e-7, 35060), (3.271, 5.187e-8, 28950)):
        bc = b0 * exp(energy / rt) * 32279 / rt
        q += sat * bc / (1 + bc)
    return q


def formed():
    # Table S3 and preprint Table 4. All bases per kg of extrudate.
    g, rho, eps = 16.7, .570, .40  # g, g/mL, external void fraction
    cyl_ml = pi * 2.82**2 / 4 * 7.86
    print(f'cylinder mL {cyl_ml:.3f}, solid mass check {rho * (1 - eps) * cyl_ml:.3f} g')
    print(f'dry fit at 34 C and 0.32279 bar {cold_fit():.4f} mol/kg')
    q = 2.95  # competitive cold loading at 13% RH, 22.2 C, 0.97 bar total
    c = .97 * 100 / (GAS * 295.35)  # credit every cold molecule as CO2
    dc = wet['CO2_mol_L'] - c
    print(f'maximum external L/kg with zero residual {(q-GOAL)/dc:.5f}')
    print('basis           L/kg    swing_needed   HEOS_out   ideal_out  HEOS_mass_ratio')
    for label, v in [('void+density', eps / (1 - eps) / rho),
                     ('void+cyl', eps * cyl_ml / g),
                     ('cyl-density', cyl_ml / g - 1 / rho),
                     ('40ml-density', 40 / g - 1 / rho)]:
        out = q - dc * v
        test = q - (ideal['CO2_mol_L'] - c) * v
        print(f'{label:14} {v:.5f}      {GOAL+dc*v:.4f}       {out:.4f}      {test:.4f}     {GOAL/out:.3f}')


# A separate geometry stress on the hypothetical nine-bed laminate.
V0 = .020  # L/kg, hot gas and cold residual
DEPTH = .000525 / (2 * sqrt(5))  # m, pressure/LAMINATE.md
AREA = KG / (2 * DEPTH * 1000)
FAN_PA = 1000 - pulse['equiv_dp']  # raw-equivalent budget
FAN_RATE = POWER * RAW / (1000 * .70 * FLOW)
COMP_RATE = row('complete')['compression_allowance'] / pulse['dp_bar']
HEAT_RATE = 4.61 / 1.055056 + 2.3665134934 / (585 / FLOW)  # shared rejection


def shell(dv):
    return vessel(66, KG, 9, density=1000 / (1 + V0 + dv), scale=CHEAP)['usd_t']


def drop(length, mu, flow, vch):
    """Plane Poiseuille screen, full flow along a path of length in metres."""
    gap = 2 * DEPTH * vch  # m, assuming 1 L solid per kg
    return 12 * mu * flow * length**2 / ((BED * vch / 1000) * gap**2)


def gap_case(length_mm, narrow, wide, stroke_bar=1., fan_credit=False):
    dl = length_mm / 1000
    dp = drop(dl, 17.5e-6, pulse['inlet'], wide)
    equiv = dp * FEED / RAW
    assert wide >= narrow and equiv <= FAN_PA + 1e-6
    hot = drop(dl, 25e-6, pulse['peak_product'], narrow) / 1e5
    assert hot + pulse['dp_bar'] < 1  # local 65-66 bar interpolation only
    dv = wide - narrow
    volume = dv * KG_T / 1000  # m3 displaced per tonne
    power = volume * POWER / 3.6e6
    return_gas = 1000 / .7 * power  # complete cold return over 1 kPa
    actuation = stroke_bar * 1e5 * power
    fan = (FAN_PA - equiv) * FAN_RATE if fan_credit else 0.
    add_shell = shell(dv) - pulse['vessel']
    add_comp = COMP_RATE * hot
    increment = add_shell + add_comp + actuation + return_gas - fan
    subtotal = calendar['at_210k'] + increment
    headroom = TARGET - subtotal
    # Ordinary residue displaced by the vent, matched by moles of inert gas.
    gas = 100 * dv / (GAS * 307.15)
    displaced = gas * inert['end_co2']
    # pressure/model/bed.py (F - TARGET) / INERT at the original feed split
    tail_ratio = (.3072405230812 - .2930372580788) / .633
    extra = displaced - gas * inert['end_inert'] * tail_ratio
    loss = extra / SALE
    net_pct = 100 * pulse['net'] * (1 - loss)
    min_return = max(0., 1 - MARGIN / loss) if loss else 0.
    water_heat = dv * KG_T * 4.18 * 111 / 1e6
    return dict(path_mm=length_mm, closed_um=2 * DEPTH * narrow * 1e6,
                open_um=2 * DEPTH * wide * 1e6,
                stroke_L_kg=dv, cold_Pa=dp, hot_bar=hot,
                shell=add_shell, discharge=add_comp, stroke=actuation,
                return_fan=return_gas, credit=fan, subtotal=subtotal,
                ten_year=calendar['cap_10y'] + increment,
                USD_per_m2_left=headroom / RATE / AREA,
                displaced_mol_kg=displaced, additional_lost_t_y=loss * ANNUAL,
                net_pct_if_vent=net_pct, required_avoidance_pct=100 * min_return,
                water_GJ_t=water_heat,
                water_allowance_pct=100 * max(0., headroom) / (HEAT_RATE * water_heat)
                if water_heat else None)


def cold_limit(vch):
    return 1000 * sqrt(FAN_PA * RAW / FEED / drop(1., 17.5e-6, pulse['inlet'], vch))


def ports():
    for length in (.25, .5, 1., 10., 25., 50.):
        for fraction in (1., .5):
            r = bounds(pulse, length, DEPTH, fraction)
            narrow = V0 - r['manifold_L_kg']
            yield dict(**r, max_closed_um=2e6 * DEPTH * narrow,
                       max_fixed_length_mm=cold_limit(narrow),
                       hot_bar=drop(length / 1000, 25e-6, pulse['peak_product'], narrow) / 1e5)


def gaps():
    assert abs(shell(0) - pulse['vessel']) < 1.e-8
    print(f'original fixed slit limit {cold_limit(.015):.3f} mm, area {AREA:.0f} m2')
    print(f'unused nominal margin {MARGIN*1e6:.3f} ppm sold, {MARGIN*ANNUAL:.3f} t/y')
    # Reserve 0.014 L/kg for the two fixed manifolds, grant no additional
    # inventory to stubs, internal pores, or separate product piping.
    narrow = .006
    limit = cold_limit(narrow)
    print(f'reallocated fixed slit limit {limit:.3f} mm')
    for length in (.2, .3, limit):
        yield dict(case='fixed_credit', **gap_case(length, narrow, narrow, fan_credit=True))
    for length in (10, 25):
        minimum = narrow * (length / limit)**(2/3)
        yield dict(case='min_gap', **gap_case(length, narrow, minimum))
        yield dict(case='65bar_loss', **gap_case(length, narrow, minimum, 65.))
        # Credit blower savings only where the remaining fan allowance is avoidable.
        choices = [minimum] + [j / (2e6 * DEPTH) for j in range(1, 101)
                               if j > minimum * 2e6 * DEPTH]
        yield dict(case='fan_credit', **min(
            (gap_case(length, narrow, s, fan_credit=True) for s in choices),
            key=lambda r: r['subtotal']))


def save(filename, rows):
    rows = list(rows)
    with (Path(__file__).parent / filename).open('w', newline='') as dest:
        writer = csv.DictWriter(dest, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow({k: round(v, 9) if isinstance(v, float) else v for k, v in r.items()})


if __name__ == '__main__':
    formed()
    save('ports.csv', ports())
    save('gaps.csv', gaps())
