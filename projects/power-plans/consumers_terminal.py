#!/usr/bin/env python3
"""Compare public U-22127 exhibits A-49 and A-50 from the two PDF filings."""

import argparse
from consumers import digest, readpages
import csv
from functools import lru_cache
from pathlib import Path
import re

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("folder", type=Path)
ap.add_argument("--save", type=Path)
opt = ap.parse_args()


@lru_cache(None)
def filing(n):
    return readpages(digest(opt.folder, n), 1, 130 if n == 13 else 5)


def table(n, p, years):
    rows = {}
    for r in filing(n)[p - 1].splitlines():
        m = re.match(r"\s*\((\d+)\.\)", r)
        if m and not (
            n == 156 and p == 3 and int(m[1]) == 36
        ):  # Unused total includes a printed #### cell.
            nums = r.split()[-years:]
            rows[int(m[1])] = [0 if x == "-" else float(x.replace(",", "")) for x in nums]
    return rows


# Read only the public A-49 and A-50 exhibits. A-49 line 14 + 28 is owned generation.
def join(first, last):
    return {k: first[k] + last[k] for k in first.keys() & last.keys()}


def a50(first):
    return join(table(13, first, 17), table(13, first + 1, 7))


output = []
for scenario, c, no, pm, a in [
    ("MSO", table(156, 4, 24), table(156, 3, 24), table(156, 5, 24), 126),
    ("BAU", join(table(13, 67, 13), table(13, 68, 11)), table(13, 66, 24), table(13, 69, 24), 78),
]:
    co2 = a50(a)
    pm50 = a50(a + 2)
    n = len(co2)
    diffs = {k: round(arr[-1] - arr[-2], 2) for k, arr in co2.items()}
    print(
        scenario,
        "A-50 owned PCA",
        co2[1][-2:],
        "delta",
        diffs[1],
        "other runs",
        n - 1,
        "largest other delta",
        max((d, k) for k, d in diffs.items() if k != 1),
    )
    for k in (14, 15, 16, 24, 25, 26, 27, 28, 34):
        print("line", k, c[k][-2:], "delta", round(c[k][-1] - c[k][-2], 2))
    print(
        "CO2 contribution lines 15,16 / line 25",
        [
            round(sum(c[k][-1] - c[k][-2] for k in group) / diffs[1], 5)
            for group in [[15, 16], [25]]
        ],
    )
    errors = []
    for i, yr in enumerate(range(2027, 2051)):
        owned_delta = round(c[14][i] + c[28][i] - co2[1][i], 2)
        errors.append(abs(owned_delta))
        output.append(
            dict(
                case=scenario,
                year=yr,
                co2_A50_owned=co2[1][i],
                co2_A49_existing_14=c[14][i],
                co2_A49_new_28=c[28][i],
                co2_A49_minus_A50_owned=owned_delta,
                co2_A49_PPA_34=c[34][i],
                **{f"co2_A49_line_{k}": c[k][i] for k in range(15, 28)},
                pm_A49_existing_14=pm[14][i],
                pm_A49_new_28=pm[28][i],
                pm_A50_owned=pm50[1][i],
                pm_A49_minus_A50_owned=round(pm[14][i] + pm[28][i] - pm50[1][i], 2),
            )
        )
    print("max annual |A49-A50| for owned CO2", max(errors))
    print(
        "PM A49 existing+new vs A50 in 2049,2050",
        [(pm[14][j] + pm[28][j], pm50[1][j]) for j in [-2, -1]],
    )
    for k in [15, 16] if scenario == "MSO" else [25]:
        print(
            "A-49 2050 line",
            k,
            "NOx observed and predicted using A-6",
            no[k][-1],
            round(c[k][-1] * 0.04 / 119, 2),
            "equivalent 233 MW years",
            round(c[k][-1] / (233 * 8760 * 9.717 * 119 / 2000), 2),
        )
    if scenario == "MSO":
        print("CCS 2049–50 NOx", no[24][-2:])
        print("net change DEK+THET", sum(c[k][-1] - c[k][-2] for k in [26, 27]))
        print(
            "equivalent full-load CO2, 233 MW and 699 MW CT in U.S. tons",
            [round(8760 * mw * 9.717 * 119 / 2000) for mw in (233, 699)],
        )
        print("equivalent single 1450 MW CC full-load CO2", round(8760 * 1450 * 6.196 * 119 / 2000))
        print(
            "CCS line 24 2049 inferred NOx at 119 lb/MMBtu carbon factor and 6 lb/MMBtu",
            [round(c[24][-2] * 0.04 / intensity, 2) for intensity in (119, 6)],
        )
        print(
            "S1 NOx/CO2 ratio change CCS line vs line 15",
            round((no[24][-2] / c[24][-2]) / (no[15][-1] / c[15][-1]), 2),
        )
if opt.save:
    with (opt.save / "consumers_terminal.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(output[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(output)


# Exhibit A-6 operating assumptions, 2025 nominal variable costs.
# $9/MMBtu is a round example near the end of the plotted BAU range, not a transcription.
for tech, heat, base, escalation, factor in (
    ("generic CT", 9.717, 7.47, 0.025, 119),
    ("2x1 CC", 6.196, 2.28, 0.0179, 119),
    ("2x1 CC+CCS", 7.22, 5.02, 0.014, 6),
):
    variable = base * (1 + escalation) ** 25
    print(
        tech,
        "2050 VOM",
        round(variable, 2),
        "fuel plus VOM at $9",
        round(variable + 9 * heat, 2),
        "tons/MWh",
        round(heat * factor / 2000, 4),
    )

# Compare printed cells of the original (BAU) with the supplemental (MSO) exhibit.
pm1 = table(156, 5, 24)
pm2 = table(13, 69, 24)
print(
    "2050 new PM line-by-line agreement between A-49 versions",
    sum(pm1[k][-1] == pm2[k][-1] for k in range(15, 28)),
    "of 13",
)
