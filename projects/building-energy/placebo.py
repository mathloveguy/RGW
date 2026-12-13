"""Read two simulated EEmeter electricity samples. Never import or install the wheel."""
import csv
import gzip
import hashlib
import io
import json
import sys
from collections import defaultdict
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

SHA = "79a7d50537896f84a429e0c37451e8cf03df651cf7ebd816a8a1f2ec5d8ba3bd"
DAY = timedelta(days=1)


def load(archive, name):
    data = defaultdict(list)
    with archive.open("eemeter/samples/" + name) as f:
        with io.TextIOWrapper(gzip.GzipFile(fileobj=f), newline="") as stream:
            reader = csv.reader(stream)
            next(reader)
            for timestamp, value in reader:
                if value.lower() != "nan":
                    data[date.fromisoformat(timestamp[:10])].append(F(value))
    return data


def regression(pre, post, heating):
    """Daily kWh on intercept and degree hours. Center before solving normal equations."""
    z, x, y = zip(*pre)

    def cross(a, b):
        ma, mb = mean(a), mean(b)
        return sum((i-ma)*(j-mb) for i, j in zip(a, b))

    xx, xy, yy = cross(x, x), cross(x, y), cross(y, y)
    xz, yz = cross(x, z), cross(y, z)
    if heating:
        det = xx*yy - xy*xy
        if not det:
            return None
        b, c = (yy*xz-xy*yz)/det, (xx*yz-xy*xz)/det
    elif xx:
        b, c = xz/xx, 0
    else:
        return None
    a = mean(z)-b*mean(x)-c*mean(y)
    predictions = [a+b*i+c*j for _, i, j in post]
    if min(predictions) <= 0:
        return None
    return 1 - sum(k for k, _, _ in post)/sum(predictions)


def evaluate(kwh, temp, start, gap, days, meta):
    heating = meta["annual_baseline_heating_load"] > 0
    cool = meta["baseline_cooling_balance_point"]
    heat = meta.get("baseline_heating_balance_point", 0)

    def window(first):
        groups = defaultdict(list)
        for i in range(days):
            day = first+i*DAY
            ts = temp[day]
            if len(kwh[day]) != 1 or len(ts) not in (23, 24, 25):
                raise ValueError(f"Check missing or duplicate values on {day}")
            key = day.weekday(), len(ts), mean(ts)//5
            cdh = sum(max(0, t-cool) for t in ts)
            hdh = sum(max(0, heat-t) for t in ts) if heating else 0
            groups[key].append((kwh[day][0], cdh, hdh))
        return groups, [r for rows in groups.values() for r in rows]

    a, pre = window(start - days*DAY)
    b, post = window(start + gap*DAY)
    raw = 1 - sum(r[0] for r in post)/sum(r[0] for r in pre)
    weights = {key: min(len(a[key]), len(b[key])) for key in a.keys() & b.keys()}
    n = sum(weights.values())

    def weighted(groups, col):
        return sum(w*mean(r[col] for r in groups[key]) for key, w in weights.items())

    adjusted = 1 - weighted(b, 0)/weighted(a, 0) if n else None
    fitted = regression(pre, post, heating)
    cdh = [weighted(g, 1)/n for g in (a, b)] if n else []
    maxima = [max(r[i] for r in pre) for i in (1, 2)]
    beyond = sum(c > maxima[0] or h > maxima[1] for _, c, h in post)
    return raw, n, adjusted, fitted, beyond, cdh


def report(archive, temp, name):
    meta = json.loads(archive.read("eemeter/samples/metadata.json"))[name]
    start = date.fromisoformat(meta["blackout_start_date"])
    gap = (date.fromisoformat(meta["blackout_end_date"]) - start).days + 1
    kwh = load(archive, meta["meter_data_filename"])
    target = 1 - meta["annual_reporting_total_load"]/meta["annual_baseline_total_load"]
    print(name, f"annual target {target:.1%}")
    print("Gap start  Days  Raw      Weight  Matched  Fitted  Beyond   Matched cooling degree-hours/day")
    fake = start - 70*DAY
    tests = []
    while fake - 56*DAY >= min(kwh):
        assert fake + (gap+56)*DAY <= start
        tests.append((fake, 56))
        fake -= 28*DAY

    def pct(x):
        return "     NA" if x is None else f"{float(x):+7.1%}"

    for d, days in tests + [(start, 56), (start, 364)]:
        raw, n, matched, fitted, beyond, cdh = evaluate(kwh, temp, d, gap, days, meta)
        print(d, f"{days:3}", pct(raw), f"{n:6}", pct(matched), pct(fitted), f"{beyond:6}",
              *(f"{float(v):7.1f}" for v in cdh), "actual" if d == start else "placebo")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 placebo.py PATH_TO_EEMETER_3.1.1_WHEEL")
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        sys.exit("Expected the original EEmeter 3.1.1 wheel")
    with ZipFile(path) as archive:
        weather = load(archive, "il-tempF.csv.gz")
        for series in ("il-electricity-cdd-hdd-daily", "il-electricity-cdd-only-daily"):
            report(archive, weather, series)
