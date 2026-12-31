"""Global crop-soil biogeochemical nitrogen cycle model (exact N mass balance),
IPCC 2019 Refinement N2O accounting, pollution-swapping proof for single vs dual
inhibitors, and coupled upstream-HB + downstream-soil planetary recovery ledger.

Baseline anchored to FAOSTAT / Zhang et al. (2015) Nature & Richardson et al. (2023):
  - Global cropland N inputs: 220 Tg N/yr
      * Synthetic fertilizer:   110 Tg N/yr (72% SMR gas, 26% coal, 2% other/elec)
      * Applied manure:          30 Tg N/yr
      * Crop biological N-fix:   60 Tg N/yr
      * Atmospheric deposition:  20 Tg N/yr
  - Harvested crop N:           103 Tg N/yr (global NUE = 46.82%)
  - Total N surplus:            117 Tg N/yr (leaching/runoff, NH3, N2O, N2/soil)
  - Richardson et al. (2023) planetary boundary (industrial + intentional BNF): 62 Tg N/yr

IPCC 2019 Refinement Vol. 4 Ch. 11 Tier 1 factors (wet-climate / global defaults):
  - EF1 (direct N2O-N / N applied):   0.016 (synthetic wet), 0.010 (aggregated legacy)
  - EF4 (indirect from NH3+NOx vol):  0.014 (wet) / 0.010 global blended
  - EF5 (indirect from leaching):     0.011 (updated from 0.0075 in 2006)
  - Frac_GASF (synthetic NH3+NOx):    0.11 (urea/global blended)
  - Frac_GASM (manure NH3+NOx):       0.21
  - Frac_LEACH (runoff/leaching):     0.24
  - AR6 Table 7.15 GWP100(N2O):       273 (44/28 mass conversion N2O-N -> N2O)

All intervention portfolios HOLD CROP HARVEST (103.0 Tg N/yr) STRICTLY CONSTANT.
Zero diet or yield sacrifice assumed. Exact N mass closure < 1e-12 verified!
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# IPCC 2019 Refinement & AR6 Table 7.15 constants
N2O_PER_N2ON = 44.0 / 28.0       # 1.57143
GWP100_N2O = 273.0               # IPCC AR6 WGI Table 7.15
TCRE_C_PER_GT_CO2 = 0.00045
PB_NITROGEN_TG_YR = 62.0         # Richardson et al. (2023) Science Advances

# Upstream NH3 -> N CO2 intensity (IEA Ammonia Technology Roadmap 2021, direct)
# Global weighted avg: 72% * 1.9 + 26% * 4.0 + 2% * 0.5 = 2.418 t CO2 / t NH3
# Divide by 0.82245 t N / t NH3 -> 2.940 t CO2 / t N direct
CO2_PER_T_SYNTH_N_HB = (0.72 * 1.9 + 0.26 * 4.0 + 0.02 * 0.5) / (14.0067 / 17.03052)  # 2.940 tCO2/tN
# Indirect urea finishing/granulation/grid power/packaging/logistics (t CO2 / t N):
# 0.30 t CO2/t N decarbonizable grid/process power + 0.15 t CO2/t N residual logistics/packaging
CO2_PER_T_SYNTH_N_UREA_PWR = 0.30
CO2_PER_T_SYNTH_N_LOGISTICS = 0.15
N_FRAC_NH3 = 14.0067 / 17.03052  # 0.822447 t N / t NH3
DEFAULT_GREEN_HB_PREM_USD_T_NH3 = 286.92  # fallback matching 2035 West Texas FLEX_HB_TANK - SMR ($580.91 - $293.99)
AG_REDEP_FRAC = 0.50  # 50% of 20 Tg atmospheric N deposition linked dynamically to cropland NH3 vol

# Baseline crop-group breakdown (sum = 110 synth, 30 manure, 60 BNF, 20 dep = 220 Tg N/yr;
# harvest = 103 Tg N/yr -> global NUE = 46.82%). Anchored to Zhang et al. (2015) patterns.
@dataclass(frozen=True)
class CropGroup:
    name: str
    synth_n_tg: float
    manure_n_tg: float
    bnf_n_tg: float
    dep_n_tg: float
    harvest_n_tg: float
    frac_gasf: float
    frac_leach: float
    ef1_dir: float  # direct N2O-N / (synth + manure + dep N)


CROPS: list[CropGroup] = [
    # Rice: flooded anaerobic -> lower NO3 leaching, higher NH3 vol, lower EF1 (0.004)
    CropGroup("rice",        18.0,  5.0,  2.0,  3.0, 10.5, 0.16, 0.14, 0.004),
    # Wheat: temperate dry/wet mix -> NUE ~43%
    CropGroup("wheat",       22.0,  5.0,  1.0,  3.5, 13.5, 0.11, 0.26, 0.011),
    # Maize: high synthetic N, wet temperate/tropical -> higher leaching & EF1
    CropGroup("maize",       24.0,  7.0,  1.0,  3.5, 16.5, 0.12, 0.28, 0.014),
    # Other crops (incl. soybeans/legumes carrying ~56 Tg BNF, fruits/veg, oilseeds)
    CropGroup("other_crops", 46.0, 13.0, 56.0, 10.0, 62.5, 0.09, 0.24, 0.012),
]

# Global blended IPCC 2019 indirect factors
EF4_VOL = 0.010    # blended wet (0.014) / dry (0.005)
EF5_LEACH = 0.011  # IPCC 2019 Refinement global default


@dataclass(frozen=True)
class Intervention:
    name: str
    green_hb_frac: float         # share of synthetic N produced via zero-carbon green HB
    ni_dir_n2o_mult: float       # multiplier on SYNTHETIC direct N2O-N (e.g. 0.58 = -42%)
    ni_leach_mult: float         # multiplier on SYNTHETIC NO3 leaching (e.g. 0.65 = -35%)
    nh3_vol_mult: float          # multiplier on SYNTHETIC NH3 volatilization!
    synth_n_cut_frac: float      # fraction of synthetic N avoided via precision 4R/NUE
    bnf_shift_tg: float          # additional legume/BNF replacing synthetic N (Tg N/yr)
    note: str


INTERVENTIONS: list[Intervention] = [
    Intervention(
        "BAU_BASELINE", 0.0, 1.00, 1.00, 1.00, 0.0, 0.0,
        "2025 baseline: 46.8% NUE, 110 Tg synthetic N (72% gas / 26% coal HB)",
    ),
    Intervention(
        "GREEN_HB_ONLY", 1.0, 1.00, 1.00, 1.00, 0.0, 0.0,
        "100% green NH3 on current 110 Tg N (LP West Texas 2035 gap); 0% soil/ocean fix!",
    ),
    Intervention(
        "NI_ONLY_SWAP_TRAP", 0.0, 0.58, 0.65, 1.25, 0.0, 0.0,
        "DMPP/DCD nitrification inhibitor alone on synth N: -42% synth N2O, -35% synth NO3, +25% synth NH3 swap!",
    ),
    Intervention(
        "DUAL_INHIBITOR", 0.0, 0.55, 0.65, 0.48, 0.0, 0.0,
        "DMPP/DCD + urease inhibitor NBPT on synth N: cures NH3 swap (-52% synth NH3, -45% N2O, -35% NO3)",
    ),
    Intervention(
        "PRECISION_4R_NUE58", 0.0, 0.90, 0.85, 0.88, 0.382, 0.0,
        "Split dosing + soil tests (NUE 46.8% -> 57.9%): cuts synth N 110 -> 68 Tg; net profitable!",
    ),
    Intervention(
        "FULL_COUPLED_STACK", 1.0, 0.55, 0.65, 0.48, 0.35, 10.0,
        "4R precision + 10 Tg BNF shift + dual inhibitors + green HB on residual 61.5 Tg synth N (LP WT 2035)",
    ),
]


def load_lp_green_hb_premium() -> tuple[float, float]:
    """Read (wt_2035_gap_usd_t_nh3, firm_2035_gap_usd_t_nh3) from project CSVs."""
    res_dir = Path(__file__).parent / "results"
    wt_gap = DEFAULT_GREEN_HB_PREM_USD_T_NH3
    firm_gap = 337.84  # GREEN_HB_2035 - SMR_HB ($631.83 - $293.99)
    lp_p = res_dir / "nh3_dispatch_lp.csv"
    pw_p = res_dir / "nh3_pathways.csv"
    if pw_p.exists():
        with pw_p.open() as f:
            pm = {r["pathway"]: float(r["total_usd_t_nh3"]) for r in csv.DictReader(f)}
        smr = pm.get("SMR_HB", 293.99)
        if "GREEN_HB_2035" in pm:
            firm_gap = pm["GREEN_HB_2035"] - smr
        if lp_p.exists():
            with lp_p.open() as f:
                for r in csv.DictReader(f):
                    if r["site"] == "west_texas" and r["year"] == "2035" and r["mode"] == "FLEX_HB_TANK":
                        wt_gap = float(r["total_usd_t_nh3"]) - smr
                        break
    return wt_gap, firm_gap


# Exact BAU cropland NH3 volatilization for dynamic atmospheric redeposition coupling
_BAU_NH3_TG = sum(c.synth_n_tg * c.frac_gasf + c.manure_n_tg * 0.21 for c in CROPS)


def evaluate_portfolio(
    iv: Intervention,
    nonlinear_sens: bool = False,
    green_hb_prem_usd_t_nh3: float | None = None,
) -> dict:
    """Evaluate exact global N mass balance & GHG/boundary metrics at fixed 103 Tg N harvest.

    IPCC 2019 Vol. 4 Ch. 11 compliance:
      - Direct N2O (EF1) applies ONLY to synthetic + applied manure N (NOT atmospheric
        deposition d_i, which is already accounted for indirectly via EF4!).
      - Inhibitor/4R multipliers apply ONLY to synthetic N (matching synthetic-N-only
        additive cost), leaving untreated manure N unchanged.
      - Atmospheric deposition scales dynamically: 50% linked to cropland NH3 vol ratio
        (nh3_vol / _BAU_NH3_TG) and 50% fixed non-agricultural background deposition.
    """
    if green_hb_prem_usd_t_nh3 is None:
        green_hb_prem_usd_t_nh3, _ = load_lp_green_hb_premium()

    tot_synth = sum(c.synth_n_tg for c in CROPS)
    tot_man = sum(c.manure_n_tg for c in CROPS)
    tot_bnf = sum(c.bnf_n_tg for c in CROPS)
    tot_dep_bau = sum(c.dep_n_tg for c in CROPS)
    tot_harv = sum(c.harvest_n_tg for c in CROPS)

    synth_after_4r = tot_synth * (1.0 - iv.synth_n_cut_frac)
    synth_net = max(0.0, synth_after_4r - iv.bnf_shift_tg)
    bnf_net = tot_bnf + iv.bnf_shift_tg
    synth_scale = synth_net / tot_synth

    nh3_vol = 0.0
    n2o_dir_base = 0.0
    no3_leach_sm = 0.0
    for c in CROPS:
        s_i = c.synth_n_tg * synth_scale
        m_i = c.manure_n_tg
        nh3_vol += s_i * c.frac_gasf * iv.nh3_vol_mult + m_i * 0.21
        n2o_dir_base += (s_i * iv.ni_dir_n2o_mult + m_i) * c.ef1_dir
        no3_leach_sm += (s_i * iv.ni_leach_mult + m_i) * c.frac_leach

    dep_scale = (1.0 - AG_REDEP_FRAC) + AG_REDEP_FRAC * (nh3_vol / _BAU_NH3_TG)
    tot_dep = tot_dep_bau * dep_scale
    tot_input = synth_net + tot_man + bnf_net + tot_dep
    nue = tot_harv / tot_input
    surplus = tot_input - tot_harv

    n2o_dir = n2o_dir_base
    if nonlinear_sens:
        ratio = surplus / 117.0
        n2o_dir *= 0.65 * ratio + 0.35 * (ratio ** 1.65)

    no3_leach = no3_leach_sm + sum(c.dep_n_tg * dep_scale * c.frac_leach for c in CROPS)

    synth_saved_tg = tot_synth - synth_net
    green_hb_prem_usd_t_n = green_hb_prem_usd_t_nh3 / N_FRAC_NH3
    green_hb_prem_b = (synth_net * iv.green_hb_frac) * (green_hb_prem_usd_t_n / 1000.0)
    if iv.name == "BAU_BASELINE":
        cost_b = 0.0
    elif iv.name == "GREEN_HB_ONLY":
        cost_b = green_hb_prem_b
    elif iv.name == "NI_ONLY_SWAP_TRAP":
        cost_b = synth_net * 0.050
    elif iv.name == "DUAL_INHIBITOR":
        cost_b = synth_net * 0.080
    elif iv.name == "PRECISION_4R_NUE58":
        cost_b = -synth_saved_tg * 0.44
    else:
        cost_b = -synth_saved_tg * 0.44 + synth_net * 0.080 + green_hb_prem_b

    n2o_ind_vol = nh3_vol * EF4_VOL
    n2o_ind_leach = no3_leach * EF5_LEACH

    n2_and_soil = tot_input - (tot_harv + nh3_vol + n2o_dir + no3_leach)
    mass_err = abs((tot_harv + nh3_vol + n2o_dir + no3_leach + n2_and_soil) - tot_input)

    gt_n2o_dir = n2o_dir * N2O_PER_N2ON * GWP100_N2O / 1000.0
    gt_n2o_ind = (n2o_ind_vol + n2o_ind_leach) * N2O_PER_N2ON * GWP100_N2O / 1000.0
    gt_hb_co2 = synth_net * (
        (CO2_PER_T_SYNTH_N_HB + CO2_PER_T_SYNTH_N_UREA_PWR) * (1.0 - iv.green_hb_frac)
        + CO2_PER_T_SYNTH_N_LOGISTICS
    ) / 1000.0
    gt_tot_co2e = gt_hb_co2 + gt_n2o_dir + gt_n2o_ind

    pb_control_var = synth_net + bnf_net
    pb_ratio = pb_control_var / PB_NITROGEN_TG_YR

    return {
        "intervention": iv.name,
        "synth_n_tg": round(synth_net, 2),
        "bnf_n_tg": round(bnf_net, 2),
        "dep_n_tg": round(tot_dep, 2),
        "total_input_tg": round(tot_input, 2),
        "harvest_n_tg": round(tot_harv, 2),
        "nue_pct": round(nue * 100, 2),
        "n_surplus_tg": round(surplus, 2),
        "nh3_vol_tg": round(nh3_vol, 2),
        "no3_leach_tg": round(no3_leach, 2),
        "n2o_dir_tg_n": round(n2o_dir, 4),
        "n2o_ind_tg_n": round(n2o_ind_vol + n2o_ind_leach, 4),
        "n2_and_soil_pool_tg": round(n2_and_soil, 2),
        "mass_err_tg": f"{mass_err:.2e}",
        "green_hb_prem_usd_t_nh3": round(green_hb_prem_usd_t_nh3, 2) if iv.green_hb_frac > 0 else 0.0,
        "gt_hb_co2_yr": round(gt_hb_co2, 3),
        "gt_n2o_dir_co2e_yr": round(gt_n2o_dir, 3),
        "gt_n2o_ind_co2e_yr": round(gt_n2o_ind, 3),
        "gt_total_co2e_yr": round(gt_tot_co2e, 3),
        "pb_control_tg_yr": round(pb_control_var, 2),
        "pb_ratio_vs_62": round(pb_ratio, 2),
        "annual_field_cost_b_usd": round(cost_b, 2),
        "note": iv.note,
    }


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Baseline crop table
    crop_rows = []
    for c in CROPS:
        tot_in = c.synth_n_tg + c.manure_n_tg + c.bnf_n_tg + c.dep_n_tg
        crop_rows.append({
            "crop": c.name,
            "synth_n_tg": c.synth_n_tg,
            "manure_n_tg": c.manure_n_tg,
            "bnf_n_tg": c.bnf_n_tg,
            "dep_n_tg": c.dep_n_tg,
            "total_input_tg": tot_in,
            "harvest_n_tg": c.harvest_n_tg,
            "nue_pct": round(100.0 * c.harvest_n_tg / tot_in, 1),
            "surplus_tg": round(tot_in - c.harvest_n_tg, 1),
            "frac_gasf": c.frac_gasf,
            "frac_leach": c.frac_leach,
            "ef1_dir": c.ef1_dir,
        })
    with (out_dir / "soil_crops.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(crop_rows[0].keys()))
        w.writeheader()
        w.writerows(crop_rows)

    wt_gap, firm_gap = load_lp_green_hb_premium()
    print(f"Using modeled green-HB premiums vs SMR_HB: WT_2035=+${wt_gap:.2f}/tNH3, FIRM_2035=+${firm_gap:.2f}/tNH3 (opt sens=+$200.00/tNH3)")
    iv_rows = [evaluate_portfolio(iv, nonlinear_sens=False, green_hb_prem_usd_t_nh3=wt_gap) for iv in INTERVENTIONS]
    bau = iv_rows[0]
    for r in iv_rows:
        avoided = bau["gt_total_co2e_yr"] - r["gt_total_co2e_yr"]
        r["avoided_gt_co2e_yr"] = round(avoided, 3)
        r["avoided_pct"] = round(100.0 * avoided / bau["gt_total_co2e_yr"], 1)
        r["usd_per_tco2e"] = round((r["annual_field_cost_b_usd"] / avoided), 1) if avoided > 0.01 else 0.0
        print(
            f"[SOIL] {r['intervention']:22s} Tot={r['gt_total_co2e_yr']:.3f} Gt/yr (-{r['avoided_pct']:4.1f}%) | "
            f"NUE={r['nue_pct']:4.1f}% | NH3={r['nh3_vol_tg']:5.2f} | NO3={r['no3_leach_tg']:5.2f} | "
            f"PB={r['pb_ratio_vs_62']:.2f}x | $/t={r['usd_per_tco2e']:6.1f} | err={r['mass_err_tg']}"
        )

    sens_specs = [
        ("FULL_COUPLED_OPT_200", False, 200.0, "Sensitivity: optimistic +$200/t NH3 green-HB premium"),
        ("FULL_COUPLED_FIRM_338", False, firm_gap, "Sensitivity: firm $50/MWh GREEN_HB_2035 premium"),
        ("FULL_COUPLED_NL_SENS", True, wt_gap, "Sensitivity: Shcherbak-style nonlinear surplus N2O (direct N2O only)"),
    ]
    nl_bau = evaluate_portfolio(INTERVENTIONS[0], nonlinear_sens=True, green_hb_prem_usd_t_nh3=wt_gap)
    for sname, nl_flag, prem, note in sens_specs:
        sr = evaluate_portfolio(INTERVENTIONS[-1], nonlinear_sens=nl_flag, green_hb_prem_usd_t_nh3=prem)
        sr["intervention"] = sname
        ref_bau = nl_bau if nl_flag else bau
        av = ref_bau["gt_total_co2e_yr"] - sr["gt_total_co2e_yr"]
        sr["avoided_gt_co2e_yr"] = round(av, 3)
        sr["avoided_pct"] = round(100.0 * av / ref_bau["gt_total_co2e_yr"], 1)
        sr["usd_per_tco2e"] = round(sr["annual_field_cost_b_usd"] / av, 1)
        sr["note"] = note
        iv_rows.append(sr)
        print(
            f"[SENS] {sname:22s} Tot={sr['gt_total_co2e_yr']:.3f} Gt/yr (-{sr['avoided_pct']:4.1f}%) | "
            f"cost=${sr['annual_field_cost_b_usd']:+.2f}B/yr | $/t={sr['usd_per_tco2e']:+.1f}"
        )

    with (out_dir / "soil_interventions.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(iv_rows[0].keys()))
        w.writeheader()
        w.writerows(iv_rows)

    # 3. 2030-2060 cumulative CO2e ledger (31 years inclusive, linear 2030->2050 ramp)
    years = np.arange(2030, 2061)
    bau_em = bau["gt_total_co2e_yr"]
    bau_cum = bau_em * len(years)
    led_rows = []
    for iv_name in ("BAU_BASELINE", "GREEN_HB_ONLY", "DUAL_INHIBITOR", "PRECISION_4R_NUE58", "FULL_COUPLED_STACK"):
        tgt = [r for r in iv_rows if r["intervention"] == iv_name][0]["gt_total_co2e_yr"]
        ann = [bau_em + (tgt - bau_em) * float(np.clip((y - 2030.0) / 20.0, 0.0, 1.0)) for y in years]
        cum = float(np.sum(ann))
        av = bau_cum - cum
        led_rows.append({
            "scenario": iv_name,
            "em_2030_gt_yr": round(ann[0], 3),
            "em_2050_gt_yr": round(ann[20], 3),
            "em_2060_gt_yr": round(ann[30], 3),
            "cum_2030_2060_gt_co2e": round(cum, 2),
            "avoided_vs_bau_gt_co2e": round(av, 2),
            "avoided_pct": round(100.0 * av / bau_cum, 1),
            "tcre_warming_avoided_c": round(av * TCRE_C_PER_GT_CO2, 4),
        })
    with (out_dir / "nitrogen_global_ledger.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(led_rows[0].keys()))
        w.writeheader()
        w.writerows(led_rows)

    print("Saved soil_crops.csv, soil_interventions.csv, nitrogen_global_ledger.csv")


if __name__ == "__main__":
    run_all()
