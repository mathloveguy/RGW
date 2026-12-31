"""Shared physical constants, climate metrics, and financial utilities for
ultra-dilute methane destruction analysis (2 ppm - 10,000 ppm CH4).

All quantities use SI units unless explicitly suffixed otherwise.
Sources are noted inline for each constant.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Universal physical constants (CODATA 2018)
R_GAS = 8.314462618  # J / (mol K)
P_ATM = 101325.0  # Pa
T_REF = 293.15  # K (20 C, ISO/IPCC fugitive gas reference)
T_STD = 298.15  # K (25 C)
K_BOLTZ = 1.380649e-23  # J / K
N_AVO = 6.02214076e23  # mol^-1
H_PLANCK = 6.62607015e-34  # J s
C_LIGHT = 299792458.0  # m / s

# Molar masses (kg/mol)
M_CH4 = 0.0160425
M_CO2 = 0.0440095
M_O2 = 0.0319988
M_N2 = 0.0280134
M_H2O = 0.0180153
M_AIR = 0.0289652  # dry air

# Stoichiometric CO2 emitted per kg CH4 oxidized: CH4 + 2 O2 -> CO2 + 2 H2O
CO2_PER_CH4_MASS = M_CO2 / M_CH4  # 2.7433 kg CO2 / kg CH4

# Lower heating value (LHV) of CH4 at 298.15 K (vapor H2O product, NIST)
LHV_CH4_J_MOL = 802310.0  # J / mol CH4
LHV_CH4_J_KG = LHV_CH4_J_MOL / M_CH4  # 50.0115 MJ / kg CH4

# IPCC AR6 WGI Chapter 7, Table 7.15 (with carbon-cycle feedbacks)
GWP100_FOSSIL = 29.8
GWP100_NONFOSSIL = 27.0
GWP20_FOSSIL = 82.5
GWP20_NONFOSSIL = 79.7

# IPCC AR6 WGI idealised atmospheric CH4 parameters
CH4_BURDEN_MT = 5200.0  # approximate 2020s burden (~1,930 ppb)
CH4_ATMOS_PPM = 1.93
CH4_PERTURB_TAU_YR = 11.8  # perturbation lifetime (AR6 Table 7.15)
TCRE_C_PER_GT_CO2 = 0.00045  # 0.45 C per 1,000 Gt CO2 (AR6 central estimate)
# Radiative efficiency (AR6 WGI Ch. 7, incl. indirect O3 & strat H2O)
# Calibrated so steady-state 1 Mt/yr CH4 cut matches ~0.00167 C equilibrium
# (~0.30 C for 180 Mt/yr by 2045 in UNEP/CCAC GMA 2021).
CH4_EQ_WARMING_PER_MT_YR = 0.30 / 180.0  # ~0.001667 C / (Mt CH4/yr) eq.
# Equilibrium climate response timescale approximation for short-lived forcer
CLIMATE_FAST_TAU_YR = 4.0  # fast mixed-layer response (order 4 yr)

# UNEP & CCAC Global Methane Assessment (2021) per 1 Mt CH4/yr reduced
GMA_DEATHS_PER_MT = 1430.0  # premature ozone-mortality deaths / yr per Mt CH4/yr
GMA_CROPS_T_PER_MT = 145000.0  # total staple crops (wheat+maize+rice+soy)
GMA_WHEAT_T_PER_MT = 55000.0
GMA_MAIZE_T_PER_MT = 42000.0
GMA_RICE_T_PER_MT = 31000.0
GMA_SOY_T_PER_MT = 17000.0

# Baseline electricity and economic assumptions (2025 USD)
HOURS_PER_YEAR = 8760.0
DEFAULT_AVAILABILITY = 0.94  # 8,234 h/yr (valve maintenance, catalyst/bed checks)
DEFAULT_WACC = 0.10
DEFAULT_LIFE_YR = 15.0
DEFAULT_ELEC_USD_MWH = 60.0  # industrial grid/PPA base; swept in sensitivities
DEFAULT_FAN_EFF = 0.72  # wire-to-air (VFD + motor + backward-curved fan)


def crf(wacc: float = DEFAULT_WACC, years: float = DEFAULT_LIFE_YR) -> float:
    """Capital recovery factor."""
    if wacc == 0.0:
        return 1.0 / years
    factor = (1.0 + wacc) ** years
    return wacc * factor / (factor - 1.0)


def rho_air(T_k: float, P_pa: float = P_ATM) -> float:
    """Ideal-gas dry air density (kg/m3)."""
    return P_pa * M_AIR / (R_GAS * T_k)


def rho_ch4(T_k: float, P_pa: float = P_ATM) -> float:
    """Pure methane density at (T_k, P_pa) (kg/m3)."""
    return P_pa * M_CH4 / (R_GAS * T_k)


def cp_air(T_k: float) -> float:
    """Dry air constant-pressure heat capacity (J/(kg K)), valid 250-1600 K.

    Polynomial fitted to NIST dry-air properties (~79% N2, 21% O2).
    """
    t = max(250.0, min(1600.0, T_k)) / 1000.0
    # J / (mol K) for 0.79 N2 + 0.21 O2 (accurate within <1% over 273-1500 K)
    cp_mol = 28.09 + 1.965 * t + 4.799 * t**2 - 1.965 * t**3
    return cp_mol / M_AIR


def mu_air(T_k: float) -> float:
    """Air dynamic viscosity via Sutherland's law (Pa s)."""
    T0 = 273.15
    mu0 = 1.716e-5
    S = 110.4
    return mu0 * (T_k / T0) ** 1.5 * (T0 + S) / (T_k + S)


def k_air(T_k: float) -> float:
    """Air thermal conductivity (W/(m K)), smooth fit 250-1500 K."""
    # Prandtl number of air is nearly constant ~0.71 over 280-1400 K
    return cp_air(T_k) * mu_air(T_k) / 0.71


def d_ch4_air(T_k: float, P_pa: float = P_ATM) -> float:
    """Binary molecular diffusivity of CH4 in air (m2/s).

    Anchored to 2.17e-5 m2/s at 298.15 K, 101325 Pa with T^1.75 scaling
    (Fuller-Schettler-Giddings).
    """
    return 2.17e-5 * (T_k / 298.15) ** 1.75 * (P_ATM / P_pa)


def adiabatic_dT_ch4(y_ch4: float, T_k: float = 300.0) -> float:
    """Adiabatic temperature rise (K) for complete combustion of mole fraction y_ch4."""
    cp_mol = cp_air(T_k) * M_AIR
    return y_ch4 * LHV_CH4_J_MOL / cp_mol


def net_ch4_abatement_factor(
    y_ch4: float,
    elec_kwh_per_t_ch4: float,
    ef_grid_g_kwh: float,
    fossil: bool = True,
    horizon_yr: int = 100,
    oxidation_co2_penalty: bool = True,
) -> float:
    """Net CO2e avoided per tonne CH4 destroyed, divided by GWP * 1.0 (fraction in (-inf, 1]).

    For fossil CH4 under GWP100, AR6 Table 7.15 (29.8) already includes the
    oxidative CO2 (2.743 t CO2/t CH4). Destroying CH4 turns CH4 into CO2
    immediately, so the GWP-basis benefit of destruction equals:
      - fossil, GWP100: 29.8 - 2.743 = 27.057 t CO2e / t CH4 (approx non-fossil GWP100 = 27.0)
      - fossil, GWP20:  82.5 - 2.743 = 79.757 t CO2e / t CH4
      - non-fossil:     27.0 (GWP100) / 79.7 (GWP20), since biogenic CO2 is neutral.
    Then subtract electricity emissions: elec_kwh_per_t_ch4 * ef_grid_g_kwh / 1e6.
    """
    if horizon_yr == 100:
        gwp = GWP100_FOSSIL if fossil else GWP100_NONFOSSIL
    elif horizon_yr == 20:
        gwp = GWP20_FOSSIL if fossil else GWP20_NONFOSSIL
    else:
        raise ValueError(f"Unsupported horizon_yr={horizon_yr}")

    # Direct oxidative CO2 created when converting fossil CH4 -> CO2
    gross_credit = gwp - (CO2_PER_CH4_MASS if (fossil and oxidation_co2_penalty) else 0.0)
    elec_penalty = elec_kwh_per_t_ch4 * ef_grid_g_kwh / 1e6
    return (gross_credit - elec_penalty) / gross_credit


def cost_per_t_co2e(
    usd_per_t_ch4: float,
    elec_kwh_per_t_ch4: float,
    ef_grid_g_kwh: float = 0.0,
    fossil: bool = True,
    horizon_yr: int = 100,
    extra_co2_t_per_t_ch4: float = 0.0,
) -> tuple[float, float]:
    """Return (usd_per_t_co2e_net, net_t_co2e_per_t_ch4).

    If net avoided CO2e <= 0, returns (math.inf, net_co2e).
    """
    if horizon_yr == 100:
        gwp = GWP100_FOSSIL if fossil else GWP100_NONFOSSIL
    elif horizon_yr == 20:
        gwp = GWP20_FOSSIL if fossil else GWP20_NONFOSSIL
    else:
        raise ValueError(f"Unsupported horizon_yr={horizon_yr}")

    # For fossil CH4, emitting CO2 upon combustion incurs 2.743 t CO2/t CH4,
    # whereas AR6 fossil GWP100 (29.8) already includes atmospheric oxidation CO2;
    # subtracting it gives net ~27.06 t CO2e100/t CH4 destroyed (conservative,
    # avoids double-counting fossil credit vs biogenic).
    gross_avoided = gwp - (CO2_PER_CH4_MASS if fossil else 0.0)
    elec_co2 = elec_kwh_per_t_ch4 * ef_grid_g_kwh / 1e6
    net_co2e = gross_avoided - elec_co2 - extra_co2_t_per_t_ch4
    if net_co2e <= 0.0:
        return math.inf, net_co2e
    return usd_per_t_ch4 / net_co2e, net_co2e


@dataclass(frozen=True)
class TechPoint:
    """Standardized technology evaluation point for cross-pillar comparison."""
    tech: str
    y_ch4: float
    ppm_ch4: float
    net_destr_eff: float
    elec_kwh_t_ch4: float
    heat_kwh_t_ch4: float
    usd_t_ch4: float
    usd_t_co2e100_zero: float
    usd_t_co2e100_200: float
    usd_t_co2e20_zero: float
    footprint_m2_per_t_yr: float
    feasible: bool
    note: str
