"""Behind-the-meter industrial solar PV (0/0.5/1.0/2.0 MW_dc) co-optimized with HTHP/E-boiler + TES (2025, EUR).

Tests across 5 European hubs (ES Madrid, IT-North Milan, FR Lyon, NL Rotterdam, DE-LU Ruhr;
strictly EUR ex-tax, zero FX pooling, zero PJM data):
  1. Hourly ERA5 2025 solar transposition (tilt=20 deg S, preceding-hour midpoint t-30m,
     NOCT=45 C, gamma=-0.38%/C, 14% loss, DC/AC=1.20) cross-checked against JRC PVGIS v5.3.
     DEA 2025 EUR commercial rooftop PV (EUR 904.10/kW_dc, FOM 1.3559%/yr, 37.5 yr) plus
     utility-scale ground-mount (EUR 594.86/kW_dc) & 25-yr life sensitivities.
  2. Exact HiGHS LP/MILP co-optimization of Gas + (HP90a 0.8/8 or E-b 2.0/8) + TES + BTM PV
     comparing zero-export vs wholesale spot-export (exp_price = max(0, spot); zero neg-price
     export!), explicitly decomposing PV self-consumption at spot <= 0 vs spot > 0 hours.
  3. Tariff interaction (Legacy vs Basis-A Fix50+t200 vs NCP_monthly) and utility %R_ref.
  4. Real metered industrial loads (VEA_62 1-shift daytime vs VEA_33 2-shift) in ES/IT-N/FR/DE-LU.
  5. Off-grid-import pure PV + TES + gas sensitivity in ES & IT-N + MACC ranking vs grid-only,
     plus PVGIS-typical-year yield sensitivity for sunny 2025 NL/DE-LU.

Epistemic status: AI-check modeled LP/MILP simulation only; no site bills, interconnection quotes,
human expert review, or realized emissions reductions.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone
from math import fsum

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import de_dispatch as ded
import eboiler_steam as ebs
import es_dispatch as esd
import fr_dispatch as frd
import nl_it_dispatch as nlit
import real_load_vfd as rlv
import tariff_revenue_neutral as trn

WACC = 0.07
PV_LIFE_SENS = 25.0
GAS_EFF = ebs.GAS_EFF_LHV
GAS_EF_TH = ebs.GAS_EF_TH
HUB_CITIES = {"ES": "madrid", "IT-N": "milan", "FR": "lyon", "NL": "rotterdam", "DE-LU": "ruhr"}
PV_SIZES = (0.0, 0.5, 1.0, 2.0)


def sha256_prefix(path: str, n: int = 12) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def load_pv_costs(real_load_dir: str) -> dict:
    p = os.path.join(real_load_dir, "pypsa_costs_2025.csv")
    vals = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            t, prm = r["technology"], r["parameter"]
            if t in ("solar-rooftop commercial", "solar-utility") and prm in ("investment", "FOM", "lifetime"):
                vals[(t, prm)] = float(r["value"])
    return {
        "sha": sha256_prefix(p),
        "roof": {
            "inv_kw": vals[("solar-rooftop commercial", "investment")],
            "fom_frac": vals[("solar-rooftop commercial", "FOM")] / 100.0,
            "life": vals[("solar-rooftop commercial", "lifetime")],
        },
        "util": {
            "inv_kw": vals[("solar-utility", "investment")],
            "fom_frac": vals[("solar-utility", "FOM")] / 100.0,
            "life": vals[("solar-utility", "lifetime")],
        },
    }


def pv_cf_aligned(era5_fp: str, target_dt_utc: list[datetime], tilt_deg: float = 20.0,
                  az_deg: float = 180.0, albedo: float = 0.20, loss: float = 0.14,
                  dc_ac: float = 1.20, noct: float = 45.0, gamma: float = -0.0038) -> tuple[np.ndarray, float, float]:
    """Compute hourly AC PV capacity factor (per MW_dc) strictly aligned to target_dt_utc."""
    j = json.load(open(era5_fp))
    lat = math.radians(float(j["latitude"]))
    lon_deg = float(j["longitude"])
    hr = j["hourly"]
    times = hr["time"]
    ghi = np.array([float(x or 0.0) for x in hr["shortwave_radiation"]])
    dni = np.array([float(x or 0.0) for x in hr["direct_normal_irradiance"]])
    dhi = np.array([float(x or 0.0) for x in hr["diffuse_radiation"]])
    tair = np.array([float(x if x is not None else 10.0) for x in hr["temperature_2m"]])
    beta = math.radians(tilt_deg)
    az_s = math.radians(az_deg)

    poa_map = {}
    cf_map = {}
    poa_sum = 0.0
    for i, ts in enumerate(times):
        dt_end = datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
        dt = dt_end - timedelta(minutes=30)  # preceding-hour radiation midpoint
        doy = dt.timetuple().tm_yday
        g = 2.0 * math.pi * (doy - 1 + (dt.hour + dt.minute / 60.0 - 12.0) / 24.0) / 365.0
        decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g)
                - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
                - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
        eot = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                        - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
        tst_min = (dt.hour * 60.0 + dt.minute) + 4.0 * lon_deg + eot
        ha = math.radians(tst_min / 4.0 - 180.0)
        cos_z = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)
        poa_i = 0.0
        if cos_z > 0.01:
            sin_z = math.sqrt(max(0.0, 1.0 - cos_z * cos_z))
            cos_az = max(-1.0, min(1.0, (math.sin(decl) - math.sin(lat) * cos_z) / max(math.cos(lat) * sin_z, 1e-9)))
            az_sun = math.acos(cos_az) if ha < 0 else (2.0 * math.pi - math.acos(cos_az))
            cos_inc = max(0.0, cos_z * math.cos(beta) + sin_z * math.sin(beta) * math.cos(az_sun - az_s))
            poa_i = dni[i] * cos_inc + dhi[i] * 0.5 * (1.0 + math.cos(beta)) + ghi[i] * albedo * 0.5 * (1.0 - math.cos(beta))
        tcell = tair[i] + (noct - 20.0) / 800.0 * poa_i
        p_dc = (poa_i / 1000.0) * (1.0 + gamma * (tcell - 25.0)) * (1.0 - loss)
        key = int(dt_end.timestamp())
        cf_map[key] = min(max(p_dc, 0.0), 1.0 / dc_ac)
        poa_map[key] = poa_i
        poa_sum += poa_i

    cf_arr = np.zeros(len(target_dt_utc), dtype=float)
    matched = 0
    for idx, dtu in enumerate(target_dt_utc):
        k = int(dtu.timestamp())
        if k in cf_map:
            cf_arr[idx] = cf_map[k]
            matched += 1
        else:
            # Verify any non-overlapping boundary hour (2024-12-31 23:00Z CET start) is strictly nighttime
            assert dtu.hour in (22, 23, 0, 1, 2, 3), f"Missing daytime UTC hour: {dtu}"
    assert matched >= 8759, f"Only matched {matched} UTC hours"
    return cf_arr, poa_sum / 1000.0, float(sum(cf_map.values()))


def get_grid_dt_utc(args) -> dict[str, list[datetime]]:
    fr_d = frd.load_year(args.fr, 2025)
    es_d = esd.load_year(args.es, 2025)
    sm = json.load(open(os.path.join(args.de, "smard_delu_2024_2025.json")))
    dts_de_u, _, _ = ded.load_smard_berlin(sm, 2025)
    nl_d = nlit.load_country(args.nlit, "NL", "ec_nl_price_2025.json", "ec_nl_power_2025.json",
                             "ec_nl_cbpf_2025.json", "ec_nl_price_2024.json", nlit.AMS, nlit.EF_NL)
    it_d = nlit.load_country(args.nlit, "IT-North", "ec_itn_price_2025.json", "ec_it_power_2025.json",
                             "ec_it_cbpf_2025.json", "ec_itn_price_2024.json", nlit.ROM, nlit.EF_IT)
    return {"FR": fr_d["dt_utc"], "DE-LU": dts_de_u, "ES": es_d["dt_utc"], "NL": nl_d["dt_utc"], "IT-N": it_d["dt_utc"]}


def solve_btm_pv_lp(
    demand: np.ndarray,
    cop: np.ndarray | float,
    cap_e_grid: float,
    cap_e_eq: float,
    tes_mwh: float,
    pv_gen: np.ndarray,
    spot_price: np.ndarray,
    lin_imp: np.ndarray,
    gas_price_fuel: float,
    export_mode: str = "spot",
    rte: float = 0.95,
    retention: float = ebs.TES_RET,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    no_dis_mask: np.ndarray | None = None,
    turpe_classes: np.ndarray | None = None,
    turpe_b_mw: np.ndarray | None = None,
    fixed_yr: float = 0.0,
) -> dict:
    """Exact HiGHS LP for BTM PV + (HP or E-boiler) + TES + Gas backup."""
    T = len(demand)
    d_arr = np.asarray(demand, dtype=float)
    cop_arr = np.full(T, float(cop), dtype=float) if np.ndim(cop) == 0 else np.asarray(cop, dtype=float)
    pv_arr = np.asarray(pv_gen, dtype=float)
    eta_c = eta_d = float(np.sqrt(rte))
    ch_cap = float((cap_e_eq * cop_arr).max()) if tes_mwh > 0 else 0.0
    dis_cap = float(d_arr.max()) if tes_mwh > 0 else 0.0

    # Variables: e_g(T), pv_use(T), pv_exp(T), pv_curt(T), g(T), c(T), d(T), s(T), [turpe(5)], [dem(n_d)]
    n_base = 8 * T
    off_eg, off_pu, off_px, off_pc, off_g, off_c, off_d, off_s = [k * T for k in range(8)]
    has_turpe = (turpe_classes is not None) and (turpe_b_mw is not None)
    d_terms = dem_terms or []
    n_tp = 5 if has_turpe else 0
    n_dm = len(d_terms)
    n_var = n_base + n_tp + n_dm
    off_tp = n_base
    off_dm = n_base + n_tp
    t_idx = np.arange(T)

    # Export price: strictly >= 0 (never export into negative prices!)
    exp_ok = (export_mode == "spot")
    exp_price = np.where(spot_price > 0.0, spot_price, 0.0) if exp_ok else np.zeros(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_eg:off_pu] = cap_e_grid
    ub[off_pu:off_px] = np.minimum(cap_e_eq, pv_arr)
    ub[off_px:off_pc] = np.where(spot_price > 0.0, pv_arr, 0.0) if exp_ok else 0.0
    ub[off_pc:off_g] = pv_arr
    ub[off_g:off_c] = d_arr / GAS_EFF
    ub[off_c:off_d] = ch_cap
    ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
    if no_dis_mask is not None:
        ub[off_d + np.where(no_dis_mask)[0]] = 0.0
    ub[off_s:n_base] = tes_mwh
    if n_tp + n_dm > 0:
        ub[n_base:] = cap_e_grid + 1.0

    cvec = np.zeros(n_var)
    cvec[off_eg:off_pu] = lin_imp
    cvec[off_px:off_pc] = -exp_price
    cvec[off_g:off_c] = gas_price_fuel
    if has_turpe:
        cvec[off_tp:off_tp + 5] = frd.marginal_power_weights(turpe_b_mw)
    for k, (_, rt) in enumerate(d_terms):
        cvec[off_dm + k] = rt

    # Equalities:
    #  (0) pv_use + pv_exp + pv_curt = pv_arr
    #  (1) cop*(e_g + pv_use) + gas_eff*g - c + d = demand
    #  (2) s_t - rho*s_{t-1} - eta_c*c_t + d_t/eta_d = 0
    rr = [
        t_idx, t_idx, t_idx,
        T + t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx,
        2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx,
    ]
    cc = [
        off_pu + t_idx, off_px + t_idx, off_pc + t_idx,
        off_eg + t_idx, off_pu + t_idx, off_g + t_idx, off_c + t_idx, off_d + t_idx,
        off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx,
    ]
    vv = [
        np.ones(T), np.ones(T), np.ones(T),
        cop_arr, cop_arr, np.full(T, GAS_EFF), np.full(T, -1.0), np.ones(T),
        np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d),
    ]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(3 * T, n_var)).tocsc()
    b_eq = np.concatenate([pv_arr, d_arr, np.zeros(T)])

    # Inequalities:
    #  (a) e_g + pv_use <= cap_e_eq
    ur = [t_idx, t_idx]
    uc = [off_eg + t_idx, off_pu + t_idx]
    uv = [np.ones(T), np.ones(T)]
    ub_l = [np.full(T, cap_e_eq)]
    r0 = T
    if has_turpe:
        for j in range(4):
            ur.append(np.array([r0, r0])); uc.append(np.array([off_tp + j, off_tp + j + 1]))
            uv.append(np.array([1.0, -1.0])); ub_l.append(np.array([0.0])); r0 += 1
        ur.append(r0 + t_idx); uc.append(off_eg + t_idx); uv.append(np.ones(T))
        ur.append(r0 + t_idx); uc.append(off_tp + turpe_classes); uv.append(np.full(T, -1.0))
        ub_l.append(np.zeros(T)); r0 += T
    for k, (msk, _) in enumerate(d_terms):
        idxs = np.where(msk)[0]
        m = len(idxs)
        if m == 0:
            continue
        ur.append(r0 + np.arange(m)); uc.append(off_eg + idxs); uv.append(np.ones(m))
        ur.append(r0 + np.arange(m)); uc.append(np.full(m, off_dm + k)); uv.append(np.full(m, -1.0))
        ub_l.append(np.zeros(m)); r0 += m

    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, n_var)).tocsc()
    b_ub = np.concatenate(ub_l)

    res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(f"BTM PV LP failed: {res.message}")

    x = res.x
    eg, pu, px, pc = x[off_eg:off_pu], x[off_pu:off_px], x[off_px:off_pc], x[off_pc:off_g]
    g, c, d, s = x[off_g:off_c], x[off_c:off_d], x[off_d:off_s], x[off_s:n_base]

    # Exact direct re-bill & conservation checks
    rebill = fsum(lin_imp * eg) - fsum(exp_price * px) + fsum(gas_price_fuel * g)
    if has_turpe:
        p_sub, _ = frd.turpe_net_fee(eg, turpe_classes, turpe_b_mw, np.zeros(5))
        rebill += float(p_sub)
    for msk, rt in d_terms:
        if np.any(msk):
            rebill += float(eg[msk].max()) * rt
    err = abs(rebill - float(res.fun))
    max_sim = float(np.max(np.minimum(c, d)))
    pv_bal = float(np.max(np.abs(pu + px + pc - pv_arr)))
    hb = float(np.max(np.abs(cop_arr * (eg + pu) + GAS_EFF * g - c + d - d_arr)))
    sb = float(np.max(np.abs(s - retention * np.roll(s, 1) - eta_c * c + d / eta_d)))
    cap_ov = float(np.max(eg + pu - cap_e_eq))
    neg_exp = float(px[spot_price <= 0.0].sum())

    assert err < 0.01, f"Rebill mismatch: {rebill:.4f} vs {res.fun:.4f}"
    assert max_sim < 1e-5, f"Simultaneous cycling: {max_sim}"
    assert pv_bal < 1e-5 and hb < 1e-5 and sb < 1e-5, f"Bal: pv={pv_bal}, hb={hb}, sb={sb}"
    assert cap_ov < 1e-5 and neg_exp < 1e-7, f"cap_ov={cap_ov}, neg_exp={neg_exp}"

    neg_sp = spot_price <= 0.0
    return dict(
        cost=float(res.fun) + fixed_yr, op_var=float(res.fun), err=err, max_sim=max_sim,
        eg=eg, pu=pu, px=px, pc=pc, g=g, c=c, d=d, s=s,
        imp_mwh=float(eg.sum()), imp_neg_mwh=float(eg[neg_sp].sum()), imp_pos_mwh=float(eg[~neg_sp].sum()),
        pv_gen_mwh=float(pv_arr.sum()), pv_use_mwh=float(pu.sum()),
        pv_use_neg=float(pu[neg_sp].sum()), pv_use_pos=float(pu[~neg_sp].sum()),
        pv_exp_mwh=float(px.sum()), pv_curt_mwh=float(pc.sum()),
        gas_th_mwh=float(g.sum() * GAS_EFF), elec_th_mwh=float((cop_arr * (eg + pu)).sum()),
        tes_cyc=float(d.sum() / tes_mwh) if tes_mwh > 0 else 0.0,
    )


def solve_btm_pv_milp(
    demand: np.ndarray, cop: float, cap_e: float, tes_mwh: float, pv_gen: np.ndarray,
    spot_price: np.ndarray, lin_imp: np.ndarray, gas_price_fuel: float,
    rte: float = 0.95, retention: float = ebs.TES_RET,
) -> dict:
    """Exact HiGHS MILP prohibiting simultaneous charge/discharge on all lin_imp <= 0 hours."""
    T = len(demand)
    d_arr = np.asarray(demand, dtype=float)
    pv_arr = np.asarray(pv_gen, dtype=float)
    eta_c = eta_d = float(np.sqrt(rte))
    ch_cap = cap_e * cop
    dis_cap = float(d_arr.max())
    neg_idx = np.where(lin_imp <= 0.0)[0]
    nb = len(neg_idx)

    n_base = 8 * T
    off_eg, off_pu, off_px, off_pc, off_g, off_c, off_d, off_s = [k * T for k in range(8)]
    off_b = n_base
    n_var = n_base + nb
    t_idx = np.arange(T)
    exp_price = np.where(spot_price > 0.0, spot_price, 0.0)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_eg:off_pu] = cap_e
    ub[off_pu:off_px] = np.minimum(cap_e, pv_arr)
    ub[off_px:off_pc] = np.where(spot_price > 0.0, pv_arr, 0.0)
    ub[off_pc:off_g] = pv_arr
    ub[off_g:off_c] = d_arr / GAS_EFF
    ub[off_c:off_d] = ch_cap
    ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
    ub[off_s:n_base] = tes_mwh
    if nb > 0:
        ub[off_b:] = 1.0

    cvec = np.zeros(n_var)
    cvec[off_eg:off_pu] = lin_imp
    cvec[off_px:off_pc] = -exp_price
    cvec[off_g:off_c] = gas_price_fuel
    integ = np.zeros(n_var, dtype=int)
    if nb > 0:
        integ[off_b:] = 1

    rr = [
        t_idx, t_idx, t_idx,
        T + t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx,
        2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx,
    ]
    cc = [
        off_pu + t_idx, off_px + t_idx, off_pc + t_idx,
        off_eg + t_idx, off_pu + t_idx, off_g + t_idx, off_c + t_idx, off_d + t_idx,
        off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx,
    ]
    vv = [
        np.ones(T), np.ones(T), np.ones(T),
        np.full(T, cop), np.full(T, cop), np.full(T, GAS_EFF), np.full(T, -1.0), np.ones(T),
        np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d),
    ]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(3 * T, n_var)).tocsc()
    b_eq = np.concatenate([pv_arr, d_arr, np.zeros(T)])

    ur = [t_idx, t_idx]
    uc = [off_eg + t_idx, off_pu + t_idx]
    uv = [np.ones(T), np.ones(T)]
    ub_l = [np.full(T, cap_e)]
    r0 = T
    if nb > 0:
        er, ec, ev, eb = [], [], [], []
        for j, t in enumerate(neg_idx):
            er.extend([r0, r0]); ec.extend([off_c + t, off_b + j]); ev.extend([1.0, -ch_cap]); eb.append(0.0); r0 += 1
            dh = min(dis_cap, float(d_arr[t]))
            er.extend([r0, r0]); ec.extend([off_d + t, off_b + j]); ev.extend([1.0, dh]); eb.append(dh); r0 += 1
        ur.append(np.array(er)); uc.append(np.array(ec)); uv.append(np.array(ev)); ub_l.append(np.array(eb))
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, n_var)).tocsc()
    b_ub = np.concatenate(ub_l)

    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub),
               constraints=[LinearConstraint(A_eq, b_eq, b_eq), LinearConstraint(A_ub, -np.inf, b_ub)],
               options={"mip_rel_gap": 1e-4, "time_limit": 30.0})
    if res.x is None:
        raise RuntimeError(f"BTM PV MILP failed: {res.message}")
    c_a, d_a = res.x[off_c:off_d], res.x[off_d:off_s]
    max_sim = float(np.max(np.minimum(c_a, d_a)))
    neg_dis = float(d_a[neg_idx].sum()) if nb > 0 else 0.0
    assert max_sim < 1e-5
    return dict(cost=float(res.fun), max_sim=max_sim, neg_dis=neg_dis, n_bin=nb,
                gap=float(getattr(res, "mip_gap", 0.0) or 0.0))


def run_combo(demand, g, des, kind, cap_e, tes, pv_mw, cf_arr, pv_spec, cat,
              export_mode="spot", pv_life=None, grid_cap=None):
    cop_arr = frd.lorenz_cop(g["temp"], 90.0, 0.42) if kind == "hp90a" else np.full(len(demand), ebs.EBOILER_ETA)
    lp_imp = g["price"] + des["tax_mwh"] + des["vol_net"]
    sc = des["sc_mask"]
    nd = (lp_imp <= 0.0) & (~sc if sc is not None else np.ones(len(lp_imp), dtype=bool))
    gcap = cap_e if grid_cap is None else grid_cap
    res = solve_btm_pv_lp(
        demand=demand, cop=cop_arr, cap_e_grid=gcap, cap_e_eq=cap_e, tes_mwh=tes,
        pv_gen=pv_mw * cf_arr, spot_price=g["price"], lin_imp=lp_imp,
        gas_price_fuel=g["gas_th"] * GAS_EFF, export_mode=export_mode,
        dem_terms=des.get("dem_terms"), no_dis_mask=nd,
        turpe_classes=des.get("turpe_classes"), turpe_b_mw=des.get("turpe_b_mw"),
        fixed_yr=des["fixed_yr"] if gcap > 0 else 0.0,
    )
    # Utility ex-tax network fee collected
    net_fee = (des["fixed_yr"] if gcap > 0 else 0.0) + fsum(des["vol_net"] * res["eg"])
    if des.get("turpe_classes") is not None and gcap > 0:
        p_sub, _ = frd.turpe_net_fee(res["eg"], des["turpe_classes"], des["turpe_b_mw"], np.zeros(5))
        net_fee += float(p_sub)
    for msk, rt in des.get("dem_terms") or []:
        if np.any(msk) and gcap > 0:
            net_fee += float(res["eg"][msk].max()) * rt

    # Capital costs (equipment + TES + PV)
    eb_a = dict(kind="eb" if kind == "eb" else "hp90a", cap_e=cap_e, tes=tes)
    inc_eq, ann_eq, fom_eq, vom_th = ebs.arch_annual_fixed(eb_a, cat, float(cop_arr.mean()), tes_mode="p5_25")
    pv_cap = pv_mw * 1000.0 * pv_spec["inv_kw"]
    pv_l = pv_spec["life"] if pv_life is None else pv_life
    pv_ann = pv_cap * ebs.crf(WACC, pv_l)
    pv_fom = pv_cap * pv_spec["fom_frac"]
    vom = res["gas_th_mwh"] * cat["gas_boiler"]["vom_other_19"] + res["elec_th_mwh"] * vom_th

    tot_ann = res["cost"] + ann_eq + fom_eq + pv_ann + pv_fom + vom
    lcoh = tot_ann / float(demand.sum())

    # Onsite heat CO2 (imports * MEF + gas * 224) and separate positive-price PV export credit
    onsite_avg = (fsum(g["avg_ci"] * res["eg"]) + GAS_EF_TH * res["gas_th_mwh"]) / 1000.0
    onsite_phy = (fsum(g["mef_phys"] * res["eg"]) + GAS_EF_TH * res["gas_th_mwh"]) / 1000.0
    exp_credit_avg = fsum(g["avg_ci"] * res["px"]) / 1000.0
    exp_credit_phy = fsum(g["mef_phys"] * res["px"]) / 1000.0
    return dict(
        res=res, lcoh=lcoh, tot_ann=tot_ann, net_fee=net_fee, rev_pct=100.0 * net_fee / g["r_ref"],
        gsh=100.0 * res["gas_th_mwh"] / float(demand.sum()),
        onsite_avg=onsite_avg, onsite_phy=onsite_phy,
        net_avg=onsite_avg - exp_credit_avg, net_phy=onsite_phy - exp_credit_phy,
        exp_credit_phy=exp_credit_phy, pv_cap=pv_cap, tot_cap=inc_eq + pv_cap,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--nlit", default="/tmp/rgw_heat/nl_it")
    ap.add_argument("--real-load", default="/tmp/rgw_heat/real_load")
    ap.add_argument("--btm", default="/tmp/rgw_heat/btm_pv")
    args = ap.parse_args()

    print("=" * 120)
    print("BEHIND-THE-METER INDUSTRIAL SOLAR PV (0/0.5/1.0/2.0 MW_dc) + HTHP/E-BOILER + TES AUDIT (2025, EUR ex-tax)")
    print("=" * 120)

    pv_costs = load_pv_costs(args.real_load)
    cat = ebs.load_dea_catalog(args.real_load)
    grids = trn.build_net_configs(args)
    dt_utcs = get_grid_dt_utc(args)
    vea_profs, _, tsv_sha, _ = rlv.load_vea_profiles(args.real_load)

    roof, util = pv_costs["roof"], pv_costs["util"]
    print(f"\n[1] DEA 2025 EUR PV parameters (pypsa_costs_2025.csv sha={pv_costs['sha']}, WACC=7%, VEA tsv={tsv_sha})")
    print(f"  Rooftop commercial: EUR {roof['inv_kw']:.2f}/kW_dc, FOM={100*roof['fom_frac']:.4f}%/yr, life={roof['life']:.1f} yr "
          f"(ann+FOM=EUR {roof['inv_kw']*1000*(ebs.crf(WACC, roof['life'])+roof['fom_frac']):,.0f}/MW_dc-yr)")
    print(f"  Utility ground-mnt: EUR {util['inv_kw']:.2f}/kW_dc, FOM={100*util['fom_frac']:.4f}%/yr, life={util['life']:.1f} yr "
          f"(ann+FOM=EUR {util['inv_kw']*1000*(ebs.crf(WACC, util['life'])+util['fom_frac']):,.0f}/MW_dc-yr)")

    cfs = {}
    pvgis_ey = {}
    print("\n  ERA5 2025 hourly PV yields (tilt=20 deg S, midpoint t-30m, NOCT=45C, loss=14%, DC/AC=1.20) vs JRC PVGIS v5.3:")
    for nm in ("ES", "IT-N", "FR", "NL", "DE-LU"):
        city = HUB_CITIES[nm]
        efp = os.path.join(args.btm, f"era5_rad_{city}_2025.json")
        pfp = os.path.join(args.btm, f"pvgis_{city}_tilt20.json")
        cf_arr, poa_y, ey_25 = pv_cf_aligned(efp, dt_utcs[nm])
        ey_pg = json.load(open(pfp))["outputs"]["totals"]["fixed"]["E_y"]
        cfs[nm] = cf_arr
        pvgis_ey[nm] = ey_pg
        print(f"    {nm:<5} ({city:<9}): sha={sha256_prefix(efp)}/{sha256_prefix(pfp)} | POA={poa_y:6.1f} | "
              f"ERA5_2025={ey_25:6.1f} vs PVGIS={ey_pg:6.1f} kWh/kWp ({100*(ey_25-ey_pg)/ey_pg:+5.1f}%) | CF={100*cf_arr.mean():5.2f}%")

    flat = np.ones(8760)
    gas_co2 = 8760.0 * GAS_EF_TH / 1000.0
    max_err = 0.0
    max_sim = 0.0

    # [2] Full 5-EUR flat 1.0 MW_th matrix under Fix50+t200 (zero_export vs spot_export)
    for exp_mode in ("zero", "spot"):
        print("\n" + "=" * 120)
        print(f"[2{'A' if exp_mode=='zero' else 'B'}] FLAT 1.0 MW_th | Fix50+t200 (Basis A) | PV export={exp_mode} | Commercial Rooftop PV (EUR 904/kW_dc, 37.5 yr)")
        print("=" * 120)
        for nm in ("ES", "IT-N", "FR", "NL", "DE-LU"):
            g = grids[nm]
            des = trn.make_design(g, "alpha_0.50")
            g_lcoh = g["gas_th"] + cat["gas_boiler"]["vom_other_19"]
            print(f"\n  --- {nm} ({HUB_CITIES[nm]}, Gas LCOH={g_lcoh:.2f}, R_ref={g['r_ref']:,.0f}, mef={g['mef_lbl']}) ---")
            print(f"  {'Arch + PV':<17} {'LCOH':>6} {'dLCOH':>6} {'Gas%':>5} {'%Rref':>6} | {'PVu_neg':>7} {'PVu_pos':>7} {'PVexp':>6} {'Curt%':>6} | "
                  f"{'dAvg%':>6} {'dPhy%':>6} {'netPhy%':>7} {'Ab_Phy':>7}")
            for kind, cap_e, lbl in (("hp90a", 0.8, "HP90a"), ("eb", 2.0, "E-b2/8")):
                base0 = None
                for pv_mw in PV_SIZES:
                    o = run_combo(flat, g, des, kind, cap_e, 8.0, pv_mw, cfs[nm], roof, cat, export_mode=exp_mode)
                    r = o["res"]
                    max_err = max(max_err, r["err"]); max_sim = max(max_sim, r["max_sim"])
                    if pv_mw == 0.0:
                        base0 = o
                    curt_pct = (100.0 * r["pv_curt_mwh"] / r["pv_gen_mwh"]) if pv_mw > 0 else 0.0
                    d_phy_on = o["onsite_phy"] - gas_co2
                    d_phy_nt = o["net_phy"] - gas_co2
                    ab_p = f"{(o['tot_ann'] - g_lcoh*8760)/(-d_phy_on):+6.0f}" if d_phy_on < -1.0 else "   n/a"
                    print(f"  {lbl+'+'+f'{pv_mw:.1f}MW':<17} {o['lcoh']:6.2f} {o['lcoh']-g_lcoh:+6.2f} {o['gsh']:4.1f}% {o['rev_pct']:5.1f}% | "
                          f"{r['pv_use_neg']:7.0f} {r['pv_use_pos']:7.0f} {r['pv_exp_mwh']:6.0f} {curt_pct:5.1f}% | "
                          f"{100*(o['onsite_avg']-gas_co2)/gas_co2:+5.1f}% {100*d_phy_on/gas_co2:+5.1f}% "
                          f"{100*d_phy_nt/gas_co2:+6.1f}% {ab_p:>7}")
                # Highlight marginal grid-import displacement at spot<=0 vs spot>0 from 0 -> 2.0 MW_dc
                o2 = run_combo(flat, g, des, kind, cap_e, 8.0, 2.0, cfs[nm], roof, cat, export_mode=exp_mode)
                r0, r2 = base0["res"], o2["res"]
                print(f"    [PV 0->2MW] dImp_neg={r2['imp_neg_mwh']-r0['imp_neg_mwh']:+7.0f} MWh | "
                      f"dImp_pos={r2['imp_pos_mwh']-r0['imp_pos_mwh']:+7.0f} MWh | dGas_th={r2['gas_th_mwh']-r0['gas_th_mwh']:+7.0f} MWh_th | "
                      f"exp_cred_phy={o2['exp_credit_phy']:5.1f} t")

    # [3] Tariff interaction (Legacy vs Fix50+t200 vs NCP_monthly) at 1.0 MW_dc PV (spot_export)
    print("\n" + "=" * 120)
    print("[3] TARIFF INTERACTION AT 1.0 MW_dc PV (spot_export, flat 1.0 MW_th): LCOH / %R_ref / dPhys% (onsite)")
    print("=" * 120)
    for nm in ("ES", "IT-N", "FR", "NL", "DE-LU"):
        g = grids[nm]
        parts = []
        for kind, cap_e, lbl in (("hp90a", 0.8, "HP90a"), ("eb", 2.0, "E-b2/8")):
            row = []
            for tk, tlbl in (("legacy", "Leg"), ("alpha_0.50", "F50"), ("ncp_mo", "NCP")):
                des = trn.make_design(g, tk)
                o = run_combo(flat, g, des, kind, cap_e, 8.0, 1.0, cfs[nm], roof, cat, export_mode="spot")
                row.append(f"{tlbl}={o['lcoh']:.2f}/{o['rev_pct']:.0f}%/{100*(o['onsite_phy']-gas_co2)/gas_co2:+.1f}%")
            parts.append(f"{lbl}: " + ", ".join(row))
        print(f"  {nm:<5}: " + " | ".join(parts))

    # [4] Real metered VEA_62 (1-shift daytime) & VEA_33 (2-shift) loads — ES, IT-N, FR, DE-LU
    print("\n" + "=" * 120)
    print("[4] REAL METERED VEA LOADS (VEA_62 1-shift & VEA_33 2-shift) | Fix50+t200 | 0 vs 1.0 vs 2.0 MW_dc PV (zero vs spot exp)")
    print("=" * 120)
    for nm in ("ES", "IT-N", "FR", "DE-LU"):
        g = grids[nm]
        des = trn.make_design(g, "alpha_0.50")
        for plbl in ("VEA_62 1-shift day", "VEA_33 2-shift wd"):
            dem = vea_profs[plbl]
            for kind, cap_e, lbl in (("hp90a", 0.8, "HP90a"), ("eb", 2.0, "E-b2/8")):
                out_s = []
                for pv_mw, em in ((0.0, "zero"), (1.0, "zero"), (1.0, "spot"), (2.0, "zero"), (2.0, "spot")):
                    o = run_combo(dem, g, des, kind, cap_e, 8.0, pv_mw, cfs[nm], roof, cat, export_mode=em)
                    cp = (100.0 * o["res"]["pv_curt_mwh"] / o["res"]["pv_gen_mwh"]) if pv_mw > 0 else 0.0
                    out_s.append(f"{pv_mw:.0f}{em[0]}:{o['lcoh']:.2f}/c{cp:.0f}%/{100*(o['onsite_phy']-gas_co2)/gas_co2:+.0f}%")
                print(f"  {nm:<5} {plbl[:6]} {lbl:<6}: " + " | ".join(out_s))

    # [5] Pure PV + TES + Gas (grid_cap=0) in ES & IT-N + Utility PV / 25yr / PVGIS-typical-year checks
    print("\n" + "=" * 120)
    print("[5] PURE PV + TES + GAS (grid_cap=0, zero-export) IN ES & IT-N + UTILITY PV / 25-yr / PVGIS SENSITIVITIES")
    print("=" * 120)
    for nm in ("ES", "IT-N"):
        g = grids[nm]
        des = trn.make_design(g, "spot_only")
        g_lcoh = g["gas_th"] + cat["gas_boiler"]["vom_other_19"]
        print(f"\n  {nm} pure PV (grid_cap=0, zero-export; Gas LCOH={g_lcoh:.2f}):")
        for kind, cap_e, lbl in (("hp90a", 0.8, "HP90a"), ("eb", 2.0, "E-b2/8")):
            for tes in (8.0, 24.0):
                for pv_mw in (1.0, 2.0, 4.0):
                    o = run_combo(flat, g, des, kind, cap_e, tes, pv_mw, cfs[nm], roof, cat, export_mode="zero", grid_cap=0.0)
                    r = o["res"]
                    cp = 100.0 * r["pv_curt_mwh"] / r["pv_gen_mwh"]
                    d_co2 = gas_co2 - o["onsite_phy"]
                    ab = (o["tot_ann"] - g_lcoh * 8760) / d_co2 if d_co2 > 1 else np.nan
                    print(f"    {lbl:<6} TES={tes:2.0f} PV={pv_mw:.0f}MW: LCOH={o['lcoh']:6.2f} ({o['lcoh']-g_lcoh:+6.2f}) | "
                          f"Gas={o['gsh']:4.1f}% Curt={cp:4.1f}% | dCO2={-100*d_co2/gas_co2:+5.1f}% | Ab={ab:+5.0f}/t")

    print("\n  Sensitivity: Utility-scale PV (EUR 595/kW_dc), 25-yr rooftop life, and PVGIS-typical-year scaling (NL/DE-LU):")
    for nm in ("ES", "FR", "NL", "DE-LU"):
        g = grids[nm]
        des = trn.make_design(g, "alpha_0.50")
        o_r0 = run_combo(flat, g, des, "eb", 2.0, 8.0, 0.0, cfs[nm], roof, cat, export_mode="spot")
        o_rf = run_combo(flat, g, des, "eb", 2.0, 8.0, 1.0, cfs[nm], roof, cat, export_mode="spot")
        o_25 = run_combo(flat, g, des, "eb", 2.0, 8.0, 1.0, cfs[nm], roof, cat, export_mode="spot", pv_life=PV_LIFE_SENS)
        o_ut = run_combo(flat, g, des, "eb", 2.0, 8.0, 1.0, cfs[nm], util, cat, export_mode="spot")
        pg_sc = pvgis_ey[nm] / float(cfs[nm].sum())
        o_pg = run_combo(flat, g, des, "eb", 2.0, 8.0, 1.0, cfs[nm] * pg_sc, roof, cat, export_mode="spot")
        print(f"    {nm:<5} E-b2/8+1MW(spot): 0PV={o_r0['lcoh']:.2f} | roof37.5={o_rf['lcoh']:.2f} | roof25={o_25['lcoh']:.2f} | "
              f"util37.5={o_ut['lcoh']:.2f} | PVGIS_sc({pg_sc:.3f})={o_pg['lcoh']:.2f}")

    # [6] Exact HiGHS MILP exclusivity check (E-b 2.0/8 + 1.0 MW_dc PV, spot_export, Fix50+t200 lin_imp <= 0 bins)
    print("\n" + "=" * 120)
    print("[6] EXACT HiGHS MILP EXCLUSIVITY CHECK (E-b 2.0/8 + 1.0 MW_dc PV, spot_export, <=0 lin_imp binaries)")
    print("=" * 120)
    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = grids[nm]
        des = trn.make_design(g, "alpha_0.50")
        lp_imp = g["price"] + des["tax_mwh"]
        # Use spot_only MILP check matching solve_btm_pv_milp (no demand var since E-b shifts peak-200 to 0.00 MW!)
        lp_o = run_combo(flat, g, trn.make_design(g, "spot_only"), "eb", 2.0, 8.0, 1.0, cfs[nm], roof, cat, export_mode="spot")
        ml_o = solve_btm_pv_milp(flat, ebs.EBOILER_ETA, 2.0, 8.0, 1.0 * cfs[nm], g["price"], g["price"], g["gas_th"] * GAS_EFF)
        print(f"  {nm:<5}: bins={ml_o['n_bin']:4d} | guardLP={lp_o['res']['cost']:10,.2f} (sim={lp_o['res']['max_sim']:.1e}) | "
              f"MILP={ml_o['cost']:10,.2f} (sim={ml_o['max_sim']:.1e}, neg_dis={ml_o['neg_dis']:.1f}, gap={ml_o['gap']:.1e}) | "
              f"diff={lp_o['res']['cost']-ml_o['cost']:+.2f} EUR")
    print(f"  Global LP checks: max|rebill-LP| = EUR {max_err:.6f}/yr, max_sim = {max_sim:.2e}")
    print("\nDONE BTM PV FLEX AUDIT")


if __name__ == "__main__":
    main()
