"""Coupled 2-stage flexible green Haber-Bosch capacity-expansion LP driven by
real hourly Open-Meteo ERA5 solar & 135 m wind profiles (reproducible SHA-256
cache via fetch_weather.py).

Normalized to 1.000 t/h AVERAGE NH3 output (8,760 t NH3/yr = 7,204.6 t N/yr):
  Stage 1: Electrolyzer (K_el [kW], ramps 0..100%) -> H2 buffer (S_h2 [kg H2])
           Steel tank ($600/kg H2) vs salt cavern ($35/kg H2) ablation!
  Stage 2: Haber-Bosch synthesis loop + ASU (K_hb [t NH3/h], 0.79 MWh/t elec,
           turndown P_min = 0.20 flexible vs 0.85 rigid) -> Liquid NH3 tank
           (S_nh3 [t NH3], $800/t_cap refrigerated tank = $0.155/kWh_LHV_eq,
            annualized $85.9/(t_cap*yr) incl. $8/t_cap-yr fixed maint/boil-off).
  Supply:  PV + Wind (IEC Class III 135 m) + 4-hr Li-ion BESS (2026 & 2035).

Single-side BESS throughput wear ($0.004-$0.008/kWh on discharge only) avoids
double-counting; curtailment treats BESS round-trip losses as lost energy.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix

from fetch_weather import CACHE_DIR, SITES, json_to_cf
from nh3_synthesis import H2_KG_FEED_NH3, crf

# 2026 / 2035 technology costs (2025 USD, aligned with primary-iron / primary-cement)
TECH_COSTS = {
    2026: {
        "pv_usd_kw": 780.0,
        "pv_fom": 14.0,
        "wind_usd_kw": 1450.0,
        "wind_fom": 32.0,
        "bess_usd_kwh": 210.0,
        "bess_fom": 5.0,
        "bess_wear_usd_kwh_dis": 0.008,  # discharge-only (single-side cycle wear)
        "el_usd_kw": 950.0,
        "el_fom_frac": 0.025,
        "el_kwh_kg_h2": 51.5,
        "hb_usd_tpy": 900.0,
        "hb_fom_usd_t": 22.0,
    },
    2035: {
        "pv_usd_kw": 520.0,
        "pv_fom": 10.0,
        "wind_usd_kw": 1150.0,
        "wind_fom": 26.0,
        "bess_usd_kwh": 120.0,
        "bess_fom": 3.5,
        "bess_wear_usd_kwh_dis": 0.004,
        "el_usd_kw": 400.0,
        "el_fom_frac": 0.025,
        "el_kwh_kg_h2": 47.5,
        "hb_usd_tpy": 780.0,
        "hb_fom_usd_t": 20.0,
    },
}

HB_ASU_MWH_PER_T = 0.79  # 0.14 MWh ASU + 0.65 MWh compressor/synthesis loop
BESS_RTE = 0.86
BESS_C_RATE = 0.25
WACC_RE = 0.08
WACC_PLANT = 0.09
CRF_RE = crf(WACC_RE, 25.0)
CRF_BESS = crf(WACC_RE, 15.0)
CRF_EL = crf(WACC_PLANT, 20.0)
CRF_PLANT = crf(WACC_PLANT, 25.0)
CRF_TANK = crf(WACC_PLANT, 30.0)

H2_TANK_USD_KG = 600.0
H2_CAVERN_USD_KG = 35.0
NH3_TANK_USD_T = 800.0  # cryogenic liquid NH3 sphere/tank ($800/t_cap)

# Reference fossil NH3 benchmarks for implied CO2 breakeven price ($0/t CO2 base)
SMR_USD_T = 1100.0 * CRF_PLANT + 0.15 * 50.0 + 28.5 * 5.0 + 32.0  # $293.99/t, 1.90 tCO2/t
SMR_CO2_T = 1.90
COAL_USD_T = 1650.0 * CRF_PLANT + 0.25 * 50.0 + 38.0 * 3.5 + 48.0  # $361.48/t, 4.00 tCO2/t
COAL_CO2_T = 4.00


def _load_cf(site: str, window: str = "2023") -> tuple[np.ndarray, np.ndarray]:
    p = CACHE_DIR / f"{site}_{window}.json"
    pv, wd, _ = json_to_cf(json.loads(p.read_text()))
    return pv, wd


def solve_nh3_lp(
    cf_pv: np.ndarray,
    cf_wind: np.ndarray,
    year: int = 2035,
    hb_p_min: float = 0.20,
    h2_stor_usd_kg: float = H2_TANK_USD_KG,
    allow_nh3_tank: bool = True,
    dt_h: int = 6,
) -> dict:
    """Solve minimum-LCOA 2-stage green HB capacity-expansion LP."""
    tc = TECH_COSTS[year]
    n_raw = len(cf_pv)
    N = n_raw // dt_h
    pv = cf_pv[: N * dt_h].reshape(N, dt_h).mean(axis=1)
    wd = cf_wind[: N * dt_h].reshape(N, dt_h).mean(axis=1)
    yrs = (N * dt_h) / 8760.0

    # Annualized costs per unit capacity
    ann_pv = tc["pv_usd_kw"] * CRF_RE + tc["pv_fom"]
    ann_wd = tc["wind_usd_kw"] * CRF_RE + tc["wind_fom"]
    ann_bess = tc["bess_usd_kwh"] * CRF_BESS + tc["bess_fom"]
    ann_el = tc["el_usd_kw"] * (CRF_EL + tc["el_fom_frac"])
    ann_h2s = h2_stor_usd_kg * CRF_TANK + 0.015 * h2_stor_usd_kg  # $/kg_cap-yr
    ann_hb = tc["hb_usd_tpy"] * CRF_PLANT * 8760.0  # $/((t/h)*yr)
    ann_nh3s = NH3_TANK_USD_T * CRF_TANK + 8.0  # $/(t_cap*yr) (incl. boil-off/maint)

    # Objective scaled to $/t NH3 over 8,760 t/yr average output
    sc = 1.0 / 8760.0
    # Decision variables (7 scalars + 7*N time series):
    #   [0] K_pv (kW)
    #   [1] K_wd (kW)
    #   [2] E_bess (kWh)
    #   [3] K_el (kW)
    #   [4] S_h2 (t H2)
    #   [5] K_hb (t NH3/h)
    #   [6] S_nh3 (t NH3)
    # Time series (each length N):
    #   p_el (MW? keep kW!), b_ch (kW), b_dis (kW), soc (kWh),
    #   p_hb (t NH3/h), inv_h2 (t H2), inv_nh3 (t NH3) -> 7*N
    i_pv, i_wd, i_eb, i_el, i_sh2, i_hb, i_snh3 = 0, 1, 2, 3, 4, 5, 6
    o_pel = 7
    o_ch = 7 + N
    o_di = 7 + 2 * N
    o_so = 7 + 3 * N
    o_phb = 7 + 4 * N
    o_ih2 = 7 + 5 * N
    o_inh3 = 7 + 6 * N
    n_var = 7 + 7 * N

    # Scale H2 storage variable S_h2 & inv_h2 in METRIC TONNES H2 (1000 kg)
    h2_t_per_t_nh3 = H2_KG_FEED_NH3 / 1000.0  # 0.180215 t H2 / t NH3
    el_kw_to_th2_h = 1.0 / (tc["el_kwh_kg_h2"] * 1000.0)  # t H2 / kWh
    hb_kw_per_tph = HB_ASU_MWH_PER_T * 1000.0  # 790 kW / (t/h)

    c = np.zeros(n_var, dtype=np.float64)
    c[i_pv] = ann_pv * sc
    c[i_wd] = ann_wd * sc
    c[i_eb] = ann_bess * sc
    c[i_el] = ann_el * sc
    c[i_sh2] = (ann_h2s * 1000.0) * sc  # $/t_H2_cap-yr
    c[i_hb] = ann_hb * sc
    c[i_snh3] = ann_nh3s * sc
    # Single-side discharge wear ($/t NH3)
    wear_dis = tc["bess_wear_usd_kwh_dis"] * dt_h / (8760.0 * yrs)
    c[o_di : o_di + N] = wear_dis

    # Inequality constraints (9*N):
    # 0. Power balance: p_el + hb_kw*p_hb + b_ch - b_dis - pv*K_pv - wd*K_wd <= 0
    # 1. EL cap: p_el - K_el <= 0
    # 2. HB upper: p_hb - K_hb <= 0
    # 3. HB lower: hb_p_min*K_hb - p_hb <= 0
    # 4. BESS ch cap: b_ch - C_rate*E_bess <= 0
    # 5. BESS dis cap: b_dis - C_rate*E_bess <= 0
    # 6. BESS SoC cap: soc - E_bess <= 0
    # 7. H2 stor cap: inv_h2 - S_h2 <= 0
    # 8. NH3 tank cap: inv_nh3 - S_nh3 <= 0
    A_ub = lil_matrix((9 * N, n_var), dtype=np.float64)
    b_ub = np.zeros(9 * N, dtype=np.float64)
    for t in range(N):
        r = t
        A_ub[r, o_pel + t] = 1.0
        A_ub[r, o_phb + t] = hb_kw_per_tph
        A_ub[r, o_ch + t] = 1.0
        A_ub[r, o_di + t] = -1.0
        A_ub[r, i_pv] = -pv[t]
        A_ub[r, i_wd] = -wd[t]

        A_ub[N + t, o_pel + t] = 1.0
        A_ub[N + t, i_el] = -1.0

        A_ub[2 * N + t, o_phb + t] = 1.0
        A_ub[2 * N + t, i_hb] = -1.0

        A_ub[3 * N + t, i_hb] = hb_p_min
        A_ub[3 * N + t, o_phb + t] = -1.0

        A_ub[4 * N + t, o_ch + t] = 1.0
        A_ub[4 * N + t, i_eb] = -BESS_C_RATE

        A_ub[5 * N + t, o_di + t] = 1.0
        A_ub[5 * N + t, i_eb] = -BESS_C_RATE

        A_ub[6 * N + t, o_so + t] = 1.0
        A_ub[6 * N + t, i_eb] = -1.0

        A_ub[7 * N + t, o_ih2 + t] = 1.0
        A_ub[7 * N + t, i_sh2] = -1.0

        A_ub[8 * N + t, o_inh3 + t] = 1.0
        A_ub[8 * N + t, i_snh3] = -1.0

    # Equality constraints (3*N):
    # 0. BESS SoC cyclic wrap
    # 1. H2 inventory cyclic wrap: ih2_t - ih2_{t-1} - dt*(el_kw_to_th2_h * p_el - h2_t_per_t_nh3 * p_hb) = 0
    # 2. NH3 inventory cyclic wrap: inh3_t - inh3_{t-1} - dt*p_hb = -dt*1.0
    eta = math.sqrt(BESS_RTE)
    A_eq = lil_matrix((3 * N, n_var), dtype=np.float64)
    b_eq = np.zeros(3 * N, dtype=np.float64)
    for t in range(N):
        tm1 = (t - 1) % N
        A_eq[t, o_so + t] = 1.0
        A_eq[t, o_so + tm1] = -1.0
        A_eq[t, o_ch + t] = -dt_h * eta
        A_eq[t, o_di + t] = dt_h / eta

        A_eq[N + t, o_ih2 + t] = 1.0
        A_eq[N + t, o_ih2 + tm1] = -1.0
        A_eq[N + t, o_pel + t] = -dt_h * el_kw_to_th2_h
        A_eq[N + t, o_phb + t] = dt_h * h2_t_per_t_nh3

        A_eq[2 * N + t, o_inh3 + t] = 1.0
        A_eq[2 * N + t, o_inh3 + tm1] = -1.0
        A_eq[2 * N + t, o_phb + t] = -dt_h
        b_eq[2 * N + t] = -dt_h * 1.0

    bounds = [(0.0, None)] * n_var
    if not allow_nh3_tank:
        bounds[i_snh3] = (0.0, 0.0)
        bounds[o_inh3 : o_inh3 + N] = [(0.0, 0.0)] * N

    res = linprog(
        c, A_ub=A_ub.tocsc(), b_ub=b_ub, A_eq=A_eq.tocsc(), b_eq=b_eq,
        bounds=bounds, method="highs-ipm",
        options={"ipm_optimality_tolerance": 1e-6, "presolve": True},
    )
    if not res.success:
        res = linprog(
            c, A_ub=A_ub.tocsc(), b_ub=b_ub, A_eq=A_eq.tocsc(), b_eq=b_eq,
            bounds=bounds, method="highs-ds",
        )
    if not res.success:
        raise RuntimeError(f"NH3 LP failed: {res.message}")

    x = res.x
    pv_usd = x[i_pv] * ann_pv * sc
    wd_usd = x[i_wd] * ann_wd * sc
    bess_usd = x[i_eb] * ann_bess * sc + float(np.sum(x[o_di : o_di + N])) * wear_dis
    el_usd = x[i_el] * ann_el * sc
    h2s_usd = x[i_sh2] * (ann_h2s * 1000.0) * sc
    hb_usd = x[i_hb] * ann_hb * sc
    nh3s_usd = x[i_snh3] * ann_nh3s * sc
    fom_hb = tc["hb_fom_usd_t"]
    tot_lp = float(res.fun)
    id_err = abs((pv_usd + wd_usd + bess_usd + el_usd + h2s_usd + hb_usd + nh3s_usd) - tot_lp)
    tot_usd_t = tot_lp + fom_hb

    # Curtailment (treating BESS round-trip loss as lost energy, NOT useful demand!)
    gen_kwh = float(np.sum(pv * x[i_pv] + wd * x[i_wd])) * dt_h
    load_kwh = float(np.sum(x[o_pel : o_pel + N] + hb_kw_per_tph * x[o_phb : o_phb + N])) * dt_h
    curt_pct = 100.0 * max(0.0, gen_kwh - load_kwh) / max(gen_kwh, 1e-9)
    lcoe_eff = ((pv_usd + wd_usd + bess_usd) / (load_kwh / (8760.0 * yrs))) * 1000.0
    el_cf = float(np.mean(x[o_pel : o_pel + N])) / max(x[i_el], 1e-9)
    hb_cf = 1.0 / max(x[i_hb], 1e-9)
    p_co2_smr = max(0.0, (tot_usd_t - SMR_USD_T) / SMR_CO2_T)
    p_co2_coal = max(0.0, (tot_usd_t - COAL_USD_T) / COAL_CO2_T)

    return {
        "status": "optimal",
        "pv_mw_mtpy": round(x[i_pv] / 8.760, 1),
        "wd_mw_mtpy": round(x[i_wd] / 8.760, 1),
        "bess_mwh_mtpy": round(x[i_eb] / 8.760, 1),
        "el_cf": round(el_cf, 3),
        "hb_cf": round(hb_cf, 3),
        "h2_buf_hours": round((x[i_sh2] / h2_t_per_t_nh3), 1),  # hours of avg NH3 eq H2
        "nh3_tank_days": round(x[i_snh3] / 24.0, 1),
        "curt_and_loss_pct": round(curt_pct, 1),
        "lcoe_eff_usd_mwh": round(lcoe_eff, 2),
        "pv_usd_t": round(pv_usd, 2),
        "wd_usd_t": round(wd_usd, 2),
        "bess_usd_t": round(bess_usd, 2),
        "el_usd_t": round(el_usd, 2),
        "h2s_usd_t": round(h2s_usd, 2),
        "hb_usd_t": round(hb_usd, 2),
        "nh3s_usd_t": round(nh3s_usd, 2),
        "hb_fom_usd_t": round(fom_hb, 2),
        "total_usd_t_nh3": round(tot_usd_t, 2),
        "co2_be_smr": round(p_co2_smr, 1),
        "co2_be_coal": round(p_co2_coal, 1),
        "identity_err": round(id_err, 6),
    }


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []

    # 1. All 7 sites x 2026 & 2035 (FLEX_HB_TANK, dt_h=6)
    for year in (2026, 2035):
        for site in SITES:
            pv, wd = _load_cf(site, "2023")
            res = solve_nh3_lp(pv, wd, year=year, hb_p_min=0.20, h2_stor_usd_kg=H2_TANK_USD_KG, allow_nh3_tank=True, dt_h=6)
            r = {"site": site, "year": year, "mode": "FLEX_HB_TANK", "window": "1yr_2023", "dt_h": 6}
            r.update(res)
            rows.append(r)
            print(
                f"[NH3] {year} {site:10s} FLEX_TANK  ${res['total_usd_t_nh3']:6.1f}/t | "
                f"EL_CF={res['el_cf']:.2f} HB_CF={res['hb_cf']:.2f} H2={res['h2_buf_hours']:4.1f}h "
                f"NH3={res['nh3_tank_days']:4.1f}d BE_SMR=${res['co2_be_smr']:5.1f}"
            )

    # 2. Structural ablations on 4 representative regions (2035, dt_h=6)
    abl_sites = ("pilbara", "west_texas", "sweden_se1", "gujarat")
    abl_modes = [
        ("RIGID_HB_TANK", 0.85, H2_TANK_USD_KG, True),
        ("FLEX_HB_CAVERN", 0.20, H2_CAVERN_USD_KG, True),
        ("RIGID_HB_CAVERN", 0.85, H2_CAVERN_USD_KG, True),
        ("NO_NH3_TANK", 0.20, H2_TANK_USD_KG, False),
    ]
    for site in abl_sites:
        pv, wd = _load_cf(site, "2023")
        for mname, pmin, h2c, tank in abl_modes:
            res = solve_nh3_lp(pv, wd, year=2035, hb_p_min=pmin, h2_stor_usd_kg=h2c, allow_nh3_tank=tank, dt_h=6)
            r = {"site": site, "year": 2035, "mode": mname, "window": "1yr_2023", "dt_h": 6}
            r.update(res)
            rows.append(r)
            print(
                f"[ABL] 2035 {site:10s} {mname:16s} ${res['total_usd_t_nh3']:6.1f}/t | "
                f"H2={res['h2_buf_hours']:5.1f}h NH3={res['nh3_tank_days']:4.1f}d BESS={res['bess_mwh_mtpy']:6.0f}"
            )

    # 3. Matched dt_h=12 1yr_2023 reference + 5-year 2021-2025 drought validation (N=730 / 3,652)
    for site in ("pilbara", "sweden_se1"):
        pv1, wd1 = _load_cf(site, "2023")
        res12 = solve_nh3_lp(pv1, wd1, year=2035, hb_p_min=0.20, h2_stor_usd_kg=H2_TANK_USD_KG, allow_nh3_tank=True, dt_h=12)
        r12 = {"site": site, "year": 2035, "mode": "FLEX_HB_TANK_12H", "window": "1yr_2023_dt12h", "dt_h": 12}
        r12.update(res12)
        rows.append(r12)
        pv5, wd5 = _load_cf(site, "2021_2025")
        res5 = solve_nh3_lp(pv5, wd5, year=2035, hb_p_min=0.20, h2_stor_usd_kg=H2_TANK_USD_KG, allow_nh3_tank=True, dt_h=12)
        r5 = {"site": site, "year": 2035, "mode": "FLEX_HB_TANK_5YR", "window": "5yr_2021_2025", "dt_h": 12}
        r5.update(res5)
        rows.append(r5)
        print(
            f"[5YR] 2035 {site:10s} 1YR_12H=${res12['total_usd_t_nh3']:6.1f}/t vs "
            f"5YR_12H=${res5['total_usd_t_nh3']:6.1f}/t | "
            f"NH3={res12['nh3_tank_days']:4.1f}d -> {res5['nh3_tank_days']:4.1f}d"
        )

    with (out_dir / "nh3_dispatch_lp.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Saved nh3_dispatch_lp.csv ({len(rows)} LP solves)")


if __name__ == "__main__":
    run_all()
