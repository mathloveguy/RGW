"""Plant E on Entergy Arkansas's Schedule PST (Large Power Service - Time-Of-Use), 2025.

Schedule PST (Rate Schedule No. 9, sheets 9.2-9.3 effective 2 January 2024)
is open to customers with maximum demand of at least 1,000 kW. Per month it
charges, in the summer period (billing months June-September), $24.66/kW of
on-peak demand, $7.22/kW of excess demand, 0.755 cents/kWh on-peak and 0.539
off-peak. In the other months the charges are $20.77, $6.27, 0.415 and 0.355.
On-peak hours are 1-8 p.m. in summer and 7 a.m.-6 p.m. otherwise, Monday to
Friday, with no holidays named. Excess demand is the amount by which off-peak
demand exceeds on-peak demand. Billing kW is not less than 1,000 kW of
on-peak demand. The Energy Cost Recovery factor adds $0.00882/kWh in January-
March 2025 and $0.01333 in April-December (ecr_factor.pdf, effective April
2026, which lists past factors). The customer charge and the twelve-month
demand minimum are left out. Riders other than ECR are left out: Formula
Rate Plan is a share of base revenue, and the MISO and capacity riders are
credits of $0.95 and $0.16 per kW whose billing kW the sheets do not define.

The plant's 0.4 MW baseline is below the 1,000 kW threshold. Every quantity in
plant E scales linearly except that floor, so the floor is given in plant-E
units as 1 MW divided by an assumed plant size multiple: --scale 2.5 is a
1 MW baseline, 5 a 2 MW baseline. Excess demand is measured against the billed
on-peak demand, so the floor also raises the off-peak demand allowed without
an excess charge. Measuring it against metered on-peak demand would charge
more excess when storage takes the plant below the floor.

Tariff hours are Central prevailing time, converted to Central standard time,
the clock of the Louisiana and Arkansas CEMS factors, of Cambium MISO South
and of the build margin at UTC-6. Demand is metered over 15 minutes; the
hourly LP treats each hour's load as constant.

Run from the repository root:
    python3 projects/industrial-heat/marginal/eal_tariff.py --cache DIR/cambium \
        --campd DIR/emissions-hourly-2025-la.csv DIR/emissions-hourly-2025-ar.csv \
        --mbers DIR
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
import fpl_tariff as ft  # noqa: E402

SUMMER = (6, 7, 8, 9)
ENERGY = {(True, True): 7.55, (True, False): 5.39,      # $/MWh by (summer, on-peak)
          (False, True): 4.15, (False, False): 3.55}
ON_KW = {True: 24660.0, False: 20770.0}                  # $/MW-month of on-peak demand
EXCESS_KW = {True: 7220.0, False: 6270.0}                # $/MW-month of excess demand
ECR = {m: (8.82 if m <= 3 else 13.33) for m in range(1, 13)}   # $/MWh
DST = (datetime(2025, 3, 9, 2), datetime(2025, 11, 2, 1))       # Central DST, in CST


def periods(year=2025):
    """On-peak flag and local billing month of each CST hour of 2025."""
    out, month = [], []
    for k in range(8760):
        t = datetime(year, 1, 1) + timedelta(hours=k)
        local = t + timedelta(hours=1) if DST[0] <= t < DST[1] else t
        h, m = local.hour, local.month
        if local.weekday() >= 5:
            on = False
        elif m in SUMMER:
            on = 13 <= h < 20
        else:
            on = 7 <= h < 18
        out.append("on" if on else "off")
        month.append(m)
    return np.array(out), np.array(month)


def prices(per, month, fuel=True):
    return np.array([ENERGY[(m in SUMMER, p == "on")] + (ECR[m] if fuel else 0.0)
                     for p, m in zip(per, month)])


def install(floor):
    """Point fpl_tariff's LP and direct bill at Schedule PST with this floor (MW)."""

    def build(plant, per, month, fuel, demand):
        m = ft.Model(plant, len(per))
        cvec = m.cost_vector(prices(per, month, fuel))
        if not demand:
            return m, cvec, 0
        e, cap = m.blocks["e"], plant.import_cap
        assert floor <= cap
        n0 = m.A.shape[1]
        n_new = 24 + len(per)            # billed on-peak B and excess X per month, one slack per hour
        rows, cols, vals = [], [], []
        for t in range(len(per)):
            b, x, s = n0 + 2 * (month[t] - 1), n0 + 2 * (month[t] - 1) + 1, n0 + 24 + t
            if per[t] == "on":           # e_t + s - B = 0
                rows += [t] * 3
                cols += [e[t], s, b]
                vals += [1.0, 1.0, -1.0]
            else:                        # e_t + s - B - X = 0
                rows += [t] * 4
                cols += [e[t], s, b, x]
                vals += [1.0, 1.0, -1.0, -1.0]
        B = ft.coo_matrix((vals, (rows, cols)), shape=(len(per), n0 + n_new)).tocsr()
        m.A = ft.vstack([ft.hstack([m.A, ft.coo_matrix((m.A.shape[0], n_new))]).tocsr(),
                         B]).tocsr()
        m.b = np.r_[m.b, np.zeros(len(per))]
        lb, ub = np.zeros(n_new), np.full(n_new, 2 * cap)
        lb[0:24:2] = floor
        ub[0:24:2] = ub[1:24:2] = cap
        m.lb, m.ub = np.r_[m.lb, lb], np.r_[m.ub, ub]
        dem = []
        for mo in range(1, 13):
            dem += [ON_KW[mo in SUMMER], EXCESS_KW[mo in SUMMER]]
        return m, np.r_[cvec, dem, np.zeros(len(per))], n_new

    def bill(e, per, month, fuel=True, demand=True):
        total = ft.fsum(e * prices(per, month, fuel))
        if demand:
            for mo in range(1, 13):
                on_kw = max(floor, e[(month == mo) & (per == "on")].max())
                excess = max(0.0, e[(month == mo) & (per == "off")].max() - on_kw)
                total += ON_KW[mo in SUMMER] * on_kw + EXCESS_KW[mo in SUMMER] * excess
        return total

    ft.build, ft.bill = build, bill
    return bill


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--mbers", help="directory of Climate TRACE USA_MISO.csv")
    ap.add_argument("--scales", nargs="*", type=float, default=[2.5, 5.0, 10.0, 0.0],
                    help="plant size multiples; 0 drops the 1,000 kW floor")
    a = ap.parse_args()
    tot, n_units, _ = read_campd(a.campd, {})
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    rates = {"cems changes": hourly(marginal_table(series, 0, 0)),
             "cems levels": hourly(level_table(tot)),
             "cambium srmer": weekdays(load(a.cache, "MISO South", 2025, "srmer_co2e")),
             "cambium lrmer": weekdays(load(a.cache, "MISO South", 2025, "lrmer_co2e"))}
    if a.mbers:
        from mbers import mber
        rates["build margin"] = mber(Path(a.mbers) / "USA_MISO.csv", 2025, 6)
        rates["build margin, clock -1 h"] = np.roll(rates["build margin"], 1)
        rates["build margin, clock +1 h"] = np.roll(rates["build margin"], -1)
    per, month = periods()
    summer = np.isin(month, SUMMER)
    print(n_units, "units;", int((per == "on").sum()), "on-peak hours,",
          int(((per == "on") & summer).sum()), "in summer")
    base = plants(2025, 5.0)["E"]
    runs = [(s, True, True) for s in a.scales] + [(5.0, True, False), (5.0, False, True)]
    for scale, fuel, demand in runs:
        floor = 1.0 / scale if scale else 0.0
        bill = install(floor)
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
        on_share = on["e"][per == "on"].sum() / on["e"].sum() * 100
        label = (f"scale {scale:g} (floor {floor:.3f} MW)" if scale else "no floor") + \
            ("" if demand else ", energy charges only") + ("" if fuel else ", no ECR")
        on_peak = [on["e"][(month == mo) & (per == "on")].max() for mo in range(1, 13)]
        print(f"{label}: bill ${off['cost']:,.2f} -> ${on['cost']:,.2f}, saves "
              f"{(1 - on['cost'] / off['cost']) * 100:.1f}%, gap {on['gap']:.1e}; extra electricity "
              f"{extra:+.2f}%; on-peak share {on_share:.1f}% (was "
              f"{off['e'][per == 'on'].sum() / off['e'].sum() * 100:.1f}%); monthly on-peak max "
              f"{min(on_peak):.3f}-{max(on_peak):.3f} MW; peak {on['e'].max():.3f} MW; "
              f"added load in hours 0-5 CST {night * 100:.0f}%; " + "; ".join(parts), flush=True)


if __name__ == "__main__":
    main()
