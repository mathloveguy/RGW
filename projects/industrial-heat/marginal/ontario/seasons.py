"""Repeat both Ontario storage results for June 2025 - November 2026. See SEASONS.md.

    python3 -B seasons.py > seasons.csv                   # solve from seasons_hourly.csv
    python3 -B seasons.py --extract DIR > seasons_hourly.csv   # rebuild the input

DIR holds the two source files named in SOURCES. The second command also needs
openpyxl. The operating model, rolling schedule and monthly peak LP are imported
from settlement.py and demand.py. Only the treatment of nonpositive settled
prices is new (function hindsight).
"""

import csv
import hashlib
import sys
from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.optimize import Bounds, LinearConstraint, milp

from demand import BASE, GA_PLAN, peak_plan, verified_best
from settlement import PLANT, SHA as OLD_SHA, Model, audit, block, hourly, require, schedule

HERE = Path(__file__).resolve().parent
INPUT_SHA = "851f1f6e29ce765d0046f31b3b42be726b20bda9acdbb6f03e22d86632a0b196"
SOURCES = {
    # Day-ahead price through 30 Sep 2026. A copy of IESO data in a public
    # repository, pinned to a commit. IESO itself keeps about 90 days.
    "ieso_hourly_2025-05-03_2026-09-30.xlsx": (
        "https://raw.githubusercontent.com/Alirezad126/battery-day-ahead-scheduling/"
        "17746d8516d0b74e70b8680f40aa72789ea0b426/data/ieso_hourly_2025-05-03_2026-09-30.xlsx",
        "422c08abd37d8e049c51fd8e33aca04ad38f0777662a7866d115a0ea32c68968"),
    # LFDA for the whole period. This file changes daily; the digest is the
    # version read on 24 December 2026.
    "PUB_HourlyLFDALTD_2026.csv": (
        "https://reports-public.ieso.ca/public/HourlyLFDALTD/PUB_HourlyLFDALTD_2026.csv",
        "48677311e98962f14f79fd1a61771c1f922310c506993c4c4c3185174e26af48"),
}
FIRST, LAST = date(2025, 5, 3), date(2026, 11, 30)
MISSING = {"2025-05-22"}  # no day-ahead price and blank LFDA (also 1 and 2 May)

# IESO Class B Global Adjustment, CAD/MWh: (first estimate, actual).
GA = {
    "2025-06": (89.04, 59.72), "2025-07": (115.93, 14.38), "2025-08": (3.00, 30.10),
    "2025-09": (3.00, 61.85), "2025-10": (74.82, 48.85), "2025-11": (39.61, 18.16),
    "2025-12": (22.26, -2.92), "2026-01": (14.38, -40.62), "2026-02": (-2.92, -32.81),
    "2026-03": (-40.62, 72.70), "2026-04": (0.06, 99.10), "2026-05": (72.70, 99.51),
    "2026-06": (99.10, 84.13), "2026-07": (91.57, 39.83), "2026-08": (25.95, 44.35),
    "2026-09": (64.78, 64.77), "2026-10": (61.09, 64.55), "2026-11": (74.05, 55.08),
}
# Hydro Ottawa GS 50-1,499 kW distribution volumetric rate, CAD/kW-month.
OLD_RATE, NEW_RATE = 6.5553, 7.6543
CAPS = (450, 500, 600, 700, 800)


def rate_for(month):
    """Rate charged at the time: the 2026 tariff was implemented on 1 June 2026."""
    return OLD_RATE if month < "2026-06" else NEW_RATE


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cents(x):
    scaled = Decimal(str(x)) * 100
    require(scaled == int(scaled), "sub-cent rate")
    return int(scaled)


def extract(root):
    import openpyxl

    for name, (_, sha) in SOURCES.items():
        if digest(root / name) != sha:
            print("digest differs from the pinned version:", name, file=sys.stderr)
    book, lfda_file = [root / name for name in SOURCES]
    da = {}
    for day, he, price, *_ in list(openpyxl.load_workbook(book, data_only=True)
                                   .worksheets[0].iter_rows(values_only=True))[1:]:
        if price is not None:
            da[day.date().isoformat(), int(he)] = cents(price)
    # October and November 2026 come from the already pinned IESO extract.
    old = HERE / "hourly.csv"
    require(digest(old) == OLD_SHA, "old extract")
    with old.open(encoding="utf-8") as f:
        for r in csv.DictReader(line for line in f if not line.startswith("#")):
            require((r["date"], int(r["he"])) not in da, "overlap")
            da[r["date"], int(r["he"])] = int(r["da_cents"])
    lfda = {}
    with lfda_file.open(encoding="utf-8-sig", newline="") as f:
        for r in list(csv.reader(f))[1:]:
            if r and r[3] != "":
                lfda[r[0], int(r[1])] = (cents(r[3]), r[2])
    print("# Copyright © 2004-2026 Independent Electricity System Operator, all rights reserved.")
    print("# This information is subject to the Terms of Use set out in the IESO’s website (www.ieso.ca)")
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["date", "he", "da_cents", "lfda_cents", "status"])
    for n in range((LAST - FIRST).days + 1):
        day = (FIRST + timedelta(days=n)).isoformat()
        for he in range(1, 25):
            k = day, he
            if day in MISSING:
                require(k not in da and k not in lfda, "unexpected data")
                continue
            w.writerow([*k, da[k], *lfda[k]])


def load():
    path = HERE / "seasons_hourly.csv"
    require(digest(path) == INPUT_SHA, "input hash")
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    out = defaultdict(list)
    for r in rows:
        out[r["date"][:7]].append(r)
    months = {}
    for m in GA:
        rs = out[m]
        first = date.fromisoformat(m + "-01")
        days = ((first.replace(day=28) + timedelta(days=4)).replace(day=1) - first).days
        keys = [((first + timedelta(days=d)).isoformat(), h) for d in range(days) for h in range(1, 25)]
        require([(r["date"], int(r["he"])) for r in rs] == keys, f"hours in {m}")
        da = np.array([int(r["da_cents"]) for r in rs]) / 100
        oemp = np.array([int(r["da_cents"]) + int(r["lfda_cents"]) for r in rs]) / 100
        months[m] = da, oemp, sum(r["status"] != "Final" for r in rs)
    return months


def hindsight(price, rate):
    """Perfect-foresight plan, with one binary per nonpositive hour.

    settlement.block and demand.peak_plan reject simultaneous charge and
    discharge. With a nonpositive price that overlap can pay (it destroys heat),
    so those hours need an explicit either/or.
    """
    bad = np.flatnonzero(price <= 0)
    if not len(bad):
        return verified_best(price, rate) if rate else block(price)
    n, k = len(price), len(bad)
    m = Model(PLANT, n)
    # x = e, g, c, d, s, peak, u
    cost = np.r_[m.cost_vector(price), 1000 * rate, np.zeros(k)]
    eq = sp.hstack([m.A, sp.csr_matrix((2 * n, 1 + k))])
    peak = sp.hstack([sp.eye(n, 5 * n), -np.ones((n, 1)), sp.csr_matrix((n, k))])
    pick = sp.csr_matrix((np.ones(k), (range(k), bad)), shape=(k, n))
    zero = sp.csr_matrix((k, n))
    col = sp.csr_matrix((k, 1))
    charge = sp.hstack([zero, zero, pick, zero, zero, col, -sp.eye(k)])
    release = sp.hstack([zero, zero, zero, pick, zero, col, sp.eye(k)])
    res = milp(cost, integrality=np.r_[np.zeros(5 * n + 1), np.ones(k)],
               bounds=Bounds(np.r_[m.lb, BASE, np.zeros(k)], np.r_[m.ub, PLANT.import_cap, np.ones(k)]),
               constraints=[LinearConstraint(eq, m.b, m.b), LinearConstraint(peak, -np.inf, 0),
                            LinearConstraint(charge, -np.inf, 0), LinearConstraint(release, -np.inf, 1)],
               options={"mip_rel_gap": 1e-9})
    require(res.success and abs(res.fun - res.mip_dual_bound) < 1e-3, "hindsight MILP")
    x = np.maximum(res.x[:5 * n], 0).reshape(5, n)
    audit(x)
    return x


def planned(price, rule, plant=PLANT):
    # A zero day-ahead price leaves ties in the plan. One cent breaks them. The
    # same floor applies when a negative GA estimate makes the signal negative.
    return schedule(np.maximum(price, 0.01), rule, plant)


def spread(da):
    """Mean daily gap between the 8 dearest and 8 cheapest hours, and its share of the mean."""
    s = np.sort(da.reshape(-1, 24), axis=1)
    gap = (s[:, -8:].mean(axis=1) - s[:, :8].mean(axis=1)).mean()
    return gap, gap / da.mean()


def reproduce():
    da, oemp = [v[:1320] for v in hourly()[:2]]
    best = oemp @ (BASE - block(oemp)[0])
    roll, reset = [oemp @ (BASE - schedule(da, r)[0]) for r in ("roll", "reset")]
    print(f"published 55 days: direct {BASE * oemp.sum():.2f} rolling {roll:.2f} "
          f"({100 * roll / best:.4f}%) nightly {100 * reset / best:.4f}%", file=sys.stderr)
    require(abs(roll - 5838.514882) < 1e-5 and abs(100 * reset / best - 92.873487) < 1e-5,
            "published result")


FIELDS = ["month", "hours", "prelim_hours", "mean_da", "spread", "spread_share", "base_cad",
          "roll_saved", "roll_pct_base", "best_saved", "roll_share", "nightly_share",
          "breakeven_ratio", "ga_actual", "cad_per_kw", "energy_only_net", *[f"cap{c}_net" for c in CAPS],
          "best_cap", "carried_cap_kw", "carried_net", "carried_share", "est_cap_kw", "est_net",
          "hindsight_kw", "hindsight_net"]


def solve(month, da, oemp, prelim, rate, carried, est):
    row = dict(month=month, hours=len(da), prelim_hours=prelim, mean_da=da.mean())
    row["spread"], row["spread_share"] = spread(da)
    # (a) Energy price only, as in README.md.
    base = BASE * oemp.sum()
    best = hindsight(oemp, 0)[0] if min(oemp) <= 0 else block(oemp)[0]
    roll, nightly = planned(da, "roll")[0], planned(da, "reset")[0]
    saved = {k: oemp @ (BASE - e) for k, e in dict(best=best, roll=roll, nightly=nightly).items()}
    delta = roll - BASE
    row |= dict(base_cad=base, roll_saved=saved["roll"], roll_pct_base=100 * saved["roll"] / base,
                best_saved=saved["best"], roll_share=100 * saved["roll"] / saved["best"],
                nightly_share=100 * saved["nightly"] / saved["best"],
                breakeven_ratio=np.maximum(delta, 0).sum() / np.maximum(-delta, 0).sum())
    # (b) Add the monthly peak charge and actual Class B GA, as in DEMAND.md.
    actual, signal = oemp + GA[month][1], da + GA_PLAN

    def net(e):
        return -(actual @ (e - BASE) + 1000 * rate * (max(e) - BASE))

    top = hindsight(actual, rate)[0]
    row |= dict(ga_actual=GA[month][1], cad_per_kw=rate, energy_only_net=net(roll),
                hindsight_kw=1000 * max(top), hindsight_net=net(top))
    for c in CAPS:
        row[f"cap{c}_net"] = net(planned(signal, "roll", replace(PLANT, import_cap=c / 1000))[0])
    row["best_cap"] = max(CAPS, key=lambda c: row[f"cap{c}_net"])
    if carried:
        value = net(planned(signal, "roll", replace(PLANT, import_cap=carried))[0])
        row |= dict(carried_cap_kw=1000 * carried, carried_net=value,
                    carried_share=100 * value / row["hindsight_net"])
    if est:  # same rule, but both plans value losses at IESO's first GA estimate
        cap, adder = est
        value = net(planned(da + adder, "roll", replace(PLANT, import_cap=cap))[0])
        row |= dict(est_cap_kw=1000 * cap, est_net=value)
    require(max(v for k, v in row.items() if k.endswith("_net")) <= row["hindsight_net"] + 1e-3
            and saved["roll"] <= saved["best"] + 1e-3, "hindsight is not an upper bound")
    return row


def total(rows, name):
    out = dict(month=name)
    for k in ("hours", "prelim_hours", "base_cad", "roll_saved", "best_saved", "energy_only_net",
              *[f"cap{c}_net" for c in CAPS], "hindsight_net"):
        out[k] = sum(r[k] for r in rows)
    out["roll_pct_base"] = 100 * out["roll_saved"] / out["base_cad"]
    out["roll_share"] = 100 * out["roll_saved"] / out["best_saved"]
    out["nightly_share"] = sum(r["nightly_share"] * r["best_saved"] for r in rows) / out["best_saved"]
    out["mean_da"] = sum(r["mean_da"] * r["hours"] for r in rows) / out["hours"]
    out["best_cap"] = max(CAPS, key=lambda c: out[f"cap{c}_net"])
    done = [r for r in rows if "carried_net" in r]
    out["carried_net"] = sum(r["carried_net"] for r in done)
    out["carried_share"] = 100 * out["carried_net"] / sum(r["hindsight_net"] for r in done)
    out["est_net"] = sum(r["est_net"] for r in done)
    return out


def run():
    reproduce()
    months = load()
    w = csv.DictWriter(sys.stdout, FIELDS, lineterminator="\n")
    w.writeheader()

    def show(row):
        w.writerow({k: f"{v:.4f}" if isinstance(v, float) else v for k, v in row.items()})

    def series(rates):
        rows, carried, est = [], None, None
        names = list(months)
        for i, m in enumerate(names):
            da, oemp, prelim = months[m]
            rate = rates(m)
            rows.append(solve(m, da, oemp, prelim, rate, carried, est))
            print(m, "done", file=sys.stderr)
            if i + 1 < len(names):
                # The next cap uses this month's day-ahead prices and the next month's rate.
                nxt = names[i + 1]
                carried = max(peak_plan(da + GA_PLAN, rates(nxt))[0])
                est = max(peak_plan(np.maximum(da + GA[nxt][0], 0.01), rates(nxt))[0]), GA[nxt][0]
        return rows

    rows = series(rate_for)
    for r in rows:
        show(r)
    winter = [r for r in rows if "2025-12" <= r["month"] <= "2026-03"]
    show(total(rows, "all 18"))
    show(total(winter, "Dec-Mar"))
    show(total([r for r in rows if r not in winter], "other 14"))
    # The 2026 tariff took effect on 1 January but was billed from 1 June.
    # Repeat January-May at the final rate.
    alt = series(lambda m: OLD_RATE if m < "2026" else NEW_RATE)
    for r in alt:
        if "2026-01" <= r["month"] <= "2026-05":
            show(r | dict(month=r["month"] + " at 7.6543"))
    show(total(alt, "all 18, final 2026 rate"))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--extract":
        extract(Path(sys.argv[2]))
    else:
        run()
