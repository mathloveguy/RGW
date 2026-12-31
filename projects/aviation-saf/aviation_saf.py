"""Audit-hardened thermodynamics, feedstock ceilings, Lee et al. (2021) Table 2
ERF budget, contrail-cirrus GWP100 avoidance, and realistic Breguet aircraft
range wall (with 15% reserve fuel & LH2 tank gravimetric index/drag penalty).

Baselines anchored to:
  - IEA / ICCT global jet fuel demand: 320 Mt/yr (LHV = 43.2 MJ/kg = 12.0 MWh/t)
      * Combustion CO2 (TTW): 3.16 t CO2/t jet -> 1.011 Gt CO2/yr
      * Well-to-tank (WTT):   0.65 t CO2e/t jet -> 0.208 Gt CO2e/yr
      * Total WTW:            3.81 t CO2e/t jet -> 1.219 Gt CO2e/yr
  - Lee et al. (2021) Atmos. Environ. 244, 117834 Table 2 (2018 ERF, mW/m2):
      * CO2: +34.3 | Contrail cirrus: +57.4 | NOx net: +17.5
      * SWV (NOx-CH4): -3.2 | Direct H2O: +2.0 | Soot: +0.9 | Sulfate: -7.4
      * Rounding/MC residual: -0.6 -> net reported total = +100.9 mW/m2
      * (Aerosol-cloud interaction undetermined; 2018 CO2 ~1.034 Gt vs 2025 1.011 Gt)
  - Lee et al. (2021) Table 5 contrail cirrus GWP100 = 0.63 (vs GWP20 = 2.32):
      * Annual contrail GWP100 proxy = 0.63 * 1.011 = 0.637 Gt CO2e100/yr
      * Kept STRICTLY separate from cumulative CO2 TCRE!
  - Teoh et al. (2020) ideal Japan airspace benchmark: 1.7% flights rerouted,
    +0.014% fuel burn, -59.3% contrail EF. Operational cases below apply
    conservative forecast-limited fleet fuel penalties (+0.25% to +1.00%).
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

G_ACC = 9.80665
LHV_JET_MJ_KG = 43.2
LHV_JET_MWH_T = LHV_JET_MJ_KG / 3.6  # 12.0 MWh/t
GLOBAL_JET_MT_YR = 320.0
FOSSIL_TTW_T_T = 3.16
FOSSIL_WTT_T_T = 0.65
FOSSIL_WTW_T_T = FOSSIL_TTW_T_T + FOSSIL_WTT_T_T  # 3.81 t CO2e/t jet
FOSSIL_PRICE_USD_T = 850.0  # 2025 avg Jet-A1 ($2.60/gal equiv)
TCRE_C_PER_GT_CO2 = 0.00045

# Lee et al. (2021) Table 2 ERF budget (mW/m2)
ERF_CO2_MW_M2 = 34.3
ERF_CONTRAIL_MW_M2 = 57.4
ERF_NOX_MW_M2 = 17.5
ERF_SWV_NOX_MW_M2 = -3.2
ERF_H2O_DIRECT_MW_M2 = 2.0
ERF_SOOT_MW_M2 = 0.9
ERF_SULFATE_MW_M2 = -7.4
ERF_RESIDUAL_MW_M2 = -0.6
ERF_TOTAL_MW_M2 = 100.9

# Lee et al. (2021) Table 5 contrail cirrus GWP100 = 0.63
CONTRAIL_GWP100_LEE2021 = 0.63
CONTRAIL_BASE_GT_CO2E100 = (GLOBAL_JET_MT_YR * FOSSIL_TTW_T_T / 1000.0) * CONTRAIL_GWP100_LEE2021  # 0.637 Gt/yr

# Exact FT e-SAF stoichiometry (CH2 monomer, M=14.0266; 85% RWGS+FT carbon eff.)
FT_CARBON_EFF = 0.85
FT_CO2_T_PER_T_JET = (44.0095 / 14.0266) / FT_CARBON_EFF       # 3.691 t CO2/t jet
FT_H2_T_PER_T_JET = (6.0 * 1.00794 / 14.0266) / FT_CARBON_EFF  # 0.507 t H2/t jet
FT_ELEC_MWH_T = FT_H2_T_PER_T_JET * 47.5 + 1.0                 # 25.09 MWh_e/t jet (excl. DAC)
DAC_ELEC_MWH_T = FT_CO2_T_PER_T_JET * 0.50                     # 1.85 MWh_e/t jet (low-T sorbent fans/pumps)
DAC_HEAT_MWH_TH_T = FT_CO2_T_PER_T_JET * 1.50                  # 5.54 MWh_th/t jet (pre-FT waste-heat integration)
LH2_LIQ_KWH_KG = 12.2                                          # current large-scale LH2 liquefaction (target 6-8)
LH2_ELEC_MWH_T = 0.360 * (47.5 + LH2_LIQ_KWH_KG)               # 21.49 MWh_e/t Jet-A1 LHV eq


@dataclass(frozen=True)
class SafPathway:
    name: str
    cost_usd_t_jet: float
    wtw_co2e_t_t: float
    supply_cap_mt_yr: float
    contrail_red_frac: float
    h2_ft_elec_mwh_t: float
    dac_elec_mwh_t: float
    dac_heat_mwh_th_t: float
    note: str


def build_pathways() -> list[SafPathway]:
    h2_2035 = 2600.0
    ps_cost = FT_H2_T_PER_T_JET * h2_2035 + FT_CO2_T_PER_T_JET * 60.0 + 550.0
    dac_cost = FT_H2_T_PER_T_JET * h2_2035 + FT_CO2_T_PER_T_JET * 200.0 + 550.0
    dac_high_ft = FT_H2_T_PER_T_JET * h2_2035 + FT_CO2_T_PER_T_JET * 200.0 + 850.0
    dac_2026 = FT_H2_T_PER_T_JET * 4500.0 + FT_CO2_T_PER_T_JET * 350.0 + 750.0
    lh2_cost_eq = 0.360 * 4800.0 + 350.0  # 0.360 t H2/t jet eq * $4.80/kg + $350/t airport/cryo adder
    return [
        SafPathway("JET_A1_FOSSIL", FOSSIL_PRICE_USD_T, FOSSIL_WTW_T_T, 1000.0, 0.0, 0.0, 0.0, 0.0,
                   "2025 baseline Jet-A1 ($850/t, 3.16 TTW + 0.65 WTT)"),
        SafPathway("HEFA_WASTE_UCO", 1650.0, 0.72, 38.0, 0.25, 0.3, 0.0, 0.0,
                   "Waste cooking oil/tallow/PFAD; hard 38 Mt/yr (11.9%) global ceiling"),
        SafPathway("ATJ_ETHANOL_CROP", 1850.0, 1.45, 75.0, 0.20, 0.8, 0.0, 0.0,
                   "Alcohol-to-jet crop ethanol (ILUC/food-competition cap ~75 Mt/yr)"),
        SafPathway("ESAF_FT_PS_CO2_2035", ps_cost, 0.19, 120.0, 0.35, FT_ELEC_MWH_T, 0.0, 0.0,
                   "FT PtL w/ $2.6/kg H2 + $60/t bio/PS CO2 ($550/t FT; ~0.19 t WTW)"),
        SafPathway("ESAF_FT_DAC_CO2_2035", dac_cost, 0.19, 1000.0, 0.35, FT_ELEC_MWH_T, DAC_ELEC_MWH_T, DAC_HEAT_MWH_TH_T,
                   "FT PtL w/ $2.6/kg H2 + $200/t DAC ($550/t FT; 26.9 MWh_e + 5.5 MWh_th/t)"),
        SafPathway("ESAF_FT_DAC_HIGH_FT", dac_high_ft, 0.19, 1000.0, 0.35, FT_ELEC_MWH_T, DAC_ELEC_MWH_T, DAC_HEAT_MWH_TH_T,
                   "Sensitivity: upper-range $850/t FT+hydrocracking CAPEX/OPEX"),
        SafPathway("ESAF_FT_DAC_2026", dac_2026, 0.35, 1000.0, 0.35, 27.5, DAC_ELEC_MWH_T, DAC_HEAT_MWH_TH_T,
                   "2026 early-FOAK FT PtL ($4.5/kg H2, $350/t DAC, $750/t FT)"),
        SafPathway("LH2_REGIONAL_SHORT_HAUL", lh2_cost_eq, 0.12, 85.0, 0.30, LH2_ELEC_MWH_T, 0.0, 0.0,
                   "Cryo LH2 (12.2 kWh/kg liq.; 2.6x H2O contrail sign uncertainty)"),
    ]


def contrail_avoidance_cases() -> list[dict]:
    """Operational ISSR rerouting cases anchored to Lee et al. (2021) GWP100 = 0.63.

    Fleet fuel penalties (+0.25% to +1.00%) are conservative operational allowances
    above Teoh et al. (2020) ideal Japan airspace (+0.014%, 1.7% flights, -59.3% EF).
    Contrail cuts ordered monotonically (60% / 55% / 45%). Priced on current fossil
    Jet-A1 ($850/t); short-lived ERF proxy kept strictly separate from CO2 TCRE!
    """
    rows = []
    cases = [
        ("OPTIMISTIC_2PCT_ISSR", 1.7, 0.25, 60.0, 1.01),
        ("CENTRAL_2PCT_ISSR",    2.0, 0.50, 55.0, CONTRAIL_BASE_GT_CO2E100),  # 0.637 Gt/yr (Lee 2021 GWP100=0.63!)
        ("CONSERVATIVE_4PCT",    4.0, 1.00, 45.0, 0.45),
    ]
    for name, fl_pct, pen_pct, cut_pct, base_gt in cases:
        extra_fuel_mt = GLOBAL_JET_MT_YR * (pen_pct / 100.0)
        extra_fuel_usd_b = extra_fuel_mt * FOSSIL_PRICE_USD_T / 1000.0
        extra_co2_gt = extra_fuel_mt * FOSSIL_WTW_T_T / 1000.0
        gross_contrail_cut_gt = base_gt * (cut_pct / 100.0)
        net_cut_gt = gross_contrail_cut_gt - extra_co2_gt
        erf_cut_mw_m2 = ERF_CONTRAIL_MW_M2 * (cut_pct / 100.0)
        usd_per_t = (extra_fuel_usd_b / net_cut_gt) if net_cut_gt > 0 else float("inf")
        rows.append({
            "case": name,
            "flights_rerouted_pct": fl_pct,
            "fleet_fuel_penalty_pct": pen_pct,
            "contrail_erf_cut_pct": cut_pct,
            "erf_cut_mw_m2": round(erf_cut_mw_m2, 2),
            "extra_fuel_mt_yr": round(extra_fuel_mt, 2),
            "extra_co2_mt_yr": round(extra_co2_gt * 1000.0, 2),
            "annual_cost_b_usd": round(extra_fuel_usd_b, 2),
            "proxy_contrail_gt_co2e100_base": round(base_gt, 3),
            "net_proxy_gt_co2e100_yr": round(net_cut_gt, 3),
            "usd_per_proxy_tco2e100": round(usd_per_t, 2),
        })
    return rows


def aircraft_range_wall() -> list[dict]:
    """Realistic Breguet range equation (with 15% reserve fuel & LH2 tank GI/drag)."""
    rows = []
    # Battery (linear, constant mass, incl. 15% reserve fraction!)
    reserve = 0.15
    for label, e_kwh_kg, eta, ld, frac in [
        ("BATT_REGIONAL_250Wh_kg", 0.25, 0.72, 17.0, 0.30),
        ("BATT_REGIONAL_400Wh_kg", 0.40, 0.72, 18.0, 0.30),
        ("BATT_FUTURE_500Wh_kg",   0.50, 0.75, 20.0, 0.35),
    ]:
        r_km = (e_kwh_kg * 3.6e6 * eta * ld / G_ACC) * (frac * (1.0 - reserve)) / 1000.0
        rows.append({
            "aircraft_propulsion": label,
            "spec_energy_kwh_kg": e_kwh_kg,
            "eta_total": eta,
            "lift_to_drag": ld,
            "energy_mass_frac": frac,
            "reserve_frac": reserve,
            "max_range_km": round(r_km, 0),
            "max_range_nm": round(r_km / 1.852, 0),
            "covers_transatlantic_5500km": r_km >= 5500.0,
        })
    # Liquid fuels (logarithmic Breguet with realistic L/D, usable fuel after 15% reserve!)
    # LH2 narrowbody: cryo tank GI = 0.35 -> 7.0% usable H2 mass (tank ~13% -> 20% MTOW total), L/D = 15.0 (drag!)
    # Jet-A1 A320neo: L/D = 16.0, 24% fuel (~5,840 km usable vs 6,300 km published!)
    # Jet-A1 B777-300ER: L/D = 18.0, 41% fuel (~12,180 km usable vs 13,650 km published!)
    for label, lhv_mj_kg, eta, ld, frac in [
        ("LH2_NARROWBODY_GI35", 120.0, 0.38, 15.0, 0.07),
        ("JET_A1_A320_CLASS",    43.2, 0.36, 16.0, 0.24),
        ("JET_A1_B777_WIDEBODY", 43.2, 0.38, 18.0, 0.41),
    ]:
        usable = frac * (1.0 - reserve)
        r_km = (lhv_mj_kg * 1e6 * eta * ld / G_ACC) * math.log(1.0 / (1.0 - usable)) / 1000.0
        rows.append({
            "aircraft_propulsion": label,
            "spec_energy_kwh_kg": round(lhv_mj_kg / 3.6, 2),
            "eta_total": eta,
            "lift_to_drag": ld,
            "energy_mass_frac": frac,
            "reserve_frac": reserve,
            "max_range_km": round(r_km, 0),
            "max_range_nm": round(r_km / 1.852, 0),
            "covers_transatlantic_5500km": r_km >= 5500.0,
        })
    return rows


def main() -> None:
    out = Path(__file__).parent / "results"
    out.mkdir(parents=True, exist_ok=True)

    pws = build_pathways()
    prows = []
    for p in pws:
        d_em = FOSSIL_WTW_T_T - p.wtw_co2e_t_t
        d_cost = p.cost_usd_t_jet - FOSSIL_PRICE_USD_T
        ab = round(d_cost / d_em, 1) if d_em > 0.05 else 0.0
        prows.append({
            "pathway": p.name,
            "cost_usd_t_jet": round(p.cost_usd_t_jet, 1),
            "cost_ratio_vs_jet_a1": round(p.cost_usd_t_jet / FOSSIL_PRICE_USD_T, 2),
            "wtw_co2e_t_t": round(p.wtw_co2e_t_t, 2),
            "avoided_pct": round(100.0 * d_em / FOSSIL_WTW_T_T, 1),
            "usd_per_tco2e": ab,
            "supply_cap_mt_yr": p.supply_cap_mt_yr,
            "share_of_320mt_pct": round(min(100.0, 100.0 * p.supply_cap_mt_yr / GLOBAL_JET_MT_YR), 1),
            "contrail_red_frac": p.contrail_red_frac,
            "h2_ft_elec_mwh_t": round(p.h2_ft_elec_mwh_t, 2),
            "dac_elec_mwh_t": round(p.dac_elec_mwh_t, 2),
            "dac_heat_mwh_th_t": round(p.dac_heat_mwh_th_t, 2),
            "note": p.note,
        })
        print(f"[AV] {p.name:24s} ${p.cost_usd_t_jet:7.1f}/t ({p.cost_usd_t_jet/FOSSIL_PRICE_USD_T:.2f}x) | WTW={p.wtw_co2e_t_t:.2f} | $/t={ab:6.1f}")

    with (out / "saf_pathways.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(prows[0].keys()))
        w.writeheader()
        w.writerows(prows)

    crows = contrail_avoidance_cases()
    with (out / "contrail_avoidance.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(crows[0].keys()))
        w.writeheader()
        w.writerows(crows)
    for r in crows:
        print(f"[CON] {r['case']:22s} fuel+{r['fleet_fuel_penalty_pct']}% -> -{r['erf_cut_mw_m2']} mW/m2 | proxy ${r['usd_per_proxy_tco2e100']}/tCO2e100")

    rrows = aircraft_range_wall()
    with (out / "aircraft_range_wall.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rrows[0].keys()))
        w.writeheader()
        w.writerows(rrows)
    for r in rrows:
        print(f"[RNG] {r['aircraft_propulsion']:26s} {r['max_range_km']:6.0f} km ({r['max_range_nm']:5.0f} nm) transatl={r['covers_transatlantic_5500km']}")

    # Cumulative 2030-2060 CO2-only ledger (flat 320 Mt/yr BAU + 2%/yr growth sensitivity!)
    def _cum(e30: float, e50: float) -> float:
        return sum(e30 + min(1.0, (y - 2030.0) / 20.0) * (e50 - e30) for y in range(2030, 2061))

    bau_gt = GLOBAL_JET_MT_YR * FOSSIL_WTW_T_T / 1000.0
    bau_cum = _cum(bau_gt, bau_gt)
    bau_2pct_cum = sum(bau_gt * (1.02 ** (y - 2030)) for y in range(2030, 2061))
    hefa_e50 = ((GLOBAL_JET_MT_YR - 38.0) * FOSSIL_WTW_T_T + 38.0 * 0.72) / 1000.0
    esaf_e50 = (GLOBAL_JET_MT_YR * 0.19) / 1000.0
    lrows = []
    for name, cum_val, e50, contrail_cut in [
        ("BAU_JET_A1_FLAT_320MT", bau_cum, bau_gt, 0.0),
        ("BAU_2PCT_GROWTH_SENS", bau_2pct_cum, bau_gt * (1.02 ** 20), 0.0),
        ("HEFA_MAX_38MT_ONLY", _cum(bau_gt, hefa_e50), hefa_e50, 3.0),
        ("FULL_ESAF_DAC_PLUS_ISSR", _cum(bau_gt, esaf_e50), esaf_e50, 55.0),
    ]:
        av = bau_cum - cum_val if name != "BAU_2PCT_GROWTH_SENS" else 0.0
        lrows.append({
            "scenario": name,
            "em_2030_gt_yr": round(bau_gt, 3),
            "em_2050_2060_gt_yr": round(e50, 3),
            "cum_2030_2060_gt_co2e": round(cum_val, 2),
            "avoided_vs_flat_bau_gt_co2e": round(av, 2),
            "avoided_pct": round(100.0 * av / bau_cum, 1),
            "tcre_co2_warming_avoided_c": round(av * TCRE_C_PER_GT_CO2, 4),
            "contrail_erf_cut_pct_separate": contrail_cut,
        })
    with (out / "aviation_global_ledger.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lrows[0].keys()))
        w.writeheader()
        w.writerows(lrows)
    print(f"Saved 4 CSVs (flat BAU={bau_cum:.2f} Gt, 2%/yr BAU={bau_2pct_cum:.2f} Gt, FULL_ESAF avoids {lrows[3]['avoided_vs_flat_bau_gt_co2e']:.2f} Gt)")


if __name__ == "__main__":
    main()
