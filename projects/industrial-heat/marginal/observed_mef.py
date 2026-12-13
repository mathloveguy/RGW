"""Observed 2024 marginal fossil CO2 by hour of day, applied to Cambium dispatch.

Cambium's SRMER is a model output. This script estimates a marginal factor
from observed hourly generation instead, then asks whether the cost-only
schedules of plant E (cambium_test.py) still raise CO2 when scored with it.

1. EIA-930 hourly net generation by fuel (adjusted values) for each balancing
   authority (BA) in 2024. Fossil CO2 is estimated as coal, gas and petroleum
   generation times EIA's 2023 U.S. average factors of 2.31, 0.96 and 2.46 lb
   CO2/kWh (EIA FAQ 74). Gas units are not distinguished by efficiency.
2. Following Siler-Evans, Azevedo and Morgan (2012, ES&T 46:4742), the marginal
   factor of each bin is the OLS slope of the hourly change in estimated CO2
   on the hourly change in fossil generation ("fossil"). That slope always
   assigns the margin to some fossil fuel. A second slope uses the change in
   the BA's adjusted demand instead ("demand"), so hours in which fossil output
   does not follow load get a lower factor. Bins are 24 local-standard hours
   times two seasons (May-September, October-April).
3. Each Cambium hour gets the factor of its bin, from its hour of day and
   calendar month (365-day year). Plant E is dispatched on Cambium 2025
   prices as before. The emissions ranges over cost-tied dispatches are then
   scored with both observed factors and, for comparison, with Cambium SRMER.
   The extra electricity that storage losses use is reported alongside: under
   a flat factor, the change in CO2 would equal it.

This is combustion CO2 only, for in-BA fossil generation. Imports, curtailed
renewables, heat-rate differences and upstream methane are not represented.

Run from the repository root:
    python3 projects/industrial-heat/marginal/observed_mef.py --cache DIR \
        --eia EIA930_BALANCE_2024_Jan_Jun.csv EIA930_BALANCE_2024_Jul_Dec.csv
"""
import argparse
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cambium import load  # noqa: E402
from storage import dispatch, replace  # noqa: E402
from cambium_test import plants  # noqa: E402

LB = 0.45359237  # t per (lb/kWh x MWh), i.e. lb/kWh -> t/MWh
FACTOR = {"Coal": 2.31 * LB, "Natural Gas": 0.96 * LB,
          "All Petroleum Products": 2.46 * LB}
# BA -> UTC offset of local standard time.
BAS = {"MISO": -6, "PJM": -5, "SOCO": -6, "TVA": -6, "DUK": -5, "NYIS": -5,
       "ISNE": -5, "FPL": -5, "ERCO": -6, "SWPP": -6, "CISO": -8}
# Cambium region -> BA used for its observed factor.
REGION_BA = {"FRCC": "FPL", "ISONE": "ISNE", "MISO Central": "MISO",
             "MISO North": "MISO", "MISO South": "MISO", "NYISO": "NYIS",
             "PJM East": "PJM", "PJM West": "PJM", "SERTP": "SOCO",
             "ERCOT": "ERCO", "CAISO": "CISO", "SPP North": "SWPP",
             "SPP South": "SWPP"}
WARM = range(5, 10)


def num(v):
    v = v.replace(",", "").strip()
    return float(v) if v else None


def read_eia(paths):
    """BA -> {UTC datetime: (fossil MW, demand MW, CO2 t/h)}.

    A fuel left blank in at least 95% of a BA's hours is taken as zero there.
    Otherwise an hour with any blank fossil fuel is dropped.
    """
    raw = {ba: {} for ba in BAS}
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                ba = r["Balancing Authority"]
                if ba not in raw:
                    continue
                t = datetime.strptime(r["UTC Time at End of Hour"],
                                      "%m/%d/%Y %I:%M:%S %p")
                raw[ba][t] = {k: num(r[f"Net Generation (MW) from {k} (Adjusted)"])
                              for k in FACTOR}
                raw[ba][t]["demand"] = num(r["Demand (MW) (Adjusted)"])
    out = {}
    for ba, hours in raw.items():
        absent = {k for k in FACTOR
                  if sum(g[k] is None for g in hours.values()) >= 0.95 * len(hours)}
        out[ba] = {}
        for t, g in hours.items():
            g = {k: 0.0 if k in absent else v for k, v in g.items()}
            if any(v is None for v in g.values()):
                continue
            out[ba][t] = (sum(g[k] for k in FACTOR), g["demand"],
                          sum(FACTOR[k] * g[k] for k in FACTOR))
        if absent:
            print(f"{ba}: taken as zero: {', '.join(sorted(absent))}")
    return out


def marginal_table(series, offset, col):
    """(season, hour) -> (kg/MWh slope, standard error, n).

    col 0 regresses on fossil generation, col 1 on demand.
    """
    bins = {}
    for t, now in series.items():
        prev = series.get(t - timedelta(hours=1))
        if prev is None:
            continue
        # The hour ending at t starts at t-1h; label it by its start.
        local = t - timedelta(hours=1) + timedelta(hours=offset)
        key = (local.month in WARM, local.hour)
        bins.setdefault(key, []).append((now[col] - prev[col],
                                         now[2] - prev[2]))
    table = {}
    for key, pts in bins.items():
        x, y = np.array(pts).T
        X = np.c_[np.ones_like(x), x]
        beta, res, *_ = np.linalg.lstsq(X, y, rcond=None)
        dof = len(x) - 2
        s2 = float(res[0]) / dof if res.size else 0.0
        se = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
        table[key] = (beta[1] * 1000, se * 1000, len(x))
    return table


def hourly(table):
    """Map a bin table onto the 8,760 Cambium hours (365-day calendar)."""
    start = datetime(2023, 1, 1)  # any non-leap year
    return np.array([table[((start + timedelta(hours=h)).month in WARM,
                            h % 24)][0] for h in range(8760)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--eia", nargs=2, required=True)
    ap.add_argument("--year", type=int, default=2025)
    ap.add_argument("--table", default=str(Path(__file__).with_name(
        "observed_mef.csv")))
    ap.add_argument("--out", default=str(Path(__file__).with_name(
        "observed_results.csv")))
    a = ap.parse_args()
    data = read_eia(a.eia)
    tables = {}
    with open(a.table, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["ba", "regressor", "season", "hour", "kg_per_mwh", "se",
                    "n"])
        for ba, off in BAS.items():
            for col, name in enumerate(("fossil", "demand")):
                tables[ba, name] = t = marginal_table(data[ba], off, col)
                for (warm, h), (b, se, n) in sorted(t.items()):
                    w.writerow([ba, name, "May-Sep" if warm else "Oct-Apr", h,
                                f"{b:.1f}", f"{se:.1f}", n])
                night = np.mean([t[(s, h)][0] for s in (0, 1)
                                 for h in range(0, 6)])
                eve = np.mean([t[(s, h)][0] for s in (0, 1)
                               for h in range(16, 22)])
                print(f"{ba} {name}: {len(data[ba])} hours; mean factor "
                      f"00-06 {night:.0f}, 16-22 {eve:.0f} kg/MWh", flush=True)
    rows = []
    for region, ba in REGION_BA.items():
        price = np.array(load(a.cache, region, a.year, "energy_cost_enduse"))
        rates = {k: hourly(tables[ba, k]) for k in ("fossil", "demand")}
        rates["srmer_co2e"] = np.array(load(a.cache, region, a.year,
                                            "srmer_co2e"))
        base = plants(a.year, 5.0)["E"]
        off = dispatch(replace(base, store=0.0), price, rates)
        on = dispatch(base, price, rates)
        e = off["model"].blocks["e"]
        row = dict(region=region, ba=ba, year=a.year,
                   extra_electricity_pct=(on["x"][e].sum() / off["x"][e].sum()
                                          - 1) * 100)
        for k in rates:
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            row[f"{k} lo%"] = (lo - ref) / ref * 100
            row[f"{k} hi%"] = (hi - ref) / ref * 100
        rows.append(row)
        print(region, ba, " ".join(f"{k}: {v:+.2f}" for k, v in row.items()
                                   if k.endswith("%") or k.endswith("pct")),
              flush=True)
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v)
                        for k, v in r.items()})
    print(f"wrote {len(rows)} rows to {a.out}")


if __name__ == "__main__":
    main()
