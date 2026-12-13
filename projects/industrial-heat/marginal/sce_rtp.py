"""Plant E on SCE's real-time pricing tariff TOU-8-RTP, CAISO 2025.

Schedule TOU-8-RTP (rates effective 1 March 2024, service from 2 kV to 50 kV)
charges generation by the hour from a table of seven day types (sheet 5).
Weekdays in summer (June-September) are hot, moderate or mild when the prior
day's maximum temperature at downtown Los Angeles was at least 91 F, 81-90 F
or at most 80 F; winter weekdays are high cost above 90 F. Weekends and
holidays are high cost at 78 F or more. A holiday on a weekday takes weekend
pricing, and one on a Sunday moves weekend pricing to the Monday. Hours are
hour ending, local clock time. Delivery energy charges add 3.882-4.063
cents/kWh by TOU period (sheet 4), and the fixed recovery charge 0.103
cents. Demand charges per kW-month are $23.00 on the month's maximum demand
(facilities related), $17.52 on summer on-peak demand (weekdays 4-9 p.m.)
and $3.16 on winter weekday demand 4-9 p.m. (time related). The customer
charge and power factor adjustment are left out. Every charge scales with
plant size. Billing months are calendar months. A design variant exempts
9 a.m.-2 p.m. from the facilities-related charge, as Option S of PG&E's B-20
does for one of its demand charges; it is not part of the tariff.

Daily maximum temperatures are NOAA's daily summaries for station
USW00093134, Los Angeles Downtown USC, 31 December 2024 to 30 December 2025
(NCEI access-data-service, dataset daily-summaries, TMAX, Fahrenheit).
Tariff hours are moved to Pacific Standard Time, the clock of California's
CEMS data, of Cambium CAISO (rotated to 2025's weekdays) and of CAISO's
curtailment records as read by caiso_curtail.py. The 2024 rates are applied
to 2025 hours.

Run from the repository root:
    python3 projects/industrial-heat/marginal/sce_rtp.py --cache DIR/cambium \
        --campd DIR/emissions-hourly-2025-ca.csv --tmax DIR/la_tmax.csv \
        --curtail DIR/production-and-curtailments-data-june-december-2025.xlsx --mbers DIR
"""
import argparse
import csv
import sys
from collections import Counter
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
from caiso_curtail import shares  # noqa: E402
import fpl_tariff as ft  # noqa: E402

UG = {  # $/kWh by hour ending 1-24, 2-50 kV, sheet 5
    "hot": [0.07384, 0.07362, 0.07421, 0.07559, 0.07891, 0.08528, 0.07262, 0.06481, 0.05655, 0.04440, 0.04252, 0.04108, 0.04730, 0.05339, 0.06222, 0.06735, 0.08787, 4.23111, 5.62113, 2.80439, 0.80120, 0.12118, 0.08336, 0.07862],
    "moderate": [0.07410, 0.07355, 0.07377, 0.07463, 0.07738, 0.08050, 0.07021, 0.06330, 0.05398, 0.04684, 0.04212, 0.04159, 0.04613, 0.05155, 0.05868, 0.06529, 0.07162, 0.14695, 0.45255, 0.33433, 0.18209, 0.09491, 0.08088, 0.07614],
    "mild": [0.07145, 0.07134, 0.07180, 0.07249, 0.07357, 0.07375, 0.06642, 0.05272, 0.04064, 0.03001, 0.02574, 0.02368, 0.02439, 0.02911, 0.03490, 0.04050, 0.05618, 0.07568, 0.08743, 0.08785, 0.08475, 0.08063, 0.07656, 0.07382],
    "winter_high": [0.07705, 0.07663, 0.07669, 0.07698, 0.07955, 0.08201, 0.08116, 0.07610, 0.06093, 0.03526, 0.02880, 0.02747, 0.02758, 0.03001, 0.03475, 0.03960, 0.07280, 0.40197, 1.12406, 0.09805, 0.08951, 0.08575, 0.08263, 0.07966],
    "winter_low": [0.07636, 0.07634, 0.07663, 0.07694, 0.07771, 0.08008, 0.08158, 0.07092, 0.05153, 0.03521, 0.02913, 0.02470, 0.02437, 0.02718, 0.03371, 0.04524, 0.06906, 0.10872, 0.12576, 0.08900, 0.08659, 0.08493, 0.08167, 0.07846],
    "weekend_high": [0.07348, 0.07309, 0.07289, 0.07286, 0.07335, 0.07371, 0.06505, 0.04759, 0.02798, 0.01939, 0.01585, 0.01390, 0.01853, 0.02211, 0.03052, 0.04106, 0.06828, 0.76932, 2.10589, 0.17583, 0.09710, 0.08552, 0.08048, 0.07707],
    "weekend_low": [0.07574, 0.07552, 0.07543, 0.07537, 0.07590, 0.07678, 0.07320, 0.05830, 0.03763, 0.02426, 0.01795, 0.01587, 0.01547, 0.01731, 0.02371, 0.04130, 0.06647, 0.18123, 0.13703, 0.09183, 0.08393, 0.08333, 0.08154, 0.07866],
}
DELIVERY = {"on": 40.63, "mid": 39.52, "off": 39.30,                # $/MWh, summer
            "wmid": 40.63, "woff": 39.52, "super": 38.82}           # winter
FIXED = 1.03                                                        # $/MWh, fixed recovery charge
FACILITIES, SUMMER_ON, WINTER_MID = 23000.0, 17520.0, 3160.0       # $/MW-month
HOLIDAYS = {date(2025, 1, 1), date(2025, 2, 17), date(2025, 5, 26), date(2025, 7, 4),
            date(2025, 9, 1), date(2025, 11, 11), date(2025, 11, 27), date(2025, 12, 25)}
DST = (datetime(2025, 3, 9, 2), datetime(2025, 11, 2, 1))          # Pacific DST, in PST


def tmax(path):
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out[date.fromisoformat(r["DATE"])] = int(r["TMAX"])
    return out


def calendar(temps, year=2025):
    """Per PST hour: delivery period, day type, hour ending, local month, demand flags."""
    weekend_pricing = {d for d in HOLIDAYS if d.weekday() < 5}
    weekend_pricing |= {d + timedelta(days=1) for d in HOLIDAYS if d.weekday() == 6}
    out = []
    for k in range(8760):
        t = datetime(year, 1, 1) + timedelta(hours=k)
        local = t + timedelta(hours=1) if DST[0] <= t < DST[1] else t
        d, h, m = local.date(), local.hour, local.month
        summer = m in (6, 7, 8, 9)
        weekend = d.weekday() >= 5 or d in HOLIDAYS
        prior = temps[d - timedelta(days=1)]
        if d.weekday() >= 5 or d in weekend_pricing:
            kind = "weekend_high" if prior >= 78 else "weekend_low"
        elif summer:
            kind = "hot" if prior >= 91 else "moderate" if prior >= 81 else "mild"
        else:
            kind = "winter_high" if prior > 90 else "winter_low"
        evening = 16 <= h < 21
        if summer:
            per = ("mid" if weekend else "on") if evening else "off"
        else:
            per = "wmid" if evening else "super" if 8 <= h < 16 else "woff"
        out.append(dict(per=per, kind=kind, he=h + 1, month=m, midday=9 <= h < 14,
                        summer_on=summer and evening and not weekend,
                        winter_mid=(not summer) and evening and not weekend))
    return out


def install(cal, demand_scale=1.0, exempt_midday=False):
    """Point fpl_tariff's LP and direct bill at TOU-8-RTP (see pge_tariff.install)."""
    price = np.array([DELIVERY[c["per"]] + FIXED + 1000 * UG[c["kind"]][c["he"] - 1] for c in cal])
    month = np.array([c["month"] for c in cal])
    charges = []
    for mo in range(1, 13):
        sel = month == mo
        midday = np.array([c["midday"] for c in cal])
        charges.append((np.flatnonzero(sel & ~midday) if exempt_midday else np.flatnonzero(sel),
                        FACILITIES))
        on = np.flatnonzero(sel & np.array([c["summer_on"] for c in cal]))
        mid = np.flatnonzero(sel & np.array([c["winter_mid"] for c in cal]))
        if len(on):
            charges.append((on, SUMMER_ON))
        if len(mid):
            charges.append((mid, WINTER_MID))

    def build(plant, per, month_, energy, demand):
        m = ft.Model(plant, len(per))
        cvec = m.cost_vector(price if energy else np.zeros(len(per)))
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
        return m, np.r_[cvec, [r_ * demand_scale for _, r_ in charges], np.zeros(n_rows)], n_new

    def bill(e, per, month_, energy=True, demand=True):
        total = ft.fsum(e * price) if energy else 0.0
        if demand:
            total += ft.fsum(r_ * demand_scale * e[h].max() for h, r_ in charges)
        return total

    ft.build, ft.bill = build, bill
    return bill, price


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--tmax", required=True)
    ap.add_argument("--curtail", required=True)
    ap.add_argument("--mbers", help="directory of Climate TRACE USA_CAISO.csv")
    ap.add_argument("--rtpd", help="15-minute price cache from caiso_rtpd.py")
    a = ap.parse_args()
    temps = tmax(a.tmax)
    days = [date(2024, 12, 31) + timedelta(days=i) for i in range(365)]
    assert all(d in temps for d in days), "missing temperature"
    cal = calendar(temps)
    kinds = Counter(c["kind"] for c in cal[::24])
    print("day types (by PST day start):", dict(kinds))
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
    per = np.array([c["per"] for c in cal])
    month = np.array([c["month"] for c in cal])
    base = plants(2025, 5.0)["E"]
    for label, energy, demand, scale, exempt in [
            ("energy and demand charges", True, True, 1.0, False),
            ("energy charges only", True, False, 1.0, False),
            ("demand charges halved", True, True, 0.5, False),
            ("design variant: facilities charge exempts 9 a.m.-2 p.m.", True, True, 1.0, True)]:
        bill, price = install(cal, scale, exempt)
        off = ft.run(replace(base, store=0.0), per, month, rates, energy, demand)
        on = ft.run(base, per, month, rates, energy, demand)
        for case in (off, on):
            direct = bill(case["e"], per, month, energy, demand)
            assert abs(direct - case["cost"]) < 1e-6 * case["cost"], (direct, case["cost"])
        extra = (on["e"].sum() / off["e"].sum() - 1) * 100
        added = np.clip(on["e"] - off["e"], 0.0, None)
        in_sys = (added * (share["System"] > 0)).sum() / max(1e-9, added.sum()) * 100
        day = added.reshape(-1, 24).sum(0)
        print(f"{label}: bill ${off['cost']:,.2f} -> ${on['cost']:,.2f}, saves "
              f"{(1 - on['cost'] / off['cost']) * 100:.1f}%, gap {on['gap']:.1e}; extra electricity "
              f"{extra:+.2f}%; peak draw {off['e'].max():.3f} -> {on['e'].max():.3f} MW; added load in "
              f"hours 7-15 PST {day[7:16].sum() / day.sum() * 100:.0f}%, in hours with system "
              f"curtailment {in_sys:.0f}%", flush=True)
        for k in rates:
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            print(f"  {k}: {(lo - ref) / ref * 100:+.2f}% to {(hi - ref) / ref * 100:+.2f}%")


if __name__ == "__main__":
    main()
