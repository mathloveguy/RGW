"""Two-shift dispatch, exact arithmetic. Powers in MW, energy in MWh."""

import csv
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

DAY_HEAT = F("3.25")
BOILER = F("0.9")
ETA = F("0.95")


def shifts():
    result = []
    with Path(__file__).with_name("gb2025.csv").open(encoding="ascii") as f:
        for i, row in enumerate(csv.DictReader(f)):
            if date.fromisoformat(row["day_utc"]) != date(2025, 1, 1) + timedelta(days=i):
                raise ValueError("Check day sequence")
            result.append((F(row["night_sum_24"])/24, F(row["day_sum_24"])/24))
    if len(result) != 365:
        raise ValueError("Expected 365 shifts of each type")
    return result


def meter(charge, cap, cop, eta):
    """Night electricity, day electricity and gas input per cycle. Tank starts empty."""
    night = (1 + charge) / cop
    tank = 12 * charge
    delivered = eta * tank / 12
    day = min(cap, (DAY_HEAT-delivered)/3)
    gas = (DAY_HEAT-delivered-3*day) / BOILER
    assert 0 <= night <= 1 and 0 <= day <= cap and gas >= 0
    assert 0 <= tank <= 12 and tank - 12*delivered/eta == 0
    assert night*cop - charge == 1 and 3*day + gas*BOILER + delivered == DAY_HEAT
    return 12*night, 12*day, 12*gas


def change(charge, cap, cop, eta, data):
    base = meter(F(0), cap, cop, eta)
    new = meter(charge, cap, cop, eta)
    dn, dd, dg = (x-y for x, y in zip(new, base))
    saving = -(35*dn + 100*dd + 45*dg)
    delta = [n*dn + d*dd + 180*dg for n, d in data]
    # Check the meter differences against the avoided heat by marginal source.
    stored = charge*eta
    backup = min(stored, DAY_HEAT-3*cap)
    for (n, d), kg in zip(data, delta):
        assert kg == 12*(charge*n/cop - 200*backup - d*(stored-backup)/3)
    return saving, delta


def compare(data, cap, cop, eta):
    gap = DAY_HEAT - 3*cap
    assert 0 < gap < eta <= 1 and cop >= 2
    # All vertices of the piecewise-linear cost problem.
    options = [F(0), gap/eta, F(1)]
    rows = [change(c, cap, cop, eta, data) for c in options]
    assert rows[0][0] == 0 < rows[1][0] < rows[2][0]
    for name, (saving, delta) in zip(("backup", "full"), rows[1:]):
        print(f"{float(cap):.2f}  {float(cop):.1f}  {float(eta):.2f}  {name:6}  "
              f"{float(saving):8.2f}  {sum(x>0 for x in delta):4}  {float(sum(delta)/1000):9.3f}")
    return rows


if __name__ == "__main__":
    print("Day cap, night COP, yield, rule, GBP saved/day, higher CO2 days, change (t CO2)")
    sample = [(F(300), F(200))]
    example = compare(sample, F(1), F(2), ETA)
    assert example[-1] == (220, [640])
    data = shifts()
    print("GB 2025 shifts")
    for cap, cop, eta in (("1", "2", ETA), ("1.05", "2", ETA), ("1", "2.5", ETA),
                          ("1", "3", ETA), ("1", "2", F(1))):
        compare(data, F(cap), F(cop), eta)
    n, d = map(mean, zip(*data))
    gap = (n/2 - ETA*d/3) / (200-d/3)
    switch = (DAY_HEAT-gap)/3
    assert sum(change(F(1), switch, F(2), ETA, data)[1]) == 0
    print(f"Average night/day: {float(n):.3f}, {float(d):.3f} kg CO2/MWh")
    print(f"Zero annual change at {float(switch):.6f} MW of daytime grid headroom")
