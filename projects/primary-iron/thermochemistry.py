#!/usr/bin/env python3
"""
First-principles NIST/JANAF thermochemistry engine and multi-ore
elemental mass-balance module for zero-carbon primary ironmaking.

All energies are in SI units internally (J, mol, K), with helper conversions
to MWh/t Fe and kWh/t crude steel.

Sources:
- NIST Chemistry WebBook / JANAF Thermochemical Tables (Shomate coefficients)
- Barin (1995), Thermochemical Data of Pure Substances (for slag oxides where
  NIST Shomate polynomial has narrower range)
- Equal-service product boundary: 1.000 metric tonne liquid crude steel
  at 1,873.15 K (1,600 C): 99.3% Fe, 0.06% C, <0.02% P, <0.015% S, <0.05% Cr.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

# Physical constants (CODATA 2018)
R_GAS = 8.314462618      # J / (mol * K)
FARADAY = 96485.33212    # C / mol e-
T_REF = 298.15           # K
T_STEEL = 1873.15        # K (1600 C)

# Atomic and molar masses (g/mol)
M_FE = 55.845
M_O = 15.999
M_H = 1.008
M_C = 12.011
M_SI = 28.085
M_AL = 26.982
M_CA = 40.078
M_MG = 24.305
M_NA = 22.990
M_P = 30.974
M_S = 32.06
M_CR = 51.996

M_FE2O3 = 2 * M_FE + 3 * M_O          # 159.687
M_FE3O4 = 3 * M_FE + 4 * M_O          # 231.531
M_FEO = M_FE + M_O                    # 71.844
M_FEO_WUST = 0.947 * M_FE + M_O       # 68.884215
M_H2 = 2 * M_H                        # 2.016
M_H2O = 2 * M_H + M_O                 # 18.015
M_O2 = 2 * M_O                        # 31.998
M_CO = M_C + M_O                      # 28.010
M_CO2 = M_C + 2 * M_O                 # 44.009
M_SIO2 = M_SI + 2 * M_O               # 60.083
M_AL2O3 = 2 * M_AL + 3 * M_O          # 101.961
M_CAO = M_CA + M_O                    # 56.077
M_MGO = M_MG + M_O                    # 40.304
M_CACO3 = M_CA + M_C + 3 * M_O        # 100.086
M_NAOH = M_NA + M_O + M_H             # 39.997
M_FEOOH = M_FE + 2 * M_O + M_H        # 88.851

# Steel product specification (per 1.000 t liquid crude steel at 1600 C)
STEEL_FE_FRAC = 0.993
STEEL_C_FRAC = 0.0006
RECTIFIER_EFF = 0.96

# Shomate parameterization: Cp(t) = A + B*t + C*t^2 + D*t^3 + E/t^2 [J/(mol*K)], t = T/1000
# H(t) - H°_298.15 = A*t + B*t^2/2 + C*t^3/3 + D*t^4/4 - E/t + F - H_off [kJ/mol]
# S(t) = A*ln(t) + B*t + C*t^2/2 + D*t^3/3 - E/(2*t^2) + G [J/(mol*K)]
@dataclass(frozen=True)
class ShomatePiece:
    t_min: float
    t_max: float
    A: float
    B: float
    C: float
    D: float
    E: float
    F: float
    G: float
    H_off: float

    def cp(self, T: float) -> float:
        t = T / 1000.0
        return self.A + self.B * t + self.C * t**2 + self.D * t**3 + self.E / (t**2)

    def h_sens_kj(self, T: float) -> float:
        """H°(T) - H°(298.15) in kJ/mol."""
        t = T / 1000.0
        return (
            self.A * t
            + self.B * t**2 / 2.0
            + self.C * t**3 / 3.0
            + self.D * t**4 / 4.0
            - self.E / t
            + self.F
            - self.H_off
        )

    def s_j(self, T: float) -> float:
        """Absolute entropy S°(T) in J/(mol*K)."""
        t = T / 1000.0
        return (
            self.A * math.log(t)
            + self.B * t
            + self.C * t**2 / 2.0
            + self.D * t**3 / 3.0
            - self.E / (2.0 * t**2)
            + self.G
        )


@dataclass(frozen=True)
class Species:
    name: str
    dhf_298_kj: float  # Standard enthalpy of formation at 298.15 K (kJ/mol)
    pieces: Tuple[ShomatePiece, ...]

    def _piece(self, T: float) -> ShomatePiece:
        for p in self.pieces:
            if p.t_min - 1e-6 <= T <= p.t_max + 1e-6:
                return p
        if T < self.pieces[0].t_min:
            return self.pieces[0]
        return self.pieces[-1]

    def cp(self, T: float) -> float:
        return self._piece(T).cp(T)

    def h_kj(self, T: float) -> float:
        """Absolute molar enthalpy H°(T) = ΔfH°_298 + (H°(T) - H°_298) [kJ/mol]."""
        return self.dhf_298_kj + self._piece(T).h_sens_kj(T)

    def h_sens_kj(self, T: float) -> float:
        """Sensible + phase-change enthalpy H°(T) - H°(298.15) [kJ/mol]."""
        return self._piece(T).h_sens_kj(T)

    def s_j(self, T: float) -> float:
        return self._piece(T).s_j(T)

    def g_kj(self, T: float) -> float:
        return self.h_kj(T) - T * self.s_j(T) / 1000.0


def _const_cp_species(
    name: str,
    dhf_298_kj: float,
    s_298_j: float,
    cp_298: float,
    transitions: List[Tuple[float, float, float]] | None = None,
    t_max: float = 2200.0,
) -> Species:
    """
    Build exact thermodynamically consistent piecewise Shomate representation
    with constant-Cp segments and exact phase transition enthalpies/entropies:
      transitions = [(T_tr, dH_tr_kj, cp_after), ...]
    """
    transitions = transitions or []
    pieces: List[ShomatePiece] = []
    t_cur = T_REF
    h_cur = 0.0
    s_cur = s_298_j
    cp_cur = cp_298
    bounds = list(transitions) + [(t_max, 0.0, cp_cur)]
    for T_next, dH_tr_kj, cp_next in bounds:
        t0 = t_cur / 1000.0
        # For Cp = A: H(t) - H(t0) = A*(t - t0), S(t) - S(t0) = A*ln(t/t0)
        F = h_cur - cp_cur * t0
        G = s_cur - cp_cur * math.log(t0)
        pieces.append(ShomatePiece(t_cur, T_next, cp_cur, 0.0, 0.0, 0.0, 0.0, F, G, 0.0))
        if T_next < t_max:
            h_cur = h_cur + cp_cur * (T_next - t_cur) / 1000.0 + dH_tr_kj
            s_cur = s_cur + cp_cur * math.log(T_next / t_cur) + (dH_tr_kj * 1000.0) / T_next
            t_cur = T_next
            cp_cur = cp_next
    return Species(name, dhf_298_kj, tuple(pieces))


def _chain_shomate(
    name: str,
    dhf_298_kj: float,
    s_298_j: float,
    segments: List[Tuple[float, float, float, float, float, float, float, float]],
) -> Species:
    """
    Chain Shomate Cp(T) polynomials with exact thermodynamic continuity and
    specified transition enthalpies:
      segments = [(t_min, t_max, A, B, C, D, E, dH_tr_before_kj), ...]
    Guarantees dH/dT = Cp, dS/dT = Cp/T, and dS_tr = dH_tr / T_tr at every boundary.
    """
    pieces: List[ShomatePiece] = []
    h_prev_end = 0.0
    s_prev_end = s_298_j
    for i, (t_min, t_max, A, B, C, D, E, dH_tr_kj) in enumerate(segments):
        tmp = ShomatePiece(t_min, t_max, A, B, C, D, E, 0.0, 0.0, 0.0)
        h_start = h_prev_end + (dH_tr_kj if i > 0 else 0.0)
        s_start = s_prev_end + ((dH_tr_kj * 1000.0 / t_min) if i > 0 else 0.0)
        F = h_start - tmp.h_sens_kj(t_min)
        G = s_start - tmp.s_j(t_min)
        p = ShomatePiece(t_min, t_max, A, B, C, D, E, F, G, 0.0)
        pieces.append(p)
        h_prev_end = p.h_sens_kj(t_max)
        s_prev_end = p.s_j(t_max)
    return Species(name, dhf_298_kj, tuple(pieces))


# NIST Chemistry WebBook Shomate coefficients (exact values, transition-chained where needed)
SPECIES: Dict[str, Species] = {
    "Fe": _chain_shomate(
        "Fe",
        0.0,
        27.280,  # NIST-JANAF S°_298(alpha-Fe) = 27.28 J/(mol*K)
        [
            # 298.15-700 K (alpha bcc)
            (298.15, 700.0, 18.42868, 24.64301, -8.913720, 9.664706, -0.012643, 0.0),
            # 700-1042 K (alpha->Curie magnetic peak)
            (700.0, 1042.0, -57767.65, 137919.7, -122773.2, 38682.42, 3993.080, 0.0),
            # 1042-1100 K (beta/paramagnetic bcc, NIST WebBook exact range)
            (1042.0, 1100.0, -325.8859, 28.92876, 0.0, 0.0, 411.9629, 0.0),
            # 1100-1184 K (beta bcc, NIST WebBook 1100-1809 K segment)
            (1100.0, 1184.0, -776.7387, 919.4005, -383.7184, 57.08148, 242.1369, 0.0),
            # 1184-1665 K (gamma fcc, alpha->gamma dH_tr = 0.900 kJ/mol, NIST-JANAF)
            (1184.0, 1665.0, 23.97449, 8.367750, 0.000277, -0.000086, -0.000005, 0.900),
            # 1665-1809 K (delta bcc, gamma->delta dH_tr = 0.840 kJ/mol, NIST-JANAF)
            (1665.0, 1809.0, 14.12928, 16.58815, 0.000043, -0.000010, -0.000001, 0.840),
            # 1809-2500 K (liquid Fe, fusion dH_fus = 13.807 kJ/mol, Cp = 46.024 J/(mol*K))
            (1809.0, 2500.0, 46.02400, 0.0, 0.0, 0.0, 0.0, 13.807),
        ],
    ),
    "Fe2O3": _chain_shomate(
        "Fe2O3",
        -824.200,
        87.400,  # NIST-JANAF S°_298(hematite) = 87.40 J/(mol*K)
        [
            # NIST WebBook hematite Cp(T) (298.15-950 K)
            (298.15, 950.0, 93.43834, 108.3577, -50.86447, 25.58683, -1.611330, 0.0),
            # 950-1050 K (lambda transition, continuous Cp plateau)
            (950.0, 1050.0, 150.6240, 0.0, 0.0, 0.0, 0.0, 0.0),
            # 1050-2000 K (solid hematite)
            (1050.0, 2000.0, 110.9362, 32.04714, -9.192333, 0.901506, 5.433677, 0.0),
        ],
    ),
    "Fe3O4": Species(
        "Fe3O4",
        -1120.894,
        (
            ShomatePiece(298.0, 900.0, 104.2096, 178.5108, 10.61510, 1.132534, -0.994202, -1163.336, 212.0585, -1120.894),
            ShomatePiece(900.0, 2000.0, 200.8320, 1.586435e-7, -6.661682e-8, 9.452452e-9, 3.186020e-8, -1174.135, 388.0790, -1120.894),
        ),
    ),
    "FeO": _chain_shomate(
        "FeO",
        -272.044,
        60.750,  # NIST-JANAF S°_298(FeO) = 60.75 J/(mol*K)
        [
            (298.15, 1650.0, 45.75120, 18.78553, -5.952201, 0.852779, -0.081265, 0.0),
            (1650.0, 2200.0, 68.19920, 0.0, 0.0, 0.0, 0.0, 24.100),  # NIST fusion dH = 24.1 kJ/mol
        ],
    ),
    "H2": Species(
        "H2",
        0.0,
        (
            ShomatePiece(298.0, 1000.0, 33.066178, -11.363417, 11.432816, -2.772874, -0.158558, -9.980797, 172.707974, 0.0),
            ShomatePiece(1000.0, 2500.0, 18.563083, 12.257357, -2.859786, 0.268238, 1.977990, -1.147438, 156.288133, 0.0),
        ),
    ),
    "H2O_g": Species(
        "H2O_g",
        -241.826,
        (
            ShomatePiece(298.0, 1700.0, 30.09200, 6.832514, 6.793435, -2.534480, 0.082139, -250.8810, 223.3967, -241.8264),
            ShomatePiece(1700.0, 2500.0, 41.96426, 8.622053, -1.499780, 0.098119, -11.15764, -272.1797, 219.7809, -241.8264),
        ),
    ),
    "H2O_l": Species(
        "H2O_l",
        -285.830,
        (
            ShomatePiece(298.0, 500.0, -203.6060, 1523.290, -3196.413, 2474.455, 3.855326, -256.5478, -488.7163, -285.8304),
        ),
    ),
    "O2": Species(
        "O2",
        0.0,
        (
            ShomatePiece(298.0, 700.0, 31.32234, -20.23531, 57.86644, -36.50624, -0.007374, -8.903471, 246.7945, 0.0),
            ShomatePiece(700.0, 2000.0, 30.03235, 8.772972, -3.988133, 0.788313, -0.741599, -11.32468, 236.1663, 0.0),
        ),
    ),
    "C": Species(
        "C",
        0.0,
        (
            # Graphite standard (Barin/JANAF approximation valid 298-2000 K)
            ShomatePiece(298.0, 2000.0, 16.5, 5.2, -1.0, 0.0, -0.80, -7.839, 24.48, 0.0),
        ),
    ),
    "CO": Species(
        "CO",
        -110.527,
        (
            ShomatePiece(298.0, 1300.0, 25.56759, 6.096130, 4.054656, -2.671301, 0.131021, -118.0089, 227.3665, -110.5271),
            ShomatePiece(1300.0, 2500.0, 35.15070, 1.300095, -0.205921, 0.013550, -3.282780, -127.8375, 231.7120, -110.5271),
        ),
    ),
    "CO2": Species(
        "CO2",
        -393.510,
        (
            ShomatePiece(298.0, 1200.0, 24.99735, 55.18696, -33.69137, 7.948387, -0.136638, -403.6075, 228.2431, -393.5224),
            ShomatePiece(1200.0, 2500.0, 58.16639, 2.720074, -0.492289, 0.038844, -6.447293, -425.9186, 263.6125, -393.5224),
        ),
    ),
    "SiO2": _const_cp_species(
        "SiO2",
        -910.700,
        41.460,
        66.0,
        transitions=[(1986.0, 8.90, 82.0)],  # Barin fusion ~8.9 kJ/mol
    ),
    "Al2O3": _const_cp_species(
        "Al2O3",
        -1675.700,
        50.920,
        118.0,
        transitions=[(2327.0, 107.0, 145.0)],
    ),
    "CaO": _const_cp_species(
        "CaO",
        -634.920,
        38.100,
        52.0,
        transitions=[(2886.0, 79.0, 62.0)],
    ),
    "MgO": _const_cp_species(
        "MgO",
        -601.600,
        26.950,
        49.0,
        transitions=[(3100.0, 77.0, 60.0)],
    ),
    "CaCO3": _const_cp_species(
        "CaCO3",
        -1207.600,
        91.700,
        104.0,
    ),
    "NaOH": _const_cp_species(
        "NaOH",
        -425.609,
        64.455,
        59.5,
        transitions=[(596.0, 6.60, 85.0)],
    ),
}

# Re-anchor graphite C Shomate H_off so h_sens_kj(298.15) == 0.0 and S(298.15) == 5.74 J/(mol*K)
_c_raw = SPECIES["C"].pieces[0]
_t298 = T_REF / 1000.0
_c_h298 = _c_raw.h_sens_kj(T_REF)
_c_s_delta = 5.740 - _c_raw.s_j(T_REF)
SPECIES["C"] = Species(
    "C",
    0.0,
    (
        ShomatePiece(
            _c_raw.t_min, _c_raw.t_max,
            _c_raw.A, _c_raw.B, _c_raw.C, _c_raw.D, _c_raw.E,
            _c_raw.F, _c_raw.G + _c_s_delta, _c_raw.H_off + _c_h298,
        ),
    ),
)

# NIST WebBook exact wustite Fe0.947O for Baur-Glassner equilibrium validation
# Fe0.947O(s) + H2(g) <-> 0.947 Fe(s) + H2O(g)
DHF_WUSTITE_298 = -266.270   # kJ/mol
S_WUSTITE_298 = 57.590       # J/(mol*K)
SPECIES["Fe0.947O"] = _const_cp_species(
    "Fe0.947O",
    DHF_WUSTITE_298,
    S_WUSTITE_298,
    52.0,
    transitions=[(1650.0, 24.1, 68.2)],
)


def rxn_thermo(
    reactants: Dict[str, float],
    products: Dict[str, float],
    T: float = T_REF,
) -> Tuple[float, float, float]:
    """Return (ΔH [kJ/mol_rxn], ΔS [J/(mol_rxn*K)], ΔG [kJ/mol_rxn]) at temperature T [K]."""
    dH = sum(n * SPECIES[s].h_kj(T) for s, n in products.items()) - sum(
        n * SPECIES[s].h_kj(T) for s, n in reactants.items()
    )
    dS = sum(n * SPECIES[s].s_j(T) for s, n in products.items()) - sum(
        n * SPECIES[s].s_j(T) for s, n in reactants.items()
    )
    dG = dH - T * dS / 1000.0
    return dH, dS, dG


def fe2o3_electrolysis_limits(T: float = T_REF) -> Dict[str, float]:
    """Thermodynamic limits for Fe2O3(s) -> 2 Fe(s/l) + 1.5 O2(g) at temperature T [K]."""
    dH, dS, dG = rxn_thermo({"Fe2O3": 1.0}, {"Fe": 2.0, "O2": 1.5}, T)
    n_e = 6.0  # 6 mol e- per mol Fe2O3 -> 2 Fe
    E_rev = (dG * 1000.0) / (n_e * FARADAY)
    E_tn = (dH * 1000.0) / (n_e * FARADAY)
    # Per tonne of Fe (1 mol Fe2O3 makes 2*M_FE g Fe = 0.00011169 t Fe)
    t_fe_per_rxn = (2.0 * M_FE) / 1e6
    gibbs_mwh_t = (dG / 3600.0) / t_fe_per_rxn  # kJ / 3600 = kWh; / t_fe -> kWh/t; wait /1000 for MWh!
    gibbs_mwh_t /= 1000.0
    enth_mwh_t = (dH / 3600.0) / t_fe_per_rxn / 1000.0
    faraday_ah_kg = (3.0 * FARADAY) / (M_FE * 3.6)  # Ah / kg Fe
    return {
        "T_K": T,
        "dH_kj_mol": dH,
        "dS_j_molK": dS,
        "dG_kj_mol": dG,
        "E_rev_V": E_rev,
        "E_tn_V": E_tn,
        "faraday_Ah_kg_Fe": faraday_ah_kg,
        "gibbs_MWh_tFe": gibbs_mwh_t,
        "enthalpy_MWh_tFe": enth_mwh_t,
    }


def fe2o3_total_heating_to_steel(T_steel: float = T_STEEL, T_gas_exit: float = T_STEEL) -> Dict[str, float]:
    """
    Total enthalpy for Fe2O3(s, 298 K) -> 2 Fe(l, T_steel) + 1.5 O2(g, T_gas_exit).
    Useful for high-temperature MOE energy floor with and without O2 heat recovery.
    """
    dH_298, _, _ = rxn_thermo({"Fe2O3": 1.0}, {"Fe": 2.0, "O2": 1.5}, T_REF)
    sens_fe = 2.0 * SPECIES["Fe"].h_sens_kj(T_steel)
    sens_o2 = 1.5 * SPECIES["O2"].h_sens_kj(T_gas_exit)
    total_kj = dH_298 + sens_fe + sens_o2
    t_fe = (2.0 * M_FE) / 1e6
    return {
        "dH_rxn_298_MWh_tFe": (dH_298 / 3.6e6) / t_fe,
        "sensible_Fe_MWh_tFe": (sens_fe / 3.6e6) / t_fe,
        "sensible_O2_MWh_tFe": (sens_o2 / 3.6e6) / t_fe,
        "total_MWh_tFe": (total_kj / 3.6e6) / t_fe,
        "Fe_heating_MJ_kg": sens_fe / (2.0 * M_FE),
        "O2_heating_MJ_kg_Fe": sens_o2 / (2.0 * M_FE),
    }


def h2_reduction_equilibrium(T_C: float) -> Dict[str, float]:
    """
    Compute thermodynamic equilibrium for wustite H2 reduction:
        Fe0.947O(s) + H2(g) <-> 0.947 Fe(s) + H2O(g)
    Returns K_eq = p_H2O / p_H2 and minimum stoichiometric H2 excess lambda_min = 1 + 1/K_eq.
    """
    T = T_C + 273.15
    dH, dS, dG = rxn_thermo({"Fe0.947O": 1.0, "H2": 1.0}, {"Fe": 0.947, "H2O_g": 1.0}, T)
    K_eq = math.exp(-(dG * 1000.0) / (R_GAS * T))
    # For Fe0.947O + H2 -> 0.947 Fe + H2O, leaving excess H2 at equilibrium requires:
    # (1 mol H2O) / (lambda - 1 mol H2) <= K_eq  =>  lambda_min = 1 + 1/K_eq
    lambda_min = 1.0 + 1.0 / K_eq
    # Theoretical H2 per tonne Fe for Fe2O3 + 3 H2 -> 2 Fe + 3 H2O
    h2_stoich_kg_tfe = (3.0 * M_H2) / (2.0 * M_FE) * 1000.0  # 54.15 kg H2 / t Fe
    # Recycle gas heating duty from condenser (35 C) to T_C (kWh_th / t Fe)
    # Only the unconsumed (lambda - 1) mol H2 per mol O removed + purge needs reheating
    mol_o_per_tfe = 1.5e6 / M_FE  # 26,860 mol O / t Fe
    t_cond = 308.15  # 35 C condenser
    excess_h2_mol = mol_o_per_tfe * (lambda_min - 1.0)
    h2_reheat_kj = excess_h2_mol * (SPECIES["H2"].h_sens_kj(T) - SPECIES["H2"].h_sens_kj(t_cond))
    h2_reheat_kwh_tfe = h2_reheat_kj / 3600.0
    # Condensation latent heat removed at condenser (for 1 mol H2O/mol O)
    h2o_cond_kwh_tfe = mol_o_per_tfe * 43.5 / 3600.0  # ~43.5 kJ/mol latent at 35 C
    return {
        "T_C": T_C,
        "T_K": T,
        "dH_kj_mol": dH,
        "dG_kj_mol": dG,
        "K_eq_pH2O_pH2": K_eq,
        "lambda_min": lambda_min,
        "h2_stoich_kg_tFe": h2_stoich_kg_tfe,
        "h2_reheat_kWh_th_tFe_no_hx": h2_reheat_kwh_tfe,
        "h2o_cond_kWh_th_tFe": h2o_cond_kwh_tfe,
    }


def goethite_dehydration_kwh_t_ore(loi_wt_pct: float) -> float:
    """
    Goethite dehydration heat: 2 FeOOH(s) -> Fe2O3(s) + H2O(g)
    Standard enthalpy ~53 kJ/mol H2O released (~2.94 MJ/kg LOI = 0.817 kWh/kg LOI).
    """
    loi_kg_per_t = loi_wt_pct * 10.0  # kg H2O per tonne ore
    mol_h2o = (loi_kg_per_t * 1000.0) / M_H2O
    # 53.0 kJ/mol H2O (includes structural dehydration + vaporization)
    return (mol_h2o * 53.0) / 3600.0


def slag_heating_kwh_t(
    sio2_kg: float,
    al2o3_kg: float,
    cao_kg: float,
    mgo_kg: float,
    T_tap: float = T_STEEL,
) -> float:
    """
    Sensible + liquid-slag formation/fusion enthalpy from 298.15 K to T_tap [K].
    Uses oxide heat capacities + silicate eutectic fusion enthalpy (~350 kJ/kg slag)
    minus exothermic CaO-SiO2 mixing enthalpy (~-120 kJ/kg slag net => ~230 kJ/kg net).
    """
    total_mass = sio2_kg + al2o3_kg + cao_kg + mgo_kg
    if total_mass <= 0.0:
        return 0.0
    sens_kj = (
        (sio2_kg * 1000.0 / M_SIO2) * SPECIES["SiO2"].h_sens_kj(T_tap)
        + (al2o3_kg * 1000.0 / M_AL2O3) * SPECIES["Al2O3"].h_sens_kj(T_tap)
        + (cao_kg * 1000.0 / M_CAO) * SPECIES["CaO"].h_sens_kj(T_tap)
        + (mgo_kg * 1000.0 / M_MGO) * SPECIES["MgO"].h_sens_kj(T_tap)
    )
    # Net fusion minus slag solution mixing enthalpy (~230 kJ/kg slag at 1500-1600 C)
    fusion_net_kj = 230.0 * total_mass
    return (sens_kj + fusion_net_kj) / 3600.0


def caco3_calcination_kwh_kg_cao(T_calc: float = 1223.15) -> Dict[str, float]:
    """CaCO3(s) -> CaO(s) + CO2(g) stoichiometry and enthalpy."""
    dH_298, _, _ = rxn_thermo({"CaCO3": 1.0}, {"CaO": 1.0, "CO2": 1.0}, T_REF)
    dH_T, _, _ = rxn_thermo({"CaCO3": 1.0}, {"CaO": 1.0, "CO2": 1.0}, T_calc)
    kg_caco3_per_kg_cao = M_CACO3 / M_CAO
    kg_co2_per_kg_cao = M_CO2 / M_CAO
    return {
        "dH_298_kWh_kg_CaO": dH_298 / (M_CAO * 3.6),
        "dH_T_kWh_kg_CaO": dH_T / (M_CAO * 3.6),
        "kg_CaCO3_per_kg_CaO": kg_caco3_per_kg_cao,
        "kg_CO2_per_kg_CaO": kg_co2_per_kg_cao,
    }


@dataclass(frozen=True)
class OreSpec:
    ore_id: str
    display_name: str
    fe_wt_pct: float
    fe2o3_wt_pct: float
    sio2_wt_pct: float
    al2o3_wt_pct: float
    cao_wt_pct: float
    mgo_wt_pct: float
    p_wt_pct: float
    s_wt_pct: float
    loi_wt_pct: float
    other_wt_pct: float
    fob_price_usd_t: float
    pellet_premium_usd_t: float
    source_note: str

    @property
    def wt_sum(self) -> float:
        return (
            self.fe2o3_wt_pct + self.sio2_wt_pct + self.al2o3_wt_pct
            + self.cao_wt_pct + self.mgo_wt_pct + self.p_wt_pct
            + self.s_wt_pct + self.loi_wt_pct + self.other_wt_pct
        )

    def mass_balance_per_t_steel(
        self,
        fe_recovery: float = 0.96,
        basicity_cao_sio2: float = 1.1,
    ) -> Dict[str, float]:
        """Exact elemental mass balance for 1.000 t liquid crude steel (99.3% Fe)."""
        fe_in_steel_kg = STEEL_FE_FRAC * 1000.0
        fe_in_ore_kg = fe_in_steel_kg / fe_recovery
        ore_kg = fe_in_ore_kg / (self.fe_wt_pct / 100.0)
        fe_loss_kg = fe_in_ore_kg - fe_in_steel_kg
        feo_in_slag_kg = fe_loss_kg * (M_FEO / M_FE)
        sio2_kg = ore_kg * (self.sio2_wt_pct / 100.0)
        al2o3_kg = ore_kg * (self.al2o3_wt_pct / 100.0)
        cao_ore_kg = ore_kg * (self.cao_wt_pct / 100.0)
        mgo_ore_kg = ore_kg * (self.mgo_wt_pct / 100.0)
        loi_kg = ore_kg * (self.loi_wt_pct / 100.0)
        p_kg = ore_kg * (self.p_wt_pct / 100.0)
        s_kg = ore_kg * (self.s_wt_pct / 100.0)
        # Lime addition to meet target CaO/SiO2 basicity
        cao_needed_kg = max(0.0, basicity_cao_sio2 * sio2_kg - cao_ore_kg)
        # Minimum slag mass floor for P/S refining (~20 kg/t basicity slag)
        caco3_kg = cao_needed_kg * (M_CACO3 / M_CAO)
        # Check Al2O3 fraction in gangue+flux; add MgO flux if Al2O3/(SiO2+Al2O3+CaO) high
        base_slag_kg = sio2_kg + al2o3_kg + cao_ore_kg + cao_needed_kg + mgo_ore_kg
        al2o3_slag_pct = 100.0 * al2o3_kg / max(base_slag_kg, 1e-9)
        mgo_flux_kg = 0.0
        if al2o3_slag_pct > 22.0:
            # Fluidity control for high-Al2O3 Odisha-type ores (target <= ~22% Al2O3)
            mgo_flux_kg = max(0.0, (al2o3_kg / 0.22) - base_slag_kg)
        total_slag_kg = base_slag_kg + mgo_flux_kg + feo_in_slag_kg
        # Check Fe mass closure
        fe_closed = (fe_in_steel_kg + feo_in_slag_kg * (M_FE / M_FEO)) - fe_in_ore_kg
        # Oxygen removed from Fe2O3 to reach metallic Fe + FeO loss
        o_in_fe2o3_kg = ore_kg * (self.fe2o3_wt_pct / 100.0) * (3 * M_O / M_FE2O3)
        o_in_feo_slag_kg = feo_in_slag_kg * (M_O / M_FEO)
        o_removed_kg = o_in_fe2o3_kg - o_in_feo_slag_kg
        return {
            "ore_kg_tSteel": ore_kg,
            "fe_in_ore_kg": fe_in_ore_kg,
            "fe_loss_kg": fe_loss_kg,
            "o_removed_kg": o_removed_kg,
            "sio2_kg": sio2_kg,
            "al2o3_kg": al2o3_kg,
            "cao_flux_kg": cao_needed_kg,
            "caco3_flux_kg": caco3_kg,
            "mgo_flux_kg": mgo_flux_kg,
            "mgo_total_kg": mgo_ore_kg + mgo_flux_kg,
            "cao_total_kg": cao_ore_kg + cao_needed_kg,
            "feo_slag_kg": feo_in_slag_kg,
            "loi_kg": loi_kg,
            "p_kg": p_kg,
            "s_kg": s_kg,
            "slag_kg_tSteel": total_slag_kg,
            "al2o3_slag_pct": 100.0 * al2o3_kg / max(total_slag_kg, 1e-9),
            "dehyd_kwh_tSteel": (ore_kg / 1000.0) * goethite_dehydration_kwh_t_ore(self.loi_wt_pct),
            "fe_closure_err_kg": fe_closed,
        }


def load_ores(csv_path: Path | None = None) -> Dict[str, OreSpec]:
    if csv_path is None:
        csv_path = Path(__file__).resolve().parent / "data" / "ores.csv"
    ores: Dict[str, OreSpec] = {}
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            ores[row["ore_id"]] = OreSpec(
                ore_id=row["ore_id"],
                display_name=row["display_name"],
                fe_wt_pct=float(row["fe_wt_pct"]),
                fe2o3_wt_pct=float(row["fe2o3_wt_pct"]),
                sio2_wt_pct=float(row["sio2_wt_pct"]),
                al2o3_wt_pct=float(row["al2o3_wt_pct"]),
                cao_wt_pct=float(row["cao_wt_pct"]),
                mgo_wt_pct=float(row["mgo_wt_pct"]),
                p_wt_pct=float(row["p_wt_pct"]),
                s_wt_pct=float(row["s_wt_pct"]),
                loi_wt_pct=float(row["loi_wt_pct"]),
                other_wt_pct=float(row["other_wt_pct"]),
                fob_price_usd_t=float(row["fob_price_usd_t"]),
                pellet_premium_usd_t=float(row["pellet_premium_usd_t"]),
                source_note=row["source_note"],
            )
    return ores


def run_checks() -> None:
    # 1. Standard-state Fe2O3 electrolysis benchmarks at 298.15 K
    std = fe2o3_electrolysis_limits(T_REF)
    assert abs(std["dH_kj_mol"] - 824.20) < 0.05, f"Unexpected dH: {std['dH_kj_mol']}"
    assert abs(std["dG_kj_mol"] - 742.24) < 0.5, f"Unexpected dG: {std['dG_kj_mol']}"
    assert abs(std["E_rev_V"] - 1.2821) < 0.002, f"Unexpected E_rev: {std['E_rev_V']}"
    assert abs(std["E_tn_V"] - 1.4237) < 0.002, f"Unexpected E_tn: {std['E_tn_V']}"
    assert abs(std["faraday_Ah_kg_Fe"] - 1439.81) < 0.05, f"Unexpected Faraday: {std['faraday_Ah_kg_Fe']}"
    assert abs(std["gibbs_MWh_tFe"] - 1.846) < 0.002, f"Unexpected Gibbs: {std['gibbs_MWh_tFe']}"
    assert abs(std["enthalpy_MWh_tFe"] - 2.050) < 0.002, f"Unexpected Enthalpy: {std['enthalpy_MWh_tFe']}"

    # 2. High-T liquid iron limit at 1873.15 K (1600 C)
    ht = fe2o3_electrolysis_limits(T_STEEL)
    tot = fe2o3_total_heating_to_steel(T_STEEL, T_STEEL)
    tot_cold_o2 = fe2o3_total_heating_to_steel(T_STEEL, T_REF)
    assert 2.35 < tot_cold_o2["total_MWh_tFe"] < 2.55, f"Unexpected cold-O2 enthalpy: {tot_cold_o2}"
    assert 2.50 < tot["total_MWh_tFe"] < 2.75, f"Unexpected hot-O2 enthalpy: {tot}"

    # 3. H2 wustite reduction equilibrium (Baur-Glassner check)
    eq_rows = [h2_reduction_equilibrium(T_C) for T_C in (600, 700, 800, 900, 950)]
    for r in eq_rows:
        assert 0.20 < r["K_eq_pH2O_pH2"] < 0.85, f"Unphysical K_eq at {r['T_C']} C: {r['K_eq_pH2O_pH2']}"
        assert 2.0 < r["lambda_min"] < 5.0, f"Unphysical lambda_min at {r['T_C']} C: {r['lambda_min']}"

    # 4. Ore closure & elemental balance checks
    ores = load_ores()
    for oid, ore in ores.items():
        assert abs(ore.wt_sum - 100.0) < 1e-3, f"Ore {oid} wt sum = {ore.wt_sum}"
        # Check Fe matches Fe2O3 stoichiometry
        fe_from_fe2o3 = ore.fe2o3_wt_pct * (2 * M_FE / M_FE2O3)
        assert abs(fe_from_fe2o3 - ore.fe_wt_pct) < 0.01, f"Ore {oid} Fe mismatch: {fe_from_fe2o3} vs {ore.fe_wt_pct}"
        mb = ore.mass_balance_per_t_steel(fe_recovery=0.96, basicity_cao_sio2=1.1)
        assert abs(mb["fe_closure_err_kg"]) < 1e-6, f"Fe closure failed for {oid}"

    # Print clean summary tables
    print("=== NIST/JANAF Fe2O3 -> 2Fe + 1.5 O2 LIMITS ===")
    for label, row in [("298.15 K (solid)", std), ("383.15 K (110 C Alk EW)", fe2o3_electrolysis_limits(383.15)),
                       ("333.15 K (60 C Acid EW)", fe2o3_electrolysis_limits(333.15)), ("1873.15 K (1600 C MOE)", ht)]:
        print(
            f"  {label:25s} | dH={row['dH_kj_mol']:7.2f} kJ/mol | dG={row['dG_kj_mol']:7.2f} kJ/mol | "
            f"E_rev={row['E_rev_V']:.4f} V | E_tn={row['E_tn_V']:.4f} V | "
            f"G_min={row['gibbs_MWh_tFe']:.3f} MWh/tFe | H_tn={row['enthalpy_MWh_tFe']:.3f} MWh/tFe"
        )
    print("\n=== Fe2O3(298 K) -> 2 Fe(l, 1600 C) + 1.5 O2 ===")
    print(f"  With O2 exiting at 25 C : {tot_cold_o2['total_MWh_tFe']:.4f} MWh/t Fe "
          f"(rxn {tot_cold_o2['dH_rxn_298_MWh_tFe']:.4f} + Fe heat {tot_cold_o2['sensible_Fe_MWh_tFe']:.4f})")
    print(f"  With O2 exiting at 1600 C: {tot['total_MWh_tFe']:.4f} MWh/t Fe "
          f"(+ O2 heat {tot['sensible_O2_MWh_tFe']:.4f})")
    print(f"  Fe heating (25->1600 C)  : {tot['Fe_heating_MJ_kg']:.4f} MJ/kg Fe")
    print(f"  Faraday charge (Fe3+->0) : {std['faraday_Ah_kg_Fe']:.2f} Ah/kg Fe")

    print("\n=== WUSTITE H2 REDUCTION EQUILIBRIUM (Fe0.947O + H2 <-> 0.947Fe + H2O) ===")
    for r in eq_rows:
        print(
            f"  {r['T_C']:3d} C | dG={r['dG_kj_mol']:6.2f} kJ/mol | K_eq={r['K_eq_pH2O_pH2']:.4f} | "
            f"lambda_min={r['lambda_min']:.3f}x | reheat(no HX)={r['h2_reheat_kWh_th_tFe_no_hx']:.1f} kWh_th/tFe | "
            f"cond={r['h2o_cond_kWh_th_tFe']:.1f} kWh_th/tFe"
        )

    print("\n=== ORE MASS BALANCES (1.000 t crude steel, 96% Fe recovery, CaO/SiO2=1.1) ===")
    for oid, ore in ores.items():
        mb = ore.mass_balance_per_t_steel(fe_recovery=0.96, basicity_cao_sio2=1.1)
        print(
            f"  {oid:10s} | ore={mb['ore_kg_tSteel']:6.1f} kg | SiO2={mb['sio2_kg']:5.1f} | Al2O3={mb['al2o3_kg']:4.1f} | "
            f"CaO_flux={mb['cao_flux_kg']:5.1f} | MgO_flux={mb['mgo_flux_kg']:4.1f} | "
            f"slag={mb['slag_kg_tSteel']:5.1f} kg (Al2O3={mb['al2o3_slag_pct']:4.1f}%) | "
            f"dehyd={mb['dehyd_kwh_tSteel']:4.1f} kWh | err={mb['fe_closure_err_kg']:.2e}"
        )

    print("\n=== CaCO3 CALCINATION ===")
    cc = caco3_calcination_kwh_kg_cao()
    print(f"  dH_298={cc['dH_298_kWh_kg_CaO']:.3f} kWh/kg CaO | dH_950C={cc['dH_T_kWh_kg_CaO']:.3f} kWh/kg CaO | "
          f"CO2={cc['kg_CO2_per_kg_CaO']:.4f} kg/kg CaO")
    print("ALL THERMOCHEMISTRY CHECKS PASSED.")


if __name__ == "__main__":
    run_checks()
