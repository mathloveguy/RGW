"""Plant E on PG&E's Schedule B-20 (maximum demand of 1,000 kW or more), CAISO 2025.

Schedule B-20 rates (sheet 4, effective 1 March 2026, primary voltage) charge
per kWh 17.322 cents at summer peak, 13.597 at part-peak and 10.998 off-peak,
and 14.951 at winter peak, 11.005 off-peak and 5.406 super off-peak. Demand
charges per kW-month are $34.28 on the monthly maximum demand in every
season, plus $43.88 on maximum summer peak-period demand, $9.45 on maximum
summer part-peak demand and $2.34 on maximum winter peak-period demand.
Summer is June to September. Peak is 4-9 p.m. every day. Summer part-peak is
2-4 p.m. and 9-11 p.m. Winter super off-peak is 9 a.m.-2 p.m. every day in
March, April and May (sheet 14). The customer charge, Peak Day Pricing, the
power factor adjustment and the secondary and transmission columns are left
out. Every charge scales linearly with plant size, so the 1,000 kW
eligibility threshold does not change the schedule. Billing months are taken
as calendar months; seasons change on the first of a month, so no proration
arises.

Option S (sheet 10 rates; conditions in section 18) is for customers whose
storage has a rated capacity of at least 10% of their peak demand; the rating
rules describe batteries, so a thermal store may not qualify, and it is run
as a design comparison. Its primary-voltage demand charges are $1.09 per kW
of each summer day's peak-period maximum, $0.07 of each summer day's
part-peak maximum and $0.82 of each winter day's peak-period maximum, plus
per month $11.06 on maximum demand and $4.57 on maximum demand outside
9 a.m.-2 p.m. Its energy charges are 38.216, 21.100 and 15.843 cents/kWh in
summer and 16.540, 12.533 and 8.958 in winter. Days are local calendar days.

Tariff hours are Pacific prevailing time, converted to Pacific standard time,
the clock of California's CEMS data, of Cambium CAISO (rotated to 2025's
weekdays) and of CAISO's curtailment records as read by caiso_curtail.py.
Demand is metered over 15 minutes; the hourly LP treats each hour's load as
constant. The 2026 rates are applied to 2025 hours.

Run from the repository root:
    python3 projects/industrial-heat/marginal/pge_tariff.py --cache DIR/cambium \
        --campd DIR/emissions-hourly-2025-ca.csv \
        --curtail DIR/production-and-curtailments-data-june-december-2025.xlsx --mbers DIR
"""
import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from fetch_cambium import load  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402
from tariff import weekdays  # noqa: E402
from caiso_curtail import shares  # noqa: E402
import fpl_tariff as ft  # noqa: E402

SUMMER = (6, 7, 8, 9)
ENERGY = {"standard": {"peak": 173.22, "part": 135.97, "off": 109.98,      # $/MWh, summer
                       "wpeak": 149.51, "woff": 110.05, "super": 54.06},   # winter
          "S": {"peak": 382.16, "part": 211.00, "off": 158.43,
                "wpeak": 165.40, "woff": 125.33, "super": 89.58}}
DST = (datetime(2025, 3, 9, 2), datetime(2025, 11, 2, 1))          # Pacific DST, in PST


def periods(year=2025):
    """B-20 period, local month, local day of year and midday flag of each PST hour of 2025."""
    out, month, day, midday = [], [], [], []
    for k in range(8760):
        t = datetime(year, 1, 1) + timedelta(hours=k)
        local = t + timedelta(hours=1) if DST[0] <= t < DST[1] else t
        h, m = local.hour, local.month
        if m in SUMMER:
            p = "peak" if 16 <= h < 21 else "part" if (14 <= h < 16 or 21 <= h < 23) else "off"
        else:
            p = "wpeak" if 16 <= h < 21 else "super" if (m in (3, 4, 5) and 9 <= h < 14) else "woff"
        out.append(p)
        month.append(m)
        day.append(local.timetuple().tm_yday)
        midday.append(9 <= h < 14)
    return np.array(out), np.array(month), np.array(day), np.array(midday)


def groups(per, month, day, midday, option):
    """(hours, $/MW) for every demand charge: the bill adds rate x maximum load over the hours."""
    out = []
    if option == "standard":
        for mo in range(1, 13):
            sel = month == mo
            out.append((np.flatnonzero(sel), 34280.0))                  # maximum demand
            if mo in SUMMER:
                out.append((np.flatnonzero(sel & (per == "peak")), 43880.0))
                out.append((np.flatnonzero(sel & (per == "part")), 9450.0))
            else:
                out.append((np.flatnonzero(sel & (per == "wpeak")), 2340.0))
    else:                                                               # Option S
        for mo in range(1, 13):
            sel = month == mo
            out.append((np.flatnonzero(sel), 11060.0))                  # maximum demand
            out.append((np.flatnonzero(sel & ~midday), 4570.0))         # all hours but 9 a.m.-2 p.m.
        for d in np.unique(day):                                        # daily demand charges
            sel = day == d
            for p, rate in (("peak", 1090.0), ("part", 70.0), ("wpeak", 820.0)):
                if (sel & (per == p)).any():
                    out.append((np.flatnonzero(sel & (per == p)), rate))
    return out


def install(option="standard", demand_scale=1.0):
    """Point fpl_tariff's LP and direct bill at Schedule B-20 or its Option S.

    Each demand charge g has a variable D_g; every hour t it covers adds the
    row e_t + s_gt - D_g = 0 with a slack s_gt >= 0.
    """
    per, month, day, midday = periods()
    charges = groups(per, month, day, midday, option)

    def build(plant, per, month, energy, demand):
        m = ft.Model(plant, len(per))
        cvec = m.cost_vector(np.array([ENERGY[option][p] if energy else 0.0 for p in per]))
        if not demand:
            return m, cvec, 0
        e, cap = m.blocks["e"], plant.import_cap
        n0 = m.A.shape[1]
        n_rows = sum(len(h) for h, _ in charges)
        n_new = len(charges) + n_rows
        rows, cols, vals = [], [], []
        r = 0
        for g, (hours, _) in enumerate(charges):
            for t in hours:
                rows += [r] * 3
                cols += [e[t], n0 + len(charges) + r, n0 + g]
                vals += [1.0, 1.0, -1.0]
                r += 1
        B = ft.coo_matrix((vals, (rows, cols)), shape=(n_rows, n0 + n_new)).tocsr()
        m.A = ft.vstack([ft.hstack([m.A, ft.coo_matrix((m.A.shape[0], n_new))]).tocsr(),
                         B]).tocsr()
        m.b = np.r_[m.b, np.zeros(n_rows)]
        m.lb = np.r_[m.lb, np.zeros(n_new)]
        m.ub = np.r_[m.ub, np.full(len(charges), cap), np.full(n_rows, 2 * cap)]
        dem = [rate * demand_scale for _, rate in charges]
        return m, np.r_[cvec, dem, np.zeros(n_rows)], n_new

    def bill(e, per, month, energy=True, demand=True):
        total = ft.fsum(e * np.array([ENERGY[option][p] if energy else 0.0 for p in per]))
        if demand:
            total += ft.fsum(rate * demand_scale * e[h].max() for h, rate in charges)
        return total

    ft.build, ft.bill = build, bill
    return bill


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--curtail", required=True)
    ap.add_argument("--mbers", help="directory of Climate TRACE USA_CAISO.csv")
    ap.add_argument("--rtpd", help="15-minute price cache from caiso_rtpd.py")
    a = ap.parse_args()
    share, _ = shares(a.curtail)
    tot, n_units, _ = read_campd(a.campd, {})
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    cems, levels = hourly(marginal_table(series, 0, 0)), hourly(level_table(tot))
    rates = {"cambium srmer": weekdays(load(a.cache, "CAISO", 2025, "srmer_co2e")),
             "cambium lrmer": weekdays(load(a.cache, "CAISO", 2025, "lrmer_co2e")),
             "cems changes": cems, "cems levels": levels,
             "cems changes, system curtailment as zero": cems * (1 - share["System"]),
             "cems levels, system curtailment as zero": levels * (1 - share["System"]),
             "cems changes, any curtailment as zero": cems * (1 - share["any"])}
    if a.rtpd:                       # curtailment counted only where priced at or below $0
        from caiso_rtpd import fetch
        rt = fetch(a.rtpd)
        for hub in ("TH_NP15_GEN-APND", "TH_SP15_GEN-APND"):
            strict = shares(a.curtail, rt, hub)[0]["strict"]
            rates[f"cems changes, system curtailment at or below $0 at {hub.split('_')[1]} as zero"] = \
                cems * (1 - strict)
    if a.mbers:
        from mbers import mber
        rates["build margin"] = mber(Path(a.mbers) / "USA_CAISO.csv", 2025, 8)
    per, month, _, _ = periods()
    print(n_units, "units;", {p: int((per == p).sum()) for p in ENERGY["standard"]}, "hours")
    base = plants(2025, 5.0)["E"]
    for label, option, energy, demand, scale in [
            ("energy and demand charges", "standard", True, True, 1.0),
            ("energy charges only", "standard", True, False, 1.0),
            ("demand charges halved", "standard", True, True, 0.5),
            ("Option S, energy and demand charges", "S", True, True, 1.0),
            ("Option S, energy charges only", "S", True, False, 1.0)]:
        bill = install(option, scale)
        off = ft.run(replace(base, store=0.0), per, month, rates, energy, demand)
        on = ft.run(base, per, month, rates, energy, demand)
        for case in (off, on):
            direct = bill(case["e"], per, month, energy, demand)
            assert abs(direct - case["cost"]) < 1e-6 * case["cost"], (direct, case["cost"])
        extra = (on["e"].sum() / off["e"].sum() - 1) * 100
        added = np.clip(on["e"] - off["e"], 0.0, None)
        by_period = {p: round(float(on["e"][per == p].sum() / on["e"].sum() * 100), 1)
                     for p in ENERGY["standard"]}
        in_sys = (added * (share["System"] > 0)).sum() / max(1e-9, added.sum()) * 100
        print(f"{label}: bill ${off['cost']:,.2f} -> ${on['cost']:,.2f}, saves "
              f"{(1 - on['cost'] / off['cost']) * 100:.1f}%, gap {on['gap']:.1e}; extra electricity "
              f"{extra:+.2f}%; peak draw {off['e'].max():.3f} -> {on['e'].max():.3f} MW; "
              f"energy by period {by_period}; added load in hours with system curtailment "
              f"{in_sys:.0f}%", flush=True)
        for k in rates:
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            print(f"  {k}: {(lo - ref) / ref * 100:+.2f}% to {(hi - ref) / ref * 100:+.2f}%")

if __name__ == "__main__":
    main()
