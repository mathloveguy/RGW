"""CAISO wind and solar curtailment by year and reason, and what added load could absorb.

Reads CAISO's yearly production and curtailments workbooks (2019-2025). For each
year and reason (System, Local, or unlabeled before April 2022) it reports the
curtailed energy, the interval-hours with any curtailment, the share in hours
ending 9-16, and the full-load hours that X MW of added flexible load could
absorb: the sum over 5-minute intervals of min(X, curtailed MW)/12, divided by X.
With --storage it also reports, for System curtailment, the share that added
four-hour storage could absorb with curtailment held fixed: E MWh a day at E/4 MW,
taking min(E, sum over the day of min(E/4, curtailed MW)/12) on each workbook date.

Run from the repository root with the workbooks listed in observed_inputs.csv:
    python3 projects/industrial-heat/marginal/caiso_curtail_years.py DIR/productionandcurtailmentsdata_2019.xlsx ...
    (add --storage before the files for the storage check)
"""
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caiso_curtail import rows  # noqa: E402

SIZES = (10, 100, 1000, 3000)
STORAGE = (1000, 3000, 10000, 30000)        # MWh a day, at a quarter of that in MW


def scan(path, days=None):
    """Totals keyed by (year, reason); 'all' sums every reason. If days is a dict, System
    curtailment MW are also appended to days[(year, date)]."""
    out = defaultdict(lambda: defaultdict(float))
    seen = set()
    for r in rows(path, "Curtail"):
        d = date(1899, 12, 30) + timedelta(days=int(float(r["Date"])))
        he, k = int(float(r["Hour"])), int(float(r["Interval"]))
        mw = float(r.get("Wind Curtailment") or 0) + float(r.get("Solar Curtailment") or 0)
        reason = (r.get("Reason") or "").strip() or "unlabeled"
        assert (d, he, k, reason) not in seen, "repeated interval"
        seen.add((d, he, k, reason))
        if mw <= 0:
            continue
        if days is not None and reason == "System":
            days.setdefault((d.year, d), []).append(mw)
        for kind in (reason, "all"):
            o = out[(d.year, kind)]
            o["MWh"] += mw / 12
            o["intervals"] += 1
            o["midday"] += mw / 12 if 9 <= he <= 16 else 0
            for x in SIZES:
                o[x] += min(mw, x) / 12
    return out


def storage(days):
    """Share of each year's System curtailment that E MWh a day of four-hour storage absorbs."""
    for year in sorted({y for y, _ in days}):
        v = [mw for (y, _), mw in days.items() if y == year]
        total = sum(map(sum, v)) / 12
        got = [sum(min(e, sum(min(e / 4, c) for c in day) / 12) for day in v) / total for e in STORAGE]
        print(f"{year}: {total / 1e6:.3f} TWh of System curtailment on {len(v)} days; added four-hour storage absorbs "
              + ", ".join(f"{g:.0%} at {e / 1000:g} GWh a day" for e, g in zip(STORAGE, got)))


if __name__ == "__main__":
    store = sys.argv[1] == "--storage"
    paths = sys.argv[2:] if store else sys.argv[1:]
    days = {} if store else None
    print("year reason     TWh  interval-hours  hours ending 9-16  "
          + "  ".join(f"{x} MW" for x in SIZES) + "  (absorbable full-load hours)")
    for p in paths:
        for (year, kind), o in sorted(scan(p, days).items(), key=lambda t: (t[0][0], t[0][1] == "all", t[0][1])):
            print(f"{year} {kind:9s} {o['MWh']/1e6:6.3f} {o['intervals']/12:15,.0f} "
                  f"{o['midday']/o['MWh']:18.0%}  " + "  ".join(f"{o[x]/x:6,.0f}" for x in SIZES))
    if store:
        print()
        storage(days)
