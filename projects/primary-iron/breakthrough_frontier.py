#!/usr/bin/env python3
"""
Step 6: Inverse-design zero-subsidy breakthrough frontiers and global 2030-2060
planetary CO2 / TCRE warming ledger.

1. Uses actual Pilbara 5-year ERA5 LP-calibrated energy-system costs to map the
   EXACT parameter contours where each BF-grade zero-carbon route crosses
   strictly below unsubsidized BF-BOF ($458/t Pilbara new-build, $530/t OECD
   seaborne new-build; $0/t CO2 carbon price):
     - Acidic EW: (current density j x cell-house CAPEX) at V_cell = 1.9 / 2.1 / 2.31 V
     - Alkaline EW: (SiO2 dissolution fraction x cell-house CAPEX) at j = 1000/1800/3000 A/m2
     - MOE: (V_cell x P_min turndown) evaluated via REAL HiGHS LP on Pilbara 2023!
     - H2-DRI-ESF-FB: (electrolyzer CAPEX x H2 storage CAPEX) via REAL HiGHS LP!

2. Quantifies the global DR-grade ore resource wall vs BF-grade unlock across
   Worldsteel 2024-2025 regional primary (BF-BOF) crude steel output (~1,359 Mt/yr)
   and computes cumulative 2030-2060 technically addressable CO2 and IPCC AR6
   TCRE warming equivalent (0.45 C / 1,000 Gt CO2, range 0.27-0.63 C).

Outputs:
  projects/primary-iron/results/frontier_contours.csv
  projects/primary-iron/results/global_impact.csv
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List

import numpy as np

import dispatch_lcos as dl
import electrochem_physics as ep
import thermochemistry as tc
from renewables import NPZ_PATH

OUT_DIR = Path(__file__).resolve().parent / "results"


def load_lcos_map() -> Dict:
    m = {}
    with (OUT_DIR / "regional_lcos.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            m[(r["region_id"], r["era"], r["route"], r["firm_ppa"])] = r
    return m


def main() -> None:
    lcos = load_lcos_map()
    ores = tc.load_ores()
    pilb_ore = ores["PILBARA_62"]
    data = np.load(NPZ_PATH)
    # Use 2023 Pilbara slice for exact LP frontier sweeps (fast & verified close to 5-yr)
    s0, s1 = 8760 * 2, 8760 * 3
    pv_23 = data["pilbara_pv"][s0:s1]
    w_23 = data["pilbara_wind"][s0:s1]

    bf_pilb_new = float(lcos[("Pilbara", "ref", "BF_BOF_NEW", "none")]["lcos_usd_t"])
    bf_pilb_rel = float(lcos[("Pilbara", "ref", "BF_BOF_RELINE", "none")]["lcos_usd_t"])
    bf_kr_new = float(lcos[("Korea_Pohang", "ref", "BF_BOF_NEW", "none")]["lcos_usd_t"])
    print(f"Benchmarks ($0/t CO2): Pilbara BF new=${bf_pilb_new:.1f}, reline=${bf_pilb_rel:.1f}; Korea BF new=${bf_kr_new:.1f}")

    # Anchor Pilbara 2035 power/CF constants from actual LP
    acid_ref = lcos[("Pilbara", "2035", "ACID_EW_DRAIN_EAF", "islanded")]
    alk_ref = lcos[("Pilbara", "2035", "ALK_EW_DIR_EAF", "islanded")]
    acid_pwr = float(acid_ref["implied_power_usd_mwh"])
    acid_cf = float(acid_ref["red_cf"])
    alk_pwr = float(alk_ref["implied_power_usd_mwh"])
    alk_cf = float(alk_ref["red_cf"])
    print(f"LP anchors (Pilbara 2035): Acid EW pwr=${acid_pwr:.1f}/MWh CF={acid_cf:.2f}; Alk EW pwr=${alk_pwr:.1f}/MWh CF={alk_cf:.2f}")

    # Exact Pilbara -> Pohang 2035 freight+remelt adders (matching iron_trade.py!)
    kr_elec_35 = 75.0
    add_acid_kr = 20.0 * 1.015 + 0.50 * (kr_elec_35 - acid_pwr) + 8.0
    add_alk_kr = 20.0 * 1.015 + 0.50 * (kr_elec_35 - alk_pwr) + 8.0
    add_moe_kr = 20.0 * 1.015 + 0.48 * kr_elec_35 + 35.0 + 12.0
    f_rows: List[Dict] = []

    # 1. Acidic EW breakthrough frontier: (j x cell_capex x V_cell) incl. actual 2035 V=2.72 V!
    crf_ch = dl.CRF_20 + 0.035
    bop_ann_35 = 330.0 * (dl.CRF_25 + 0.025)
    for V_target in (1.90, 2.10, 2.31, 2.72):
        for j in (500, 1000, 1500, 2000, 3000, 4000):
            for ch_capex_m2 in (400, 700, 1050, 1600, 2400):
                rp = ep.model_acid_ew(pilb_ore, era="2035", j_a_m2=float(j), cell_capex_usd_m2=float(ch_capex_m2))
                fe_plate_kg = tc.STEEL_FE_FRAC * 1000.0 / 0.98
                q_f = tc.fe2o3_electrolysis_limits(298.15)["faraday_Ah_kg_Fe"]
                ew_ac = (fe_plate_kg * q_f * V_target / rp["eta_F"]) / 1e6 / tc.RECTIFIER_EFF
                tot_mwh = ew_ac + rp["aux_MWh_t"] + rp["melter_MWh_t"]
                ch_ann = (rp["cell_area_m2_per_tpy"] * ch_capex_m2) * crf_ch / acid_cf
                bop_ann = bop_ann_35 * (0.65 + 0.35 / acid_cf)
                stk_ann = float(acid_ref["stockpile_usd_t"])
                cost = (tot_mwh * acid_pwr + ch_ann + bop_ann + stk_ann
                        + (rp["ore_kg_t"] / 1000.0) * 70.0 + rp["chem_flux_pellet_usd_t"] + rp["non_energy_opex_usd_t"])
                kr_landed = cost * 1.015 + add_acid_kr
                f_rows.append({
                    "route": "ACID_EW_DRAIN_EAF", "param1_name": "j_A_m2", "param1": j,
                    "param2_name": "cell_capex_usd_m2", "param2": ch_capex_m2,
                    "param3_name": "V_cell_V", "param3": V_target,
                    "lcos_pilbara_2035_usd_t": cost,
                    "beats_bf_pilb_new": int(cost < bf_pilb_new),
                    "beats_bf_pilb_reline": int(cost < bf_pilb_rel),
                    "beats_bf_korea_landed": int(kr_landed < bf_kr_new),
                    "method": "LP-anchored fixed-CF (upper bound at low j/high capex)",
                })

    # 2. Alkaline EW breakthrough frontier: (f_diss_sio2 x cell_capex x j)
    for j in (1000, 1800, 3000):
        for f_diss in (0.00, 0.10, 0.25, 0.50, 0.80):
            for ch_capex_m2 in (400, 850, 1200, 1800):
                rp = ep.model_alk_ew(pilb_ore, era="2035", beneficiate=False, j_a_m2=float(j),
                                     f_diss_sio2=f_diss, f_diss_al2o3=0.8 * f_diss, cell_capex_usd_m2=float(ch_capex_m2))
                ch_ann = (rp["cellhouse_capex_tpy_at_cf1"]) * crf_ch / alk_cf
                bop_ann = rp["bop_capex_t_yr"] * (dl.CRF_25 + 0.025) * (0.65 + 0.35 / alk_cf)
                stk_ann = float(alk_ref["stockpile_usd_t"])
                cost = (rp["total_elec_MWh_t"] * alk_pwr + ch_ann + bop_ann + stk_ann
                        + (rp["ore_kg_t"] / 1000.0) * 70.0 + rp["chem_flux_pellet_usd_t"] + rp["non_energy_opex_usd_t"])
                kr_landed = cost * 1.015 + add_alk_kr
                f_rows.append({
                    "route": "ALK_EW_DIR_EAF", "param1_name": "f_diss_sio2", "param1": f_diss,
                    "param2_name": "cell_capex_usd_m2", "param2": ch_capex_m2,
                    "param3_name": "j_A_m2", "param3": j,
                    "lcos_pilbara_2035_usd_t": cost,
                    "beats_bf_pilb_new": int(cost < bf_pilb_new),
                    "beats_bf_pilb_reline": int(cost < bf_pilb_rel),
                    "beats_bf_korea_landed": int(kr_landed < bf_kr_new),
                    "method": "LP-anchored fixed-CF (upper bound at low j/high capex)",
                })

    # 3. MOE breakthrough frontier: REAL HiGHS Dual-IPM LP over (V_cell x P_min)
    #    When P_min < 1.0, use MOE_PIG_FLEX so lowering P_min actually unlocks flexing with cold pig iron!
    print("\n--- MOE Breakthrough Frontier (Real HiGHS LP, Pilbara 2035, dt=1h) ---")
    for V_target in (2.20, 2.50, 2.85, 3.30):
        for p_min in (0.35, 0.55, 0.784, 0.90):
            rp = ep.model_moe(pilb_ore, era="2035", p_min_override=p_min)
            if p_min < 0.95:
                rp["route"] = "MOE_PIG_FLEX"
            fe_kg = tc.STEEL_FE_FRAC * 1000.0
            q_f = tc.fe2o3_electrolysis_limits(1873.15)["faraday_Ah_kg_Fe"]
            moe_dc = (fe_kg * q_f * V_target / rp["eta_F"]) / 1e6
            rp["moe_ac_MWh_t"] = max(moe_dc, 2.65 / 0.85) / tc.RECTIFIER_EFF
            rp["total_elec_MWh_t"] = rp["moe_ac_MWh_t"] + rp["aux_MWh_t"]
            lp = dl.build_and_solve_lp(pv_23, w_23, "pilbara", "2035", "tank", rp, dt_h=1, verify_residuals=True)
            full = dl.add_non_energy_costs(lp, rp, 70.0)
            cost = full["lcos_usd_t"]
            print(f"  MOE V={V_target:.2f}V, P_min={p_min:.3f} => ${cost:6.1f}/t (CF={full['red_cf']:.2f}, BESS={full['bess_mwh_per_tph']:.1f} MWh/tph)")
            f_rows.append({
                "route": "MOE", "param1_name": "V_cell_V", "param1": V_target,
                "param2_name": "P_min_turndown", "param2": p_min,
                "param3_name": "elec_MWh_t", "param3": rp["total_elec_MWh_t"],
                "lcos_pilbara_2035_usd_t": cost,
                "beats_bf_pilb_new": int(cost < bf_pilb_new),
                "beats_bf_pilb_reline": int(cost < bf_pilb_rel),
                "beats_bf_korea_landed": int(cost * 1.015 + add_moe_kr < bf_kr_new),
                "method": "HiGHS Dual-IPM LP (2023 ERA5, dt=1h)",
            })

    # 4. H2-DRI-ESF-FB breakthrough frontier: REAL HiGHS Dual-IPM LP over (electrolyzer $/kW x H2 storage $/kg)
    print("\n--- H2-DRI-ESF-FB Breakthrough Frontier (Real HiGHS LP, Pilbara 2035, dt=2h) ---")
    for ely_kw in (250.0, 450.0, 550.0, 950.0):
        for h2_cap_kg in (35.0, 150.0, 400.0, 600.0):
            rp = ep.model_h2_dri(pilb_ore, "ESF_FB", era="2035", use_biocarbon=False)
            rp["electrolyzer_capex_kw"] = ely_kw
            h_crf = dl.CRF_25 if h2_cap_kg >= 300 else dl.CRF_30
            lp = dl.build_and_solve_lp(
                pv_23, w_23, "pilbara", "2035", "tank", rp, dt_h=2,
                h2_store_capex_override=(h2_cap_kg, h_crf), verify_residuals=True
            )
            full = dl.add_non_energy_costs(lp, rp, 70.0)
            cost = full["lcos_usd_t"]
            print(f"  FB-ESF ely=${ely_kw:5.0f}/kW, H2s=${h2_cap_kg:3.0f}/kg => ${cost:6.1f}/t (CF={full['red_cf']:.2f}, H2_store={full['h2_store_kg_per_tph']:.0f} kg/tph)")
            fb_orig_pwr = float(full["implied_power_usd_mwh"])
            esf_bof_mwh = rp["melter_MWh_t"] + 0.095
            fb_kr_landed = cost * 1.015 + 20.0 * 1.015 + esf_bof_mwh * (kr_elec_35 - fb_orig_pwr) + 0.125 * kr_elec_35 + 18.0
            f_rows.append({
                "route": "H2_DRI_ESF_FB", "param1_name": "ely_capex_usd_kw", "param1": ely_kw,
                "param2_name": "h2_store_usd_kg", "param2": h2_cap_kg,
                "param3_name": "sec_kwh_kg", "param3": rp["electrolyzer_sec_kwh_kg"],
                "lcos_pilbara_2035_usd_t": cost,
                "beats_bf_pilb_new": int(cost < bf_pilb_new),
                "beats_bf_pilb_reline": int(cost < bf_pilb_rel),
                "beats_bf_korea_landed": int(fb_kr_landed < bf_kr_new),
                "method": "HiGHS Dual-IPM LP (2023 ERA5, dt=2h)",
            })

    with (OUT_DIR / "frontier_contours.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(f_rows[0].keys()))
        w.writeheader()
        w.writerows(f_rows)

    # 5. Global 2030-2060 Planetary CO2 & TCRE Warming Ledger
    # Worldsteel 2024-2025 approximate BF-BOF primary steel production (Mt crude steel / yr)
    regional_bf = [
        ("China",            880.0, 2.05, 0.08, "Mostly BF-grade; shrinking long-run to ~600 Mt via scrap"),
        ("India",            110.0, 2.25, 0.05, "Rapid growth to ~250 Mt by 2050; high-Al2O3 Odisha ores"),
        ("Japan_Korea",      105.0, 1.98, 0.12, "Seaborne Pilbara/Carajas importers; zero domestic salt caverns"),
        ("EU_27_UK",          78.0, 1.92, 0.28, "DR-pellet constrained unless Swedish/Brazilian expansion"),
        ("Russia_CIS",        68.0, 2.15, 0.15, "Integrated domestic ore + coal"),
        ("ASEAN_Rest_Asia",   55.0, 2.20, 0.05, "Rapid growth to ~130 Mt by 2050; BF-grade seaborne"),
        ("Americas",          48.0, 1.95, 0.35, "Brazil high-grade DR hub; US salt cavern corridor"),
        ("MENA_Africa",       15.0, 2.00, 0.65, "Already heavily DRI-gas; low-cost solar expansion"),
    ]
    total_bf_2025 = sum(r[1] for r in regional_bf)
    baseline_co2_2025 = sum(r[1] * r[2] for r in regional_bf) / 1000.0  # Gt CO2/yr

    # DR-grade seaborne + domestic pellet ceiling: ~200-250 Mt/yr primary steel equivalent
    dr_cap_mt = 220.0
    # 2030-2060 primary steel demand trajectory (linearized annual knots: flat-to-slightly-down as scrap rises)
    # 2025: 1,359 Mt -> 2030: 1,380 Mt -> 2040: 1,340 Mt -> 2050: 1,240 Mt -> 2060: 1,100 Mt
    def primary_demand_mt(year: int) -> float:
        pts = [(2025, total_bf_2025), (2030, 1380.0), (2040, 1340.0), (2050, 1240.0), (2060, 1100.0)]
        for (y0, v0), (y1, v1) in zip(pts[:-1], pts[1:]):
            if y0 <= year <= y1:
                return v0 + (v1 - v0) * (year - y0) / (y1 - y0)
        return pts[-1][1]

    # Compare 3 technical-potential scenarios over 2030-2060 (31 years, strictly labeled as technical potential!)
    # Net CO2 avoided per tonne replaced = (BF 2.05 t/t - Low-C 0.08 t/t) = 1.97 t/t (conservative biocarbon/EW avg)
    delta_co2_t_per_t = 2.05 - 0.08
    scenarios = [
        ("DR_Grade_Only_Wall",     lambda y: min(dr_cap_mt, max(0.0, (y - 2029) / 15.0 * dr_cap_mt))),
        ("Moderate_BF_Unlock",     lambda y: min(0.65 * primary_demand_mt(y), max(0.0, (y - 2029) / 25.0 * primary_demand_mt(y)))),
        ("Rapid_BF_Unlock_2050",   lambda y: min(primary_demand_mt(y), max(0.0, (y - 2029) / 21.0 * primary_demand_mt(y)))),
        ("Rapid_BF_Residual_0.23", lambda y: min(primary_demand_mt(y), max(0.0, (y - 2029) / 21.0 * primary_demand_mt(y)))),
    ]
    g_rows: List[Dict] = []
    # 1. Baseline regional snapshot
    for reg, mt, ef, dr_sh, note in regional_bf:
        g_rows.append({
            "table": "regional_2025", "name": reg, "mt_yr": mt, "co2_intensity_t_t": ef,
            "annual_gt_co2": mt * ef / 1000.0, "dr_accessible_share": dr_sh,
            "cum_gt_co2_2030_2060": "", "tcre_C_central": "", "tcre_C_low": "", "tcre_C_high": "", "note": note,
        })
    # 2. Cumulative 2030-2060 technical potential scenarios (IPCC AR6 TCRE: 0.45 C / 1000 Gt, 0.27-0.63)
    print("\n=== GLOBAL 2030-2060 TECHNICAL ADDRESSABLE CO2 (NOT ADOPTION FORECAST) ===")
    print(f"  2025 BF-BOF primary baseline: {total_bf_2025:.0f} Mt/yr | {baseline_co2_2025:.2f} Gt CO2/yr")
    for sname, cap_fn in scenarios:
        d_ef = (2.05 - 0.233) if "Residual_0.23" in sname else delta_co2_t_per_t
        cum_gt = sum(cap_fn(y) * d_ef / 1000.0 for y in range(2030, 2061))
        mt_2050 = cap_fn(2050)
        tcre_c = cum_gt * 0.45 / 1000.0
        tcre_lo = cum_gt * 0.27 / 1000.0
        tcre_hi = cum_gt * 0.63 / 1000.0
        print(f"  {sname:24s} | 2050={mt_2050:6.0f} Mt/yr | cum_2030_60={cum_gt:5.1f} Gt CO2 | TCRE={tcre_c:.4f} C [{tcre_lo:.4f}-{tcre_hi:.4f}]")
        g_rows.append({
            "table": "scenario_2030_2060", "name": sname, "mt_yr": mt_2050, "co2_intensity_t_t": d_ef,
            "annual_gt_co2": mt_2050 * d_ef / 1000.0, "dr_accessible_share": mt_2050 / primary_demand_mt(2050),
            "cum_gt_co2_2030_2060": cum_gt, "tcre_C_central": tcre_c, "tcre_C_low": tcre_lo, "tcre_C_high": tcre_hi,
            "note": "Technical addressable potential only; IPCC AR6 TCRE 0.45 C/Tt (0.27-0.63); no adoption implied.",
        })
    with (OUT_DIR / "global_impact.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(g_rows[0].keys()))
        w.writeheader()
        w.writerows(g_rows)
    print(f"Saved {len(f_rows)} frontier rows, {len(g_rows)} global impact rows.")


if __name__ == "__main__":
    main()
