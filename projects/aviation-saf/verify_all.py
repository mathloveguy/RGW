"""Hardened verification suite for projects/aviation-saf/."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from aviation_saf import (
    CONTRAIL_BASE_GT_CO2E100,
    CONTRAIL_GWP100_LEE2021,
    ERF_CO2_MW_M2,
    ERF_CONTRAIL_MW_M2,
    ERF_H2O_DIRECT_MW_M2,
    ERF_NOX_MW_M2,
    ERF_RESIDUAL_MW_M2,
    ERF_SOOT_MW_M2,
    ERF_SULFATE_MW_M2,
    ERF_SWV_NOX_MW_M2,
    ERF_TOTAL_MW_M2,
    FOSSIL_PRICE_USD_T,
    FOSSIL_TTW_T_T,
    FOSSIL_WTW_T_T,
    FT_CO2_T_PER_T_JET,
    FT_H2_T_PER_T_JET,
    GLOBAL_JET_MT_YR,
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
    res = Path(__file__).parent / "results"
    # 1. Exact Lee et al. (2021) Table 2 ERF budget closure & Table 5 GWP100=0.63
    erf_sum = (
        ERF_CO2_MW_M2 + ERF_CONTRAIL_MW_M2 + ERF_NOX_MW_M2
        + ERF_SWV_NOX_MW_M2 + ERF_H2O_DIRECT_MW_M2 + ERF_SOOT_MW_M2
        + ERF_SULFATE_MW_M2 + ERF_RESIDUAL_MW_M2
    )
    check(abs(erf_sum - ERF_TOTAL_MW_M2) < 1e-6, f"Lee 2021 ERF closure failed: {erf_sum}")
    check(abs(CONTRAIL_BASE_GT_CO2E100 - CONTRAIL_GWP100_LEE2021 * (GLOBAL_JET_MT_YR * FOSSIL_TTW_T_T / 1000.0)) < 1e-6,
          "Contrail GWP100 baseline mismatch")
    check(3.6 < FT_CO2_T_PER_T_JET < 3.8 and 0.49 < FT_H2_T_PER_T_JET < 0.52, "FT stoichiometry unexpected")

    # 2. Pathways CSV independent formula checks
    with (res / "saf_pathways.csv").open() as f:
        prows = {r["pathway"]: r for r in csv.DictReader(f)}
    check(len(prows) == 8, f"Expected 8 pathways, got {len(prows)}")
    check(float(prows["HEFA_WASTE_UCO"]["share_of_320mt_pct"]) < 15.0, "HEFA cap must be <15%")
    check(float(prows["ESAF_FT_DAC_CO2_2035"]["dac_elec_mwh_t"]) > 1.5, "DAC elec must be tracked explicitly")
    check(float(prows["ESAF_FT_DAC_CO2_2035"]["dac_heat_mwh_th_t"]) > 5.0, "DAC heat must be tracked explicitly")
    for k, r in prows.items():
        check(abs(float(r["cost_ratio_vs_jet_a1"]) - float(r["cost_usd_t_jet"]) / FOSSIL_PRICE_USD_T) <= 0.02, f"ratio {k}")
        check(abs(float(r["avoided_pct"]) - 100.0 * (FOSSIL_WTW_T_T - float(r["wtw_co2e_t_t"])) / FOSSIL_WTW_T_T) <= 0.2, f"avpct {k}")
        if k != "JET_A1_FOSSIL":
            exp_ab = (float(r["cost_usd_t_jet"]) - FOSSIL_PRICE_USD_T) / (FOSSIL_WTW_T_T - float(r["wtw_co2e_t_t"]))
            check(abs(exp_ab - float(r["usd_per_tco2e"])) <= 0.2, f"$/t mismatch {k}")

    # 3. Contrail CSV independent checks + monotonic cuts!
    with (res / "contrail_avoidance.csv").open() as f:
        crows = list(csv.DictReader(f))
    cuts = [float(r["contrail_erf_cut_pct"]) for r in crows]
    check(cuts == sorted(cuts, reverse=True), f"Contrail cuts must be monotonic descending: {cuts}")
    costs = [float(r["usd_per_proxy_tco2e100"]) for r in crows]
    check(costs == sorted(costs), f"Contrail costs must be monotonic ascending: {costs}")
    for r in crows:
        exp_cost_b = GLOBAL_JET_MT_YR * (float(r["fleet_fuel_penalty_pct"]) / 100.0) * FOSSIL_PRICE_USD_T / 1000.0
        check(abs(exp_cost_b - float(r["annual_cost_b_usd"])) <= 0.02, f"Contrail cost_b {r['case']}")
        exp_net = float(r["proxy_contrail_gt_co2e100_base"]) * (float(r["contrail_erf_cut_pct"]) / 100.0) - float(r["extra_co2_mt_yr"]) / 1000.0
        check(abs(exp_net - float(r["net_proxy_gt_co2e100_yr"])) <= 0.003, f"Contrail net {r['case']}")
    cen = [r for r in crows if r["case"] == "CENTRAL_2PCT_ISSR"][0]
    check(3.0 < float(cen["usd_per_proxy_tco2e100"]) < 5.0, f"Central Lee-2021 GWP100 contrail cost expected ~$3.95/t, got {cen['usd_per_proxy_tco2e100']}")
    check(float(cen["usd_per_proxy_tco2e100"]) * 100.0 < float(prows["ESAF_FT_DAC_CO2_2035"]["usd_per_tco2e"]),
          "ISSR must remain >100x cheaper than DAC e-SAF")

    # 4. Realistic Breguet range checks (15% reserve, LH2 < A320!)
    with (res / "aircraft_range_wall.csv").open() as f:
        rrows = {r["aircraft_propulsion"]: r for r in csv.DictReader(f)}
    check(float(rrows["BATT_FUTURE_500Wh_kg"]["max_range_km"]) < 900.0, "500 Wh/kg w/ 15% reserve must stay <900 km")
    check(float(rrows["LH2_NARROWBODY_GI35"]["max_range_km"]) < float(rrows["JET_A1_A320_CLASS"]["max_range_km"]),
          "Realistic GI=0.35 LH2 narrowbody must have shorter range than Jet-A1 A320")
    check(rrows["LH2_NARROWBODY_GI35"]["covers_transatlantic_5500km"] == "False", "GI=0.35 LH2 must NOT cover 5,500 km")
    check(5000.0 < float(rrows["JET_A1_A320_CLASS"]["max_range_km"]) < 7000.0, "A320neo realistic range 5-7k km")
    check(float(rrows["JET_A1_B777_WIDEBODY"]["max_range_km"]) > 10000.0, "B777-300ER must exceed 10,000 km")

    # 5. Ledger check (flat BAU + 2%/yr growth sensitivity)
    with (res / "aviation_global_ledger.csv").open() as f:
        grows = {r["scenario"]: r for r in csv.DictReader(f)}
    bau_exp = 31.0 * GLOBAL_JET_MT_YR * FOSSIL_WTW_T_T / 1000.0
    check(abs(float(grows["BAU_JET_A1_FLAT_320MT"]["cum_2030_2060_gt_co2e"]) - bau_exp) <= 0.05, "Flat BAU sum")
    check(float(grows["BAU_2PCT_GROWTH_SENS"]["cum_2030_2060_gt_co2e"]) > 50.0, "2%/yr growth BAU must exceed 50 Gt")
    check(abs(float(grows["FULL_ESAF_DAC_PLUS_ISSR"]["avoided_vs_flat_bau_gt_co2e"]) - 23.75) <= 0.1, "FULL_ESAF avoided")

    print(f"\nSUMMARY: {CHECKS - len(FAILS)} / {CHECKS} checks passed, {len(FAILS)} failures.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
