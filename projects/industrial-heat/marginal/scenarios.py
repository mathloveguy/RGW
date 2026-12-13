"""Compare the heat-pump storage effect across Cambium 2023 scenarios.

Reads cambium_results.csv (Mid-case) and any scenario result files given,
and prints, for plant E, each region's SRMER and LRMER change from storage
in the Mid-case and the alternative scenario for the same solve year.

Run from the repository root:
    python3 projects/industrial-heat/marginal/scenarios.py high_re_cost.csv low_ng_prices.csv
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEYS = ("srmer_co2e", "lrmer_co2e")


def read(name):
    data = defaultdict(dict)
    with (HERE / name).open() as f:
        for r in csv.DictReader(f):
            if r["plant"] != "E":
                continue
            data[(r["region"], int(r["year"]))][int(r["storage"])] = r
    return data


def change(v, k):
    """% change from storage as (low, high) over cost-tied dispatches."""
    off, on = v[0], v[1]
    base = (float(off[k + "_lo"]) + float(off[k + "_hi"])) / 2
    return ((float(on[k + "_lo"]) - float(off[k + "_hi"])) / base * 100,
            (float(on[k + "_hi"]) - float(off[k + "_lo"])) / base * 100)


def cell(lo, hi):
    s = f"{(lo + hi) / 2:+.1f}%"
    return s if lo > 0 or hi < 0 else s + " (tie)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    mid = read("cambium_results.csv")
    for name in a.files:
        alt = read(name)
        scen = next(iter(next(iter(alt.values())).values()))["scenario"]
        years = sorted({y for _, y in alt})
        for year in years:
            print(f"\n{scen}, {year} (plant E; Mid-case first)\n")
            print("| Region | SRMER, Mid | SRMER, alt | LRMER, Mid | LRMER, alt "
                  "| Saved, Mid | Saved, alt | $0 hours, Mid / alt |")
            print("|---|---:|---:|---:|---:|---:|---:|---:|")
            ups = {k: [0, 0] for k in KEYS}
            for reg in dict.fromkeys(r for r, _ in alt):
                if (reg, year) not in alt or (reg, year) not in mid:
                    continue
                m, x = mid[(reg, year)], alt[(reg, year)]
                cells = []
                for k in KEYS:
                    for i, v in enumerate((m, x)):
                        lo, hi = change(v, k)
                        ups[k][i] += lo > 0
                        cells.append(cell(lo, hi))
                for v in (m, x):
                    cells.append(f"{(1 - float(v[1]['cost']) / float(v[0]['cost'])) * 100:.1f}%")
                cells.append(f"{m[0]['zero_price_hours']} / {x[0]['zero_price_hours']}")
                order = [cells[0], cells[1], cells[2], cells[3]] + cells[4:]
                print(f"| {reg} | " + " | ".join(order) + " |")
            print("\nRegions up, Mid / alt: "
                  + ", ".join(f"{k.split('_')[0].upper()} {u[0]} / {u[1]}"
                              for k, u in ups.items()))


if __name__ == "__main__":
    main()
