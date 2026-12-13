"""Plant E on Alabama Power's Rate BTAL (Business Time Advantage - Large), 2025.

Rate BTAL (effective 7 January 2025, Informal Docket U-5024, charges as of
January 2025 billings) is optional and open to customers with at least 500 kW
of demand. Energy is 9.2505 cents/kWh in the summer peak period (weekdays
1-7 p.m. Central Time, June-September) and 7.2505 in the winter peak period
(weekdays 5-9 a.m. Central Time, November-March). All other hours, and all
hours of April, May and October, cost 4.2505. Five holidays are non-peak.
Summer on-peak demand costs $6.00/kVA a month. Maximum demand costs $4.46/kVA
at primary voltage, billed on at least 1,200 kVA. Plant E never imports more
than 0.8 MW, so that charge is fixed and left out with the base charge. kVA
is taken equal to kW. Rate ECR adds the 2025 primary-voltage fuel factor from
Alabama Power's bill calculation factors: 23.950 mills/kWh, or 27.158 in
June-September, in every hour. Rate NDR is a fixed monthly charge per account.
Tariff hours are Central prevailing time and are converted to Eastern
Standard Time, the clock of the CEMS factors and of tariff.py. Demand is
metered over 15 minutes; the hourly LP treats each hour's load as constant.

The plant's 0.4 MW baseline is below the 500 kW threshold, as for FPL's
GSLDT-1 in fpl_tariff.py. The change from adding storage is scored with the
Georgia and Alabama CEMS factors (Alabama shifted to EST), Cambium's 2025
SERTP SRMER and LRMER, and, given --mbers, Southern Company's 2025 build
margin.

Run from the repository root:
    python3 projects/industrial-heat/marginal/apc_tariff.py --cache DIR/cambium \
        --campd DIR/emissions-hourly-2025-ga.csv DIR/emissions-hourly-2025-al.csv \
        --mbers DIR
"""
import argparse
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from fetch_cambium import load  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402
from tariff import weekdays  # noqa: E402
import fpl_tariff as ft  # noqa: E402

ENERGY = dict(summer=92.505, winter=72.505, off=42.505)   # $/MWh by period
ECR = {m: (27.158 if 6 <= m <= 9 else 23.950) for m in range(1, 13)}  # $/MWh
ON_KW = 6000.0                                             # $/MW-month, summer peak
HOLIDAYS = {date(2025, 1, 1), date(2025, 7, 4), date(2025, 9, 1),
            date(2025, 11, 27), date(2025, 12, 25)}
DST = (datetime(2025, 3, 9, 3), datetime(2025, 11, 2, 2))   # Central DST, in EST


def periods(year=2025):
    """Tariff period and EST month of each EST hour of 2025."""
    out, month = [], []
    for k in range(8760):
        t = datetime(year, 1, 1) + timedelta(hours=k)
        local = t - timedelta(hours=1) + (timedelta(hours=1) if DST[0] <= t < DST[1]
                                          else timedelta(0))
        h, m = local.hour, local.month
        workday = local.weekday() < 5 and local.date() not in HOLIDAYS
        if workday and 6 <= m <= 9 and 13 <= h < 19:
            out.append("summer")
        elif workday and (m >= 11 or m <= 3) and 5 <= h < 9:
            out.append("winter")
        else:
            out.append("off")
        month.append(t.month)
    return np.array(out), np.array(month)


def install(per, month):
    """Point fpl_tariff's LP and direct bill at this tariff."""
    ecr = np.array([ECR[m] for m in month])

    def prices(p, fuel=True):
        return np.array([ENERGY[x] for x in p]) + (ecr if fuel else 0.0)

    def build(plant, p, mo, fuel, demand):
        assert plant.import_cap < 1.2, "maximum-demand charge would no longer be fixed"
        m = ft.Model(plant, len(p))
        cvec = m.cost_vector(prices(p, fuel))
        if not demand:
            return m, cvec, 0
        groups = [(np.flatnonzero((mo == k) & (p == "summer")), ON_KW) for k in range(6, 10)]
        e, cap = m.blocks["e"], plant.import_cap
        n0, n_slack = m.A.shape[1], sum(len(h) for h, _ in groups)
        rows, cols, vals, r = [], [], [], 0
        for j, (hrs, _) in enumerate(groups):
            for t in hrs:                       # e_t + slack_r - P_j = 0
                rows += [r, r, r]
                cols += [e[t], n0 + len(groups) + r, n0 + j]
                vals += [1.0, 1.0, -1.0]
                r += 1
        n_new = len(groups) + n_slack
        B = ft.coo_matrix((vals, (rows, cols)), shape=(r, n0 + n_new)).tocsr()
        m.A = ft.vstack([ft.hstack([m.A, ft.coo_matrix((m.A.shape[0], n_new))]).tocsr(),
                         B]).tocsr()
        m.b = np.r_[m.b, np.zeros(r)]
        m.lb = np.r_[m.lb, np.zeros(n_new)]
        m.ub = np.r_[m.ub, np.full(n_new, cap)]
        return m, np.r_[cvec, [g[1] for g in groups], np.zeros(n_slack)], n_new

    def bill(e, p, mo, fuel=True, demand=True):
        total = ft.fsum(e * prices(p, fuel))
        if demand:
            for k in range(6, 10):
                total += ON_KW * e[(mo == k) & (p == "summer")].max()
        return total

    ft.build, ft.bill = build, bill
    return bill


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
        rates["build margin, clock -1 h"] = np.roll(rates["build margin"], 1)
        rates["build margin, clock +1 h"] = np.roll(rates["build margin"], -1)
    per, month = periods()
    bill = install(per, month)
    print(n_units, "units;", {p: int((per == p).sum()) for p in ENERGY}, "hours")
    base = plants(2025, 5.0)["E"]
    for label, fuel, demand in [("energy and demand charges", True, True),
                                ("energy charges only", True, False),
                                ("energy and demand, no fuel factor", False, True)]:
        off = ft.run(replace(base, store=0.0), per, month, rates, fuel, demand)
        on = ft.run(base, per, month, rates, fuel, demand)
        for case in (off, on):
            direct = bill(case["e"], per, month, fuel, demand)
            assert abs(direct - case["cost"]) < 1e-6 * case["cost"], (direct, case["cost"])
        extra = (on["e"].sum() / off["e"].sum() - 1) * 100
        parts = []
        for k in rates:
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            parts.append(f"{k} {(lo - ref) / ref * 100:+.2f}% to {(hi - ref) / ref * 100:+.2f}%")
        added = np.clip(on["e"] - off["e"], 0.0, None)
        night = added.reshape(-1, 24)[:, 0:6].sum() / max(1e-9, added.sum())
        peak_share = on["e"][per != "off"].sum() / on["e"].sum() * 100
        print(f"{label}: bill ${off['cost']:,.2f} -> ${on['cost']:,.2f}, saves "
              f"{(1 - on['cost'] / off['cost']) * 100:.1f}%, gap {on['gap']:.1e}; extra electricity "
              f"{extra:+.2f}%; peak-period share {peak_share:.1f}%; peak {on['e'].max():.3f} MW; "
              f"added load in hours 0-5 EST {night * 100:.0f}%; " + "; ".join(parts), flush=True)


if __name__ == "__main__":
    main()
