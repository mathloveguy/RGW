"""Global ultra-dilute methane source-concentration ladder, abatement supply curve,
and idealized climate / ozone co-benefit ledger (2 ppm to 10,000 ppm CH4).

Reads outputs from:
  - results/rco_sweep.csv (1D unsteady RCO/RTO PDE)
  - results/bio_sweep.csv (aqueous 5GB1C, PDMS TPPB, passive biocover, upland)
  - results/thermo_fan_bounds.csv (minimum separation & fan-power bounds)
  - results/zeolite_iast.csv (competitive IAST Silicalite-1/ZSM-5)
  - results/photonic_cl_bounds.csv (solar UV & Cl-radical competition)

All global bin emissions are explicitly modeled/anchored estimates from public
literature (IEA Global Methane Tracker, US EPA CMOP, Gong/Xiao/Cheng 2026 China
VAM review cited in projects/global-methane/CHINA.md, livestock barn studies,
and landfill inventories), NOT measured shaft-by-shaft national audits.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from common import (
    CH4_BURDEN_MT,
    CH4_EQ_WARMING_PER_MT_YR,
    CH4_PERTURB_TAU_YR,
    CLIMATE_FAST_TAU_YR,
    GMA_CROPS_T_PER_MT,
    GMA_DEATHS_PER_MT,
    GMA_MAIZE_T_PER_MT,
    GMA_RICE_T_PER_MT,
    GMA_SOY_T_PER_MT,
    GMA_WHEAT_T_PER_MT,
    cost_per_t_co2e,
)


@dataclass(frozen=True)
class SourceBin:
    bin_id: str
    sector: str
    region: str
    ppm_rep: float
    ppm_range: str
    em_mt_ch4_yr: float  # estimated annual CH4 flux in this concentration bin
    fossil: bool
    capturable_frac: float  # fraction realistically routed through duct/cover
    source_basis: str


# Global dilute CH4 source-concentration inventory (56.48 Mt CH4/yr point/ducted
# + 50 Mt/yr hypothetical atmospheric AMR benchmark; modeled bins)
SOURCE_BINS: list[SourceBin] = [
    # --- Underground Coal Mine VAM (China ~10.0 Mt/yr VAM anchored to Gong et al. 2026
    # 14.9 Gm3 * 0.67 kg/m3 = 9.98 Mt CH4/yr; RoW underground VAM ~8.0 Mt/yr) ---
    SourceBin("VAM_CN_RICH", "Coal VAM", "China", 5000, "4,000-10,000", 0.59, True, 0.90,
              "Gong et al. 2026 0.882 Gm3 (~0.59 Mt) near-autothermal/blendable share"),
    SourceBin("VAM_CN_MID", "Coal VAM", "China", 2500, "2,000-4,000", 1.80, True, 0.85,
              "Modeled Shanxi/national shaft tail above conventional RTO 0.25% floor"),
    SourceBin("VAM_CN_LEAN", "Coal VAM", "China", 1500, "1,000-2,000", 3.60, True, 0.85,
              "Modeled lean shaft bulk (Creedy/Shanxi survey, majority sub-0.25% CH4)"),
    SourceBin("VAM_CN_ULEAN", "Coal VAM", "China", 800, "500-1,000", 3.99, True, 0.80,
              "Modeled ultra-lean shafts (0.05-0.12% CH4, remainder of 9.98 Mt VAM)"),
    SourceBin("VAM_ROW_RICH", "Coal VAM", "Rest of World", 5000, "4,000-10,000", 1.20, True, 0.88,
              "Australia/US/Russia/Poland gassy longwall shafts (modeled split)"),
    SourceBin("VAM_ROW_MID", "Coal VAM", "Rest of World", 2500, "2,000-4,000", 2.00, True, 0.85,
              "IEA/EPA underground VAM mid-concentration bin (modeled split)"),
    SourceBin("VAM_ROW_LEAN", "Coal VAM", "Rest of World", 1500, "1,000-2,000", 2.80, True, 0.80,
              "IEA/EPA underground VAM lean bin (modeled split)"),
    SourceBin("VAM_ROW_ULEAN", "Coal VAM", "Rest of World", 800, "500-1,000", 2.00, True, 0.75,
              "IEA/EPA underground VAM ultra-lean bin (modeled split)"),
    # --- Abandoned Mine / Landfill Surface & Passive Vents ---
    SourceBin("LF_HOTSPOT", "Landfill", "Global", 5000, "2,000-10,000", 5.50, False, 0.65,
              "Uncaptured LFG hotspots/passive vents/edge zones (modeled ~15% of LF)"),
    SourceBin("LF_DIFFUSE_MID", "Landfill", "Global", 1500, "500-2,000", 8.00, False, 0.50,
              "Weak-suction cover / passive biofilter candidate vents (modeled)"),
    # --- Wastewater Aeration & Enclosed Manure Headspaces ---
    SourceBin("WW_MANURE_MID", "WW & Manure", "Global", 1500, "500-3,000", 4.50, False, 0.60,
              "Covered slurry tanks, digestate lagoons, industrial WW vents (modeled)"),
    SourceBin("WW_MANURE_LEAN", "WW & Manure", "Global", 500, "200-800", 5.50, False, 0.55,
              "Wastewater aeration basins & partially covered manure storage (modeled)"),
    # --- Mechanically Ventilated Livestock Barns (Dairy / Swine / Beef indoor) ---
    SourceBin("BARN_WINTER", "Livestock Barns", "Global", 200, "100-350", 3.50, False, 0.75,
              "Winter low-ventilation mechanically exhausted dairy/swine barns (modeled)"),
    SourceBin("BARN_ANNUAL", "Livestock Barns", "Global", 50, "20-100", 11.50, False, 0.70,
              "High-airflow summer/annual dairy & swine barn exhaust (modeled)"),
    # --- Ambient / Atmospheric Reference ---
    SourceBin("ATMOS_BG", "Atmosphere", "Global", 2, "1.93 ppm", 50.00, False, 1.00,
              "Hypothetical 50 Mt/yr atmospheric methane removal (AMR) benchmark"),
]


def _load_csv_float(path: Path) -> list[dict]:
    with path.open() as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        d = {}
        for k, v in r.items():
            try:
                d[k] = float(v)
            except ValueError:
                d[k] = v
        out.append(d)
    return out


def _interp_cost(rows: list[dict], tech_key: str, tech_val: str, target_ppm: float, col: str) -> float:
    sub = sorted(
        [r for r in rows if r[tech_key] == tech_val],
        key=lambda x: float(x["ppm_ch4"]),
    )
    if not sub:
        return math.inf
    # Nearest or log-linear interpolation between valid finite points
    xs, ys = [], []
    for r in sub:
        v = r[col]
        if isinstance(v, (int, float)) and math.isfinite(v):
            xs.append(math.log10(float(r["ppm_ch4"])))
            ys.append(float(v))
    if not xs:
        return math.inf
    tx = math.log10(target_ppm)
    if tx <= xs[0]:
        return ys[0] if abs(tx - xs[0]) < 0.15 else math.inf
    if tx >= xs[-1]:
        return ys[-1]
    return float(np.interp(tx, xs, ys))


def simulate_warming_trajectory(
    cut_mt_yr: float,
    start_yr: int = 2027,
    full_yr: int = 2037,
    end_yr: int = 2060,
) -> tuple[float, float, float]:
    """Idealized 2-box linear pulse-response atmospheric CH4 -> warming ODE.

    Exact discrete step (dt = 0.25 yr):
      dB/dt = -E_cut(t) - B / tau_p      (perturbation burden, Mt CH4)
      dT/dt = (T_eq_target(B) - T) / tau_climate
    where T_eq_target(B) = (B / (cut_mt_yr * tau_p)) * (cut_mt_yr * CH4_EQ_WARMING_PER_MT_YR)
                         = B * (CH4_EQ_WARMING_PER_MT_YR / tau_p).
    Returns (dB_2060_mt, dT_2045_C, dT_2060_C). Note: idealized physical sensitivity only!
    """
    dt = 0.25
    years = np.arange(start_yr, end_yr + dt, dt)
    B = 0.0  # negative Mt CH4 burden perturbation
    T = 0.0  # negative K warming perturbation
    dT_2045 = 0.0
    dT_2060 = 0.0
    coeff_T = CH4_EQ_WARMING_PER_MT_YR / CH4_PERTURB_TAU_YR

    for yr in years:
        if yr <= full_yr:
            e_cut = cut_mt_yr * (yr - start_yr) / max(full_yr - start_yr, 1e-6)
        else:
            e_cut = cut_mt_yr
        # Exact exponential integrator for B over dt
        decay_b = math.exp(-dt / CH4_PERTURB_TAU_YR)
        B = B * decay_b - e_cut * CH4_PERTURB_TAU_YR * (1.0 - decay_b)
        T_eq = -B * coeff_T  # positive magnitude of avoided warming
        decay_t = math.exp(-dt / CLIMATE_FAST_TAU_YR)
        T = T * decay_t + T_eq * (1.0 - decay_t)
        if abs(yr - 2045.0) < 0.13:
            dT_2045 = T
        if abs(yr - 2060.0) < 0.13:
            dT_2060 = T
    return -B, dT_2045, dT_2060


def run_all() -> None:
    res_dir = Path(__file__).parent / "results"
    rco_rows = _load_csv_float(res_dir / "rco_sweep.csv")
    bio_rows = _load_csv_float(res_dir / "bio_sweep.csv")
    photo_rows = _load_csv_float(res_dir / "photonic_cl_bounds.csv")

    # 1. Unified best-technology cost ladder across 2 - 10,000 ppm
    concs_ppm = [2, 50, 200, 500, 800, 1000, 1500, 2000, 2500, 3000, 4000, 5000, 7500, 10000]
    ladder_rows = []
    for ppm in concs_ppm:
        cands = []
        for arch in ("RTO_2BED_PACKED", "RTO_3BED_MONO", "RCO_100CPSI_PD", "RCO_40CPSI_ULD"):
            c0 = _interp_cost(rco_rows, "arch", arch, ppm, "usd_t_co2e100_zero")
            c200 = _interp_cost(rco_rows, "arch", arch, ppm, "usd_t_co2e100_200")
            c20 = _interp_cost(rco_rows, "arch", arch, ppm, "usd_t_co2e20_zero")
            if math.isfinite(c0):
                cands.append((c0, c200, c20, arch))
        for btech in ("BIOFILTER_AQ_5GB1C", "TPPB_PDMS_5GB1C", "TPPB_PDMS_OILFILM", "HIGH_AFF_UPLAND"):
            c0 = _interp_cost(bio_rows, "tech", btech, ppm, "usd_t_co2e100_zero")
            c200 = _interp_cost(bio_rows, "tech", btech, ppm, "usd_t_co2e100_200")
            c20 = _interp_cost(bio_rows, "tech", btech, ppm, "usd_t_co2e20_zero")
            if math.isfinite(c0):
                cands.append((c0, c200, c20, btech))
        # Separate photon-only Cl-radical theoretical bound (NOT included in real-tech cands!)
        c_cl_bound = (
            _interp_cost(photo_rows, "pathway", "CL_RADICAL_CHAIN1_AQY50", ppm, "led_usd_tco2e100_zero")
            if ppm <= 500
            else math.inf
        )

        cands.sort(key=lambda x: x[0])
        best_c0, best_c200, best_c20, best_tech = cands[0]
        # Second-best distinct family (bio vs thermal/cat)
        best_bio = min([c for c in cands if c[3].startswith(("BIO", "TPPB", "HIGH"))], key=lambda x: x[0], default=(math.inf, math.inf, math.inf, "none"))
        best_rco = min([c for c in cands if c[3].startswith(("RTO", "RCO"))], key=lambda x: x[0], default=(math.inf, math.inf, math.inf, "none"))

        ladder_rows.append(
            {
                "ppm_ch4": ppm,
                "y_ch4_pct": round(ppm / 1e4, 4),
                "winner_zero_ef": best_tech,
                "best_usd_tco2e100_zero": round(best_c0, 2),
                "best_usd_tco2e100_200": round(best_c200, 2) if math.isfinite(best_c200) else "inf",
                "best_usd_tco2e20_zero": round(best_c20, 2),
                "best_rco_tech": best_rco[3],
                "best_rco_usd_tco2e100": round(best_rco[0], 2) if math.isfinite(best_rco[0]) else "inf",
                "best_bio_tech": best_bio[3],
                "best_bio_usd_tco2e100": round(best_bio[0], 2) if math.isfinite(best_bio[0]) else "inf",
                "bio_beats_rco": best_bio[0] < best_rco[0],
                "photon_only_cl_bound_usd_tco2e100": round(c_cl_bound, 2) if math.isfinite(c_cl_bound) else "",
            }
        )
        print(
            f"[LADDER] {ppm:5d}ppm -> {best_tech:22s} ${best_c0:7.2f}/tCO2e100 "
            f"(RCO={best_rco[0] if math.isfinite(best_rco[0]) else -1:7.2f} | "
            f"BIO={best_bio[0] if math.isfinite(best_bio[0]) else -1:7.2f})"
        )

    with (res_dir / "concentration_ladder.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ladder_rows[0].keys()))
        w.writeheader()
        w.writerows(ladder_rows)

    # 2. Map every global source bin against winner cost & climate impact
    bin_rows = []
    for sb in SOURCE_BINS:
        cands = []
        for arch in ("RTO_2BED_PACKED", "RTO_3BED_MONO", "RCO_100CPSI_PD", "RCO_40CPSI_ULD"):
            c0 = _interp_cost(rco_rows, "arch", arch, sb.ppm_rep, "usd_t_co2e100_zero")
            c200 = _interp_cost(rco_rows, "arch", arch, sb.ppm_rep, "usd_t_co2e100_200")
            if math.isfinite(c0):
                cands.append((c0, c200, arch))
        for btech in ("BIOFILTER_AQ_5GB1C", "TPPB_PDMS_5GB1C", "TPPB_PDMS_OILFILM", "HIGH_AFF_UPLAND"):
            c0 = _interp_cost(bio_rows, "tech", btech, sb.ppm_rep, "usd_t_co2e100_zero")
            c200 = _interp_cost(bio_rows, "tech", btech, sb.ppm_rep, "usd_t_co2e100_200")
            if math.isfinite(c0):
                cands.append((c0, c200, btech))
        # Exclude photon-only Cl-radical theoretical bound from real-tech MACC bins!

        cands.sort(key=lambda x: x[0])
        c0, c200, winner = cands[0]
        # Conventional RTO baseline cost for unlocking comparison
        c_rto = _interp_cost(rco_rows, "arch", "RTO_2BED_PACKED", sb.ppm_rep, "usd_t_co2e100_zero")
        # Look up actual winning technology removal / net destruction efficiency
        eff_win = 0.96
        if winner.startswith(("RTO", "RCO")):
            eff_win = _interp_cost(rco_rows, "arch", winner, sb.ppm_rep, "eta_net")
        elif winner.startswith(("BIO", "TPPB", "HIGH")):
            eff_win = _interp_cost(bio_rows, "tech", winner, sb.ppm_rep, "removal")
        if not math.isfinite(eff_win) or eff_win <= 0.0:
            eff_win = 0.80
        net_mt = sb.em_mt_ch4_yr * sb.capturable_frac * eff_win
        bin_rows.append(
            {
                "bin_id": sb.bin_id,
                "sector": sb.sector,
                "region": sb.region,
                "ppm_rep": sb.ppm_rep,
                "ppm_range": sb.ppm_range,
                "em_mt_ch4_yr": sb.em_mt_ch4_yr,
                "winner_eff": round(eff_win, 4),
                "net_abatable_mt_yr": round(net_mt, 3),
                "best_tech": winner,
                "usd_tco2e100_zero": round(c0, 2),
                "usd_tco2e100_200": round(c200, 2) if math.isfinite(c200) else "inf",
                "rto_2bed_usd_tco2e100": round(c_rto, 2) if math.isfinite(c_rto) else "inf",
                "source_basis": sb.source_basis,
            }
        )

    with (res_dir / "global_source_bins.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bin_rows[0].keys()))
        w.writeheader()
        w.writerows(bin_rows)

    # 3. Cumulative MACC & climate/ozone co-benefit table across carbon prices
    price_tiers = [10, 20, 35, 50, 100, 200, 500, 1500]
    macc_rows = []
    for p_cap in price_tiers:
        # Exclude hypothetical 50 Mt atmospheric bin from ducted totals
        sel = [b for b in bin_rows if b["bin_id"] != "ATMOS_BG" and b["usd_tco2e100_zero"] <= p_cap]
        tot_mt = sum(b["net_abatable_mt_yr"] for b in sel)
        cn_vam_mt = sum(b["net_abatable_mt_yr"] for b in sel if b["bin_id"].startswith("VAM_CN"))
        dB60, dT45, dT60 = simulate_warming_trajectory(tot_mt)
        macc_rows.append(
            {
                "max_usd_tco2e100": p_cap,
                "n_bins_unlocked": len(sel),
                "total_mt_ch4_yr": round(tot_mt, 2),
                "china_vam_mt_ch4_yr": round(cn_vam_mt, 2),
                "gt_co2e100_yr": round(tot_mt * 0.027057, 3),
                "gt_co2e20_yr": round(tot_mt * 0.079757, 3),
                "burden_drop_2060_mt": round(dB60, 1),
                "avoided_warming_2045_c": round(dT45, 4),
                "avoided_warming_2060_c": round(dT60, 4),
                "avoided_o3_deaths_yr": round(tot_mt * GMA_DEATHS_PER_MT, 0),
                "avoided_crop_loss_kt_yr": round(tot_mt * GMA_CROPS_T_PER_MT / 1000.0, 0),
            }
        )
        print(
            f"[MACC <=${p_cap:4d}/t] Mt_CH4={tot_mt:5.2f} (CN_VAM={cn_vam_mt:4.2f}) | "
            f"dT_2045={dT45:.4f}C dT_2060={dT60:.4f}C | "
            f"O3_deaths={tot_mt*GMA_DEATHS_PER_MT:,.0f}/yr crops={tot_mt*GMA_CROPS_T_PER_MT/1e3:,.0f} kt/yr"
        )

    with (res_dir / "global_macc_climate.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(macc_rows[0].keys()))
        w.writeheader()
        w.writerows(macc_rows)

    print("Saved concentration_ladder.csv, global_source_bins.csv, global_macc_climate.csv")


if __name__ == "__main__":
    run_all()
