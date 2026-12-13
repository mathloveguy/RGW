"""Import-capacity sweep on PG&E's B-20, standard schedule and Option S.

Companion to sce_design.py. Plant E is run with import capacities of 0.8 (the
base case), 1.2 and 1.6 MW_e and a charge rate of capacity x COP minus heat
demand. Option S exempts 9 a.m.-2 p.m. from one of its two monthly charges on
maximum demand; the other still covers every hour. Scoring is as in
sce_design.py: Cambium's SRMER, CEMS changes and levels with system
curtailment as zero, and CEMS changes with curtailment counted only where the
15-minute hub price was at or below $0. The heat pump's capital cost is not
counted.

Run from the repository root:
    python3 projects/industrial-heat/marginal/pge_design.py --cache CAMBIUM_DIR \
        --campd emissions-hourly-2025-ca.csv \
        --curtail production-and-curtailments-data-june-december-2025.xlsx \
        --rtpd caiso_rtpd_2025.csv
"""
import argparse
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pge_tariff as g  # noqa: E402
from caiso_rtpd import fetch  # noqa: E402
from storage import replace  # noqa: E402

ft = g.ft


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--curtail", required=True)
    ap.add_argument("--rtpd", required=True)
    a = ap.parse_args()
    share, _ = g.shares(a.curtail)
    tot, _, _ = g.read_campd(a.campd, {})
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    cems, levels = g.hourly(g.marginal_table(series, 0, 0)), g.hourly(g.level_table(tot))
    rates = {"srmer": g.weekdays(g.load(a.cache, "CAISO", 2025, "srmer_co2e")),
             "sys chg": cems * (1 - share["System"]), "sys lvl": levels * (1 - share["System"])}
    rt = fetch(a.rtpd)
    for hub in ("TH_NP15_GEN-APND", "TH_SP15_GEN-APND"):
        rates["strict " + hub.split("_")[1]] = cems * (1 - g.shares(a.curtail, rt, hub)[0]["strict"])
    per, month, _, _ = g.periods()
    base = g.plants(2025, 5.0)["E"]
    for cap in (0.8, 1.2, 1.6):
        plant = replace(base, import_cap=cap, charge=cap * base.cop - base.demand)
        for label, option, demand in (("standard", "standard", True), ("Option S", "S", True),
                                      ("Option S energy only", "S", False)):
            bill = g.install(option, 1.0)
            off = ft.run(replace(plant, store=0.0), per, month, rates, True, demand)
            on = ft.run(plant, per, month, rates, True, demand)
            for case in (off, on):
                direct = bill(case["e"], per, month, True, demand)
                assert abs(direct - case["cost"]) < 1e-6 * case["cost"], (direct, case["cost"])
            added = np.clip(on["e"] - off["e"], 0.0, None)
            in_sys = (added * (share["System"] > 0)).sum() / max(1e-9, added.sum()) * 100
            out = []
            for k in rates:
                ref = sum(off["ranges"][k]) / 2
                lo, hi = on["ranges"][k]
                out.append(f"{k} {(lo - ref) / ref * 100:+.2f}..{(hi - ref) / ref * 100:+.2f}")
            print(f"cap {cap} MW, {label}: saves {(1 - on['cost'] / off['cost']) * 100:.1f}%, "
                  f"extra {(on['e'].sum() / off['e'].sum() - 1) * 100:+.2f}%, peak {on['e'].max():.3f} MW, "
                  f"sys-curtailed {in_sys:.0f}% | " + "; ".join(out), flush=True)


if __name__ == "__main__":
    main()
