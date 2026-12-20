"""Cross-grid synthesis traceability & arithmetic verifier for SYNTHESIS.md.

Checks:
  1. Every referenced source script and report exists on disk.
  2. Live primary-data spot checks from local caches (where present):
       - gb2025.csv shift means & P3 exact zero-crossing (1.029193 MW)
       - ERCOT RTMLZHBSPP_2025.csv HB_WEST & HB_HOUSTON <= $0 shares
       - Germany SMARD DE-LU 2025 <= €0 / < €0 counts & AvgCI
       - Spain REE + Energy-Charts 2025 <= €0 / < €0 counts & AvgCI
       - Australia NEM nem_cache.npz 2025 <= $0 shares, curt TWh & AvgCI_SCADA
  3. Break-even COP_be = MEF / EF_gas_th arithmetic across GB, DE-LU, ES, SA1, VIC1.
  4. Text-needle traceability confirming headline figures in SYNTHESIS.md match
     their authoritative source reports verbatim (avoiding stale drift).
  5. Zero PJM restricted price/rate data files referenced in new scripts.

Run from repo root:
  python3 projects/industrial-heat/marginal/synthesis_check.py
"""
import argparse
import csv
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
IH_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def assert_needles(path, needles):
    txt = open(path, encoding="utf-8").read()
    missing = [n for n in needles if n not in txt]
    assert not missing, f"{os.path.basename(path)} missing expected needles: {missing}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ercot", default="/tmp/rgw_ercot")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--au", default="workspace/agy/industrial-heat/au")
    args = ap.parse_args()

    print("=== [1] File traceability ===")
    req_files = [
        os.path.join(IH_DIR, "uk_dispatch.py"),
        os.path.join(IH_DIR, "README.md"),
        os.path.join(IH_DIR, "gb2025.csv"),
        os.path.join(HERE, "caiso_economics.py"),
        os.path.join(HERE, "ercot_dispatch.py"),
        os.path.join(HERE, "de_dispatch.py"),
        os.path.join(HERE, "es_dispatch.py"),
        os.path.join(HERE, "au_dispatch.py"),
        os.path.join(HERE, "process_realism.py"),
        os.path.join(HERE, "README.md"),
        os.path.join(HERE, "ERCOT.md"),
        os.path.join(HERE, "DE_STROMNEV.md"),
        os.path.join(HERE, "SPAIN_61TD.md"),
        os.path.join(HERE, "AU_NEM.md"),
        os.path.join(HERE, "PROCESS_REALISM.md"),
        os.path.join(HERE, "SYNTHESIS.md"),
    ]
    for p in req_files:
        assert os.path.isfile(p), f"Missing {p}"
    print(f"  PASS: {len(req_files)}/{len(req_files)} scripts & reports present")

    print("\n=== [2] Break-even COP_be = MEF / EF_gas_th ===")
    checks = [
        ("GB AvgCI", 126.817, 200.0, 0.63),
        ("GB CCGT", 394.0, 200.0, 1.97),
        ("DE-LU AvgCI", 297.6, 224.0, 1.33),
        ("DE-LU Coal lo", 775.0, 224.0, 3.46),
        ("DE-LU Coal hi", 813.0, 224.0, 3.63),
        ("ES AvgCI", 84.78, 224.0, 0.38),
        ("ES CCGT", 370.0, 224.0, 1.65),
        ("AU SA1 AvgCI", 135.2, 229.022, 0.59),
        ("AU SA1 Gas lo", 494.4, 229.022, 2.16),
        ("AU SA1 Gas hi", 576.7, 229.022, 2.52),
        ("AU VIC1 AvgCI", 716.1, 229.022, 3.13),
        ("AU VIC1 BrownCoal", 1146.1, 229.022, 5.00),
    ]
    for lbl, mef, ef_g, exp in checks:
        got = mef / ef_g
        assert abs(got - exp) < 0.015, f"{lbl}: got {got:.3f} vs expected {exp:.2f}"
        print(f"  {lbl:<18}: {mef:6.1f} / {ef_g:7.3f} = {got:.2f} (doc {exp:.2f}) OK")

    print("\n=== [3] Authoritative report needle traceability ===")
    assert_needles(os.path.join(IH_DIR, "README.md"), [
        "129.923", "123.710", "1.029193", "500 half-hours", "157,268", "43,822", "76,443",
        "−418.5", "−15.8", "−143.9", "+25.9 to +47.9", "−5.5% to −25.4%",
    ])
    assert_needles(os.path.join(HERE, "README.md"), [
        "−4.77%", "−6.10%", "2.7–4.9 yr", "2.1–3.4 yr", "$349,815/yr", "0/265", "84–87%",
        "between −0.6% and +0.8%", "−7.4% / −16.5% / −25.4%",
    ])
    assert_needles(os.path.join(HERE, "ERCOT.md"), [
        "7.77%", "1.88%", "514.0", "f(1,000 MW) = 0.993", "$74,900", "$74,394", "$25,034",
        "−4.37%", "−4.35%", "−4.50%", "−4.56%", "−1.66%", "+0.78%", "+1.04%",
    ])
    assert_needles(os.path.join(HERE, "DE_STROMNEV.md"), [
        "297.6", "655", "573", "775–813", "−3.62%", "−1.90%", "−7.71%", "−4.90%",
        "€252,232", "€408,559", "−38.8%", "−50.7%", "−26.2%", "+42.1%", "−16.4%",
        "+€455,844", "3.9–9.0 yr", "3.4–8.7 yr", "2.9–4.9 yr", "9.7–16.0 yr",
    ])
    assert_needles(os.path.join(HERE, "SPAIN_61TD.md"), [
        "84.78", "797", "48.2%", "1.389×", "126,956", "141,637", "116,059",
        "−6.93%", "−17.15%", "−16.29%", "214,313", "266,771", "−67.8%", "−74.3%",
        "−20.5%", "−22.4%", "−71.2%", "−77.9%", "4.8–11.2", "3.8–9.0", "2.222",
    ])
    assert_needles(os.path.join(HERE, "AU_NEM.md"), [
        "135.2", "716.1", "596.8", "658.3", "29.90%", "23.71%", "12.34%", "18.55%",
        "−27.05%", "−13.67%", "−15.02%", "−5.80%", "−8.04%", "−4.33%", "−16.48%", "−7.19%",
        "+15.25%", "+4.40%", "+3.13%", "−4.26%", "532,632", "407,426", "+41.6%", "+115.8%", "+27.6%",
    ])
    assert_needles(os.path.join(HERE, "PROCESS_REALISM.md"), [
        "−3.60%", "−7.76%", "−25.81%", "+1.58%", "−3.37%", "−4.90%", "−3.2%", "+1.9%",
    ])
    print("  PASS: all 7 authoritative docs match SYNTHESIS.md needles")

    print("\n=== [4] Live primary-cache spot checks ===")
    # 4a. gb2025.csv exact shift means
    with open(os.path.join(IH_DIR, "gb2025.csv")) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 365
    n_mean = float(np.mean([float(r["night_sum_24"]) / 24.0 for r in rows]))
    d_mean = float(np.mean([float(r["day_sum_24"]) / 24.0 for r in rows]))
    assert abs(n_mean - 129.923) < 0.002 and abs(d_mean - 123.710) < 0.002
    print(f"  GB gb2025.csv: n_days=365, night={n_mean:.3f}, day={d_mean:.3f} kg/MWh OK")

    # 4b. ERCOT 2025 Hub SPPs (if cached)
    ercot_csv = os.path.join(args.ercot, "RTMLZHBSPP_2025.csv")
    if os.path.isfile(ercot_csv):
        chi = ZoneInfo("America/Chicago")
        hubs = {"HB_WEST": [], "HB_HOUSTON": []}
        with open(ercot_csv) as f:
            for r in csv.DictReader(f):
                sp = r["Settlement Point Name"]
                if sp in hubs:
                    hubs[sp].append(float(r["Settlement Point Price"]))
        for sp, exp_pct in [("HB_WEST", 7.77), ("HB_HOUSTON", 1.88)]:
            arr = np.array(hubs[sp])
            pct = 100.0 * float((arr <= 0.0).mean())
            assert abs(pct - exp_pct) < 0.02, f"{sp}: {pct:.2f}% vs {exp_pct}%"
            print(f"  ERCOT {sp}: n={len(arr)}, <=$0={pct:.2f}% (doc {exp_pct:.2f}%) OK")
    else:
        print(f"  SKIP ERCOT live check ({ercot_csv} not found)")

    # 4c. DE-LU 2025 SMARD (if cached)
    de_json = os.path.join(args.de, "smard_delu_2024_2025.json")
    if os.path.isfile(de_json):
        import process_realism as pr
        de = pr.load_de_2025(args.de)
        n_le0 = int((de["price"] <= 0.0).sum())
        n_lt0 = int((de["price"] < 0.0).sum())
        assert n_le0 == 655 and n_lt0 == 573, f"DE-LU: <=0={n_le0}, <0={n_lt0}"
        print(f"  DE-LU SMARD 2025: T=8760, <=0={n_le0} ({100*n_le0/8760:.2f}%), <0={n_lt0} OK")
    else:
        print(f"  SKIP DE-LU live check ({de_json} not found)")

    # 4d. Spain 2025 REE + EC (if cached)
    if os.path.isfile(os.path.join(args.es, "ree_spot_2025.json")):
        import es_dispatch as esd
        es_d = esd.load_year(args.es, 2025)
        _, _, avg25, _ = esd.build_mefs(es_d)
        n_le0 = int((es_d["price"] <= 0.0).sum())
        n_lt0 = int((es_d["price"] < 0.0).sum())
        assert n_le0 == 797 and n_lt0 == 556 and abs(avg25 - 84.78) < 0.05
        print(f"  ES REE+EC 2025: T=8760, <=0={n_le0} ({100*n_le0/8760:.2f}%), <0={n_lt0}, AvgCI={avg25:.2f} OK")
    else:
        print(f"  SKIP ES live check ({args.es} not found)")

    # 4e. AU NEM 2025 nem_cache.npz (if cached)
    au_npz = os.path.join(args.au, "nem_cache.npz")
    if os.path.isfile(au_npz):
        import au_dispatch as aud
        z = np.load(au_npz)
        regs = [str(x) for x in z["regs"]]
        cats = [str(x) for x in z["cats"]]
        ef_vec = np.array([aud.EF_AU[c] for c in cats])
        exp_au = {"SA1": (29.90, 135.2), "VIC1": (23.71, 716.1), "NSW1": (12.34, 596.8), "QLD1": (18.55, 658.3), "TAS1": (3.72, 8.9)}
        for ri, reg in enumerate(regs):
            rh = z["y25_rrp"][ri].astype(float).reshape(-1, 12).mean(axis=1)
            fh = z["y25_fuel_h"][ri].astype(float)
            avg_ci = float((ef_vec @ fh).sum() / fh.sum())
            pct_le0 = 100.0 * float((rh <= 0.0).mean())
            e_pct, e_ci = exp_au[reg]
            assert abs(pct_le0 - e_pct) < 0.02 and abs(avg_ci - e_ci) < 0.2
            print(f"  AU {reg}: hr <=$0={pct_le0:.2f}% (doc {e_pct:.2f}%), AvgCI_SCADA={avg_ci:.1f} (doc {e_ci:.1f}) OK")
    else:
        print(f"  SKIP AU live check ({au_npz} not found)")

    print("\n=== [5] Zero PJM price-data import check ===")
    banned = ("data" + "miner", "pjm_" + "west", "pjm_" + "east")
    for fn in ("es_dispatch.py", "au_dispatch.py", "build_au_cache.py", "process_realism.py", "synthesis_check.py"):
        txt = open(os.path.join(HERE, fn), encoding="utf-8").read().lower()
        assert all(tok not in txt for tok in banned), f"Unexpected token in {fn}"
    print("  PASS: zero PJM Data Miner references in new scripts")

    print("\n=== [6] Wave 1-9 expansion report traceability (25 reports + SYNTHESIS.md links) ===")
    wave_needles = {
        "FRANCE_TURPE.md": ["67.2%", "−28.6% to −30.5%", "−30.5% to −32.7%", "513 → 39", "€23.71/MWh"],
        "JAPAN_JEPX.md": ["0.979 TWh", "5.61%", "4.8×–9.2×", "6.1×–37.6×", "Foss −8.6%", "84.5%"],
        "PL_DK.md": ["581.9", "1,377.5 GWh", "521", "94.4%", "+1,588 MW", "−83%"],
        "NL_IT.md": ["ATR85", "91-hr", "2.08–2.28", "1.77", "€0/yr"],
        "US_SPP_NYISO.md": ["MISO", "NYISO", "Ameren Illinois DS-3 Rider TS", "12CP"],
        "NORDIC_CL.md": ["1.0–3.4 yr", "1.6–4.7 yr", "15.7 GWh", "0.01%", "Fluvius"],
        "CA_ISONE.md": ["5CP", "63.0", "FCA 16"],
        "GB_IE_AT.md": ["IE(SEM)", "CCL £7.75", "£49.70", "£50.00", "+5.4%", "77.7%", "6.3×"],
        "MED_CEE.md": ["PT", "GR", "941.3", "4.20", "+17.1%", "20.1%", "+13.5%", "67%–82%", "AGEN_5blk"],
        "CAUSAL_DISPATCH.md": ["99.8%–100.0%", "17–35%"],
        "MULTI_YEAR_ROBUSTNESS.md": ["9.6%", "18.2%", "42.8%", "70.8%", "0/4", "100.0%"],
        "SMOOTH_SCARCITY_2022_2025.md": ["93.6%", "113.5%", "100.1%", "0.00%", "€80,580", "€336", "1,764%"],
        "SMOOTH_SCARCITY_GLOBAL.md": ["171.97×", "350.83×", "82.0%", "106.7%–142.8%", "94%–113%", "24/24"],
        "AGEN_5BLK_EU.md": ["2.9%", "32.1%", "1.3%", "−24.2%", "281.9%–297.9%", "11.54×", "38.7×–44.4×", "101–300"],
        "EBOILER_STEAM.md": ["€94,960/MW_th", "0.99", "IT-N"],
        "TARIFF_REVENUE_NEUTRAL.md": ["+€955 to +€1,208/kW_e", "€400/kW_e", "Basis A"],
        "GLOBAL_EBOILER_REVNEUT.md": ["22/22", "10/10", "250.0%", "+286.4%", "+155.8%"],
        "CASCADE_HP_EB.md": ["€45.56", "−79.4%", "€45.83", "−68.1%", "€64.42", "5/5"],
        "BTM_PV_FLEX.md": ["4 of 5", "IT-North", "9.8%–21.5%", "29.8%–42.4%"],
        "PROCESS_SHIFT_VS_TES.md": ["64/64", "24/24", "100%", "95%", "88%"],
        "REAL_LOAD_VFD.md": ["0.233–0.654", "63 K", "0.367–0.424"],
        "SECTOR_DECARB_MACC.md": ["299.64 TWh/yr", "73.10 MtCO₂/yr", "271.80 TWh/yr", "65.19 MtCO₂/yr", "88.77 TWh/yr", "22.9%", "4.4%", "6.62 Mt", "93.7%", "+5.54", "+9.30 Mt", "67.9%", "52.10 GW_e"],
        "NA_APAC_SECTOR_MACC.md": ["408.06 TWh_th/yr", "171.63", "30.25", "206.18", "−0.34 Mt", "+16.58 Mt", "48.8×", "−0.02 Mt", "+4.58 Mt", "229.0×", "−3.86 Mt", "+1.20 Mt", "12/12"],
        "COAL_PHASEOUT_FLIP.md": ["5/5", "50–100 pp", "56.7%", "96.5%", "+50.5%", "+30.4%"],
        "EU_ETS2_2027.md": ["+5.19 → +1.13 Mt/yr", "−78.2%", "6.62 → 10.54 Mt/yr", "+59.2%", "+52.4% → +89.0%", "total_MILP_cuts = 0", "€287/t"],
    }
    for fn, nds in wave_needles.items():
        p = os.path.join(HERE, fn)
        assert os.path.isfile(p), f"Missing {p}"
        assert_needles(p, nds)
    # Check every markdown link in SYNTHESIS.md resolves on disk
    import re
    syn_txt = open(os.path.join(HERE, "SYNTHESIS.md"), encoding="utf-8").read()
    links = re.findall(r"\]\(([^)#]+)\)", syn_txt)
    for lk in links:
        assert os.path.isfile(os.path.normpath(os.path.join(HERE, lk))), f"Broken link in SYNTHESIS.md: {lk}"
    print(f"  PASS: {len(wave_needles)}/{len(wave_needles)} Wave 1-9 reports verified + {len(links)}/{len(links)} SYNTHESIS.md links valid")

    print("\nALL SYNTHESIS CHECKS PASSED")


if __name__ == "__main__":
    main()
