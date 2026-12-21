#!/usr/bin/env python3
"""Reconcile EIA-923 plant-month gaps with 2024 EIA annual emissions groups.

Inputs: f923_2024.zip and Emissions2024.xlsx. See tva_observed.FILES for the
latter and https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2024.zip
for the former. No imputation or attribution to individual plants.
"""

import argparse
import csv
import sys
from collections import defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path

from tva_observed import FILES, rows

GEN = ["C" + c for c in "BCDEFGHIJKLM"]
HASH923 = "272055f2d748f6486fc3076abd5a40ec736dbff45458bdb4c895761278c50f2b"


def verified(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Review new vintage: {path.name}")
    return path


def summed(data, col):
    return fsum(float(r[col]) for r in data if r[col] != ".")


def reconcile(file923, emissions):
    plants = defaultdict(list)
    for r in rows(verified(file923, HASH923), set(GEN + "A D G L N O R CQ CR".split())):
        if r.get("A", "").isdigit():
            plants[r["A"]].append(r)
    increments = plants.pop("99999")
    assert all(r["D"] == "State-Fuel Level Increment" for r in increments)
    co2 = [
        r
        for r in rows(verified(emissions, FILES["Emissions2024.xlsx"][1]), set("ABCEFGIKLQ"))
        if r.get("A", "").isdigit()
    ]
    groups = defaultdict(dict)
    for pid, series in plants.items():
        if summed(series, "CR") < 2_000_000:
            continue
        gaps = [m for m, col in enumerate(GEN, 1) if all(r[col] == "." for r in series)]
        if len(gaps) == 1:
            assert all(r["R"] == "M" for r in series)
            groups[series[0]["G"]][pid] = gaps[0]

    for state, gaps in sorted(groups.items()):
        named = [r for pid in gaps for r in plants[pid]]
        assert not any(r["A"] in gaps for r in co2)
        # Match the union of state / sector / prime mover / reported fuel keys
        # exactly once. Acadia and Ouachita share both Louisiana keys.
        keys = {tuple(r[c] for c in "GLNO") for r in named}
        inc = [r for r in increments if tuple(r[c] for c in "GLNO") in keys]
        est = [r for r in co2 if r["A"] == "99999" and tuple(r[c] for c in "CEFG") in keys]
        assert inc and est and all(r["B"] == "Estimate for Missing Data" for r in est)
        assert all(summed(inc, k) == 0 for i, k in enumerate(GEN, 1) if i not in gaps.values())
        assert not any(
            pid not in gaps
            and tuple(r[c] for c in "GLNO") in keys
            and any(r[k] == "." for k in GEN)
            for pid, rs in plants.items()
            for r in rs
        )
        delta = summed(est, "I") / 1000 - summed(named + inc, "CR")
        fuel_delta = summed(est, "K") - summed(named + inc, "CQ")
        assert abs(delta) < 0.05
        assert summed(est, "K") == summed(est, "L") and fuel_delta == 0
        yield dict(
            state=state,
            plant_missing_month="|".join(f"{p}:{m:02}" for p, m in sorted(gaps.items())),
            sector_mover_fuel="|".join("-".join(k[1:]) for k in sorted(keys)),
            named_mwh=round(summed(named, "CR"), 3),
            increment_mwh=round(summed(inc, "CR"), 3),
            emissions_99999_mwh=round(summed(est, "I") / 1000, 3),
            difference_mwh=round(delta, 3),
            named_electric_mmbtu=round(summed(named, "CQ")),
            increment_electric_mmbtu=round(summed(inc, "CQ")),
            emissions_99999_total_mmbtu=round(summed(est, "K")),
            difference_mmbtu=round(fuel_delta),
            emissions_99999_co2_metric_t=round(summed(est, "Q")),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file923", type=Path)
    parser.add_argument("emissions", type=Path)
    args = parser.parse_args()
    data = list(reconcile(args.file923, args.emissions))
    writer = csv.DictWriter(sys.stdout, data[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
