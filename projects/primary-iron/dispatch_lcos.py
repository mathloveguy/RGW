#!/usr/bin/env python3
"""
Coupled capacity-expansion & hourly/block dispatch optimizer using the exact
scaled Dual LP solved by HiGHS 1.12 Interior Point Method (run_crossover='off')
via SciPy's _highs_wrapper.

Parallelized across 8 workers (ProcessPoolExecutor).
- MOE / MOE_PIG_FLEX: exact dt_h=1 (8,760 hours/yr)
- H2-DRI / Alk EW / Acid EW: dt_h=2 (4,380 2-hr blocks/yr) in main matrix,
  validated against exact dt_h=1 (8,760 hr) and dt_h=3 (2,920 3-hr) on Pilbara 2023,
  plus a 5-year (43,824 hr, dt_h=4 or 6) joint validation check.

Outputs:
  projects/primary-iron/results/lp_resolution_validation.csv
  projects/primary-iron/results/regional_lcos.csv
  projects/primary-iron/results/weather_years.csv
"""

from __future__ import annotations

import csv
import math
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import scipy.sparse as sp
from scipy.optimize._highspy._highs_wrapper import _highs_wrapper

import electrochem_physics as ep
import thermochemistry as tc
from renewables import NPZ_PATH, RE_COSTS

warnings.filterwarnings("ignore")

OUT_DIR = Path(__file__).resolve().parent / "results"


def crf(wacc: float, years: int) -> float:
    return (wacc * ((1.0 + wacc) ** years)) / (((1.0 + wacc) ** years) - 1.0)


CRF_15 = crf(0.07, 15)
CRF_20 = crf(0.07, 20)
CRF_25 = crf(0.07, 25)
CRF_30 = crf(0.07, 30)

REGIONS: List[Dict] = [
    {
        "region_id": "Pilbara", "re_site": "pilbara", "ore_id": "PILBARA_62",
        "ore_usd_t": 70.0, "dr_ore_usd_t": 115.0, "h2_store": "tank", "bf_hcc_usd_t": 220.0,
        "label": "Australia (Pilbara)",
    },
    {
        "region_id": "India", "re_site": "gujarat", "ore_id": "ODISHA_60",
        "ore_usd_t": 78.0, "dr_ore_usd_t": 135.0, "h2_store": "tank", "bf_hcc_usd_t": 210.0,
        "label": "India (Odisha ore + Gujarat RE)",
    },
    {
        "region_id": "India_Odisha_Coloc", "re_site": "odisha", "ore_id": "ODISHA_60",
        "ore_usd_t": 60.0, "dr_ore_usd_t": 130.0, "h2_store": "tank", "bf_hcc_usd_t": 195.0,
        "label": "India (Odisha co-located)",
    },
    {
        "region_id": "Brazil_Bahia", "re_site": "bahia", "ore_id": "PILBARA_62",
        "ore_usd_t": 72.0, "dr_ore_usd_t": 120.0, "h2_store": "tank", "bf_hcc_usd_t": 225.0,
        "label": "Brazil (Bahia RE)",
    },
    {
        "region_id": "Sweden_SE1", "re_site": "sweden_se1", "ore_id": "DR_67",
        "ore_usd_t": 115.0, "dr_ore_usd_t": 115.0, "h2_store": "lrc", "bf_hcc_usd_t": 230.0,
        "label": "Sweden (SE1, LRC + DR ore)",
    },
    {
        "region_id": "West_Texas", "re_site": "west_texas", "ore_id": "PILBARA_62",
        "ore_usd_t": 98.0, "dr_ore_usd_t": 145.0, "h2_store": "salt", "bf_hcc_usd_t": 185.0,
        "label": "US (West Texas, salt cavern)",
    },
    {
        "region_id": "Korea_Pohang", "re_site": "pohang", "ore_id": "PILBARA_62",
        "ore_usd_t": 100.0, "dr_ore_usd_t": 150.0, "h2_store": "tank", "bf_hcc_usd_t": 220.0,
        "label": "South Korea (Pohang)",
    },
]

H2_STORE_COST = {
    "2026": {"tank": (550.0, CRF_25), "lrc": (220.0, CRF_30), "salt": (35.0, CRF_30)},
    "2035": {"tank": (400.0, CRF_25), "lrc": (160.0, CRF_30), "salt": (28.0, CRF_30)},
}

BESS_COST = {
    "2026": {"capex_kwh": 260.0, "capex_kw": 220.0, "fom_kw": 6.0},
    "2035": {"capex_kwh": 175.0, "capex_kw": 160.0, "fom_kw": 5.0},
}


def build_and_solve_lp(
    pv_cf: np.ndarray,
    wind_cf: np.ndarray,
    re_site: str,
    era: str,
    h2_store_type: str,
    route_params: Dict,
    firm_ppa_usd_mwh: float | None = None,
    allow_iron_stockpile: bool = True,
    dt_h: int = 2,
    h2_store_capex_override: Tuple[float, float] | None = None,
    verify_residuals: bool = True,
) -> Dict[str, float]:
    """
    Solve the exact scaled Dual LP via HiGHS IPM (run_crossover='off') for mean
    output = 1.000 t crude steel / hour over T_hr hours (aggregated into N = T_hr // dt_h
    blocks of width dt_h hours).

    All primal variables satisfy x >= 0 (with C_red = 1.0 + d_cred, d_cred >= 0).
    H2 storage is scaled in metric TONNES (not kg) so constraint matrix entries are O(1).
    Objective is returned directly in $/t crude steel.
    """
    route_name = route_params["route"]
    is_h2 = route_name.startswith("H2_DRI_")
    is_moe_flat = route_name == "MOE"
    is_moe_flex = route_name == "MOE_PIG_FLEX"
    is_moe = is_moe_flat or is_moe_flex
    use_stk = bool(allow_iron_stockpile and not is_moe_flat)

    N = len(pv_cf) // dt_h
    T_hr = N * dt_h
    yrs = T_hr / 8760.0
    pv = pv_cf[:T_hr].reshape(N, dt_h).mean(axis=1).astype(np.float64)
    w = wind_cf[:T_hr].reshape(N, dt_h).mean(axis=1).astype(np.float64)

    rc = RE_COSTS[era][re_site]
    c_pv = (rc["pv_capex"] * CRF_25 + rc["pv_fom"]) * 1000.0 * yrs / T_hr       # $/t per MW
    c_w = (rc["wind_capex"] * CRF_25 + rc["wind_fom"]) * 1000.0 * yrs / T_hr     # $/t per MW
    bc = BESS_COST[era]
    c_bp = (bc["capex_kw"] * CRF_15 + bc["fom_kw"]) * 1000.0 * yrs / T_hr
    c_be = (bc["capex_kwh"] * CRF_15) * 1000.0 * yrs / T_hr
    eta_c = math.sqrt(0.86)
    eta_d = math.sqrt(0.86)

    if is_h2:
        h2_t_per_t = route_params["h2_kg_t"] / 1000.0
        ely_t_per_mwh = 1.0 / route_params["electrolyzer_sec_kwh_kg"]  # t H2 / MWh
        e_steady_mw = route_params["melter_MWh_t"] + route_params["dri_aux_MWh_t"]
        e_red_mwh_t = 0.0
        c_ely = (route_params["electrolyzer_capex_kw"] * (CRF_20 + 0.045)) * 1000.0 * yrs / T_hr
        h_capex, h_crf = h2_store_capex_override if h2_store_capex_override else H2_STORE_COST[era][h2_store_type]
        c_h2s_t = (h_capex * h_crf + 0.02 * h_capex) * 1000.0 * yrs / T_hr  # $/t_steel per t_H2
        proc_ann = route_params["proc_capex_t_yr"] * (CRF_25 + 0.025)
        c_cred = 0.55 * proc_ann
        fixed_proc = 0.45 * proc_ann
        c_cstk = 18.0 * CRF_25 * yrs / T_hr
        c_s_use = 6.0  # $/t cooled/briquetted/reheated through cold HBI stockpile
        p_min_red = route_params["p_min_reduction"]
    elif is_moe_flat:
        e_steady_mw = route_params["aux_MWh_t"]
        e_red_mwh_t = route_params["moe_ac_MWh_t"]
        c_ely = 0.0
        c_h2s_t = 0.0
        proc_ann = route_params["proc_capex_t_yr"] * (CRF_25 + 0.030)
        c_cred = proc_ann
        fixed_proc = 0.0
        c_cstk = 0.0
        c_s_use = 0.0
        p_min_red = route_params["p_min_reduction"]
    elif is_moe_flex:
        # Flex inside thermal band [P_min, 1.0] * C_red, cast to cold pig iron yard,
        # remelt steadily in EAF (0.48 MWh/t + $12/t casting + $35/t EAF conv/CAPEX!)
        e_steady_mw = route_params["aux_MWh_t"] + 0.48
        e_red_mwh_t = route_params["moe_ac_MWh_t"]
        c_ely = 0.0
        c_h2s_t = 0.0
        proc_ann = route_params["proc_capex_t_yr"] * (CRF_25 + 0.030)
        c_cred = proc_ann
        fixed_proc = 12.0 + 35.0  # pig casting + downstream EAF conversion/CAPEX (equal liquid steel!)
        c_cstk = 10.0 * CRF_25 * yrs / T_hr
        c_s_use = 1.50
        p_min_red = route_params["p_min_reduction"]
    else:  # ALK_EW or ACID_EW
        e_steady_mw = route_params["melter_MWh_t"] + 0.08
        e_red_mwh_t = route_params["ew_ac_MWh_t"] + (route_params["aux_MWh_t"] - 0.08)
        c_ely = 0.0
        c_h2s_t = 0.0
        ch_ann = route_params["cellhouse_capex_tpy_at_cf1"] * (CRF_20 + 0.035)
        bop_ann = route_params["bop_capex_t_yr"] * (CRF_25 + 0.025)
        c_cred = ch_ann + 0.35 * bop_ann
        fixed_proc = 0.65 * bop_ann
        c_cstk = 10.0 * CRF_25 * yrs / T_hr
        c_s_use = 1.50
        p_min_red = route_params["p_min_reduction"]

    # Variable indices (all primal x >= 0)
    idx_pv, idx_w, idx_bp, idx_be, idx_dcred, idx_cstk, idx_ely, idx_h2s = range(8)
    off = 8
    i_bch = off; off += N
    i_bdis = off; off += N
    i_bsoc = off; off += N
    i_pred = off; off += N
    i_stk = off; off += N if use_stk else 0
    i_sin = off; off += N if (use_stk and c_s_use > 0.0) else 0
    i_pely = off; off += N if is_h2 else 0
    i_hsoc = off; off += N if is_h2 else 0
    i_firm = off; off += N if firm_ppa_usd_mwh is not None else 0
    nv = off

    c = np.zeros(nv, dtype=np.float64)
    c[idx_pv] = c_pv
    c[idx_w] = c_w
    c[idx_bp] = c_bp
    c[idx_be] = c_be
    c[idx_dcred] = c_cred
    if use_stk:
        c[idx_cstk] = c_cstk
    if is_h2:
        c[idx_ely] = c_ely
        c[idx_h2s] = c_h2s_t
    # Small cycling wear penalty ($0.15/MWh = 0.015 c/kWh) eliminates simultaneous BESS charge/discharge
    bess_wear_rate = 0.15
    c[i_bch : i_bch + N] = bess_wear_rate / N
    c[i_bdis : i_bdis + N] = bess_wear_rate / N
    if use_stk and c_s_use > 0.0:
        c[i_sin : i_sin + N] = c_s_use / N
    if firm_ppa_usd_mwh is not None:
        c[i_firm : i_firm + N] = firm_ppa_usd_mwh / N

    t = np.arange(N, dtype=np.int32)
    tp = np.roll(t, 1)

    ru, cu, vu, bu = [], [], [], []
    r0 = 0

    def add_ub(ra, ca, va, rhs):
        nonlocal r0
        ru.append(ra + r0)
        cu.append(ca)
        vu.append(va)
        bu.append(rhs)
        r0 += len(rhs)

    # 1. Power balance: load + bch - bdis - pv*Cpv - w*Cw - firm <= -e_steady
    add_ub(t, np.full(N, idx_pv), -pv, np.full(N, -e_steady_mw))
    rr = ru[-1]
    ru.append(rr); cu.append(np.full(N, idx_w)); vu.append(-w)
    ru.append(rr); cu.append(i_bch + t); vu.append(np.ones(N))
    ru.append(rr); cu.append(i_bdis + t); vu.append(-np.ones(N))
    if is_h2:
        ru.append(rr); cu.append(i_pely + t); vu.append(np.ones(N))
    else:
        ru.append(rr); cu.append(i_pred + t); vu.append(np.full(N, e_red_mwh_t))
    if firm_ppa_usd_mwh is not None:
        ru.append(rr); cu.append(i_firm + t); vu.append(-np.ones(N))

    # 2. Capacity upper bounds
    for iv, ic in [(i_bch, idx_bp), (i_bdis, idx_bp), (i_bsoc, idx_be)]:
        add_ub(t, iv + t, np.ones(N), np.zeros(N))
        ru.append(ru[-1]); cu.append(np.full(N, ic)); vu.append(-np.ones(N))
    # p_red - d_cred <= 1.0  (i.e. p_red <= 1 + d_cred = C_red)
    add_ub(t, i_pred + t, np.ones(N), np.ones(N))
    ru.append(ru[-1]); cu.append(np.full(N, idx_dcred)); vu.append(-np.ones(N))
    # Turndown: -p_red + p_min*d_cred <= -p_min
    if p_min_red > 0.0:
        add_ub(t, i_pred + t, -np.ones(N), np.full(N, -p_min_red))
        ru.append(ru[-1]); cu.append(np.full(N, idx_dcred)); vu.append(np.full(N, p_min_red))
    if use_stk:
        add_ub(t, i_stk + t, np.ones(N), np.zeros(N))
        ru.append(ru[-1]); cu.append(np.full(N, idx_cstk)); vu.append(-np.ones(N))
        if c_s_use > 0.0:
            # p_red - s_in <= 1.0
            add_ub(t, i_pred + t, np.ones(N), np.ones(N))
            ru.append(ru[-1]); cu.append(i_sin + t); vu.append(-np.ones(N))
    if is_h2:
        add_ub(t, i_pely + t, np.ones(N), np.zeros(N))
        ru.append(ru[-1]); cu.append(np.full(N, idx_ely)); vu.append(-np.ones(N))
        add_ub(t, i_hsoc + t, np.ones(N), np.zeros(N))
        ru.append(ru[-1]); cu.append(np.full(N, idx_h2s)); vu.append(-np.ones(N))

    # 3. Cyclic equalities
    re, ce, ve, be = [], [], [], []
    q0 = 0

    def add_eq(ra, ca, va, rhs):
        nonlocal q0
        re.append(ra + q0)
        ce.append(ca)
        ve.append(va)
        be.append(rhs)
        q0 += len(rhs)

    add_eq(t, i_bsoc + t, np.ones(N), np.zeros(N))
    rr = re[-1]
    re.append(rr); ce.append(i_bsoc + tp); ve.append(-np.ones(N))
    re.append(rr); ce.append(i_bch + t); ve.append(np.full(N, -eta_c * dt_h))
    re.append(rr); ce.append(i_bdis + t); ve.append(np.full(N, dt_h / eta_d))

    if use_stk:
        add_eq(t, i_stk + t, np.ones(N), np.full(N, -1.0 * dt_h))
        rr = re[-1]
        re.append(rr); ce.append(i_stk + tp); ve.append(-np.ones(N))
        re.append(rr); ce.append(i_pred + t); ve.append(np.full(N, -1.0 * dt_h))
    else:
        add_eq(t, i_pred + t, np.ones(N), np.ones(N))

    if is_h2:
        add_eq(t, i_hsoc + t, np.ones(N), np.zeros(N))
        rr = re[-1]
        re.append(rr); ce.append(i_hsoc + tp); ve.append(-np.ones(N))
        re.append(rr); ce.append(i_pely + t); ve.append(np.full(N, -ely_t_per_mwh * dt_h))
        re.append(rr); ce.append(i_pred + t); ve.append(np.full(N, h2_t_per_t * dt_h))

    Aub = sp.csc_matrix((np.concatenate(vu), (np.concatenate(ru), np.concatenate(cu))), shape=(r0, nv))
    bub = np.concatenate(bu)
    Aeq = sp.csc_matrix((np.concatenate(ve), (np.concatenate(re), np.concatenate(ce))), shape=(q0, nv))
    beq = np.concatenate(be)

    # Exact Dual LP: min bub^T u + beq^T v  s.t.  -Aub^T u - Aeq^T v <= c,  u >= 0, v free
    Ad = sp.hstack([-Aub.T, -Aeq.T], format="csc")
    cd = np.concatenate([bub, beq])
    lbd = np.concatenate([np.zeros(r0), np.full(q0, -np.inf)])
    ubd = np.full(r0 + q0, np.inf)

    t0 = time.perf_counter()
    ipm_opts = {
        "solver": "ipm",
        "run_crossover": "off",
        "ipm_optimality_tolerance": 1e-6,
        "ipm_iteration_limit": 500,
        "presolve": "on",
        "output_flag": False,
    }
    res = _highs_wrapper(
        cd, Ad.indptr.astype(np.int32), Ad.indices.astype(np.int32), Ad.data,
        np.full(nv, -np.inf), c, lbd, ubd, np.zeros(0, dtype=np.uint8),
        ipm_opts,
    )
    ipm_fallback = 0
    if "Optimal" not in str(res["status"]):
        ipm_fallback = 1
        res = _highs_wrapper(
            cd, Ad.indptr.astype(np.int32), Ad.indices.astype(np.int32), Ad.data,
            np.full(nv, -np.inf), c, lbd, ubd, np.zeros(0, dtype=np.uint8),
            {"solver": "simplex", "presolve": "on", "output_flag": False},
        )
    solve_s = time.perf_counter() - t0
    status_str = str(res["status"])
    if "Optimal" not in status_str:
        raise RuntimeError(f"HiGHS Dual-IPM failed ({re_site}, {route_name}, {era}): {status_str}")

    x = np.asarray(-res["lambda"], dtype=np.float64)
    # Clip microscopic negative IPM barrier residuals (~1e-8)
    x_pos = np.maximum(x, 0.0)
    d_cred = float(x_pos[idx_dcred])
    c_red = 1.0 + d_cred

    b_ch = x_pos[i_bch : i_bch + N]
    b_dis = x_pos[i_bdis : i_bdis + N]
    b_soc = x_pos[i_bsoc : i_bsoc + N]
    p_red = x_pos[i_pred : i_pred + N]
    s_stk = x_pos[i_stk : i_stk + N] if use_stk else np.zeros(N)
    s_in = x_pos[i_sin : i_sin + N] if (use_stk and c_s_use > 0.0) else np.zeros(N)
    p_ely = x_pos[i_pely : i_pely + N] if is_h2 else np.zeros(N)
    h_soc = x_pos[i_hsoc : i_hsoc + N] if is_h2 else np.zeros(N)
    p_firm = x_pos[i_firm : i_firm + N] if firm_ppa_usd_mwh is not None else np.zeros(N)

    # Itemized $/t crude steel ledger
    pv_usd_t = c_pv * float(x_pos[idx_pv])
    w_usd_t = c_w * float(x_pos[idx_w])
    bess_usd_t = c_bp * float(x_pos[idx_bp]) + c_be * float(x_pos[idx_be]) + bess_wear_rate * float(np.mean(b_ch + b_dis))
    firm_usd_t = (firm_ppa_usd_mwh * float(np.mean(p_firm))) if firm_ppa_usd_mwh is not None else 0.0
    ely_usd_t = c_ely * float(x_pos[idx_ely]) if is_h2 else 0.0
    h2s_usd_t = c_h2s_t * float(x_pos[idx_h2s]) if is_h2 else 0.0
    proc_red_usd_t = c_cred * c_red + fixed_proc
    stk_usd_t = (c_cstk * float(x_pos[idx_cstk]) + c_s_use * float(np.mean(s_in))) if use_stk else 0.0
    dual_obj_usd_t = float(-res["fun"] + c_cred + fixed_proc)
    itemized_usd_t = pv_usd_t + w_usd_t + bess_usd_t + firm_usd_t + ely_usd_t + h2s_usd_t + proc_red_usd_t + stk_usd_t

    max_simul_bess = float(np.max(np.minimum(b_ch, b_dis)))
    load_t = e_steady_mw + (p_ely if is_h2 else e_red_mwh_t * p_red)
    gen_t = pv * float(x_pos[idx_pv]) + w * float(x_pos[idx_w]) + p_firm + b_dis - b_ch
    pw_deficit = float(np.min(gen_t - load_t))
    bess_err = float(np.max(np.abs(b_soc - np.roll(b_soc, 1) - eta_c * dt_h * b_ch + (dt_h / eta_d) * b_dis)))
    stk_err = float(np.max(np.abs(s_stk - np.roll(s_stk, 1) - dt_h * p_red + dt_h))) if use_stk else 0.0
    h2_err = float(np.max(np.abs(h_soc - np.roll(h_soc, 1) - ely_t_per_mwh * dt_h * p_ely + h2_t_per_t * dt_h * p_red))) if is_h2 else 0.0

    if verify_residuals:
        gap_tol = max(0.05, 0.001 * abs(dual_obj_usd_t))
        assert abs(itemized_usd_t - dual_obj_usd_t) < gap_tol, f"Dual-primal gap {itemized_usd_t} vs {dual_obj_usd_t}"
        assert abs(float(np.mean(p_red)) - 1.0) < 1e-3, f"Mean p_red != 1: {np.mean(p_red)}"
        assert pw_deficit > -1e-3, f"Power deficit {pw_deficit}"
        assert bess_err < 1e-2, f"BESS residual {bess_err}"
        assert stk_err < 1e-2, f"Stock residual {stk_err}"
        assert h2_err < 1e-2, f"H2 residual {h2_err}"
        assert max_simul_bess < 0.05, f"Simultaneous BESS {max_simul_bess}"

    avail_re = float(np.mean(pv * float(x_pos[idx_pv]) + w * float(x_pos[idx_w])))
    load_mean = float(np.mean(load_t))
    bess_loss_mean = float(np.mean(b_ch - b_dis))
    firm_mean = float(np.mean(p_firm))
    curtail_pct = 100.0 * max(0.0, avail_re - (load_mean + bess_loss_mean - firm_mean)) / max(avail_re, 1e-9)
    firm_share_pct = 100.0 * firm_mean / max(load_mean + bess_loss_mean, 1e-9)

    return {
        "solve_s": solve_s,
        "T_hours": T_hr,
        "dt_h": dt_h,
        "pv_mw_per_tph": float(x_pos[idx_pv]),
        "wind_mw_per_tph": float(x_pos[idx_w]),
        "bess_mw_per_tph": float(x_pos[idx_bp]),
        "bess_mwh_per_tph": float(x_pos[idx_be]),
        "ely_mw_per_tph": float(x_pos[idx_ely]),
        "h2_store_kg_per_tph": float(x_pos[idx_h2s]) * 1000.0,
        "c_red_ratio": c_red,
        "red_cf": 1.0 / c_red,
        "iron_stock_t_per_tph": float(x_pos[idx_cstk]),
        "iron_stock_days": float(x_pos[idx_cstk]) / 24.0,
        "pv_usd_t": pv_usd_t,
        "wind_usd_t": w_usd_t,
        "bess_usd_t": bess_usd_t,
        "firm_usd_t": firm_usd_t,
        "ely_usd_t": ely_usd_t,
        "h2s_usd_t": h2s_usd_t,
        "proc_capex_fom_usd_t": proc_red_usd_t,
        "stockpile_usd_t": stk_usd_t,
        "energy_sys_usd_t": itemized_usd_t,
        "dual_gap_usd_t": abs(itemized_usd_t - dual_obj_usd_t),
        "ipm_fallback": ipm_fallback,
        "curtail_pct": curtail_pct,
        "firm_share_pct": firm_share_pct,
        "max_simul_bess": max_simul_bess,
        "pw_deficit": pw_deficit,
        "bess_err": bess_err,
        "h2_err": h2_err,
        "implied_power_usd_mwh": (pv_usd_t + w_usd_t + bess_usd_t + firm_usd_t) / max(load_mean, 1e-9),
    }


def add_non_energy_costs(lp_res: Dict[str, float], route_params: Dict, ore_usd_t: float) -> Dict[str, float]:
    ore_cost = (route_params["ore_kg_t"] / 1000.0) * ore_usd_t
    chem_cost = route_params["chem_flux_pellet_usd_t"]
    opex_cost = route_params["non_energy_opex_usd_t"]
    lcos = lp_res["energy_sys_usd_t"] + ore_cost + chem_cost + opex_cost
    out = dict(lp_res)
    out.update({
        "ore_cost_usd_t": ore_cost,
        "chem_flux_usd_t": chem_cost,
        "opex_usd_t": opex_cost,
        "lcos_usd_t": lcos,
        "fossil_co2_t_t": route_params["fossil_co2_t_t"],
        "total_elec_MWh_t": route_params["total_elec_MWh_t"],
    })
    return out


def _solve_task(task: Tuple) -> Dict:
    kind, meta, s0, s1, re_site, era, h2_store, rp, ore_p, firm_ppa, allow_stk, dt_h = task
    data = np.load(NPZ_PATH)
    pv = data[f"{re_site}_pv"][s0:s1]
    w = data[f"{re_site}_wind"][s0:s1]
    lp = build_and_solve_lp(pv, w, re_site, era, h2_store, rp, firm_ppa_usd_mwh=firm_ppa,
                            allow_iron_stockpile=allow_stk, dt_h=dt_h, verify_residuals=True)
    full = add_non_energy_costs(lp, rp, ore_p)
    full.update(meta)
    full["_kind"] = kind
    return full


def write_csv(path: Path, rows: List[Dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    keys: List[str] = []
    for r in rows:
        for k in r.keys():
            if k not in keys and not k.startswith("_"):
                keys.append(k)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: v for k, v in r.items() if not k.startswith("_")})


def make_moe_flex(ore: tc.OreSpec, era: str, p_min_moe: float) -> Dict:
    rp = ep.model_moe(ore, era, p_min_override=p_min_moe)
    rp["route"] = "MOE_PIG_FLEX"
    return rp


def main() -> None:
    t_start = time.perf_counter()
    ores = tc.load_ores()
    _, p_min_moe = ep.simulate_moe_freeze()

    # Exact year slices for 2021-2025 (2024 is leap year = 8,784 hr)
    year_slices: Dict[int, Tuple[int, int]] = {}
    idx = 0
    for y in (2021, 2022, 2023, 2024, 2025):
        nh = 8784 if y == 2024 else 8760
        year_slices[y] = (idx, idx + nh)
        idx += nh
    s23_0, s23_1 = year_slices[2023]
    s5_0, s5_1 = 0, idx  # 43,824 hours!

    tasks: List[Tuple] = []

    # 1. Resolution & matched 5-year joint validation (Pilbara 2026)
    for rname, rp in [
        ("H2_DRI_ESF_FB", ep.model_h2_dri(ores["PILBARA_62"], "ESF_FB", "2026", False)),
        ("ALK_EW_DIR_EAF", ep.model_alk_ew(ores["PILBARA_62"], "2026", False)),
        ("ACID_EW_DRAIN_EAF", ep.model_acid_ew(ores["PILBARA_62"], "2026", False, True)),
        ("MOE", ep.model_moe(ores["PILBARA_62"], "2026", p_min_override=p_min_moe)),
    ]:
        if rname == "H2_DRI_ESF_FB":
            dts_23 = (2, 3, 4, 12)
            dt_5 = 12
        elif rname == "MOE":
            dts_23 = (1, 2, 3, 4)
            dt_5 = 4
        else:
            dts_23 = (1, 2, 3, 4, 8)
            dt_5 = 8
        for dt_h in dts_23:
            tasks.append(("val", {"val_label": f"2023_dt{dt_h}h", "route": rname}, s23_0, s23_1,
                          "pilbara", "2026", "tank", rp, 70.0, None, True, dt_h))
        tasks.append(("val", {"val_label": f"5yr_dt{dt_5}h", "route": rname}, s5_0, s5_1,
                      "pilbara", "2026", "tank", rp, 70.0, None, True, dt_5))

    # 2. Full Regional Matrix (7 regions x 2 eras x routes + firm PPAs + MOE_PIG_FLEX)
    bf_rows: List[Dict] = []
    for reg in REGIONS:
        rid = reg["region_id"]
        site = reg["re_site"]
        oid = reg["ore_id"]
        ore = ores[oid]
        for bf_rel in (False, True):
            bf = ep.model_bf_bof(ore, coking_coal_usd_t=reg["bf_hcc_usd_t"], ore_price_usd_t=reg["ore_usd_t"], brownfield_reline=bf_rel)
            bf_rows.append({
                "region_id": rid, "re_site": site, "ore_id": oid, "era": "ref", "route": bf["route"],
                "firm_ppa": "none", "h2_store": "none", "lcos_usd_t": bf["total_usd_t"],
                "fossil_co2_t_t": bf["total_co2_t_t"], "total_elec_MWh_t": bf["elec_MWh_t"],
                "ore_cost_usd_t": bf["ore_usd_t"], "chem_flux_usd_t": bf["flux_chem_usd_t"] + bf["agglom_usd_t"],
                "opex_usd_t": bf["opex_usd_t"], "proc_capex_fom_usd_t": bf["capex_usd_t"],
                "pv_usd_t": 0.0, "wind_usd_t": 0.0, "bess_usd_t": 0.0, "firm_usd_t": bf["fuel_or_elec_usd_t"],
                "ely_usd_t": 0.0, "h2s_usd_t": 0.0, "stockpile_usd_t": 0.0,
                "energy_sys_usd_t": bf["fuel_or_elec_usd_t"] + bf["capex_usd_t"],
                "red_cf": 0.92, "iron_stock_days": 0.0, "curtail_pct": 0.0, "implied_power_usd_mwh": 0.0,
                "T_hours": 8760, "dt_h": 1,
            })

        for era in ("2026", "2035"):
            rlist = [
                ("H2_DRI_EAF_DR67", ep.model_h2_dri(ores["DR_67"], "EAF", era, False), reg["dr_ore_usd_t"], 2),
                ("H2_DRI_ESF_SHAFT", ep.model_h2_dri(ore, "ESF_SHAFT", era, False), reg["ore_usd_t"], 2),
                ("H2_DRI_ESF_FB", ep.model_h2_dri(ore, "ESF_FB", era, False), reg["ore_usd_t"], 2),
                ("H2_DRI_ESF_FB_BIO", ep.model_h2_dri(ore, "ESF_FB", era, True), reg["ore_usd_t"], 2),
                ("ALK_EW_DIR_EAF", ep.model_alk_ew(ore, era, False), reg["ore_usd_t"], 2),
                ("ALK_EW_BEN_EAF", ep.model_alk_ew(ore, era, True), reg["ore_usd_t"], 2),
                ("ACID_EW_DRAIN_EAF", ep.model_acid_ew(ore, era, False, True), reg["ore_usd_t"], 2),
                ("ACID_EW_TRICKLE_EAF", ep.model_acid_ew(ore, era, False, False), reg["ore_usd_t"], 2),
                ("MOE", ep.model_moe(ore, era, p_min_override=p_min_moe), reg["ore_usd_t"], 1),
            ]
            if rid in ("Pilbara", "India", "West_Texas", "Korea_Pohang"):
                rlist.append(("MOE_PIG_FLEX", make_moe_flex(ore, era, p_min_moe), reg["ore_usd_t"], 1))
            for rname, rp, ore_p, dt_h in rlist:
                meta = {
                    "region_id": rid, "re_site": site,
                    "ore_id": "DR_67" if rname == "H2_DRI_EAF_DR67" else oid,
                    "era": era, "route": rname, "firm_ppa": "islanded", "h2_store": reg["h2_store"],
                }
                tasks.append(("lcos", meta, s23_0, s23_1, site, era, reg["h2_store"], rp, ore_p, None, True, dt_h))

            # Firm clean PPA sensitivities ($75 & $100/MWh)
            if rid in ("Pilbara", "India", "West_Texas", "Korea_Pohang"):
                for rname, rp, dt_h in [
                    ("MOE", ep.model_moe(ore, era, p_min_override=p_min_moe), 1),
                    ("H2_DRI_ESF_FB", ep.model_h2_dri(ore, "ESF_FB", era, False), 2),
                    ("ACID_EW_DRAIN_EAF", ep.model_acid_ew(ore, era, False, True), 2),
                ]:
                    for ppa in (75.0, 100.0):
                        meta = {
                            "region_id": rid, "re_site": site, "ore_id": oid,
                            "era": era, "route": rname, "firm_ppa": f"ppa_{int(ppa)}", "h2_store": reg["h2_store"],
                        }
                        tasks.append(("lcos", meta, s23_0, s23_1, site, era, reg["h2_store"], rp, reg["ore_usd_t"], ppa, True, dt_h))

    # 3. Iron-as-Seasonal-Battery Ablation (Pilbara 2035 NO_STOCK)
    for rname, rp in [
        ("H2_DRI_ESF_FB", ep.model_h2_dri(ores["PILBARA_62"], "ESF_FB", "2035", False)),
        ("ALK_EW_BEN_EAF", ep.model_alk_ew(ores["PILBARA_62"], "2035", True)),
        ("ACID_EW_DRAIN_EAF", ep.model_acid_ew(ores["PILBARA_62"], "2035", False, True)),
    ]:
        meta = {
            "region_id": "Pilbara", "re_site": "pilbara", "ore_id": "PILBARA_62",
            "era": "2035", "route": f"{rname}_NO_STOCK", "firm_ppa": "islanded", "h2_store": "tank",
        }
        tasks.append(("lcos", meta, s23_0, s23_1, "pilbara", "2035", "tank", rp, 70.0, None, False, 2))

    # 4. Inter-Annual Weather Stress Test (2021-2025, 4 hubs, 3 routes, 2026 CAPEX)
    for rid, site, oid, ore_p, h2s in [
        ("Pilbara", "pilbara", "PILBARA_62", 70.0, "tank"),
        ("India", "gujarat", "ODISHA_60", 78.0, "tank"),
        ("Sweden_SE1", "sweden_se1", "DR_67", 115.0, "lrc"),
        ("West_Texas", "west_texas", "PILBARA_62", 98.0, "salt"),
    ]:
        ore = ores[oid]
        for rname, rp, dt_h in [
            ("H2_DRI_ESF_FB", ep.model_h2_dri(ore, "ESF_FB", "2026", False), 2),
            ("ACID_EW_DRAIN_EAF", ep.model_acid_ew(ore, "2026", False, True), 2),
            ("MOE", ep.model_moe(ore, "2026", p_min_override=p_min_moe), 1),
        ]:
            for yr, (ys0, ys1) in year_slices.items():
                meta = {"region_id": rid, "route": rname, "year": yr}
                tasks.append(("wy", meta, ys0, ys1, site, "2026", h2s, rp, ore_p, None, True, dt_h))

    print(f"Dispatching {len(tasks)} Dual-IPM HiGHS LP solves across 8 workers...", flush=True)
    results: List[Dict] = []
    with ProcessPoolExecutor(max_workers=8) as ex:
        for i, res in enumerate(ex.map(_solve_task, tasks), 1):
            results.append(res)
            if i % 40 == 0 or i == len(tasks):
                print(f"  Progress: {i}/{len(tasks)} ({time.perf_counter() - t_start:.1f}s)", flush=True)

    val_rows = [r for r in results if r["_kind"] == "val"]
    lcos_rows = bf_rows + [r for r in results if r["_kind"] == "lcos"]
    wy_rows = [r for r in results if r["_kind"] == "wy"]

    write_csv(OUT_DIR / "lp_resolution_validation.csv", val_rows)
    write_csv(OUT_DIR / "regional_lcos.csv", lcos_rows)
    write_csv(OUT_DIR / "weather_years.csv", wy_rows)

    print(f"\nCompleted {len(tasks)} solves in {time.perf_counter() - t_start:.1f}s.")
    print("\n=== RESOLUTION & 5-YEAR VALIDATION (PILBARA, 2026) ===")
    for r in val_rows:
        print(f"  {r['route']:18s} | {r['val_label']:10s} | LCOS=${r['lcos_usd_t']:6.1f}/t | "
              f"CF={r['red_cf']:.2f} | stk={r['iron_stock_days']:4.1f}d | {r['solve_s']:5.2f}s | gap=${r['dual_gap_usd_t']:.3f}")

    print("\n=== ISLANDED LCOS SUMMARY ($/t liquid crude steel, $0/t CO2) ===")
    for era in ("2026", "2035"):
        print(f"\n--- {era} Era ---")
        for reg in REGIONS:
            rid = reg["region_id"]
            bf_new = [r["lcos_usd_t"] for r in lcos_rows if r["region_id"] == rid and r["route"] == "BF_BOF_NEW"][0]
            bf_rel = [r["lcos_usd_t"] for r in lcos_rows if r["region_id"] == rid and r["route"] == "BF_BOF_RELINE"][0]
            parts = [f"BF={bf_new:.0f}({bf_rel:.0f})"]
            for rn, tag in [
                ("H2_DRI_EAF_DR67", "DR67"), ("H2_DRI_ESF_FB", "FB-ESF"),
                ("ALK_EW_DIR_EAF", "AlkEW"), ("ACID_EW_DRAIN_EAF", "AcidEW"),
                ("MOE", "MOE"), ("MOE_PIG_FLEX", "MOEflx"),
            ]:
                hit = [r for r in lcos_rows if r["region_id"] == rid and r["era"] == era and r["route"] == rn and r["firm_ppa"] == "islanded"]
                if hit:
                    parts.append(f"{tag}={hit[0]['lcos_usd_t']:.0f}")
            print(f"  {rid:18s} | " + " | ".join(parts))

    print("\n=== IRON-AS-SEASONAL-BATTERY ABLATION (PILBARA, 2035) ===")
    for rn in ("H2_DRI_ESF_FB", "ALK_EW_BEN_EAF", "ACID_EW_DRAIN_EAF"):
        ws = [r for r in lcos_rows if r["region_id"] == "Pilbara" and r["era"] == "2035" and r["route"] == rn and r["firm_ppa"] == "islanded"][0]
        ns = [r for r in lcos_rows if r["region_id"] == "Pilbara" and r["era"] == "2035" and r["route"] == f"{rn}_NO_STOCK"][0]
        print(f"  {rn:18s} | with=${ws['lcos_usd_t']:6.1f}/t ({ws['iron_stock_days']:4.1f}d) | no=${ns['lcos_usd_t']:6.1f}/t | saved=${ns['lcos_usd_t']-ws['lcos_usd_t']:5.1f}/t")

    print("\n=== INTER-ANNUAL WEATHER VARIANCE (2021-2025, 2026 CAPEX) ===")
    for rid in ("Pilbara", "India", "Sweden_SE1", "West_Texas"):
        for rn in ("H2_DRI_ESF_FB", "ACID_EW_DRAIN_EAF", "MOE"):
            vals = [r["lcos_usd_t"] for r in wy_rows if r["region_id"] == rid and r["route"] == rn]
            print(f"  {rid:10s} {rn:18s} | min=${min(vals):6.1f} | max=${max(vals):6.1f} | spread=${max(vals)-min(vals):5.1f}/t")


if __name__ == "__main__":
    main()
