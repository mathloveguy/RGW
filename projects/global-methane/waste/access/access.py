"""Bound the 2050 domestic methane split under explicit sanitation scenarios.

Research tables only. See README.md for terms and assumptions.
"""
import argparse
import csv
import hashlib
from math import isclose
from pathlib import Path

from openpyxl import load_workbook

JMP_HASH = '5b26a1fb97c5a8f91916ddb1a59664072455cb44223e88eec536a841c5bbeed7'
HERE = Path(__file__).resolve().parent
SOURCES = ('central', 'septic', 'latrine_other', 'discharge', 'unresolved')
# Relative factors for treatment, septic, latrine/other, discharge, credit
# all connected as treated?, fraction of other households moving to a sewer.
SCENARIOS = {
    'dry': (.03, .5, .1, .11, False, 0.),
    'wet': (.03, .5, .7, .11, False, 0.),
    'low_plant': (.003, .72, .7, .27, False, 0.),
    'all_sewers': (.09, .4, .05, .004, True, 0.),
    'lagoon_test': (.20, .4, .05, .004, True, 0.),
    'expanded': (.09, .4, .05, .004, True, .25),
}


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def emit(path, rows):
    with path.open('w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        wr.writeheader()
        for row in rows:
            wr.writerow({k: f'{x:.6f}' if isinstance(x, float) else x for k, x in row.items()})


def household(file):
    if hashlib.sha256(file.read_bytes()).hexdigest() != JMP_HASH:
        raise ValueError('Verify the 2025 JMP household release before changing the hash')
    book = load_workbook(file, read_only=True, data_only=True)
    it = book['san'].values
    labels = next(it)
    data = {}
    for row in it:
        if row[1] != 2024:
            continue
        d = dict(zip(labels, row, strict=True))
        iso = d['iso3']
        if iso in data:
            raise ValueError(f'Duplicate JMP area {iso}')
        data[iso] = d
    book.close()
    return data


def population(coverage, countries):
    # Population in thousands. Retain missing facility mixes separately.
    pop = have = sewer = treated = septic = pit = unknown = 0.
    for code in countries:
        if code not in coverage:
            continue
        d = coverage[code]
        n = d['pop_t']
        pop += n
        a, b, c = [d['san_' + k + '_t'] for k in ('sew', 'sep', 'othimp')]
        if any(x is None or x < 0 for x in (a, b, c)):
            continue
        if a + b + c > 100.0001:
            raise ValueError(f'Overlapping shares for {code}')
        have += n
        sewer += n * a / 100
        septic += n * b / 100
        pit += n * c / 100
        t = d['san_sew_sm_t']
        if t is None or t < 0:
            unknown += n * a / 100
        elif t <= a + 1e-4:
            treated += n * t / 100
        else:
            raise ValueError(f'Sewer share too low in {code}')
    return dict(people_k=pop, typed_k=have, sewer_k=sewer, treated_proxy_k=treated,
                unknown_sewer_treatment_k=unknown, septic_k=septic, latrine_other_k=pit)


def allocate(p, mass, case, plant_factor=None):
    central, sept, latrine, discharge, all_treated, move = SCENARIOS[case]
    if plant_factor is not None:
        central = plant_factor
    if not p['typed_k']:
        return [0., 0., 0., 0., mass]
    known = mass * p['typed_k'] / p['people_k']
    a = p['sewer_k'] if all_treated else p['treated_proxy_k']
    a += move * (p['typed_k'] - p['sewer_k'])
    b = p['septic_k'] * (1 - move)
    c = p['latrine_other_k'] * (1 - move)
    other = max(0., p['typed_k'] - a - b - c)
    # Remaining organic load after secondary treatment is weighted separately.
    weights = [a * central, b * sept, c * latrine, (other + .15 * a) * discharge]
    parts = [known * w / sum(weights) for w in weights] + [mass - known]
    if not isclose(sum(parts), mass, abs_tol=1e-8):
        raise ValueError('Unbalanced split')
    return parts


def inventory(file):
    if hashlib.sha256(file.read_bytes()).hexdigest() != 'aa0a80a4e18a08a79bba3e924431d0128ed34eb517630111803a5ecd8c797779':
        raise ValueError('Expected GAINS 4.1c')
    wb = load_workbook(file, read_only=True, data_only=True)
    it = wb['ByRegion CH4 1990-2024'].iter_rows(min_row=3, values_only=True)
    i = next(it).index(2022)
    india, = [row[i] for row in it if row[0] == 'India' and row[2] == 'WWATER_DOM']
    wb.close()
    return india


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jmp_file', type=Path)
    parser.add_argument('gains_file', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--residual', type=Path, default=HERE.parent / 'residual')
    a = parser.parse_args()
    inp = household(a.jmp_file)
    india_gains = inventory(a.gains_file)
    # India NID BTR1, category 5.D.1 in 2022, CH4 in Gg.
    ratio = .781 / india_gains
    countries = {r['GAINS_group']: r['proxy_iso3'].split() for r in read(HERE/'members.csv')}
    codes = [c for group in countries.values() for c in group]
    if len(codes) != len(set(codes)):
        raise ValueError('Duplicate country')
    mass = {r['GAINS_group']: float(r['WWATER_DOM']) for r in read(a.residual/'areas.csv')}
    streams = {r['stream']: float(r['residual']) for r in read(a.residual/'streams.csv')}
    target, = [float(r['gap']) for r in read(a.residual/'path.csv') if r['year'] == '2050']
    solid = streams['WASTE_MSW'] + streams['WASTE_IND']
    need = target - .5 * solid
    if mass.keys() != countries.keys() or abs(sum(mass.values()) - streams['WWATER_DOM']) > 1e-5:
        raise ValueError('Check country mappings or inputs')
    mixes = {g: population(inp, countries[g]) for g in countries}
    by_area, results = [], []
    for case in SCENARIOS:
        rows = {g: allocate(p, mass[g], case) for g, p in mixes.items()}
        for group, v in rows.items():
            by_area.append(dict(case=case, group=group, **dict(zip(SOURCES, v))))
        for test in ('unchanged','india_ratio'):
            weights = [ratio if test == 'india_ratio' and g == 'India' else 1 for g in rows]
            values = [sum(w * x for w, x in zip(weights, col)) for col in zip(*rows.values())]
            plant, septic, _, _, unresolved = values
            # Deliberately count unresolved emissions as a plant opportunity in
            # this most generous ceiling. Otherwise assign zero to untyped mass.
            eligible = plant + unresolved
            results.append(dict(case=case, india=test, **dict(zip(SOURCES, values)),
                domestic=sum(values), plant_plus_unknown=eligible,
                solid_net_share_min=(target - eligible) / solid,
                septic_reach_at_80pct=max(0, need / .8 - eligible) / septic))
    # Threshold if every sewer connection already leads to a plant.
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo + hi) / 2
        total = 0.
        for group, p in mixes.items():
            stock = allocate(p, mass[group], 'all_sewers', mid)
            total += stock[0] + stock[-1]
        if total * .8 < need:
            lo = mid
        else:
            hi = mid
    if hi >= 1:
        raise ValueError('Threshold not reached')
    print(f'All sewer plant factor required at 80% and half solids {hi:.6f}')
    n = missing = 0.
    for d in inp.values():
        pct = d['san_sep_t']
        if pct is not None and pct >= 0:
            n += d['pop_t'] * pct / 100
        else:
            missing += d['pop_t']
    print(f'All JMP septic entries {n / 1e6:.6f} billion, missing {missing / 1e6:.6f} billion')
    field = []
    for grams in (10.7, 11., 11.92):
        # Treat vent and chamber estimates as alternatives, never sum them.
        kg = grams * 365 / 1000
        revenue = 4 * kg * .80 * .05 * 18
        field.append(dict(grams_person_day=grams, current_rate_stress_Mt=n * kg * .8 / 1e6,
                          people_needed_bn=need / (kg * .8), annual_fuel_usd=revenue,
                          installed_ceiling_usd=revenue * (1-1.1**-10) / .1))
    a.destination.mkdir(exist_ok=True, parents=True)
    emit(a.destination / 'septic.csv', field)
    emit(a.destination / 'population.csv', [dict(group=g, **p) for g, p in mixes.items()])
    emit(a.destination / 'geography.csv', by_area)
    emit(a.destination / 'scenarios.csv', results)
    print(f'India 2022 GAINS {india_gains:.6f} Mt vs 0.781 Mt NID. Ratio {ratio:.5f}')
    print(f'India domestic proxy {mass["India"]:.6f} Mt, sensitivity {mass["India"]*ratio:.6f}')
    print(f'Target {target:.6f} Mt. If half solids, need {need:.6f} Mt from domestic wastewater.')


if __name__ == '__main__':
    main()
