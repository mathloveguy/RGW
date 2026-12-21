#!/usr/bin/env python3
"""Test Fermi 2 and Blue Water assumptions against disclosed annual energy and historical records."""

import argparse
from calendar import isleap
from collections import defaultdict
from datetime import date
from math import fsum
from pathlib import Path
from statistics import mean

from dte_delivery import read
from michigan_cems import METRIC, write


def blue(history, form, plan):
    print(
        "Blue Water. Year, named MWh, Form 1, net gap, all metric CO2, matched t/MWh, matched EPA heat rate"
    )
    annual = []
    for y in range(2023, 2027):
        data = history[y]
        paired = [r for r in data if r["blue_net_mwh"]]
        eia = fsum(float(r["blue_net_mwh"]) for r in paired)
        ferc = float(form[y]["blue_net_mwh"]) if y in form else None
        gap = ferc - eia if ferc else None
        tons = fsum(float(r["blue_co2_short_t"]) for r in data)
        matched = fsum(float(r["blue_co2_short_t"]) for r in paired)
        heat = fsum(float(r["blue_epa_mmbtu"]) for r in paired)
        print(
            y,
            eia,
            ferc,
            gap,
            round(tons * METRIC),
            round(matched * METRIC / eia, 6),
            round(heat / eia, 4),
        )
        if ferc:
            annual.append((ferc, tons))
        if y == 2024:
            print(
                "2024 with incomplete MWh, annual Form 1, percent difference",
                tons * METRIC / eia,
                tons * METRIC / ferc,
                100 * (ferc / eia - 1),
            )
            print(
                "Jan heat rate if whole residual attributed", float(data[0]["blue_epa_mmbtu"]) / gap
            )
            for r in read("dte_eqr.csv"):
                m = int(r["month"])
                value = float(r["combined_mwh"])
                print(
                    "EQR",
                    m,
                    value,
                    "minus annual gap or named",
                    round(value - (float(data[m - 1]["blue_net_mwh"] or gap)), 4),
                )
    rate = fsum(t for g, t in annual) / fsum(g for g, t in annual)
    delta = sum(int(r["p2_blue_water"]) - int(r["p1_blue_water"]) for r in plan.values())
    print(
        "3 years (short, metric) t/MWh",
        rate,
        rate * METRIC,
        "gap, generation scale TWh",
        delta,
        delta / rate / 1e6,
        delta / (rate * METRIC) / 1e6,
    )
    print(
        "Annual sign counts",
        sum(int(r["p2_blue_water"]) > int(r["p1_blue_water"]) for r in plan.values()),
        "up",
        sum(int(r["p2_blue_water"]) < int(r["p1_blue_water"]) for r in plan.values()),
        "down",
    )


def nuclear(history, form, plan):
    annual = {y: round(fsum(float(r["fermi_mwh"]) for r in ms)) for y, ms in history.items()}
    print("Fermi MWh through Sep26", annual)
    print(
        "2021-25 max difference vs Form 1",
        max(abs(float(r["fermi_mwh"]) - annual[y]) for y, r in form.items()),
    )
    old = [annual[y] for y in range(2014, 2026)]
    odd = {y: int(r["nuclear"]) for y, r in plan.items() if y % 2}
    for start in [2027, 2031]:
        pre = mean(v for y, v in odd.items() if start <= y < 2036)
        post = mean(v for y, v in odd.items() if y > 2036)
        print(start, pre, post, post - pre, (post - pre) / (177 * 8760))
    print(
        "2036 vs 2032 full-power hours",
        (int(plan[2036]["nuclear"]) - int(plan[2032]["nuclear"])) / 177,
    )
    end = date(2045, 3, 20)
    for y, r in sorted(plan.items()):
        if y < 2035:
            continue
        target = 80 if y < 2040 else 100
        margin = round(int(r["total_clean"]) - target * int(r["sales"]) / 100, 1)
        n = int(r["nuclear"])
        o = int(r["other"])
        need = max(0, n - margin)
        hours = (365 + int(isleap(y))) * 24
        upper = 0 if y < 2036 else 177 * hours
        # Allow the full final date and continuous nameplate output through it.
        days = max(0, min(hours // 24, (end - date(y, 1, 1)).days + 1))
        limit = min(n, 1394 * days * 24)
        cogen = 138 * hours
        yield dict(
            year=y,
            margin_mwh=margin,
            nuclear_plan_mwh=n,
            nuclear_needed_mwh=round(need, 1),
            shortfall_loss_177mw_mwh=round(max(0, upper - margin), 1),
            no_renewal_gap_mwh=round(max(0, need - limit), 1),
            no_renewal_only_cogen_on_line20_gap_mwh=round(
                max(0, n - limit + o - cogen - margin), 1
            ),
            historical_years_below_needed=sum(x < need for x in old),
            historical_min_gap_mwh=round(max(0, need - min(old)), 1),
        )


def report():
    history = defaultdict(list)
    for r in read("dte_history.csv"):
        history[int(r["year"])].append(r)
    form = {int(r["year"]): r for r in read("dte_form1.csv")}
    plan = {int(r["year"]): r for r in read("dte_filed.csv")}
    blue(history, form, plan)
    data = list(nuclear(history, form, plan))
    for r in data:
        print(*r.values())
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--save", type=Path)
    opt = ap.parse_args()
    results = report()
    if opt.save:
        opt.save.mkdir(exist_ok=True, parents=True)
        write(opt.save / "dte_nuclear.csv", results)
