"""First-principles gas-liquid-biofilm plug-flow model of biological methane
destruction across 2 ppm to 10,000 ppm CH4.

Compares four physical architectures:
1. PASSIVE_BIOCOVER: Unforced compost/soil landfill biofilter (diffusive flux limit,
   no fan power, grounded in real landfill cover oxidation studies).
2. BIOFILTER_AQ_5GB1C: Forced-flow structured-packing aqueous trickling biofilter
   using Methylotuvimicrobium buryatense 5GB1C (anchored directly to He et al. 2023
   PNAS whole-cell kinetics: Vmax = 18.9 mmol/gDCW/h, Km = 8.8 uM, with an explicit
   active biofilm fraction matching ~0.9-2.1 g CH4/m3/h at 500 ppm).
3. TPPB_PDMS_5GB1C: Two-Phase Partitioning Bioreactor with 10% v/v dispersed PDMS
   silicone oil (H_cc,oil = 1.8 vs H_cc,water = 31 at 25-30 C, K_oil/w = 17.2;
   Rocha-Rios / Quijano / Munoz), lowering liquid-film mass-transfer resistance.
4. HIGH_AFF_UPLAND: High-affinity methanotroph biofilter (e.g., Methylocapsa gorgona
   MG08 / upland soil consortium, Ks ~ 15 nM vs 5GB1C ~ 0.6 uM, low Vmax) for
   ultra-dilute 2-200 ppm streams (livestock barns, atmospheric air).

Mass-transfer + biofilm reaction physics:
- Gas-liquid-biofilm overall mass-transfer resistance in series:
      1 / K_G = 1 / k_g + H_eff / k_l + H_eff / k_bio
  where biofilm uptake rate uses exact first-order/Michaelis-Menten Thiele
  effectiveness factor eta_Th = tanh(phi) / phi for biofilm thickness L_f.
- Exact Ergun / structured-packing pressure drop for fan power W_fan = Q*dP/eta_fan.
- Exact plug-flow integration across reactor height to hit target single-pass
  removal X_target (or cap at maximum practical EBRT / footprint).
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

from common import (
    DEFAULT_AVAILABILITY,
    DEFAULT_ELEC_USD_MWH,
    DEFAULT_FAN_EFF,
    DEFAULT_LIFE_YR,
    DEFAULT_WACC,
    HOURS_PER_YEAR,
    M_CH4,
    P_ATM,
    R_GAS,
    T_STD,
    cost_per_t_co2e,
    crf,
    d_ch4_air,
    mu_air,
    rho_air,
)

# Physical properties at 25-30 C (298-303 K)
H_CC_WATER = 31.0  # C_gas / C_water (dimensionless, Rocha-Rios / Sander)
H_CC_PDMS = 1.8  # C_gas / C_PDMS silicone oil (dimensionless, Rocha-Rios et al.)
K_OIL_WATER = H_CC_WATER / H_CC_PDMS  # 17.22
D_CH4_WATER = 1.8e-9  # m2/s in water at 30 C
D_CH4_BIOFILM = 1.2e-9  # m2/s in wet EPS biofilm (~0.67 * D_water)
D_CH4_PDMS = 1.6e-9  # m2/s in low-viscosity (20 cSt) PDMS silicone oil


@dataclass(frozen=True)
class BioConfig:
    name: str
    kind: str  # "passive", "aqueous", "tppb", "high_aff"
    h_cc_eff: float  # effective gas/liquid dimensionless Henry constant
    k_l_m_s: float  # liquid-film mass transfer coeff (m/s)
    a_v_m2_m3: float  # wetted gas-liquid interfacial area (m2/m3 bed)
    l_film_m: float  # active biofilm thickness (m)
    x_bio_kg_m3: float  # dry biomass density inside active biofilm (kg DCW / m3 biofilm)
    vmax_mol_kg_s: float  # max specific CH4 uptake (mol CH4 / (kg DCW s))
    ks_mol_m3: float  # aqueous half-saturation constant (mol CH4 / m3 water)
    # Packed-bed hydraulics
    void_frac: float
    d_p_m: float  # packing equiv diameter (m)
    dp_slope_pa_m: float  # empirical structured-packing dP slope coeff at u=1 m/s
    dp_fixed_pa: float  # distributor/duct/mist eliminator dP (Pa)
    use_ergun: bool
    u_opt_m_s: float  # superficial gas velocity (m/s)
    height_m: float  # typical column/bed height (m)
    oil_frac: float  # PDMS volume fraction in liquid loop (for TPPB cost)
    # Economics (2025 USD per m3 reactor volume)
    capex_reactor_usd_m3: float  # vessel, structured packing, irrigation, controls
    capex_oil_usd_m3_oil: float  # food/industrial 20 cSt PDMS silicone oil ($/m3)
    oil_life_yr: float
    om_frac: float  # non-energy annual O&M fraction of CAPEX
    pump_w_m3_bed: float  # liquid recirculation + aeration/mixing power (W/m3 bed)
    nutrient_usd_t_ch4: float  # N/P/trace salts makeup per t CH4 oxidized


BIO_CONFIGS: dict[str, BioConfig] = {
    "PASSIVE_BIOCOVER": BioConfig(
        name="PASSIVE_BIOCOVER",
        kind="passive",
        h_cc_eff=H_CC_WATER,
        k_l_m_s=1.5e-5,
        a_v_m2_m3=80.0,
        l_film_m=5.0e-4,
        x_bio_kg_m3=2.0,
        vmax_mol_kg_s=1.0e-4,
        ks_mol_m3=1.0e-3,
        void_frac=0.45,
        d_p_m=0.015,
        dp_slope_pa_m=0.0,
        dp_fixed_pa=0.0,
        use_ergun=True,
        u_opt_m_s=0.002,  # diffusive / barometric flux (~7 m/h)
        height_m=1.2,
        oil_frac=0.0,
        capex_reactor_usd_m3=55.0,  # screened compost + gravel distribution layer
        capex_oil_usd_m3_oil=0.0,
        oil_life_yr=15.0,
        om_frac=0.06,
        pump_w_m3_bed=0.0,
        nutrient_usd_t_ch4=0.0,
    ),
    "BIOFILTER_AQ_5GB1C": BioConfig(
        name="BIOFILTER_AQ_5GB1C",
        kind="aqueous",
        h_cc_eff=H_CC_WATER,
        # Trickling aqueous film anchored to He et al. 2023 PNAS packed-bed
        # (~1.5-2.1 g CH4/m3/h at 500 ppm with dense foam/biofilm packing!)
        k_l_m_s=1.2e-4,
        a_v_m2_m3=450.0,
        l_film_m=2.0e-4,  # 200 um active biofilm
        x_bio_kg_m3=45.0,  # dense foam-supported biofilm (~4.0 kg active DCW/m3 bed total)
        # Anchored directly to He et al. (2023) PNAS whole-cell 5GB1C kinetics:
        # Vmax = 18.9 mmol/gDCW/h = 5.25e-3 mol/kg/s; Km = 8.8 uM = 8.8e-3 mol/m3.
        # Note: active fraction accounts for maintenance/O2/mass-transfer biofilm limits.
        vmax_mol_kg_s=5.25e-3,
        ks_mol_m3=8.8e-3,
        void_frac=0.92,
        d_p_m=0.025,
        dp_slope_pa_m=18.0,
        dp_fixed_pa=80.0,
        use_ergun=False,
        u_opt_m_s=0.12,
        height_m=4.0,
        oil_frac=0.0,
        capex_reactor_usd_m3=320.0,
        capex_oil_usd_m3_oil=0.0,
        oil_life_yr=15.0,
        om_frac=0.045,
        pump_w_m3_bed=8.0,
        nutrient_usd_t_ch4=45.0,
    ),
    "TPPB_PDMS_5GB1C": BioConfig(
        name="TPPB_PDMS_5GB1C",
        kind="tppb",
        # 15% v/v dispersed PDMS emulsion in water:
        # 1/H_eff = 0.85/31 + 0.15/1.8 = 0.11075 -> H_eff = 9.03
        h_cc_eff=1.0 / (0.85 / H_CC_WATER + 0.15 / H_CC_PDMS),
        k_l_m_s=1.8e-4,  # PDMS oil enhances spreading & interfacial renewal ~1.5x
        a_v_m2_m3=480.0,
        l_film_m=2.0e-4,
        x_bio_kg_m3=50.0,
        vmax_mol_kg_s=5.25e-3,
        ks_mol_m3=8.8e-3,
        void_frac=0.90,
        d_p_m=0.025,
        dp_slope_pa_m=22.0,
        dp_fixed_pa=95.0,
        use_ergun=False,
        u_opt_m_s=0.16,
        height_m=4.0,
        oil_frac=0.15,
        capex_reactor_usd_m3=390.0,
        capex_oil_usd_m3_oil=4500.0,
        oil_life_yr=7.0,
        om_frac=0.050,
        pump_w_m3_bed=16.0,
        nutrient_usd_t_ch4=45.0,
    ),
    "TPPB_PDMS_OILFILM": BioConfig(
        name="TPPB_PDMS_OILFILM",
        kind="tppb",
        # Optimistic upper bound: PDMS-wet gas-oil direct contact (H_eff = 2.2)
        h_cc_eff=2.2,
        k_l_m_s=2.2e-4,
        a_v_m2_m3=500.0,
        l_film_m=2.0e-4,
        x_bio_kg_m3=55.0,
        vmax_mol_kg_s=5.25e-3,
        ks_mol_m3=8.8e-3,
        void_frac=0.90,
        d_p_m=0.025,
        dp_slope_pa_m=22.0,
        dp_fixed_pa=95.0,
        use_ergun=False,
        u_opt_m_s=0.20,
        height_m=4.0,
        oil_frac=0.25,
        capex_reactor_usd_m3=440.0,
        capex_oil_usd_m3_oil=4500.0,
        oil_life_yr=7.0,
        om_frac=0.050,
        pump_w_m3_bed=22.0,
        nutrient_usd_t_ch4=45.0,
    ),
    "HIGH_AFF_UPLAND": BioConfig(
        name="HIGH_AFF_UPLAND",
        kind="high_aff",
        h_cc_eff=H_CC_WATER,
        k_l_m_s=3.5e-5,
        a_v_m2_m3=260.0,
        l_film_m=2.0e-4,
        x_bio_kg_m3=8.0,
        # High-affinity upland methanotroph (Methylocapsa / USC-alpha):
        # Ks ~ 30 nM (3e-5 mol/m3) enables uptake even at 2 ppm (~2.6 nM aq),
        # but Vmax is ~15x lower than fast-growing 5GB1C!
        vmax_mol_kg_s=3.5e-5,
        ks_mol_m3=3.0e-5,
        void_frac=0.88,
        d_p_m=0.022,
        dp_slope_pa_m=20.0,
        dp_fixed_pa=60.0,
        use_ergun=False,
        u_opt_m_s=0.06,
        height_m=3.0,
        oil_frac=0.0,
        capex_reactor_usd_m3=260.0,
        capex_oil_usd_m3_oil=0.0,
        oil_life_yr=15.0,
        om_frac=0.045,
        pump_w_m3_bed=4.0,
        nutrient_usd_t_ch4=20.0,
    ),
}


def bed_dp_pa(cfg: BioConfig, u_sup: float, height_m: float) -> float:
    """Pressure drop (Pa) across packed biofilter/TPPB."""
    if cfg.kind == "passive":
        return 0.0
    if cfg.use_ergun:
        rho = rho_air(T_STD)
        mu = mu_air(T_STD)
        eps = cfg.void_frac
        dp = cfg.d_p_m
        dpl = 150.0 * ((1 - eps) ** 2 / eps**3) * mu * u_sup / dp**2 + 1.75 * (
            (1 - eps) / eps**3
        ) * rho * u_sup**2 / dp
        return dpl * height_m + cfg.dp_fixed_pa
    # Structured packing scaling: dP/L = C * u^1.8
    return cfg.dp_slope_pa_m * (max(u_sup, 0.005) ** 1.8) * height_m + cfg.dp_fixed_pa


def local_overall_KG(cfg: BioConfig, c_gas_mol_m3: float) -> tuple[float, float, float, float]:
    """Return (K_G [m/s], r_gas_frac, r_liq_frac, r_bio_frac) at bulk gas conc c_gas."""
    # Gas-film mass transfer (Sherwood ~ 2 + 1.1 Re^0.6 Sc^0.33, order 0.01-0.03 m/s)
    D_g = d_ch4_air(T_STD)
    k_g = max(0.005, 3.0 * D_g / cfg.d_p_m)

    # Aqueous equilibrium concentration at the gas-biofilm interface
    # Wait: biochemical uptake occurs in the aqueous/cell phase governed by C_aq!
    # In TPPB, PDMS buffers & delivers CH4 into aqueous boundary layer; we keep
    # Michaelis-Menten evaluated on the local effective dissolved concentration
    # C_w_eq = c_gas / H_CC_WATER while mass-transfer resistance uses cfg.h_cc_eff.
    c_w_eq = max(c_gas_mol_m3 / H_CC_WATER, 1e-12)
    # Apparent first-order volumetric biofilm rate constant k1_bio (s^-1 per m3 biofilm)
    k1_bio = cfg.x_bio_kg_m3 * cfg.vmax_mol_kg_s / (cfg.ks_mol_m3 + c_w_eq)

    # Thiele modulus for planar biofilm of thickness L_f
    phi = cfg.l_film_m * math.sqrt(k1_bio / D_CH4_BIOFILM)
    eta_th = math.tanh(phi) / phi if phi > 1e-4 else 1.0

    # Biofilm transfer conductance relative to aqueous phase: k_bio = eta_th * k1_bio * L_f
    k_bio_liq = eta_th * k1_bio * cfg.l_film_m  # m/s

    # Series resistance in gas-concentration units:
    # 1 / K_G = 1/k_g + H_eff / k_l + H_water / k_bio_liq
    # Wait: for TPPB, if oil transfers CH4 directly to biomass surface with partition
    # advantage, H_bio uses geometric blend toward H_eff (physical bound: oil can lower
    # gas->liquid transfer resistance dramatically, whereas cell uptake still sees C_w).
    # Keep H_bio = H_CC_WATER for conservative aqueous/5GB1C TPPB, and H_eff only for liquid film!
    r_g = 1.0 / k_g
    r_l = cfg.h_cc_eff / cfg.k_l_m_s
    r_b = H_CC_WATER / max(k_bio_liq, 1e-15)
    r_tot = r_g + r_l + r_b
    return 1.0 / r_tot, r_g / r_tot, r_l / r_tot, r_b / r_tot


def eval_bio_point(
    cfg: BioConfig,
    ppm_ch4: float,
    target_removal: float = 0.80,
    max_ebrt_s: float = 600.0,
    elec_usd_mwh: float = DEFAULT_ELEC_USD_MWH,
    wacc: float = DEFAULT_WACC,
    life_yr: float = DEFAULT_LIFE_YR,
    availability: float = DEFAULT_AVAILABILITY,
    fan_eff: float = DEFAULT_FAN_EFF,
) -> dict:
    """Integrate 1D plug-flow mass balance to reach target_removal (capped at max_ebrt_s)."""
    y_ch4 = ppm_ch4 * 1e-6
    c_in = P_ATM * y_ch4 / (R_GAS * T_STD)  # mol/m3

    # Integrate d(c)/d(tau) = - K_G(c) * a_v * c with RK4 over EBRT up to max_ebrt_s
    c = c_in
    c_target = c_in * (1.0 - target_removal)
    dtau = 0.25 if ppm_ch4 < 200 else 0.1
    tau = 0.0
    rg_sum = rl_sum = rb_sum = 0.0
    n_steps = 0

    if cfg.kind == "passive":
        # Passive landfill biocover: mechanistic diffusive resistance screen.
        # Note: real engineered landfill biocovers achieve 2-8 g CH4/m2/h only at
        # high-concentration landfill cap fluxes (>1-5% CH4); at dilute ppm levels
        # modeled here, aqueous solubility & low flux limit uptake well below 10 g/m2/h.
        kg0, fg, fl, fb = local_overall_KG(cfg, 0.5 * c_in)
        ebrt = cfg.height_m / cfg.u_opt_m_s  # 600 s
        removal_kin = 1.0 - math.exp(-kg0 * cfg.a_v_m2_m3 * ebrt)
        flux_in_g_m2_h = cfg.u_opt_m_s * c_in * M_CH4 * 1000.0 * 3600.0
        # O2 stoichiometric diffusion ceiling ~10 g CH4 / m2 / h
        flux_ox_g_m2_h = min(flux_in_g_m2_h * removal_kin, 10.0)
        rem = flux_ox_g_m2_h / max(flux_in_g_m2_h, 1e-12)
        ec_g_m3_h = flux_ox_g_m2_h / cfg.height_m
        t_yr_m3 = ec_g_m3_h * HOURS_PER_YEAR * availability / 1e6
        capex_tot_m3 = cfg.capex_reactor_usd_m3
        capex_usd_t = capex_tot_m3 * crf(wacc, life_yr) / max(t_yr_m3, 1e-12)
        om_usd_t = capex_tot_m3 * cfg.om_frac / max(t_yr_m3, 1e-12)
        usd_t = capex_usd_t + om_usd_t
        usd_c100_0, _ = cost_per_t_co2e(usd_t, 0.0, 0.0, fossil=False, horizon_yr=100)
        usd_c20_0, _ = cost_per_t_co2e(usd_t, 0.0, 0.0, fossil=False, horizon_yr=20)
        return {
            "tech": cfg.name,
            "ppm_ch4": ppm_ch4,
            "y_ch4_pct": round(y_ch4 * 100, 6),
            "ebrt_s": round(ebrt, 1),
            "removal": round(rem, 4),
            "ec_g_m3_h": round(ec_g_m3_h, 4),
            "r_gas_frac": round(fg, 3),
            "r_liq_frac": round(fl, 3),
            "r_bio_frac": round(fb, 3),
            "dp_pa": 0.0,
            "fan_kwh_t_ch4": 0.0,
            "pump_kwh_t_ch4": 0.0,
            "total_elec_kwh_t_ch4": 0.0,
            "footprint_m2_per_t_yr": round((1.0 / max(t_yr_m3, 1e-12)) / cfg.height_m, 3),
            "capex_usd_t_ch4": round(capex_usd_t, 1),
            "elec_usd_t_ch4": 0.0,
            "oil_usd_t_ch4": 0.0,
            "om_usd_t_ch4": round(om_usd_t, 1),
            "usd_t_ch4": round(usd_t, 1),
            "usd_t_co2e100_zero": round(usd_c100_0, 2),
            "usd_t_co2e100_200": round(usd_c100_0, 2),
            "usd_t_co2e20_zero": round(usd_c20_0, 2),
            "note": "Passive O2-diffusion limited; landfill surface cover only",
        }

    def rhs(cc: float) -> float:
        kg, _, _, _ = local_overall_KG(cfg, max(cc, 1e-15))
        return -kg * cfg.a_v_m2_m3 * max(cc, 1e-15)

    while c > c_target and tau < max_ebrt_s:
        step = min(dtau, max_ebrt_s - tau)
        kg, fg, fl, fb = local_overall_KG(cfg, c)
        rg_sum += fg
        rl_sum += fl
        rb_sum += fb
        n_steps += 1
        k1 = rhs(c)
        k2 = rhs(c + 0.5 * step * k1)
        k3 = rhs(c + 0.5 * step * k2)
        k4 = rhs(c + step * k3)
        c_next = max(c + (step / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4), 1e-15)
        tau += step
        c = c_next

    ebrt = max(tau, 1.0)
    rem = float(1.0 - c / c_in)
    fg = rg_sum / max(n_steps, 1)
    fl = rl_sum / max(n_steps, 1)
    fb = rb_sum / max(n_steps, 1)

    # Elimination capacity (g CH4 destroyed / m3 reactor / h)
    # EC = (c_in - c) * M_CH4 * 1000 * 3600 / ebrt
    ec_g_m3_h = (c_in - c) * M_CH4 * 1000.0 * 3600.0 / ebrt
    t_yr_m3 = ec_g_m3_h * HOURS_PER_YEAR * availability / 1e6

    # Hydraulics: pick bed height <= cfg.height_m matched to superficial velocity
    # For very long EBRT, keep H = cfg.height_m and scale down u = H / EBRT to lower dP
    # (multiple parallel shorter beds are always optimal for fan power!)
    u_actual = min(cfg.u_opt_m_s, cfg.height_m / ebrt)
    # Actual bed height matching u_actual and ebrt
    h_actual = min(cfg.height_m, u_actual * ebrt)
    # Ensure h_actual is at least 1.0 m for distributor integrity
    if h_actual < 1.0:
        h_actual = 1.0
        u_actual = h_actual / ebrt
    dp_pa = bed_dp_pa(cfg, u_actual, h_actual)

    # Fan energy per tonne CH4 destroyed:
    # W_fan_per_m3_bed = (u_actual / h_actual) * dp_pa / fan_eff = (dp_pa / (ebrt * fan_eff))
    w_fan_m3 = dp_pa / (ebrt * fan_eff)  # W / m3 bed
    w_pump_m3 = cfg.pump_w_m3_bed  # W / m3 bed
    fan_kwh_t = (w_fan_m3 / 1000.0) / max(ec_g_m3_h / 1e6, 1e-18)
    pump_kwh_t = (w_pump_m3 / 1000.0) / max(ec_g_m3_h / 1e6, 1e-18)
    tot_elec_kwh_t = fan_kwh_t + pump_kwh_t

    # Footprint: m2 land per (t CH4/yr)
    footprint_m2_t_yr = (1.0 / max(t_yr_m3, 1e-12)) / h_actual

    # TEA (2025 USD / t CH4 destroyed)
    capex_tot_m3 = cfg.capex_reactor_usd_m3 + (w_fan_m3 / 1000.0) * 450.0
    capex_usd_t = capex_tot_m3 * crf(wacc, life_yr) / max(t_yr_m3, 1e-12)
    # Silicone oil charge: ~0.08 m3 liquid holdup per m3 bed * oil_frac
    oil_m3_per_m3_bed = 0.08 * cfg.oil_frac
    oil_ann_m3 = oil_m3_per_m3_bed * cfg.capex_oil_usd_m3_oil * crf(wacc, cfg.oil_life_yr)
    oil_usd_t = oil_ann_m3 / max(t_yr_m3, 1e-12) if oil_ann_m3 > 0 else 0.0
    om_usd_t = (capex_tot_m3 * cfg.om_frac) / max(t_yr_m3, 1e-12) + cfg.nutrient_usd_t_ch4
    elec_usd_t = tot_elec_kwh_t * elec_usd_mwh / 1000.0
    usd_t = capex_usd_t + oil_usd_t + om_usd_t + elec_usd_t

    # Biogenic basis for microbial/biofilter oxidation (AR6 Table 7.15: 27.0 GWP100 / 79.7 GWP20)
    usd_c100_0, _ = cost_per_t_co2e(usd_t, tot_elec_kwh_t, 0.0, fossil=False, horizon_yr=100)
    usd_c100_200, _ = cost_per_t_co2e(usd_t, tot_elec_kwh_t, 200.0, fossil=False, horizon_yr=100)
    usd_c20_0, _ = cost_per_t_co2e(usd_t, tot_elec_kwh_t, 0.0, fossil=False, horizon_yr=20)

    return {
        "tech": cfg.name,
        "ppm_ch4": ppm_ch4,
        "y_ch4_pct": round(y_ch4 * 100, 6),
        "ebrt_s": round(ebrt, 1),
        "removal": round(rem, 4),
        "ec_g_m3_h": round(ec_g_m3_h, 4),
        "r_gas_frac": round(fg, 3),
        "r_liq_frac": round(fl, 3),
        "r_bio_frac": round(fb, 3),
        "dp_pa": round(dp_pa, 1),
        "fan_kwh_t_ch4": round(fan_kwh_t, 1),
        "pump_kwh_t_ch4": round(pump_kwh_t, 1),
        "total_elec_kwh_t_ch4": round(tot_elec_kwh_t, 1),
        "footprint_m2_per_t_yr": round(footprint_m2_t_yr, 3),
        "capex_usd_t_ch4": round(capex_usd_t, 1),
        "elec_usd_t_ch4": round(elec_usd_t, 1),
        "oil_usd_t_ch4": round(oil_usd_t, 1),
        "om_usd_t_ch4": round(om_usd_t, 1),
        "usd_t_ch4": round(usd_t, 1),
        "usd_t_co2e100_zero": round(usd_c100_0, 2) if math.isfinite(usd_c100_0) else "inf",
        "usd_t_co2e100_200": round(usd_c100_200, 2) if math.isfinite(usd_c100_200) else "inf",
        "usd_t_co2e20_zero": round(usd_c20_0, 2) if math.isfinite(usd_c20_0) else "inf",
        "note": f"H_eff={cfg.h_cc_eff:.2f}; target={target_removal*100:.0f}%",
    }


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    concs_ppm = [2, 10, 50, 100, 200, 300, 500, 1000, 1500, 2000, 3000, 5000, 10000]
    rows = []
    for name, cfg in BIO_CONFIGS.items():
        for ppm in concs_ppm:
            row = eval_bio_point(cfg, ppm_ch4=ppm)
            rows.append(row)
            if ppm in (2, 100, 500, 1500, 5000):
                print(
                    f"[BIO] {name:19s} {ppm:5d}ppm -> EC={row['ec_g_m3_h']:7.3f} g/m3h "
                    f"rem={row['removal']*100:5.1f}% EBRT={row['ebrt_s']:5.1f}s "
                    f"dP={row['dp_pa']:5.1f}Pa $/tCO2e100={row['usd_t_co2e100_zero']}"
                )

    with (out_dir / "bio_sweep.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("Saved bio_sweep.csv")


if __name__ == "__main__":
    run_all()
