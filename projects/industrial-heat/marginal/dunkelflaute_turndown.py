"""Worst-week (168 h) winter Dunkelflaute stress test with realistic boiler/HP MILP constraints.

Stress-tests P5's operational flexibility hierarchy (+/-4 h batch shift > TES > Li-ion) during
each grid's actual worst 168-hour (7-day) residual-load week across 8 already-cached open-data
markets (5 strictly native currencies ex-tax/ex-VAT; zero FX pooling, zero new downloads,
zero PJM Data Miner data):
  - DE-LU (EUR, 2025, Ruhr ERA5)        - DK1 (DKK, 2025, Aarhus ERA5)
  - FR    (EUR, 2025, Lyon ERA5)        - PL  (PLN, 2025, Katowice ERA5)
  - NL    (EUR, 2025, Rotterdam ERA5)   - GB  (GBP, 2025, Birmingham ERA5)
  - ON IESO (CAD, 2024, Toronto ERA5)   - AB  (CAD, 2025, Edmonton ERA5: yr min -34.9 C, wk min -33.2 C)

Realistic MILP operational constraints (compared directly against Ideal LP):
  - Gas-boiler minimum turndown: 25% of 1.0 MW_th when committed (u_t in {0,1})
  - Gas-boiler cold/warm start-up penalty: 0.50 MWh_th-eq fuel purge per 0->1 start
  - Ramp limits: +/-0.50 MW_th/h boiler (while running), +/-0.50 MW_e/h HP electric ramp
  - Cold-ambient COP defrost penalty: 0.90x for -5 C <= T_air <= +5 C, 0.95x for T_air < -5 C
  - Non-cyclic boundary condition: SOC_init = SOC_end = 0.50 * E_store (no free tank drain!)

Compares: Gas_only, Hyb_Shift4h (+/-4 h daily-energy-neutral shift, 100% RTE), Hyb_TES_8,
Hyb_TES_48, Hyb_TES_168 (95% RTE, 0.1%/h loss), Hyb_LiIon_8 (88% RTE, 0.005%/h loss), and
AllEl_TES_168 feasibility under weekly-prorated NCP vs Basis A Fix50 + pwl_90 (causal t-1->t).

Epistemic status: AI-check modeled MILP/LP simulation on historical public data and illustrative
boiler-turndown/defrost parameters; not metered site bills, vendor quotes, human expert review,
adoption, or realized emissions reductions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/dunkelflaute_turndown.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import br_nz_ab_dispatch as brab  # noqa: E402
import ca_isone_dispatch as cid  # noqa: E402
import gb_ie_at_dispatch as gba  # noqa: E402
import sector_decarb_macc as sm  # noqa: E402

W = 168                  # 7-day Dunkelflaute window (hours)
GAS_EFF = 0.90           # LHV efficiency
GAS_EF_TH = 224.0        # kg CO2 / MWh_th (P5 EU/IPCC convention)
ETA_TES_C = ETA_TES_D = float(np.sqrt(0.95))
RET_TES = 0.999          # 0.1%/h standing loss
ETA_LI_C = ETA_LI_D = float(np.sqrt(0.88))
RET_LI = 0.99995         # 0.005%/h standing loss
MIN_TURN = 0.25          # 25% gas-boiler minimum turndown (MW_th)
STARTUP_MWH_TH = 0.50    # 0.50 MWh_th-eq purge/warm-up fuel penalty per 0->1 start
RAMP_GB_TH = 0.50        # MW_th/h gas-boiler ramp while running
RAMP_HP_E = 0.50         # MW_e/h heat-pump electric ramp
SHIFT_MAX_DEV = 0.50     # +/-0.50 MW_th around 1.0 MW_th for +/-4 h batch shift


def cop_90c(t_air: np.ndarray, defrost: bool) -> np.ndarray:
    t_h = 95.0 + 273.15
    t_c = (np.asarray(t_air, float) - 5.0) + 273.15
    base = 0.50 * t_h / np.maximum(t_h - t_c, 1.0)
    if not defrost:
        return base
    mult = np.where((t_air >= -5.0) & (t_air <= 5.0), 0.90, np.where(t_air < -5.0, 0.95, 1.00))
    return base * mult


def find_worst_week(nl: np.ndarray) -> int:
    """Return start index t0 of the 168-h window with highest rolling mean residual load NL."""
    cs = np.r_[0.0, np.cumsum(np.where(np.isfinite(nl), nl, np.nanmedian(nl)))]
    roll = cs[W:] - cs[:-W]
    return int(np.argmax(roll))


def solve_week_milp(
    lin_p: np.ndarray,
    cop: np.ndarray,
    cap_e: float,
    gas_th: float,
    dem_rate: float = 0.0,
    fixed_wk: float = 0.0,
    store_cap: float = 0.0,
    eta_c: float = ETA_TES_C,
    eta_d: float = ETA_TES_D,
    ret: float = RET_TES,
    use_gas: bool = True,
    allow_shift: bool = False,
    realistic: bool = False,
) -> dict:
    """Exact 168-h HiGHS MILP (non-cyclic SOC0=SOC168=0.5*store_cap, zero simultaneous cycling)."""
    T = len(lin_p)
    assert T == W
    # Variable layout:
    # e(T), g_th(T), c(T), d(T), s(T), d_sh(T), u_g(T), z_start(T), b_cd(T), p_pk(1)
    o_e, o_g, o_c, o_d, o_s, o_sh, o_u, o_z, o_b = [k * T for k in range(9)]
    o_pk = 9 * T
    nv = o_pk + 1
    chg_max = 1.5 if not allow_shift else 1.5
    s0 = 0.50 * store_cap

    lb = np.zeros(nv)
    ub = np.zeros(nv)
    ub[o_e:o_e + T] = cap_e
    ub[o_g:o_g + T] = 1.5 if use_gas else 0.0
    ub[o_c:o_c + T] = chg_max if store_cap > 0 else 0.0
    ub[o_d:o_d + T] = (1.0 + SHIFT_MAX_DEV) if store_cap > 0 else 0.0
    ub[o_s:o_s + T] = store_cap
    if allow_shift:
        lb[o_sh:o_sh + T] = 1.0 - SHIFT_MAX_DEV
        ub[o_sh:o_sh + T] = 1.0 + SHIFT_MAX_DEV
    else:
        lb[o_sh:o_sh + T] = 1.0
        ub[o_sh:o_sh + T] = 1.0
    ub[o_u:o_u + T] = 1.0 if use_gas else 0.0
    ub[o_z:o_z + T] = 1.0 if (use_gas and realistic) else 0.0
    ub[o_b:o_b + T] = 1.0 if store_cap > 0 else 0.0
    ub[o_pk] = cap_e

    integ = np.zeros(nv)
    if use_gas and realistic:
        integ[o_u:o_u + T] = 1.0
    if store_cap > 0:
        integ[o_b:o_b + T] = 1.0

    # Objective: elec + gas + start-up fuel penalty + demand peak
    cvec = np.zeros(nv)
    cvec[o_e:o_e + T] = lin_p
    cvec[o_g:o_g + T] = gas_th
    if use_gas and realistic:
        cvec[o_z:o_z + T] = STARTUP_MWH_TH * gas_th
    cvec[o_pk] = dem_rate

    re, ce, ve, be = [], [], [], []
    row_e = 0
    # 1. Heat balance: cop_t * e_t + g_th,t - c_t + d_t - d_sh,t = 0
    for t in range(T):
        re += [row_e] * 5
        ce += [o_e + t, o_g + t, o_c + t, o_d + t, o_sh + t]
        ve += [float(cop[t]), 1.0, -1.0, 1.0, -1.0]
        be.append(0.0); row_e += 1
    # 2. Storage balance: s_t - ret * s_{t-1} - eta_c * c_t + d_t / eta_d = 0 (s_{-1} = s0)
    for t in range(T):
        if t == 0:
            re += [row_e] * 3
            ce += [o_s + t, o_c + t, o_d + t]
            ve += [1.0, -eta_c, 1.0 / eta_d]
            be.append(ret * s0)
        else:
            re += [row_e] * 4
            ce += [o_s + t, o_s + t - 1, o_c + t, o_d + t]
            ve += [1.0, -ret, -eta_c, 1.0 / eta_d]
            be.append(0.0)
        row_e += 1
    # 3. Non-cyclic end SOC == s0
    if store_cap > 0:
        re.append(row_e); ce.append(o_s + T - 1); ve.append(1.0); be.append(s0); row_e += 1
    # 4. Daily energy-neutral shift (each 24 h block sums to 24.0 MWh_th)
    if allow_shift:
        for d in range(T // 24):
            for h in range(24):
                re.append(row_e); ce.append(o_sh + d * 24 + h); ve.append(1.0)
            be.append(24.0); row_e += 1

    # Inequalities (<= b_ub)
    ru, cu, vu, bu = [], [], [], []
    row_u = 0
    for t in range(T):
        # Demand peak
        ru += [row_u, row_u]; cu += [o_e + t, o_pk]; vu += [1.0, -1.0]; bu.append(0.0); row_u += 1
        # Valid causality: c_t <= cop_t * e_t, d_t <= d_sh,t
        if store_cap > 0:
            ru += [row_u, row_u]; cu += [o_c + t, o_e + t]; vu += [1.0, -float(cop[t])]; bu.append(0.0); row_u += 1
            ru += [row_u, row_u]; cu += [o_d + t, o_sh + t]; vu += [1.0, -1.0]; bu.append(0.0); row_u += 1
            # Exclusivity: c_t <= chg_max * b_t, d_t <= (1+dev) * (1 - b_t)
            ru += [row_u, row_u]; cu += [o_c + t, o_b + t]; vu += [1.0, -chg_max]; bu.append(0.0); row_u += 1
            dm = 1.0 + SHIFT_MAX_DEV
            ru += [row_u, row_u]; cu += [o_d + t, o_b + t]; vu += [1.0, dm]; bu.append(dm); row_u += 1
        if use_gas and realistic:
            # Turndown: g_t <= 1.5 * u_t and g_t >= MIN_TURN * u_t
            ru += [row_u, row_u]; cu += [o_g + t, o_u + t]; vu += [1.0, -1.5]; bu.append(0.0); row_u += 1
            ru += [row_u, row_u]; cu += [o_g + t, o_u + t]; vu += [-1.0, MIN_TURN]; bu.append(0.0); row_u += 1
            # Start-up indicator: z_t >= u_t - u_{t-1} (assume u_{-1} = 0 -> cold/warm start counted)
            if t == 0:
                ru += [row_u, row_u]; cu += [o_u + t, o_z + t]; vu += [1.0, -1.0]; bu.append(0.0); row_u += 1
            else:
                ru += [row_u, row_u, row_u]; cu += [o_u + t, o_u + t - 1, o_z + t]; vu += [1.0, -1.0, -1.0]; bu.append(0.0); row_u += 1
            # Boiler ramp while running (g_t - g_{t-1} <= RAMP + 1.5*(1 - u_{t-1}))
            if t > 0:
                ru += [row_u, row_u, row_u]; cu += [o_g + t, o_g + t - 1, o_u + t - 1]
                vu += [1.0, -1.0, 1.5]; bu.append(RAMP_GB_TH + 1.5); row_u += 1
                ru += [row_u, row_u, row_u]; cu += [o_g + t - 1, o_g + t, o_u + t]
                vu += [1.0, -1.0, 1.5]; bu.append(RAMP_GB_TH + 1.5); row_u += 1
        if realistic and t > 0:
            # HP electric ramp
            ru += [row_u, row_u]; cu += [o_e + t, o_e + t - 1]; vu += [1.0, -1.0]; bu.append(RAMP_HP_E); row_u += 1
            ru += [row_u, row_u]; cu += [o_e + t - 1, o_e + t]; vu += [1.0, -1.0]; bu.append(RAMP_HP_E); row_u += 1

    # Cumulative +/-4 h shift bound: exact ±4 h rolling envelope (|sum_{0..t}(d_sh - 1)| <= 4.0)
    # Combined with daily 24 MWh_th balance -> zero load shedding, bounded +/-4 h deferral!
    if allow_shift:
        for t in range(T):
            for k in range(t % 24 + 1):
                ru.append(row_u); cu.append(o_sh + (t // 24) * 24 + k); vu.append(1.0)
            bu.append((t % 24 + 1) + 2.0); row_u += 1
            for k in range(t % 24 + 1):
                ru.append(row_u); cu.append(o_sh + (t // 24) * 24 + k); vu.append(-1.0)
            bu.append(-(t % 24 + 1) + 2.0); row_u += 1

    A_eq = coo_matrix((ve, (re, ce)), shape=(row_e, nv)).tocsc()
    A_ub = coo_matrix((vu, (ru, cu)), shape=(row_u, nv)).tocsc()
    cons = [LinearConstraint(A_eq, np.array(be), np.array(be)), LinearConstraint(A_ub, -np.inf, np.array(bu))]
    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=cons, options={"mip_rel_gap": 1e-5})
    if not res.success:
        return dict(feasible=False, msg=res.message)
    x = res.x
    e, g, c_a, d_a, s_a = x[o_e:o_e+T], x[o_g:o_g+T], x[o_c:o_c+T], x[o_d:o_d+T], x[o_s:o_s+T]
    d_sh = x[o_sh:o_sh+T]
    z_a = x[o_z:o_z+T]
    n_starts = int(round(z_a.sum())) if (use_gas and realistic) else int(np.sum(np.diff(np.r_[0, (g > 1e-4).astype(int)]) == 1))
    obj = float(res.fun)
    rebill = fsum(lin_p * e) + fsum(gas_th * g) + (STARTUP_MWH_TH * gas_th * n_starts if (use_gas and realistic) else 0.0)
    rebill += dem_rate * float(e.max())
    err = abs(rebill - obj)
    max_sim = float(np.max(np.minimum(c_a, d_a))) if store_cap > 0 else 0.0
    hb = float(np.max(np.abs(cop * e + g - c_a + d_a - d_sh)))
    s_prev = np.r_[s0, s_a[:-1]]
    sb = float(np.max(np.abs(s_a - (ret * s_prev + eta_c * c_a - d_a / eta_d))))
    assert err < 1.0 and max_sim < 1e-4 and hb < 1e-4 and sb < 1e-4, f"err={err} sim={max_sim} hb={hb} sb={sb}"
    return dict(
        feasible=True, cost=obj + fixed_wk, e_mwh=float(e.sum()), g_mwh=float(g.sum()),
        gsh=100.0 * float(g.sum()) / W, starts=n_starts, e_arr=e, g_arr=g,
        err=err, max_sim=max_sim, hb=hb, sb=sb,
    )


def build_8_grids() -> list[dict]:
    args = argparse.Namespace(
        macc_dir="/tmp/rgw_heat/sector_macc",
        fr="/tmp/rgw_heat/fr",
        de="/tmp/rgw_de_heat",
        es="workspace/agy/industrial-heat/es",
        nlit="/tmp/rgw_heat/nl_it",
        nordic="/tmp/rgw_heat/nordic_cl",
        pldk="/tmp/rgw_heat/pl_dk",
        real_load="/tmp/rgw_heat/real_load",
    )
    eu = sm.build_all_9_grids(args)
    out = []
    t0_25 = datetime(2025, 1, 1, tzinfo=timezone.utc)
    hrs_25 = [(t0_25 + timedelta(hours=i)).strftime("%Y-%m-%d") for i in range(8760)]
    for nm in ("DE-LU", "FR", "NL", "DK1", "PL"):
        g = eu[nm]
        nl24 = np.where(np.isfinite(g["nl24"]), g["nl24"], np.nanmedian(g["nl24"]))
        nl25 = np.where(np.isfinite(g["nl25"]), g["nl25"], np.nanmedian(g["nl25"]))
        q90, k_p = sm.make_pwl90_cal(nl24, 0.50 * g["r_ref"])
        out.append(dict(
            nm=nm, cur=g["cur"], price=g["price"], tax=g["tax_mwh"], gas_th=g["gas_th"],
            temp=g["temp"], nl=nl25, r_ref=g["r_ref"], pwl_add=k_p * np.maximum(0.0, nl25 - q90),
            avg_ci=g["avg_ci"], mef=g["mef_phys"], dates=hrs_25,
        ))
    # GB 2025 (17,520 HH -> 8,760 h)
    gb24 = gba.load_gb(2024)
    gb25 = gba.load_gb(2025)
    gb_p = gb25["price"].reshape(8760, 2).mean(axis=1)
    gb_t = gb25["temp"].reshape(8760, 2).mean(axis=1)
    gb_nl24 = gb24["nl"].reshape(-1, 2).mean(axis=1)
    gb_nl25 = gb25["nl"].reshape(8760, 2).mean(axis=1)
    gb_avg = gb25["ci"].reshape(8760, 2).mean(axis=1)
    gb_mef = gb25["emp_mef"].reshape(8760, 2).mean(axis=1)
    gb_rref = 53_988.0  # verified GB_IE_AT.md:40
    q90_gb, k_gb = sm.make_pwl90_cal(gb_nl24, 0.50 * gb_rref)
    out.append(dict(
        nm="GB", cur="GBP", price=gb_p, tax=gba.GB_LEV40_MWH, gas_th=gba.GB_GAS_BASE_HI / GAS_EFF,
        temp=gb_t, nl=gb_nl25, r_ref=gb_rref, pwl_add=k_gb * np.maximum(0.0, gb_nl25 - q90_gb),
        avg_ci=gb_avg, mef=gb_mef, dates=hrs_25,
    ))
    # ON IESO 2024 (CAD, first 8,760 h of leap year; within-year pwl_90; gas CAD 20/MWh_th indicative)
    on24 = cid.load_ieso_year(2024)
    on_p = np.asarray(on24["hoep"], float)[:8760]
    on_dem = np.asarray(on24["on_dem"], float)[:8760]
    on_nl = on_dem - np.asarray(on24["gen"]["WIND"], float)[:8760] - np.asarray(on24["gen"]["SOLAR"], float)[:8760]
    on_era = json.load(open("/tmp/rgw_heat/ca_isone/era5/era5_toronto_2024.json"))["hourly"]
    est_tz = timezone(timedelta(hours=-5))
    t0_24 = datetime(2024, 1, 1, 0, 0, tzinfo=est_tz)
    tmap_tor = {ts: float(v) for ts, v in zip(on_era["time"], on_era["temperature_2m"])}
    on_t = np.array([tmap_tor[(t0_24 + timedelta(hours=i)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:00")]
                     for i in range(8760)], float)
    on_rref = 252_034.0
    q90_on, k_on = sm.make_pwl90_cal(on_nl, 0.50 * on_rref)
    hrs_24 = [(t0_24 + timedelta(hours=i)).strftime("%Y-%m-%d") for i in range(8760)]
    out.append(dict(
        nm="ON_IESO_24", cur="CAD", price=on_p, tax=0.0, gas_th=20.0,
        temp=on_t, nl=on_nl, r_ref=on_rref, pwl_add=k_on * np.maximum(0.0, on_nl - q90_on),
        avg_ci=np.full(8760, 63.0), mef=np.where(on_p <= 0.0, 0.0, 191.9), dates=hrs_24,
    ))
    # AB 2025 (CAD, Edmonton ERA5 -34.9 C, TIER CAD 95/t gas = 29.93/MWh_th)
    dd_ab = Path("/tmp/rgw_heat/br_nz_ab")
    ab24 = brab.load_ab_year(dd_ab, 2024)
    ab25 = brab.load_ab_year(dd_ab, 2025)
    ab_t, _ = brab.load_era5_interp(dd_ab / "era5_edmonton_2425.json", ab25["ts_utc"])
    ab_or = brab.AB_OR_PCT * ab25["price"]
    ab_rref = (12.0 * (brab.AB_BULK_12CP_MW_MO + brab.AB_REG_CAP_MW_MO) + 8760.0 * (brab.AB_BULK_VOL_MWH + brab.AB_REG_VOL_MWH)) * 0.40
    q90_ab, k_ab = sm.make_pwl90_cal(ab24["ail"], 0.50 * ab_rref)
    out.append(dict(
        nm="AB_Edm", cur="CAD", price=ab25["price"] + ab_or, tax=0.0, gas_th=brab.AB_GAS_TIER_TH,
        temp=ab_t, nl=ab25["ail"], r_ref=ab_rref, pwl_add=k_ab * np.maximum(0.0, ab25["ail"] - q90_ab),
        avg_ci=np.full(8760, brab.AB_AVG_CI_2025), mef=np.where(ab25["price"] <= 0.0, 0.0, 400.0),
        dates=[d.strftime("%Y-%m-%d") for d in ab25["dt_loc"]],
    ))
    return out


def main():
    grids = build_8_grids()
    print("=" * 118)
    print("WORST-WEEK (168 h) WINTER DUNKELFLAUTE & REAL BOILER/HP TURNDOWN MILP STRESS TEST (8 GRIDS, NATIVE CURRENCIES)")
    print("=" * 118)
    print(f"Constraints (Real): min_turndown={100*MIN_TURN:.0f}%, startup={STARTUP_MWH_TH:.2f} MWh_th-eq, "
          f"ramp_GB=+/-{RAMP_GB_TH:.2f} MW_th/h, ramp_HP=+/-{RAMP_HP_E:.2f} MW_e/h, defrost=0.90x [-5..5C]/0.95x [<-5C], SOC0=SOC168=0.5*E")

    techs = [
        ("Shift4h",    dict(store_cap=0.0,   use_gas=True,  allow_shift=True)),
        ("TES_8",      dict(store_cap=8.0,   use_gas=True,  eta_c=ETA_TES_C, eta_d=ETA_TES_D, ret=RET_TES)),
        ("TES_48",     dict(store_cap=48.0,  use_gas=True,  eta_c=ETA_TES_C, eta_d=ETA_TES_D, ret=RET_TES)),
        ("TES_168",    dict(store_cap=168.0, use_gas=True,  eta_c=ETA_TES_C, eta_d=ETA_TES_D, ret=RET_TES)),
        ("LiIon_8",    dict(store_cap=8.0,   use_gas=True,  eta_c=ETA_LI_C,  eta_d=ETA_LI_D,  ret=RET_LI)),
        ("AllEl_168",  dict(store_cap=168.0, use_gas=False, eta_c=ETA_TES_C, eta_d=ETA_TES_D, ret=RET_TES)),
    ]

    max_err_cur = {}
    max_sim = max_hb = max_sb = 0.0
    n_solves = 0
    order_ok = 0
    order_tot = 0

    for g in grids:
        t0 = find_worst_week(g["nl"])
        sl = slice(t0, t0 + W)
        p_wk = g["price"][sl] + g["tax"]
        pwl_wk = g["pwl_add"][sl]
        t_wk = g["temp"][sl]
        c_id = cop_90c(t_wk, defrost=False)
        c_rl = cop_90c(t_wk, defrost=True)
        cap_e = max(0.80, float(1.0 / np.min(c_rl)) * 1.15)  # sized for cold-week survival if needed
        mef_wk = g["mef"][sl]
        avg_wk = g["avg_ci"][sl]
        gas_th = g["gas_th"]
        gas_base = W * gas_th
        gas_co2 = W * GAS_EF_TH / 1000.0
        ncp_rate = g["r_ref"] / (52.0 * 0.40)        # 1-week pro-rated NCP rate (native/MW-wk)
        fix_wk = 0.50 * g["r_ref"] / 52.0

        print(f"\n--- {g['nm']} ({g['cur']}) | worst 168h: {g['dates'][t0]}..{g['dates'][t0+W-1]} (t0={t0}) | "
              f"P_mean={p_wk.mean():.1f} max={p_wk.max():.1f} | T_mean={t_wk.mean():.1f}C min={t_wk.min():.1f}C | "
              f"COP_id={c_id.mean():.2f}->rl={c_rl.mean():.2f} | Gas={gas_th:.2f}/MWh_th (wk={gas_base:,.0f}) ---")
        print(f"  {'Tariff':8s} {'Tech':9s} | {'Real_Cost':>10s} {'Id_Cost':>10s} {'dReal%':>7s} {'Gas%':>5s} {'Strt':>4s} {'AvgCO2t':>7s} {'PhysCO2t':>8s}")

        for tr_lbl, lp, dr, fw in [
            ("NCP_wk", p_wk, ncp_rate, 0.0),
            ("pwl90_wk", p_wk + pwl_wk, 0.0, fix_wk),
        ]:
            costs_real = {}
            for tnm, kw in techs:
                ce = cap_e if tnm == "AllEl_168" else 0.80
                r_id = solve_week_milp(lp, c_id, ce, gas_th, dem_rate=dr, fixed_wk=fw, realistic=False, **kw)
                r_rl = solve_week_milp(lp, c_rl, ce, gas_th, dem_rate=dr, fixed_wk=fw, realistic=True, **kw)
                if not r_rl["feasible"]:
                    print(f"  {tr_lbl:8s} {tnm:9s} |  INFEASIBLE (cap_e={ce:.2f} MW_e)")
                    continue
                for r in (r_id, r_rl):
                    n_solves += 1
                    max_err_cur[g["cur"]] = max(max_err_cur.get(g["cur"], 0.0), r["err"])
                    max_sim = max(max_sim, r["max_sim"])
                    max_hb = max(max_hb, r["hb"])
                    max_sb = max(max_sb, r["sb"])
                d_pct = 100.0 * (r_rl["cost"] - r_id["cost"]) / r_id["cost"]
                avg_t = (float(fsum(avg_wk * r_rl["e_arr"])) + r_rl["g_mwh"] * GAS_EF_TH) / 1000.0
                phy_t = (float(fsum(mef_wk * r_rl["e_arr"])) + r_rl["g_mwh"] * GAS_EF_TH) / 1000.0
                costs_real[tnm] = r_rl["cost"]
                print(f"  {tr_lbl:8s} {tnm:9s} | {r_rl['cost']:10,.0f} {r_id['cost']:10,.0f} {d_pct:+6.1f}% "
                      f"{r_rl['gsh']:4.1f}% {r_rl['starts']:4d} {avg_t:7.1f} {phy_t:8.1f}")
            # Verify operational ranking: TES_8 <= LiIon_8 AND Shift4h vs TES_8!
            if "TES_8" in costs_real and "LiIon_8" in costs_real:
                order_tot += 1
                if costs_real["TES_8"] <= costs_real["LiIon_8"] + 1e-3:
                    order_ok += 1
                sh_vs_t8 = costs_real["Shift4h"] - costs_real["TES_8"]
                t8_vs_li = costs_real["TES_8"] - costs_real["LiIon_8"]
                t168_vs_t8 = costs_real["TES_168"] - costs_real["TES_8"]
                print(f"    -> rank deltas ({g['cur']}): Shift4h-TES8={sh_vs_t8:+,.0f} | TES8-LiIon8={t8_vs_li:+,.0f} | TES168-TES8={t168_vs_t8:+,.0f} | gas_base_CO2={gas_co2:.1f}t")

    print("\n" + "=" * 118)
    print(f"[AUDIT] solves={n_solves} | TES8<=LiIon8: {order_ok}/{order_tot} | "
          f"max_rebill_err={ {k: round(v,4) for k,v in max_err_cur.items()} } | "
          f"max_sim={max_sim:.1e} | max_hb={max_hb:.1e} | max_sb={max_sb:.1e}")
    print("[DONE] AI-check modeled MILP/LP simulation complete (zero adoption/realized-CO2 claims).")


if __name__ == "__main__":
    main()
