"""Did CAISO's batteries use their charging headroom during System curtailment (2024, 2025)?

EIA-930 leaves CAISO's (CISO) battery column blank and reports batteries under
"other fuel sources". That hourly series falls to -8.5 GW at midday and peaks in the
evening, so it is read here as net battery output; small non-battery sources in it
make charging look slightly smaller than it was. For each PST hour with System
curtailment in CAISO's 5-minute workbook, the script reports
  * charging as a share of the largest hourly charging in the same month, a lower
    bound on the fleet's charging capability, weighted by System curtailed energy;
  * energy charged since midnight PST as a share of the month's largest daily charge,
    a rough state-of-charge proxy that assumes the fleet is near empty at midnight;
  * charging relative to the median of uncurtailed hours with the same month and
    PST hour (8 a.m. to 3 p.m.).

Run from the repository root with the inputs listed in observed_inputs.csv:
    python3 projects/industrial-heat/marginal/caiso_batteries.py DIR/production-and-curtailments-data-june-december-2025.xlsx DIR/EIA930_BALANCE_2025_Jan_Jun.csv DIR/EIA930_BALANCE_2025_Jul_Dec.csv
For 2024, add --year 2024 with that year's workbook and EIA-930 files.
"""
import argparse
import csv
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caiso_curtail import PST, curtailment, pst_hour  # noqa: E402

COL = "Net Generation (MW) from Other Fuel Sources"


def battery_output(paths, start, hours):
    out = np.full(hours, np.nan)
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Balancing Authority"] != "CISO":
                    continue
                if (r.get("Net Generation (MW) from Battery Storage") or "").strip():
                    raise SystemExit("CISO now reports a battery column; revisit the proxy")
                end = datetime.strptime(r["UTC Time at End of Hour"], "%m/%d/%Y %I:%M:%S %p").replace(tzinfo=timezone.utc)
                i = int((end - timedelta(hours=1) - start).total_seconds() // 3600)
                x = (r[COL] or "").replace(",", "").strip()
                if 0 <= i < hours and x:
                    out[i] = float(x)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("curtail")
    ap.add_argument("eia", nargs="+")
    ap.add_argument("--year", type=int, default=2025)
    a = ap.parse_args()
    start = datetime(a.year, 1, 1, tzinfo=PST)
    days = (datetime(a.year + 1, 1, 1, tzinfo=PST) - start).days
    hours = 24 * days
    bat = battery_output(a.eia, start, hours)
    system = np.zeros(hours)
    for d, he, k, wind, solar, reason in curtailment(a.curtail):
        _, t = pst_hour(d, he, k)
        i = int((t - start).total_seconds() // 3600)
        if 0 <= i < hours and reason == "System" and wind + solar > 0:
            system[i] += (wind + solar) / 12
    month = np.array([(start + timedelta(hours=i)).month for i in range(hours)])
    hod = np.arange(hours) % 24
    charge = -bat
    print(f"EIA-930 CISO hours: {np.isfinite(bat).sum()}; other-fuel output {np.nanmin(bat):,.0f} to {np.nanmax(bat):,.0f} MW")
    peak = {m: np.nanmax(charge[month == m]) for m in range(1, 13)}
    print("largest hourly charging by month, MW: " + ", ".join(f"{peak[m]:,.0f}" for m in range(1, 13)))
    daily = np.nan_to_num(np.clip(charge, 0, None)).reshape(days, 24)
    done = np.concatenate([np.zeros((days, 1)), np.cumsum(daily, 1)[:, :-1]], 1).ravel()
    fullest = {m: daily.sum(1)[month[::24] == m].max() for m in range(1, 13)}

    ok = (system > 0) & np.isfinite(bat)
    w = system[ok]
    share = charge[ok] / np.array([peak[m] for m in month[ok]])
    soc = done[ok] / np.array([fullest[m] for m in month[ok]])
    print(f"\n{a.year} hours with System curtailment: {(system > 0).sum()}, {ok.sum()} with battery data, {system.sum() / 1e6:.3f} TWh")
    print(f"  charging as a share of the month's largest: median hour {np.median(share):.0%}, "
          f"curtailment-weighted mean {np.average(share, weights=w):.0%}")
    for lo, hi in ((-np.inf, 0.5), (0.5, 0.8), (0.8, np.inf)):
        sel = (share >= lo) & (share < hi)
        print(f"    {lo:>5.0%} to {hi:<5.0%}: {sel.mean():5.1%} of hours, {w[sel].sum() / w.sum():5.1%} of System curtailed energy")
    print(f"  charged since midnight as a share of the month's largest daily charge: median hour {np.median(soc):.0%}, "
          f"curtailment-weighted mean {np.average(soc, weights=w):.0%}")
    for lo, hi in ((0, 0.5), (0.5, 0.75), (0.75, np.inf)):
        sel = (soc >= lo) & (soc < hi)
        print(f"    {lo:>5.0%} to {hi:<5.0%}: {sel.mean():5.1%} of hours, {w[sel].sum() / w.sum():5.1%} of System curtailed energy")

    print("\nPST hour | hours with System curtailment | System GWh | median charging MW | median share of month's largest | median charged since midnight")
    for h in range(24):
        sel = ok & (hod == h)
        if sel.sum():
            print(f"{h:02d} | {sel.sum()} | {system[sel].sum() / 1e3:.1f} | {np.median(charge[sel]):,.0f} | "
                  f"{np.median(charge[sel] / np.array([peak[m] for m in month[sel]])):.0%} | "
                  f"{np.median(done[sel] / np.array([fullest[m] for m in month[sel]])):.0%}")

    diffs, wts = [], []
    for m in range(1, 13):
        for h in range(8, 16):
            a = ok & (month == m) & (hod == h)
            b = (system == 0) & np.isfinite(bat) & (month == m) & (hod == h)
            if a.sum() and b.sum() >= 3:
                diffs.extend(charge[a] - np.median(charge[b]))
                wts.extend(system[a])
    diffs = np.array(diffs)
    print(f"\nPST 8 a.m.-3 p.m., against uncurtailed hours of the same month and hour ({len(diffs)} hours): "
          f"median {np.median(diffs):+,.0f} MW, curtailment-weighted mean {np.average(diffs, weights=wts):+,.0f} MW; "
          f"{np.mean(diffs > 0):.0%} charge more")


if __name__ == "__main__":
    main()
