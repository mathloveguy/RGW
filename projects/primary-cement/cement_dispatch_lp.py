"""Real 2023 (and 5-yr 2021-2025 drought) hourly ERA5 solar+wind HiGHS
capacity-expansion LP for flexible electrochemical cement manufacturing,
reusing the persistent SHA-256 cached Open-Meteo ERA5 JSONs at
workspace/agy/nitrogen_cycle/weather_cache/ (eliminating /tmp dependency).

Architectural hypothesis tested:
  Storing dry Ca(OH)2 / Mg(OH)2 precursor powder in concrete bulk silos costs
  $120/t_cap overnight (~$0.084/kWh_eq on 1,422 kWh/t WOLL; annualized
  $13.18/(t_cap*yr) = $0.00927/kWh_eq*yr) — roughly 1,400-2,500x cheaper than
  Li-ion BESS overnight (1,900-3,200x annualized). Does flexible electrochemical
  cement running on islanded solar+wind + silo buffering approach OPC ($69-74/t)?

Compares across 7 sites (pilbara, odisha, gujarat, bahia, sweden_se1, west_texas,
pohang) x 3 pathways x 2026 & 2035 RE/BESS/cell cost tiers, plus rigid-baseload
NO_SILO ablation and dt_h=2 hourly-resolution check via scipy.optimize.linprog
(method="highs-ipm" with "highs-ds" fallback).
Note: double-sided battery wear charges both b_ch and b_dis (conservative ~1.86x
single-side cycle wear); curtailment treats BESS round-trip loss as used.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from cement_chem import FARADAY_KAH_T_ECEM, PATHWAYS, crf

REPO_ROOT = Path(__file__).resolve().parents[2]
WEATHER_DIR = REPO_ROOT / "workspace" / "agy" / "nitrogen_cycle" / "weather_cache"


def _load_weather_cf(site: str, window: str = "2023") -> tuple[np.ndarray, np.ndarray]:
    """Convert Open-Meteo ERA5 hourly JSON into (cf_pv, cf_wind).

    Matches primary-iron/renewables.py physics uniformly across all 7 sites
    (zero per-site fudge factors):
      - PV: 1-axis-style irradiance scaling (GHI / 1000 * 0.88 system PR, capped 1.0)
      - Wind: IEC Class III 135 m hub (shear alpha=0.14 from 100 m), cut-in 2.5 m/s,
        rated 9.5 m/s, cut-out 25 m/s, 10% wake/availability loss.
    """
    import json
    p = WEATHER_DIR / f"{site}_{window}.json"
    with p.open() as f:
        d = json.load(f)
    ghi = np.asarray(d["hourly"]["shortwave_radiation"], dtype=np.float64)
    w100 = np.asarray(d["hourly"]["wind_speed_100m"], dtype=np.float64)
    pv = np.clip((ghi / 1000.0) * 0.88, 0.0, 1.0)
    v = w100 * (135.0 / 100.0) ** 0.14
    wd = np.zeros_like(v)
    ramp = (v >= 2.5) & (v < 9.5)
    wd[ramp] = ((v[ramp] - 2.5) / (9.5 - 2.5)) ** 3
    rated = (v >= 9.5) & (v <= 25.0)
    wd[rated] = 1.0
    wd *= 0.90  # 10% wake/electrical/avail loss
    return pv, wd

# Regional 2026 / 2035 solar, wind, BESS installed CAPEX (2025 USD/kW or $/kWh)
# Aligned transparently with Pillar 1 primary-iron benchmarks (no regional fudge)
TECH_COSTS = {
    2026: {
        "pv_usd_kw": 780.0,
        "pv_fom": 14.0,
        "wind_usd_kw": 1450.0,
        "wind_fom": 32.0,
        "bess_usd_kwh": 210.0,
        "bess_fom": 5.0,
        "bess_wear_usd_kwh": 0.008,
        "cell_mult": 1.00,
    },
    2035: {
        "pv_usd_kw": 520.0,
        "pv_fom": 10.0,
        "wind_usd_kw": 1150.0,
        "wind_fom": 26.0,
        "bess_usd_kwh": 120.0,
        "bess_fom": 3.5,
        "bess_wear_usd_kwh": 0.004,
        "cell_mult": 0.72,  # modular electro-chemical stack learning curve
    },
}

WACC_RE = 0.08
WACC_PLANT = 0.09
CRF_RE = crf(WACC_RE, 25.0)
CRF_BESS = crf(WACC_RE, 15.0)
CRF_PLANT = crf(WACC_PLANT, 25.0)
SILO_USD_PER_T_CAP = 120.0  # concrete bulk silo + screw handling ($120 per tonne stored peak!)
SILO_ANN_USD_T_CAP = SILO_USD_PER_T_CAP * crf(WACC_PLANT, 30.0) + 1.5  # ~$13.2/(t_cap * yr)
BESS_RTE = 0.86
BESS_C_RATE = 0.25  # 4-hr Li-ion battery


def solve_flex_cement_lp(
    cf_pv: np.ndarray,
    cf_wind: np.ndarray,
    elec_kwh_t: float,
    cell_capex_usd_t_yr: float,
    fixed_non_elec_usd_t: float,
    year: int = 2026,
    p_min: float = 0.10,
    allow_silo: bool = True,
    max_silo_t_per_t_yr: float = 0.25,  # up to ~90 days buffer
    dt_h: int = 6,  # 6-hour blocks across full 5-yr (or 1-yr) trace -> super fast exact LP
) -> dict:
    """Solve minimum-LCOC islanded solar+wind+BESS+silo capacity-expansion LP.

    Normalized to 1 tonne/h AVERAGE cement output (8,760 t/yr demand rate).
    Wait: easier & exact scaling -> normalize to 1 tonne/day? Even cleaner:
    normalize to 1 t/h average = 1.0 unit of output/h; annual output = 8,760 t/yr!
    Actually, divide all cost coefficients by 8,760 so objective is directly $/t cement!
    """
    tc = TECH_COSTS[year]
    # Sub-block average (energy-conserving downsampling over dt_h hours)
    n_raw = len(cf_pv)
    n_blk = n_raw // dt_h
    pv = cf_pv[: n_blk * dt_h].reshape(n_blk, dt_h).mean(axis=1)
    wd = cf_wind[: n_blk * dt_h].reshape(n_blk, dt_h).mean(axis=1)

    # Hours per year represented by each block
    T_tot_h = n_blk * dt_h
    yrs = T_tot_h / 8760.0
    # Annualized costs per unit capacity
    ann_pv = tc["pv_usd_kw"] * CRF_RE + tc["pv_fom"]  # $/kW-yr
    ann_wd = tc["wind_usd_kw"] * CRF_RE + tc["wind_fom"]  # $/kW-yr
    ann_bess = tc["bess_usd_kwh"] * CRF_BESS + tc["bess_fom"]  # $/kWh-yr
    # Electrochemical cell+plant annualized cost per (t/h) capacity:
    # 1 t/h = 8,760 t/yr nameplate!
    cell_capex_adj = cell_capex_usd_t_yr * tc["cell_mult"]
    ann_cell_per_tph = (cell_capex_adj * CRF_PLANT) * 8760.0  # $/((t/h)*yr)
    ann_silo_per_t = SILO_ANN_USD_T_CAP  # $/(t_cap*yr)

    # Normalize objective to $/t cement over `yrs` years (annual output = 8,760 t/yr -> total = 8760*yrs)
    # Wait: simplify by scaling every capacity cost by `1 / 8760.0` (exact annualized $/t cement)!
    # So total demand over trace = n_blk * dt_h tonnes (mean production = 1.0 t/h).
    scale_t = 1.0 / 8760.0
    # Decision vars:
    #   [0] K_pv (kW)
    #   [1] K_wd (kW)
    #   [2] E_bess (kWh)
    #   [3] K_cell (t/h nameplate)
    #   [4] S_max (t silo capacity)
    #   [5 : 5+N] prod_t (t/h instantaneous production rate)
    #   [5+N : 5+2N] b_ch_t (kW into battery)
    #   [5+2N : 5+3N] b_dis_t (kW out of battery)
    #   [5+3N : 5+4N] soc_t (kWh stored at END of block t)
    #   [5+4N : 5+5N] inv_t (t silo inventory at END of block t)
    N = n_blk
    i_pv, i_wd, i_eb, i_kc, i_sm = 0, 1, 2, 3, 4
    o_pr = 5
    o_ch = 5 + N
    o_di = 5 + 2 * N
    o_so = 5 + 3 * N
    o_in = 5 + 4 * N
    n_var = 5 + 5 * N

    from scipy.sparse import lil_matrix

    c = np.zeros(n_var, dtype=np.float64)
    c[i_pv] = ann_pv * scale_t
    c[i_wd] = ann_wd * scale_t
    c[i_eb] = ann_bess * scale_t
    c[i_kc] = ann_cell_per_tph * scale_t
    c[i_sm] = ann_silo_per_t * scale_t
    # Battery throughput wear (annualized to $/t cement)
    wear_per_kwh_blk = tc["bess_wear_usd_kwh"] * dt_h / (8760.0 * yrs)
    c[o_ch : o_ch + N] = wear_per_kwh_blk
    c[o_di : o_di + N] = wear_per_kwh_blk

    # Inequality constraints A_ub x <= b_ub
    # 1. Power balance (N): elec_kwh_t * prod_t + b_ch_t - b_dis_t - pv_t*K_pv - wd_t*K_wd <= 0
    # 2. Cell upper (N): prod_t - K_cell <= 0
    # 3. Cell p_min (N): p_min * K_cell - prod_t <= 0
    # 4. BESS charge rate (N): b_ch_t - C_rate * E_bess <= 0
    # 5. BESS discharge rate (N): b_dis_t - C_rate * E_bess <= 0
    # 6. BESS SoC upper (N): soc_t - E_bess <= 0
    # 7. Silo upper (N): inv_t - S_max <= 0
    n_ub = 7 * N
    A_ub = lil_matrix((n_ub, n_var), dtype=np.float64)
    b_ub = np.zeros(n_ub, dtype=np.float64)

    for t in range(N):
        # 1. Power balance
        r = t
        A_ub[r, o_pr + t] = elec_kwh_t
        A_ub[r, o_ch + t] = 1.0
        A_ub[r, o_di + t] = -1.0
        A_ub[r, i_pv] = -pv[t]
        A_ub[r, i_wd] = -wd[t]
        # 2. Cell upper
        r = N + t
        A_ub[r, o_pr + t] = 1.0
        A_ub[r, i_kc] = -1.0
        # 3. Cell lower (p_min)
        r = 2 * N + t
        A_ub[r, i_kc] = p_min
        A_ub[r, o_pr + t] = -1.0
        # 4. BESS ch rate
        r = 3 * N + t
        A_ub[r, o_ch + t] = 1.0
        A_ub[r, i_eb] = -BESS_C_RATE
        # 5. BESS dis rate
        r = 4 * N + t
        A_ub[r, o_di + t] = 1.0
        A_ub[r, i_eb] = -BESS_C_RATE
        # 6. BESS SoC cap
        r = 5 * N + t
        A_ub[r, o_so + t] = 1.0
        A_ub[r, i_eb] = -1.0
        # 7. Silo cap
        r = 6 * N + t
        A_ub[r, o_in + t] = 1.0
        A_ub[r, i_sm] = -1.0

    # Equality constraints A_eq x == b_eq
    # 1. BESS SoC wrap (N): soc_t - soc_{t-1} - dt*(sqrt(rte)*b_ch_t - b_dis_t/sqrt(rte)) = 0
    # 2. Silo inventory wrap (N): inv_t - inv_{t-1} - dt*prod_t = -dt * 1.0 (demand = 1.0 t/h)
    eta = math.sqrt(BESS_RTE)
    n_eq = 2 * N
    A_eq = lil_matrix((n_eq, n_var), dtype=np.float64)
    b_eq = np.zeros(n_eq, dtype=np.float64)

    for t in range(N):
        tm1 = (t - 1) % N
        r = t
        A_eq[r, o_so + t] = 1.0
        A_eq[r, o_so + tm1] = -1.0
        A_eq[r, o_ch + t] = -dt_h * eta
        A_eq[r, o_di + t] = dt_h / eta

        r = N + t
        A_eq[r, o_in + t] = 1.0
        A_eq[r, o_in + tm1] = -1.0
        A_eq[r, o_pr + t] = -dt_h
        b_eq[r] = -dt_h * 1.0

    bounds = [(0, None)] * n_var
    if not allow_silo:
        bounds[i_sm] = (0.0, 0.0)
        bounds[o_in : o_in + N] = [(0.0, 0.0)] * N
    else:
        bounds[i_sm] = (0.0, max_silo_t_per_t_yr * 8760.0)

    res = linprog(
        c,
        A_ub=A_ub.tocsc(),
        b_ub=b_ub,
        A_eq=A_eq.tocsc(),
        b_eq=b_eq,
        bounds=bounds,
        method="highs-ipm",
        options={"ipm_optimality_tolerance": 1e-6, "presolve": True},
    )
    if not res.success:
        res = linprog(c, A_ub=A_ub.tocsc(), b_ub=b_ub, A_eq=A_eq.tocsc(), b_eq=b_eq, bounds=bounds, method="highs-ds")
    if not res.success:
        raise RuntimeError(f"LP failed: {res.message}")

    x = res.x
    pv_usd = x[i_pv] * ann_pv * scale_t
    wd_usd = x[i_wd] * ann_wd * scale_t
    bess_usd = x[i_eb] * ann_bess * scale_t + float(np.sum(x[o_ch : o_ch + N] + x[o_di : o_di + N])) * wear_per_kwh_blk
    cell_usd = x[i_kc] * ann_cell_per_tph * scale_t
    silo_usd = x[i_sm] * ann_silo_per_t * scale_t
    tot_lp_usd = float(res.fun)
    check_err = abs((pv_usd + wd_usd + bess_usd + cell_usd + silo_usd) - tot_lp_usd)

    # Effective delivered electricity cost ($/MWh consumed by plant)
    lcoe_eff = ((pv_usd + wd_usd + bess_usd) / elec_kwh_t) * 1000.0
    # Curtailment fraction
    gen_mwh = float(np.sum(pv * x[i_pv] + wd * x[i_wd])) * dt_h / 1000.0
    used_mwh = float(np.sum(elec_kwh_t * x[o_pr : o_pr + N] + x[o_ch : o_ch + N] - x[o_di : o_di + N])) * dt_h / 1000.0
    curt_pct = 100.0 * max(0.0, gen_mwh - used_mwh) / max(gen_mwh, 1e-9)

    return {
        "status": "optimal",
        "pv_mw_per_mtpy": round(x[i_pv] / 8.760, 1),
        "wd_mw_per_mtpy": round(x[i_wd] / 8.760, 1),
        "bess_mwh_per_mtpy": round(x[i_eb] / 8.760, 1),
        "cell_oversize": round(x[i_kc], 3),
        "cell_cf": round(1.0 / max(x[i_kc], 1e-6), 3),
        "silo_days": round(x[i_sm] / 24.0, 1),
        "curtailment_pct": round(curt_pct, 1),
        "lcoe_eff_usd_mwh": round(lcoe_eff, 2),
        "pv_usd_t": round(pv_usd, 2),
        "wd_usd_t": round(wd_usd, 2),
        "bess_usd_t": round(bess_usd, 2),
        "cell_usd_t": round(cell_usd, 2),
        "silo_usd_t": round(silo_usd, 2),
        "fixed_opex_usd_t": round(fixed_non_elec_usd_t, 2),
        "total_usd_t_cement": round(tot_lp_usd + fixed_non_elec_usd_t, 2),
        "identity_err_usd_t": round(check_err, 6),
    }


def run_all() -> None:
    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    sites = ["pilbara", "odisha", "gujarat", "bahia", "sweden_se1", "west_texas", "pohang"]

    rows = []
    # Main sweep: 2026 & 2035 across 7 regions for E_SILICATE_WOLL (silo flex)
    # plus E_SILICATE_BASALT_SLAG & MG_SILICATE_CARBONATE in 2035!
    for year in (2026, 2035):
        for site in sites:
            pv_y, wd_y = _load_weather_cf(site)
            for pname in ("E_SILICATE_WOLL", "E_SILICATE_BASALT_SLAG", "MG_SILICATE_CARBONATE"):
                if year == 2026 and pname != "E_SILICATE_WOLL":
                    continue
                pw = PATHWAYS[pname]
                fixed_other = pw.feedstock_usd_t + pw.fixed_om_usd_t + pw.var_consum_usd_t
                res = solve_flex_cement_lp(
                    pv_y, wd_y, pw.elec_kwh_t, pw.capex_usd_t_yr, fixed_other,
                    year=year, p_min=pw.flex_p_min, allow_silo=True, dt_h=6,
                )
                row = {"site": site, "year": year, "pathway": pname, "mode": "SILO_FLEX", "window": "1yr_2023"}
                row.update(res)
                rows.append(row)
                print(
                    f"[LP] {year} {site:10s} {pname:22s} ${res['total_usd_t_cement']:6.1f}/t "
                    f"(CF={res['cell_cf']:.2f}, silo={res['silo_days']:4.1f}d, "
                    f"LCOE=${res['lcoe_eff_usd_mwh']:4.1f}, curt={res['curtailment_pct']:4.1f}%)"
                )

    # Silo ablation & hourly-resolution check (dt_h=2) on Pilbara, Sweden SE1, West Texas
    pw_w = PATHWAYS["E_SILICATE_WOLL"]
    fixed_w = pw_w.feedstock_usd_t + pw_w.fixed_om_usd_t + pw_w.var_consum_usd_t
    for site in ("pilbara", "sweden_se1", "west_texas"):
        pv_y, wd_y = _load_weather_cf(site)
        res_ns = solve_flex_cement_lp(
            pv_y, wd_y, pw_w.elec_kwh_t, pw_w.capex_usd_t_yr, fixed_w,
            year=2035, p_min=pw_w.flex_p_min, allow_silo=False, dt_h=6,
        )
        r_ns = {"site": site, "year": 2035, "pathway": "E_SILICATE_WOLL", "mode": "NO_SILO_FLEX", "window": "1yr_2023"}
        r_ns.update(res_ns)
        rows.append(r_ns)
        res_2h = solve_flex_cement_lp(
            pv_y, wd_y, pw_w.elec_kwh_t, pw_w.capex_usd_t_yr, fixed_w,
            year=2035, p_min=pw_w.flex_p_min, allow_silo=True, dt_h=2,
        )
        r_2h = {"site": site, "year": 2035, "pathway": "E_SILICATE_WOLL", "mode": "SILO_FLEX_2H", "window": "1yr_2023_dt2h"}
        r_2h.update(res_2h)
        rows.append(r_2h)
        print(
            f"[ABL] {site:10s} NO_SILO=${res_ns['total_usd_t_cement']:6.1f}/t | "
            f"2H_SILO=${res_2h['total_usd_t_cement']:6.1f}/t (silo={res_2h['silo_days']:.1f}d)"
        )

    # Wave 2: Matched dt_h=12 1yr_2023 refs + 5-year drought validation (2021-2025, 43,824 h, dt_h=12)
    for site in ("pilbara", "sweden_se1"):
        pv_1y, wd_1y = _load_weather_cf(site, window="2023")
        pw_w = PATHWAYS["E_SILICATE_WOLL"]
        fw_w = pw_w.feedstock_usd_t + pw_w.fixed_om_usd_t + pw_w.var_consum_usd_t
        res_12h = solve_flex_cement_lp(
            pv_1y, wd_1y, pw_w.elec_kwh_t, pw_w.capex_usd_t_yr, fw_w,
            year=2035, p_min=pw_w.flex_p_min, allow_silo=True, dt_h=12,
        )
        r_12h = {"site": site, "year": 2035, "pathway": "E_SILICATE_WOLL", "mode": "SILO_FLEX_12H", "window": "1yr_2023_dt12h"}
        r_12h.update(res_12h)
        rows.append(r_12h)
        print(
            f"[12H] {site:10s} E_SILICATE_WOLL        ${res_12h['total_usd_t_cement']:6.1f}/t "
            f"(silo={res_12h['silo_days']:4.1f}d, LCOE=${res_12h['lcoe_eff_usd_mwh']:4.1f})"
        )
        pv_5y, wd_5y = _load_weather_cf(site, window="2021_2025")
        for pname in ("E_SILICATE_WOLL", "MG_SILICATE_CARBONATE"):
            pw = PATHWAYS[pname]
            fixed_other = pw.feedstock_usd_t + pw.fixed_om_usd_t + pw.var_consum_usd_t
            res_5y = solve_flex_cement_lp(
                pv_5y, wd_5y, pw.elec_kwh_t, pw.capex_usd_t_yr, fixed_other,
                year=2035, p_min=pw.flex_p_min, allow_silo=True, dt_h=12,
            )
            r_5y = {"site": site, "year": 2035, "pathway": pname, "mode": "SILO_FLEX_5YR", "window": "5yr_2021_2025"}
            r_5y.update(res_5y)
            rows.append(r_5y)
            print(
                f"[5YR] {site:10s} {pname:22s} ${res_5y['total_usd_t_cement']:6.1f}/t "
                f"(silo={res_5y['silo_days']:4.1f}d, LCOE=${res_5y['lcoe_eff_usd_mwh']:4.1f})"
            )

    # Wave 2: Realistic Faradaic-efficiency sensitivity (FE_Ca = 0.75 vs 1.00 ideal) on E_SILICATE_WOLL
    elec_fe75 = (FARADAY_KAH_T_ECEM * 2.40) / 0.75 + 160.0  # 1,842.2 kWh/t (+420.5 kWh/t)
    for site in ("pilbara", "west_texas", "sweden_se1"):
        pv_y, wd_y = _load_weather_cf(site)
        res_fe = solve_flex_cement_lp(
            pv_y, wd_y, elec_fe75, pw_w.capex_usd_t_yr, fixed_w,
            year=2035, p_min=pw_w.flex_p_min, allow_silo=True, dt_h=6,
        )
        r_fe = {"site": site, "year": 2035, "pathway": "E_SILICATE_WOLL", "mode": "SILO_FLEX_FE75", "window": "1yr_2023"}
        r_fe.update(res_fe)
        rows.append(r_fe)
        print(
            f"[FE75] {site:10s} E_SILICATE_WOLL ${res_fe['total_usd_t_cement']:6.1f}/t "
            f"(silo={res_fe['silo_days']:4.1f}d, LCOE=${res_fe['lcoe_eff_usd_mwh']:4.1f})"
        )

    with (out_dir / "cement_dispatch_lp.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Saved cement_dispatch_lp.csv ({len(rows)} LP solves)")


if __name__ == "__main__":
    run_all()
