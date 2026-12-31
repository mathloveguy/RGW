"""Independent verification suite for projects/primary-cement/.

Verifies NIST/Robie-Hemingway stoichiometry, Faraday charge closure,
gigatonne co-product market ceilings, HiGHS LP itemized cost identities,
silo storage ablation value, and 2030-2060 global CO2 ledger consistency.
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

from cement_chem import (
    AL2O3_FROM_ANORTH_T_T,
    ANORTH_T_T_CEM,
    FARADAY,
    FARADAY_KAH_T_ECEM,
    GLOBAL_ALUMINA_MT_YR,
    GLOBAL_CEMENT_MT_YR,
    GLOBAL_WOLLASTONITE_PROD_MT_YR,
    H2_KG_T_ECEM,
    M_AL2O3,
    M_ANORTH,
    M_CAO,
    M_CAOH2,
    M_CO2,
    M_H2,
    M_O2,
    M_SIO2,
    O2_KG_T_ECEM,
    PATHWAYS,
    PROC_CO2_PER_CLINKER,
    WOLL_T_T_ECEM,
    compute_reactions,
    crf,
)

CHECKS = 0
FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print(f"FAIL: {msg}")


def main() -> int:
    res_dir = Path(__file__).parent / "results"

    # 1. Exact reaction thermochemistry
    th = compute_reactions()
    check(177.0 < th["limestone_calcination"]["dH_kJ_mol"] < 180.0, "CaCO3 dH unexpected")
    check(abs(th["limestone_calcination"]["co2_kg_per_kg_cao"] - M_CO2 / M_CAO) < 1e-12, "CO2/CaO ratio")
    check(1.225 < th["water_electrolysis_2e"]["e_rev_v"] < 1.233, "H2O E_rev != 1.229 V")
    check(1.478 < th["water_electrolysis_2e"]["e_tn_v"] < 1.485, "H2O E_tn != 1.481 V")
    check(-180.0 < th["forsterite_carbonation"]["dH_kJ_mol"] < -175.0,
          f"Forsterite carbonation dH={th['forsterite_carbonation']['dH_kJ_mol']:.2f} should match USGS Bull. 2131 ~-177.28 kJ/mol")

    # 2. Mass balance closure checks
    # Wollastonite: CaSiO3 + H2O -> Ca(OH)2 + SiO2
    ca_kmol = (0.55 / M_CAO) * 1000.0
    check(abs(WOLL_T_T_ECEM + ca_kmol * 18.0153 / 1000.0 - (ca_kmol * M_CAOH2 / 1000.0 + ca_kmol * M_SIO2 / 1000.0)) < 1e-9,
          "Wollastonite mass balance closure failed")
    # Faraday exact H2/O2 stoichiometry (2 mol e- -> 1 mol H2 + 0.5 mol O2)
    check(abs(O2_KG_T_ECEM / H2_KG_T_ECEM - (0.5 * M_O2 / M_H2)) < 1e-9, "O2/H2 mass ratio mismatch")
    faraday_chk = (H2_KG_T_ECEM / M_H2) * 2.0 * FARADAY / 3.6e3
    check(abs(faraday_chk - FARADAY_KAH_T_ECEM) < 1e-9, "Faraday charge vs H2 yield mismatch")
    # Anorthite mass closure: CaAl2Si2O8 -> CaO + Al2O3 + 2 SiO2 (gross oxides)
    cao_from_an = 0.91 * 0.65
    al2o3_gross = (cao_from_an / M_CAO) * M_AL2O3
    sio2_gross = 2.0 * (cao_from_an / M_CAO) * M_SIO2
    check(abs(ANORTH_T_T_CEM - (cao_from_an + al2o3_gross + sio2_gross)) < 1e-6,
          "Anorthite oxide mass closure failed")
    # Process CO2 per t clinker ~ 510 kg CO2/t clinker
    check(505.0 < PROC_CO2_PER_CLINKER < 515.0, f"PROC_CO2_PER_CLINKER={PROC_CO2_PER_CLINKER:.1f}")

    # 3. Supply / co-product caps (net of internal OPC clinker Al2O3 = 0.048 t/t)
    an_net_al2o3 = AL2O3_FROM_ANORTH_T_T - 0.048
    an_cap = PATHWAYS["ANORTHITE_REFINERY"].coprod_market_cap_mt_yr
    check(abs(an_cap - GLOBAL_ALUMINA_MT_YR / an_net_al2o3) < 0.2, "Anorthite net Al2O3 cap mismatch")
    check(an_cap / GLOBAL_CEMENT_MT_YR < 0.04, "Anorthite standalone cap must be <4% global cement")
    woll_cap = PATHWAYS["E_SILICATE_WOLL"].raw_supply_mt_yr
    check(woll_cap < 2.0, "Current wollastonite production cap must be <2 Mt/yr")
    check(PATHWAYS["E_KILN_OPC"].process_co2_kg_t > 450.0, "E-kiln still emits CaCO3 calcination CO2")
    check(PATHWAYS["MG_SILICATE_CARBONATE"].mineral_co2_uptake_kg_t < -200.0, "Mg-carbonate uptake check")

    # 4. CSV checks
    for fn in (
        "cement_thermochemistry.csv",
        "cement_pathways.csv",
        "cement_coproduct_sensitivity.csv",
        "cement_frontier.csv",
        "cement_global_ledger.csv",
        "cement_dispatch_lp.csv",
    ):
        p = res_dir / fn
        check(p.exists() and p.stat().st_size > 100, f"Missing/empty CSV: {fn}")

    # 5. Check LP itemized cost identity & silo-value ablation
    lp_p = res_dir / "cement_dispatch_lp.csv"
    if lp_p.exists():
        with lp_p.open() as f:
            lrows = list(csv.DictReader(f))
        check(len(lrows) >= 43, f"Expected >=43 LP solves, got {len(lrows)}")
        max_err = max(float(r["identity_err_usd_t"]) for r in lrows)
        check(max_err < 0.01, f"Max LP itemized identity error {max_err:.5f} >= $0.01/t")
        # Independent component re-sum check (6 rounded 2-decimal fields -> <=$0.03/t)
        max_resum = max(
            abs(
                float(r["pv_usd_t"]) + float(r["wd_usd_t"]) + float(r["bess_usd_t"])
                + float(r["cell_usd_t"]) + float(r["silo_usd_t"]) + float(r["fixed_opex_usd_t"])
                - float(r["total_usd_t_cement"])
            )
            for r in lrows
        )
        check(max_resum <= 0.03, f"Max LP component re-sum error {max_resum:.4f} > $0.03/t")
        modes = {r["mode"] for r in lrows}
        check({"SILO_FLEX_12H", "SILO_FLEX_5YR", "SILO_FLEX_FE75"}.issubset(modes),
              f"Missing Wave 2 LP modes: {modes}")
        for r in lrows:
            check(r["status"] == "optimal", f"Non-optimal LP: {r['site']} {r['pathway']}")
        # FE=0.75 must strictly cost more than ideal FE=1.00
        for site in ("pilbara", "west_texas", "sweden_se1"):
            fe1 = [r for r in lrows if r["site"] == site and r["year"] == "2035" and r["pathway"] == "E_SILICATE_WOLL" and r["mode"] == "SILO_FLEX"][0]
            fe75 = [r for r in lrows if r["site"] == site and r["year"] == "2035" and r["pathway"] == "E_SILICATE_WOLL" and r["mode"] == "SILO_FLEX_FE75"][0]
            check(float(fe75["total_usd_t_cement"]) > float(fe1["total_usd_t_cement"]) + 10.0,
                  f"FE75 must add >$10/t at {site}")
        # Silo buffering must beat NO_SILO in every tested site
        for site in ("pilbara", "sweden_se1", "west_texas"):
            s_flex = [r for r in lrows if r["site"] == site and r["year"] == "2035" and r["pathway"] == "E_SILICATE_WOLL" and r["mode"] == "SILO_FLEX"][0]
            s_no = [r for r in lrows if r["site"] == site and r["year"] == "2035" and r["pathway"] == "E_SILICATE_WOLL" and r["mode"] == "NO_SILO_FLEX"][0]
            check(float(s_flex["total_usd_t_cement"]) <= float(s_no["total_usd_t_cement"]) + 0.05,
                  f"Silo flex must beat NO_SILO at {site}")

    # 6. Check global ledger consistency
    led_p = res_dir / "cement_global_ledger.csv"
    if led_p.exists():
        with led_p.open() as f:
            grows = list(csv.DictReader(f))
        bau = [r for r in grows if r["scenario"] == "BAU_AVG_074"][0]
        full = [r for r in grows if r["scenario"] == "FULL_NON_CCS_STACK"][0]
        niche = [r for r in grows if r["scenario"] == "NICHE_ONLY_WOLL_ANORTH_SLAG"][0]
        check(float(full["avoided_vs_bau_gt_co2"]) > 3.0 * float(niche["avoided_vs_bau_gt_co2"]),
              "Full non-CCS stack must vastly beat niche-only supply cap")
        check(abs(float(bau["avoided_vs_bau_gt_co2"])) < 1e-6, "BAU avoided CO2 must be 0")

    print(f"\nSUMMARY: {CHECKS - len(FAILS)} / {CHECKS} checks passed, {len(FAILS)} failures.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
