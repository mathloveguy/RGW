"""Independent verification suite for projects/dilute-methane/.

Checks physical conservation laws, exact unit identities, boundary limits,
thermodynamic inequalities, and CSV schema/numerical consistency across all
four modeling scripts without relying on hardcoded output snapshots.
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np

from bioreactor_tppb import BIO_CONFIGS, H_CC_PDMS, H_CC_WATER, K_OIL_WATER, eval_bio_point, local_overall_KG
from common import (
    CO2_PER_CH4_MASS,
    GWP100_FOSSIL,
    GWP100_NONFOSSIL,
    GWP20_FOSSIL,
    LHV_CH4_J_MOL,
    M_AIR,
    M_CH4,
    M_CO2,
    P_ATM,
    R_GAS,
    T_STD,
    adiabatic_dT_ch4,
    cost_per_t_co2e,
    cp_air,
    crf,
    rho_ch4,
)
from global_ch4_ladder import SOURCE_BINS, simulate_warming_trajectory
from preconc_photonic import (
    run_photonic_and_cl_bounds,
    run_zeolite_iast,
    silicalite_species,
    solve_iast_langmuir,
    thermo_and_fan_bounds,
)
from rco_pde import ARCHITECTURES, cell_delta_p, effective_rate_const, simulate_limit_cycle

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

    # 1. Fundamental constants & stoichiometry
    check(abs(CO2_PER_CH4_MASS - M_CO2 / M_CH4) < 1e-12, "CO2/CH4 mass ratio mismatch")
    check(2.74 < CO2_PER_CH4_MASS < 2.75, "CO2/CH4 mass ratio out of range")
    check(abs(LHV_CH4_J_MOL / M_CH4 - 50.0115e6) < 1e4, "CH4 LHV J/kg mismatch")
    check(abs(GWP100_FOSSIL - 29.8) < 1e-9, "AR6 fossil GWP100 must be 29.8")
    check(abs(GWP100_NONFOSSIL - 27.0) < 1e-9, "AR6 non-fossil GWP100 must be 27.0")
    check(abs(GWP20_FOSSIL - 82.5) < 1e-9, "AR6 fossil GWP20 must be 82.5")

    # 2. Adiabatic temperature rise checks
    dT_01 = adiabatic_dT_ch4(0.001, 300.0)
    dT_03 = adiabatic_dT_ch4(0.003, 300.0)
    dT_10 = adiabatic_dT_ch4(0.010, 300.0)
    check(26.5 < dT_01 < 29.0, f"0.1% CH4 dT_ad={dT_01:.2f} K unexpected")
    check(abs(dT_03 - 3.0 * dT_01) < 1e-9, "dT_ad linearity failed")
    check(265.0 < dT_10 < 290.0, f"1.0% CH4 dT_ad={dT_10:.2f} K unexpected")

    # 3. CRF & net CO2e accounting identities
    check(abs(crf(0.0, 15.0) - 1.0 / 15.0) < 1e-12, "CRF zero-WACC limit failed")
    check(0.131 < crf(0.10, 15.0) < 0.132, "CRF(10%, 15yr) out of range")
    u_net, n_co2e = cost_per_t_co2e(270.57, 0.0, 0.0, fossil=True, horizon_yr=100)
    check(abs(n_co2e - (29.8 - CO2_PER_CH4_MASS)) < 1e-9, "Fossil net CO2e100 accounting mismatch")
    check(abs(u_net - 10.0) < 0.01, f"Net $/tCO2e identity failed: {u_net}")
    # High grid EF must flip net abatement negative -> inf cost
    u_bad, n_bad = cost_per_t_co2e(100.0, 100000.0, 400.0, fossil=True, horizon_yr=100)
    check(math.isinf(u_bad) and n_bad < 0.0, "High grid EF penalty must turn net abatement negative")

    # 4. RCO/RTO PDE physics checks
    cfg_200 = ARCHITECTURES["RCO_200CPSI_PD"]
    cfg_40 = ARCHITECTURES["RCO_40CPSI_ULD"]
    # Laminar monolith dP/L scales strictly as ~ u / d_h^2 -> 40 cpsi must be MUCH lower dP than 200 cpsi
    dp_200 = cell_delta_p(cfg_200, 600.0, 1.0)
    dp_40 = cell_delta_p(cfg_40, 600.0, 1.0)
    check(dp_40 < 0.30 * dp_200, f"40 cpsi dP/L ({dp_40:.1f}) must be <30% of 200 cpsi ({dp_200:.1f})")
    # H2O inhibition monotonicity: wet rate < dry rate on Pd catalyst
    k_dry = effective_rate_const(cfg_40, np.array([673.15]), np.array([673.15]), 0.0, np.array([1.0]))[0]
    k_wet = effective_rate_const(cfg_40, np.array([673.15]), np.array([673.15]), 0.02, np.array([1.0]))[0]
    check(k_wet < 0.25 * k_dry, f"2% H2O inhibition failed: k_wet={k_wet:.3f}, k_dry={k_dry:.3f}")
    # Single PDE energy conservation check (including dE_s)
    pde_res = simulate_limit_cycle(cfg_40, y_ch4=0.0020, y_h2o=0.02, n_cells=32, n_steps_half=12, max_cycles=30)
    check(pde_res.energy_closure_err < 0.015, f"PDE energy closure error {pde_res.energy_closure_err:.4f} > 1.5%")
    check(0.0 <= pde_res.eta_net <= (1.0 - cfg_40.f_slip) + 1e-9, "eta_net must not exceed (1 - f_slip)")
    check(pde_res.fan_kwh_t_ch4 > 0.0 and pde_res.t_core_max_k > 600.0, "PDE state sanity failed")

    # 5. Bioreactor / TPPB physics checks
    check(abs(K_OIL_WATER - H_CC_WATER / H_CC_PDMS) < 1e-12, "PDMS partition ratio identity failed")
    check(15.0 < K_OIL_WATER < 20.0, f"K_oil/w={K_OIL_WATER:.2f} unexpected")
    c_test = P_ATM * 500e-6 / (R_GAS * T_STD)
    kg_aq, rg, rl, rb = local_overall_KG(BIO_CONFIGS["BIOFILTER_AQ_5GB1C"], c_test)
    kg_tppb, _, _, _ = local_overall_KG(BIO_CONFIGS["TPPB_PDMS_5GB1C"], c_test)
    check(abs(rg + rl + rb - 1.0) < 1e-9, "Bioreactor resistance fractions must sum to 1")
    check(kg_tppb > 1.3 * kg_aq, f"TPPB K_G ({kg_tppb:.3e}) must exceed aqueous ({kg_aq:.3e}) by >1.3x")
    bio_500 = eval_bio_point(BIO_CONFIGS["TPPB_PDMS_5GB1C"], 500)
    bio_5000 = eval_bio_point(BIO_CONFIGS["TPPB_PDMS_5GB1C"], 5000)
    check(bio_5000["ec_g_m3_h"] > bio_500["ec_g_m3_h"], "Bioreactor EC must increase with conc")
    check(bio_5000["usd_t_co2e100_zero"] < bio_500["usd_t_co2e100_zero"], "Bioreactor $/tCO2e must decrease with conc")

    # 6. Thermodynamic & IAST exactness checks
    trows = thermo_and_fan_bounds()
    # Exact 1/y fan scaling ratio between 100 ppm and 1000 ppm
    r_100 = [r for r in trows if r["ppm_ch4"] == 100][0]
    r_1000 = [r for r in trows if r["ppm_ch4"] == 1000][0]
    check(abs(r_100["air_m3_per_t_ch4"] / r_1000["air_m3_per_t_ch4"] - 10.0) < 1e-3, "1/y air volume scaling failed")
    check(r_100["w_min_sep_kwh_t"] > r_1000["w_min_sep_kwh_t"], "W_min separation must rise as y falls")
    # Pure-component limit of IAST must equal exact Langmuir loading
    sps = silicalite_species(1.0)
    q_pure, _ = solve_iast_langmuir(sps, [0.001, 0.0, 0.0, 0.0], 298.15)
    q_lang = sps[0].q_sat_mol_kg * (sps[0].b0_bar * 0.001) / (1.0 + sps[0].b0_bar * 0.001)
    check(abs(q_pure[0] - q_lang) / q_lang < 1e-10, "IAST pure-component limit mismatch")
    # Wet hydrophilic ZSM-5 must adsorb far more water and lower enrichment vs pristine MFI
    zrows = run_zeolite_iast()
    z_pris = [r for r in zrows if r["sorbent"] == "SILICALITE_PRISTINE" and r["ppm_ch4"] == 500 and r["y_h2o_pct"] == 1.5][0]
    z_hyd = [r for r in zrows if r["sorbent"] == "ZSM5_HYDROPHILIC_200X" and r["ppm_ch4"] == 500 and r["y_h2o_pct"] == 1.5][0]
    check(z_hyd["q_h2o_mmol_kg"] > 50.0 * z_pris["q_h2o_mmol_kg"], "Hydrophilic H2O uptake test failed")
    check(z_hyd["enrichment_ideal_wet"] < z_pris["enrichment_ideal_wet"], "Water must degrade enrichment ratio")

    # 7. Photonic / Cl-radical checks
    prows = run_photonic_and_cl_bounds()
    p_bg = [r for r in prows if r["ppm_ch4"] == 1.93 and r["pathway"] == "CL_RADICAL_CHAIN1_AQY50"][0]
    p_100 = [r for r in prows if r["ppm_ch4"] == 100.0 and r["pathway"] == "CL_RADICAL_CHAIN1_AQY50"][0]
    check(0.05 < p_bg["cl_selectivity_clean"] < 0.50, "Background Cl selectivity out of physical range")
    check(p_bg["cl_selectivity_biogenic_voc"] < p_bg["cl_selectivity_clean"], "Isoprene VOC must scavenge Cl radicals")
    check(p_100["cl_selectivity_clean"] > p_bg["cl_selectivity_clean"], "Higher CH4 must raise Cl selectivity")

    # 8. Warming trajectory linearity & steady-state limit
    b1, t45_1, t60_1 = simulate_warming_trajectory(10.0)
    b2, t45_2, t60_2 = simulate_warming_trajectory(20.0)
    check(abs(t60_2 / t60_1 - 2.0) < 1e-9, "2-box warming ODE linearity failed")
    check(t60_1 > t45_1 > 0.0 and b1 > 0.0, "Warming trajectory monotonicity failed")
    # 180 Mt/yr sustained approaches ~0.30 C eq (by 2060 should be ~0.20-0.29 C)
    _, _, t60_gma = simulate_warming_trajectory(180.0, start_yr=2025, full_yr=2030, end_yr=2065)
    check(0.20 < t60_gma < 0.30, f"180 Mt/yr 2065 warming={t60_gma:.3f} C unexpected")

    # 9. Verify all generated CSVs exist and have non-empty finite headers/rows
    required_csvs = [
        "rco_autothermal.csv",
        "rco_sweep.csv",
        "rco_sensitivity.csv",
        "bio_sweep.csv",
        "thermo_fan_bounds.csv",
        "zeolite_iast.csv",
        "photonic_cl_bounds.csv",
        "concentration_ladder.csv",
        "global_source_bins.csv",
        "global_macc_climate.csv",
    ]
    for fn in required_csvs:
        p = res_dir / fn
        check(p.exists() and p.stat().st_size > 100, f"Missing or empty CSV: {fn}")
        if p.exists():
            with p.open() as f:
                rows = list(csv.DictReader(f))
            check(len(rows) >= 5, f"Too few rows in {fn}: {len(rows)}")

    # 10. Verify China VAM inventory total matches Gong et al. 2026 (~9.98 Mt CH4/yr)
    cn_vam_sum = sum(b.em_mt_ch4_yr for b in SOURCE_BINS if b.bin_id.startswith("VAM_CN"))
    check(abs(cn_vam_sum - 9.98) < 0.05, f"China VAM bin sum {cn_vam_sum:.2f} != 9.98 Mt")

    # 11. Verify rco_autothermal & rco_sweep energy closure (<1e-6), RTO3 finite floor,
    #     T_core_max monotonicity with humidity, and Matros shoulder-ignition sensitivity
    rco_auto_p = res_dir / "rco_autothermal.csv"
    if rco_auto_p.exists():
        with rco_auto_p.open() as f:
            arows = list(csv.DictReader(f))
        bad_auto_err = [r for r in arows if float(r["energy_closure_err"]) >= 1e-6]
        check(len(bad_auto_err) == 0, f"{len(bad_auto_err)} rco_autothermal rows exceeded 1e-6 energy closure error")
        rto3 = {float(r["y_h2o_pct"]): float(r["y_ch4_min_pct"]) for r in arows if r["arch"] == "RTO_3BED_MONO"}
        check(0.14 < rto3[2.0] < 0.30, f"RTO_3BED_MONO 2% H2O floor {rto3[2.0]}% outside [0.14%, 0.30%]")
        u40_t = {float(r["y_h2o_pct"]): float(r["t_core_max_c"]) for r in arows if r["arch"] == "RCO_40CPSI_ULD"}
        check(u40_t[0.0] < u40_t[1.0] < u40_t[2.0] < u40_t[3.0],
              f"RCO_40CPSI_ULD T_core_max must rise with H2O inhibition: {u40_t}")

    rco_sens_p = res_dir / "rco_sensitivity.csv"
    if rco_sens_p.exists():
        with rco_sens_p.open() as f:
            snrows = {r["case"]: float(r["y_ch4_min_pct"]) for r in csv.DictReader(f)}
        check("NARROW_CAT_020_WET" in snrows, "Missing NARROW_CAT_020_WET sensitivity row")
        check("NARROW_CAT_020_DRY" in snrows, "Missing NARROW_CAT_020_DRY sensitivity row")
        check(snrows["NARROW_CAT_020_WET"] < snrows["BASE_dH-31_Pd32"],
              f"Unconfounded narrow wet cat {snrows['NARROW_CAT_020_WET']} must beat wide wet base {snrows['BASE_dH-31_Pd32']}")

    rco_sweep_p = res_dir / "rco_sweep.csv"
    if rco_sweep_p.exists():
        with rco_sweep_p.open() as f:
            srows = list(csv.DictReader(f))
        bad_err = [r for r in srows if float(r["energy_closure_err"]) >= 1e-6]
        check(len(bad_err) == 0, f"{len(bad_err)} rco_sweep rows exceeded 1e-6 energy closure error")

    # 12. Verify real-tech MACC excludes photon-only Cl-radical bound and rises across price tiers
    bins_p = res_dir / "global_source_bins.csv"
    if bins_p.exists():
        with bins_p.open() as f:
            brows = list(csv.DictReader(f))
        cl_wins = [r for r in brows if r["best_tech"].startswith("CL_RADICAL")]
        check(len(cl_wins) == 0, "CL_RADICAL pathway must not appear as real-tech winner in global_source_bins.csv")

    macc_p = res_dir / "global_macc_climate.csv"
    if macc_p.exists():
        with macc_p.open() as f:
            mrows = list(csv.DictReader(f))
        mts = [float(r["total_mt_ch4_yr"]) for r in mrows]
        check(all(mts[i] <= mts[i + 1] + 1e-9 for i in range(len(mts) - 1)), "MACC total_mt_ch4_yr must be non-decreasing")
        mt_35 = float([r for r in mrows if float(r["max_usd_tco2e100"]) == 35][0]["total_mt_ch4_yr"])
        mt_max = mts[-1]
        check(mt_max > mt_35, f"MACC must not saturate at $35/t (mt_35={mt_35}, mt_max={mt_max})")

    # 13. Verify concentration_ladder monotonic cost trend
    lad_p = res_dir / "concentration_ladder.csv"
    if lad_p.exists():
        with lad_p.open() as f:
            lrows = list(csv.DictReader(f))
        for r in lrows:
            check(float(r["best_usd_tco2e100_zero"]) > 0.0, f"Non-positive cost at {r['ppm_ch4']} ppm")
        c_2 = float([r for r in lrows if float(r["ppm_ch4"]) == 2][0]["best_usd_tco2e100_zero"])
        c_500 = float([r for r in lrows if float(r["ppm_ch4"]) == 500][0]["best_usd_tco2e100_zero"])
        c_5000 = float([r for r in lrows if float(r["ppm_ch4"]) == 5000][0]["best_usd_tco2e100_zero"])
        check(c_2 > c_500 > c_5000, f"Ladder cost not decreasing: 2ppm={c_2}, 500ppm={c_500}, 5000ppm={c_5000}")

    print(f"\nSUMMARY: {CHECKS - len(FAILS)} / {CHECKS} checks passed, {len(FAILS)} failures.")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
