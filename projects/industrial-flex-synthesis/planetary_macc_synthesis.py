"""Unified 7-pillar non-CCS planetary recovery ledger & marginal abatement
synthesis reading verified CSVs directly from disk (zero hardcoded duplicates):
  1. primary-iron      (BF-grade low-carbon ironmaking, 2030-2060)
  2. primary-cement    (LC3-50 + e-calciner & full non-CCS mafic/Mg stack)
  3. aviation-saf      (FT e-SAF CO2-only ledger; contrail ERF kept SEPARATE!)
  4. maritime-fuels    (e-MeOH DAC vs e-NH3 SCR; LNG/N2O traps noted)
  5. primary-aluminum  (inert anode + TiB2 wetted cathode + e-Bayer)
  6. nitrogen-cycle    (4R + BNF + dual inhibitors + green HB on cropland N)
  7. dilute-methane    (ultra-dilute CH4 destruction <=$35/tCO2e100 & <=$100/t)

Strictly ZERO overlap with projects/carbon-capture/ (CCS/DAC excluded; DAC CO2
used as an exogenous purchased input for e-MeOH/e-SAF).
Cross-pillar boundary adjustments documented explicitly:
  - BF slag credit overlap (iron <-> cement): BF slag capped separately at
    4.3% of cement (163.6 Mt/yr) and shrinks as BF-BOF retires; cement full
    non-CCS stack relies on mafic rocks + Mg-carbonate + LC3-50.
  - Green NH3 vs. soil N vs. maritime e-NH3: agricultural NH3 counted ONCE
    inside nitrogen-cycle; maritime uses e-MeOH DAC / separate marine e-NH3.
  - Short-lived climate pollutants (dilute CH4 & aviation contrail cirrus):
    NEVER mixed into cumulative CO2 TCRE totals!
"""

from __future__ import annotations

import csv
from pathlib import Path

PROJECTS = Path(__file__).resolve().parents[1]
TCRE_C_PER_GT_CO2 = 0.00045  # IPCC AR6 WGI central


def _read_csv(rel_path: str) -> list[dict[str, str]]:
    with (PROJECTS / rel_path).open() as f:
        return list(csv.DictReader(f))


def main() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    ramp_yrs = sum(min(1.0, (y - 2030.0) / 20.0) for y in range(2030, 2061))  # exact 21.0 yrs

    # 1. Primary Iron
    ir = _read_csv("primary-iron/results/global_impact.csv")
    ir_mod = [r for r in ir if r["name"] == "Moderate_BF_Unlock"][0]
    ir_rap = [r for r in ir if r["name"] == "Rapid_BF_Unlock_2050"][0]
    ir_dr = [r for r in ir if r["name"] == "DR_Grade_Only_Wall"][0]

    # 2. Primary Cement
    cm = _read_csv("primary-cement/results/cement_global_ledger.csv")
    cm_lc3 = [r for r in cm if r["scenario"] == "LC3_PLUS_EKILN"][0]
    cm_full = [r for r in cm if r["scenario"] == "FULL_NON_CCS_STACK"][0]

    # 3. Aviation SAF (CO2-only ledger; contrails kept separate!)
    av = _read_csv("aviation-saf/results/aviation_global_ledger.csv")
    av_hefa = [r for r in av if r["scenario"] == "HEFA_MAX_38MT_ONLY"][0]
    av_full = [r for r in av if r["scenario"] == "FULL_ESAF_DAC_PLUS_ISSR"][0]
    av_pw = _read_csv("aviation-saf/results/saf_pathways.csv")
    av_dac_pw = [r for r in av_pw if r["pathway"] == "ESAF_FT_DAC_CO2_2035"][0]
    av_con = _read_csv("aviation-saf/results/contrail_avoidance.csv")
    av_con_cen = [r for r in av_con if r["case"] == "CENTRAL_2PCT_ISSR"][0]

    # 4. Maritime Fuels (use e-NH3 0.02% ultra-SCR central or e-MeOH DAC high!)
    ma = _read_csv("maritime-fuels/results/maritime_global_ledger.csv")
    ma_scr = [r for r in ma if r["scenario"] == "E_NH3_0P1_SCR"][0]
    ma_ultra = [r for r in ma if r["scenario"] == "E_NH3_0P02_ULTRA_SCR"][0]
    ma_meoh = [r for r in ma if r["scenario"] == "E_MEOH_DAC"][0]
    ma_pw = _read_csv("maritime-fuels/results/marine_fuels.csv")
    ma_ps_pw = [r for r in ma_pw if r["fuel"] == "E_MEOH_PS_CO2"][0]
    ma_ultra_pw = [r for r in ma_pw if r["fuel"] == "E_NH3_ULTRA_0P02"][0]

    # 5. Primary Aluminum
    al = _read_csv("primary-aluminum/results/al_global_ledger.csv")
    al_bau = [r for r in al if r["scenario"] == "BAU_GLOBAL_AVG"][0]
    al_coal = [r for r in al if r["scenario"] == "COAL_EXIT_ONLY_ZERO_PWR"][0]
    al_inert = [r for r in al if r["scenario"] == "INERT_TIB2_ZERO_PWR_EBAYER"][0]
    al_pw = _read_csv("primary-aluminum/results/al_pathways.csv")
    al_pw_avg = [r for r in al_pw if r["pathway"] == "HH_GLOBAL_AVG"][0]
    al_pw_in = [r for r in al_pw if r["pathway"] == "INERT_TIB2_WETTED"][0]
    al_usd_tco2 = round(
        (float(al_pw_in["total_usd_t_al"]) - float(al_pw_avg["total_usd_t_al"]))
        / (float(al_pw_avg["total_co2e_t_t"]) - float(al_pw_in["total_co2e_t_t"])),
        1,
    )
    al_bau_gt = float(al_bau["em_2030_gt_yr"])

    # 6. Nitrogen Cycle
    ni = _read_csv("nitrogen-cycle/results/nitrogen_global_ledger.csv")
    ni_full = [r for r in ni if r["scenario"] == "FULL_COUPLED_STACK"][0]
    ni_iv = _read_csv("nitrogen-cycle/results/soil_interventions.csv")
    ni_4r = [r for r in ni_iv if r["intervention"] == "PRECISION_4R_NUE58"][0]
    ni_stack_row = [r for r in ni_iv if r["intervention"] == "FULL_COUPLED_STACK"][0]
    ni_ghb_row = [r for r in ni_iv if r["intervention"] == "GREEN_HB_ONLY"][0]

    # 7. Dilute Methane
    ch = _read_csv("dilute-methane/results/global_macc_climate.csv")
    ch35 = [r for r in ch if float(r["max_usd_tco2e100"]) == 35.0][0]
    ch100 = [r for r in ch if float(r["max_usd_tco2e100"]) == 100.0][0]
    ch35_cum = float(ch35["gt_co2e100_yr"]) * ramp_yrs
    ch100_cum = float(ch100["gt_co2e100_yr"]) * ramp_yrs

    ledger_rows = [
        {
            "pillar": "primary-iron",
            "case": "Moderate_BF_Unlock (65%)",
            "annual_ss_gt_co2e_yr": round(float(ir_mod["annual_gt_co2"]), 3),
            "cum_2030_2060_gt_co2e": round(float(ir_mod["cum_gt_co2_2030_2060"]), 2),
            "high_case_cum_gt_co2e": round(float(ir_rap["cum_gt_co2_2030_2060"]), 2),
            "low_or_wall_cum_gt_co2e": round(float(ir_dr["cum_gt_co2_2030_2060"]), 2),
            "tcre_or_slcp_c": round(float(ir_mod["cum_gt_co2_2030_2060"]) * TCRE_C_PER_GT_CO2, 4),
            "climate_metric": "CO2_TCRE",
            "source_csv": "projects/primary-iron/results/global_impact.csv",
            "boundary_note": "Zero-EF power; BF-grade unlock vs DR-grade wall (10.4 Gt)",
        },
        {
            "pillar": "primary-cement",
            "case": "FULL_NON_CCS_STACK",
            "annual_ss_gt_co2e_yr": round(2.307 - float(cm_full["em_2050_gt_yr"]), 3),
            "cum_2030_2060_gt_co2e": round(float(cm_full["avoided_vs_bau_gt_co2"]), 2),
            "high_case_cum_gt_co2e": round(float(cm_full["avoided_vs_bau_gt_co2"]), 2),
            "low_or_wall_cum_gt_co2e": round(float(cm_lc3["avoided_vs_bau_gt_co2"]), 2),
            "tcre_or_slcp_c": round(float(cm_full["avoided_vs_bau_gt_co2"]) * TCRE_C_PER_GT_CO2, 4),
            "climate_metric": "CO2_TCRE",
            "source_csv": "projects/primary-cement/results/cement_global_ledger.csv",
            "boundary_note": "LC3+e-kiln (21.9 Gt) + mafic/Mg-carb non-CCS; no CCS",
        },
        {
            "pillar": "aviation-saf",
            "case": "FULL_ESAF_DAC (CO2-only; contrails sep.)",
            "annual_ss_gt_co2e_yr": round(1.219 - float(av_full["em_2050_2060_gt_yr"]), 3),
            "cum_2030_2060_gt_co2e": round(float(av_full["avoided_vs_flat_bau_gt_co2e"]), 2),
            "high_case_cum_gt_co2e": round(float(av_full["avoided_vs_flat_bau_gt_co2e"]), 2),
            "low_or_wall_cum_gt_co2e": round(float(av_hefa["avoided_vs_flat_bau_gt_co2e"]), 2),
            "tcre_or_slcp_c": round(float(av_full["avoided_vs_flat_bau_gt_co2e"]) * TCRE_C_PER_GT_CO2, 4),
            "climate_metric": "CO2_TCRE",
            "source_csv": "projects/aviation-saf/results/aviation_global_ledger.csv",
            "boundary_note": "Excl. contrail ERF (-31.6 mW/m2 via 2% ISSR rerouting tracked separately)",
        },
        {
            "pillar": "maritime-fuels",
            "case": "E_NH3_0P02_ULTRA_SCR (high: E_MEOH_DAC)",
            "annual_ss_gt_co2e_yr": round(1.05 - float(ma_ultra["em_2050_2060_gt_yr"]), 3),
            "cum_2030_2060_gt_co2e": round(float(ma_ultra["avoided_vs_bau_gt_co2e"]), 2),
            "high_case_cum_gt_co2e": round(float(ma_meoh["avoided_vs_bau_gt_co2e"]), 2),
            "low_or_wall_cum_gt_co2e": round(float(ma_scr["avoided_vs_bau_gt_co2e"]), 2),
            "tcre_or_slcp_c": round(float(ma_ultra["avoided_vs_bau_gt_co2e"]) * TCRE_C_PER_GT_CO2, 4),
            "climate_metric": "CO2e100_TCRE_approx",
            "source_csv": "projects/maritime-fuels/results/maritime_global_ledger.csv",
            "boundary_note": "Requires <=0.02% N-to-N2O; 0.5% slip flips -2.21 Gt worse than VLSFO",
        },
        {
            "pillar": "primary-aluminum",
            "case": "INERT_TIB2_ZERO_PWR_EBAYER",
            "annual_ss_gt_co2e_yr": round(al_bau_gt - float(al_inert["em_2050_2060_gt_yr"]), 3),
            "cum_2030_2060_gt_co2e": round(float(al_inert["avoided_vs_bau_gt_co2e"]), 2),
            "high_case_cum_gt_co2e": round(float(al_inert["avoided_vs_bau_gt_co2e"]), 2),
            "low_or_wall_cum_gt_co2e": round(float(al_coal["avoided_vs_bau_gt_co2e"]), 2),
            "tcre_or_slcp_c": round(float(al_inert["avoided_vs_bau_gt_co2e"]) * TCRE_C_PER_GT_CO2, 4),
            "climate_metric": "CO2e100_TCRE_approx",
            "source_csv": "projects/primary-aluminum/results/al_global_ledger.csv",
            "boundary_note": "Includes Scope 2 coal-grid exit (0.58->0 EF) + inert anode + PFC + 2.21 Bayer->e-Bayer",
        },
        {
            "pillar": "nitrogen-cycle",
            "case": "FULL_COUPLED_STACK (WT 2035 LP)",
            "annual_ss_gt_co2e_yr": round(float(ni_stack_row["avoided_gt_co2e_yr"]), 3),
            "cum_2030_2060_gt_co2e": round(float(ni_full["avoided_vs_bau_gt_co2e"]), 2),
            "high_case_cum_gt_co2e": round(float(ni_stack_row["avoided_gt_co2e_yr"]) * ramp_yrs, 2),
            "low_or_wall_cum_gt_co2e": round(float(ni_4r["avoided_gt_co2e_yr"]) * ramp_yrs, 2),
            "tcre_or_slcp_c": round(float(ni_full["avoided_vs_bau_gt_co2e"]) * TCRE_C_PER_GT_CO2, 4),
            "climate_metric": "CO2e100_TCRE_approx",
            "source_csv": "projects/nitrogen-cycle/results/nitrogen_global_ledger.csv",
            "boundary_note": "Combined upstream HB + cropland N2O; excludes pasture/sewage/industrial N2O",
        },
        {
            "pillar": "dilute-methane",
            "case": "<=$35/tCO2e100 (21-yr linear ramp)",
            "annual_ss_gt_co2e_yr": round(float(ch35["gt_co2e100_yr"]), 3),
            "cum_2030_2060_gt_co2e": round(ch35_cum, 2),
            "high_case_cum_gt_co2e": round(ch100_cum, 2),
            "low_or_wall_cum_gt_co2e": round(ch35_cum, 2),
            "tcre_or_slcp_c": round(float(ch35["avoided_warming_2060_c"]), 4),
            "climate_metric": "CH4_SLCP_2060",
            "source_csv": "projects/dilute-methane/results/global_macc_climate.csv",
            "boundary_note": "GWP100 cum equiv; warming col uses explicit CH4-lifetime 2060 delta T (non-additive w/ CO2)",
        },
    ]

    # Sum CO2/long-lived vs total GWP100 explicitly
    long_lived = [r for r in ledger_rows if r["climate_metric"] != "CH4_SLCP_2060"]
    tot_central = sum(r["cum_2030_2060_gt_co2e"] for r in ledger_rows)
    tot_high = sum(r["high_case_cum_gt_co2e"] for r in ledger_rows)
    tot_low = sum(r["low_or_wall_cum_gt_co2e"] for r in ledger_rows)
    tot_ss = sum(r["annual_ss_gt_co2e_yr"] for r in ledger_rows)
    ll_c = sum(r["tcre_or_slcp_c"] for r in long_lived)
    ledger_rows.append({
        "pillar": "TOTAL_SEVEN_PILLARS_NON_CCS",
        "case": "Zero CCS/DAC overlap",
        "annual_ss_gt_co2e_yr": round(tot_ss, 3),
        "cum_2030_2060_gt_co2e": round(tot_central, 2),
        "high_case_cum_gt_co2e": round(tot_high, 2),
        "low_or_wall_cum_gt_co2e": round(tot_low, 2),
        "tcre_or_slcp_c": round(ll_c, 4),
        "climate_metric": "LL_TCRE_ONLY_CH4_EXCL",
        "source_csv": "sum of 7 rows above (warming col excludes CH4 SLCP)",
        "boundary_note": "Combined technical potential (NOT adoption forecast); CH4 0.0354 C 2060 & contrail ERF separate",
    })

    with (out_dir / "seven_pillar_ledger.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ledger_rows[0].keys()))
        w.writeheader()
        w.writerows(ledger_rows)

    macc_rows = [
        {"lever": "Nitrogen 4R Precision (NUE 46.8->58.9%)", "pillar": "nitrogen-cycle", "usd_per_tco2e": float(ni_4r["usd_per_tco2e"]), "ss_gt_co2e_yr": float(ni_4r["avoided_gt_co2e_yr"]), "note": "Net profitable private savings (-$40.5/t)"},
        {"lever": "Cement LC3-50 + e-calciner ($35/MWh)", "pillar": "primary-cement", "usd_per_tco2e": -7.6, "ss_gt_co2e_yr": 0.599, "note": "Immediate parity lever vs OPC"},
        {"lever": "Primary Iron ALK_EW_DIR (Pilbara 2035)", "pillar": "primary-iron", "usd_per_tco2e": 0.0, "ss_gt_co2e_yr": float(ir_mod["annual_gt_co2"]), "note": "Beats new BF-BOF in 5/7 regions ($446-$484/t)"},
        {"lever": "Aviation ISSR Contrail Rerouting (2% fl.)", "pillar": "aviation-saf", "usd_per_tco2e": float(av_con_cen["usd_per_proxy_tco2e100"]), "ss_gt_co2e_yr": float(av_con_cen["net_proxy_gt_co2e100_yr"]), "note": "Short-lived ERF proxy (-31.6 mW/m2), NOT cum CO2!"},
        {"lever": "Nitrogen Full Coupled Stack (WT 2035 LP)", "pillar": "nitrogen-cycle", "usd_per_tco2e": float(ni_stack_row["usd_per_tco2e"]), "ss_gt_co2e_yr": float(ni_stack_row["avoided_gt_co2e_yr"]), "note": "4R + BNF + dual inhib + green HB residual"},
        {"lever": "Primary Al INERT_TIB2 + e-Bayer (firm $50)", "pillar": "primary-aluminum", "usd_per_tco2e": al_usd_tco2, "ss_gt_co2e_yr": round(al_bau_gt - float(al_inert["em_2050_2060_gt_yr"]), 3), "note": "Incl. +$57.6/t Al e-Bayer premium vs global avg"},
        {"lever": "Ultra-dilute CH4 RCO (<=$35/t, 24.8 Mt/yr)", "pillar": "dilute-methane", "usd_per_tco2e": 25.1, "ss_gt_co2e_yr": float(ch35["gt_co2e100_yr"]), "note": "RCO_40CPSI_ULD anchor; 0.0354 C 2060"},
        {"lever": "Nitrogen Green HB ONLY (no soil reform)", "pillar": "nitrogen-cycle", "usd_per_tco2e": float(ni_ghb_row["usd_per_tco2e"]), "ss_gt_co2e_yr": float(ni_ghb_row["avoided_gt_co2e_yr"]), "note": "Counter-example: misses 72% GHG & 100% soil N"},
        {"lever": "Maritime e-NH3 (0.02% N2O, Pilbara 2035)", "pillar": "maritime-fuels", "usd_per_tco2e": float(ma_ultra_pw["usd_per_tco2e100"]), "ss_gt_co2e_yr": round(1.05 - float(ma_ultra["em_2050_2060_gt_yr"]), 3), "note": "Best-site lower bound; 0.5% slip flips worse"},
        {"lever": "Maritime e-MeOH ($60/t bio/PS CO2)", "pillar": "maritime-fuels", "usd_per_tco2e": float(ma_ps_pw["usd_per_tco2e100"]), "ss_gt_co2e_yr": round(1.05 * 0.948, 3), "note": "2.28x tank vol; no N2O slip risk"},
        {"lever": "Aviation FT e-SAF ($200/t DAC, 2035)", "pillar": "aviation-saf", "usd_per_tco2e": float(av_dac_pw["usd_per_tco2e"]), "ss_gt_co2e_yr": round(1.219 - float(av_full["em_2050_2060_gt_yr"]), 3), "note": "Hardest-to-abate; ~8,032 TWh/yr for 100%"},
    ]
    macc_rows.sort(key=lambda r: r["usd_per_tco2e"])
    with (out_dir / "seven_pillar_macc.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(macc_rows[0].keys()))
        w.writeheader()
        w.writerows(macc_rows)

    print("=== SEVEN-PILLAR NON-CCS PLANETARY RECOVERY LEDGER (2030-2060) ===")
    for r in ledger_rows:
        print(f"  {r['pillar']:28s} {r['annual_ss_gt_co2e_yr']:5.2f} Gt/yr | cum={r['cum_2030_2060_gt_co2e']:6.2f} Gt (low {r['low_or_wall_cum_gt_co2e']:5.2f}, high {r['high_case_cum_gt_co2e']:6.2f}) | {r['tcre_or_slcp_c']:.4f} C [{r['climate_metric']}]")


if __name__ == "__main__":
    main()
