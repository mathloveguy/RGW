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

Run from the repository root:
    python3 projects/industrial-heat/marginal/sce_design.py --cache CAMBIUM_DIR \
        --campd emissions-hourly-2025-ca.csv --tmax la_tmax.csv \
        --curtail production-and-curtailments-data-june-december-2025.xlsx \
        --rtpd caiso_rtpd_2025.csv
"""
import argparse
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sce_rtp as s  # noqa: E402
from caiso_rtpd import fetch  # noqa: E402
from storage import replace  # noqa: E402

ft = s.ft


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--tmax", required=True)
    ap.add_argument("--curtail", required=True)
    ap.add_argument("--rtpd", required=True)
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


if __name__ == "__main__":
    main()
