"""Cross-sector industrial flexibility & co-location HiGHS LP on persistent
SHA-256 Open-Meteo ERA5 weather profiles (2023 + 5-yr 2021-2025 droughts).

Tests the unifying hypothesis across ALL FOUR electro-industrial RGW pillars:
  1. Primary Aluminum (INERT_TIB2_WETTED, 13.87 MWh/t): RIGID thermal constraint
     (P_min/P_max = 0.75/1.15 -> forced curtailment 40-65% standalone!)
  2. Green Ammonia (FLEX_HB_TANK, 9.35 MWh/t): medium-flex loop (P_min = 0.20)
     + $800/t liquid NH3 tank ($0.155/kWh_LHV_eq)
  3. Electro-Cement (E_SILICATE_WOLL, 1.42 MWh/t): high-flex pH-swing cell
     (P_min = 0.10) + $120/t Ca(OH)2 dry silo ($0.084/kWh_eq)
  4. Electro-Iron (ALK_EW_DIR, 3.00 MWh/t representative DC+aux): ultra-cheap
     $10/t cold iron plate yard ($0.0022/kWh_eq, P_min = 0.10)

Compares equal-average-MW (100 MW avg each -> 400 MW total avg industrial hub):
  - STANDALONE_SUM: 4 separate islanded solar+wind+BESS microgrids
  - COLOCATED_HUB:  1 shared solar+wind+BESS bus serving all 4 loads jointly!
Quantifies exact synergy ($/MWh LCOE drop, % BESS reduction, % curtailment drop,
and annual $M/yr savings for a 400 MW_avg multi-industry green hub!).
"""

from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

REPO_ROOT = Path(__file__).resolve().parents[2]
WEATHER_DIR = REPO_ROOT / "workspace" / "agy" / "nitrogen_cycle" / "weather_cache"


def crf(wacc: float, life_yr: float) -> float:
    return (wacc * (1.0 + wacc) ** life_yr) / ((1.0 + wacc) ** life_yr - 1.0)


# Unified 2035 renewable & BESS cost table (2025 USD, identical across all 4 pillars)
PV_USD_KW, PV_FOM = 520.0, 10.0
WD_USD_KW, WD_FOM = 1150.0, 26.0
BESS_USD_KWH, BESS_FOM, BESS_WEAR_DIS = 120.0, 3.5, 0.004
BESS_RTE, BESS_C_RATE = 0.86, 0.25
CRF_RE = crf(0.08, 25.0)
CRF_BESS = crf(0.08, 15.0)
CRF_PLANT = crf(0.09, 25.0)
CRF_STOR = crf(0.09, 30.0)


@dataclass(frozen=True)
class LoadSpec:
    name: str
    avg_mw: float
    mwh_per_t: float        # total electricity intensity (MWh / t product)
    plant_capex_tpy: float  # $/((t/yr)) 2035 greenfield flexible plant
    stor_ann_usd_t_cap: float  # annualized product/precursor buffer cost ($/(t_cap*yr))
    p_min: float            # fraction of installed rating
    p_max_over: float       # upper limit / avg (1.0 means rating = P_max; used only as cap hint)
    max_stor_days: float    # physical cap on buffer days


LOADS: list[LoadSpec] = [
    # 100 MW avg each -> 400 MW avg total hub!
    LoadSpec("ALUMINUM", 100.0, 13.873, 5100.0, 15.0 * CRF_STOR + 1.0, 0.75 / 1.15, 1.5, 90.0),
    LoadSpec("AMMONIA",  100.0,  9.350, 780.0 + 400.0 * 47.5 * 0.18022 * (1000.0 / 8760.0), 800.0 * CRF_STOR + 8.0, 0.20, 2.5, 90.0),
    LoadSpec("CEMENT",   100.0,  1.422, 580.0 * 0.72, 120.0 * CRF_STOR + 1.5, 0.10, 3.0, 90.0),
    LoadSpec("IRON",     100.0,  3.000, 620.0, 10.0 * CRF_STOR + 0.5, 0.10, 3.5, 90.0),
]


def _load_cf(site: str, window: str = "2023") -> tuple[np.ndarray, np.ndarray]:
    d = json.loads((WEATHER_DIR / f"{site}_{window}.json").read_text())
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


def solve_hub_lp(cf_pv: np.ndarray, cf_wind: np.ndarray, loads: list[LoadSpec], dt_h: int = 6) -> dict:
    """Solve minimum annualized cost ($M/yr) for 1 or more loads sharing PV/Wind/BESS."""
    n_raw = len(cf_pv)
    N = n_raw // dt_h
    pv = cf_pv[: N * dt_h].reshape(N, dt_h).mean(axis=1)
    wd = cf_wind[: N * dt_h].reshape(N, dt_h).mean(axis=1)
    yrs = (N * dt_h) / 8760.0
    M = len(loads)

    ann_pv = PV_USD_KW * CRF_RE + PV_FOM          # $/kW-yr = $M/(GW-yr) -> use MW & $k/yr!
    ann_wd = WD_USD_KW * CRF_RE + WD_FOM          # $/kW-yr -> $1000/(MW-yr)
    ann_bess = BESS_USD_KWH * CRF_BESS + BESS_FOM # $/kWh-yr -> $1000/(MWh-yr)

    # Units: power in MW, energy in MWh, product in t/h, cost in $k/yr (divide by 1000 -> $M/yr)!
    # Vars: [0] K_pv (MW), [1] K_wd (MW), [2] E_bess (MWh)
    #       b_ch[N], b_dis[N], soc[N]
    #       For each load i in 0..M-1: K_p[i] (t/h), S_p[i] (t), prod_i[N] (t/h), inv_i[N] (t)
    i_pv, i_wd, i_eb = 0, 1, 2
    o_ch, o_di, o_so = 3, 3 + N, 3 + 2 * N
    base_l = 3 + 3 * N
    stride = 2 + 2 * N
    n_var = base_l + M * stride

    def l_kp(i: int) -> int: return base_l + i * stride
    def l_sp(i: int) -> int: return base_l + i * stride + 1
    def l_pr(i: int) -> int: return base_l + i * stride + 2
    def l_in(i: int) -> int: return base_l + i * stride + 2 + N

    c = np.zeros(n_var, dtype=np.float64)
    c[i_pv] = ann_pv      # $k/(MW*yr)
    c[i_wd] = ann_wd
    c[i_eb] = ann_bess
    # wear_dis: $/kWh -> $k/MWh = *1.0!
    c[o_di : o_di + N] = BESS_WEAR_DIS * dt_h / yrs
    for i, ld in enumerate(loads):
        # plant_capex_tpy $/((t/yr)) -> $k/((t/h)*yr) = capex * CRF_PLANT * 8760 / 1000
        c[l_kp(i)] = ld.plant_capex_tpy * CRF_PLANT * 8.760
        c[l_sp(i)] = ld.stor_ann_usd_t_cap / 1000.0

    # Inequalities: power balance (N) + BESS (3N) + per load (3N)
    n_ub = (4 + 3 * M) * N
    A_ub = lil_matrix((n_ub, n_var), dtype=np.float64)
    b_ub = np.zeros(n_ub, dtype=np.float64)
    for t in range(N):
        # Power balance: sum_i mwh_per_t * prod_i + b_ch - b_dis - pv*K_pv - wd*K_wd <= 0
        A_ub[t, o_ch + t] = 1.0
        A_ub[t, o_di + t] = -1.0
        A_ub[t, i_pv] = -pv[t]
        A_ub[t, i_wd] = -wd[t]
        for i, ld in enumerate(loads):
            A_ub[t, l_pr(i) + t] = ld.mwh_per_t
        # BESS
        A_ub[N + t, o_ch + t] = 1.0
        A_ub[N + t, i_eb] = -BESS_C_RATE
        A_ub[2 * N + t, o_di + t] = 1.0
        A_ub[2 * N + t, i_eb] = -BESS_C_RATE
        A_ub[3 * N + t, o_so + t] = 1.0
        A_ub[3 * N + t, i_eb] = -1.0

    row_off = 4 * N
    for i, ld in enumerate(loads):
        for t in range(N):
            # prod <= K_p
            A_ub[row_off + t, l_pr(i) + t] = 1.0
            A_ub[row_off + t, l_kp(i)] = -1.0
            # p_min * K_p <= prod
            A_ub[row_off + N + t, l_kp(i)] = ld.p_min
            A_ub[row_off + N + t, l_pr(i) + t] = -1.0
            # inv <= S_p
            A_ub[row_off + 2 * N + t, l_in(i) + t] = 1.0
            A_ub[row_off + 2 * N + t, l_sp(i)] = -1.0
        row_off += 3 * N

    eta = math.sqrt(BESS_RTE)
    n_eq = (1 + M) * N
    A_eq = lil_matrix((n_eq, n_var), dtype=np.float64)
    b_eq = np.zeros(n_eq, dtype=np.float64)
    for t in range(N):
        tm1 = (t - 1) % N
        A_eq[t, o_so + t] = 1.0
        A_eq[t, o_so + tm1] = -1.0
        A_eq[t, o_ch + t] = -dt_h * eta
        A_eq[t, o_di + t] = dt_h / eta
    for i, ld in enumerate(loads):
        tph_avg = ld.avg_mw / ld.mwh_per_t
        ro = (1 + i) * N
        for t in range(N):
            tm1 = (t - 1) % N
            A_eq[ro + t, l_in(i) + t] = 1.0
            A_eq[ro + t, l_in(i) + tm1] = -1.0
            A_eq[ro + t, l_pr(i) + t] = -dt_h
            b_eq[ro + t] = -dt_h * tph_avg

    bounds = [(0.0, None)] * n_var
    for i, ld in enumerate(loads):
        tph_avg = ld.avg_mw / ld.mwh_per_t
        bounds[l_sp(i)] = (0.0, ld.max_stor_days * 24.0 * tph_avg)

    res = linprog(c, A_ub=A_ub.tocsc(), b_ub=b_ub, A_eq=A_eq.tocsc(), b_eq=b_eq, bounds=bounds,
                  method="highs-ipm", options={"ipm_optimality_tolerance": 1e-6, "presolve": True})
    if not res.success:
        res = linprog(c, A_ub=A_ub.tocsc(), b_ub=b_ub, A_eq=A_eq.tocsc(), b_eq=b_eq, bounds=bounds, method="highs-ds")
    if not res.success:
        raise RuntimeError(f"Hub LP failed: {res.message}")

    x = res.x
    tot_avg_mw = sum(ld.avg_mw for ld in loads)
    power_k_yr = x[i_pv] * ann_pv + x[i_wd] * ann_wd + x[i_eb] * ann_bess + float(np.sum(x[o_di : o_di + N])) * BESS_WEAR_DIS * dt_h / yrs
    plant_k_yr = sum(x[l_kp(i)] * ld.plant_capex_tpy * CRF_PLANT * 8.760 for i, ld in enumerate(loads))
    stor_k_yr = sum(x[l_sp(i)] * ld.stor_ann_usd_t_cap / 1000.0 for i, ld in enumerate(loads))
    tot_k_yr = float(res.fun)
    gen_mwh = float(np.sum(pv * x[i_pv] + wd * x[i_wd])) * dt_h
    demand_mwh = tot_avg_mw * N * dt_h
    curt_pct = 100.0 * max(0.0, gen_mwh - demand_mwh) / max(gen_mwh, 1e-9)
    lcoe_eff = (power_k_yr * 1000.0) / (tot_avg_mw * 8760.0)
    return {
        "status": "optimal",
        "tot_avg_mw": tot_avg_mw,
        "pv_mw": round(x[i_pv], 1),
        "wd_mw": round(x[i_wd], 1),
        "bess_mwh": round(x[i_eb], 1),
        "bess_h_avg": round(x[i_eb] / tot_avg_mw, 2),
        "curt_and_loss_pct": round(curt_pct, 2),
        "lcoe_eff_usd_mwh": round(lcoe_eff, 2),
        "power_m_yr": round(power_k_yr / 1000.0, 2),
        "plant_m_yr": round(plant_k_yr / 1000.0, 2),
        "stor_m_yr": round(stor_k_yr / 1000.0, 2),
        "total_m_yr": round(tot_k_yr / 1000.0, 2),
        "identity_err_m_yr": round(abs((power_k_yr + plant_k_yr + stor_k_yr) - tot_k_yr) / 1000.0, 6),
    }


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    configs = [
        ("pilbara", "2023", 6),
        ("west_texas", "2023", 6),
        ("gujarat", "2023", 6),
        ("sweden_se1", "2023", 6),
        ("pilbara", "2023", 12),
        ("sweden_se1", "2023", 12),
        ("pilbara", "2021_2025", 12),
        ("sweden_se1", "2021_2025", 12),
    ]
    for site, win, dt in configs:
        pv, wd = _load_cf(site, win)
        singles = []
        for ld in LOADS:
            r = solve_hub_lp(pv, wd, [ld], dt_h=dt)
            singles.append(r)
            rows.append({"site": site, "window": win, "dt_h": dt, "config": f"SINGLE_{ld.name}", **r})
        sum_tot = sum(s["total_m_yr"] for s in singles)
        sum_pwr = sum(s["power_m_yr"] for s in singles)
        sum_bess = sum(s["bess_mwh"] for s in singles)
        sum_pv = sum(s["pv_mw"] for s in singles)
        sum_wd = sum(s["wd_mw"] for s in singles)
        sum_lcoe = (sum_pwr * 1000.0) / (400.0 * 8.760)
        # Generation-weighted standalone curtailment+loss % (hourly arrays -> NO extra * dt!)
        tot_dem_mwh = 400.0 * (len(pv) // dt) * dt
        n_h = (len(pv) // dt) * dt
        tot_gen_mwh = sum(float(np.sum(pv[:n_h] * s["pv_mw"] + wd[:n_h] * s["wd_mw"])) for s in singles)
        sum_curt = 100.0 * max(0.0, tot_gen_mwh - tot_dem_mwh) / max(tot_gen_mwh, 1e-9)
        rows.append({
            "site": site, "window": win, "dt_h": dt, "config": "STANDALONE_SUM_400MW",
            "status": "sum", "tot_avg_mw": 400.0,
            "pv_mw": round(sum_pv, 1), "wd_mw": round(sum_wd, 1),
            "bess_mwh": round(sum_bess, 1), "bess_h_avg": round(sum_bess / 400.0, 2),
            "curt_and_loss_pct": round(sum_curt, 2), "lcoe_eff_usd_mwh": round(sum_lcoe, 2),
            "power_m_yr": round(sum_pwr, 2),
            "plant_m_yr": round(sum(s["plant_m_yr"] for s in singles), 2),
            "stor_m_yr": round(sum(s["stor_m_yr"] for s in singles), 2),
            "total_m_yr": round(sum_tot, 2),
            "identity_err_m_yr": 0.0,
        })
        hub = solve_hub_lp(pv, wd, LOADS, dt_h=dt)
        rows.append({"site": site, "window": win, "dt_h": dt, "config": "COLOCATED_HUB_400MW", **hub})
        sav = sum_tot - hub["total_m_yr"]
        bess_cut = 100.0 * (sum_bess - hub["bess_mwh"]) / max(sum_bess, 1e-6)
        print(
            f"[HUB] {site:10s} {win:9s} | SUM=${sum_tot:6.2f}M/yr (LCOE ${sum_lcoe:5.1f}, BESS {sum_bess:6.0f} MWh) "
            f"vs HUB=${hub['total_m_yr']:6.2f}M/yr (LCOE ${hub['lcoe_eff_usd_mwh']:5.1f}, BESS {hub['bess_mwh']:6.0f} MWh) "
            f"| SAVE=${sav:5.2f}M/yr ({100*sav/sum_tot:.1f}%), BESS -{bess_cut:.1f}%"
        )

    with (out_dir / "co_location_lp.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Saved co_location_lp.csv ({len(rows)} rows)")


if __name__ == "__main__":
    run_all()
