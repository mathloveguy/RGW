"""Positive control: can the CEMS regression find a known night margin?

Siler-Evans, Azevedo and Morgan (2012, ES&T 46:4742) regress the hourly
change in CEMS CO2 on the hourly change in fossil gross generation, with 24
separate regressions by hour of day. For MRO (the upper Midwest), 2006-2011,
they report a marginal CO2 factor about 30% higher at midnight than at noon.

This script repeats that regression on the core MRO states (Minnesota,
Wisconsin, Iowa, Nebraska, North and South Dakota) for one year, using the
aggregation of cems_mef.py. All units are taken on Central Standard Time; the
Mountain-time parts of the Dakotas and Nebraska are off by one hour. It
prints the 24 hourly factors and the midnight-to-noon ratio, then the same
ratios for the levels regression of cems_mef.py pooled by hour of day.

Run from the repository root:
    python3 projects/industrial-heat/marginal/control_mro.py \
        DIR/emissions-hourly-2010-{mn,wi,ia,ne,nd,sd}.csv
"""
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cems_mef import read_campd  # noqa: E402


def hour_slopes(tot):
    """Hour of day (start of the later hour) -> slope in kg/MWh, and n."""
    bins = {}
    for t, (g, e) in tot.items():
        p = tot.get(t - timedelta(hours=1))
        if p is not None:
            bins.setdefault(t.hour, []).append((g - p[0], e - p[1]))
    return {h: (np.polyfit(*np.array(v).T, 1)[0] * 1000, len(v))
            for h, v in sorted(bins.items())}


def level_slopes(tot):
    """Hour of day -> slope of CO2 on gross load across days, in kg/MWh."""
    bins = {}
    for t, (g, e) in tot.items():
        bins.setdefault(t.hour, []).append((g, e))
    return {h: (np.polyfit(*np.array(v).T, 1)[0] * 1000, len(v))
            for h, v in sorted(bins.items())}


def ratios(slopes):
    night = np.mean([slopes[h][0] for h in range(0, 6)])
    midday = np.mean([slopes[h][0] for h in range(10, 15)])
    return slopes[0][0] / slopes[12][0], night / midday


def main():
    tot, n_units, _ = read_campd(sys.argv[1:], {})
    gross = sum(v[0] for v in tot.values())
    co2 = sum(v[1] for v in tot.values())
    slopes = hour_slopes(tot)
    print(f"{n_units} units, {len(tot)} hours, mean intensity "
          f"{co2 / gross * 1000:.0f} kg/MWh gross")
    for name, sl in (("hourly changes", slopes), ("levels", level_slopes(tot))):
        print(name + ": " + " ".join(f"{h}:{b:.0f}" for h, (b, _) in sl.items()))
        r0, r1 = ratios(sl)
        print(f"{name}: midnight/noon {r0:.2f}; mean 00-05 / 10-14 {r1:.2f}")


if __name__ == "__main__":
    main()
