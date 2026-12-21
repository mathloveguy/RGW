#!/usr/bin/env python3
"""Carbon break-even quantities for omitted effects. No assumed transfer or avoided emissions."""

import csv
from math import fsum
from pathlib import Path

from michigan_cems import METRIC

ROOT = Path(__file__).resolve().parent
GWP = {20: 82.5, 100: 29.8}  # IPCC AR6 WG1 Table 7.15, fossil methane
N = 16  # 2030 through 2045


def table(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def main():
    monthly = table("bridger_units.csv")

    def units(which):
        selected = [
            r
            for r in monthly
            if int(r["unit"]) in which
            and 202406 <= 100 * int(r["year"]) + int(r["month"]) <= 202609
        ]
        assert len(selected) == 56
        rate = (
            METRIC
            * fsum(float(r["co2_short_t"]) for r in selected)
            / sum(int(r["eia_net_mwh"]) for r in selected)
        )
        volume = sum(int(r["eia_net_mwh"]) for r in selected if r["year"] == "2025")
        return rate, volume

    gas, _ = units((1, 2))
    coal, volume = units((3, 4))
    spread = coal - gas
    benchmark = volume / 3
    print("Coal, gas, spread t/MWh, one-third 2025 MWh", coal, gas, spread, benchmark)
    print(
        "Equal MWh, fossil CH4 kg/MWh to erase gap", {h: 1000 * spread / g for h, g in GWP.items()}
    )
    records = {r["plan"]: r for r in table("idaho_bridger.csv")}
    for policy in ("with", "without"):
        x, g = [records[policy + "_" + n] for n in ("exit", "ng")]
        gap = int(g["co2_metric_t"]) - int(x["co2_metric_t"])
        by_year = [int(g[f"co2_{y}"]) - int(x[f"co2_{y}"]) for y in range(2026, 2046)]
        assert abs(gap - sum(by_year)) <= 20
        print(policy, "annual t to erase after 2029", gap / N)
        for offset in (0, gas):
            mwh = gap / (coal - offset)
            print(
                "offset",
                round(offset, 5),
                "total GWh",
                round(mwh / 1000, 2),
                "annual GWh",
                round(mwh / N / 1000, 2),
                "share of 2025 benchmark",
                round(mwh / N / benchmark, 4),
                "equivalent full benchmark years",
                round(mwh / benchmark, 3),
            )
        print(
            "Fossil CH4 alone, net omitted tonnes/year",
            {h: round(gap / N / f, 1) for h, f in GWP.items()},
        )
        for fraction in (0, 0.1, 0.2, 1):
            remaining = gap - N * benchmark * fraction * spread
            print("Share", fraction, "remaining t", round(remaining))
    for high in ("", "300", "500"):
        base, alt = [records["without_" + name + high] for name in ("prb", "ng")]
        gap = int(base["co2_metric_t"]) - int(alt["co2_metric_t"])
        print(
            "NG vs PRB",
            high or "base",
            "net additional fossil CH4 tonnes/year for tie",
            {h: round(gap / N / f, 1) for h, f in GWP.items()},
        )


if __name__ == "__main__":
    main()
