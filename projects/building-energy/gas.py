"""Fixed weather support rule for two simulated daily gas meters. Read data only."""
import hashlib
import json
import sys
from datetime import date
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

from placebo import DAY, SHA, load


def test(gas, weather, start, gap, n, base):
    def row(day):
        temps = weather[day]
        if len(gas[day]) != 1 or len(temps) not in (23, 24, 25):
            raise ValueError(f"Incomplete day {day}")
        h = sum(max(0, base-t) for t in temps) if base is not None else 0
        return h, gas[day][0]

    x, y = zip(*(row(start+(i-n)*DAY) for i in range(n)))
    z, actual = zip(*(row(start+(gap+i)*DAY) for i in range(n)))
    lo, hi = min(x), max(x)
    inside = [v for v in z if lo <= v <= hi]
    share = F(sum(inside), sum(z)) if sum(z) else F(1)
    screen = 10*len(inside) >= 9*n and share >= F(9, 10)
    b = 0
    if base is not None:
        xx = sum(t*t for t in x) - n*mean(x)**2
        if not xx:
            return len(inside), share, None, False
        b = (sum(t*w for t, w in zip(x, y)) - n*mean(x)*mean(y))/xx
    a = mean(y)-b*mean(x)
    predicted = [a+b*t for t in z]
    if min(predicted) <= 0:
        return len(inside), share, None, False
    if n == 56 and start == date(2016, 5, 30) and base is not None:
        print("Pre and post days without heating degree-hours:", x.count(0), z.count(0))
        print(f"Predicted {float(sum(predicted)):.3f} therm, actual {float(sum(actual)):.3f} therm")
    return len(inside), share, 1-sum(actual)/sum(predicted), screen


def report(archive, weather, name):
    meta = json.loads(archive.read("eemeter/samples/metadata.json"))[name]
    start = date.fromisoformat(meta["blackout_start_date"])
    gap = (date.fromisoformat(meta["blackout_end_date"])-start).days+1
    gas = load(archive, meta["meter_data_filename"])
    base = meta.get("baseline_heating_balance_point")
    tests = [(start-(70+i*28)*DAY, 56) for i in range(10)]
    if tests[0][0]+(gap+56)*DAY > start or tests[-1][0]-56*DAY < min(gas):
        raise ValueError("Review placebo dates")
    print(name, "gap start, days, supported days, supported heat share, saving, screen")
    passed = []
    for d, n in tests+[(start, 56), (start, 364)]:
        count, share, rate, ok = test(gas, weather, d, gap, n, base)
        print("placebo" if d != start else "project", d, n, count, f"{float(share):.1%}",
              "NA" if rate is None else f"{float(rate):+.1%}", "pass" if ok else "flag")
        if d != start and ok:
            passed.append(abs(rate))
    print("Placebos retained", len(passed), "at least 10 points", sum(t >= F(1, 10) for t in passed),
          "max absolute", f"{float(max(passed)):.1%}" if passed else "NA")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 gas.py PATH_TO_EEMETER_3.1.1_WHEEL")
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        sys.exit("Expected the original EEmeter 3.1.1 wheel")
    with ZipFile(path) as archive:
        weather = load(archive, "il-tempF.csv.gz")
        for name in ("il-gas-hdd-only-daily", "il-gas-intercept-only-daily"):
            report(archive, weather, name)
