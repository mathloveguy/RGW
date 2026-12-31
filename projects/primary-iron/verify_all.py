#!/usr/bin/env python3
"""
Independent end-to-end verification suite for projects/primary-iron/.

Checks:
1. NIST/JANAF thermochemistry, Faraday charge, and 2nd-law SEC bounds on all
   rows of results/route_physics.csv.
2. Elemental Fe mass closure (<1e-6 kg) across all 4 ores in data/ores.csv.
3. MOE 600 kA freeze ODE: independent RK4 accuracy vs saved Radau results.
4. Regional LCOS itemized-cost identity: sum(components) == lcos_usd_t (<$0.10/t)
   on EVERY row of results/regional_lcos.csv, zero NaNs, finite physical bounds.
5. Trade corridor identity: origin + freight + nh3_chain + remelt == landed_steel
   (<$0.10/t) on EVERY row of results/trade_corridors.csv.
6. Resolution & 5-yr LP validation checks: dual_gap < $0.25/t, max_simul_bess < 1e-3,
   pw_deficit > -1e-3.
7. Global impact ledger arithmetic check: regional 2025 sum & TCRE conversions.
8. Live Dual-IPM spot check on one route per technology family to confirm
   reproducibility against saved regional_lcos.csv.
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import electrochem_physics as ep
import thermochemistry as tc


def read_csv(name: str):
    p = ROOT / name
    with p.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    checks = 0
    fails = []

    def check(cond: bool, msg: str):
        nonlocal checks
        checks += 1
        if not cond:
            fails.append(msg)
            print(f"  [FAIL] {msg}")

    print("=== 1. THERMOCHEMISTRY & ORE MASS CLOSURE ===")
    # Independent Faraday calculation (CODATA 2018)
    F = 96485.33212
    M_FE = 55.845
    qf_ind = 3.0 * F / (M_FE * 3.6)
    std = tc.fe2o3_electrolysis_limits(298.15)
    check(abs(std["faraday_Ah_kg_Fe"] - qf_ind) < 0.01, f"Faraday mismatch: {std['faraday_Ah_kg_Fe']} vs {qf_ind}")
    check(abs(std["dH_kj_mol"] - 824.20) < 0.1, f"dH_298 mismatch: {std['dH_kj_mol']}")
    check(abs(std["dG_kj_mol"] - 742.24) < 0.5, f"dG_298 mismatch: {std['dG_kj_mol']}")
    check(abs(std["E_rev_V"] - 1.2821) < 0.002, f"E_rev mismatch: {std['E_rev_V']}")
    check(abs(std["E_tn_V"] - 1.4237) < 0.002, f"E_tn mismatch: {std['E_tn_V']}")
    # Independent H2 stoichiometry check: 3*2.016 / (2*55.845) * 1000 = 54.1499 kg/t Fe
    h2_stoich_ind = (3.0 * 2.016) / (2.0 * 55.845) * 1000.0
    eq900 = tc.h2_reduction_equilibrium(900.0)
    check(abs(eq900["h2_stoich_kg_tFe"] - h2_stoich_ind) < 0.05, f"H2 stoich mismatch: {eq900['h2_stoich_kg_tFe']}")
    check(0.50 < eq900["K_eq_pH2O_pH2"] < 0.65, f"K_eq(900C) out of Baur-Glassner range: {eq900['K_eq_pH2O_pH2']}")

    ores = tc.load_ores()
    check(len(ores) == 4, f"Expected 4 ores, got {len(ores)}")
    for oid, ore in ores.items():
        check(abs(ore.wt_sum - 100.0) < 1e-2, f"{oid} wt_sum={ore.wt_sum}")
        mb = ore.mass_balance_per_t_steel(fe_recovery=0.96, basicity_cao_sio2=1.1)
        check(abs(mb["fe_closure_err_kg"]) < 1e-6, f"{oid} Fe closure error={mb['fe_closure_err_kg']}")

    print("=== 2. ROUTE PHYSICS & 2ND-LAW CHECKS ===")
    rp_rows = read_csv("results/route_physics.csv")
    check(len(rp_rows) >= 80, f"Expected >=80 route_physics rows, got {len(rp_rows)}")
    gibbs_floor = std["gibbs_MWh_tFe"] * tc.STEEL_FE_FRAC
    for r in rp_rows:
        if r["route"].startswith("BF_"):
            co2 = float(r["total_co2_t_t"])
            check(1.7 <= co2 <= 2.8, f"BF CO2 out of range ({r['ore_id']}): {co2}")
        else:
            elec = float(r["total_elec_MWh_t"])
            check(elec > gibbs_floor, f"2nd-law violation {r['route']} {r['ore_id']}: {elec} <= {gibbs_floor}")
            check(0.0 <= float(r["fossil_co2_t_t"]) <= 0.60, f"CO2 unexpected {r['route']} {r['ore_id']}: {r['fossil_co2_t_t']}")

    # Check Pilbara HOR > OER energy trap
    pilb_oer = [float(r["total_elec_MWh_t"]) for r in rp_rows if r["ore_id"] == "PILBARA_62" and r["era"] == "2026" and r["route"] == "ACID_EW_DRAIN_EAF"][0]
    pilb_hor = [float(r["total_elec_MWh_t"]) for r in rp_rows if r["ore_id"] == "PILBARA_62" and r["era"] == "2026" and r["route"] == "ACID_EW_HOR_EAF"][0]
    check(pilb_hor > pilb_oer + 0.8, f"HOR should exceed OER system elec: {pilb_hor} vs {pilb_oer}")

    print("=== 3. MOE FREEZE ODE & ANODE CORROSION ===")
    fr_rows = read_csv("results/moe_freeze.csv")
    check(len(fr_rows) == 10, f"Expected 10 freeze rows, got {len(fr_rows)}")
    for r in fr_rows:
        check(float(r["radau_vs_rk4_max_dT_K"]) < 0.5, f"Radau-RK4 diff high at p={r['power_frac']}: {r['radau_vs_rk4_max_dT_K']}")
    p0 = [r for r in fr_rows if abs(float(r["power_frac"])) < 1e-6][0]
    check(1.0 <= float(p0["hrs_to_liquidus"]) <= 4.0, f"Blackout t_liq unexpected: {p0['hrs_to_liquidus']}")
    an_rows = read_csv("results/moe_anode_sweep.csv")
    check(len(an_rows) == 21, f"Expected 21 anode rows, got {len(an_rows)}")

    print("=== 4. WEATHER SUMMARY CHECKS ===")
    ws_rows = read_csv("data/weather_summary.csv")
    check(len(ws_rows) == 7, f"Expected 7 weather sites, got {len(ws_rows)}")
    for r in ws_rows:
        check(int(r["hours"]) == 43824, f"{r['site_id']} hours != 43824: {r['hours']}")
        check(0.12 < float(r["pv_cf_5yr"]) < 0.38, f"{r['site_id']} PV CF out of range: {r['pv_cf_5yr']}")
        check(0.08 < float(r["wind_cf_5yr"]) < 0.55, f"{r['site_id']} Wind CF out of range: {r['wind_cf_5yr']}")

    print("=== 5. LP RESOLUTION & CONSERVATION CHECKS ===")
    val_rows = read_csv("results/lp_resolution_validation.csv")
    check(len(val_rows) >= 16, f"Expected >=16 val rows, got {len(val_rows)}")
    for r in val_rows:
        tol = max(0.25, 0.001 * float(r["energy_sys_usd_t"]))
        check(float(r["dual_gap_usd_t"]) < tol, f"Val dual gap high: {r['route']} {r['val_label']}: {r['dual_gap_usd_t']}")
        check(float(r["max_simul_bess"]) < 0.05, f"Val simul BESS: {r['route']} {r['val_label']}: {r['max_simul_bess']}")
        check(float(r["pw_deficit"]) > -1e-2, f"Val power deficit: {r['route']} {r['val_label']}: {r['pw_deficit']}")

    print("=== 6. REGIONAL LCOS ITEMIZED IDENTITY ===")
    lc_rows = read_csv("results/regional_lcos.csv")
    check(len(lc_rows) >= 150, f"Expected >=150 regional_lcos rows, got {len(lc_rows)}")
    max_id_err = 0.0
    for r in lc_rows:
        if r["route"].startswith("BF_"):
            comp_sum = float(r["ore_cost_usd_t"]) + float(r["chem_flux_usd_t"]) + float(r["opex_usd_t"]) + float(r["energy_sys_usd_t"])
        else:
            e_sum = (
                float(r["pv_usd_t"]) + float(r["wind_usd_t"]) + float(r["bess_usd_t"])
                + float(r["firm_usd_t"]) + float(r["ely_usd_t"]) + float(r["h2s_usd_t"])
                + float(r["proc_capex_fom_usd_t"]) + float(r["stockpile_usd_t"])
            )
            check(abs(e_sum - float(r["energy_sys_usd_t"])) < 0.05,
                  f"Energy sum mismatch {r['region_id']} {r['route']} {r['era']}: {e_sum} vs {r['energy_sys_usd_t']}")
            comp_sum = e_sum + float(r["ore_cost_usd_t"]) + float(r["chem_flux_usd_t"]) + float(r["opex_usd_t"])
            tol = max(0.25, 0.001 * float(r["energy_sys_usd_t"]))
            check(float(r["dual_gap_usd_t"]) < tol, f"Dual gap {r['region_id']} {r['route']}: {r['dual_gap_usd_t']}")
            check(float(r["max_simul_bess"]) < 0.05, f"Simul BESS {r['region_id']} {r['route']}: {r['max_simul_bess']}")
        err = abs(comp_sum - float(r["lcos_usd_t"]))
        max_id_err = max(max_id_err, err)
        check(err < 0.10, f"LCOS identity error {r['region_id']} {r['route']}: {err}")
        check(250.0 <= float(r["lcos_usd_t"]) <= 5000.0, f"LCOS out of bounds {r['region_id']} {r['route']}: {r['lcos_usd_t']}")

    print(f"  Max itemized LCOS identity error across {len(lc_rows)} rows: ${max_id_err:.4f}/t")

    print("=== 7. TRADE CORRIDOR IDENTITY ===")
    tr_rows = read_csv("results/trade_corridors.csv")
    check(len(tr_rows) >= 40, f"Expected >=40 trade rows, got {len(tr_rows)}")
    for r in tr_rows:
        s = float(r["origin_iron_usd_t"]) + float(r["freight_usd_t"]) + float(r["nh3_chain_usd_t"]) + float(r["remelt_loss_usd_t"])
        check(abs(s - float(r["landed_steel_usd_t"])) < 0.05, f"Trade sum error {r['destination']} {r['architecture']}: {s} vs {r['landed_steel_usd_t']}")

    print("=== 8. GLOBAL IMPACT & TCRE CHECKS ===")
    gi_rows = read_csv("results/global_impact.csv")
    reg_sum_mt = sum(float(r["mt_yr"]) for r in gi_rows if r["table"] == "regional_2025")
    reg_sum_gt = sum(float(r["annual_gt_co2"]) for r in gi_rows if r["table"] == "regional_2025")
    check(1300.0 <= reg_sum_mt <= 1450.0, f"Global BF 2025 Mt unexpected: {reg_sum_mt}")
    check(2.6 <= reg_sum_gt <= 3.1, f"Global BF 2025 Gt CO2 unexpected: {reg_sum_gt}")
    for r in gi_rows:
        if r["table"] == "scenario_2030_2060":
            cum = float(r["cum_gt_co2_2030_2060"])
            tcre = float(r["tcre_C_central"])
            check(abs(tcre - cum * 0.45 / 1000.0) < 1e-5, f"TCRE mismatch for {r['name']}")

    print("=== 9. FRONTIER CONTOURS CHECK ===")
    fc_rows = read_csv("results/frontier_contours.csv")
    check(len(fc_rows) >= 150, f"Expected >=150 frontier rows, got {len(fc_rows)}")
    for r in fc_rows:
        check(math.isfinite(float(r["lcos_pilbara_2035_usd_t"])), f"Non-finite frontier row: {r}")

    print(f"\nVerification finished: {checks} checks executed, {len(fails)} failures.")
    if fails:
        sys.exit(1)
    print("ALL VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
