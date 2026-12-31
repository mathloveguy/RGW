"""First-principles thermochemistry, cell-voltage physics, anode-effect PFC
accounting, and pathway TEA for zero-carbon primary aluminum.

Baseline anchored to International Aluminium Institute (IAI, 2023/2024):
  - Global primary Al output:     72.8 Mt Al/yr
  - Global average smelter power: 14.18 MWh AC/t Al (~1,032 TWh/yr)
  - Direct process + baking + PFC emissions:
      * Prebaked carbon anode consumption: ~0.415 t C/t Al -> 1.521 t CO2/t Al
      * Anode baking fuel/tar CO2:         ~0.100 t CO2/t Al
      * PFC (CF4 + C2F6, AR6 GWP100):      ~0.048 kg CF4 + 0.004 kg C2F6/t Al
                                           -> 0.404 t CO2e/t Al global avg
                                           (modern PFPB best practice: ~0.06 t CO2e/t!)
  - Scope 2 electricity CO2 (global ~0.58 t CO2/MWh coal-heavy avg): ~8.22 t CO2/t Al
  - Upstream alumina refining (Bayer process, ~1.92 t Al2O3/t Al * ~1.15 t CO2e/t Al2O3):
    ~2.21 t CO2e/t Al (~161 Mt CO2e/yr globally!)
  - Core smelting + refining footprint: ~12.46 t CO2e/t Al (~0.907 Gt/yr;
    full IAI cradle-to-gate incl. bauxite/petcoke/casting/transport is ~14.4 t CO2e/t = ~1.05 Gt/yr;
    difference of ~1.94 t/t is explicitly reconciled in docs!).

Thermochemical constants: NIST/JANAF 298.15 K with exact liquid-Al fusion and
entropy-shifted 960 C (1233.15 K) bath equilibrium.
AR6 WGI Table 7.15 GWP100: CF4 = 7,380; C2F6 = 12,400.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

FARADAY = 96485.33212  # C / mol e-
R_GAS = 8.314462618

# Molar masses (g/mol)
M_AL = 26.9815385
M_O = 15.9994
M_C = 12.011
M_AL2O3 = 2.0 * M_AL + 3.0 * M_O       # 101.961277
M_CO2 = M_C + 2.0 * M_O                # 44.0098
M_CO = M_C + M_O                       # 28.0104
M_O2 = 2.0 * M_O                       # 31.9988

# Exact stoichiometry per 1.000 t primary Al
AL2O3_T_PER_T_AL_MIN = M_AL2O3 / (2.0 * M_AL)    # 1.88946 t Al2O3 / t Al
AL2O3_T_PER_T_AL_IND = 1.92                      # industrial w/ handling loss
C_T_PER_T_AL_MIN = (1.5 * M_C) / (2.0 * M_AL)    # 0.33387 t C / t Al
CO2_T_PER_T_AL_MIN = (1.5 * M_CO2) / (2.0 * M_AL)  # 1.22332 t CO2 / t Al
O2_T_PER_T_AL_INERT = (1.5 * M_O2) / (2.0 * M_AL)  # 0.88946 t O2 / t Al
FARADAY_KAH_PER_T_AL = 3.0 * FARADAY * (1e6 / M_AL) / 3.6e6  # 2,980.00 kAh / t Al

# NIST/JANAF 298.15 K formation properties & entropies
THERMO_298 = {
    "Al2O3_a": {"dH": -1675.70, "dG": -1582.30, "S": 50.92},
    "Al_s":    {"dH": 0.0,      "dG": 0.0,      "S": 28.30},
    "C_gr":    {"dH": 0.0,      "dG": 0.0,      "S": 5.74},
    "O2_g":    {"dH": 0.0,      "dG": 0.0,      "S": 205.15},
    "CO2_g":   {"dH": -393.51,  "dG": -394.36,  "S": 213.78},
    "CO_g":    {"dH": -110.53,  "dG": -137.17,  "S": 197.66},
}
DH_FUS_AL = 10.71      # kJ/mol at T_m = 933.47 K
T_M_AL = 933.47        # K
T_BATH = 1233.15       # 960 C cryolite bath

# AR6 WGI Table 7.15 GWPs (100-yr)
GWP100_CF4 = 7380.0
GWP100_C2F6 = 12400.0
TCRE_C_PER_GT_CO2 = 0.00045

# Global 2025 IAI-anchored baseline (core smelting + Bayer refining boundary)
GLOBAL_AL_MT_YR = 72.8
GLOBAL_BAYER_CO2_T_PER_T_AL = 1.92 * 1.15  # 2.208 t CO2e/t Al (1.92 t Al2O3/t Al * 1.15 t/t Al2O3)
GLOBAL_AVG_GRID_EF = 0.58                  # t CO2/MWh (IAI ~55% coal + ~10% gas + ~35% hydro/other)
GLOBAL_BEST_PFC_CO2E = 0.06                # modern PFPB low-AE best practice (t CO2e/t Al)
GLOBAL_AVG_PFC_CO2E = (0.048 * GWP100_CF4 + 0.004 * GWP100_C2F6) / 1000.0  # 0.404 t CO2e/t Al
E_BAYER_PREM_USD_T_AL = 1.92 * 30.0        # $57.6/t Al ($30/t Al2O3 target e-Bayer premium!)


def crf(wacc: float, life_yr: float) -> float:
    return (wacc * (1.0 + wacc) ** life_yr) / ((1.0 + wacc) ** life_yr - 1.0)


def rxn_thermo_bath(reactants: dict[str, float], products: dict[str, float], t_k: float = T_BATH) -> dict:
    """Compute exact 298 K properties + liquid-Al entropy-shifted bath properties at T_BATH."""
    dH_298 = sum(v * THERMO_298[k]["dH"] for k, v in products.items()) - sum(v * THERMO_298[k]["dH"] for k, v in reactants.items())
    dG_298 = sum(v * THERMO_298[k]["dG"] for k, v in products.items()) - sum(v * THERMO_298[k]["dG"] for k, v in reactants.items())
    dS_298 = sum(v * THERMO_298[k]["S"] for k, v in products.items()) - sum(v * THERMO_298[k]["S"] for k, v in reactants.items())
    n_al = products.get("Al_s", 0.0)
    # Include enthalpy & entropy of fusion of liquid Al above 933.47 K (dCp ~ negligible <1.5%)
    dH_fus = n_al * DH_FUS_AL if t_k > T_M_AL else 0.0
    dS_fus = n_al * (DH_FUS_AL * 1000.0 / T_M_AL) if t_k > T_M_AL else 0.0
    dH_t = dH_298 + dH_fus
    dG_t = dG_298 - dS_298 * (t_k - 298.15) / 1000.0 - dS_fus * (t_k - T_M_AL) / 1000.0
    e_rev_298 = dG_298 * 1000.0 / (6.0 * FARADAY)
    e_tn_298 = dH_298 * 1000.0 / (6.0 * FARADAY)
    e_rev_t = dG_t * 1000.0 / (6.0 * FARADAY)
    e_tn_t = dH_t * 1000.0 / (6.0 * FARADAY)
    return {
        "dH_298_kJ": round(dH_298, 2),
        "dG_298_kJ": round(dG_298, 2),
        "dS_298_J_K": round(dS_298, 2),
        "dH_960C_kJ": round(dH_t, 2),
        "dG_960C_kJ": round(dG_t, 2),
        "e_rev_298_V": round(e_rev_298, 4),
        "e_tn_298_V": round(e_tn_298, 4),
        "e_rev_960C_V": round(e_rev_t, 4),
        "e_tn_960C_V": round(e_tn_t, 4),
    }


@dataclass(frozen=True)
class AlPathway:
    name: str
    v_cell: float
    ce: float
    aux_mwh_t: float        # rectifier loss (~3.5%), potroom fans, FTC, casting
    capex_usd_tpy: float    # greenfield smelter CAPEX ($/(t/yr))
    alumina_usd_t: float    # 1.92 t Al2O3 @ ~$360/t = $691/t (held identical!)
    anode_usd_t: float      # prebaked carbon anodes or amortized inert anode replacement
    labor_maint_usd_t: float
    direct_co2_t_t: float   # anode + baking CO2 (excl. PFC & electricity & Bayer)
    pfc_co2e_t_t: float     # CF4 + C2F6 AR6 GWP100
    grid_ef_t_mwh: float    # Scope 2 electricity EF
    bayer_co2_t_t: float    # upstream alumina refining (gas vs e-calcined Bayer)
    note: str

    @property
    def dc_mwh_t(self) -> float:
        return (FARADAY_KAH_PER_T_AL / self.ce) * self.v_cell / 1000.0

    @property
    def ac_mwh_t(self) -> float:
        return self.dc_mwh_t / 0.965 + self.aux_mwh_t


ALUMINA_USD_T = AL2O3_T_PER_T_AL_IND * 360.0  # $691.2/t Al (common baseline)

PATHWAYS: list[AlPathway] = [
    AlPathway(
        "HH_COAL_GLOBAL", 4.20, 0.940, 0.55, 4200.0, ALUMINA_USD_T, 240.0, 290.0,
        1.621, GLOBAL_AVG_PFC_CO2E, 0.85, GLOBAL_BAYER_CO2_T_PER_T_AL,
        "Coal-powered carbon-anode Hall-Heroult (global avg PFC & 0.85 tCO2/MWh coal grid)",
    ),
    AlPathway(
        "HH_GLOBAL_AVG", 4.18, 0.945, 0.52, 4200.0, ALUMINA_USD_T, 235.0, 290.0,
        1.621, GLOBAL_AVG_PFC_CO2E, GLOBAL_AVG_GRID_EF, GLOBAL_BAYER_CO2_T_PER_T_AL,
        "IAI-like global average smelter (0.58 tCO2/MWh mix, 0.404 tCO2e/t PFC, 2.21 t Bayer)",
    ),
    AlPathway(
        "HH_MODERN_ZERO_PWR", 4.00, 0.955, 0.45, 4500.0, ALUMINA_USD_T, 235.0, 290.0,
        1.580, GLOBAL_BEST_PFC_CO2E, 0.0, GLOBAL_BAYER_CO2_T_PER_T_AL,
        "Modern PFPB + zero-EF power (leaves 1.58 t anode/baking + 0.06 PFC + 2.21 Bayer!)",
    ),
    AlPathway(
        "INERT_CONV_CATHODE", 4.95, 0.945, 0.48, 4900.0, ALUMINA_USD_T, 165.0, 300.0,
        0.0, 0.0, 0.0, GLOBAL_BAYER_CO2_T_PER_T_AL,
        "Inert O2 anode on conventional 4.5 cm ACD (+0.95 V penalty -> 16.7 MWh AC/t!)",
    ),
    AlPathway(
        "INERT_TIB2_WETTED", 4.15, 0.955, 0.45, 5100.0, ALUMINA_USD_T + E_BAYER_PREM_USD_T_AL, 185.0, 305.0,
        0.0, 0.0, 0.0, 0.15,
        "Inert anode + wetted TiB2 (2.0 cm ACD) + e-Bayer (+$57.6/t Al); $185 anode target",
    ),
    AlPathway(
        "INERT_TIB2_2035_OPT", 3.85, 0.960, 0.42, 4600.0, ALUMINA_USD_T + E_BAYER_PREM_USD_T_AL, 145.0, 285.0,
        0.0, 0.0, 0.0, 0.08,
        "2035 target inert + TiB2 (1.6 cm ACD) + green e-Bayer (+$57.6/t Al); $145 anode target",
    ),
]


def eval_voltage_decomposition() -> list[dict]:
    """Exact ohmic/overpotential voltage budget comparing Carbon vs Inert vs Inert+TiB2."""
    c_e_rev = round(rxn_thermo_bath({"Al2O3_a": 1.0, "C_gr": 1.5}, {"Al_s": 2.0, "CO2_g": 1.5})["e_rev_960C_V"], 3)
    i_e_rev = round(rxn_thermo_bath({"Al2O3_a": 1.0}, {"Al_s": 2.0, "O2_g": 1.5})["e_rev_960C_V"], 3)
    # Based on Haupin/Welch Hall-Heroult voltage balance at j = 0.85 A/cm2 (kappa ~ 2.58 S/cm LiF-tuned bath)
    rows = [
        {
            "cell_design": "HH_MODERN_CARBON",
            "e_rev_960C_V": c_e_rev,
            "anode_overpot_V": 0.504,
            "cathode_overpot_V": 0.08,
            "bath_ohmic_V": 1.48,   # 4.5 cm ACD * 0.85 A/cm2 / 2.58 S/cm
            "bubble_res_V": 0.25,
            "ext_bus_anode_V": 0.50,
            "acd_cm": 4.5,
        },
        {
            "cell_design": "INERT_CONV_CATHODE",
            "e_rev_960C_V": i_e_rev,
            "anode_overpot_V": 0.425,
            "cathode_overpot_V": 0.08,
            "bath_ohmic_V": 1.48,   # still 4.5 cm ACD
            "bubble_res_V": 0.30,   # O2 bubbles finer than CO2
            "ext_bus_anode_V": 0.45,
            "acd_cm": 4.5,
        },
        {
            "cell_design": "INERT_TIB2_WETTED",
            "e_rev_960C_V": i_e_rev,
            "anode_overpot_V": 0.425,
            "cathode_overpot_V": 0.08,
            "bath_ohmic_V": 0.66,   # 2.0 cm ACD -> saves 0.82 V bath drop (net -0.80 V incl. ext bus)
            "bubble_res_V": 0.30,
            "ext_bus_anode_V": 0.47,
            "acd_cm": 2.0,
        },
        {
            "cell_design": "INERT_TIB2_2035_OPT",
            "e_rev_960C_V": i_e_rev,
            "anode_overpot_V": 0.325,
            "cathode_overpot_V": 0.07,
            "bath_ohmic_V": 0.52,   # 1.6 cm ACD, slightly higher conductivity bath
            "bubble_res_V": 0.25,
            "ext_bus_anode_V": 0.47,
            "acd_cm": 1.6,
        },
    ]
    for r in rows:
        v_tot = (
            r["e_rev_960C_V"] + r["anode_overpot_V"] + r["cathode_overpot_V"]
            + r["bath_ohmic_V"] + r["bubble_res_V"] + r["ext_bus_anode_V"]
        )
        r["v_cell_total_V"] = round(v_tot, 3)
        r["dc_kwh_kg_ce955"] = round((FARADAY_KAH_PER_T_AL / 0.955) * v_tot / 1000.0, 3)
    return rows


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Reaction thermodynamics
    rxns = {
        "carbon_anode_co2": rxn_thermo_bath({"Al2O3_a": 1.0, "C_gr": 1.5}, {"Al_s": 2.0, "CO2_g": 1.5}),
        "carbon_anode_co": rxn_thermo_bath({"Al2O3_a": 1.0, "C_gr": 3.0}, {"Al_s": 2.0, "CO_g": 3.0}),
        "inert_anode_o2": rxn_thermo_bath({"Al2O3_a": 1.0}, {"Al_s": 2.0, "O2_g": 1.5}),
    }
    trows = [{"reaction": k, **v} for k, v in rxns.items()]
    with (out_dir / "al_thermo.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(trows[0].keys()))
        w.writeheader()
        w.writerows(trows)

    # 2. Voltage decomposition
    vrows = eval_voltage_decomposition()
    with (out_dir / "al_voltage_budget.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(vrows[0].keys()))
        w.writeheader()
        w.writerows(vrows)

    # 3. Pathway TEA at $50/MWh firm power (9% WACC, 30 yr smelter life)
    crf_sm = crf(0.09, 30.0)
    elec_price = 50.0  # $/MWh firm reference
    prows = []
    for pw in PATHWAYS:
        cap_usd = pw.capex_usd_tpy * crf_sm
        elec_usd = pw.ac_mwh_t * elec_price
        tot_usd = cap_usd + elec_usd + pw.alumina_usd_t + pw.anode_usd_t + pw.labor_maint_usd_t
        scope2 = pw.ac_mwh_t * pw.grid_ef_t_mwh
        tot_co2e = pw.direct_co2_t_t + pw.pfc_co2e_t_t + scope2 + pw.bayer_co2_t_t
        prows.append({
            "pathway": pw.name,
            "v_cell_V": pw.v_cell,
            "ce": pw.ce,
            "dc_mwh_t": round(pw.dc_mwh_t, 3),
            "ac_mwh_t": round(pw.ac_mwh_t, 3),
            "capex_ann_usd_t": round(cap_usd, 2),
            "elec_usd_t": round(elec_usd, 2),
            "alumina_usd_t": round(pw.alumina_usd_t, 2),
            "anode_usd_t": round(pw.anode_usd_t, 2),
            "labor_maint_usd_t": round(pw.labor_maint_usd_t, 2),
            "total_usd_t_al": round(tot_usd, 2),
            "direct_co2_t_t": round(pw.direct_co2_t_t, 3),
            "pfc_co2e_t_t": round(pw.pfc_co2e_t_t, 3),
            "scope2_co2_t_t": round(scope2, 3),
            "bayer_co2_t_t": round(pw.bayer_co2_t_t, 3),
            "total_co2e_t_t": round(tot_co2e, 3),
            "note": pw.note,
        })
    with (out_dir / "al_pathways.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(prows[0].keys()))
        w.writeheader()
        w.writerows(prows)

    # 4. Global 2030-2060 ledger (31 yrs inclusive, constant 72.8 Mt/yr primary Al demand)
    #    Linear ramp 2030 -> 2050, flat 2050-2060.
    co2_avg = prows[1]["total_co2e_t_t"]
    co2_mod_zero = prows[2]["total_co2e_t_t"]
    co2_inert_eb = prows[4]["total_co2e_t_t"]
    co2_inert_opt = prows[5]["total_co2e_t_t"]

    def _cum(e2030: float, e2050: float) -> float:
        tot = 0.0
        for yr in range(2030, 2061):
            frac = min(1.0, max(0.0, (yr - 2030) / 20.0))
            tot += (e2030 + frac * (e2050 - e2030)) * GLOBAL_AL_MT_YR / 1000.0
        return tot

    bau_cum = _cum(co2_avg, co2_avg)
    scenarios = [
        ("BAU_GLOBAL_AVG", co2_avg, co2_avg),
        ("COAL_EXIT_ONLY_ZERO_PWR", co2_avg, co2_mod_zero),
        ("INERT_TIB2_ZERO_PWR_EBAYER", co2_avg, co2_inert_eb),
        ("INERT_TIB2_2035_OPT", co2_avg, co2_inert_opt),
    ]
    lrows = []
    for name, e30, e50 in scenarios:
        cum = _cum(e30, e50)
        av = bau_cum - cum
        lrows.append({
            "scenario": name,
            "em_2030_gt_yr": round(e30 * GLOBAL_AL_MT_YR / 1000.0, 4),
            "em_2050_2060_gt_yr": round(e50 * GLOBAL_AL_MT_YR / 1000.0, 4),
            "cum_2030_2060_gt_co2e": round(cum, 3),
            "avoided_vs_bau_gt_co2e": round(av, 3),
            "avoided_pct": round(100.0 * av / bau_cum, 2),
            "tcre_warming_avoided_c": round(av * TCRE_C_PER_GT_CO2, 5),
        })
    with (out_dir / "al_global_ledger.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lrows[0].keys()))
        w.writeheader()
        w.writerows(lrows)

    print("Saved al_thermo.csv, al_voltage_budget.csv, al_pathways.csv, al_global_ledger.csv")
    for r in prows:
        print(f"  {r['pathway']:20s} AC={r['ac_mwh_t']:5.2f} MWh/t  ${r['total_usd_t_al']:7.1f}/t  CO2e={r['total_co2e_t_t']:5.2f} t/t")
    print(f"  BAU 2030-2060 cum: {bau_cum:.2f} Gt CO2e | COAL_EXIT_ONLY avoids {lrows[1]['avoided_vs_bau_gt_co2e']:.2f} Gt | INERT_TIB2 avoids {lrows[2]['avoided_vs_bau_gt_co2e']:.2f} Gt")


if __name__ == "__main__":
    run_all()
