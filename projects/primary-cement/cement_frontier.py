"""Inverse-design breakeven frontiers, co-product market asymmetry sensitivities,
and 2030-2060 global cement CO2 ledger (without carbon capture!).

Addresses the decisive policy/R&D questions for zero-carbon primary cement:
1. H2 / O2 / Al2O3 co-product credit sensitivity (clearly separated from zero-credit base!):
   - How does $1.50-$3.00/kg H2 co-product value shift E_SILICATE_BASALT & MG_SILICATE?
   - How does the 145 Mt/yr global Al2O3 market cap ANORTHITE_REFINERY's $350/t credit?
2. Inverse-design breakeven contour for E_SILICATE_BASALT to match OPC ($71.2/t + $P_CO2):
   - Sweeps (electricity $/MWh, cell CAPEX $/t-yr, cell voltage V_cell, feedstock $/t).
   - Quantifies the EXACT technology gap separating today's ~$180-225/t from OPC parity!
3. Global 2030-2060 cumulative CO2 ledger across 4 non-CCS technology stacks:
   - BAU (global avg clinker factor 0.74, coal kilns)
   - LC3_ONLY (global ramp to 80% LC3-50 + e-calciner, coal clinker kiln)
   - LC3_PLUS_EKILN (LC3-50 + electric clinker kiln, leaves 255 kg CO2/t residual)
   - FULL_NON_CCS_STACK (LC3 transition + alumina-capped anorthite 3.5% + BF slag e-cement
     + mafic/basalt electrochemical cement + precast Mg-carbonate net-negative!)
   Uses IPCC AR6 TCRE (0.45 C / 1,000 Gt CO2) for cumulative warming avoided.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

from cement_chem import (
    AL2O3_FROM_ANORTH_T_T,
    FARADAY_KAH_T_ECEM,
    GLOBAL_ALUMINA_MT_YR,
    GLOBAL_CEMENT_MT_YR,
    H2_KG_T_ECEM,
    O2_KG_T_ECEM,
    PATHWAYS,
    PROC_CO2_PER_CLINKER,
    crf,
)

TCRE_C_PER_GT_CO2 = 0.00045
COAL_KG_CO2_MJ = 0.094


def _opc_ref_cost(elec_usd_mwh: float, coal_usd_gj: float = 3.5) -> float:
    """Exact matched-electricity OPC_REF_91 cost (9% WACC, 25 yr)."""
    pw = PATHWAYS["OPC_REF_91"]
    return (
        pw.capex_usd_t_yr * crf(0.09, 25.0)
        + pw.elec_kwh_t * elec_usd_mwh / 1000.0
        + (pw.fuel_mj_t / 1000.0) * coal_usd_gj
        + pw.feedstock_usd_t
        + pw.fixed_om_usd_t
        + pw.var_consum_usd_t
    )


def run_coproduct_sensitivity() -> list[dict]:
    """Quantify net cement cost WITH vs WITHOUT speculative co-product revenues."""
    crf_val = crf(0.09, 25.0)
    elec_usd_mwh = 35.0  # optimistic 2035 low-cost solar/wind LCOE benchmark
    coal_usd_gj = 3.5
    opc_base = _opc_ref_cost(elec_usd_mwh, coal_usd_gj)  # matched $35/MWh OPC ($69.62/t)!
    opc_co2_t = 0.7465
    rows = []
    for name in ("OPC_REF_91", "LC3_50_E_CALC", "E_SILICATE_WOLL", "E_SILICATE_BASALT_SLAG", "ANORTHITE_REFINERY", "MG_SILICATE_CARBONATE"):
        pw = PATHWAYS[name]
        base = (
            pw.capex_usd_t_yr * crf_val
            + pw.elec_kwh_t * elec_usd_mwh / 1000.0
            + (pw.fuel_mj_t / 1000.0) * coal_usd_gj
            + pw.feedstock_usd_t
            + pw.fixed_om_usd_t
            + pw.var_consum_usd_t
        )
        # Sensitivities (NOT in base case!):
        h2_cred_2 = pw.coprod_h2_kg_t * 2.0  # $2/kg green H2 (if usable/collected)
        o2_cred = pw.coprod_o2_kg_t * 0.04  # $40/t O2 (capped local market)
        al2o3_cred_niche = pw.coprod_al2o3_t_t * 350.0  # $350/t SGA (capped at 145 Mt/yr!)
        # Blended global average credit if Al2O3 market saturates at 145 Mt/yr
        if pw.coprod_al2o3_t_t > 0.0:
            al2o3_cap_share = min(1.0, (GLOBAL_ALUMINA_MT_YR / pw.coprod_al2o3_t_t) / GLOBAL_CEMENT_MT_YR)
        else:
            al2o3_cap_share = 0.0
        al2o3_cred_global = al2o3_cred_niche * al2o3_cap_share
        pw_co2_t = (pw.process_co2_kg_t + pw.fuel_mj_t * COAL_KG_CO2_MJ + pw.mineral_co2_uptake_kg_t) / 1000.0
        d_co2 = opc_co2_t - pw_co2_t
        abate_zero = (base - opc_base) / d_co2 if d_co2 > 0.01 else 0.0
        abate_h2 = (base - h2_cred_2 - opc_base) / d_co2 if d_co2 > 0.01 else 0.0

        rows.append(
            {
                "pathway": name,
                "elec_35_base_usd_t": round(base, 2),
                "h2_credit_2usd_kg": round(h2_cred_2, 2),
                "o2_credit_40usd_t": round(o2_cred, 2),
                "al2o3_credit_niche_350": round(al2o3_cred_niche, 2),
                "al2o3_global_cap_share_pct": round(al2o3_cap_share * 100, 1),
                "net_usd_t_with_h2_only": round(base - h2_cred_2, 2),
                "net_usd_t_with_all_niche_credits": round(base - h2_cred_2 - o2_cred - al2o3_cred_niche, 2),
                "net_usd_t_with_capped_global_credits": round(base - h2_cred_2 - o2_cred - al2o3_cred_global, 2),
                "usd_tco2_vs_opc_zero_credit": round(abate_zero, 1),
                "usd_tco2_vs_opc_with_h2": round(abate_h2, 1),
            }
        )
    return rows


def run_breakeven_frontier(faradaic_eff: float = 1.0) -> list[dict]:
    """Grid sweep for E_SILICATE_BASALT_SLAG zero-credit cost & matched-electricity CO2 parity price.

    Auxiliary grinding/leaching power is aligned with cement_chem.py (260 kWh/t).
    Non-energy OPEX interpolates smoothly from $53/t (mature $250/t-yr) to $68/t ($690/t-yr).
    """
    crf_val = crf(0.09, 25.0)
    opc_co2_t = 0.7465
    rows = []
    for elec_mwh in (15.0, 25.0, 35.0, 50.0, 75.0):
        opc_usd = _opc_ref_cost(elec_mwh, coal_usd_gj=3.5)
        for capex_t_yr in (250.0, 400.0, 550.0, 690.0):
            for v_cell in (1.90, 2.30, 2.80):
                elec_kwh = (FARADAY_KAH_T_ECEM * v_cell) / faradaic_eff + 260.0
                # Smooth linear OPEX interpolation between $53/t (@$250) and $68/t (@$690)
                opex = 53.0 + (68.0 - 53.0) * ((capex_t_yr - 250.0) / (690.0 - 250.0))
                cost = capex_t_yr * crf_val + elec_kwh * elec_mwh / 1000.0 + opex
                # Optional $2/kg H2 sensitivity
                cost_h2 = cost - H2_KG_T_ECEM * 2.0
                p_co2_zero = max(0.0, (cost - opc_usd) / opc_co2_t)
                p_co2_h2 = max(0.0, (cost_h2 - opc_usd) / opc_co2_t)
                rows.append(
                    {
                        "elec_usd_mwh": elec_mwh,
                        "opc_matched_usd_t": round(opc_usd, 2),
                        "capex_usd_t_yr": capex_t_yr,
                        "v_cell_v": v_cell,
                        "elec_kwh_t": round(elec_kwh, 0),
                        "cost_zero_credit_usd_t": round(cost, 2),
                        "cost_with_2usd_h2_usd_t": round(cost_h2, 2),
                        "breakeven_co2_zero_credit": round(p_co2_zero, 1),
                        "breakeven_co2_with_h2": round(p_co2_h2, 1),
                        "beats_opc_zero_co2_no_credit": cost <= opc_usd,
                        "beats_opc_zero_co2_with_h2": cost_h2 <= opc_usd,
                    }
                )
    return rows


def run_global_ledger_2030_2060() -> list[dict]:
    """2030-2060 cumulative CO2 & TCRE warming ledger (constant 3.8 Gt/yr cement)."""
    years = np.arange(2030, 2061)
    # Emission intensities (t CO2 / t cement)
    ef_bau = 0.607  # 2025 global avg clinker factor 0.74
    ef_lc3_coal = 0.410  # LC3-50, remaining 50% clinker kiln still coal
    ef_lc3_ekiln = 0.255  # LC3-50 + electric clinker kiln (zero-EF power)
    ef_ecem = 0.0  # basalt/slag/anorthite non-carbonate cement (zero-EF power)
    ef_mg = -0.246  # Mg-carbonate precast (50% permanent uptake, zero-EF power)

    scenarios = {}
    for sname in ("BAU_AVG_074", "LC3_ONLY_COAL_KILN", "LC3_PLUS_EKILN", "FULL_NON_CCS_STACK", "NICHE_ONLY_WOLL_ANORTH_SLAG"):
        ann = []
        for y in years:
            f_ramp = float(np.clip((y - 2030.0) / 20.0, 0.0, 1.0))  # linear 2030->2050
            if sname == "BAU_AVG_074":
                ef = ef_bau
            elif sname == "LC3_ONLY_COAL_KILN":
                # 80% global LC3-50 adoption by 2050
                s_lc3 = 0.80 * f_ramp
                ef = (1.0 - s_lc3) * ef_bau + s_lc3 * ef_lc3_coal
            elif sname == "LC3_PLUS_EKILN":
                s_lc3 = 0.80 * f_ramp
                ef = (1.0 - s_lc3) * ef_bau + s_lc3 * ef_lc3_ekiln
            elif sname == "NICHE_ONLY_WOLL_ANORTH_SLAG":
                # Quantifies why wollastonite (0.03%) + anorthite Al2O3-cap (3.5%)
                # + BF slag (6.5%, shrinking) ONLY covers ~10% of global cement!
                s_niche = (0.0003 + 0.035 + 0.065) * f_ramp
                ef = (1.0 - s_niche) * ef_bau + s_niche * ef_ecem
            else:
                # Full non-CCS stack by 2055:
                # 25% LC3-e-kiln + 45% abundant mafic basalt e-cement + 30% Mg-carbonate precast
                # (zero CCS, zero limestone calcination on 75% of market!)
                f2 = float(np.clip((y - 2030.0) / 25.0, 0.0, 1.0))
                s_ec = 0.45 * f2
                s_mg = 0.30 * f2
                s_lc3 = 0.25 * f2
                ef = (1.0 - s_ec - s_mg - s_lc3) * ef_bau + s_ec * ef_ecem + s_mg * ef_mg + s_lc3 * ef_lc3_ekiln
            ann.append(ef * GLOBAL_CEMENT_MT_YR / 1000.0)  # Gt CO2/yr
        scenarios[sname] = np.array(ann)

    bau_cum = float(np.sum(scenarios["BAU_AVG_074"]))
    rows = []
    for sname, arr in scenarios.items():
        cum = float(np.sum(arr))
        avoided = bau_cum - cum
        rows.append(
            {
                "scenario": sname,
                "em_2030_gt_yr": round(float(arr[0]), 3),
                "em_2050_gt_yr": round(float(arr[20]), 3),
                "em_2060_gt_yr": round(float(arr[30]), 3),
                "cum_2030_2060_gt_co2": round(cum, 2),
                "avoided_vs_bau_gt_co2": round(avoided, 2),
                "avoided_pct": round(100.0 * avoided / bau_cum, 1),
                "tcre_warming_avoided_c": round(avoided * TCRE_C_PER_GT_CO2, 4),
            }
        )
    return rows


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    c_rows = run_coproduct_sensitivity()
    with (out_dir / "cement_coproduct_sensitivity.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(c_rows[0].keys()))
        w.writeheader()
        w.writerows(c_rows)

    f_rows = run_breakeven_frontier()
    with (out_dir / "cement_frontier.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(f_rows[0].keys()))
        w.writeheader()
        w.writerows(f_rows)

    l_rows = run_global_ledger_2030_2060()
    with (out_dir / "cement_global_ledger.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(l_rows[0].keys()))
        w.writeheader()
        w.writerows(l_rows)

    print("=== CO-PRODUCT SENSITIVITY ($35/MWh RE, 9% WACC) ===")
    for r in c_rows:
        print(
            f"  {r['pathway']:24s} zero=${r['elec_35_base_usd_t']:6.1f}/t | "
            f"+H2=${r['net_usd_t_with_h2_only']:6.1f}/t | "
            f"+niche=${r['net_usd_t_with_all_niche_credits']:6.1f}/t (cap={r['al2o3_global_cap_share_pct']}%)"
        )
    print("\n=== BREAKEVEN CHECKS (E_SILICATE_BASALT vs $71.2/t OPC, $0/t CO2) ===")
    hits_zero = [r for r in f_rows if r["beats_opc_zero_co2_no_credit"]]
    hits_h2 = [r for r in f_rows if r["beats_opc_zero_co2_with_h2"]]
    print(f"  Zero-credit parity combos: {len(hits_zero)} / {len(f_rows)}")
    print(f"  With $2/kg H2 credit parity combos: {len(hits_h2)} / {len(f_rows)}")
    if hits_h2:
        print(f"  Easiest +H2 parity: {hits_h2[-1]}")

    print("\n=== GLOBAL 2030-2060 CEMENT CO2 LEDGER (3.8 Gt/yr) ===")
    for r in l_rows:
        print(
            f"  {r['scenario']:28s} cum={r['cum_2030_2060_gt_co2']:5.2f} Gt | "
            f"avoided={r['avoided_vs_bau_gt_co2']:5.2f} Gt ({r['avoided_pct']:4.1f}%) | "
            f"TCRE={r['tcre_warming_avoided_c']:.4f} C"
        )
    print("Saved cement_coproduct_sensitivity.csv, cement_frontier.csv, cement_global_ledger.csv")


if __name__ == "__main__":
    run_all()
