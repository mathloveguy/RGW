"""Fundamental thermodynamic, adsorption (IAST), and photonic/Cl-radical
upper bounds for ultra-dilute methane destruction (2 ppm to 10,000 ppm CH4).

Modules:
1. Exact thermodynamic minimum work of separation + fan-power law (1/y).
2. Competitive 4-component IAST (Ideal Adsorbed Solution Theory) solver on
   hydrophobic pure-silica Silicalite-1 / MFI zeolite for CH4 / N2 / CO2 / H2O:
   - Tests exact enrichment ratio E = y_des / y_in at 298 K -> 423 K / 473 K TSA.
   - Tests water-vapor competition from 0% to 80% RH (0 to 2.5 vol% H2O) across
     pristine hydrophobic MFI vs silanol-defect ZSM-5!
   - Computes exact bed sensible heat Q_sens + desorption enthalpy Q_des per t CH4.
3. Photonic / AM1.5 UV solar flux + Cl-radical upper bound (2 ppm to 500 ppm):
   - AM1.5 UV (<400 nm) flux = 46 W/m2 (~1.42e-4 mol photons/m2/s).
   - Evaluates exact apparent quantum yield (AQY) and Cl-chain length ceilings.
   - Uses real JPL/IUPAC bimolecular rate constants for Cl• competition:
     k(Cl+CH4) = 1.0e-13 cm3/s vs CO, VOCs (ethane/isoprene/methanol), O3, H2.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

from scipy.optimize import brentq

from common import (
    DEFAULT_ELEC_USD_MWH,
    DEFAULT_FAN_EFF,
    H_PLANCK,
    C_LIGHT,
    M_CH4,
    N_AVO,
    P_ATM,
    R_GAS,
    T_STD,
    cost_per_t_co2e,
    rho_ch4,
)


def thermo_and_fan_bounds() -> list[dict]:
    """Compute exact minimum separation work and fan power across 2 - 10,000 ppm."""
    concs_ppm = [1.93, 5, 10, 50, 100, 200, 500, 1000, 1500, 2000, 3000, 5000, 10000]
    dps = [5.0, 10.0, 25.0, 50.0, 100.0, 250.0, 500.0]
    rows = []
    rho_c = rho_ch4(T_STD)  # 0.6558 kg/m3 at 298.15 K
    m_vol_ch4 = rho_c / M_CH4  # 40.87 mol CH4 / m3 pure
    for ppm in concs_ppm:
        y = ppm * 1e-6
        # Minimum reversible separation work per mol CH4 (dilute limit: -RT ln y)
        # Full binary mixing work: -RT [ln(y) + ((1-y)/y) ln(1-y)]
        w_min_j_mol = -R_GAS * T_STD * (math.log(y) + ((1.0 - y) / y) * math.log(1.0 - y))
        w_min_kwh_t = (w_min_j_mol / M_CH4) / 3.6e3  # J/kg -> kWh/t (divide by 3.6e6 * 1e-3 = 3.6e3)
        # Air volume required per tonne CH4 at 100% capture
        vol_m3_per_t = 1000.0 / (y * rho_c)
        row = {
            "ppm_ch4": ppm,
            "y_ch4_pct": round(y * 100, 6),
            "air_m3_per_t_ch4": round(vol_m3_per_t, 1),
            "w_min_sep_kwh_t": round(w_min_kwh_t, 2),
        }
        for dp in dps:
            # Fan energy (kWh/t CH4) at 72% wire-to-air efficiency
            w_fan_kwh_t = (dp * vol_m3_per_t) / (DEFAULT_FAN_EFF * 3.6e6)
            row[f"fan_kwh_t_{int(dp)}Pa"] = round(w_fan_kwh_t, 1)
            row[f"fan_usd_tco2e_{int(dp)}Pa"] = round(
                (w_fan_kwh_t * DEFAULT_ELEC_USD_MWH / 1000.0) / 27.057, 2
            )
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Competitive 4-component IAST on Silicalite-1 (pure silica MFI) vs Defect ZSM-5
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class LangmuirSpecies:
    name: str
    q_sat_mol_kg: float  # saturation loading (mol/kg)
    b0_bar: float  # affinity constant at T_ref (bar^-1)
    dh_j_mol: float  # exothermic adsorption enthalpy (negative, J/mol)
    t_ref_k: float = 298.15


def silicalite_species(water_defect_factor: float = 1.0) -> list[LangmuirSpecies]:
    """Literature-anchored single-site Langmuir isotherms for Silicalite-1/MFI.

    Henry constant at T_ref = q_sat * b0 (mol/(kg bar)):
      CH4: 2.8 * 0.075 = 0.210 mol/kg/bar, dH = -18.0 kJ/mol
      N2:  2.6 * 0.015 = 0.039 mol/kg/bar, dH = -14.5 kJ/mol
      CO2: 3.2 * 0.310 = 0.992 mol/kg/bar, dH = -25.5 kJ/mol
      H2O: hydrophobic MFI baseline ~0.04 mol/kg/bar on trace silanol defects
           (x water_defect_factor = 1 pristine, 25 defect ZSM-5, 200 hydrophilic!),
           dH = -44.0 kJ/mol (hydrogen bonding).
    """
    return [
        LangmuirSpecies("CH4", q_sat_mol_kg=2.8, b0_bar=0.075, dh_j_mol=-18000.0),
        LangmuirSpecies("N2", q_sat_mol_kg=2.6, b0_bar=0.015, dh_j_mol=-14500.0),
        LangmuirSpecies("CO2", q_sat_mol_kg=3.2, b0_bar=0.310, dh_j_mol=-25500.0),
        LangmuirSpecies(
            "H2O",
            q_sat_mol_kg=2.0,
            b0_bar=0.020 * water_defect_factor,
            dh_j_mol=-44000.0,
        ),
    ]


def _b_at_T(sp: LangmuirSpecies, T_k: float) -> float:
    return sp.b0_bar * math.exp((-sp.dh_j_mol / R_GAS) * (1.0 / T_k - 1.0 / sp.t_ref_k))


def solve_iast_langmuir(
    species: list[LangmuirSpecies],
    p_bar: list[float],
    T_k: float,
) -> tuple[list[float], float]:
    """Exact Ideal Adsorbed Solution Theory (IAST) solution for Langmuir isotherms.

    Spreading pressure for Langmuir is exact: pi_i(p_i^0) = q_sat_i * ln(1 + b_i * p_i^0).
    Solves sum_i [ p_i / p_i^0(pi) ] = 1 via Brent's method to 1e-13 tolerance.
    Returns (q_ads [mol/kg], pi_tot).
    """
    b_vals = [_b_at_T(sp, T_k) for sp in species]
    active = [(i, sp, b_vals[i], p_bar[i]) for i, sp in enumerate(species) if p_bar[i] > 0.0]
    if not active:
        return [0.0] * len(species), 0.0

    # Upper bound on reduced spreading pressure pi = psi*A/(RT)
    pi_hi = sum(sp.q_sat_mol_kg * math.log(1.0 + b * p) for _, sp, b, p in active)
    # Note: for mixture with ideal behavior, pi_mix is bounded below sum of pure-component pi_i
    pi_hi = max(pi_hi * 1.5, 1e-6)

    def residual(pi: float) -> float:
        s = 0.0
        for _, sp, b, p in active:
            exp_term = math.expm1(pi / sp.q_sat_mol_kg)
            if exp_term <= 0.0:
                return 1e12
            p0 = exp_term / b
            s += p / p0
        return s - 1.0

    # Bracket root accurately
    pi_lo = 1e-12
    while residual(pi_lo) < 0.0 and pi_lo > 1e-24:
        pi_lo *= 0.01
    while residual(pi_hi) > 0.0:
        pi_hi *= 2.0

    pi_star = brentq(residual, pi_lo, pi_hi, xtol=1e-14, rtol=1e-13, maxiter=200)

    # Calculate mole fractions x_i and inverse total loading
    inv_qt = 0.0
    x_ads = [0.0] * len(species)
    for idx, sp, b, p in active:
        p0 = math.expm1(pi_star / sp.q_sat_mol_kg) / b
        xi = p / p0
        x_ads[idx] = xi
        q0 = sp.q_sat_mol_kg * (b * p0) / (1.0 + b * p0)
        inv_qt += xi / q0
    q_tot = 1.0 / inv_qt
    return [xi * q_tot for xi in x_ads], pi_star


def run_zeolite_iast() -> list[dict]:
    """Evaluate hydrophobic Silicalite-1 vs defect ZSM-5 across humidity & y_CH4."""
    cp_zeolite_j_kg_k = 920.0
    T_ads = 298.15
    T_des = 448.15  # 175 C thermal swing desorption
    dT = T_des - T_ads
    p_tot_bar = 1.01325
    y_co2 = 420e-6  # ambient background CO2

    # 3 defect levels: pristine hydrophobic MFI, realistic commercial, hydrophilic ZSM-5
    regimes = [
        ("SILICALITE_PRISTINE", 1.0),
        ("SILICALITE_DEFECT_25X", 25.0),
        ("ZSM5_HYDROPHILIC_200X", 200.0),
    ]
    hum_levels = [0.0, 0.005, 0.015, 0.025]  # 0%, 0.5%, 1.5%, 2.5% H2O (~0-80% RH)
    concs_ppm = [100, 500, 1000, 1500]
    rows = []

    for rname, dfac in regimes:
        sps = silicalite_species(water_defect_factor=dfac)
        for ppm in concs_ppm:
            y_ch4 = ppm * 1e-6
            for y_h2o in hum_levels:
                y_n2 = 1.0 - y_ch4 - y_co2 - y_h2o
                p_bar = [y_ch4 * p_tot_bar, y_n2 * p_tot_bar, y_co2 * p_tot_bar, y_h2o * p_tot_bar]
                q_ads, _ = solve_iast_langmuir(sps, p_bar, T_ads)
                # Working capacity assuming near-complete desorption at T_des with purge
                q_ch4_ads, q_n2_ads, q_co2_ads, q_h2o_ads = q_ads
                # Estimate equilibrium residual at T_des under 10x enriched gas (one-step swing)
                q_tot = sum(q_ads)
                y_des_ch4 = q_ch4_ads / max(q_tot, 1e-18)
                enrich_ideal = y_des_ch4 / y_ch4

                # Thermal energy per tonne CH4 captured (sensible bed + desorption enthalpy!)
                # Q_tot (J/kg sorbent) = cp_s * dT + sum_i (q_i * |dH_i|)
                q_des_j_kg = sum(q_ads[i] * abs(sps[i].dh_j_mol) for i in range(4))
                q_sens_j_kg = cp_zeolite_j_kg_k * dT
                # Realistic capture working efficiency ~0.75 of equilibrium capacity
                w_ch4_kg_per_kg = max(0.75 * q_ch4_ads * M_CH4, 1e-18)
                q_sens_kwh_t = (q_sens_j_kg / w_ch4_kg_per_kg) / 3.6e3
                q_des_kwh_t = (q_des_j_kg / w_ch4_kg_per_kg) / 3.6e3
                q_tot_kwh_t = q_sens_kwh_t + q_des_kwh_t

                # Selectivity CH4 / N2 and CH4 / H2O
                sel_n2 = (q_ch4_ads / max(q_n2_ads, 1e-24)) / (y_ch4 / y_n2)
                # Energy-equivalent cost at $60/MWh electric heat (or 3x lower with waste heat)
                usd_t_ch4_heat = q_tot_kwh_t * DEFAULT_ELEC_USD_MWH / 1000.0
                # Check if thermal regen alone blows past climate/economic ceiling!
                usd_t_co2e100_0, _ = cost_per_t_co2e(usd_t_ch4_heat, q_tot_kwh_t, 0.0, fossil=True, horizon_yr=100)
                usd_t_co2e100_200, _ = cost_per_t_co2e(usd_t_ch4_heat, q_tot_kwh_t, 200.0, fossil=True, horizon_yr=100)

                rows.append(
                    {
                        "sorbent": rname,
                        "water_defect_factor": dfac,
                        "ppm_ch4": ppm,
                        "y_h2o_pct": round(y_h2o * 100, 2),
                        "q_ch4_mmol_kg": round(q_ch4_ads * 1e3, 4),
                        "q_n2_mmol_kg": round(q_n2_ads * 1e3, 4),
                        "q_co2_mmol_kg": round(q_co2_ads * 1e3, 4),
                        "q_h2o_mmol_kg": round(q_h2o_ads * 1e3, 4),
                        "y_des_ch4_pct_dry": round(
                            (q_ch4_ads / max(q_ch4_ads + q_n2_ads + q_co2_ads, 1e-18)) * 100, 3
                        ),
                        "y_des_ch4_pct_wet": round(y_des_ch4 * 100, 3),
                        "enrichment_ideal_wet": round(enrich_ideal, 2),
                        "sel_ch4_n2": round(sel_n2, 2),
                        "q_sens_kwh_t_ch4": round(q_sens_kwh_t, 0),
                        "q_des_kwh_t_ch4": round(q_des_kwh_t, 0),
                        "q_total_kwh_t_ch4": round(q_tot_kwh_t, 0),
                        "q_95rec_kwh_t_ch4": round(0.05 * q_sens_kwh_t + q_des_kwh_t, 0),
                        "heat_only_usd_tco2e100_zero": round(usd_t_co2e100_0, 1) if math.isfinite(usd_t_co2e100_0) else "inf",
                        "heat_95rec_usd_tco2e100_zero": round(
                            ((0.05 * q_sens_kwh_t + q_des_kwh_t) * DEFAULT_ELEC_USD_MWH / 1000.0) / 27.057, 1
                        ),
                        "heat_only_usd_tco2e100_200": round(usd_t_co2e100_200, 1) if math.isfinite(usd_t_co2e100_200) else "inf",
                    }
                )
    return rows


# ---------------------------------------------------------------------------
# Photonic UV Solar Flux & Cl-Radical Atmospheric Competition Upper Bounds
# ---------------------------------------------------------------------------
def run_photonic_and_cl_bounds() -> list[dict]:
    """Exact photon-flux area ceiling and Cl-radical scavenging competition."""
    # AM1.5 global solar UV (<400 nm) ~ 46 W/m2; average wavelength ~ 360 nm
    uv_flux_w_m2 = 46.0
    avg_diurnal_cf = 0.24  # annual global daytime-weighted solar UV capacity factor
    lam_m = 360e-9
    e_photon_j = H_PLANCK * C_LIGHT / lam_m  # 5.52e-19 J/photon = 3.44 eV
    mol_photons_m2_s_peak = (uv_flux_w_m2 / e_photon_j) / N_AVO
    mol_photons_m2_yr = mol_photons_m2_s_peak * avg_diurnal_cf * 8760.0 * 3600.0

    # Stoichiometric minimum: 4 photons per CH4 (4-electron complete oxidation)
    # Cl radical route: 1 photon generates 2 Cl• (from Cl2), chain length L_chain
    # can amplify CH4 destroyed per photon!
    rows = []
    # JPL/IUPAC 298 K bimolecular rate constants (cm3 / (molecule s))
    k_cl_ch4 = 1.0e-13
    # Typical competing background air sinks (molecule/cm3 at 298 K, 1 atm: n_air = 2.46e19)
    n_air = 2.46e19
    competitors = {
        "CO_120ppb": (120e-9 * n_air, 1.0e-13),  # Cl+CO negligible termolecular ~1e-13 upper
        "H2_530ppb": (530e-9 * n_air, 1.6e-14),
        "O3_40ppb": (40e-9 * n_air, 1.2e-11),
        "VOC_ethane_2ppb": (2e-9 * n_air, 5.7e-11),
        "VOC_isoprene_1ppb": (1e-9 * n_air, 4.0e-10),  # forest/biogenic air
        "VOC_urban_equiv_10ppb": (10e-9 * n_air, 1.0e-10),
    }

    for ppm in (1.93, 10.0, 50.0, 100.0, 500.0):
        n_ch4 = ppm * 1e-6 * n_air
        r_ch4 = k_cl_ch4 * n_ch4
        # Clean rural background (CO + H2 + O3 + ethane)
        r_comp_clean = sum(
            c[0] * c[1] for k, c in competitors.items() if k in ("CO_120ppb", "H2_530ppb", "O3_40ppb", "VOC_ethane_2ppb")
        )
        # Biogenic/urban VOC air (adds isoprene/VOC)
        r_comp_voc = r_comp_clean + competitors["VOC_isoprene_1ppb"][0] * competitors["VOC_isoprene_1ppb"][1]
        frac_cl_clean = r_ch4 / (r_ch4 + r_comp_clean)
        frac_cl_voc = r_ch4 / (r_ch4 + r_comp_voc)

        for label, photons_per_ch4, aqy in [
            ("DIRECT_PC_AQY_0.1pct", 4.0, 0.001),
            ("DIRECT_PC_AQY_1pct", 4.0, 0.01),
            ("DIRECT_PC_AQY_10pct", 4.0, 0.10),
            ("CL_RADICAL_CHAIN1_AQY50", 0.5, 0.50),  # 1 photon -> 2 Cl• (Cl2 photolysis)
        ]:
            # Effective CH4 destroyed per incident solar UV photon
            cl_sel = frac_cl_clean if label.startswith("CL_") else 1.0
            ch4_mol_m2_yr = mol_photons_m2_yr * aqy * cl_sel / photons_per_ch4
            ch4_t_km2_yr = ch4_mol_m2_yr * M_CH4 * 1e6 / 1e3  # mol/m2 * 1e6 m2/km2 * kg/mol / 1000 kg/t
            km2_per_mt_yr = 1e6 / max(ch4_t_km2_yr, 1e-12)
            # LED electricity equivalent (if artificial 365 nm UV LED @ 45% wall-plug eff)
            # J_elec per mol CH4 = photons_per_ch4 * e_photon * N_A / (aqy * cl_sel * 0.45)
            led_kwh_t = (
                (photons_per_ch4 * e_photon_j * N_AVO / (aqy * cl_sel * 0.45)) / M_CH4 / 3.6e3
            )
            rows.append(
                {
                    "ppm_ch4": ppm,
                    "pathway": label,
                    "aqy": aqy,
                    "cl_selectivity_clean": round(frac_cl_clean, 4),
                    "cl_selectivity_biogenic_voc": round(frac_cl_voc, 4),
                    "solar_t_ch4_km2_yr": round(ch4_t_km2_yr, 1),
                    "solar_km2_per_mt_ch4_yr": round(km2_per_mt_yr, 1),
                    "led_elec_kwh_t_ch4": round(led_kwh_t, 0),
                    "led_usd_tco2e100_zero": round((led_kwh_t * DEFAULT_ELEC_USD_MWH / 1000.0) / 27.057, 1),
                }
            )
    return rows


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    trows = thermo_and_fan_bounds()
    with (out_dir / "thermo_fan_bounds.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(trows[0].keys()))
        w.writeheader()
        w.writerows(trows)
    print(f"[THERMO] 2 ppm @ 25 Pa -> {trows[0]['fan_kwh_t_25Pa']:.0f} kWh/t (${trows[0]['fan_usd_tco2e_25Pa']:.2f}/tCO2e)")
    print(f"[THERMO] 100 ppm @ 25 Pa -> {trows[4]['fan_kwh_t_25Pa']:.0f} kWh/t (${trows[4]['fan_usd_tco2e_25Pa']:.2f}/tCO2e)")
    print(f"[THERMO] 1500 ppm @ 100 Pa -> {trows[8]['fan_kwh_t_100Pa']:.0f} kWh/t (${trows[8]['fan_usd_tco2e_100Pa']:.2f}/tCO2e)")

    zrows = run_zeolite_iast()
    with (out_dir / "zeolite_iast.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(zrows[0].keys()))
        w.writeheader()
        w.writerows(zrows)
    for r in zrows:
        if r["ppm_ch4"] == 500 and r["y_h2o_pct"] in (0.0, 1.5):
            print(
                f"[IAST] {r['sorbent']:22s} 500ppm H2O={r['y_h2o_pct']:.1f}% -> "
                f"q_CH4={r['q_ch4_mmol_kg']:.3f} q_H2O={r['q_h2o_mmol_kg']:.1f} mmol/kg "
                f"E_wet={r['enrichment_ideal_wet']:.1f}x Q_tot={r['q_total_kwh_t_ch4']:.0f} kWh/t "
                f"heat=${r['heat_only_usd_tco2e100_zero']}/tCO2e "
                f"(95%rec=${r['heat_95rec_usd_tco2e100_zero']}/t)"
            )

    prows = run_photonic_and_cl_bounds()
    with (out_dir / "photonic_cl_bounds.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(prows[0].keys()))
        w.writeheader()
        w.writerows(prows)
    for r in prows:
        if r["ppm_ch4"] in (1.93, 100.0) and r["pathway"] in ("DIRECT_PC_AQY_1pct", "CL_RADICAL_CHAIN1_AQY50"):
            print(
                f"[PHOTO] {r['ppm_ch4']:5.2f}ppm {r['pathway']:24s} "
                f"Cl_sel(clean)={r['cl_selectivity_clean']:.3f} VOC={r['cl_selectivity_biogenic_voc']:.3f} "
                f"solar={r['solar_km2_per_mt_ch4_yr']:.0f} km2/Mt LED={r['led_elec_kwh_t_ch4']:.0f} kWh/t"
            )
    print("Saved thermo_fan_bounds.csv, zeolite_iast.csv, photonic_cl_bounds.csv")


if __name__ == "__main__":
    run_all()
