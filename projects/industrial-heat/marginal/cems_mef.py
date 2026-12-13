"""Plant-level marginal CO2 from EPA CEMS, 2025, for a group of states.

observed_mef.py estimates CO2 from fuel-average factors, so it cannot see
heat-rate differences between gas units. Here the CO2 is measured: EPA's
Clean Air Markets Program Data (CAMPD) bulk files give each fossil unit's
hourly gross load and CO2 mass. Georgia and Alabama hold most of Southern
Company's fleet, the core of Cambium's SERTP region. Louisiana and Arkansas
hold most of Entergy's fleet, the core of MISO South.

Units report in local standard time (40 CFR Part 75), so Alabama (Central)
is shifted one hour to Eastern standard time with --shift AL=1. The
hourly totals of gross load
and CO2 then go through the same Siler-Evans regression and scoring as
observed_mef.py. Gross load includes station service, so the factor per net
MWh is a few percent higher. Imports, renewables and units outside the two
states are not represented.

Run from the repository root:
    python3 projects/industrial-heat/marginal/cems_mef.py --cache DIR \
        --campd emissions-hourly-2025-ga.csv emissions-hourly-2025-al.csv
    python3 projects/industrial-heat/marginal/cems_mef.py --cache DIR \
        --campd emissions-hourly-2025-la.csv emissions-hourly-2025-ar.csv \
        --region "MISO South" --shift --out \
        projects/industrial-heat/marginal/cems_results_miso_south.csv
"""
import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cambium import load  # noqa: E402
from storage import dispatch, replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from observed_mef import WARM, hourly, marginal_table  # noqa: E402

SHORT_TON = 0.90718474  # t


def read_campd(paths, shift):
    """{hour start, EST: [gross MW, CO2 t]} summed over units.

    Hours that lack any state's rows, such as the first and last after the
    time shift, are dropped. A row of a unit that did not operate still counts
    its state as present, so an hour when a small state's units are all off
    stays in, with zero output from that state.
    """
    tot = defaultdict(lambda: [0.0, 0.0])
    seen = defaultdict(set)
    units, rows = set(), 0
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                t = (datetime.strptime(r["Date"], "%Y-%m-%d")
                     + timedelta(hours=int(r["Hour"]) + shift.get(r["State"], 0)))
                seen[t].add(r["State"])
                load_mw = r["Gross Load (MW)"].strip()
                co2 = r["CO2 Mass (short tons)"].strip()
                if not load_mw and not co2:
                    continue
                cell = tot[t]
                cell[0] += float(load_mw or 0)
                cell[1] += float(co2 or 0) * SHORT_TON
                units.add((r["Facility ID"], r["Unit ID"]))
                rows += 1
    states = set().union(*seen.values())
    tot = {t: v for t, v in tot.items() if seen[t] == states}
    return tot, len(units), rows


def level_table(tot):
    """(season, hour) -> slope of CO2 on gross load across days, in levels.

    A check on the first-difference slope: it also reflects which units are
    committed on high-load days, not only which ramp within a day.
    """
    bins = {}
    for t, (g, e) in tot.items():
        bins.setdefault((t.month in WARM, t.hour), []).append((g, e))
    out = {}
    for key, pts in bins.items():
        x, y = np.array(pts).T
        out[key] = (np.polyfit(x, y, 1)[0] * 1000, 0.0, len(x))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--region", default="SERTP")
    ap.add_argument("--year", type=int, default=2025)
    ap.add_argument("--shift", nargs="*", default=["AL=1"],
                    help="STATE=hours added to reach the region's clock")
    ap.add_argument("--out", default=str(Path(__file__).with_name(
        "cems_results.csv")))
    a = ap.parse_args()
    shift = {k: int(v) for k, v in (x.split("=") for x in a.shift)}
    tot, n_units, n_rows = read_campd(a.campd, shift)
    hours = sorted(tot)
    print(f"{n_rows} unit-hours from {n_units} units; {len(hours)} hours, "
          f"{hours[0]} to {hours[-1]}")
    gross = np.array([tot[t][0] for t in hours])
    co2 = np.array([tot[t][1] for t in hours])
    print(f"mean gross load {gross.mean():.0f} MW, mean CO2 intensity "
          f"{co2.sum() / gross.sum() * 1000:.0f} kg/MWh gross")
    # marginal_table expects hour-ending keys and a UTC offset; feed it
    # hour-ending EST keys with offset 0.
    series = {t + timedelta(hours=1): (tot[t][0], None, tot[t][1])
              for t in hours}
    table = marginal_table(series, 0, 0)
    rate = hourly(table)
    price = np.array(load(a.cache, a.region, a.year, "energy_cost_enduse"))
    srmer = np.array(load(a.cache, a.region, a.year, "srmer_co2e"))
    rates = {"cems": rate, "cems_levels": hourly(level_table(tot)),
             "srmer_co2e": srmer}
    base = plants(a.year, 5.0)["E"]
    off = dispatch(replace(base, store=0.0), price, rates)
    on = dispatch(base, price, rates)
    e = off["model"].blocks["e"]
    print(f"extra electricity from storage: "
          f"{(on['x'][e].sum() / off['x'][e].sum() - 1) * 100:+.2f}%")
    for k in rates:
        ref = sum(off["ranges"][k]) / 2
        lo, hi = on["ranges"][k]
        print(f"{k}: storage changes CO2 by {(lo - ref) / ref * 100:+.2f}% "
              f"to {(hi - ref) / ref * 100:+.2f}%")
    start = datetime(2023, 1, 1)
    warm = np.array([(start + timedelta(hours=h)).month in WARM
                     for h in range(8760)])
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["season", "hour", "cems_kg_per_mwh", "se", "n",
                    "cambium_srmer_mean", "cambium_price_mean"])
        for (s, h), (b, se, n) in sorted(table.items()):
            m = warm == bool(s)
            idx = np.flatnonzero(m & (np.arange(8760) % 24 == h))
            w.writerow(["May-Sep" if s else "Oct-Apr", h, f"{b:.1f}",
                        f"{se:.1f}", n, f"{srmer[idx].mean():.1f}",
                        f"{price[idx].mean():.2f}"])
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
