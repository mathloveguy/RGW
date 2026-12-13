"""Does the sign of the storage effect survive storage size, losses and a
carbon price? Heat pump only (plant E of cambium_test.py), Cambium 2023.

For each region and year it reports the change in SRMER and LRMER CO2e from
adding storage under several storage variants, and the lowest carbon price
on that metric at which cost-plus-carbon dispatch no longer raises it.
The carbon price is bracketed by bisection to $1/t; each LP is certified.

Run from the repository root:
    python3 projects/industrial-heat/marginal/sensitivity.py --cache DIR
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_cambium import REGIONS, load  # noqa: E402
from storage import Model, check, dispatch, replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from temperature import cop, local_2012  # noqa: E402

METRICS = ("srmer_co2e", "lrmer_co2e")


def variants(base, cops=None):
    out = {
        "base 12 h": base,
        "4 h": replace(base, store=4.0),
        "24 h": replace(base, store=24.0),
        "lossless": replace(base, eta_c=1.0, eta_d=1.0, retention=1.0),
        "0.5%/h loss": replace(base, retention=0.995),
        "+$20/MWh adder": replace(base, adder=20.0),
    }
    if cops is not None:  # air-source COP; 2 MW_th of heat at the median
        out["air COP"] = replace(base, cop=cops,
                                 import_cap=2.0 / float(np.median(cops)))
    return out


def mid(r):
    return (r[0] + r[1]) / 2


def emissions_at(plant, price, rate, lam):
    """Emissions of the dispatch minimizing cost + lam * emissions ($/kg)."""
    m = Model(plant, len(price))
    ev = m.emission_vector(rate)
    x, cert = m.solve(m.cost_vector(price) + lam * ev)
    check(cert, abs(cert["primal"]))
    return float(ev @ x)


def breakeven(plant, price, rate, target, hi=2000.0):
    """Lowest $/t (to $1) at which emissions <= target; None if above hi."""
    if emissions_at(plant, price, rate, 0.0) <= target:
        return 0.0
    if emissions_at(plant, price, rate, hi / 1000) > target:
        return None
    lo = 0.0
    while hi - lo > 1.0:
        m = (lo + hi) / 2
        if emissions_at(plant, price, rate, m / 1000) <= target:
            hi = m
        else:
            lo = m
    return hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--temps", help="cache of temperature.py; adds air COP")
    ap.add_argument("--years", nargs="*", type=int, default=[2025, 2035])
    ap.add_argument("--out", default=str(Path(__file__).with_name(
        "sensitivity_results.csv")))
    a = ap.parse_args()
    out = []
    for region in REGIONS:
        for year in a.years:
            price = np.array(load(a.cache, region, year, "energy_cost_enduse"))
            rates = {k: np.array(load(a.cache, region, year, k))
                     for k in METRICS}
            base = plants(year, 5.0)["E"]
            cops = cop(local_2012(a.temps, region)) if a.temps else None
            row = dict(region=region, year=year)
            refs = {}
            for name, p in variants(base, cops).items():
                key = "air" if name == "air COP" else "const"
                if key not in refs:  # the matching no-storage reference
                    refs[key] = dispatch(replace(p, store=0.0), price, rates)
                off = refs[key]
                on = dispatch(p, price, rates)
                for k in METRICS:
                    ref = mid(off["ranges"][k])
                    lo, hi = on["ranges"][k]
                    row[f"{name} {k} lo%"] = (lo - ref) / ref * 100
                    row[f"{name} {k} hi%"] = (hi - ref) / ref * 100
            for k in METRICS:
                row[f"breakeven {k} $/t"] = breakeven(
                    base, price, rates[k], mid(refs["const"]["ranges"][k]))
            out.append(row)
            print(region, year, {k: v for k, v in row.items()
                                 if "breakeven" in k}, flush=True)
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        for r in out:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v)
                        for k, v in r.items()})
    print(f"wrote {len(out)} rows to {a.out}")


if __name__ == "__main__":
    main()
