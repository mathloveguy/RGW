"""Plant E on a real retail tariff: Georgia Power TOU-GSD-17, 2025 calendar.

The tariff sheet (effective with April 2025 bills) sets energy charges of
16.6043, 9.2009 and 3.4786 cents/kWh for on-peak, shoulder and off-peak hours.
On-peak is 2-7 p.m. and shoulder 12-2 and 7-9 p.m., Monday to Friday, June to
September, except Independence Day and Labor Day. Demand charges are $23.02/kW
of on-peak demand and $7.71/kW of economy demand (monthly maximum minus
on-peak demand) in June-September, and $7.71/kW of monthly maximum demand
otherwise. The time-of-use fuel rider TOU-FCR-7 (effective June 2026) adds
5.1334 cents/kWh on-peak and 3.6771 off-peak for primary-distribution
customers; it is used as a stand-in for the 2025 rider. Tariff hours are
Eastern prevailing time and are converted to Eastern Standard Time, the clock
of the CEMS factors. Demand is metered over 30 minutes; the hourly LP treats
each hour's load as constant.

Demand charges enter the certified LP of storage.py as monthly peak variables
P >= e_t, written as equalities e_t + slack_t = P with bounded slacks, so the
weak-duality certificate applies unchanged. The change from adding storage is
scored with the Georgia and Alabama CEMS factors of cems_mef.py (both
regressions), with Cambium's 2025 SRMER and LRMER for SERTP and, given
--mbers, with Southern Company's 2025 build margin from mbers.py.

Run from the repository root:
    python3 projects/industrial-heat/marginal/tariff.py --cache DIR/cambium \
        --campd DIR/emissions-hourly-2025-ga.csv DIR/emissions-hourly-2025-al.csv
"""
import argparse
import sys
from datetime import date, datetime, timedelta
from math import fsum
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix, hstack, vstack

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import Model, check, replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from fetch_cambium import load  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402

ENERGY = dict(on=166.043, shoulder=92.009, off=34.786)  # $/MWh
FUEL = dict(on=51.334, shoulder=36.771, off=36.771)     # shoulder is off-peak
ON_KW, ECON_KW, MAX_KW = 23020.0, 7710.0, 7710.0         # $/MW-month
HOLIDAYS = {date(2025, 7, 4), date(2025, 9, 1)}


def periods(year=2025):
    """Tariff period and month of each EST hour of the year."""
    out, month = [], []
    for k in range(8760):
        t = datetime(year, 1, 1) + timedelta(hours=k)   # EST
        local = t + timedelta(hours=1)                  # EDT in June-September
        h, d = local.hour, local.date()
        summer = 6 <= local.month <= 9
        workday = local.weekday() < 5 and d not in HOLIDAYS
        if summer and workday and 14 <= h < 19:
            out.append("on")
        elif summer and workday and (12 <= h < 14 or 19 <= h < 21):
            out.append("shoulder")
        else:
            out.append("off")
        month.append(t.month)
    return np.array(out), np.array(month)


def build(plant, per, month, fuel, demand):
    """storage.Model with the tariff's energy price and optional demand charges."""
    T = len(per)
    m = Model(plant, T)
    price = np.array([ENERGY[p] + (FUEL[p] if fuel else 0.0) for p in per])
    cvec = m.cost_vector(price)
    if not demand:
        return m, cvec, 0
    e = m.blocks["e"]
    cap = plant.import_cap
    groups = []  # (hours, $/MW-month)
    for mo in range(1, 13):
        hrs = np.flatnonzero(month == mo)
        on = hrs[per[hrs] == "on"]
        if len(on):
            groups.append((hrs, ECON_KW))            # maximum, economy rate
            groups.append((on, ON_KW - ECON_KW))     # on-peak, net of economy
        else:
            groups.append((hrs, MAX_KW))
    n0 = m.A.shape[1]
    rows, cols, vals, price_P = [], [], [], []
    r = 0
    n_slack = sum(len(h) for h, _ in groups)
    for j, (hrs, rate) in enumerate(groups):
        for t in hrs:
            # e_t + slack_r - P_j = 0
            rows += [r, r, r]
            cols += [e[t], n0 + len(groups) + r, n0 + j]
            vals += [1.0, 1.0, -1.0]
            r += 1
        price_P.append(rate)
    n_new = len(groups) + n_slack
    B = coo_matrix((vals, (rows, cols)), shape=(r, n0 + n_new)).tocsr()
    top = hstack([m.A, coo_matrix((m.A.shape[0], n_new))]).tocsr()
    m.A = vstack([top, B]).tocsr()
    m.b = np.r_[m.b, np.zeros(r)]
    m.lb = np.r_[m.lb, np.zeros(n_new)]
    m.ub = np.r_[m.ub, np.full(n_new, cap)]
    cvec = np.r_[cvec, price_P, np.zeros(n_slack)]
    return m, cvec, n_new


def run(plant, per, month, rates, fuel=True, demand=True, slack=1e-7):
    m, cvec, n_new = build(plant, per, month, fuel, demand)
    x, cert = m.solve(cvec)
    cost = check(cert, abs(cert["primal"]))["primal"]
    cap = cost + slack * max(1.0, abs(cost))
    ranges = {}
    for name, rate in rates.items():
        ev = np.r_[m.emission_vector(np.asarray(rate, float)), np.zeros(n_new)]
        ends = []
        for sign in (1.0, -1.0):
            xe, ce = m.solve(sign * ev, A_ub=cvec[None, :], b_ub=[cap])
            check(ce, abs(ce["primal"]))
            ends.append(fsum(ev * xe))
        ranges[name] = (min(ends), max(ends))
    e = x[m.blocks["e"]]
    return dict(cost=cost, gap=cert["gap"], e=e, ranges=ranges)


def weekdays(series):
    """Rotate a Cambium year, which starts on a Sunday (REopt.jl's
    cambium_profile), by three days so its weekdays match 2025."""
    return np.roll(np.asarray(series, float), -24 * 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--shift", nargs="*", default=["AL=1"])
    ap.add_argument("--mbers", help="directory of Climate TRACE USA_*.csv")
    a = ap.parse_args()
    shift = {k: int(v) for k, v in (x.split("=") for x in a.shift)}
    tot, n_units, _ = read_campd(a.campd, shift)
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    rates = {"cems changes": hourly(marginal_table(series, 0, 0)),
             "cems levels": hourly(level_table(tot)),
             "cambium srmer": weekdays(load(a.cache, "SERTP", 2025, "srmer_co2e")),
             "cambium lrmer": weekdays(load(a.cache, "SERTP", 2025, "lrmer_co2e"))}
    if a.mbers:
        from mbers import mber
        rates["build margin"] = mber(Path(a.mbers) / "USA_SOCO.csv")
    per, month = periods()
    print({p: int((per == p).sum()) for p in ("on", "shoulder", "off")}, "hours")
    base = plants(2025, 5.0)["E"]
    for label, fuel, demand in [("energy and demand charges", True, True),
                                ("energy charges only", True, False),
                                ("energy and demand, no fuel rider", False, True)]:
        off = run(replace(base, store=0.0), per, month, rates, fuel, demand)
        on = run(base, per, month, rates, fuel, demand)
        extra = (on["e"].sum() / off["e"].sum() - 1) * 100
        parts = []
        for k in rates:
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            parts.append(f"{k} {(lo - ref) / ref * 100:+.2f}% to {(hi - ref) / ref * 100:+.2f}%")
        added = np.clip(on["e"] - off["e"], 0.0, None)
        night = added.reshape(-1, 24)[:, 0:6].sum() / max(1e-9, added.sum())
        print(f"{label}: saves {(1 - on['cost'] / off['cost']) * 100:.1f}% "
              f"(${off['cost'] - on['cost']:,.0f}/yr), gap {on['gap']:.1e}; "
              f"extra electricity {extra:+.2f}%; peak {on['e'].max():.3f} MW; "
              f"share of added load in hours 0-5 EST {night * 100:.0f}%; "
              + "; ".join(parts), flush=True)


if __name__ == "__main__":
    main()
