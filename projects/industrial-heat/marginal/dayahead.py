"""Does the storage effect depend on a year of perfect foresight?

Plant E of cambium_test.py is rescheduled one day at a time, as a day-ahead
operator would: only that day's 24 hourly prices are known, and the store
starts and ends every day at the same fixed midnight level (empty, or half
full). The days then join into a schedule that is feasible for the full-year
model, so they can only cost more. Days are independent, so each annual
emissions range is the sum of daily ranges over dispatches within 1e-7 of
each day's minimum cost. Every LP is certified.

Run from the repository root:
    python3 projects/industrial-heat/marginal/dayahead.py --cache DIR
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cambium import REGIONS, load  # noqa: E402
from storage import dispatch, replace  # noqa: E402
from cambium_test import plants  # noqa: E402

METRICS = ("srmer_co2e", "lrmer_co2e")
LEVELS = {"empty": 0.0, "half": 0.5}  # midnight level, share of capacity


def daily(plant, price, rates, level):
    """Annual cost and emissions ranges with one LP per day."""
    cost, lo, hi = 0.0, dict.fromkeys(rates, 0.0), dict.fromkeys(rates, 0.0)
    for d in range(len(price) // 24):
        s = slice(24 * d, 24 * d + 24)
        out = dispatch(plant, price[s], {k: v[s] for k, v in rates.items()},
                       level=level)
        cost += out["cost"]
        for k, (a, b) in out["ranges"].items():
            lo[k] += a
            hi[k] += b
    return cost, lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--years", nargs="*", type=int, default=[2025, 2035])
    ap.add_argument("--regions", nargs="*", default=list(REGIONS))
    ap.add_argument("--out", default=str(Path(__file__).with_name(
        "dayahead_results.csv")))
    a = ap.parse_args()
    rows = []
    for region in a.regions:
        for year in a.years:
            price = np.array(load(a.cache, region, year, "energy_cost_enduse"))
            rates = {k: np.array(load(a.cache, region, year, k))
                     for k in METRICS}
            base = plants(year, 5.0)["E"]
            off = dispatch(replace(base, store=0.0), price, rates)
            year_on = dispatch(base, price, rates)
            row = dict(region=region, year=year, cost_off=off["cost"],
                       cost_year=year_on["cost"])
            ranges = {"year": year_on["ranges"]}
            for tag, level in LEVELS.items():
                cost, lo, hi = daily(base, price, rates, level * base.store)
                assert cost >= year_on["cost"] * (1 - 1e-9), "not a restriction"
                row[f"cost_{tag}"] = cost
                ranges[tag] = {k: (lo[k], hi[k]) for k in METRICS}
            for k in METRICS:
                ref = sum(off["ranges"][k]) / 2
                for tag, r in ranges.items():
                    lo, hi = r[k]
                    row[f"{tag} {k} lo%"] = (lo - ref) / ref * 100
                    row[f"{tag} {k} hi%"] = (hi - ref) / ref * 100
            rows.append(row)
            print(region, year,
                  " ".join(f"{k}: {v:+.2f}" for k, v in row.items()
                           if k.endswith("lo%")), flush=True)
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.9g}" if isinstance(v, float) else v)
                        for k, v in r.items()})
    print(f"wrote {len(rows)} rows to {a.out}")


if __name__ == "__main__":
    main()
