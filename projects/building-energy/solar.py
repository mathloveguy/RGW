"""Evaluate a fixed weather and volume screen on NIST NZERTF Year 2 hourly files."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from hashlib import sha256
from math import isfinite
from pathlib import Path
from statistics import mean, median
import sys

SHA = {
    "DHW": "d71590489651add1f426c62df67ce76581a5b6a1d31ce0e2ba691e153b79a66e",
    "SHW": "c9748c7395eb3112a8f76913f22e264b95d93404661973eafe659a5f98f88970",
    "OutEnv": "1177186bf4ec2a1635e812f4edaa4fa44fa40c6abf5a9d432ad209d46ede970f",
}
DAY = timedelta(days=1)
REPAIR = date(2015, 3, 17)
LOG = {date(2015, m, d) for m, d in [(3, 12), (5, 30), (5, 31), (6, 1), (8, 24),
                                      (8, 26), (10, 20), (10, 21), (10, 22)]}
GALLONS = "DHW_ManifoldHotFlow"
HEATER = "DHW_HeatPumpWaterHeaterEnergyTotal"
PUMPS = "DHW_SHWPumpsEnergywithStandby"
WATTS = ("DHW_HeatPumpWaterHeaterPowerTotal", "DHW_SHWPumpsPowerWithStandby")
SUN, TEMP = "SHW_PSPSHW", "OutEnv_OutdoorAmbTemp"


def read(root, hashes=SHA):
    series = []
    for tag, digest in hashes.items():
        path = root / (tag + "-hour.csv")
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Expected original NIST file {path}")
        with path.open(newline="") as f:
            series.append(list(csv.DictReader(f)))
    days = defaultdict(list)
    for rows in zip(*series, strict=True):
        stamp, = {r["Timestamp"] for r in rows}
        t = datetime.fromisoformat(stamp)
        days[t.date()].append((t.hour, {k: float(v) if v else None
                                       for r in rows for k, v in r.items() if k != "Timestamp"}))
    return days


@dataclass
class Daily:
    gallons: float
    heater: float
    pumps: float
    power_check: float
    sun: float
    temp: float

    @property
    def kwh(self):
        return self.heater + self.pumps


def aggregate(days):
    daily, dropped = {}, {}
    for day, items in days.items():
        if day in LOG:
            dropped[day] = "event log"
            continue
        if [t for t, _ in items] != list(range(24)):
            dropped[day] = "clock"
            continue
        rows = [r for _, r in items]
        if any(r[k] is None or not isfinite(r[k])
               for r in rows for k in (GALLONS, HEATER, PUMPS, *WATTS, SUN, TEMP)):
            dropped[day] = "missing"
            continue
        # Counters accumulate from local midnight. Use each final reading only once.
        for k in (GALLONS, HEATER, PUMPS):
            if any(a[k] > b[k] for a, b in zip(rows, rows[1:])) or rows[-1][k] <= 0:
                raise ValueError((day, k))
        daily[day] = Daily(rows[-1][GALLONS], rows[-1][HEATER]/1000, rows[-1][PUMPS]/1000,
                           sum(r[k] for r in rows for k in WATTS)/1000,
                           sum(r[SUN] for r in rows)/1000, mean(r[TEMP] for r in rows))
    return daily, dropped


def pairs(daily, center):
    for i in range(-17, -3):
        a = center + i * DAY
        b = a + 21 * DAY
        if a in daily and b in daily:
            yield a, b


def distance(x, y):
    # Equal sample sizes. Count tied values together at each right-continuous jump.
    return max(abs(sum(v <= t for v in x) - sum(v <= t for v in y))
               for t in set(x + y)) / len(x)


def total(rows, field):
    return sum(getattr(row, field) for row in rows)


def compare(daily, center):
    left, right = zip(*pairs(daily, center))
    pre, post = ([daily[t] for t in dates] for dates in (left, right))
    n = len(pre)
    def ratio(field):
        return total(post, field) / total(pre, field)
    def gap(field):
        return distance([getattr(r, field) for r in pre], [getattr(r, field) for r in post])
    draw, sun, temp = ratio("gallons"), gap("sun"), gap("temp")
    base = n >= 10 and abs(draw - 1) <= 0.05
    masks = (base, base and sun <= 0.25, base and max(sun, temp) <= 0.25)
    saving = 1 - ratio("kwh") / draw
    power = 1 - ratio("power_check") / draw
    print(center, n, f"{draw-1:+.2%}", f"{sun:.3f}", f"{temp:.3f}",
          "".join("Y" if b else "-" for b in masks), f"{1-ratio('kwh'):+.2%}",
          f"{saving:+.2%}", f"{power:+.2%}")
    return masks, saving, power


def centers():
    t = date(2015, 4, 21)
    while t + 17 * DAY <= date(2016, 1, 31):
        yield t
        t += 14 * DAY


def detail(days, daily, center):
    print("Window", center)
    for dates in zip(*pairs(daily, center)):
        rows = [daily[t] for t in dates]
        print(dates[0], dates[-1], "n", len(rows), "gal, heater/pumps/combined/check kWh",
              *(round(total(rows, k), 3) for k in ("gallons", "heater", "pumps", "kwh", "power_check")),
              "mean sun, temp", round(mean(r.sun for r in rows), 3), round(mean(r.temp for r in rows), 3))
        if center == REPAIR:
            strong = [r for t in dates for _, r in days[t]
                      if r[SUN] >= 500 and r[WATTS[1]] >= 100]
            gain = [r["DHW_WaterTempSHWHX80galOut"] - r["DHW_WaterTempSHWHX80galIn"] for r in strong]
            drop = [r["DHW_SHWGlycolTempIn"] - r["DHW_SHWGlycolTempOut"] for r in strong]
            print("Bright pumped hours, median water rise and glycol drop in C",
                  len(strong), round(median(gain), 3), round(median(drop), 3))
            moving = sum(max(r["SHW_SHWHX80galWaterFlow"] for _, r in days[t]) > 0 for t in dates)
            print("Days with positive internal HX volume", moving)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 solar.py DIRECTORY_WITH_THREE_HOURLY_FILES")
    days = read(Path(sys.argv[1]))
    daily, omitted = aggregate(days)
    print("Retained days", len(daily), "excluded", Counter(omitted.values()))
    for d, why in omitted.items():
        print(d, why)
    print("date n draw_change D_sun D_temp pass energy_drop per_gal_drop power_check")
    compare(daily, REPAIR)
    tests = {t: compare(daily, t) for t in centers()}
    for i, name in enumerate(("volume", "plus sun", "plus sun and air")):
        retained = {t: row[1] for t, row in tests.items() if row[0][i]}
        print(name, len(retained), ">=10 points", sum(abs(v) >= 0.10 for v in retained.values()),
              "max absolute", f"{max(map(abs, retained.values())):.2%}" if retained else "NA")
    detail(days, daily, REPAIR)
    for t, (masks, _, _) in tests.items():
        if masks[-1] or t in (date(2015, 4, 21), date(2016, 1, 12)):
            detail(days, daily, t)
