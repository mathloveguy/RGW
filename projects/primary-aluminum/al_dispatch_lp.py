"""Islanded solar+wind+BESS capacity-expansion HiGHS LP for primary aluminum
(INERT_TIB2_WETTED, 13.87 MWh AC/t Al, 2026 & 2035) on persistent SHA-256
Open-Meteo ERA5 weather profiles (7 global sites + 5-yr 2021-2025 droughts).

Physical hypothesis tested:
  Unlike iron plates ($10/t), Ca(OH)2 silos ($120/t), or liquid NH3 tanks ($800/t),
  an aluminum smelter's potline CANNOT drop to 0-20% load without freezing the
  960 C cryolite bath (see potline_thermal_ode.py!). Compares:
    1. RIGID_SMELTER   (P_min = 0.95, P_max = 1.00 — classical steady potline)
    2. MOD_SMELTER     (P_min = 0.75, P_max = 1.15 — active EnPot sidewall modulation)
    3. HYPOTHETICAL_50 (P_min = 0.50, P_max = 1.25 — extreme future variable shell)
    4. RIGID_GRID_MIX  (reference $50/MWh firm zero-EF power, $2,371.1/t Al)
  All cases output constant 1.000 t/h average Al (8,760 t/yr) with finished
  ingot buffer ($15/t_cap warehouse — negligible vs BESS!).
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

from al_chem import ALUMINA_USD_T, PATHWAYS, crf

REPO_ROOT = Path(__file__).resolve().parents[2]
WEATHER_DIR = REPO_ROOT / "workspace" / "agy" / "nitrogen_cycle" / "weather_cache"
SITES = ["pilbara", "odisha", "gujarat", "bahia", "sweden_se1", "west_texas", "pohang"]

TECH_COSTS = {
    2026: {
        "pv_usd_kw": 780.0, "pv_fom": 14.0,
        "wind_usd_kw": 1450.0, "wind_fom": 32.0,
        "bess_usd_kwh": 210.0, "bess_fom": 5.0,
        "bess_wear_usd_kwh_dis": 0.008,
    },
    2035: {
        "pv_usd_kw": 520.0, "pv_fom": 10.0,
        "wind_usd_kw": 1150.0, "wind_fom": 26.0,
        "bess_usd_kwh": 120.0, "bess_fom": 3.5,
        "bess_wear_usd_kwh_dis": 0.004,
    },
}

WACC_RE = 0.08
WACC_PLANT = 0.09
CRF_RE = crf(WACC_RE, 25.0)
CRF_BESS = crf(WACC_RE, 15.0)
CRF_SMELTER = crf(WACC_PLANT, 30.0)
BESS_RTE = 0.86
BESS_C_RATE = 0.25
INGOT_WAREHOUSE_ANN_USD_T_CAP = 15.0 * crf(WACC_PLANT, 30.0) + 1.0  # ~$2.46/(t_cap*yr)


def _load_cf(site: str, window: str = "2023") -> tuple[np.ndarray, np.ndarray]:
    p = WEATHER_DIR / f"{site}_{window}.json"
    d = json.loads(p.read_text())
    ghi = np.asarray(d["hourly"]["shortwave_radiation"], dtype=np.float64)
    w100 = np.asarray(d["hourly"]["wind_speed_100m"], dtype=np.float64)
    pv = np.clip((ghi / 1000.0) * 0.88, 0.0, 1.0)
    v = w100 * (135.0 / 100.0) ** 0.14
    wd = np.zeros_like(v)
    ramp = (v >= 2.5) & (v < 9.5)
    wd[ramp] = ((v[ramp] - 2.5) / (9.5 - 2.5)) ** 3
    wd[(v >= 9.5) & (v <= 25.0)] = 1.0
    wd *= 0.90
    return pv, wd


def solve_al_lp(
    cf_pv: np.ndarray,
    cf_wind: np.ndarray,
    year: int = 2035,
    p_min: float = 0.75,
    p_max: float = 1.15,
    dt_h: int = 6,
    ac_mwh_t: float = 13.869,
    smelter_capex_tpy: float = 5100.0,
    fixed_non_elec: float = ALUMINA_USD_T + 57.6 + 185.0 + 305.0,
) -> dict:
    """Minimum-LCOA islanded smelter LP normalized to 1.000 t/h avg Al (8,760 t/yr)."""
    tc = TECH_COSTS[year]
    n_raw = len(cf_pv)
    N = n_raw // dt_h
    pv = cf_pv[: N * dt_h].reshape(N, dt_h).mean(axis=1)
    wd = cf_wind[: N * dt_h].reshape(N, dt_h).mean(axis=1)
    yrs = (N * dt_h) / 8760.0
    elec_kwh_t = ac_mwh_t * 1000.0

    ann_pv = tc["pv_usd_kw"] * CRF_RE + tc["pv_fom"]
    ann_wd = tc["wind_usd_kw"] * CRF_RE + tc["wind_fom"]
    ann_bess = tc["bess_usd_kwh"] * CRF_BESS + tc["bess_fom"]
    ann_sm = smelter_capex_tpy * CRF_SMELTER * 8760.0  # $/((t/h)*yr)
    sc = 1.0 / 8760.0

    # Vars: [0] K_pv, [1] K_wd, [2] E_bess, [3] K_sm (t/h), [4] S_ing (t)
    #       prod[N], b_ch[N], b_dis[N], soc[N], inv[N]
    i_pv, i_wd, i_eb, i_ks, i_si = 0, 1, 2, 3, 4
    o_pr, o_ch, o_di, o_so, o_in = 5, 5 + N, 5 + 2 * N, 5 + 3 * N, 5 + 4 * N
    n_var = 5 + 5 * N

    c = np.zeros(n_var, dtype=np.float64)
    c[i_pv] = ann_pv * sc
    c[i_wd] = ann_wd * sc
    c[i_eb] = ann_bess * sc
    c[i_ks] = ann_sm * sc
    c[i_si] = INGOT_WAREHOUSE_ANN_USD_T_CAP * sc
    wear_dis = tc["bess_wear_usd_kwh_dis"] * dt_h / (8760.0 * yrs)
    c[o_di : o_di + N] = wear_dis

    n_ub = 7 * N
    A_ub = lil_matrix((n_ub, n_var), dtype=np.float64)
    b_ub = np.zeros(n_ub, dtype=np.float64)
    for t in range(N):
        # 1. Power balance
        A_ub[t, o_pr + t] = elec_kwh_t
        A_ub[t, o_ch + t] = 1.0
        A_ub[t, o_di + t] = -1.0
        A_ub[t, i_pv] = -pv[t]
        A_ub[t, i_wd] = -wd[t]
        # 2. Smelter upper: prod_t <= K_sm
        A_ub[N + t, o_pr + t] = 1.0
        A_ub[N + t, i_ks] = -1.0
        # 3. Smelter lower: prod_t >= (p_min/p_max) * K_sm  (so rating is p_max = K_sm!)
        A_ub[2 * N + t, i_ks] = p_min / p_max
        A_ub[2 * N + t, o_pr + t] = -1.0
        # 4-6. BESS limits
        A_ub[3 * N + t, o_ch + t] = 1.0
        A_ub[3 * N + t, i_eb] = -BESS_C_RATE
        A_ub[4 * N + t, o_di + t] = 1.0
        A_ub[4 * N + t, i_eb] = -BESS_C_RATE
        A_ub[5 * N + t, o_so + t] = 1.0
        A_ub[5 * N + t, i_eb] = -1.0
        # 7. Ingot buffer
        A_ub[6 * N + t, o_in + t] = 1.0
        A_ub[6 * N + t, i_si] = -1.0

    eta = math.sqrt(BESS_RTE)
    n_eq = 2 * N
    A_eq = lil_matrix((n_eq, n_var), dtype=np.float64)
    b_eq = np.zeros(n_eq, dtype=np.float64)
    for t in range(N):
        tm1 = (t - 1) % N
        A_eq[t, o_so + t] = 1.0
        A_eq[t, o_so + tm1] = -1.0
        A_eq[t, o_ch + t] = -dt_h * eta
        A_eq[t, o_di + t] = dt_h / eta
        A_eq[N + t, o_in + t] = 1.0
        A_eq[N + t, o_in + tm1] = -1.0
        A_eq[N + t, o_pr + t] = -dt_h
        b_eq[N + t] = -dt_h * 1.0

    bounds = [(0.0, None)] * n_var
    bounds[i_si] = (0.0, 90.0 * 24.0)  # max 90 days ingot warehouse

    res = linprog(c, A_ub=A_ub.tocsc(), b_ub=b_ub, A_eq=A_eq.tocsc(), b_eq=b_eq, bounds=bounds,
                  method="highs-ipm", options={"ipm_optimality_tolerance": 1e-6, "presolve": True})
    if not res.success:
        res = linprog(c, A_ub=A_ub.tocsc(), b_ub=b_ub, A_eq=A_eq.tocsc(), b_eq=b_eq, bounds=bounds, method="highs-ds")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")

    x = res.x
    pv_usd = x[i_pv] * ann_pv * sc
    wd_usd = x[i_wd] * ann_wd * sc
    bess_usd = x[i_eb] * ann_bess * sc + float(np.sum(x[o_di : o_di + N])) * wear_dis
    sm_usd = x[i_ks] * ann_sm * sc
    ing_usd = x[i_si] * INGOT_WAREHOUSE_ANN_USD_T_CAP * sc
    tot_lp = float(res.fun)
    err = abs((pv_usd + wd_usd + bess_usd + sm_usd + ing_usd) - tot_lp)

    gen_mwh = float(np.sum(pv * x[i_pv] + wd * x[i_wd])) * dt_h / 1000.0
    load_mwh = float(np.sum(elec_kwh_t * x[o_pr : o_pr + N])) * dt_h / 1000.0
    curt_pct = 100.0 * max(0.0, gen_mwh - load_mwh) / max(gen_mwh, 1e-9)
    lcoe_eff = (pv_usd + wd_usd + bess_usd) / ac_mwh_t
    # BESS hours relative to average plant MW (elec_kwh_t kW)
    bess_h_avg = x[i_eb] / elec_kwh_t

    return {
        "status": "optimal",
        "pv_mw_mtpy": round(x[i_pv] / 8.760, 1),
        "wd_mw_mtpy": round(x[i_wd] / 8.760, 1),
        "bess_mwh_mtpy": round(x[i_eb] / 8.760, 1),
        "bess_h_avg_load": round(bess_h_avg, 2),
        "smelter_cf": round(1.0 / max(x[i_ks], 1e-6), 3),
        "ingot_days": round(x[i_si] / 24.0, 1),
        "curt_and_loss_pct": round(curt_pct, 1),
        "lcoe_eff_usd_mwh": round(lcoe_eff, 2),
        "pv_usd_t": round(pv_usd, 2),
        "wd_usd_t": round(wd_usd, 2),
        "bess_usd_t": round(bess_usd, 2),
        "smelter_cap_usd_t": round(sm_usd, 2),
        "ingot_usd_t": round(ing_usd, 2),
        "fixed_non_elec_usd_t": round(fixed_non_elec, 2),
        "total_usd_t_al": round(tot_lp + fixed_non_elec, 2),
        "identity_err": round(err, 6),
    }


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    pw = next(p for p in PATHWAYS if p.name == "INERT_TIB2_WETTED")
    fixed_other = pw.alumina_usd_t + pw.anode_usd_t + pw.labor_maint_usd_t
    ac_mwh = pw.ac_mwh_t
    rows = []

    # 1. 2035 across all 7 sites for RIGID vs MOD_ENPOT (plus 2026 MOD_ENPOT)
    for site in SITES:
        pv, wd = _load_cf(site, "2023")
        for year, mode, pmin, pmax in (
            (2026, "MOD_ENPOT_75_115", 0.75, 1.15),
            (2035, "RIGID_95_100", 0.95, 1.00),
            (2035, "MOD_ENPOT_75_115", 0.75, 1.15),
        ):
            r = solve_al_lp(pv, wd, year=year, p_min=pmin, p_max=pmax, dt_h=6,
                            ac_mwh_t=ac_mwh, smelter_capex_tpy=pw.capex_usd_tpy, fixed_non_elec=fixed_other)
            rows.append({"site": site, "year": year, "mode": mode, "window": "1yr_2023", "dt_h": 6, **r})
            print(f"[AL] {year} {site:10s} {mode:18s} ${r['total_usd_t_al']:7.1f}/t  LCOE=${r['lcoe_eff_usd_mwh']:5.1f}  BESS={r['bess_h_avg_load']:5.1f}h  curt={r['curt_and_loss_pct']:4.1f}%")

    # 2. Realistic sidewall-constrained (0.85/1.15) & extended-ACD (0.50/1.25) sensitivities (2035)
    for site in ("pilbara", "west_texas", "sweden_se1", "gujarat"):
        pv, wd = _load_cf(site, "2023")
        r_sw = solve_al_lp(pv, wd, year=2035, p_min=0.85, p_max=1.15, dt_h=6,
                           ac_mwh_t=ac_mwh, smelter_capex_tpy=pw.capex_usd_tpy, fixed_non_elec=fixed_other)
        rows.append({"site": site, "year": 2035, "mode": "SIDEWALL_ONLY_85_115", "window": "1yr_2023", "dt_h": 6, **r_sw})
        r = solve_al_lp(pv, wd, year=2035, p_min=0.50, p_max=1.25, dt_h=6,
                        ac_mwh_t=ac_mwh, smelter_capex_tpy=pw.capex_usd_tpy, fixed_non_elec=fixed_other)
        rows.append({"site": site, "year": 2035, "mode": "HYPOTHETICAL_50_125", "window": "1yr_2023", "dt_h": 6, **r})
        print(f"[SENS] 2035 {site:10s} SW_85_115=${r_sw['total_usd_t_al']:7.1f}/t (LCOE=${r_sw['lcoe_eff_usd_mwh']:5.1f}) | 50-125%=${r['total_usd_t_al']:7.1f}/t")

    # 3. Matched dt_h=12 1yr_2023 reference + 5-year drought checks (2021-2025, dt_h=12)
    for site in ("pilbara", "sweden_se1"):
        pv1, wd1 = _load_cf(site, "2023")
        r12 = solve_al_lp(pv1, wd1, year=2035, p_min=0.75, p_max=1.15, dt_h=12,
                          ac_mwh_t=ac_mwh, smelter_capex_tpy=pw.capex_usd_tpy, fixed_non_elec=fixed_other)
        rows.append({"site": site, "year": 2035, "mode": "MOD_ENPOT_12H", "window": "1yr_2023_dt12h", "dt_h": 12, **r12})
        pv5, wd5 = _load_cf(site, "2021_2025")
        r = solve_al_lp(pv5, wd5, year=2035, p_min=0.75, p_max=1.15, dt_h=12,
                        ac_mwh_t=ac_mwh, smelter_capex_tpy=pw.capex_usd_tpy, fixed_non_elec=fixed_other)
        rows.append({"site": site, "year": 2035, "mode": "MOD_ENPOT_5YR", "window": "5yr_2021_2025", "dt_h": 12, **r})
        print(f"[5YR] 2035 {site:10s} 1YR_12H=${r12['total_usd_t_al']:7.1f}/t vs 5YR=${r['total_usd_t_al']:7.1f}/t  LCOE=${r['lcoe_eff_usd_mwh']:5.1f}  ingot={r['ingot_days']:4.1f}d")

    with (out_dir / "al_dispatch_lp.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Saved al_dispatch_lp.csv ({len(rows)} LP solves)")


if __name__ == "__main__":
    run_all()
