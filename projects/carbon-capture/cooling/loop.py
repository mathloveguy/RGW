"""Price the same PULSE duty with a different water circuit. See README.md."""
from collections import Counter
from functools import lru_cache
import csv
from math import ceil, expm1, log, pi
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'pressure' / 'model'))
from common import ANNUAL, FLOW, ELEC, HOURS, OWN, TARGET, read
from routing import COLD, WATER
from switching import UPLIFT
from utilities import AUX, chilling, C, K, R_GAS, PRESS

PULSE = {k: float(v) for k, v in read('pulse')[-1].items()}
LIFE = {k: float(v) for k, v in read('calendar')[-1].items()}
LEDGER = {row['item']: float(row['usd_t']) for row in read('ledger')}
TOWER = 632 * 1.055056                # GJ/h. Exhibit 8-2 rather than the capture system alone.
FLOW_REF = 63216                     # circulating gpm
RANGE = 20 * 5 / 9                   # K
LMTD = 1.5 / log(4 / 2.5)
FAN = K / C * R_GAS * 313.15 / PRESS / (.70 * FLOW) * ELEC
REJECT = (LEDGER['shared_cooling_fan'] - FAN) / AUX * 585   # GJ/h
RUN_HOURS = int(HOURS)
REACTION = 1000 * PULSE['average_MW']  # kW
OTHER = REJECT / .0036 - REACTION
RANGES = [i/2 for i in range(3, 23)] + [RANGE]
assert PULSE['m'] == 20 and RUN_HOURS == 7446 and PULSE['units'] == 9


def histogram(source=None):
    """Optional raw LCDv2 import. No interpolation or duplicate-hour weighting."""
    path = HERE / 'wet_bulb.csv'
    if source:
        data = {}
        with open(source, encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if r['REPORT_TYPE'] == 'FM-15' and r['HourlyWetBulbTemperature']:
                    hour = r['DATE'][:13]
                    assert hour not in data and hour.startswith('2022') and r['STATION'] == 'USW00093819'
                    data[hour] = float(r['HourlyWetBulbTemperature'])
        with path.open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(['wet_C', 'hours'])
            writer.writerows(sorted(Counter(data.values()).items()))
    with path.open() as f:
        return sorted(float(r['wet_C']) for r in csv.DictReader(f) for _ in range(int(r['hours'])))


def makeup(cycles):
    return FLOW_REF * (.016 * (1 + 1 / (cycles - 1)) + .00001)


def transfer(cycles=4):
    # Hold chemicals and tower power fixed per GJ. Charge the missing ground pump.
    water = 674328 / ANNUAL + 120 * ELEC / FLOW
    return (AUX + 120 * ELEC / FLOW + water * (makeup(cycles) / makeup(4) - 1)) * FLOW / TOWER


def water_paths(rise):
    peak = PULSE['cold_kW'] / (995 * 4.18 * rise)
    price, number, diameter = min(
        (count * dollars, count, d) for d, dollars in COLD.items()
        for count in [ceil(peak / (pi / 4 * (d / 1000)**2 * 3))])
    return peak, number, diameter, 2 * PULSE['units'] * price * WATER * UPLIFT * OWN


def max_inlet(rise):
    # Preserve at least the original cold conductance times 3.19 K at 34 C.
    return 34 + rise / expm1(-rise / LMTD)


@lru_cache(None)
def rate(wet, rise, head, trim):
    """kW electric by service, then kW of cold and degrees of rise."""
    water = max(15.6, wet + 4.8)
    condense = max(35., water + RANGE + 4.)
    supply = max_inlet(rise)
    pump = REACTION * 9.80665 * head * .3048 / (4180 * rise * .80)
    paid = 1310 * REACTION * .0036 / TOWER

    def kw(duty, evaporate):
        return duty * 3 * (condense - evaporate) / (273.15 + evaporate)

    # Raw gas reaches 30 C at worst if the auxiliary loop is held at 25.6 C.
    raw = max(0., chilling(20.) - chilling(min(30., water + 4.4))) * FLOW / .0036
    # Water through the bed picks up 'rise' K. Chill part or all of that range.
    bed = REACTION * min(1., max(0., (water - supply) / rise))
    aux = (OTHER - raw) * max(0., (water - 25.6) / RANGE) if trim else 0.
    subtotal = (max(0., pump - paid), kw(raw, 15.), kw(bed, supply - 5), kw(aux, 20.6))
    # Six beds can overlap briefly. Bound reaction cooling with six branch peaks.
    bound = raw + bed * 6 * PULSE['cold_kW'] / REACTION + aux
    return (sum(subtotal), *subtotal, raw + bed + aux, bound, rise)


def assess(wet, *, head=100, cycles=4, fixed=None, trim=True):
    # Enumerate the lowest allowed range, which sets the peak valve flow.
    # Each hour can use any allowed range on that hardware.
    utility = FAN + REJECT / FLOW * transfer(cycles)
    best = None
    weights = Counter(wet)
    for minimum in ([fixed] if fixed else RANGES):
        choices = [fixed] if fixed else [v for v in RANGES if v >= minimum]
        hourly = [min(rate(w, d, head, trim) for d in choices) for w in weights]
        def avg(i):
            return sum(n * row[i] for n, row in zip(weights.values(), hourly)) / len(wet)
        peak, count, dn, price = water_paths(minimum)
        delta = avg(0) * (ELEC + .0036 * transfer(cycles)) / FLOW
        change = (utility - LEDGER['shared_cooling_fan'] - LEDGER['added_pump']
                  + delta + price - water_paths(1.5)[3])
        ten = LIFE['cap_10y'] + change
        if best is None or ten < best['ten_year']:
            best = dict(ten_year=ten, cycle_only=LIFE['at_210k'] + change,
                        room_usd=(TARGET - ten)/OWN, rise_min=minimum, peak_m3_s=peak,
                        paths=count, dn=dn, extra_pump_kW=avg(1), feed_kW=avg(2),
                        bed_kW=avg(3), other_kW=avg(4), peak_cold_MW=max(r[5] for r in hourly)/1000,
                        six_peak_MW=max(r[6] for r in hourly)/1000)
    return best


def main(source=None):
    wet = histogram(source)
    best = wet[:RUN_HOURS]
    print('Wet bulb hours, missing, warmest selected C', len(wet), 8760-len(wet), best[-1])
    for rise in (1.5, 8., RANGE):
        cut = max_inlet(rise) - 4.8
        print(f'Rise {rise:.3f} K, wet <= {cut:.3f} C, hours {sum(w <= cut for w in wet)}, '
              f'peak m3/s, paths, DN, water switches USD/t {water_paths(rise)}')
    print('15.6 C supply hours', sum(w <= 10.8 for w in wet))
    needs = sorted(min(rate(w, d, 100, True)[6] for d in RANGES) for w in wet)
    print('3 MW eligible hours, minimum MW to fit 7446',
          sum(x <= 3000 for x in needs), needs[RUN_HOURS - 1] / 1000)
    print('Makeup at 4,6 cycles gpm', makeup(4), makeup(6))
    print('Tower GJ/h, PULSE rejection GJ/h, fan USD/t', TOWER, REJECT, FAN)
    print('Old, revised and six-cycle USD/GJ', AUX * FLOW / 585, transfer(), transfer(6))
    print('Old transfer-only to revised USD/t',
          (AUX * FLOW / 585 - transfer()) * REJECT / FLOW)
    print('Hardware stress USD/t (9, 3.2 and 3.7)',
          [x * 1000 * 671212 / 480070 * REJECT / TOWER * OWN for x in (14799, 5987, 11166)])
    def best_fixed(sample):
        return min((assess(sample, fixed=v) for v in RANGES), key=lambda row: row['ten_year'])

    cases = {
        'netl_design': assess([10.8], fixed=RANGE),
        'coolest_fixed': best_fixed(best),
        'coolest': assess(best),
        'coolest_six': assess(best, cycles=6),
        'even_fixed': best_fixed(wet),
        'even': assess(wet),
        'even_no_other_trim': assess(wet, trim=False),
        'even_six': assess(wet, cycles=6),
        'even_85ft': assess(wet, head=85),
        'even_85ft_six': assess(wet, head=85, cycles=6),
        'even_20ft': assess(wet, head=20),
    }
    for row in ('even', 'coolest'):
        saved = cases[row]['ten_year'] - cases[row + '_six']['ten_year']
        print(f'{row}: 6 vs 4, gross annual saving USD {saved * ANNUAL:.0f}')
    with (HERE / 'cases.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['case', *cases['even']])
        for name, row in cases.items():
            writer.writerow([name, *(round(x, 7) for x in row.values())])


if __name__ == '__main__':
    main(*sys.argv[1:])
