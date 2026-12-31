"""Independent verification suite for projects/nitrogen-cycle/.

Verifies CODATA NH3 thermochemistry, Faraday charge & Li-NRR 4.28 V floor,
Gillespie-Beattie equilibrium monotonicity, 9/9 ERA5 JSON SHA-256 hashes,
all 7 result CSVs directly from disk, 2-stage green HB LP optimality /
component re-sum / BE_SMR / BE_COAL, cross-script green-HB premium alignment,
IPCC 2019 soil N mass balance (>=0 residual pool, <1e-12), and pollution
swapping sign checks.
"""

from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

from fetch_weather import CACHE_DIR
from nh3_synthesis import (
    E_MIN_LI_NRR_V,
    E_REV_DIRECT_NRR_V,
    FARADAY_KAH_PER_T_NH3,
    H2_KG_PER_T_NH3,
    LHV_NH3_MJ_KG,
    LHV_NH3_MWH_T,
    N_FRAC_NH3,
    hb_equilibrium_kp_kphi,
)
from soil_nue_model import (
    INTERVENTIONS,
    PB_NITROGEN_TG_YR,
    evaluate_portfolio,
    load_lp_green_hb_premium,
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
    man_p = Path(__file__).parent / "data" / "weather_manifest.csv"

    # 1. Exact CODATA NH3 thermochemistry & Faraday identities
    check(abs(N_FRAC_NH3 - 0.8224468) < 1e-6, "N fraction in NH3 mismatch")
    check(177.5 < H2_KG_PER_T_NH3 < 177.6, f"Stoich H2/t NH3={H2_KG_PER_T_NH3:.3f}")
    check(18.59 < LHV_NH3_MJ_KG < 18.61, f"LHV NH3={LHV_NH3_MJ_KG:.4f} MJ/kg")
    check(5.16 < LHV_NH3_MWH_T < 5.18, f"LHV NH3={LHV_NH3_MWH_T:.4f} MWh/t")
    check(4720.0 < FARADAY_KAH_PER_T_NH3 < 4722.0, f"Faraday kAh/t={FARADAY_KAH_PER_T_NH3:.2f}")
    check(1.16 < E_REV_DIRECT_NRR_V < 1.18, f"Direct NRR E_rev={E_REV_DIRECT_NRR_V:.4f} V")
    check(4.27 < E_MIN_LI_NRR_V < 4.29, f"Li-NRR E_min={E_MIN_LI_NRR_V:.4f} V")
    li_mwh_floor = FARADAY_KAH_PER_T_NH3 * E_MIN_LI_NRR_V / 1000.0
    check(20.1 < li_mwh_floor < 20.3, f"Li-NRR floor={li_mwh_floor:.2f} MWh/t")

    # 2. Gillespie-Beattie equilibrium monotonicity (fixed T^-2 Cp polynomial!)
    _, kp100, x100 = hb_equilibrium_kp_kphi(723.15, 100.0)
    _, kp200, x200 = hb_equilibrium_kp_kphi(723.15, 200.0)
    _, kp300, x300 = hb_equilibrium_kp_kphi(723.15, 300.0)
    _, _, x_hot = hb_equilibrium_kp_kphi(823.15, 200.0)
    check(x100 < x200 < x300, f"Pressure monotonicity failed: {x100:.3f}, {x200:.3f}, {x300:.3f}")
    check(kp100 > kp200 > kp300, "K_phi must fall with rising pressure")
    check(x_hot < x200, "Temperature monotonicity failed (exothermic synthesis)")

    # 3. Weather manifest completeness & SHA-256 verification (9/9)
    check(man_p.exists(), "Missing data/weather_manifest.csv")
    if man_p.exists():
        with man_p.open() as f:
            mrows = list(csv.DictReader(f))
        check(len(mrows) == 9, f"Expected 9 weather manifest entries, got {len(mrows)}")
        for r in mrows:
            check(int(r["nulls"]) == 0, f"Null weather values in {r['file']}")
            exp_h = 8760 if r["window"] == "2023" else 43824
            check(int(r["hours"]) == exp_h, f"Unexpected hour count in {r['file']}: {r['hours']}")
            jp = CACHE_DIR / r["file"]
            check(jp.exists(), f"Missing cached weather JSON: {jp}")
            if jp.exists():
                digest = hashlib.sha256(jp.read_bytes()).hexdigest()
                check(digest == r["sha256"], f"SHA-256 mismatch on {r['file']}")

    # 4. Verify all 7 CSVs exist and parse cleanly
    csv_names = (
        "nh3_thermo.csv",
        "nh3_pathways.csv",
        "linrr_frontier.csv",
        "nh3_dispatch_lp.csv",
        "soil_crops.csv",
        "soil_interventions.csv",
        "nitrogen_global_ledger.csv",
    )
    for fn in csv_names:
        p = res_dir / fn
        check(p.exists() and p.stat().st_size > 100, f"Missing/empty CSV: {fn}")

    # 4a. nh3_thermo.csv check
    with (res_dir / "nh3_thermo.csv").open() as f:
        th_rows = list(csv.DictReader(f))
    check(len(th_rows) == 20, f"Expected 20 thermo rows, got {len(th_rows)}")

    # 4b. nh3_pathways.csv internal cost sum & SMR/COAL reference
    with (res_dir / "nh3_pathways.csv").open() as f:
        pw_rows = {r["pathway"]: r for r in csv.DictReader(f)}
    for k, r in pw_rows.items():
        s = float(r["capex_usd_t"]) + float(r["elec_usd_t"]) + float(r["fuel_usd_t"]) + float(r["fom_usd_t"])
        check(abs(s - float(r["total_usd_t_nh3"])) <= 0.02, f"Pathway cost sum mismatch: {k}")
    smr_usd = float(pw_rows["SMR_HB"]["total_usd_t_nh3"])
    coal_usd = float(pw_rows["COAL_HB"]["total_usd_t_nh3"])
    check(float(pw_rows["LI_NRR_THERMO_FLOOR"]["elec_mwh_t"]) > 2.0 * float(pw_rows["GREEN_HB_2035"]["elec_mwh_t"]),
          "Li-NRR floor must exceed 2x GREEN_HB_2035 electricity")

    # 4c. linrr_frontier.csv count
    with (res_dir / "linrr_frontier.csv").open() as f:
        fr_rows = list(csv.DictReader(f))
    hits_50 = [r for r in fr_rows if float(r["elec_usd_mwh"]) == 50.0 and r["beats_green_hb_2035"] == "True"]
    check(len(hits_50) == 3, f"Expected 3/28 direct-NRR beats at $50/MWh, got {len(hits_50)}")

    # 5. LP optimality, component re-sum, BE_SMR/BE_COAL, matched 12h refs, and ablations
    with (res_dir / "nh3_dispatch_lp.csv").open() as f:
        lrows = list(csv.DictReader(f))
    check(len(lrows) == 34, f"Expected 34 LP rows (incl. 2 matched 12h refs), got {len(lrows)}")
    for r in lrows:
        check(r["status"] == "optimal", f"Non-optimal LP: {r['site']} {r['mode']}")
        tot = float(r["total_usd_t_nh3"])
        resum = (
            float(r["pv_usd_t"]) + float(r["wd_usd_t"]) + float(r["bess_usd_t"])
            + float(r["el_usd_t"]) + float(r["h2s_usd_t"]) + float(r["hb_usd_t"])
            + float(r["nh3s_usd_t"]) + float(r["hb_fom_usd_t"])
        )
        check(abs(resum - tot) <= 0.03, f"LP re-sum mismatch {r['site']} {r['mode']}")
        exp_be_smr = max(0.0, (tot - smr_usd) / 1.90)
        exp_be_coal = max(0.0, (tot - coal_usd) / 4.00)
        check(abs(exp_be_smr - float(r["co2_be_smr"])) <= 0.15, f"BE_SMR mismatch {r['site']} {r['mode']}")
        check(abs(exp_be_coal - float(r["co2_be_coal"])) <= 0.15, f"BE_COAL mismatch {r['site']} {r['mode']}")
        check(0.0 <= float(r["curt_and_loss_pct"]) <= 80.0, f"Curtailment out of range {r['site']} {r['mode']}")
        check(15.0 <= float(r["lcoe_eff_usd_mwh"]) <= 120.0, f"LCOE_eff out of range {r['site']} {r['mode']}")
    for site in ("pilbara", "west_texas", "sweden_se1", "gujarat"):
        sub = {r["mode"]: float(r["total_usd_t_nh3"]) for r in lrows if r["site"] == site and r["year"] == "2035"}
        check(sub["FLEX_HB_TANK"] <= sub["RIGID_HB_TANK"] + 0.05, f"Flex must beat rigid at {site}")
        check(sub["FLEX_HB_CAVERN"] <= sub["FLEX_HB_TANK"] + 0.05, f"Cavern must beat tank at {site}")
        check(sub["FLEX_HB_TANK"] <= sub["NO_NH3_TANK"] + 0.05, f"NH3 tank must beat no-tank at {site}")
    modes_present = {r["mode"] for r in lrows}
    check("FLEX_HB_TANK_12H" in modes_present and "FLEX_HB_TANK_5YR" in modes_present,
          "Missing matched 12h 1yr / 5yr comparison rows")

    # 6. Cross-script green-HB premium alignment & soil CSVs directly from disk
    wt_gap, firm_gap = load_lp_green_hb_premium()
    wt_lp = [r for r in lrows if r["site"] == "west_texas" and r["year"] == "2035" and r["mode"] == "FLEX_HB_TANK"][0]
    check(abs(wt_gap - (float(wt_lp["total_usd_t_nh3"]) - smr_usd)) < 0.05, "Cross-script WT green-HB gap mismatch")

    with (res_dir / "soil_crops.csv").open() as f:
        crows = list(csv.DictReader(f))
    check(abs(sum(float(r["synth_n_tg"]) for r in crows) - 110.0) < 1e-6, "Crop synth N != 110 Tg")
    check(abs(sum(float(r["harvest_n_tg"]) for r in crows) - 103.0) < 1e-6, "Crop harvest N != 103 Tg")

    with (res_dir / "soil_interventions.csv").open() as f:
        srows = {r["intervention"]: r for r in csv.DictReader(f)}
    for name, r in srows.items():
        check(float(r["mass_err_tg"]) < 1e-12, f"Soil CSV N mass error in {name}")
        check(float(r["n2_and_soil_pool_tg"]) >= 0.0, f"Negative residual N pool in {name}")
        check(abs(float(r["harvest_n_tg"]) - 103.0) < 1e-9, f"Harvest not constant in {name}")
        pb_exp = float(r["synth_n_tg"]) + float(r["bnf_n_tg"])
        check(abs(pb_exp - float(r["pb_control_tg_yr"])) < 0.02, f"PB control mismatch in {name}")
    bau = srows["BAU_BASELINE"]
    ghb = srows["GREEN_HB_ONLY"]
    ni = srows["NI_ONLY_SWAP_TRAP"]
    dual = srows["DUAL_INHIBITOR"]
    full = srows["FULL_COUPLED_STACK"]
    check(abs(float(ghb["no3_leach_tg"]) - float(bau["no3_leach_tg"])) < 1e-9, "Green HB alone must not cut leaching")
    check(abs(float(ghb["nh3_vol_tg"]) - float(bau["nh3_vol_tg"])) < 1e-9, "Green HB alone must not cut NH3")
    check(float(ni["nh3_vol_tg"]) > float(bau["nh3_vol_tg"]), "NI-only must increase NH3 (pollution swap)")
    check(float(ni["n2o_dir_tg_n"]) < float(bau["n2o_dir_tg_n"]), "NI-only must reduce direct N2O")
    check(float(dual["nh3_vol_tg"]) < float(bau["nh3_vol_tg"]), "Dual inhibitor must cure NH3 swap")
    check(float(full["pb_control_tg_yr"]) < float(bau["pb_control_tg_yr"]), "Full stack must reduce PB transgression")
    check(abs(float(full["green_hb_prem_usd_t_nh3"]) - wt_gap) < 0.05, "Soil base green-HB premium != LP WT 2035 gap")
    check(PB_NITROGEN_TG_YR == 62.0, "Richardson et al. 2023 PB must be 62 Tg N/yr")

    # 7. Ledger CSV check (31 yrs inclusive, linear ramp)
    with (res_dir / "nitrogen_global_ledger.csv").open() as f:
        grows = {r["scenario"]: r for r in csv.DictReader(f)}
    check(abs(float(grows["BAU_BASELINE"]["cum_2030_2060_gt_co2e"]) - 31.0 * float(bau["gt_total_co2e_yr"])) <= 0.1,
          "BAU 31-yr cumulative mismatch")
    check(abs(float(grows["BAU_BASELINE"]["avoided_vs_bau_gt_co2e"])) < 1e-6, "BAU avoided must be 0")
    check(abs(float(grows["FULL_COUPLED_STACK"]["em_2050_gt_yr"]) - float(full["gt_total_co2e_yr"])) <= 0.005,
          "Ledger FULL_COUPLED_STACK 2050 mismatch vs soil CSV")

    print(f"\nSUMMARY: {CHECKS - len(FAILS)} / {CHECKS} checks passed, {len(FAILS)} failures.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
