#!/usr/bin/env python3
"""
Coupled electrochemical, gangue-chemistry, ESF smelting, and MOE transient
thermal-freeze physics models for all five primary ironmaking routes across
four benchmark iron ore grades.

Routes (all normalized to 1.000 t liquid crude steel at 1,600 C):
  1. BF_BOF          - Modern Blast Furnace + Basic Oxygen Furnace reference
  2. H2_DRI_EAF      - Shaft H2-DRI + EAF (DR_67 benchmark control)
  3. H2_DRI_ESF_SH   - Shaft H2-DRI (BF pellets) + ESF + BOF
  4. H2_DRI_ESF_FB   - Fluidized-bed H2-DRI (ore fines) + ESF + BOF
  5. ALK_EW_EAF      - Low-temp alkaline Fe electrowinning (110 C, 50% NaOH) + EAF
                       (variants: direct ore + Bayer lime regen vs beneficiated)
  6. ACID_EW_EAF     - Low-temp acidic Fe electrowinning (60 C, pH 2.0) + EAF
                       (variants: OER anode vs HOR H2-depolarized anode)
  7. MOE             - High-temp Molten Oxide Electrolysis (1,600 C, Cr-Fe inert anode)

Outputs:
  projects/primary-iron/results/route_physics.csv
  projects/primary-iron/results/moe_freeze.csv
  projects/primary-iron/results/moe_anode_sweep.csv
"""

from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy.integrate import solve_ivp

import thermochemistry as tc


OUT_DIR = Path(__file__).resolve().parent / "results"


# ---------------------------------------------------------------------------
# Route 0: Modern BF-BOF Reference
# ---------------------------------------------------------------------------
def model_bf_bof(ore: tc.OreSpec, coking_coal_usd_t: float = 200.0, pci_usd_t: float = 140.0,
                 ore_price_usd_t: float | None = None, coal_co2_t_per_t: float = 2.85,
                 power_co2_t_mwh: float = 0.45, brownfield_reline: bool = False) -> Dict[str, float]:
    """
    Modern integrated BF-BOF energy, CO2, and unsubsidized cost model.
    Slag penalty: +0.25 kg coke equivalent per kg slag above 200 kg/t crude steel.
    Includes sinter/pelletizing (~$18/t ore equiv), coking conversion, BFG/COG power
    offset (~0.40 MWh/t generated onsite; net external grid draw ~0.12 MWh/t).
    """
    mb = ore.mass_balance_per_t_steel(fe_recovery=0.955, basicity_cao_sio2=1.10)
    p_ore = ore.fob_price_usd_t if ore_price_usd_t is None else ore_price_usd_t
    slag_excess = max(0.0, mb["slag_kg_tSteel"] - 200.0)
    # Typical efficient BF (DR/62% base): 340 kg coke + 145 kg PCI = 485 kg carbon-reductant/t
    # Coking coal -> coke yield ~0.75 => ~453 kg coking coal + 145 kg PCI = 598 kg coal/t
    # Plus goethite dehydration & slag melting coke penalty
    extra_coke_kg = 0.25 * slag_excess + 0.14 * mb["dehyd_kwh_tSteel"]
    coke_kg = 340.0 + extra_coke_kg
    pci_kg = 145.0
    coking_coal_kg = coke_kg / 0.75
    total_coal_kg = coking_coal_kg + pci_kg
    # Limestone flux: BF uses raw limestone (~CaCO3)
    lime_cost = (mb["caco3_flux_kg"] / 1000.0) * 28.0 + (mb["mgo_flux_kg"] / 1000.0) * 90.0
    # CO2: coal combustion/reduction + CaCO3 calcination + net purchased power + upstream coke/sinter
    co2_coal_t = (total_coal_kg / 1000.0) * coal_co2_t_per_t
    co2_lime_t = (mb["cao_flux_kg"] / 1000.0) * (tc.M_CO2 / tc.M_CAO)
    net_grid_mwh = 0.12 + 0.0002 * mb["slag_kg_tSteel"]  # sinter/O2 plant/rolling aux net of BFG
    co2_power_t = net_grid_mwh * power_co2_t_mwh
    co2_total_t = co2_coal_t + co2_lime_t + co2_power_t
    # Note: modern efficient BF-BOF total CO2 on Pilbara 62% Fe is ~1.95-2.20 t CO2/t steel

    # Cost ($/t crude steel, unsubsidized, 0 $/t CO2)
    ore_cost = (mb["ore_kg_tSteel"] / 1000.0) * p_ore
    agglom_cost = (mb["ore_kg_tSteel"] / 1000.0) * 16.0  # sinter + partial pelletizing
    coal_cost = (coking_coal_kg / 1000.0) * coking_coal_usd_t + (pci_kg / 1000.0) * pci_usd_t
    power_cost = net_grid_mwh * 65.0
    # Conversion: labor, refractories, O2, maintenance, slag disposal credit/cost net
    non_energy_opex = 92.0 + 0.03 * max(0.0, mb["slag_kg_tSteel"] - 250.0)
    # CAPEX: 7% WACC, 25 yr -> CRF = 0.08581
    crf = 0.08581
    capex_per_t_yr = 400.0 if brownfield_reline else 1000.0
    capex_usd_t = capex_per_t_yr * crf
    total_usd_t = ore_cost + agglom_cost + lime_cost + coal_cost + power_cost + non_energy_opex + capex_usd_t
    return {
        "route": "BF_BOF_RELINE" if brownfield_reline else "BF_BOF_NEW",
        "ore_id": ore.ore_id,
        "ore_kg_t": mb["ore_kg_tSteel"],
        "slag_kg_t": mb["slag_kg_tSteel"],
        "coal_kg_t": total_coal_kg,
        "elec_MWh_t": net_grid_mwh,
        "direct_co2_t_t": co2_coal_t + co2_lime_t,
        "total_co2_t_t": co2_total_t,
        "ore_usd_t": ore_cost,
        "agglom_usd_t": agglom_cost,
        "fuel_or_elec_usd_t": coal_cost + power_cost,
        "flux_chem_usd_t": lime_cost,
        "opex_usd_t": non_energy_opex,
        "capex_usd_t": capex_usd_t,
        "total_usd_t": total_usd_t,
    }


# ---------------------------------------------------------------------------
# Route 1: H2-DRI-EAF (DR_67) & H2-DRI-ESF (Shaft / Fluidized-Bed)
# ---------------------------------------------------------------------------
def model_h2_dri(
    ore: tc.OreSpec,
    mode: str = "ESF_FB",  # "EAF", "ESF_SHAFT", "ESF_FB"
    era: str = "2026",
    use_biocarbon: bool = False,
) -> Dict[str, float]:
    """
    First-principles H2-DRI + EAF / ESF-BOF mass, energy, and residual CO2 model.
    ESF energy balance explicitly melts Fe + gangue + flux + residual FeO reduction
    + 14% thermal losses.
    """
    assert mode in ("EAF", "ESF_SHAFT", "ESF_FB")
    fe_rec = 0.960 if mode == "EAF" else 0.955
    basicity = 2.00 if mode == "EAF" else 1.10
    T_red_C = 900.0 if mode in ("EAF", "ESF_SHAFT") else 800.0
    eq = tc.h2_reduction_equilibrium(T_red_C)

    mb = ore.mass_balance_per_t_steel(fe_recovery=fe_rec, basicity_cao_sio2=basicity)
    # Metallization: 94% (6% residual FeO stays in hot DRI and must be reduced in ESF/EAF)
    met = 0.94
    fe_in_dri_total_kg = mb["fe_in_ore_kg"]  # ~1035-1040 kg Fe in charge
    fe_reduced_in_dri_kg = fe_in_dri_total_kg * met
    fe_unreduced_in_dri_kg = fe_in_dri_total_kg * (1.0 - met)
    # H2 stoichiometry (54.15 kg H2 / t Fe reduced) * 1.045 purge/leak/moisture allowance
    h2_stoich_kg = fe_reduced_in_dri_kg * (eq["h2_stoich_kg_tFe"] / 1000.0)
    h2_kg_t = h2_stoich_kg * 1.045
    elec_sec_kwh_kg = 52.0 if era == "2026" else 46.5
    h2_elec_mwh_t = (h2_kg_t * elec_sec_kwh_kg) / 1000.0

    # H2 recycle loop electric heating (with 80% recuperative gas-to-gas HX) + compression + goethite dehyd.
    hx_eff = 0.80
    reheat_elec_kwh = (1.0 - hx_eff) * eq["h2_reheat_kWh_th_tFe_no_hx"] * (fe_reduced_in_dri_kg / 1000.0)
    # Fluidized bed needs ~2.0x higher pressure-drop blower/recycle power (~135 vs ~65 kWh/t)
    comp_kwh = 135.0 if mode == "ESF_FB" else 65.0
    dri_aux_mwh_t = (reheat_elec_kwh + comp_kwh + mb["dehyd_kwh_tSteel"]) / 1000.0

    # Downstream melting: EAF (DR_67) vs ESF+BOF (BF-grade ores)
    T_dri_charge = 923.15  # 650 C hot-charged DRI
    if mode == "EAF":
        # Hot-charge DRI melting energy: Fe(600->1600 C) + slag(298->1600 C) + residual FeO red + thermal loss
        T_dri_charge = 873.15  # 600 C hot-charged DRI
        h_fe_delta_kwh = (fe_in_dri_total_kg * 1000.0 / tc.M_FE) * (
            tc.SPECIES["Fe"].h_sens_kj(1873.15) - tc.SPECIES["Fe"].h_sens_kj(T_dri_charge)
        ) / 3600.0
        h_slag_kwh = tc.slag_heating_kwh_t(
            mb["sio2_kg"], mb["al2o3_kg"], mb["cao_total_kg"], mb["mgo_total_kg"], T_tap=1873.15
        ) * 0.85
        fe_feo_red_kg = max(0.0, fe_unreduced_in_dri_kg - mb["fe_loss_kg"])
        mol_feo_red = (fe_feo_red_kg * 1000.0) / tc.M_FE
        dH_feo_c_kwh = mol_feo_red * 155.0 / 3600.0
        melter_mwh_t = ((h_fe_delta_kwh + h_slag_kwh + dH_feo_c_kwh + 40.0) / 0.72) / 1000.0
        bof_aux_mwh_t = 0.04
        c_carburizer_kg = (fe_feo_red_kg / tc.M_FE) * tc.M_C + 10.0  # EAF carbon + foamy slag
        electrode_kg = 1.6
    else:
        # ESF (hot DRI 550 C -> 1500 C hot metal at 4.0% C + slag at 1550 C; Metso/Hatch 550-750 kWh/tHM)
        T_dri_charge = 823.15  # 550 C transfer-averaged hot DRI charge
        h_fe_delta_kwh = (fe_in_dri_total_kg * 1000.0 / tc.M_FE) * (
            tc.SPECIES["Fe"].h_sens_kj(1773.15) - tc.SPECIES["Fe"].h_sens_kj(T_dri_charge)
        ) / 3600.0
        h_slag_kwh = tc.slag_heating_kwh_t(
            mb["sio2_kg"], mb["al2o3_kg"], mb["cao_total_kg"], mb["mgo_total_kg"], T_tap=1823.15
        ) * 0.90
        fe_feo_red_kg = max(0.0, fe_unreduced_in_dri_kg - mb["fe_loss_kg"])
        mol_feo_red = (fe_feo_red_kg * 1000.0) / tc.M_FE
        dH_feo_c_kwh = mol_feo_red * 155.0 / 3600.0
        # Cold raw-limestone flux calcination inside ESF (removed if external electric calciner is used)
        esf_calc_kwh = 0.0 if use_biocarbon else (mb["cao_flux_kg"] * tc.caco3_calcination_kwh_kg_cao()["dH_T_kWh_kg_CaO"])
        # Minor flux/carbon dissolution/moisture allowance (~40 kWh/t)
        esf_ideal_kwh = h_fe_delta_kwh + h_slag_kwh + dH_feo_c_kwh + esf_calc_kwh + 40.0
        # Effective ESF electrical-to-bath thermal efficiency ~76% (matches 550-780 kWh/tHM literature!)
        melter_mwh_t = (esf_ideal_kwh / 0.76) / 1000.0
        # Plus BOF + O2 plant + secondary metallurgy (~95 kWh/t net; 4% C oxidation covers BOF reheating)
        bof_aux_mwh_t = 0.095
        # Carburizer: 4.0 wt% C dissolved in hot metal (~40 kg) + C for residual FeO reduction (~3-5 kg)
        c_carburizer_kg = 40.0 + (fe_feo_red_kg / tc.M_FE) * tc.M_C
        electrode_kg = 1.8

    # Lime calcination electric penalty (if electric calciner for near-zero CO2)
    calc_kwh_t = mb["cao_flux_kg"] * tc.caco3_calcination_kwh_kg_cao()["dH_T_kWh_kg_CaO"] / 0.82 if use_biocarbon else 0.0
    non_h2_mwh_t = dri_aux_mwh_t + melter_mwh_t + bof_aux_mwh_t + calc_kwh_t / 1000.0
    total_mwh_t = h2_elec_mwh_t + non_h2_mwh_t

    # Residual CO2 audit (t CO2 / t crude steel)
    co2_carb_t = (c_carburizer_kg * (tc.M_CO2 / tc.M_C)) / 1000.0
    co2_elec_t = (electrode_kg * (tc.M_CO2 / tc.M_C)) / 1000.0
    co2_lime_t = (mb["cao_flux_kg"] * (tc.M_CO2 / tc.M_CAO)) / 1000.0
    # With biocarbon, carburizer C is biogenic (0 fossil), but lime calcination process CO2
    # remains unless CCUS is applied! Report strictly as fossil/process CO2.
    fossil_co2_t = (0.0 if use_biocarbon else co2_carb_t) + co2_elec_t + co2_lime_t

    # CAPEX ($/t-yr capacity, installed equipment excluding RE/BESS/H2 storage/electrolyzer)
    # Sources: Metso/Hatch/Agora/IEA 2024-2026 benchmarks
    if mode == "EAF":
        proc_capex_t_yr = 480.0 if era == "2026" else 420.0  # DRI shaft + EAF
        pellet_prem_t = 0.0  # already included in DR_67 price
        p_min_dri = 0.50
    elif mode == "ESF_SHAFT":
        proc_capex_t_yr = 620.0 if era == "2026" else 530.0  # Shaft DRI + ESF + BOF
        pellet_prem_t = ore.pellet_premium_usd_t
        p_min_dri = 0.50
    else:  # ESF_FB (Fluidized bed - HyREX/Circored class, zero pelletizing)
        proc_capex_t_yr = 660.0 if era == "2026" else 550.0  # FB DRI + ESF + BOF
        pellet_prem_t = 0.0
        p_min_dri = 0.35

    electrolyzer_capex_kw = 950.0 if era == "2026" else 550.0  # blended global/OECD-China utility ALK
    c_price = 0.45 if use_biocarbon else 0.18  # $/kg C (biocarbon vs petcoke/anthracite)
    chem_usd_t = (
        c_carburizer_kg * c_price
        + electrode_kg * 4.50
        + (mb["caco3_flux_kg"] / 1000.0) * 28.0
        + (mb["mgo_flux_kg"] / 1000.0) * 90.0
        + (mb["ore_kg_tSteel"] / 1000.0) * pellet_prem_t
    )
    non_energy_opex = 78.0 if mode == "EAF" else 92.0  # labor, water, maintenance, refractories
    return {
        "route": f"H2_DRI_{mode}",
        "ore_id": ore.ore_id,
        "era": era,
        "use_biocarbon": int(use_biocarbon),
        "T_red_C": T_red_C,
        "K_eq": eq["K_eq_pH2O_pH2"],
        "lambda_min": eq["lambda_min"],
        "ore_kg_t": mb["ore_kg_tSteel"],
        "slag_kg_t": mb["slag_kg_tSteel"],
        "h2_kg_t": h2_kg_t,
        "h2_elec_MWh_t": h2_elec_mwh_t,
        "melter_MWh_t": melter_mwh_t,
        "dri_aux_MWh_t": dri_aux_mwh_t + bof_aux_mwh_t + calc_kwh_t / 1000.0,
        "total_elec_MWh_t": total_mwh_t,
        "fossil_co2_t_t": fossil_co2_t,
        "co2_carb_t": co2_carb_t,
        "co2_lime_t": co2_lime_t,
        "chem_flux_pellet_usd_t": chem_usd_t,
        "non_energy_opex_usd_t": non_energy_opex,
        "proc_capex_t_yr": proc_capex_t_yr,
        "electrolyzer_capex_kw": electrolyzer_capex_kw,
        "electrolyzer_sec_kwh_kg": elec_sec_kwh_kg,
        "p_min_reduction": p_min_dri,
        "p_min_melter": 0.60,
        "cell_area_m2_per_tpy": 0.0,
        "cellhouse_capex_tpy_at_cf1": 0.0,
    }


# ---------------------------------------------------------------------------
# Route 2: Alkaline Aqueous Iron Electrowinning + EAF (Siderwin / Volteron)
# ---------------------------------------------------------------------------
def _alk_ew_polarization(j_a_m2: float, T_K: float = 383.15, d_gap: float = 0.010) -> Dict[str, float]:
    """
    Polarization curve for 50 wt% NaOH alkaline iron EW at 110 C (Siderwin-class).
    Includes Tafel OER, Tafel Fe deposition, and Bruggeman bubble-corrected ohmic drop.
    """
    std = tc.fe2o3_electrolysis_limits(T_K)
    E_rev = std["E_rev_V"]
    # OER on Ni/Fe-oxide anode in hot 50% NaOH: mild Tafel slope ~55 mV/dec
    j_ref = max(j_a_m2, 1.0)
    eta_oer = 0.25 + 0.055 * math.log10(j_ref / 1000.0)
    eta_fe = 0.14 + 0.060 * math.log10(j_ref / 1000.0)
    # Bulk conductivity of 50 wt% NaOH at 110 C ~110 S/m (high!)
    kappa_bulk = 110.0
    phi_gas = min(0.35, 0.05 * (j_a_m2 / 1000.0) ** 0.7)
    kappa_eff = kappa_bulk * ((1.0 - phi_gas) ** 1.5)
    v_ohmic = j_a_m2 * d_gap / kappa_eff
    v_hw = 0.08  # busbar + contact drop
    V_cell = max(E_rev + 0.2, E_rev + eta_oer + eta_fe + v_ohmic + v_hw)
    # Faradaic efficiency peaks ~0.90 around 800-1200 A/m2, slight dip at high j due to HER/mass transport
    eta_f_base = max(0.75, min(0.92, 0.90 - 0.015 * max(0.0, (j_a_m2 - 1000.0) / 1000.0)))
    return {"V_cell": V_cell, "eta_F_base": eta_f_base, "v_ohmic": v_ohmic, "phi_gas": phi_gas}


def model_alk_ew(
    ore: tc.OreSpec,
    era: str = "2026",
    beneficiate: bool = False,
    j_a_m2: float | None = None,
    f_diss_sio2: float = 0.50,
    f_diss_al2o3: float = 0.40,
    cell_capex_usd_m2: float | None = None,
    naoh_price_usd_t: float = 550.0,
) -> Dict[str, float]:
    """
    Alkaline aqueous Fe electrowinning (110 C, 50 wt% NaOH) + EAF melting to 1,600 C.
    Models BOTH:
      - direct ore feed with Bayer lime causticization (70% NaOH regen, 30% mud bleed),
      - upstream wet magnetic / flotation beneficiation to 67.5% Fe (85% Fe recovery).
    """
    if j_a_m2 is None:
        j_a_m2 = 1000.0 if era == "2026" else 1800.0
    if cell_capex_usd_m2 is None:
        cell_capex_usd_m2 = 1200.0 if era == "2026" else 850.0

    pol = _alk_ew_polarization(j_a_m2)
    # If beneficiated, feed resembles DR_67 (1.8% SiO2, 0.7% Al2O3) but requires more raw ore!
    if beneficiate and ore.ore_id != "DR_67":
        ben_rec = 0.85 if ore.ore_id != "LEAN_55" else 0.78
        fe_in_steel_kg = tc.STEEL_FE_FRAC * 1000.0
        raw_ore_kg = (fe_in_steel_kg / (0.97 * ben_rec)) / (ore.fe_wt_pct / 100.0)
        conc_kg = (fe_in_steel_kg / 0.97) / 0.675
        sio2_to_cell_kg = conc_kg * 0.018
        al2o3_to_cell_kg = conc_kg * 0.007
        ben_elec_mwh_t = (raw_ore_kg / 1000.0) * 0.035  # 35 kWh/t ore grinding + pumping
        ben_opex_usd_t = (raw_ore_kg / 1000.0) * 12.0   # flotation reagents, tailings, CAPEX
        fe_rec_eff = 0.97 * ben_rec
        ore_kg_t = raw_ore_kg
    else:
        fe_rec_eff = 0.97
        ore_kg_t = (tc.STEEL_FE_FRAC * 1000.0 / fe_rec_eff) / (ore.fe_wt_pct / 100.0)
        sio2_to_cell_kg = ore_kg_t * (ore.sio2_wt_pct / 100.0)
        al2o3_to_cell_kg = ore_kg_t * (ore.al2o3_wt_pct / 100.0)
        ben_elec_mwh_t = 0.0
        ben_opex_usd_t = 0.0

    # Caustic-gangue dissolution in hot 50% NaOH
    sio2_diss_kg = sio2_to_cell_kg * f_diss_sio2
    al2o3_diss_kg = al2o3_to_cell_kg * f_diss_al2o3
    # Stoichiometry: SiO2 + 2 NaOH -> Na2SiO3 + H2O (1.331 kg/kg); Al2O3 + 2 NaOH -> 2 NaAlO2 (0.785 kg/kg)
    naoh_bound_kg = sio2_diss_kg * (2 * tc.M_NAOH / tc.M_SIO2) + al2o3_diss_kg * (2 * tc.M_NAOH / tc.M_AL2O3)
    # Bayer lime causticization recovers ~70% of bound NaOH, 30% lost in desilication mud/bleed
    naoh_makeup_kg = naoh_bound_kg * 0.30
    lime_regen_kg = (naoh_bound_kg * 0.70) * (tc.M_CAO / (2 * tc.M_NAOH))  # CaO for causticization
    # Silicate polymerization penalty on Faradaic efficiency (measured literature issue!)
    eta_f_eff = max(0.60, pol["eta_F_base"] - 0.0020 * (sio2_diss_kg + 0.5 * al2o3_diss_kg))

    # Specific energy consumption (MWh/t crude steel)
    fe_plate_kg = tc.STEEL_FE_FRAC * 1000.0 / 0.98  # 2% EAF oxidation loss
    q_faraday_ah_kg = tc.fe2o3_electrolysis_limits(298.15)["faraday_Ah_kg_Fe"]
    ew_dc_mwh_t = (fe_plate_kg * q_faraday_ah_kg * pol["V_cell"] / eta_f_eff) / 1e6
    ew_ac_mwh_t = ew_dc_mwh_t / tc.RECTIFIER_EFF
    # Electrolyte heating/pumping/filtration + downstream EAF melting (cold plate -> 1600 C)
    ew_aux_mwh_t = 0.14 + (0.002 * naoh_bound_kg)  # circulation + causticizer heat
    eaf_mwh_t = 0.50  # cold pure Fe plate melting + minimal refining slag
    non_ew_mwh_t = eaf_mwh_t + ew_aux_mwh_t + ben_elec_mwh_t
    total_mwh_t = ew_ac_mwh_t + non_ew_mwh_t

    # Active electrode area required at CF = 1.0 (scales inversely with CF in Step 4!)
    # Annual Fe plate (kg/yr) = fe_plate_kg; hours/yr = 8760
    # Area (m2 per tpy steel) = (fe_plate_kg * q_faraday_ah_kg / eta_f_eff) / (j_a_m2 * 8760)
    cell_area_m2_tpy = (fe_plate_kg * q_faraday_ah_kg / eta_f_eff) / (j_a_m2 * 8760.0)
    cellhouse_capex_tpy_cf1 = cell_area_m2_tpy * cell_capex_usd_m2
    # Downstream EAF + filtration + leaching/causticization balance of plant
    bop_capex_tpy = 360.0 if era == "2026" else 310.0
    if not beneficiate and (sio2_diss_kg + al2o3_diss_kg) > 5.0:
        bop_capex_tpy += 85.0  # Bayer desilication / lime causticization unit

    chem_usd_t = (
        (naoh_makeup_kg / 1000.0) * naoh_price_usd_t
        + (lime_regen_kg / 1000.0) * 110.0  # quicklime CaO delivered
        + 1.5 * 4.50                        # EAF graphite electrodes
        + 0.025 * 110.0                     # EAF refining lime (25 kg/t)
        + ben_opex_usd_t
    )
    # Process CO2 from quicklime calcination (if fossil-calcined) + EAF electrodes
    fossil_co2_t = ((lime_regen_kg + 25.0) * (tc.M_CO2 / tc.M_CAO) + 1.5 * (tc.M_CO2 / tc.M_C)) / 1000.0
    non_energy_opex = 76.0  # labor, plate stripping, EAF refractories, maintenance
    return {
        "route": "ALK_EW_BEN_EAF" if beneficiate else "ALK_EW_DIR_EAF",
        "ore_id": ore.ore_id,
        "era": era,
        "j_A_m2": j_a_m2,
        "V_cell_V": pol["V_cell"],
        "eta_F": eta_f_eff,
        "ore_kg_t": ore_kg_t,
        "sio2_diss_kg_t": sio2_diss_kg,
        "al2o3_diss_kg_t": al2o3_diss_kg,
        "naoh_makeup_kg_t": naoh_makeup_kg,
        "ew_ac_MWh_t": ew_ac_mwh_t,
        "melter_MWh_t": eaf_mwh_t,
        "aux_MWh_t": ew_aux_mwh_t + ben_elec_mwh_t,
        "total_elec_MWh_t": total_mwh_t,
        "fossil_co2_t_t": fossil_co2_t,
        "chem_flux_pellet_usd_t": chem_usd_t,
        "non_energy_opex_usd_t": non_energy_opex,
        "cell_area_m2_per_tpy": cell_area_m2_tpy,
        "cellhouse_capex_tpy_at_cf1": cellhouse_capex_tpy_cf1,
        "bop_capex_t_yr": bop_capex_tpy,
        "p_min_reduction": 0.00,  # hot alkaline Fe plate is passivated; safe at zero current
        "p_min_melter": 0.00,     # EAF is batch!
    }


# ---------------------------------------------------------------------------
# Route 3: Acidic Hydrometallurgical Iron EW + EAF (Electra-class, 60 C)
# ---------------------------------------------------------------------------
def _acid_ew_polarization(
    j_a_m2: float,
    T_K: float = 333.15,
    delta_pH: float = 1.5,
    hor_anode: bool = False,
) -> Dict[str, float]:
    """
    Two-compartment membrane cell polarization for acidic FeCl2/FeSO4 EW at 60 C.
    OER anode (base) or HOR (H2-depolarized anode, sensitivity).
    """
    std = tc.fe2o3_electrolysis_limits(T_K)
    # Standard reduction at pH 2.0 + membrane pH gradient penalty (0.05916 * T/298 * dPH)
    v_dpH = 0.05916 * (T_K / 298.15) * delta_pH
    # For HOR (pH_cat=2.0 vs pH_an=0.5), E_rev(2.0->0.5) = 0.44 - 0.05916*(T/298)*2.0 + v_dpH ≈ 0.308 + v_dpH
    E_rev = std["E_rev_V"] if not hor_anode else (0.44 - 0.05916 * (T_K / 298.15) * 2.0)
    j_ref = max(j_a_m2, 1.0)
    eta_a = (0.28 + 0.065 * math.log10(j_ref / 1000.0)) if not hor_anode else (0.08 + 0.04 * math.log10(j_ref / 1000.0))
    eta_c = 0.12 + 0.055 * math.log10(j_ref / 1000.0)
    # Ion-exchange membrane + catholyte/anolyte gap (d = 0.008 m, kappa = 35 S/m)
    R_mem = 1.5e-4  # Ohm * m2 (optimistic industrial membrane)
    d_gap = 0.008
    kappa = 35.0
    v_ohmic = j_a_m2 * (R_mem + d_gap / kappa)
    v_hw = 0.08
    V_cell = max(E_rev + 0.25, E_rev + v_dpH + eta_a + eta_c + v_ohmic + v_hw)
    # Ferric shuttle controlled by metallic-Fe scrubber; parasitic HER rises slightly at high j
    eta_f = max(0.76, min(0.92, 0.89 - 0.012 * max(0.0, (j_a_m2 - 1500.0) / 1000.0)))
    return {"V_cell": V_cell, "eta_F": eta_f, "v_ohmic": v_ohmic, "v_dpH": v_dpH}


def model_acid_ew(
    ore: tc.OreSpec,
    era: str = "2026",
    hor_anode: bool = False,
    drained_nights: bool = True,
    j_a_m2: float | None = None,
    cell_capex_usd_m2: float | None = None,
) -> Dict[str, float]:
    """
    Acidic hydrometallurgical Fe EW (60 C, pH 2.0, FeCl2/FeSO4) + EAF.
    SiO2 is insoluble (huge advantage on BF-grade/lean ores!).
    Explicitly tracks open-circuit night corrosion vs drain/trickle protection.
    If hor_anode=True, includes FULL electricity to generate the stoichiometric H2!
    """
    if j_a_m2 is None:
        j_a_m2 = 1200.0 if era == "2026" else 2200.0
    if cell_capex_usd_m2 is None:
        # Benchmarked between tankhouse ($500-1500/m2) and chlor-alkali membrane ($2000-4000/m2)
        cell_capex_usd_m2 = 1600.0 if era == "2026" else 1050.0

    pol = _acid_ew_polarization(j_a_m2, hor_anode=hor_anode)
    fe_rec = 0.965
    ore_kg_t = (tc.STEEL_FE_FRAC * 1000.0 / fe_rec) / (ore.fe_wt_pct / 100.0)
    # Only minor Al2O3/CaO/MgO leach (10% Al2O3, 60% CaO/MgO); SiO2 stays solid inert residue!
    al_leach_kg = ore_kg_t * (ore.al2o3_wt_pct / 100.0) * 0.10
    ca_mg_leach_kg = ore_kg_t * ((ore.cao_wt_pct + ore.mgo_wt_pct) / 100.0) * 0.60
    acid_makeup_kg = 6.0 + 1.8 * al_leach_kg + 1.3 * ca_mg_leach_kg  # HCl/H2SO4 makeup

    fe_plate_kg = tc.STEEL_FE_FRAC * 1000.0 / 0.98
    q_faraday_ah_kg = tc.fe2o3_electrolysis_limits(298.15)["faraday_Ah_kg_Fe"]
    # Note: HOR Fe2+->Fe still needs 3e-/Fe total (2e- in cell + 1e- ferric scrubber via Fe0 or H2!)
    ew_dc_mwh_t = (fe_plate_kg * q_faraday_ah_kg * pol["V_cell"] / pol["eta_F"]) / 1e6
    ew_ac_mwh_t = ew_dc_mwh_t / tc.RECTIFIER_EFF
    # If HOR anode is used (Pathway A: Fe0 scrubber => 3e-/net Fe, 1.5 mol H2/mol Fe divided by eta_F;
    # note Pathway B direct H2 chemical pre-reduction => 2e-/Fe + 1.5 mol H2/Fe still exceeds OER ~5.0 MWh/t)
    hor_h2_mwh_t = 0.0
    if hor_anode:
        h2_consumed_kg = (fe_plate_kg * (tc.M_H2 / tc.M_FE) * 1.5) / pol["eta_F"]
        elec_sec = 52.0 if era == "2026" else 46.5
        hor_h2_mwh_t = (h2_consumed_kg * elec_sec) / 1000.0
        ew_ac_mwh_t += hor_h2_mwh_t

    # Open-circuit night re-dissolution handling:
    # Unprotected plate in pH 2.0 acid at 60 C corrodes ~2 A/m2 equivalent (~0.2% plate loss/12h if left wet!)
    drain_pump_mwh_t = 0.025 if drained_nights else 0.0
    p_min_ew = 0.00 if drained_nights else 0.04  # 4% cathodic protection trickle current if flooded

    # Leaching/heating/scrubber/filtration aux + EAF melting
    ew_aux_mwh_t = 0.16 + drain_pump_mwh_t + 0.015 * (ore_kg_t / 1000.0)
    eaf_mwh_t = 0.50
    total_mwh_t = ew_ac_mwh_t + ew_aux_mwh_t + eaf_mwh_t

    cell_area_m2_tpy = (fe_plate_kg * q_faraday_ah_kg / pol["eta_F"]) / (j_a_m2 * 8760.0)
    cellhouse_capex_tpy_cf1 = cell_area_m2_tpy * cell_capex_usd_m2
    bop_capex_tpy = 390.0 if era == "2026" else 330.0  # acid leach, scrubber, filters, EAF
    if hor_anode:
        bop_capex_tpy += 180.0  # H2 electrolyzer/gas-diffusion hardware allowance

    chem_usd_t = (
        (acid_makeup_kg / 1000.0) * 180.0   # acid makeup
        + 1.5 * 4.50                        # EAF graphite electrodes
        + 0.025 * 110.0                     # EAF refining lime (25 kg/t)
        + 12.0                              # membrane/additive replacement reserve
    )
    fossil_co2_t = (25.0 * (tc.M_CO2 / tc.M_CAO) + 1.5 * (tc.M_CO2 / tc.M_C)) / 1000.0
    non_energy_opex = 78.0
    return {
        "route": "ACID_EW_HOR_EAF" if hor_anode else ("ACID_EW_DRAIN_EAF" if drained_nights else "ACID_EW_TRICKLE_EAF"),
        "ore_id": ore.ore_id,
        "era": era,
        "j_A_m2": j_a_m2,
        "V_cell_V": pol["V_cell"],
        "eta_F": pol["eta_F"],
        "ore_kg_t": ore_kg_t,
        "acid_makeup_kg_t": acid_makeup_kg,
        "ew_ac_MWh_t": ew_ac_mwh_t,
        "hor_h2_MWh_t": hor_h2_mwh_t,
        "melter_MWh_t": eaf_mwh_t,
        "aux_MWh_t": ew_aux_mwh_t,
        "total_elec_MWh_t": total_mwh_t,
        "fossil_co2_t_t": fossil_co2_t,
        "chem_flux_pellet_usd_t": chem_usd_t,
        "non_energy_opex_usd_t": non_energy_opex,
        "cell_area_m2_per_tpy": cell_area_m2_tpy,
        "cellhouse_capex_tpy_at_cf1": cellhouse_capex_tpy_cf1,
        "bop_capex_t_yr": bop_capex_tpy,
        "p_min_reduction": p_min_ew,
        "p_min_melter": 0.00,
    }


# ---------------------------------------------------------------------------
# Route 4: High-Temperature Molten Oxide Electrolysis (MOE, 1,600 C)
# ---------------------------------------------------------------------------
def moe_slag_conductivity(T_K: float, w_feo: float = 0.12) -> float:
    """
    Arrhenius electrical conductivity kappa(T, w_FeO) [S/m] for CaO-SiO2-Al2O3-MgO-FeO
    MOE electrolyte around 1,600 C (calibrated to Allanore/Wiencke slag data: ~150-300 S/m).
    """
    kappa_ref = 110.0 + 1100.0 * w_feo  # ~242 S/m at 12 wt% FeO, 1873 K
    E_a = 110_000.0  # J/mol activation energy
    return kappa_ref * math.exp(-(E_a / tc.R_GAS) * (1.0 / T_K - 1.0 / 1873.15))


def moe_faradaic_efficiency(w_feo: float = 0.12) -> float:
    """
    Electronic + Fe2+/Fe3+ redox shuttle loss rises with FeO concentration in MOE slag.
    Calibrated so 8-12 wt% FeO achieves ~0.83-0.88; >25 wt% FeO suffers heavy shuttle loss.
    """
    return max(0.45, min(0.92, 0.93 - 0.65 * w_feo))


def model_moe(
    ore: tc.OreSpec,
    era: str = "2026",
    acd_m: float | None = None,
    j_a_m2: float = 10_000.0,  # 1.0 A/cm2 typical MOE anode current density
    w_feo: float = 0.12,
    anode_recession_mm_mo: float | None = None,
    p_min_override: float | None = None,
) -> Dict[str, float]:
    """
    High-temperature MOE (Boston Metal-class, 1,600 C) coupled electrochemical,
    gangue slag-heating, and Cr-Fe inert anode corrosion model.
    Produces liquid iron directly (minimal ladle refining to crude steel ~0.08 MWh/t).
    """
    if acd_m is None:
        acd_m = 0.025 if era == "2026" else 0.018
    if anode_recession_mm_mo is None:
        anode_recession_mm_mo = 3.0 if era == "2026" else 1.0

    # Ore mass balance (MOE accepts BF-grade fines with zero pelletizing!)
    mb = ore.mass_balance_per_t_steel(fe_recovery=0.96, basicity_cao_sio2=1.0)
    # Electrochemical cell voltage at 1,873.15 K
    ht = tc.fe2o3_electrolysis_limits(1873.15)
    # Effective decomposition voltage with dissolved FeO activity ~0.12 -> ~0.78 V
    E_rev_eff = 0.78
    eta_oer = 0.38 if era == "2026" else 0.28
    eta_cath = 0.07
    kappa = moe_slag_conductivity(1873.15, w_feo=w_feo)
    bubble_factor = 1.30 if era == "2026" else 1.18
    v_ohmic = j_a_m2 * acd_m / (kappa / bubble_factor)
    v_hw = 0.28 if era == "2026" else 0.20
    V_cell = E_rev_eff + eta_oer + eta_cath + v_ohmic + v_hw
    eta_f = moe_faradaic_efficiency(w_feo=w_feo)

    # Note: hematite (Fe3+) -> Fe requires 3 e- per Fe (Q_F = 1,439.78 Ah/kg Fe)
    fe_kg = tc.STEEL_FE_FRAC * 1000.0
    q_faraday_ah_kg = ht["faraday_Ah_kg_Fe"]
    moe_dc_mwh_t = (fe_kg * q_faraday_ah_kg * V_cell / eta_f) / 1e6
    # Extra slag heating + goethite dehydration (Joule heat covers most of it, add excess if slag high)
    slag_heat_mwh_t = tc.slag_heating_kwh_t(
        mb["sio2_kg"], mb["al2o3_kg"], mb["cao_total_kg"], mb["mgo_total_kg"], T_tap=1873.15
    ) / 1000.0
    tot_req_mwh_t = tc.fe2o3_total_heating_to_steel(1873.15, 1873.15)["total_MWh_tFe"] * (fe_kg / 1000.0) + slag_heat_mwh_t + mb["dehyd_kwh_tSteel"] / 1000.0
    # Shell heat loss (~15% of nominal cell input)
    moe_dc_eff_mwh_t = max(moe_dc_mwh_t, tot_req_mwh_t / 0.85)
    moe_ac_mwh_t = moe_dc_eff_mwh_t / tc.RECTIFIER_EFF
    aux_mwh_t = 0.16  # ladle metallurgy/tapping/off-gas handling/cranes
    total_mwh_t = moe_ac_mwh_t + aux_mwh_t

    # Cr-Fe inert anode corrosion -> steel Cr contamination & replacement cost
    # Anode composition: 70 wt% Cr, 30 wt% Fe, density ~7.3 g/cm3 = 7,300 kg/m3
    # Active anode area per t Fe/yr: (fe_kg * q_F / eta_F) / (j_a_m2 * 8760)
    a_anode_m2_tpy = (fe_kg * q_faraday_ah_kg / eta_f) / (j_a_m2 * 8760.0)
    recession_m_yr = (anode_recession_mm_mo / 1000.0) * 12.0
    anode_vol_lost_m3_t = a_anode_m2_tpy * recession_m_yr
    anode_mass_lost_kg_t = anode_vol_lost_m3_t * 7300.0
    cr_lost_kg_t = anode_mass_lost_kg_t * 0.70
    # Assume 60% of dissolved Cr reports to liquid metal, 40% to slag (conservative range checked in sweep)
    cr_wt_pct_steel = (cr_lost_kg_t * 0.60 / 1000.0) * 100.0
    # Cr-Fe alloy anode cost ~$28/kg fabricated
    anode_cost_usd_t = anode_mass_lost_kg_t * 28.0 + 14.0  # + $14/t scheduled swap/recondition

    # CAPEX: Hall-Heroult smelters cost $4,000-8,000/t-yr Al; per tonne Fe (~1/3 charge/t of Al),
    # industrial MOE target is $1,200-2,000/t-yr Fe (incl. pots, busbars, rectifiers, gas handling)
    proc_capex_t_yr = 1650.0 if era == "2026" else 1150.0
    chem_usd_t = (
        (mb["caco3_flux_kg"] / 1000.0) * 28.0
        + (mb["mgo_flux_kg"] / 1000.0) * 90.0
        + anode_cost_usd_t
    )
    fossil_co2_t = (mb["cao_flux_kg"] * (tc.M_CO2 / tc.M_CAO)) / 1000.0  # lime calcination only; zero coke!
    non_energy_opex = 82.0 + 0.03 * max(0.0, mb["slag_kg_tSteel"] - 250.0)

    # Default P_min comes from our transient thermal-freeze ODE below (passed in by main())
    p_min = 0.78 if p_min_override is None else p_min_override
    return {
        "route": "MOE",
        "ore_id": ore.ore_id,
        "era": era,
        "j_A_m2": j_a_m2,
        "V_cell_V": V_cell,
        "eta_F": eta_f,
        "kappa_S_m": kappa,
        "ore_kg_t": mb["ore_kg_tSteel"],
        "slag_kg_t": mb["slag_kg_tSteel"],
        "anode_loss_mm_mo": anode_recession_mm_mo,
        "cr_wt_pct_steel": cr_wt_pct_steel,
        "anode_cost_usd_t": anode_cost_usd_t,
        "moe_ac_MWh_t": moe_ac_mwh_t,
        "aux_MWh_t": aux_mwh_t,
        "total_elec_MWh_t": total_mwh_t,
        "fossil_co2_t_t": fossil_co2_t,
        "chem_flux_pellet_usd_t": chem_usd_t,
        "non_energy_opex_usd_t": non_energy_opex,
        "proc_capex_t_yr": proc_capex_t_yr,
        "p_min_reduction": p_min,
        "p_min_melter": p_min,
        "cell_area_m2_per_tpy": a_anode_m2_tpy,
        "cellhouse_capex_tpy_at_cf1": 0.0,
    }


# ---------------------------------------------------------------------------
# MOE Transient Thermal-Freeze ODE (600 kA Industrial Cell)
# ---------------------------------------------------------------------------
def moe_freeze_ode_rhs(
    t_hr: float,
    y: np.ndarray,
    power_frac: float,
    P_nom_W: float,
    E_tn_V: float,
    V_cell_nom: float,
    eta_f: float,
    C_th_J_K: float,
    A_side_m2: float,
    h_bath: float,
    k_ledge: float,
    rho_s: float,
    L_f: float,
    T_liq: float,
    T_shell: float,
    Q_top_bot_W: float,
) -> np.ndarray:
    """
    Two-state coupled bath-temperature T_b [K] and freeze-lining ledge delta [m] ODE:
      C_th * dT_b/dt = P_Joule_net - Q_side - Q_top_bot
      rho_s * L_f * A_side * d(delta)/dt = Q_shell - Q_side
    where P_el = power_frac * P_nom_W, and P_Joule_net = P_el * (1 - eta_f * E_tn_eff / V_cell)
    accounts for endothermic ore reduction & cold-feed heating tracking current I(t).
    """
    T_b, delta = float(y[0]), float(y[1])
    delta = max(delta, 0.005)
    P_el = max(0.0, power_frac) * P_nom_W
    # Fraction of electrical input consumed by chemical enthalpy + cold ore/slag heating
    # At 1600 C: total chemical+heating ~2.55 MWh/t vs ~4.8 MWh_DC/t => ~53% goes to reaction/feed
    f_chem = min(0.75, (E_tn_V * eta_f / V_cell_nom) * 1.15)
    P_heat_in = P_el * (1.0 - f_chem)
    # Natural-convection slag-to-ledge heat transfer coefficient
    Q_side = A_side_m2 * h_bath * (T_b - T_liq)
    # Conduction through frozen slag ledge to water-cooled steel shell
    Q_shell = A_side_m2 * k_ledge * (T_liq - T_shell) / delta
    # Top/bottom heat losses scale gently with (T_b - T_amb)
    Q_tb = Q_top_bot_W * max(0.0, (T_b - 300.0) / (1873.15 - 300.0))

    dT_dt_s = (P_heat_in - Q_side - Q_tb) / C_th_J_K
    ddelta_dt_s = (Q_shell - Q_side) / (rho_s * L_f * A_side_m2)
    return np.array([dT_dt_s * 3600.0, ddelta_dt_s * 3600.0], dtype=float)


def _rk4_integrate(rhs, y0: np.ndarray, t_end: float, dt: float = 0.01) -> Tuple[np.ndarray, np.ndarray]:
    """Independent fixed-step RK4 integrator to cross-check SciPy Radau."""
    n = int(round(t_end / dt))
    t = 0.0
    y = y0.astype(float).copy()
    ts = np.empty(n + 1)
    ys = np.empty((2, n + 1))
    ts[0] = 0.0
    ys[:, 0] = y
    for i in range(n):
        k1 = rhs(t, y)
        k2 = rhs(t + 0.5 * dt, y + 0.5 * dt * k1)
        k3 = rhs(t + 0.5 * dt, y + 0.5 * dt * k2)
        k4 = rhs(t + dt, y + dt * k3)
        y = y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        y[1] = max(y[1], 0.005)
        t += dt
        ts[i + 1] = t
        ys[:, i + 1] = y
    return ts, ys


def simulate_moe_freeze(V_nom: float = 3.00, eta_f: float = 0.85, label: str = "2026") -> Tuple[List[Dict[str, float]], float]:
    """
    Simulate 600 kA industrial MOE module with dynamic chemical-enthalpy fraction
    f_chem(V_nom, eta_f) = H_req / (Q_F * V_nom / eta_f), where H_req ~2.75 MWh/t Fe
    covers hematite reduction + Fe(1600 C) + O2(1600 C) + 267 kg/t slag heating.
    At 3.00 V (5.08 MWh_DC/t Fe), f_chem = 0.541; at 2.21 V (3.74 MWh_DC/t Fe), f_chem = 0.735!
    """
    I_cell = 600_000.0
    P_nom_W = I_cell * V_nom
    q_f_mwh_t = tc.fe2o3_electrolysis_limits(1873.15)["faraday_Ah_kg_Fe"] / 1000.0  # 1.440 MWh/t per V
    dc_mwh_t = q_f_mwh_t * V_nom / eta_f
    h_req_mwh_t = 2.75  # Fe2O3(298) -> Fe(l,1600C) + O2(1600C) + slag heating
    f_chem_exact = min(0.88, h_req_mwh_t / dc_mwh_t)
    P_heat_nom = P_nom_W * (1.0 - f_chem_exact)
    T_nom = 1873.15
    T_liq = 1733.15      # 1,460 C slag liquidus
    T_solidus = 1573.15  # 1,300 C bath freeze-out failure threshold
    T_shell = 423.15     # 150 C water-cooled shell inner wall
    delta_nom = 0.12     # 12 cm protective freeze ledge
    A_side = 16.0        # m2 active sidewall area
    k_ledge = 2.0        # W/(m*K) solidified oxide slag
    rho_s = 2800.0       # kg/m3 slag density
    L_f = 350_000.0      # J/kg slag latent heat of fusion
    C_th = 20_000.0 * 1200.0 + 10_000.0 * 825.0  # 32.25 MJ/K bath heat capacity

    Q_side_nom = A_side * k_ledge * (T_liq - T_shell) / delta_nom  # 349.3 kW
    h_bath = Q_side_nom / (A_side * (T_nom - T_liq))               # 156.0 W/(m2*K)
    Q_top_bot_nom = max(0.0, P_heat_nom - Q_side_nom)              # 476.9 kW

    # Redefine RHS with exact f_chem_exact so steady state at power_frac=1.0 is EXACTLY (T_nom, delta_nom)!
    # When T_b drops to T_liq, bulk slag begins solidifying onto the freeze ledge (no negative Q_side;
    # clamp Q_side >= 0 and let excess cooling freeze the ledge inward toward the 50 cm active half-width).
    delta_cell_halfwidth = 0.50  # 50 cm from sidewall to outer anode face => cell effectively bridged/frozen

    def make_rhs(p_frac: float):
        def rhs(t: float, y: np.ndarray) -> np.ndarray:
            T_b, delta = float(y[0]), max(float(y[1]), 0.005)
            P_heat_in = max(0.0, p_frac) * P_nom_W * (1.0 - f_chem_exact)
            Q_side_conv = A_side * h_bath * max(0.0, T_b - T_liq)
            Q_shell = A_side * k_ledge * (T_liq - T_shell) / delta
            Q_tb = Q_top_bot_nom * max(0.0, (T_b - 300.0) / (T_nom - 300.0))
            if T_b <= T_liq and (P_heat_in - Q_tb) < 0.0:
                # Latent-heat arrest: bath stays near T_liq while deficit freezes slag onto the ledge
                Q_freeze_deficit = Q_tb - P_heat_in
                dT_dt_hr = 0.0
                dd_dt_hr = ((Q_shell + Q_freeze_deficit) / (rho_s * L_f * A_side)) * 3600.0
            else:
                dT_dt_hr = ((P_heat_in - Q_side_conv - Q_tb) / C_th) * 3600.0
                dd_dt_hr = ((Q_shell - Q_side_conv) / (rho_s * L_f * A_side)) * 3600.0
            # Cap ledge visually once it bridges past the pot half-width (cell already failed)
            if delta >= 0.65 and dd_dt_hr > 0.0:
                dd_dt_hr = 0.0
            return np.array([dT_dt_hr, dd_dt_hr], dtype=float)
        return rhs

    y0 = np.array([T_nom, delta_nom])
    ss_res = make_rhs(1.0)(0.0, y0)
    assert np.max(np.abs(ss_res)) < 1e-8, f"Steady-state residual not zero: {ss_res}"

    rows: List[Dict[str, float]] = []
    min_stable_p = 1.0
    for p_frac in [1.00, 0.90, 0.85, 0.80, 0.75, 0.70, 0.60, 0.50, 0.25, 0.00]:
        rhs = make_rhs(p_frac)
        t_end = 72.0
        sol = solve_ivp(rhs, (0.0, t_end), y0, method="Radau", max_step=0.1, rtol=1e-8, atol=1e-10)
        ts_rk, ys_rk = _rk4_integrate(rhs, y0, t_end, dt=0.01)
        max_rk4_diff_T = float(np.max(np.abs(np.interp(ts_rk, sol.t, sol.y[0]) - ys_rk[0])))
        max_rk4_diff_d = float(np.max(np.abs(np.interp(ts_rk, sol.t, sol.y[1]) - ys_rk[1])))
        assert max_rk4_diff_T < 0.5, f"Radau vs RK4 T mismatch at p={p_frac}: {max_rk4_diff_T}"

        T_arr = sol.y[0]
        d_arr = sol.y[1]
        t_arr = sol.t
        idx_liq = np.where(T_arr <= T_liq + 1.0)[0]
        idx_d22 = np.where(d_arr >= 0.22)[0]
        idx_d50 = np.where(d_arr >= delta_cell_halfwidth)[0]
        t_liq_hr = float(t_arr[idx_liq[0]]) if len(idx_liq) else float("nan")
        t_d22_hr = float(t_arr[idx_d22[0]]) if len(idx_d22) else float("nan")
        t_d50_hr = float(t_arr[idx_d50[0]]) if len(idx_d50) else float("nan")
        stable_ok = bool((T_arr[-1] >= T_liq + 20.0) and (d_arr[-1] <= 0.22))
        if stable_ok and p_frac < min_stable_p:
            min_stable_p = p_frac
        rows.append({
            "power_frac": p_frac,
            "T_bath_6h_C": float(np.interp(6.0, t_arr, T_arr) - 273.15),
            "T_bath_24h_C": float(np.interp(24.0, t_arr, T_arr) - 273.15),
            "T_bath_72h_C": float(T_arr[-1] - 273.15),
            "ledge_6h_cm": float(np.interp(6.0, t_arr, d_arr) * 100.0),
            "ledge_24h_cm": float(np.interp(24.0, t_arr, d_arr) * 100.0),
            "ledge_72h_cm": float(d_arr[-1] * 100.0),
            "hrs_to_liquidus": t_liq_hr,
            "hrs_to_ledge_22cm": t_d22_hr,
            "hrs_to_bridge_50cm": t_d50_hr,
            "stable_safe": int(stable_ok),
            "radau_vs_rk4_max_dT_K": max_rk4_diff_T,
            "radau_vs_rk4_max_dd_m": max_rk4_diff_d,
        })

    # Exact steady-state turndown limits:
    # (a) Temperature-only limit: T_bath(inf) = T_liq + 20 K (1,480 C) — assumes unlimited ledge growth!
    T_min_target = T_liq + 20.0
    Q_side_min = A_side * h_bath * (T_min_target - T_liq)
    Q_tb_min = Q_top_bot_nom * ((T_min_target - 300.0) / (T_nom - 300.0))
    p_min_T_only = (Q_side_min + Q_tb_min) / P_heat_nom
    # (b) Physical electrode-channel ledge-bridging limit: ledge thickness delta <= delta_max = 0.22 m
    #     (beyond +10 cm inward growth from 12 cm nominal, frozen slag encroaches on anodes/cathode pool)
    delta_max = 0.22
    Q_shell_dmax = A_side * k_ledge * (T_liq - T_shell) / delta_max
    T_at_dmax = T_liq + Q_shell_dmax / (A_side * h_bath)
    Q_tb_dmax = Q_top_bot_nom * ((T_at_dmax - 300.0) / (T_nom - 300.0))
    p_min_ledge = (Q_shell_dmax + Q_tb_dmax) / P_heat_nom
    print(f"  [MOE Freeze ODE {label} V={V_nom:.2f}V, f_chem={f_chem_exact:.3f}, P_heat={P_heat_nom/1e3:.0f} kW]")
    print(f"    P_min(T_liq+20K only, unconstrained ledge) = {p_min_T_only:.3f}")
    print(f"    P_min(ledge <= {delta_max*100:.0f} cm, T_b={T_at_dmax-273.15:.0f} C)   = {p_min_ledge:.3f}")
    return rows, p_min_ledge


def moe_anode_corrosion_sweep() -> List[Dict[str, float]]:
    """Sweep inert Cr70-Fe30 anode recession (mm/month) vs Cr contamination in liquid steel."""
    rows: List[Dict[str, float]] = []
    q_f = tc.fe2o3_electrolysis_limits(1873.15)["faraday_Ah_kg_Fe"]
    eta_f = moe_faradaic_efficiency(0.12)
    fe_kg = tc.STEEL_FE_FRAC * 1000.0
    for j_cm2 in (0.5, 1.0, 2.0):
        j_m2 = j_cm2 * 10_000.0
        a_m2_tpy = (fe_kg * q_f / eta_f) / (j_m2 * 8760.0)
        for rec_mm_mo in (0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0):
            mass_lost_kg_t = a_m2_tpy * (rec_mm_mo / 1000.0 * 12.0) * 7300.0
            cr_kg_t = mass_lost_kg_t * 0.70
            # Report 60% partition to metal (mid) and 100% (upper bound)
            rows.append({
                "j_A_cm2": j_cm2,
                "recession_mm_mo": rec_mm_mo,
                "anode_area_m2_per_Mtpy": a_m2_tpy * 1e6,
                "alloy_lost_kg_tSteel": mass_lost_kg_t,
                "cr_wt_pct_at_60pct_part": (cr_kg_t * 0.60 / 1000.0) * 100.0,
                "cr_wt_pct_at_100pct_part": (cr_kg_t * 1.00 / 1000.0) * 100.0,
                "anode_cost_usd_t": mass_lost_kg_t * 28.0 + 14.0,
                "passes_flat_0p05pct_Cr": int((cr_kg_t * 0.60 / 1000.0) * 100.0 <= 0.05),
                "passes_struct_0p10pct_Cr": int((cr_kg_t * 0.60 / 1000.0) * 100.0 <= 0.10),
            })
    return rows


def write_csv(path: Path, rows: List[Dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    keys: List[str] = []
    for r in rows:
        for k in r.keys():
            if k not in keys:
                keys.append(k)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main() -> None:
    ores = tc.load_ores()
    freeze_rows, p_min_moe = simulate_moe_freeze()
    write_csv(OUT_DIR / "moe_freeze.csv", freeze_rows)

    anode_rows = moe_anode_corrosion_sweep()
    write_csv(OUT_DIR / "moe_anode_sweep.csv", anode_rows)

    # Evaluate all routes across all 4 ores for 2026 & 2035
    route_rows: List[Dict] = []
    for oid, ore in ores.items():
        route_rows.append(model_bf_bof(ore, coking_coal_usd_t=200.0, brownfield_reline=False))
        route_rows.append(model_bf_bof(ore, coking_coal_usd_t=200.0, brownfield_reline=True))
        for era in ("2026", "2035"):
            if oid == "DR_67":
                route_rows.append(model_h2_dri(ore, mode="EAF", era=era, use_biocarbon=False))
                route_rows.append(model_h2_dri(ore, mode="EAF", era=era, use_biocarbon=True))
            route_rows.append(model_h2_dri(ore, mode="ESF_SHAFT", era=era, use_biocarbon=False))
            route_rows.append(model_h2_dri(ore, mode="ESF_FB", era=era, use_biocarbon=False))
            route_rows.append(model_h2_dri(ore, mode="ESF_FB", era=era, use_biocarbon=True))
            route_rows.append(model_alk_ew(ore, era=era, beneficiate=False))
            route_rows.append(model_alk_ew(ore, era=era, beneficiate=True))
            route_rows.append(model_acid_ew(ore, era=era, hor_anode=False, drained_nights=True))
            route_rows.append(model_acid_ew(ore, era=era, hor_anode=False, drained_nights=False))
            route_rows.append(model_acid_ew(ore, era=era, hor_anode=True, drained_nights=True))
            route_rows.append(model_moe(ore, era=era, p_min_override=p_min_moe))

    # Fundamental 2nd-law check: every route's total electricity must exceed Fe2O3 Gibbs min (1.83 MWh/t steel)
    min_gibbs_steel = tc.fe2o3_electrolysis_limits(298.15)["gibbs_MWh_tFe"] * tc.STEEL_FE_FRAC
    for r in route_rows:
        if r["route"].startswith("BF_"):
            continue
        assert r["total_elec_MWh_t"] > min_gibbs_steel, f"2nd-law violation: {r}"

    # Check Pilbara ESF SEC aligns with published range 550-780 kWh/tHM
    pilb_esf = [r for r in route_rows if r["route"] == "H2_DRI_ESF_FB" and r["ore_id"] == "PILBARA_62" and r["era"] == "2026"][0]
    assert 0.50 <= pilb_esf["melter_MWh_t"] <= 0.85, f"ESF melter SEC out of range: {pilb_esf['melter_MWh_t']}"

    write_csv(OUT_DIR / "route_physics.csv", route_rows)

    print("=== KEY PHYSICS SUMMARY ON PILBARA_62 (2026 era, 1.000 t crude steel) ===")
    for r in route_rows:
        if r["ore_id"] == "PILBARA_62" and (r.get("era", "2026") == "2026"):
            if r["route"].startswith("BF_"):
                print(f"  {r['route']:20s} | coal={r['coal_kg_t']:5.1f} kg | slag={r['slag_kg_t']:5.1f} kg | "
                      f"CO2={r['total_co2_t_t']:.2f} t/t | cost=${r['total_usd_t']:6.1f}/t")
            else:
                co2_s = f"{r['fossil_co2_t_t']:.3f}"
                extra = ""
                if "naoh_makeup_kg_t" in r:
                    extra = f" | NaOH={r['naoh_makeup_kg_t']:4.1f} kg | V={r['V_cell_V']:.2f}V | FE={r['eta_F']:.2f} | A={r['cell_area_m2_per_tpy']*1e6:,.0f} m2/Mt"
                elif "acid_makeup_kg_t" in r:
                    extra = f" | Acid={r['acid_makeup_kg_t']:4.1f} kg | V={r['V_cell_V']:.2f}V | FE={r['eta_F']:.2f} | A={r['cell_area_m2_per_tpy']*1e6:,.0f} m2/Mt"
                elif r["route"] == "MOE":
                    extra = f" | V={r['V_cell_V']:.2f}V | FE={r['eta_F']:.2f} | Cr={r['cr_wt_pct_steel']:.3f}% | P_min={r['p_min_reduction']:.2f}"
                elif "melter_MWh_t" in r:
                    extra = f" | H2={r['h2_kg_t']:4.1f} kg | ESF={r['melter_MWh_t']*1000:.0f} kWh | P_min={r['p_min_reduction']:.2f}"
                print(f"  {r['route']:20s} | elec={r['total_elec_MWh_t']:5.2f} MWh/t | CO2={co2_s} t/t{extra}")

    print("\n=== MOE FREEZE-OUT TRAJECTORY (600 kA cell, T_liq=1460 C, ledge_max=22 cm, bridge=50 cm) ===")
    for fr in freeze_rows:
        print(f"  p={fr['power_frac']:.2f} | T_6h={fr['T_bath_6h_C']:6.1f} C | T_24h={fr['T_bath_24h_C']:6.1f} C | "
              f"d_6h={fr['ledge_6h_cm']:4.1f} cm | d_24h={fr['ledge_24h_cm']:4.1f} cm | "
              f"t_liq={fr['hrs_to_liquidus']:5.1f} h | t_d22={fr['hrs_to_ledge_22cm']:5.1f} h | "
              f"t_br50={fr['hrs_to_bridge_50cm']:5.1f} h | RK4_err={fr['radau_vs_rk4_max_dT_K']:.2e} K")
    print(f"Saved {len(route_rows)} route rows, {len(freeze_rows)} freeze rows, {len(anode_rows)} anode sweep rows.")


if __name__ == "__main__":
    main()
