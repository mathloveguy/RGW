"""Design sweep on SCE's TOU-8-RTP: import capacity and a midday exemption.

sce_rtp.py finds that the facilities-related demand charge, levied on maximum
demand in any hour, spreads recharging into night hours. This sweep asks when
a midday exemption from that charge restores the decrease seen on hourly
energy prices alone. Plant E is run with import capacities of 0.8 (the base
case), 1.2 and 1.6 MW_e; the charge rate is set to capacity x COP minus heat
demand, so the store can take what the extra import allows. The capital cost
of a larger heat pump and connection is not counted. The facilities charge
applies to every hour, exempts 9 a.m.-2 p.m. or 8 a.m.-4 p.m. local time, or
all demand charges are dropped. The exemptions are design variants, not
SCE's tariff. Scoring is as in sce_rtp.py, with system curtailment counted as
zero-emission in all intervals or only where the 15-minute hub price was at
or below $0.

Two further checks follow the sweep. First, System curtailment is counted
only in intervals with at least 10 or 100 MW curtailed, since most System
intervals are small and many plants together would exhaust them. Second,
with --production, the demand charges are replaced by a revenue-neutral
scarcity adder on the 200 PST hours of 2025 with the highest CAISO load or
net load, in the manner of California's agricultural dynamic rate pilot but
with system rather than circuit load, or in proportion to net load above
28 GW or above zero, or its square, as the pilots' capacity allocations did.

Run from the repository root:
    python3 projects/industrial-heat/marginal/sce_design.py --cache CAMBIUM_DIR \
        --campd emissions-hourly-2025-ca.csv --tmax la_tmax.csv \
        --curtail production-and-curtailments-data-june-december-2025.xlsx \
        --rtpd caiso_rtpd_2025.csv --production production-and-curtailments-data-2025.xlsx
"""
import argparse
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sce_rtp as s  # noqa: E402
from caiso_curtail import production  # noqa: E402
from caiso_rtpd import fetch  # noqa: E402
from storage import replace  # noqa: E402

ft = s.ft
THRESHOLD = 28000  # MW of CAISO net load, AgFIT 2.1's approximate threshold


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--tmax", required=True)
    ap.add_argument("--curtail", required=True)
    ap.add_argument("--rtpd", required=True)
    ap.add_argument("--production", help="CAISO workbook with the 2025 Production sheet")
    a = ap.parse_args()
    cal = s.calendar(s.tmax(a.tmax))
    share, _ = s.shares(a.curtail)
    tot, _, _ = s.read_campd(a.campd, {})
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    cems, levels = s.hourly(s.marginal_table(series, 0, 0)), s.hourly(s.level_table(tot))
    rates = {"srmer": s.weekdays(s.load(a.cache, "CAISO", 2025, "srmer_co2e")),
             "sys chg": cems * (1 - share["System"]), "sys lvl": levels * (1 - share["System"])}
    rt = fetch(a.rtpd)
    for hub in ("TH_NP15_GEN-APND", "TH_SP15_GEN-APND"):
        rates["strict " + hub.split("_")[1]] = cems * (1 - s.shares(a.curtail, rt, hub)[0]["strict"])
    per = np.array([c["per"] for c in cal])
    month = np.array([c["month"] for c in cal])
    base = s.plants(2025, 5.0)["E"]
    print("rates:", list(rates), flush=True)
    for cap in (0.8, 1.2, 1.6):
        plant = replace(base, import_cap=cap, charge=cap * base.cop - base.demand)
        for window in (None, (9, 14), (8, 16), "energy only"):
            energy_only = window == "energy only"
            exempt = window not in (None, "energy only")
            for c in cal:
                c["midday"] = exempt and window[0] <= c["he"] - 1 < window[1]
            bill, _ = s.install(cal, 1.0, exempt)
            off = ft.run(replace(plant, store=0.0), per, month, rates, True, not energy_only)
            on = ft.run(plant, per, month, rates, True, not energy_only)
            for case in (off, on):
                direct = bill(case["e"], per, month, True, not energy_only)
                assert abs(direct - case["cost"]) < 1e-6 * case["cost"], (direct, case["cost"])
            added = np.clip(on["e"] - off["e"], 0.0, None)
            day = added.reshape(-1, 24).sum(0)
            in_sys = (added * (share["System"] > 0)).sum() / max(1e-9, added.sum()) * 100
            out = []
            for k in rates:
                ref = sum(off["ranges"][k]) / 2
                lo, hi = on["ranges"][k]
                out.append(f"{k} {(lo - ref) / ref * 100:+.2f}..{(hi - ref) / ref * 100:+.2f}")
            label = ("energy only" if energy_only else "no exemption" if window is None
                     else f"exempt {window[0]}-{window[1]} local")
            print(f"cap {cap} MW, {label}: saves {(1 - on['cost'] / off['cost']) * 100:.1f}%, "
                  f"extra {(on['e'].sum() / off['e'].sum() - 1) * 100:+.2f}%, peak {on['e'].max():.3f} MW, "
                  f"hours 7-15 PST {day[7:16].sum() / day.sum() * 100:.0f}%, sys-curtailed {in_sys:.0f}% | "
                  + "; ".join(out), flush=True)
    sizes(a, cal, cems, levels, per, month, base)
    if a.production:
        scarcity(a, cal, rates, share, per, month, base)


def changes(off, on, rates):
    out = []
    for k in rates:
        ref = sum(off["ranges"][k]) / 2
        lo, hi = on["ranges"][k]
        out.append(f"{k} {(lo - ref) / ref * 100:+.2f}..{(hi - ref) / ref * 100:+.2f}")
    return "; ".join(out)


def sizes(a, cal, cems, levels, per, month, base):
    """System curtailment counted only in intervals of at least 10 or 100 MW."""
    rates = {}
    for m in (0, 10, 100):
        sh = s.shares(a.curtail, minimum=m)[0]["System"]
        rates[f">={m} MW chg"], rates[f">={m} MW lvl"] = cems * (1 - sh), levels * (1 - sh)
        print(f"System curtailment of at least {m} MW: {sh.sum():.0f} hour-equivalents", flush=True)
    for label, demand, exempt, cap in (("all charges, 0.8 MW", True, False, 0.8),
                                       ("energy only, 0.8 MW", False, False, 0.8),
                                       ("exempt 9-14 local, 1.6 MW", True, True, 1.6)):
        for c in cal:
            c["midday"] = exempt and 9 <= c["he"] - 1 < 14
        s.install(cal, 1.0, exempt)
        plant = replace(base, import_cap=cap, charge=cap * base.cop - base.demand)
        off = ft.run(replace(plant, store=0.0), per, month, rates, True, demand)
        on = ft.run(plant, per, month, rates, True, demand)
        print(f"{label}: " + changes(off, on, rates), flush=True)


def scarcity(a, cal, rates, share, per, month, base):
    """Hourly energy prices plus a revenue-neutral adder on high-load hours.

    The adder is flat on the top 200 load or net-load hours, or proportional to
    net load above THRESHOLD or above zero, or to its square. The final
    evaluation of the VCE pilot (CA Energy Consulting, 17 April 2025) says AgFIT
    2.1 allocated capacity costs by a sigmoid with zero below a CAISO net load
    of about 28 GW, and AgFIT 1.0 and 2.0 quadratically; the sigmoid's
    parameters are not given. SCE's own dynamic rate pilot used a quadratic
    curve over the whole load curve, allocating capacity costs to hours by
    system net load.
    """
    load = production(a.production)
    _, price = s.install(cal, 1.0, False)
    demand_total = 0.4 * (12 * s.FACILITIES + 4 * s.SUMMER_ON + 8 * s.WINTER_MID)
    adder = demand_total / (0.4 * 200)
    print(f"scarcity adder ${adder:,.2f}/MWh on 200 hours replaces demand charges of "
          f"${demand_total:,.2f} for a constant 0.4 MW", flush=True)
    cases = []
    for key in ("Load", "Net Load"):
        top = np.argsort(-np.nan_to_num(load[key], nan=-np.inf))[:200]
        flag = np.zeros(8760, bool)
        flag[top] = True
        cases.append((f"top 200 {key} hours", f"{key} adder", flag, adder * flag))
    nl = load["Net Load"]
    print(f"net load: {np.isfinite(nl).sum()} hours, min {np.nanmin(nl):,.0f} MW, max {np.nanmax(nl):,.0f} MW, "
          f"{int((nl <= 0).sum())} hours at or below 0", flush=True)
    for thr in (THRESHOLD, 0):
        excess = np.where(np.isfinite(nl) & (nl > thr), nl - thr, 0.0)
        for k in (1, 2):
            w = excess ** k
            cases.append((f"net load above {thr:,} MW, weight (excess)^{k}",
                          f"Net load above {thr:,} MW, excess^{k} adder", w > 0, demand_total * w / (0.4 * w.sum())))
    midday = (np.arange(8760) % 24 >= 8) & (np.arange(8760) % 24 <= 15)
    for title, label, flag, add in cases:
        top = np.flatnonzero(flag)
        hrs = np.bincount(top % 24, minlength=24)
        if flag.sum() > 1000:
            print(f"{title}: {flag.sum()} hours, adder share in PST 8 a.m.-3 p.m. {add[midday].sum() / add.sum():.1%}, "
                  f"median adder there ${np.median(add[midday]):,.2f}/MWh against ${np.median(add[~midday]):,.2f} "
                  f"in other hours", flush=True)
        else:
            print(f"{title}: {flag.sum()} hours, PST hours {dict((h, int(n)) for h, n in enumerate(hrs) if n)}, "
                  f"months {dict(sorted((int(m), int((month[top] == m).sum())) for m in set(month[top])))}",
                  flush=True)
        p2 = price + add
        ft.build = lambda pl, per_, month_, energy, demand, p2=p2: (
            lambda m: (m, m.cost_vector(p2), 0))(ft.Model(pl, len(per_)))
        ft.bill = lambda e, per_, month_, energy=True, demand=True, p2=p2: ft.fsum(e * p2)
        for cap in (0.8, 1.6):
            plant = replace(base, import_cap=cap, charge=cap * base.cop - base.demand)
            off = ft.run(replace(plant, store=0.0), per, month, rates, True, False)
            on = ft.run(plant, per, month, rates, True, False)
            assert abs(off["cost"] - (ft.fsum(0.4 * price) + demand_total)) < 1e-6 * off["cost"]
            for case in (off, on):
                assert abs(ft.bill(case["e"], per, month) - case["cost"]) < 1e-6 * case["cost"]
            print(f"  {label}, cap {cap} MW: saves {(1 - on['cost'] / off['cost']) * 100:.1f}%, "
                  f"load in adder hours {off['e'][flag].sum():.1f} -> {on['e'][flag].sum():.1f} MWh, "
                  f"adder paid ${ft.fsum(off['e'] * add):,.0f} -> ${ft.fsum(on['e'] * add):,.0f} | "
                  + changes(off, on, rates), flush=True)


if __name__ == "__main__":
    main()
