"""Best possible allocation of a replaceable humidity medium to hourly RH samples."""
import csv
from math import log
from pathlib import Path
import sys
from common import B, HERE, K, MC, MW, TARIFFS, write
from humidity import CAPS, FULL, LIFE, MEDIUM

YEARS = 5

def annual():
    src = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE.parents[1]/'sky'/'climate'/'year.csv'
    with src.open() as f:
        obs = list(csv.DictReader(f))
    for site in sorted({x['site'] for x in obs}):
        sample = [r for r in obs if r['site'] == site]
        assert {int(r['UTC_hour']) for r in sample} == set(range(8784))
        assert len(sample) == 8784
        yield site, sample

def ordered_val(hrs, L, tariff, water, W, repeats):
    # For each slot, maximize residual value per kg before any media or fixed costs.
    # At U = 0 the electricity floor exceeds $5/t. If the slot can contribute,
    # its maximum is at U = L and Y = H W / L (see HUMIDITY.md).
    spare = B - tariff * K * (FULL - L) / 1000
    assert B < tariff * K * FULL / 1000
    remaining = LIFE
    cash = kg = 0.
    allowed = 0
    for h in hrs:
        y = W * h / L
        budget = (y * MC * spare - water * MW * W) / 1000
        if h <= 0 or budget <= 0:
            break
        allowed += 1
        n = min(remaining, YEARS * repeats)
        cash += n * budget
        kg += n * y * MC
        remaining -= n
    return dict(hours_positive=allowed, cycles_used=LIFE - remaining,
                kg_CO2_kg_at_optimum=kg, max_price_USD_kg=cash)

def ceilings():
    for site, sample in annual():
        for series in ['RH_pct', 'station_RH_pct']:
            h = sorted([log(80 / float(d[series])) for d in sample if d[series]], reverse=True)
            if not h:
                continue
            for cap, L in list(CAPS.items())[-2:]:
                tariff = min(TARIFFS)
                for name, W in MEDIUM.items():
                    for water in (.50, 1.):
                        for speed in (1, 6):
                            result = ordered_val(h, L, tariff, water, W, speed)
                            yield dict(site=site, series=series, hours=len(h), years=YEARS,
                                       max_cycles_h=speed, life=LIFE, medium=name, cap=cap,
                                       power_USD_MWh=tariff, water_USD_m3=water, **result)

if __name__ == '__main__':
    write('weather.csv', ceilings())
