"""Plant E on Florida Power & Light's GSLDT-1 tariff, 2025 calendar.

FPL's February 2025 business rate table gives, for GSLDT-1, non-fuel energy of
3.276 cents/kWh on-peak and 1.422 off-peak, fuel of 3.071 and 2.562, and an
environmental charge of 0.269 and an interim storm surcharge of 0.522 cents/kWh
in all hours. Demand charges are $12.90/kW of on-peak demand plus the clauses
billed on the same demand (conservation $0.51, capacity $0.35, storm
protection $1.44, transition credit -$0.24), and $0.80/kW of maximum demand.
Tariff sheet 8.320 defines on-peak as 6-10 a.m. and 6-10 p.m. ET on weekdays
from November to March, and noon to 9 p.m. ET on weekdays from April to
October, excluding six holidays. Sheet 8.030 bills the $/kW clauses on the
on-peak demand. Hours are converted from Eastern prevailing to Eastern
standard time, the clock of the Florida CEMS factors. Demand is metered over
30 minutes; the hourly LP treats each hour's load as constant.

The plant's 0.4 MW baseline is below GSLDT-1's 500 kW threshold. The sheet
admits smaller customers by agreement with a minimum bill of 500 kW of base
demand, which neither case reaches. The fixed charges do not affect dispatch
and are left out.

Run from the repository root:
    python3 projects/industrial-heat/marginal/fpl_tariff.py --cache DIR/cambium \
        --campd DIR/emissions-hourly-2025-fl.csv --mbers DIR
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
from tariff import weekdays  # noqa: E402

BASE = dict(on=32.76, off=14.22)                 # $/MWh, non-fuel energy
FUEL = dict(on=30.71, off=25.62)
FLAT = 2.69 + 5.22                               # environmental, interim storm
ON_KW = 1000 * (12.90 + 0.51 + 0.35 + 1.44 - 0.24)   # $/MW-month of on-peak demand
MAX_KW = 1000 * 0.80                             # $/MW-month of maximum demand
HOLIDAYS = {date(2025, 1, 1), date(2025, 5, 26), date(2025, 7, 4), date(2025, 9, 1),
            date(2025, 11, 27), date(2025, 12, 25)}
DST = (datetime(2025, 3, 9, 2), datetime(2025, 11, 2, 1))   # in EST


def periods(year=2025):
    """Tariff period and EST month of each EST hour of 2025."""
    out, month = [], []
    for k in range(8760):
        t = datetime(year, 1, 1) + timedelta(hours=k)
        local = t + timedelta(hours=1) if DST[0] <= t < DST[1] else t
        h = local.hour
        workday = local.weekday() < 5 and local.date() not in HOLIDAYS
        if 4 <= local.month <= 10:
            on = workday and 12 <= h < 21
        else:
            on = workday and (6 <= h < 10 or 18 <= h < 22)
        out.append("on" if on else "off")
        month.append(t.month)
    return np.array(out), np.array(month)


def prices(per, fuel=True):
    return np.array([BASE[p] + (FUEL[p] if fuel else 0.0) + FLAT for p in per])


def build(plant, per, month, fuel, demand):
    m = Model(plant, len(per))
    cvec = m.cost_vector(prices(per, fuel))
    if not demand:
        return m, cvec, 0
    e, cap = m.blocks["e"], plant.import_cap
    groups = []
    for mo in range(1, 13):
        hrs = np.flatnonzero(month == mo)
        groups.append((hrs, MAX_KW))
        groups.append((hrs[per[hrs] == "on"], ON_KW))
    n0, n_slack = m.A.shape[1], sum(len(h) for h, _ in groups)
    rows, cols, vals, r = [], [], [], 0
    for j, (hrs, _) in enumerate(groups):
        for t in hrs:                       # e_t + slack_r - P_j = 0
            rows += [r, r, r]
            cols += [e[t], n0 + len(groups) + r, n0 + j]
            vals += [1.0, 1.0, -1.0]
            r += 1
    n_new = len(groups) + n_slack
    B = coo_matrix((vals, (rows, cols)), shape=(r, n0 + n_new)).tocsr()
    m.A = vstack([hstack([m.A, coo_matrix((m.A.shape[0], n_new))]).tocsr(), B]).tocsr()
    m.b = np.r_[m.b, np.zeros(r)]
    m.lb = np.r_[m.lb, np.zeros(n_new)]
    m.ub = np.r_[m.ub, np.full(n_new, cap)]
    return m, np.r_[cvec, [g[1] for g in groups], np.zeros(n_slack)], n_new


def bill(e, per, month, fuel=True, demand=True):
    """Bill an hourly schedule directly by the tariff rules (variable charges)."""
    total = fsum(e * prices(per, fuel))
    if demand:
        for mo in range(1, 13):
            hrs = month == mo
            total += MAX_KW * e[hrs].max() + ON_KW * e[hrs & (per == "on")].max()
    return total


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
    return dict(cost=cost, gap=cert["gap"], e=x[m.blocks["e"]], ranges=ranges)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--mbers", help="directory of Climate TRACE USA_*.csv")
    a = ap.parse_args()
    tot, n_units, _ = read_campd(a.campd, {})
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    rates = {"cems changes": hourly(marginal_table(series, 0, 0)),
             "cems levels": hourly(level_table(tot)),
             "cambium srmer": weekdays(load(a.cache, "FRCC", 2025, "srmer_co2e")),
             "cambium lrmer": weekdays(load(a.cache, "FRCC", 2025, "lrmer_co2e"))}
    if a.mbers:
        from mbers import mber
        rates["build margin"] = mber(Path(a.mbers) / "USA_FPL.csv")
        rates["build margin, clock -1 h"] = np.roll(rates["build margin"], 1)
        rates["build margin, clock +1 h"] = np.roll(rates["build margin"], -1)
    per, month = periods()
    print(n_units, "units;", {p: int((per == p).sum()) for p in ("on", "off")}, "hours")
    base = plants(2025, 5.0)["E"]
    for label, fuel, demand in [("energy and demand charges", True, True),
                                ("energy charges only", True, False),
                                ("energy and demand, no fuel charge", False, True)]:
        off = run(replace(base, store=0.0), per, month, rates, fuel, demand)
        on = run(base, per, month, rates, fuel, demand)
        for case in (off, on):
            direct = bill(case["e"], per, month, fuel, demand)
            assert abs(direct - case["cost"]) < 1e-6 * case["cost"], (direct, case["cost"])
        extra = (on["e"].sum() / off["e"].sum() - 1) * 100
        on_share = on["e"][per == "on"].sum() / on["e"].sum() * 100
        parts = []
        for k in rates:
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            parts.append(f"{k} {(lo - ref) / ref * 100:+.2f}% to {(hi - ref) / ref * 100:+.2f}%")
        added = np.clip(on["e"] - off["e"], 0.0, None)
        night = added.reshape(-1, 24)[:, 0:6].sum() / max(1e-9, added.sum())
        print(f"{label}: bill ${off['cost']:,.2f} -> ${on['cost']:,.2f}, saves "
              f"{(1 - on['cost'] / off['cost']) * 100:.1f}%, gap {on['gap']:.1e}; extra electricity "
              f"{extra:+.2f}%; on-peak share {on_share:.1f}%; peak {on['e'].max():.3f} MW; "
              f"added load in hours 0-5 EST {night * 100:.0f}%; " + "; ".join(parts), flush=True)


if __name__ == "__main__":
    main()
