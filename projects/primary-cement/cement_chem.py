"""First-principles thermochemistry, stoichiometry, Faraday energy floors, and
gigatonne co-product mass-balance closure for zero-carbon primary cement
without carbon capture (2025 USGS / GCP-CEM baseline: 3.8 Gt/yr cement,
~1.5 Gt/yr calcination process CO2 + ~0.9 Gt/yr kiln fuel CO2 = 2.4 Gt/yr).

Pathways compared (all evaluated per 1 metric tonne ASTM-equivalent binder
strength basis, zero byproduct revenues credited in base case):
1. OPC_REF: Ordinary Portland Cement (91% clinker / 4% limestone / 5% gypsum;
   note: US/global average clinker factor ~0.72-0.76 with SCMs; we track BOTH
   pure OPC clinker-factor 0.91 and global-avg 0.74!).
2. E_KILN_OPC: Electrified plasma/inductive rotary kiln on limestone (removes
   fuel CO2, leaves 100% calcination process CO2 — critical baseline!).
3. LC3_50: Limestone Calcined Clay Cement (50% clinker / 30% metakaolin /
   15% limestone / 5% gypsum), electric clay calciner at 800 C (Scrivener/EPFL).
4. E_CA_SILICATE_WOLL: Ambient electrochemical pH-swing cement from wollastonite
   (CaSiO3) — Sublime-class ideal non-carbonate route (co-products: SiO2, H2, O2).
5. E_CA_SILICATE_SLAG: Ambient electrochemical pH-swing on steelmaking BF slag
   (abundant waste Ca-silicate, capped by global BF slag supply!).
6. ANORTHITE_REFINERY: Acid/chemical extraction of anorthite (CaAl2Si2O8) —
   Brimstone-class route co-producing OPC + Al2O3 + SiO2 SCM.
7. MG_SILICATE_CARBONATE: Ultramafic olivine/serpentinite Mg(OH)2 carbonatable
   cement (net-negative theoretical CO2 IF carbonated with air/flue CO2 and
   powered by zero-carbon energy!).

Exact NIST/JANAF enthalpies and Gibbs free energies (298.15 K, kJ/mol).
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

# Physical constants
FARADAY = 96485.33212  # C / mol e-
R_GAS = 8.314462618

# Molar masses (g/mol)
M_CACO3 = 100.0869
M_CAO = 56.0774
M_CAOH2 = 74.0927
M_CO2 = 44.0095
M_SIO2 = 60.0843
M_CASIO3 = 116.1617  # wollastonite
M_AL2O3 = 101.9613
M_ANORTH = 278.2073  # CaAl2Si2O8
M_MGO = 40.3044
M_MGOH2 = 58.3197
M_MGCO3 = 84.3139
M_FORSTER = 140.6931  # Mg2SiO4 (olivine)
M_H2O = 18.0153
M_H2 = 2.0159
M_O2 = 31.9988

# Standard molar enthalpies & Gibbs free energies of formation (298.15 K, kJ/mol).
# Harmonized to USGS Bulletin 2131 (Robie & Hemingway, 1995) for minerals and
# CODATA/NIST for H2O(l), H2O(g), CO2(g), H2(g), O2(g).
DH_F = {
    "CaCO3_c": -1207.40,      # USGS Bull. 2131 (calcite)
    "CaO_c": -635.10,         # USGS Bull. 2131 (lime)
    "Ca(OH)2_c": -986.10,     # USGS Bull. 2131 (portlandite)
    "CO2_g": -393.51,         # CODATA
    "SiO2_q": -910.70,        # USGS Bull. 2131 (quartz)
    "CaSiO3_woll": -1634.90,  # USGS Bull. 2131 (wollastonite)
    "Al2O3_cor": -1675.70,    # USGS Bull. 2131 (corundum)
    "CaAl2Si2O8_an": -4234.0, # USGS Bull. 2131 (anorthite)
    "MgO_c": -601.60,         # USGS Bull. 2131 (periclase)
    "Mg(OH)2_c": -924.50,     # USGS Bull. 2131 (brucite)
    "MgCO3_c": -1113.30,      # USGS Bull. 2131 (magnesite)
    "Mg2SiO4_fo": -2173.0,    # USGS Bull. 2131 (forsterite)
    "H2O_l": -285.83,         # CODATA
    "H2O_g": -241.83,         # CODATA
    "H2_g": 0.0,
    "O2_g": 0.0,
}

DG_F = {
    "CaCO3_c": -1128.50,      # USGS Bull. 2131
    "CaO_c": -603.10,         # USGS Bull. 2131
    "Ca(OH)2_c": -898.50,     # USGS Bull. 2131
    "CO2_g": -394.36,         # CODATA
    "SiO2_q": -856.30,        # USGS Bull. 2131
    "CaSiO3_woll": -1549.70,  # USGS Bull. 2131
    "Al2O3_cor": -1582.30,    # USGS Bull. 2131
    "CaAl2Si2O8_an": -4007.9, # USGS Bull. 2131
    "MgO_c": -569.30,         # USGS Bull. 2131
    "Mg(OH)2_c": -833.50,     # USGS Bull. 2131
    "MgCO3_c": -1029.50,      # USGS Bull. 2131
    "Mg2SiO4_fo": -2053.6,    # USGS Bull. 2131
    "H2O_l": -237.13,         # CODATA
    "H2O_g": -228.58,         # CODATA
    "H2_g": 0.0,
    "O2_g": 0.0,
}

# Global annual market / supply ceilings (2025, Mt/yr)
GLOBAL_CEMENT_MT_YR = 3800.0  # USGS 2025 estimate (3.9 Gt 2024, 3.8 Gt 2025)
GLOBAL_ALUMINA_MT_YR = 145.0  # Smelter-grade alumina global demand
GLOBAL_SCM_SILICA_MARKET_MT_YR = 450.0  # amorphous reactive silica / metakaolin market absorption ceiling
GLOBAL_BF_SLAG_MT_YR = 360.0  # ~280 kg slag/t pig iron * 1.3 Gt/yr BF iron (declining as steel decarbonizes!)
GLOBAL_WOLLASTONITE_RESERVE_MT = 100.0  # USGS commercial mined wollastonite reserve ~100 Mt (NOT 100 Gt!)
GLOBAL_WOLLASTONITE_PROD_MT_YR = 1.2  # USGS current annual production ~1.2 Mt/yr!
GLOBAL_KAOLIN_POTENTIAL_MT_YR = 1500.0  # ample kaolinitic clay (>75% of plants within local radius, Scrivener)
GLOBAL_ULTRAMAFIC_GT = 100000.0  # >100,000 Gt olivine/serpentinite crustally abundant


def rxn_thermo(reactants: dict[str, float], products: dict[str, float]) -> tuple[float, float]:
    """Return (dH_rxn_kJ, dG_rxn_kJ) at 298.15 K."""
    dH = sum(v * DH_F[k] for k, v in products.items()) - sum(v * DH_F[k] for k, v in reactants.items())
    dG = sum(v * DG_F[k] for k, v in products.items()) - sum(v * DG_F[k] for k, v in reactants.items())
    return dH, dG


def compute_reactions() -> dict[str, dict]:
    """Compute exact thermodynamic benchmarks for the 4 core mineral reactions."""
    # R1: Limestone calcination: CaCO3 -> CaO + CO2
    dH_calc, dG_calc = rxn_thermo({"CaCO3_c": 1}, {"CaO_c": 1, "CO2_g": 1})
    # R2: Wollastonite hydration/dissolution: CaSiO3 + H2O -> Ca(OH)2 + SiO2
    dH_woll, dG_woll = rxn_thermo({"CaSiO3_woll": 1, "H2O_l": 1}, {"Ca(OH)2_c": 1, "SiO2_q": 1})
    # R3: Water electrolysis (pH-swing core driving reaction): H2O -> H2 + 0.5 O2 (2 e-)
    dH_we, dG_we = rxn_thermo({"H2O_l": 1}, {"H2_g": 1, "O2_g": 0.5})
    e_rev_we = dG_we * 1000.0 / (2.0 * FARADAY)  # 1.229 V
    e_tn_we = dH_we * 1000.0 / (2.0 * FARADAY)  # 1.481 V
    # R4: Anorthite breakdown (acidic leaching / reprecipitation):
    # CaAl2Si2O8 + H2O -> Ca(OH)2 + Al2O3 + 2 SiO2
    dH_an, dG_an = rxn_thermo({"CaAl2Si2O8_an": 1, "H2O_l": 1}, {"Ca(OH)2_c": 1, "Al2O3_cor": 1, "SiO2_q": 2})
    # R5: Forsterite carbonation: Mg2SiO4 + 2 CO2 -> 2 MgCO3 + SiO2 (exothermic!)
    dH_fo_c, dG_fo_c = rxn_thermo({"Mg2SiO4_fo": 1, "CO2_g": 2}, {"MgCO3_c": 2, "SiO2_q": 1})
    # R6: Forsterite -> Mg(OH)2 + SiO2
    dH_fo_h, dG_fo_h = rxn_thermo({"Mg2SiO4_fo": 1, "H2O_l": 2}, {"Mg(OH)2_c": 2, "SiO2_q": 1})

    return {
        "limestone_calcination": {
            "dH_kJ_mol": dH_calc,
            "dG_kJ_mol": dG_calc,
            "mj_per_kg_cao": dH_calc / M_CAO,
            "co2_kg_per_kg_cao": M_CO2 / M_CAO,
            "caco3_kg_per_kg_cao": M_CACO3 / M_CAO,
        },
        "wollastonite_to_caoh2_sio2": {
            "dH_kJ_mol": dH_woll,
            "dG_kJ_mol": dG_woll,
            "sio2_per_caoh2": M_SIO2 / M_CAOH2,
            "woll_per_caoh2": M_CASIO3 / M_CAOH2,
        },
        "water_electrolysis_2e": {
            "dH_kJ_mol": dH_we,
            "dG_kJ_mol": dG_we,
            "e_rev_v": e_rev_we,
            "e_tn_v": e_tn_we,
        },
        "anorthite_split": {
            "dH_kJ_mol": dH_an,
            "dG_kJ_mol": dG_an,
            "al2o3_per_cao": M_AL2O3 / M_CAO,
            "sio2_per_cao": (2 * M_SIO2) / M_CAO,
            "anorth_per_cao": M_ANORTH / M_CAO,
        },
        "forsterite_carbonation": {
            "dH_kJ_mol": dH_fo_c,
            "dG_kJ_mol": dG_fo_c,
            "co2_seq_kg_per_kg_mgco3": M_CO2 / M_MGCO3,
        },
        "forsterite_to_mgoh2": {
            "dH_kJ_mol": dH_fo_h,
            "dG_kJ_mol": dG_fo_h,
            "mgoh2_per_forsterite": (2 * M_MGOH2) / M_FORSTER,
            "sio2_per_forsterite": M_SIO2 / M_FORSTER,
        },
    }


@dataclass(frozen=True)
class CementPathway:
    name: str
    clinker_factor: float
    elec_kwh_t: float  # total electrical energy (electrolysis + grinding + e-calciner)
    fuel_mj_t: float  # thermal fossil fuel input (MJ/t cement)
    process_co2_kg_t: float  # direct calcination/mineral CO2 (kg CO2/t cement)
    mineral_co2_uptake_kg_t: float  # permanent stoichiometric curing uptake (negative)
    feedstock_t_per_t: float
    feedstock_name: str
    # Co-products per tonne cement (mass ratio)
    coprod_al2o3_t_t: float
    coprod_sio2_t_t: float
    coprod_h2_kg_t: float
    coprod_o2_kg_t: float
    # Supply ceiling (Mt cement / yr) considering raw material + co-product markets
    raw_supply_mt_yr: float
    coprod_market_cap_mt_yr: float
    # Non-energy baseline cost components (2025 USD / t cement, greenfield plant)
    capex_usd_t_yr: float  # installed overnight CAPEX ($ / (t/yr))
    feedstock_usd_t: float  # quarried/delivered raw rock + gypsum + additives
    fixed_om_usd_t: float
    var_consum_usd_t: float  # membranes, acid makeup, grinding balls, liners
    flexible_dispatch: bool  # can Ca(OH)2 / binder precursor ramp with hourly RE?
    flex_p_min: float  # minimum stack load fraction
    note: str


# Stoichiometric derivation constants:
# 1 t OPC clinker contains ~0.65 t CaO -> emits 0.65 * (44.0095/56.0774) = 0.510 t process CO2!
# Global cement fuel energy ~ 3.3 GJ/t clinker (coal/petcoke ~94 kg CO2/GJ -> 310 kg CO2/t clinker)
# Grinding + quarry electricity ~ 105 kWh/t cement.
CAO_PER_CLINKER = 0.65
PROC_CO2_PER_CLINKER = CAO_PER_CLINKER * (M_CO2 / M_CAO) * 1000.0  # 510.1 kg CO2/t clinker

# Electrochemical Ca(OH)2 via 2-electron water pH-swing (Sublime-class):
# Each mole Ca2+ liberated needs 2 mol H+ (anode) and 2 mol OH- (cathode) -> 2 mol e-!
# Faraday charge per tonne Ca(OH)2 = 2 * 96485.33 * (1e6 / 74.0927) = 2.60446e9 C = 723.46 kAh/t Ca(OH)2.
# Wait: for 1 t cement containing ~0.60 t CaO-eq (i.e. 0.793 t Ca(OH)2 + 0.21 t reactive SiO2/additives):
#   Wait: 1 t OPC clinker = 0.65 t CaO -> 0.859 t Ca(OH)2. Blended 1:1 with reactive silica/additives
#   or ~0.62 t CaO eq for hydraulic binder (Sublime uses ~0.55-0.65 t CaO-eq/t cement).
#   Using 0.55 t CaO-eq/t cement -> 0.727 t Ca(OH)2/t cement:
#     Faraday charge = 0.727 * 723.46 = 526.0 kAh/t cement!
#     At V_cell = 2.40 V (realistic pH-swing cell with acid/base ΔpH + ohmic + η_OER + η_HER):
#       Cell electricity = 526.0 * 2.40 = 1,262 kWh/t cement!
#     Wait: at 2.80 V -> 1,473 kWh/t; plus crushing/grinding/blending ~140 kWh/t -> ~1,400-1,610 kWh/t!
#     Co-products from 0.727 t Ca(OH)2 (9.81 kmol Ca2+ -> 9.81 kmol H2 + 4.91 kmol O2):
#       H2 = 9.81 * 2.0159 = 19.8 kg H2/t cement! (LHV = 659 kWh/t — huge uncredited sensitivity!)
#       O2 = 4.91 * 31.9988 = 157.0 kg O2/t cement!
#     Wollastonite CaSiO3 needed = 9.81 kmol * 116.16 = 1.139 t/t cement -> yields 0.589 t SiO2/t!

CA_KMOL_PER_T_ECEM = (0.55 / M_CAO) * 1000.0  # 9.808 kmol Ca / t cement (0.55 t CaO-eq)
FARADAY_KAH_T_ECEM = CA_KMOL_PER_T_ECEM * 2.0 * FARADAY / 3.6e3  # 525.7 kAh / t cement
H2_KG_T_ECEM = CA_KMOL_PER_T_ECEM * M_H2  # 19.77 kg H2 / t cement
O2_KG_T_ECEM = 0.5 * CA_KMOL_PER_T_ECEM * M_O2  # 156.92 kg O2 / t cement
WOLL_T_T_ECEM = CA_KMOL_PER_T_ECEM * M_CASIO3 / 1000.0  # 1.139 t CaSiO3 / t cement
SIO2_FROM_WOLL_T_T = CA_KMOL_PER_T_ECEM * M_SIO2 / 1000.0  # 0.589 t SiO2 / t cement

# Anorthite refinery (Brimstone-class):
# 1 t OPC clinker needs 0.65 t CaO = 11.591 kmol Ca -> requires 11.591 kmol anorthite (CaAl2Si2O8):
#   Anorthite mass = 11.591 * 278.21 / 1000 = 3.225 t/t clinker (for clinker-factor 0.91 -> 2.935 t/t cement)
#   Gross oxide split per t cement:
#     Al2O3 = 1.075 t/t cement;  SiO2 = 1.268 t/t cement
#   Net exported co-product after reserving OPC clinker's internal Al2O3 (~0.048 t/t) & SiO2 (~0.19 t/t)
#   (plus separate ~0.027 t Fe2O3, ~0.04 t limestone, ~0.05 t gypsum inputs — noted explicitly in docs).
ANORTH_KMOL_PER_T_CEM = (0.91 * CAO_PER_CLINKER / M_CAO) * 1000.0  # 10.548 kmol Ca/t cement
ANORTH_T_T_CEM = ANORTH_KMOL_PER_T_CEM * M_ANORTH / 1000.0
AL2O3_FROM_ANORTH_T_T = ANORTH_KMOL_PER_T_CEM * M_AL2O3 / 1000.0
SIO2_FROM_ANORTH_T_T = 2.0 * ANORTH_KMOL_PER_T_CEM * M_SIO2 / 1000.0
MG_KMOL_PER_T_CEM = (0.45 / M_MGO) * 1000.0  # 11.165 kmol Mg / t cement (exact!)


PATHWAYS: dict[str, CementPathway] = {
    "OPC_REF_91": CementPathway(
        name="OPC_REF_91",
        clinker_factor=0.91,
        elec_kwh_t=105.0,
        fuel_mj_t=0.91 * 3300.0,  # 3.00 GJ/t cement (coal/petcoke ~94 gCO2/MJ)
        process_co2_kg_t=0.91 * PROC_CO2_PER_CLINKER,  # 464 kg/t
        mineral_co2_uptake_kg_t=0.0,
        feedstock_t_per_t=1.42,  # limestone + clay + sand + gypsum
        feedstock_name="limestone+clay",
        coprod_al2o3_t_t=0.0,
        coprod_sio2_t_t=0.0,
        coprod_h2_kg_t=0.0,
        coprod_o2_kg_t=0.0,
        raw_supply_mt_yr=10000.0,
        coprod_market_cap_mt_yr=10000.0,
        capex_usd_t_yr=240.0,  # modern dry rotary kiln greenfield
        feedstock_usd_t=12.0,
        fixed_om_usd_t=14.0,
        var_consum_usd_t=5.0,
        flexible_dispatch=False,
        flex_p_min=0.80,
        note="Reference OPC CEM I (91% clinker); coal kiln $3.5/GJ fuel added in TEA",
    ),
    "OPC_GLOBAL_AVG_74": CementPathway(
        name="OPC_GLOBAL_AVG_74",
        clinker_factor=0.74,
        elec_kwh_t=102.0,
        fuel_mj_t=0.74 * 3300.0,
        process_co2_kg_t=0.74 * PROC_CO2_PER_CLINKER,  # 377 kg/t
        mineral_co2_uptake_kg_t=0.0,
        feedstock_t_per_t=1.35,
        feedstock_name="limestone+SCM",
        coprod_al2o3_t_t=0.0,
        coprod_sio2_t_t=0.0,
        coprod_h2_kg_t=0.0,
        coprod_o2_kg_t=0.0,
        raw_supply_mt_yr=4500.0,
        coprod_market_cap_mt_yr=4500.0,
        capex_usd_t_yr=220.0,
        feedstock_usd_t=15.0,
        fixed_om_usd_t=13.0,
        var_consum_usd_t=5.0,
        flexible_dispatch=False,
        flex_p_min=0.80,
        note="2025 global average clinker factor (~0.74); SCMs shrink with coal/BF exit",
    ),
    "E_KILN_OPC": CementPathway(
        name="E_KILN_OPC",
        clinker_factor=0.91,
        # Electric kiln replaces 3.0 GJ/t fuel @ 90% thermal eff = 927 kWh/t + 105 grinding
        elec_kwh_t=1032.0,
        fuel_mj_t=0.0,
        process_co2_kg_t=0.91 * PROC_CO2_PER_CLINKER,  # 464 kg/t STILL EMITTED!
        mineral_co2_uptake_kg_t=0.0,
        feedstock_t_per_t=1.42,
        feedstock_name="limestone+clay",
        coprod_al2o3_t_t=0.0,
        coprod_sio2_t_t=0.0,
        coprod_h2_kg_t=0.0,
        coprod_o2_kg_t=0.0,
        raw_supply_mt_yr=10000.0,
        coprod_market_cap_mt_yr=10000.0,
        capex_usd_t_yr=320.0,
        feedstock_usd_t=12.0,
        fixed_om_usd_t=16.0,
        var_consum_usd_t=7.0,
        flexible_dispatch=False,
        flex_p_min=0.70,
        note="Eliminates fuel CO2 only; 62% of OPC CO2 (CaCO3 calcination) remains!",
    ),
    "LC3_50_E_CALC": CementPathway(
        name="LC3_50_E_CALC",
        clinker_factor=0.50,
        # 50% clinker kiln fuel kept in fuel_mj_t; 30% clay electric flash-calciner @ 800 C
        # (~2.2 MJ/kg clay * 0.30 / 0.85 eff = 216 kWh/t) + 110 kWh/t grinding
        elec_kwh_t=326.0,
        fuel_mj_t=0.50 * 3300.0,  # 1.65 GJ/t (remaining clinker kiln; could also electrify)
        process_co2_kg_t=0.50 * PROC_CO2_PER_CLINKER,  # 255 kg/t
        mineral_co2_uptake_kg_t=0.0,
        feedstock_t_per_t=1.25,
        feedstock_name="limestone+kaolin_clay",
        coprod_al2o3_t_t=0.0,
        coprod_sio2_t_t=0.0,
        coprod_h2_kg_t=0.0,
        coprod_o2_kg_t=0.0,
        raw_supply_mt_yr=GLOBAL_KAOLIN_POTENTIAL_MT_YR / 0.30,  # 5,000 Mt/yr cement eq
        coprod_market_cap_mt_yr=5000.0,
        capex_usd_t_yr=215.0,  # lower kiln share + simpler flash calciner
        feedstock_usd_t=11.0,
        fixed_om_usd_t=12.0,
        var_consum_usd_t=5.0,
        flexible_dispatch=False,
        flex_p_min=0.75,
        note="Near-term lowest-cost lever; cuts CO2 ~40-45% w/o CCS; cannot hit zero alone",
    ),
    "E_SILICATE_WOLL": CementPathway(
        name="E_SILICATE_WOLL",
        clinker_factor=0.0,
        # Faraday 525.7 kAh/t * 2.40 V = 1,262 kWh/t + 160 kWh/t grinding/pumps/drying
        elec_kwh_t=FARADAY_KAH_T_ECEM * 2.40 + 160.0,
        fuel_mj_t=0.0,
        process_co2_kg_t=0.0,
        mineral_co2_uptake_kg_t=0.0,
        feedstock_t_per_t=WOLL_T_T_ECEM + 0.05,  # +5% gypsum/minor additives
        feedstock_name="wollastonite (CaSiO3)",
        coprod_al2o3_t_t=0.0,
        # 0.727 t Ca(OH)2 + 0.589 t SiO2 + 0.050 t gypsum = 1.366 t dry solid per 0.55 t CaO-eq:
        # ~0.273 t SiO2 fills binder to 1.000 t; excess ~0.316 t SiO2 is exported SCM (+0.353 t H2O consumed).
        coprod_sio2_t_t=SIO2_FROM_WOLL_T_T - (1.0 - 0.05 - CA_KMOL_PER_T_ECEM * M_CAOH2 / 1000.0),
        coprod_h2_kg_t=H2_KG_T_ECEM,
        coprod_o2_kg_t=O2_KG_T_ECEM,
        # Hard global limit! Current wollastonite mining is only 1.2 Mt/yr!
        raw_supply_mt_yr=GLOBAL_WOLLASTONITE_PROD_MT_YR / WOLL_T_T_ECEM,  # ~1.05 Mt/yr today!
        coprod_market_cap_mt_yr=GLOBAL_CEMENT_MT_YR,
        capex_usd_t_yr=580.0,  # electrochemical stacks + dissolution + dewatering + BoP
        feedstock_usd_t=42.0,  # natural silicate quarry + haul (vs $90-180/t specialty woll!)
        fixed_om_usd_t=22.0,
        var_consum_usd_t=18.0,  # membranes/electrode refurb/acid makeup
        flexible_dispatch=True,  # Ca(OH)2 dry powder stored in cheap silos!
        flex_p_min=0.10,
        note="Sublime-class pH-swing on CaSiO3 (FE=1.0 ideal); ~0.366 t/t excess SiO2+0.353 t H2O; woll capped!",
    ),
    "E_SILICATE_BASALT_SLAG": CementPathway(
        name="E_SILICATE_BASALT_SLAG",
        clinker_factor=0.0,
        # Basalt/slag is less reactive & lower CaO wt% (~10-40% CaO), needing higher V_cell
        # (~2.80 V incl. purification/precipitation) + finer grinding/leaching (~260 kWh/t)
        elec_kwh_t=FARADAY_KAH_T_ECEM * 2.80 + 260.0,
        fuel_mj_t=0.0,
        process_co2_kg_t=0.0,
        mineral_co2_uptake_kg_t=0.0,
        feedstock_t_per_t=2.20,  # lower-grade mafic rock/mixed slag avg (BF slag ~38% CaO alone is ~1.45 t/t)
        feedstock_name="BF slag / Ca-rich mafic rock",
        coprod_al2o3_t_t=0.12,
        coprod_sio2_t_t=0.65,  # reactive silica / SCM blend (or inert tailing if basalt)
        coprod_h2_kg_t=H2_KG_T_ECEM,
        coprod_o2_kg_t=O2_KG_T_ECEM,
        # BF slag slice at 2.20 t/t = 163.6 Mt/yr (4.3%); note pure 38% CaO BF slag ~1.45 t/t gives 248 Mt/yr (6.5%).
        raw_supply_mt_yr=GLOBAL_BF_SLAG_MT_YR / 2.20,
        coprod_market_cap_mt_yr=GLOBAL_ALUMINA_MT_YR / 0.12,  # Al2O3 market-absorption cap (~1,208 Mt/yr)
        capex_usd_t_yr=690.0,  # larger leaching/filtration/impurity bleed train
        feedstock_usd_t=18.0,  # bulk mafic rock / slag delivered
        fixed_om_usd_t=26.0,
        var_consum_usd_t=24.0,  # impurity neutralization/bleed + membrane fouling
        flexible_dispatch=True,
        flex_p_min=0.10,
        note="Abundant rock option; faces Fe/Mg/Al separation, acid bleed & residue disposal",
    ),
    "ANORTHITE_REFINERY": CementPathway(
        name="ANORTHITE_REFINERY",
        clinker_factor=0.91,  # produces ASTM C150 OPC clinker!
        # Low-T rock dissolution + gypsum intermediate + electric kiln/calciner (~1,150 kWh/t
        # total incl. alumina drying & calcination; thermal acid regen may add heat)
        elec_kwh_t=1150.0,
        fuel_mj_t=0.0,
        process_co2_kg_t=0.0,  # zero carbonate CO2!
        mineral_co2_uptake_kg_t=0.0,
        feedstock_t_per_t=ANORTH_T_T_CEM,  # 2.935 t anorthite / t cement!
        feedstock_name="anorthite (CaAl2Si2O8)",
        # Net exported Al2O3/SiO2 after reserving internal OPC clinker demand (0.048 t Al2O3, 0.19 t SiO2/t):
        coprod_al2o3_t_t=AL2O3_FROM_ANORTH_T_T - 0.048,  # 1.027 t net exported Al2O3 / t cement
        coprod_sio2_t_t=SIO2_FROM_ANORTH_T_T - 0.190,    # 1.078 t net exported SiO2 / t cement
        coprod_h2_kg_t=0.0,
        coprod_o2_kg_t=0.0,
        raw_supply_mt_yr=5000.0,  # anorthite/plagioclase abundant in crust (~60% of crust)
        # HARD CO-PRODUCT MARKET CEILING: 145 Mt/yr Al2O3 / 1.027 t/t = 141.1 Mt cement/yr (3.7%)!
        coprod_market_cap_mt_yr=GLOBAL_ALUMINA_MT_YR / (AL2O3_FROM_ANORTH_T_T - 0.048),
        capex_usd_t_yr=740.0,  # chemical refinery + alumina calciner + OPC kiln
        feedstock_usd_t=26.0,  # ~2.94 t quarried/crushed anorthite @ ~$9/t
        fixed_om_usd_t=28.0,
        var_consum_usd_t=20.0,  # acid/reagent makeup & losses
        flexible_dispatch=False,
        flex_p_min=0.60,
        note="Brimstone-class; ASTM C150 drop-in; Al2O3 market caps standalone scale at 3.5%!",
    ),
    "MG_SILICATE_CARBONATE": CementPathway(
        name="MG_SILICATE_CARBONATE",
        clinker_factor=0.0,
        # Serpentinite/olivine acid/pH-swing dissolution -> Mg(OH)2 + CO2 curing -> MgCO3
        # Needs ~2x molar Mg for binder equivalent (~0.45 t MgO-eq = 11.16 kmol Mg/t)
        elec_kwh_t=MG_KMOL_PER_T_CEM * 2.0 * FARADAY / 3.6e3 * 2.50 + 380.0,
        fuel_mj_t=0.0,
        process_co2_kg_t=0.0,
        # Theoretical permanent curing uptake (only ~40-60% achieved in precast elements!)
        mineral_co2_uptake_kg_t=-MG_KMOL_PER_T_CEM * M_CO2 * 0.50,
        feedstock_t_per_t=1.60,  # olivine/serpentinite
        feedstock_name="olivine/serpentinite",
        coprod_al2o3_t_t=0.0,
        coprod_sio2_t_t=0.34,
        coprod_h2_kg_t=MG_KMOL_PER_T_CEM * M_H2,
        coprod_o2_kg_t=0.5 * MG_KMOL_PER_T_CEM * M_O2,
        raw_supply_mt_yr=10000.0,  # >100,000 Gt ultramafic rock globally
        coprod_market_cap_mt_yr=1200.0,  # precast / masonry / bricks (not structural poured concrete!)
        capex_usd_t_yr=640.0,
        feedstock_usd_t=16.0,
        fixed_om_usd_t=25.0,
        var_consum_usd_t=22.0,
        flexible_dispatch=True,
        flex_p_min=0.10,
        note="Potential net-negative precast binder; restricted to CO2-cured blocks/elements",
    ),
}


def crf(wacc: float = 0.09, years: float = 25.0) -> float:
    f = (1.0 + wacc) ** years
    return wacc * f / (f - 1.0)


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    thermo = compute_reactions()
    with (out_dir / "cement_thermochemistry.csv").open("w", newline="") as f:
        rows = []
        for name, d in thermo.items():
            row = {"reaction": name}
            row.update({k: round(v, 4) for k, v in d.items()})
            rows.append(row)
        # Union of keys
        keys = []
        for r in rows:
            for k in r:
                if k not in keys:
                    keys.append(k)
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)

    print("=== EXACT THERMODYNAMIC BENCHMARKS (298.15 K) ===")
    print(f"  CaCO3 -> CaO + CO2: dH={thermo['limestone_calcination']['dH_kJ_mol']:.2f} kJ/mol "
          f"({thermo['limestone_calcination']['co2_kg_per_kg_cao']:.4f} tCO2/tCaO)")
    print(f"  H2O -> H2 + 0.5 O2: E_rev={thermo['water_electrolysis_2e']['e_rev_v']:.4f} V, "
          f"E_tn={thermo['water_electrolysis_2e']['e_tn_v']:.4f} V")
    print(f"  CaSiO3 + H2O -> Ca(OH)2 + SiO2: dH={thermo['wollastonite_to_caoh2_sio2']['dH_kJ_mol']:.2f} kJ/mol, "
          f"dG={thermo['wollastonite_to_caoh2_sio2']['dG_kJ_mol']:.2f} kJ/mol")
    print(f"  CaAl2Si2O8 -> Ca(OH)2 + Al2O3 + 2SiO2: dH={thermo['anorthite_split']['dH_kJ_mol']:.2f} kJ/mol, "
          f"Al2O3/CaO={thermo['anorthite_split']['al2o3_per_cao']:.3f}")

    # Pathway mass balance & static baseline TEA ($50/MWh firm RE, $3.5/GJ coal, 9% WACC, 25 yr)
    crf_val = crf(0.09, 25.0)
    elec_usd_mwh = 50.0
    coal_usd_gj = 3.5
    coal_kg_co2_mj = 0.094  # coal/petcoke kiln fuel EF (~94 g CO2/MJ)
    p_rows = []
    print("\n=== PATHWAY BASELINE ($50/MWh zero-EF elec, $0/tCO2, zero byproduct credits) ===")
    for name, pw in PATHWAYS.items():
        capex_t = pw.capex_usd_t_yr * crf_val
        elec_t = pw.elec_kwh_t * elec_usd_mwh / 1000.0
        fuel_t = (pw.fuel_mj_t / 1000.0) * coal_usd_gj
        total_t = capex_t + elec_t + fuel_t + pw.feedstock_usd_t + pw.fixed_om_usd_t + pw.var_consum_usd_t
        co2_fuel = pw.fuel_mj_t * coal_kg_co2_mj
        co2_net = pw.process_co2_kg_t + co2_fuel + pw.mineral_co2_uptake_kg_t
        # Maximum planetary deployment share (min of raw rock & co-product market absorption!)
        max_mt = min(pw.raw_supply_mt_yr, pw.coprod_market_cap_mt_yr, GLOBAL_CEMENT_MT_YR)
        pct_global = 100.0 * max_mt / GLOBAL_CEMENT_MT_YR
        # Global co-product flood ratio if scaled to 100% of 3.8 Gt/yr cement
        al2o3_vs_mkt = (pw.coprod_al2o3_t_t * GLOBAL_CEMENT_MT_YR) / GLOBAL_ALUMINA_MT_YR
        p_rows.append(
            {
                "pathway": name,
                "clinker_factor": pw.clinker_factor,
                "elec_kwh_t": round(pw.elec_kwh_t, 1),
                "fuel_mj_t": round(pw.fuel_mj_t, 0),
                "process_co2_kg_t": round(pw.process_co2_kg_t, 1),
                "fuel_co2_kg_t": round(co2_fuel, 1),
                "mineral_uptake_kg_t": round(pw.mineral_co2_uptake_kg_t, 1),
                "net_co2_kg_t_zero_ef": round(co2_net, 1),
                "feedstock_t_t": round(pw.feedstock_t_per_t, 3),
                "coprod_al2o3_t_t": round(pw.coprod_al2o3_t_t, 3),
                "coprod_sio2_t_t": round(pw.coprod_sio2_t_t, 3),
                "coprod_h2_kg_t": round(pw.coprod_h2_kg_t, 2),
                "coprod_o2_kg_t": round(pw.coprod_o2_kg_t, 1),
                "al2o3_flood_at_3p8Gt": round(al2o3_vs_mkt, 2),
                "raw_supply_mt_yr": round(pw.raw_supply_mt_yr, 1),
                "coprod_cap_mt_yr": round(pw.coprod_market_cap_mt_yr, 1),
                "effective_cap_pct_global": round(pct_global, 1),
                "capex_usd_t": round(capex_t, 2),
                "elec_usd_t": round(elec_t, 2),
                "fuel_usd_t": round(fuel_t, 2),
                "other_opex_usd_t": round(pw.feedstock_usd_t + pw.fixed_om_usd_t + pw.var_consum_usd_t, 2),
                "total_usd_t_zero_credit": round(total_t, 2),
                "flex_dispatch": pw.flexible_dispatch,
                "note": pw.note,
            }
        )
        print(
            f"  {name:24s} ${total_t:6.1f}/t | CO2={co2_net:6.1f} kg/t | "
            f"elec={pw.elec_kwh_t:6.0f} kWh/t | cap={pct_global:5.1f}% global | "
            f"Al2O3_flood={al2o3_vs_mkt:4.1f}x"
        )

    with (out_dir / "cement_pathways.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(p_rows[0].keys()))
        w.writeheader()
        w.writerows(p_rows)

    print("Saved cement_thermochemistry.csv and cement_pathways.csv")


if __name__ == "__main__":
    run_all()
