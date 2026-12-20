"""Zero-TES-CAPEX industrial batch process load shifting vs TES vs Li-ion battery (2025).

Compares flexible industrial heat scheduling against an 8 MWh_th thermal energy storage
(TES) tank and an equivalent 3.2 MWh_e Li-ion battery across 8 diverse verified 2025 grids
in 4 strictly native currencies (ZERO FX pooling, ZERO PJM data, 100% read-only caches):

  EUR (4): FR (TURPE 7 LU + accise EI), DE-LU (std100 + IND_LEVIES), ES (6.1TD ex-IEE),
           NL (Liander MS + EB S5)
  AUD (2): AU SA1 (SAPN LBAD + ENV_FEE), AU VIC1 (CitiPower CLLV1 + ENV_FEE)
  USD (1): ERCOT HB_WEST (Oncor Trans 4CP + 80%r Dist)
  JPY (1): JP Kyushu FY2025 (Kyuden T&D HV 12-mo ratchet + RE_LEVY_FY25)

Plus real metered industrial profiles VEA_62 (1-shift) & VEA_33 (2-shift) on FR, DE-LU,
ES, and AU SA1 (from /tmp/rgw_heat/real_load/).

Exact transport-LP formulation for batch load shifting:
  - Rigid demand D_t (mean 1.0 MW_th); shiftable fraction f in {0.25, 0.50, 1.00}
  - Flow x_{t, delta} >= 0: heat due at hour t served at hour j = (t + delta) mod T
    with |delta| <= K (K in {2, 4, 8, 12} h), exact conservation sum_delta x_{t, delta} = f * D_t
  - Scheduling energy penalty pen in {0.00, 0.05} applied to shifted heat (delta != 0),
    yielding 100% RTE (pen=0) vs 95.24% RTE (pen=0.05) vs 95% TES RTE vs 88% Li-ion RTE
  - Verified exact heat conservation (< 1e-5), direct tariff re-billing (< 1.0 native unit/yr),
    max_sim < 1e-5, and exact HiGHS MILP exclusivity checks on negative/floor bins.

Epistemic status: AI-check modeled LP/MILP simulations only; no metered site bills, vendor
quotes, scheduling feasibility trials, human expert review, or realized emissions reductions.

Run from repository root:
  python3 projects/industrial-heat/marginal/process_shift_vs_tes.py
"""

from __future__ import annotations

import argparse
import os
import sys
from math import fsum
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import eboiler_steam as ebs  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import global_eboiler_revneut as gbr  # noqa: E402
import real_load_vfd as rlv  # noqa: E402
import tariff_revenue_neutral as trn  # noqa: E402

WACC = 0.07
TES_LIFE = 25.0
TES_FOM_FRAC = 0.01  # 1.0%/yr TES FOM matching EBOILER_STEAM.md / GLOBAL_EBOILER_REVNEUT.md
TES_ANN_FACTOR = ebs.crf(WACC, TES_LIFE) + TES_FOM_FRAC  # 0.095811
CRF_25 = ebs.crf(WACC, TES_LIFE)                         # 0.085811
TES_RET = 0.999
LI_RET = 0.99995     # ~0.005%/h self-discharge (~3.6%/mo)
LI_RTE = 0.88        # AC-AC round-trip efficiency


def solve_shift_tes_lp(
    demand: np.ndarray,
    cop: np.ndarray | float,
    cap_e: float,
    lin_price: np.ndarray,
    shift_k: int = 0,
    shift_f: float = 0.0,
    shift_pen: float = 0.0,
    tes_mwh: float = 0.0,
    tes_rte: float = 0.95,
    tes_ret: float = TES_RET,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    ratchet_spec: dict | None = None,
    turpe_classes: np.ndarray | None = None,
    turpe_b_mw: np.ndarray | None = None,
    no_dis_mask: np.ndarray | None = None,
    price_scale: float = 1.0,
) -> dict:
    """Exact HiGHS LP combining batch transport load shifting (+/-K h) and optional TES."""
    T = len(demand)
    d_arr = np.asarray(demand, float)
    cop_arr = np.full(T, float(cop), float) if np.ndim(cop) == 0 else np.asarray(cop, float)
    has_shift = (shift_k > 0) and (shift_f > 0.0)
    has_tes = tes_mwh > 0.0
    has_turpe = (turpe_classes is not None) and (turpe_b_mw is not None)
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    has_r = ratchet_spec is not None
    r_frac = float(ratchet_spec["r"]) if has_r else 0.0
    n_rvar = (1 if abs(r_frac - 1.0) < 1e-12 else 25) if has_r else 0
    n_tpow = 5 if has_turpe else 0

    deltas = list(range(-shift_k, shift_k + 1)) if has_shift else []
    nd = len(deltas)
    eta_c = eta_d = float(np.sqrt(tes_rte))
    ch_cap = float((cap_e * cop_arr).max()) if has_tes else 0.0
    dis_cap = float((d_arr.max() * (1.0 + shift_pen) if has_shift else d_arr.max())) if has_tes else 0.0

    # Variables: e(T), [c(T), d(T), s(T)], [x(nd*T)], [turpe(5)], [dem(n_dem)], [ratchet(n_rvar)]
    off_e = 0
    cur_off = T
    if has_tes:
        off_c, off_d, off_s = cur_off, cur_off + T, cur_off + 2 * T
        cur_off += 3 * T
    else:
        off_c = off_d = off_s = -1
    off_x = cur_off
    cur_off += nd * T
    off_tp = cur_off
    cur_off += n_tpow
    off_dm = cur_off
    cur_off += n_dem
    off_rv = cur_off
    n_var = cur_off + n_rvar

    t_idx = np.arange(T)
    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_e:off_e + T] = cap_e
    if has_tes:
        ub[off_c:off_c + T] = ch_cap
        ub[off_d:off_d + T] = dis_cap if has_shift else np.minimum(dis_cap, d_arr)
        if no_dis_mask is not None:
            ub[off_d + np.where(no_dis_mask)[0]] = 0.0
        ub[off_s:off_s + T] = tes_mwh
    if has_shift:
        # Each x_{t, delta} <= f * D_t
        for m in range(nd):
            ub[off_x + m * T:off_x + (m + 1) * T] = shift_f * d_arr
    if n_tpow + n_dem + n_rvar > 0:
        ub[off_tp:] = cap_e + 1.0

    cvec = np.zeros(n_var)
    cvec[off_e:off_e + T] = lin_price * price_scale
    if has_turpe:
        cvec[off_tp:off_tp + 5] = frd.marginal_power_weights(turpe_b_mw) * price_scale
    for k, (_, rt) in enumerate(d_terms):
        cvec[off_dm + k] = rt * price_scale
    if has_r:
        rates_r = np.asarray(ratchet_spec["rates"], float)
        if n_rvar == 1:
            cvec[off_rv] = float(rates_r.sum()) * price_scale
        else:
            cvec[off_rv + 12:off_rv + 24] = rates_r * price_scale

    # Equalities
    rr, cc, vv, b_list = [], [], [], []
    row_c = 0
    # (1) Heat balance at delivery hour j:
    #     cop_j * e_j [- c_j + d_j] - sum_delta (1+pen*I[delta!=0]) * x_{(j-delta)%T, delta} = (1-f) * D_j
    rr.append(row_c + t_idx); cc.append(off_e + t_idx); vv.append(cop_arr)
    if has_tes:
        rr.append(row_c + t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -1.0))
        rr.append(row_c + t_idx); cc.append(off_d + t_idx); vv.append(np.ones(T))
    if has_shift:
        for m, dl in enumerate(deltas):
            src_t = (t_idx - dl) % T
            mult = 1.0 + (shift_pen if dl != 0 else 0.0)
            rr.append(row_c + t_idx); cc.append(off_x + m * T + src_t); vv.append(np.full(T, -mult))
        b_list.append((1.0 - shift_f) * d_arr)
    else:
        b_list.append(d_arr)
    row_c += T

    # (2) Shift conservation at origin hour t: sum_delta x_{t, delta} = f * D_t
    if has_shift:
        for m in range(nd):
            rr.append(row_c + t_idx); cc.append(off_x + m * T + t_idx); vv.append(np.ones(T))
        b_list.append(shift_f * d_arr)
        row_c += T

    # (3) Cyclic TES balance
    if has_tes:
        rr.append(row_c + t_idx); cc.append(off_s + t_idx); vv.append(np.ones(T))
        rr.append(row_c + t_idx); cc.append(off_s + np.roll(t_idx, 1)); vv.append(np.full(T, -tes_ret))
        rr.append(row_c + t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -eta_c))
        rr.append(row_c + t_idx); cc.append(off_d + t_idx); vv.append(np.full(T, 1.0 / eta_d))
        b_list.append(np.zeros(T))
        row_c += T

    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(row_c, n_var)).tocsc()
    b_eq = np.concatenate(b_list)

    # Inequalities
    ur, uc, uv, ub_list = [], [], [], []
    r0 = 0
    if has_turpe:
        for j in range(4):
            ur.append(np.array([r0, r0])); uc.append(np.array([off_tp + j, off_tp + j + 1]))
            uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
        ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(np.ones(T))
        ur.append(r0 + t_idx); uc.append(off_tp + turpe_classes); uv.append(np.full(T, -1.0))
        ub_list.append(np.zeros(T)); r0 += T
    for k, (mask, _) in enumerate(d_terms):
        idxs = np.where(mask)[0]
        mm = len(idxs)
        if mm > 0:
            ur.append(r0 + np.arange(mm)); uc.append(off_e + idxs); uv.append(np.ones(mm))
            ur.append(r0 + np.arange(mm)); uc.append(np.full(mm, off_dm + k)); uv.append(np.full(mm, -1.0))
            ub_list.append(np.zeros(mm)); r0 += mm
    if has_r:
        mo_r = ratchet_spec["month_idx"]
        masks_r = ratchet_spec.get("masks") or [(mo_r == m) for m in range(12)]
        if n_rvar == 1:
            ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(np.ones(T))
            ur.append(r0 + t_idx); uc.append(np.full(T, off_rv)); uv.append(np.full(T, -1.0))
            ub_list.append(np.zeros(T)); r0 += T
        else:
            p_ann = off_rv + 24
            for m in range(12):
                idxs = np.where(masks_r[m])[0]
                mm = len(idxs)
                if mm > 0:
                    ur.append(r0 + np.arange(mm)); uc.append(off_e + idxs); uv.append(np.ones(mm))
                    ur.append(r0 + np.arange(mm)); uc.append(np.full(mm, off_rv + m)); uv.append(np.full(mm, -1.0))
                    ub_list.append(np.zeros(mm)); r0 += mm
                ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, p_ann]))
                uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
                ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, off_rv + 12 + m]))
                uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
                ur.append(np.array([r0, r0])); uc.append(np.array([p_ann, off_rv + 12 + m]))
                uv.append(np.array([r_frac, -1.0])); ub_list.append(np.array([0.0])); r0 += 1

    # Physically forbid TES self-dumping when combined with shiftable load:
    # TES can only charge from the HP (c_t <= cop_t * e_t) and discharge to serve demand (d_t <= q_t).
    if has_tes and has_shift:
        ur.append(r0 + t_idx); uc.append(off_c + t_idx); uv.append(np.ones(T))
        ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(-cop_arr)
        ub_list.append(np.zeros(T)); r0 += T
        ur.append(r0 + t_idx); uc.append(off_d + t_idx); uv.append(np.ones(T))
        for m, dl in enumerate(deltas):
            src_t = (t_idx - dl) % T
            mult = 1.0 + (shift_pen if dl != 0 else 0.0)
            ur.append(r0 + t_idx); uc.append(off_x + m * T + src_t); uv.append(np.full(T, -mult))
        ub_list.append((1.0 - shift_f) * d_arr); r0 += T
    if r0 > 0:
        A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, n_var)).tocsc()
        res = linprog(cvec, A_ub=A_ub, b_ub=np.concatenate(ub_list), A_eq=A_eq, b_eq=b_eq,
                      bounds=np.c_[lb, ub], method="highs")
    else:
        res = linprog(cvec, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed (k={shift_k}, f={shift_f}, tes={tes_mwh}): {res.message}")

    x = res.x
    e = x[off_e:off_e + T]
    lp_cost = float(res.fun) / price_scale
    rebill = fsum(lin_price * e)
    if has_turpe:
        p_sub, _ = frd.turpe_net_fee(e, turpe_classes, turpe_b_mw, np.zeros(5))
        rebill += float(p_sub)
    for mask, rt in d_terms:
        if np.any(mask):
            rebill += float(e[mask].max()) * rt
    if has_r:
        rates_r = np.asarray(ratchet_spec["rates"], float)
        masks_r = ratchet_spec.get("masks") or [(ratchet_spec["month_idx"] == m) for m in range(12)]
        pm = np.array([float(e[msk].max()) if np.any(msk) else 0.0 for msk in masks_r])
        bm = np.maximum(pm, r_frac * float(pm.max()))
        rebill += float(fsum(rates_r * bm))

    err = abs(rebill - lp_cost)
    assert err < 1.0, f"Rebill err {err:.4f}"
    max_sim = 0.0
    shifted_mwh = 0.0
    if has_tes:
        c_a, d_a, s_a = x[off_c:off_c + T], x[off_d:off_d + T], x[off_s:off_s + T]
        max_sim = float(np.max(np.minimum(c_a, d_a)))
        sb = float(np.max(np.abs(s_a - tes_ret * np.roll(s_a, 1) - eta_c * c_a + d_a / eta_d)))
        assert max_sim < 1e-5, f"max_sim={max_sim}"
        assert sb < 1e-5, f"sb={sb}"
    if has_shift:
        xm = x[off_x:off_x + nd * T].reshape(nd, T)
        cons_err = float(np.max(np.abs(xm.sum(axis=0) - shift_f * d_arr)))
        assert cons_err < 1e-5, f"shift cons err={cons_err}"
        for m, dl in enumerate(deltas):
            if dl != 0:
                shifted_mwh += float(xm[m].sum())
    return dict(cost=lp_cost, err=err, max_sim=max_sim, e=e, elec_mwh=float(e.sum()),
                peak_mw=float(e.max()), shifted_mwh=shifted_mwh)


def solve_liion_lp(
    demand: np.ndarray, cop: np.ndarray | float, cap_e: float, lin_price: np.ndarray,
    bat_mwh_e: float, bat_mw_e: float, bat_rte: float = LI_RTE, bat_ret: float = LI_RET,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    ratchet_spec: dict | None = None,
    turpe_classes: np.ndarray | None = None,
    turpe_b_mw: np.ndarray | None = None,
    no_dis_mask: np.ndarray | None = None,
    price_scale: float = 1.0,
) -> dict:
    """Equivalent electrical Li-ion battery behind the meter feeding HP load d_arr / cop."""
    T = len(demand)
    d_arr = np.asarray(demand, float)
    cop_arr = np.full(T, float(cop), float) if np.ndim(cop) == 0 else np.asarray(cop, float)
    hp_e = d_arr / cop_arr
    eta_c = eta_d = float(np.sqrt(bat_rte))
    has_turpe = (turpe_classes is not None) and (turpe_b_mw is not None)
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    has_r = ratchet_spec is not None
    r_frac = float(ratchet_spec["r"]) if has_r else 0.0
    n_rvar = (1 if abs(r_frac - 1.0) < 1e-12 else 25) if has_r else 0
    n_tpow = 5 if has_turpe else 0

    # Variables: e(T), bc(T), bd(T), soc(T), [turpe(5)], [dem], [ratchet]
    off_e, off_bc, off_bd, off_soc = 0, T, 2 * T, 3 * T
    off_tp = 4 * T
    off_dm = off_tp + n_tpow
    off_rv = off_dm + n_dem
    n_var = off_rv + n_rvar
    t_idx = np.arange(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_e:off_bc] = cap_e
    ub[off_bc:off_bd] = bat_mw_e
    ub[off_bd:off_soc] = np.minimum(bat_mw_e, hp_e)
    if no_dis_mask is not None:
        ub[off_bd + np.where(no_dis_mask)[0]] = 0.0
    ub[off_soc:off_tp] = bat_mwh_e
    if n_tpow + n_dem + n_rvar > 0:
        ub[off_tp:] = cap_e + 1.0

    cvec = np.zeros(n_var)
    cvec[off_e:off_bc] = lin_price * price_scale
    if has_turpe:
        cvec[off_tp:off_tp + 5] = frd.marginal_power_weights(turpe_b_mw) * price_scale
    for k, (_, rt) in enumerate(d_terms):
        cvec[off_dm + k] = rt * price_scale
    if has_r:
        rates_r = np.asarray(ratchet_spec["rates"], float)
        if n_rvar == 1:
            cvec[off_rv] = float(rates_r.sum()) * price_scale
        else:
            cvec[off_rv + 12:off_rv + 24] = rates_r * price_scale

    rr = [t_idx, t_idx, t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx]
    cc = [off_e + t_idx, off_bc + t_idx, off_bd + t_idx,
          off_soc + t_idx, off_soc + np.roll(t_idx, 1), off_bc + t_idx, off_bd + t_idx]
    vv = [np.ones(T), np.full(T, -1.0), np.ones(T),
          np.ones(T), np.full(T, -bat_ret), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, n_var)).tocsc()
    b_eq = np.concatenate([hp_e, np.zeros(T)])

    ur, uc, uv, ub_list = [], [], [], []
    r0 = 0
    if has_turpe:
        for j in range(4):
            ur.append(np.array([r0, r0])); uc.append(np.array([off_tp + j, off_tp + j + 1]))
            uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
        ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(np.ones(T))
        ur.append(r0 + t_idx); uc.append(off_tp + turpe_classes); uv.append(np.full(T, -1.0))
        ub_list.append(np.zeros(T)); r0 += T
    for k, (mask, _) in enumerate(d_terms):
        idxs = np.where(mask)[0]
        mm = len(idxs)
        if mm > 0:
            ur.append(r0 + np.arange(mm)); uc.append(off_e + idxs); uv.append(np.ones(mm))
            ur.append(r0 + np.arange(mm)); uc.append(np.full(mm, off_dm + k)); uv.append(np.full(mm, -1.0))
            ub_list.append(np.zeros(mm)); r0 += mm
    if has_r:
        mo_r = ratchet_spec["month_idx"]
        masks_r = ratchet_spec.get("masks") or [(mo_r == m) for m in range(12)]
        if n_rvar == 1:
            ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(np.ones(T))
            ur.append(r0 + t_idx); uc.append(np.full(T, off_rv)); uv.append(np.full(T, -1.0))
            ub_list.append(np.zeros(T)); r0 += T
        else:
            p_ann = off_rv + 24
            for m in range(12):
                idxs = np.where(masks_r[m])[0]
                mm = len(idxs)
                if mm > 0:
                    ur.append(r0 + np.arange(mm)); uc.append(off_e + idxs); uv.append(np.ones(mm))
                    ur.append(r0 + np.arange(mm)); uc.append(np.full(mm, off_rv + m)); uv.append(np.full(mm, -1.0))
                    ub_list.append(np.zeros(mm)); r0 += mm
                ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, p_ann]))
                uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
                ur.append(np.array([r0, r0])); uc.append(np.array([off_rv + m, off_rv + 12 + m]))
                uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
                ur.append(np.array([r0, r0])); uc.append(np.array([p_ann, off_rv + 12 + m]))
                uv.append(np.array([r_frac, -1.0])); ub_list.append(np.array([0.0])); r0 += 1

    if r0 > 0:
        res = linprog(cvec, A_ub=coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, n_var)).tocsc(),
                      b_ub=np.concatenate(ub_list), A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    else:
        res = linprog(cvec, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(f"Li-ion LP failed: {res.message}")

    x = res.x
    e, bc, bd, soc = x[off_e:off_bc], x[off_bc:off_bd], x[off_bd:off_soc], x[off_soc:off_tp]
    lp_cost = float(res.fun) / price_scale
    rebill = fsum(lin_price * e)
    if has_turpe:
        p_sub, _ = frd.turpe_net_fee(e, turpe_classes, turpe_b_mw, np.zeros(5))
        rebill += float(p_sub)
    for mask, rt in d_terms:
        if np.any(mask):
            rebill += float(e[mask].max()) * rt
    if has_r:
        rates_r = np.asarray(ratchet_spec["rates"], float)
        masks_r = ratchet_spec.get("masks") or [(ratchet_spec["month_idx"] == m) for m in range(12)]
        pm = np.array([float(e[msk].max()) if np.any(msk) else 0.0 for msk in masks_r])
        bm = np.maximum(pm, r_frac * float(pm.max()))
        rebill += float(fsum(rates_r * bm))
    err = abs(rebill - lp_cost)
    max_sim = float(np.max(np.minimum(bc, bd)))
    sb = float(np.max(np.abs(soc - bat_ret * np.roll(soc, 1) - eta_c * bc + bd / eta_d)))
    assert err < 1.0 and max_sim < 1e-5 and sb < 1e-5, f"Li-ion err={err} sim={max_sim} sb={sb}"
    return dict(cost=lp_cost, err=err, max_sim=max_sim, e=e, elec_mwh=float(e.sum()), peak_mw=float(e.max()))


def solve_comb_milp_check(
    demand: np.ndarray, cop: float, cap_e: float, lin_price: np.ndarray,
    shift_k: int, tes_mwh: float, floor_val: float = 0.0, price_scale: float = 1.0,
    time_limit: float = 30.0,
) -> dict:
    """Exact HiGHS MILP exclusivity check on <= floor_val bins for combined shift + TES."""
    T = len(demand)
    d_arr = np.asarray(demand, float)
    deltas = list(range(-shift_k, shift_k + 1)) if shift_k > 0 else []
    nd = len(deltas)
    eta_c = eta_d = float(np.sqrt(0.95))
    ch_cap = cap_e * cop
    dis_cap = float(d_arr.max())
    neg_idx = np.where(lin_price <= floor_val)[0]
    nb = len(neg_idx)
    off_e, off_c, off_d, off_s, off_x = 0, T, 2 * T, 3 * T, 4 * T
    off_b = 4 * T + nd * T
    n_var = off_b + nb
    t_idx = np.arange(T)

    lb = np.zeros(n_var); ub = np.full(n_var, np.inf)
    ub[off_e:off_c] = cap_e; ub[off_c:off_d] = ch_cap; ub[off_d:off_s] = dis_cap; ub[off_s:off_x] = tes_mwh
    for m in range(nd):
        ub[off_x + m * T:off_x + (m + 1) * T] = d_arr
    if nb > 0:
        ub[off_b:] = 1.0
    cvec = np.zeros(n_var); cvec[off_e:off_c] = lin_price * price_scale
    integ = np.zeros(n_var, dtype=int)
    if nb > 0:
        integ[off_b:] = 1

    rr, cc, vv, bl = [t_idx, t_idx, t_idx], [off_e + t_idx, off_c + t_idx, off_d + t_idx], [np.full(T, cop), np.full(T, -1.0), np.ones(T)], []
    if nd > 0:
        for m, dl in enumerate(deltas):
            rr.append(t_idx); cc.append(off_x + m * T + (t_idx - dl) % T); vv.append(np.full(T, -1.0))
        bl.append(np.zeros(T))
        for m in range(nd):
            rr.append(T + t_idx); cc.append(off_x + m * T + t_idx); vv.append(np.ones(T))
        bl.append(d_arr)
        srow = 2 * T
    else:
        bl.append(d_arr)
        srow = T
    rr.extend([srow + t_idx, srow + t_idx, srow + t_idx, srow + t_idx])
    cc.extend([off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx])
    vv.extend([np.ones(T), np.full(T, -TES_RET), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)])
    bl.append(np.zeros(T))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(srow + T, n_var)).tocsc()
    cons = [LinearConstraint(A_eq, np.concatenate(bl), np.concatenate(bl))]
    if nd > 0:
        # Same physical self-dumping prevention: c_t <= cop * e_t and d_t <= q_t
        pr_r, pr_c, pr_v, pr_b = [], [], [], []
        pr_r.extend([t_idx, t_idx]); pr_c.extend([off_c + t_idx, off_e + t_idx])
        pr_v.extend([np.ones(T), np.full(T, -cop)]); pr_b.append(np.zeros(T))
        pr_r.append(T + t_idx); pr_c.append(off_d + t_idx); pr_v.append(np.ones(T))
        for m, dl in enumerate(deltas):
            pr_r.append(T + t_idx); pr_c.append(off_x + m * T + (t_idx - dl) % T); pr_v.append(np.full(T, -1.0))
        pr_b.append(np.zeros(T))
        cons.append(LinearConstraint(
            coo_matrix((np.concatenate(pr_v), (np.concatenate(pr_r), np.concatenate(pr_c))), shape=(2 * T, n_var)).tocsc(),
            -np.inf, np.concatenate(pr_b)))
    if nb > 0:
        er, ec, ev, eb = [], [], [], []
        r0 = 0
        for j, t in enumerate(neg_idx):
            er.extend([r0, r0]); ec.extend([off_c + t, off_b + j]); ev.extend([1.0, -ch_cap]); eb.append(0.0); r0 += 1
            er.extend([r0, r0]); ec.extend([off_d + t, off_b + j]); ev.extend([1.0, dis_cap]); eb.append(dis_cap); r0 += 1
        cons.append(LinearConstraint(coo_matrix((ev, (er, ec)), shape=(r0, n_var)).tocsc(), -np.inf, np.array(eb)))
    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=cons,
               options={"mip_rel_gap": 1e-4, "time_limit": time_limit})
    if res.x is None:
        raise RuntimeError(f"MILP failed: {res.message}")
    c_a, d_a = res.x[off_c:off_d], res.x[off_d:off_s]
    max_sim = float(np.max(np.minimum(c_a, d_a)))
    neg_dis = float(d_a[neg_idx].sum()) if nb > 0 else 0.0
    assert max_sim < 1e-5
    return dict(cost=float(res.fun) / price_scale, n_bin=nb, neg_dis=neg_dis, max_sim=max_sim,
                gap=float(getattr(res, "mip_gap", 0.0) or 0.0))


def build_8_grids() -> dict[str, dict]:
    """Load 8 verified 2025 grids (4 EUR, 2 AUD, 1 USD, 1 JPY) read-only from existing caches."""
    class Args:
        fr = "/tmp/rgw_heat/fr"
        de = "/tmp/rgw_de_heat"
        es = "workspace/agy/industrial-heat/es"
        nlit = "/tmp/rgw_heat/nl_it"
        real_load = "/tmp/rgw_heat/real_load"

    eu_all = trn.build_net_configs(Args())
    gl_all, _ = gbr.load_all_grids()
    out = {}
    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = eu_all[nm]
        leg = g["legacy"]
        out[nm] = dict(
            cur="EUR", price=g["price"], temp=g["temp"], tax_mwh=g["tax_mwh"],
            floor_val=0.0, price_scale=1.0, r_ref=g["r_ref"], nl_sc=g["nl_sc"],
            avg_ci=g["avg_ci"], mef_phys=g["mef_phys"], phys_lbl=g["mef_lbl"],
            legacy_lbl=g["legacy_lbl"],
            legacy=dict(vol_net=leg["vol_net"], dem_terms=leg.get("dem_terms"), ratchet_spec=None,
                        turpe_classes=leg.get("turpe_classes"), turpe_b_mw=leg.get("turpe_b_mw"), sc_mask=None),
            vea=(nm in ("FR", "DE-LU", "ES")),
            milp=(nm in ("FR", "DE-LU")),
        )
    for nm in ("AU SA1", "AU VIC1", "ERCOT HB_WEST", "JP Kyushu"):
        g = gl_all[nm]
        lg = g["legacy"]
        out[nm] = dict(
            cur=g["cur"], price=g["price"], temp=g["temp"], tax_mwh=g["tax_mwh"],
            floor_val=g["floor_val"], price_scale=g["price_scale"], r_ref=g["r_ref"], nl_sc=g["nl_sc"],
            avg_ci=g["avg_ci"], mef_phys=g["mef_phys"], phys_lbl=g["phys_lbl"],
            legacy_lbl=g["legacy_lbl"],
            legacy=dict(vol_net=lg["vol_net"], dem_terms=lg.get("dem_terms"), ratchet_spec=lg.get("ratchet_spec"),
                        turpe_classes=None, turpe_b_mw=None, sc_mask=lg.get("sc_mask")),
            vea=(nm == "AU SA1"),
            milp=(nm in ("AU SA1", "ERCOT HB_WEST")),
        )
    return out


def make_tariff(g: dict, kind: str) -> dict:
    T = len(g["price"])
    if kind == "spot":
        return dict(vol_net=np.zeros(T), dem_terms=None, ratchet_spec=None,
                    turpe_classes=None, turpe_b_mw=None, fixed_yr=0.0, sc_mask=None)
    if kind == "legacy":
        lg = g["legacy"]
        return dict(vol_net=lg["vol_net"], dem_terms=lg.get("dem_terms"), ratchet_spec=lg.get("ratchet_spec"),
                    turpe_classes=lg.get("turpe_classes"), turpe_b_mw=lg.get("turpe_b_mw"),
                    fixed_yr=0.0, sc_mask=lg.get("sc_mask"))
    if kind == "Fix50+t200":
        sc = g["nl_sc"]
        rate = 0.50 * g["r_ref"] / 0.40
        return dict(vol_net=np.zeros(T), dem_terms=[(sc, rate)], ratchet_spec=None,
                    turpe_classes=None, turpe_b_mw=None, fixed_yr=0.50 * g["r_ref"], sc_mask=sc)
    raise ValueError(kind)


def run_opt(demand, cop, cap_e, g, des, **kw):
    lp = g["price"] + g["tax_mwh"] + des["vol_net"]
    sc = des["sc_mask"]
    nd = (lp <= g["floor_val"]) & (~sc if sc is not None else np.ones(len(lp), bool))
    if kw.get("liion"):
        r = solve_liion_lp(
            demand, cop, cap_e, lp, kw["bat_mwh_e"], kw["bat_mw_e"],
            dem_terms=des["dem_terms"], ratchet_spec=des["ratchet_spec"],
            turpe_classes=des["turpe_classes"], turpe_b_mw=des["turpe_b_mw"],
            no_dis_mask=nd, price_scale=g["price_scale"],
        )
    else:
        r = solve_shift_tes_lp(
            demand, cop, cap_e, lp,
            shift_k=kw.get("shift_k", 0), shift_f=kw.get("shift_f", 0.0), shift_pen=kw.get("shift_pen", 0.0),
            tes_mwh=kw.get("tes_mwh", 0.0),
            dem_terms=des["dem_terms"], ratchet_spec=des["ratchet_spec"],
            turpe_classes=des["turpe_classes"], turpe_b_mw=des["turpe_b_mw"],
            no_dis_mask=nd, price_scale=g["price_scale"],
        )
    r["bill"] = r["cost"] + des["fixed_yr"]
    r["avg_t"] = fsum(g["avg_ci"] * r["e"]) / 1000.0
    r["phy_t"] = fsum(g["mef_phys"] * r["e"]) / 1000.0
    return r


def main():
    print("=" * 118)
    print("ZERO-TES-CAPEX INDUSTRIAL PROCESS LOAD SHIFTING vs 8 MWh_th TES vs 3.2 MWh_e LI-ION (8 GRIDS, 4 NATIVE CURRENCIES)")
    print("=" * 118)
    grids = build_8_grids()
    vea_profs, _, tsv_sha, mast_sha = rlv.load_vea_profiles("/tmp/rgw_heat/real_load")
    flat = np.ones(8760)
    print(f"VEA SHA-256: tsv={tsv_sha}, master={mast_sha} | TES_ANN_FACTOR(CRF 7%/25y + 1% FOM)={TES_ANN_FACTOR:.6f} (CRF={CRF_25:.6f})")

    max_err, max_sim = 0.0, 0.0

    def rec(r, r0):
        nonlocal max_err, max_sim
        max_err = max(max_err, r["err"])
        max_sim = max(max_sim, r["max_sim"])
        sav = r0["bill"] - r["bill"]
        de = 100.0 * (r["elec_mwh"] - r0["elec_mwh"]) / r0["elec_mwh"]
        da = 100.0 * (r["avg_t"] - r0["avg_t"]) / r0["avg_t"]
        dp = 100.0 * (r["phy_t"] - r0["phy_t"]) / r0["phy_t"]
        return sav, de, da, dp

    # [1] Core Flat 1.0 MW_th, Const 2.5, 0.8 MW_e across all 8 grids (spot, legacy, Fix50+t200)
    print("\n[1] CORE FLAT 1.0 MW_th | Const COP=2.5 | cap_e=0.8 MW_e (Sav | dElec% | dAvg% | dPhys% | BE_TES/kWh_th)")
    configs = [
        ("sh2_f1_0%",  dict(shift_k=2,  shift_f=1.0,  shift_pen=0.0)),
        ("sh4_f25_0%", dict(shift_k=4,  shift_f=0.25, shift_pen=0.0)),
        ("sh4_f50_0%", dict(shift_k=4,  shift_f=0.50, shift_pen=0.0)),
        ("sh4_f1_0%",  dict(shift_k=4,  shift_f=1.0,  shift_pen=0.0)),
        ("sh4_f1_5%",  dict(shift_k=4,  shift_f=1.0,  shift_pen=0.05)),
        ("sh8_f1_0%",  dict(shift_k=8,  shift_f=1.0,  shift_pen=0.0)),
        ("sh8_f1_5%",  dict(shift_k=8,  shift_f=1.0,  shift_pen=0.05)),
        ("sh12_f1_0%", dict(shift_k=12, shift_f=1.0,  shift_pen=0.0)),
        ("TES_8MWh",   dict(tes_mwh=8.0)),
        ("sh4+TES4",   dict(shift_k=4,  shift_f=1.0,  shift_pen=0.0, tes_mwh=4.0)),
        ("Li_3.2MWh",  dict(liion=True, bat_mwh_e=3.2, bat_mw_e=0.40)),
    ]
    for nm, g in grids.items():
        print(f"\n  --- {nm} ({g['cur']}, legacy={g['legacy_lbl']}, R_ref={g['r_ref']:,.0f}, Phys={g['phys_lbl']}) ---")
        for tn in ("spot", "legacy", "Fix50+t200"):
            des = make_tariff(g, tn)
            r0 = run_opt(flat, 2.5, 0.8, g, des)
            max_err = max(max_err, r0["err"])
            res_map = {}
            print(f"    [{tn:<10}] rigid_bill={r0['bill']:12,.1f} pk={r0['peak_mw']:.2f}")
            for lbl, kw in configs:
                r = run_opt(flat, 2.5, 0.8, g, des, **kw)
                sav, de, da, dp = rec(r, r0)
                res_map[lbl] = sav
                print(f"      {lbl:<11} sav={sav:11,.0f} ({100*sav/max(r0['bill'],1):4.1f}%) pk={r['peak_mw']:.2f} "
                      f"dE={de:+5.2f}% Avg={da:+6.2f}% Phy={dp:+6.2f}%")
            s_tes = res_map["TES_8MWh"]
            be_r = s_tes / (8000.0 * TES_ANN_FACTOR)
            be_4 = (s_tes - res_map["sh4_f1_0%"]) / (8000.0 * TES_ANN_FACTOR)
            be_8 = (s_tes - res_map["sh8_f1_0%"]) / (8000.0 * TES_ANN_FACTOR)
            be_4_crf = (s_tes - res_map["sh4_f1_0%"]) / (8000.0 * CRF_25)
            be_c4 = (res_map["sh4+TES4"] - res_map["sh4_f1_0%"]) / (4000.0 * TES_ANN_FACTOR)
            print(f"      >> BE_TES/kWh_th (7%/25y+1%FOM): vs_rigid={be_r:+,.1f} | vs_sh4={be_4:+,.1f} (CRFonly={be_4_crf:+,.1f}) | "
                  f"vs_sh8={be_8:+,.1f} | comb4_vs_sh4(4MWh)={be_c4:+,.1f}")

    # [2] Oversized 1.6 MW_e (Const 2.5) & ERA5 90 C (eta_L=0.42, 0.8 MW_e) under spot & Fix50+t200
    print("\n[2] FLAT 1.0 MW_th | 1.6 MW_e (Const 2.5) & ERA5 90C (eta_L=0.42, 0.8 MW_e) under Fix50+t200 (and spot)")
    sub_cfg = [
        ("sh4_f1_0%", dict(shift_k=4, shift_f=1.0, shift_pen=0.0)),
        ("sh4_f1_5%", dict(shift_k=4, shift_f=1.0, shift_pen=0.05)),
        ("sh8_f1_0%", dict(shift_k=8, shift_f=1.0, shift_pen=0.0)),
        ("TES_8MWh",  dict(tes_mwh=8.0)),
        ("sh4+TES4",  dict(shift_k=4, shift_f=1.0, shift_pen=0.0, tes_mwh=4.0)),
    ]
    for nm, g in grids.items():
        cop90 = frd.lorenz_cop(g["temp"], t_sink_c=90.0, eta_l=0.42)
        for tag, cap_e, cop, tn in (
            ("1.6MW Const2.5", 1.6, 2.5, "Fix50+t200"),
            ("0.8MW ERA5_90C", 0.8, cop90, "spot"),
            ("0.8MW ERA5_90C", 0.8, cop90, "Fix50+t200"),
        ):
            des = make_tariff(g, tn)
            r0 = run_opt(flat, cop, cap_e, g, des)
            parts, smap = [], {}
            for lbl, kw in sub_cfg:
                r = run_opt(flat, cop, cap_e, g, des, **kw)
                sav, de, da, dp = rec(r, r0)
                smap[lbl] = sav
                parts.append(f"{lbl}:{sav:,.0f}({de:+.2f}%E/{dp:+.1f}%P)")
            be4 = (smap["TES_8MWh"] - smap["sh4_f1_0%"]) / (8000.0 * TES_ANN_FACTOR)
            be8 = (smap["TES_8MWh"] - smap["sh8_f1_0%"]) / (8000.0 * TES_ANN_FACTOR)
            print(f"  {nm:<13} {tag:<14} [{tn:<10}] | " + " | ".join(parts) + f" | BE4={be4:+,.1f} BE8={be8:+,.1f}")

    # [3] Real metered VEA_62 (1-shift, cap_e=2.0 MW_e) & VEA_33 (2-shift, cap_e=1.6 MW_e)
    print("\n[3] REAL METERED INDUSTRIAL LOADS: VEA_62 (cap_e=2.0 MW_e) & VEA_33 (cap_e=1.6 MW_e), Const 2.5")
    v_cfg = [
        ("sh4_f1_0%", dict(shift_k=4, shift_f=1.0, shift_pen=0.0)),
        ("sh8_f1_0%", dict(shift_k=8, shift_f=1.0, shift_pen=0.0)),
        ("TES_8MWh",  dict(tes_mwh=8.0)),
        ("sh4+TES4",  dict(shift_k=4, shift_f=1.0, shift_pen=0.0, tes_mwh=4.0)),
    ]
    for nm, g in grids.items():
        if not g["vea"]:
            continue
        for vkey, cap_e in (("VEA_62 1-shift day", 2.0), ("VEA_33 2-shift wd", 1.6)):
            dprof = np.asarray(vea_profs[vkey], float)
            for tn in ("legacy", "Fix50+t200"):
                des = make_tariff(g, tn)
                r0 = run_opt(dprof, 2.5, cap_e, g, des)
                parts, smap = [], {}
                for lbl, kw in v_cfg:
                    r = run_opt(dprof, 2.5, cap_e, g, des, **kw)
                    sav, de, da, dp = rec(r, r0)
                    smap[lbl] = sav
                    parts.append(f"{lbl}:{sav:,.0f}(pk{r['peak_mw']:.2f}/{dp:+.1f}%P)")
                be4 = (smap["TES_8MWh"] - smap["sh4_f1_0%"]) / (8000.0 * TES_ANN_FACTOR)
                be8 = (smap["TES_8MWh"] - smap["sh8_f1_0%"]) / (8000.0 * TES_ANN_FACTOR)
                print(f"  {nm:<6} {vkey[:6]} [{tn:<10}] r0={r0['bill']:10,.0f} | " + " | ".join(parts) + f" | BE4={be4:+,.1f} BE8={be8:+,.1f}")

    # [4] Exact HiGHS MILP exclusivity checks (Comb ±4h + 4 MWh_th TES, spot, <= floor_val bins)
    print("\n[4] Exact HiGHS MILP exclusivity checks (Comb sh4+TES4, spot, <= floor_val bins)")
    for nm, g in grids.items():
        if not g["milp"]:
            continue
        lp_p = g["price"] + g["tax_mwh"]
        glp = solve_shift_tes_lp(flat, 2.5, 0.8, lp_p, shift_k=4, shift_f=1.0, tes_mwh=4.0,
                                 no_dis_mask=(lp_p <= g["floor_val"]), price_scale=g["price_scale"])
        ml = solve_comb_milp_check(flat, 2.5, 0.8, lp_p, shift_k=4, tes_mwh=4.0,
                                   floor_val=g["floor_val"], price_scale=g["price_scale"])
        print(f"  {nm:<14} ({g['cur']}): bins={ml['n_bin']:4d} | guardLP={glp['cost']:11,.2f} vs MILP={ml['cost']:11,.2f} "
              f"(diff={glp['cost']-ml['cost']:+.2f}) | neg_dis={ml['neg_dis']:.1f} sim={ml['max_sim']:.1e} gap={ml['gap']:.1e}")
    # Also JP Kyushu no-levy floor check (<= 10.01 JPY/MWh, 437 bins!)
    g_ky = grids["JP Kyushu"]
    glp_ky = solve_shift_tes_lp(flat, 2.5, 0.8, g_ky["price"], shift_k=4, shift_f=1.0, tes_mwh=4.0,
                                no_dis_mask=(g_ky["price"] <= 10.01), price_scale=1e-3)
    ml_ky = solve_comb_milp_check(flat, 2.5, 0.8, g_ky["price"], shift_k=4, tes_mwh=4.0,
                                  floor_val=10.01, price_scale=1e-3)
    print(f"  {'JP Kyushu nl':<14} (JPY): bins={ml_ky['n_bin']:4d} | guardLP={glp_ky['cost']:11,.2f} vs MILP={ml_ky['cost']:11,.2f} "
          f"(diff={glp_ky['cost']-ml_ky['cost']:+.2f}) | neg_dis={ml_ky['neg_dis']:.1f} sim={ml_ky['max_sim']:.1e} gap={ml_ky['gap']:.1e}")

    print(f"\nGlobal LP audit: max|rebill - LP| = {max_err:.6f} native units | max_sim = {max_sim:.2e}")
    print("ALL PROCESS_SHIFT_VS_TES SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
