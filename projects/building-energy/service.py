"""Cross-check daily counters and compare hot-water draw temperatures at the manifold."""
import csv
from datetime import date
from hashlib import sha256
from math import isfinite
from pathlib import Path
import sys

from solar import GALLONS, HEATER, PUMPS, REPAIR, aggregate, pairs, read, total

PREFIX_BYTES = 72 * 1024**2
PREFIX_SHA = "18cec4b824e3ea04b2d8ed0a86cec564f2a4892b485f8511a75eca5f06889d08"


def minutes(path, daily):
    selected = {t: [] for pair in pairs(daily, REPAIR) for t in pair}
    with path.open("rb") as f:
        if sha256(f.read(PREFIX_BYTES)).hexdigest() != PREFIX_SHA:
            raise ValueError("Expected first 72 MiB of NIST Year 2 DHW-minute.csv")
    fields = (GALLONS, "DHW_WaterTempManifoldHotIn", "DHW_WaterTempManifoldColdIn", HEATER, PUMPS)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            t = date.fromisoformat(r["Timestamp"][:10])
            if t > max(selected):
                break
            if t in selected:
                selected[t].append(tuple(float(r[k]) for k in fields))
    for t, rows in selected.items():
        v, _, _, heater, pumps = rows[-1]
        if (rows[0][0] != 0 or abs(v - daily[t].gallons) > 1e-6
                or abs(heater/1000 - daily[t].heater) > 1e-6
                or abs(pumps/1000 - daily[t].pumps) > 1e-6):
            raise ValueError(f"Counter mismatch on {t}")
    return selected


def compare(daily, samples, lag):
    intensity = []
    for dates in zip(*pairs(daily, REPAIR)):
        volume = hot = cold = 0
        for t in dates:
            rows = samples[t]
            for a, b in zip(rows, rows[1:]):
                drawn = b[0] - a[0]
                th, tc = (a if lag else b)[1:3]
                if drawn < 0 or not all(isfinite(x) for x in (drawn, th, tc)):
                    raise ValueError(f"Review draw on {t}")
                volume += drawn
                hot += drawn * th
                cold += drawn * tc
        energy = total([daily[t] for t in dates], "kwh")
        print(dates[0], "gallons, weighted hot, cold, difference, gallon-degrees",
              *(round(x, 3) for x in (volume, hot/volume, cold/volume, (hot-cold)/volume, hot-cold)))
        intensity.append(energy/(hot-cold))
    print("Apparent electricity reduction per gallon-degree", f"{1-intensity[1]/intensity[0]:+.2%}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 service.py YEAR2_HOURLY_DIRECTORY DHW-minute.csv")
    data, _ = aggregate(read(Path(sys.argv[1])))
    samples = minutes(Path(sys.argv[2]), data)
    print("Days with matching counters", len(samples))
    for lag in (False, True):
        print("Temperature at", "previous sample" if lag else "current sample")
        compare(data, samples, lag)
