"""Split-temperature industrial heat cascade (75 C low-T + 130 C steam): HTHP + E-boiler + dual TES (2025, EUR).

Tests whether co-deploying a right-sized low-T HTHP (75 C) + oversized E-boiler (130 C steam + LT cascade)
+ temperature-stratified TES beats single-technology deployments (HTHP-only or E-boiler-only) across
5 EUR grids (FR, DE-LU, ES, NL, IT-North; strictly EUR ex-tax, zero FX pooling, zero PJM data):
  - Strict Second-Law exergy hierarchy: HP_LT feeds LT (75 C) bus and TES_LT only (NEVER HT 130 C!);
    E-boiler, Gas boiler, and TES_HT discharge may serve HT directly or cascade down to LT.
  - Compares 5 architectures on 1.0 MW_th split load (50% LT / 50% HT + 30/70, 70/30, 100/0 sensitivities):
      (a) Gas base (100% gas boiler)
      (b) Hybrid HP-only (0.5 MW_th HP_LT + 8 MWh TES_LT + gas)
      (c) Hybrid E-b-only (2.0 MW_e E-boiler + 8 MWh TES_HT + gas)
      (d) Stack HP+Eb (0.5 MW_th HP_LT + 1.5 MW_e E-boiler + 4 MWh TES_LT + 4 MWh TES_HT [+ 4+8 check])
      (e) Continuous global capacity-expansion LP (min LCOH over cap_HP, cap_EB, cap_TES_LT, cap_TES_HT,
          incremental grid connection above 0.8 MW_e at EUR 0 and EUR 200/kW_e).
  - Includes TES_LT cost sensitivity (P5 EUR 50/kWh_th vs physically eligible <100 C DEA 141 EUR 3.82/kWh_th),
    40 C waste-heat sensitivity (COP_LT = 3.80), DE-LU grid+gas CO2 shadow check (EUR 200/tCO2),
    real metered VEA_62 1-shift & VEA_33 2-shift loads, and exact HiGHS MILP exclusivity checks.

Epistemic status: AI-check modeled LP/MILP simulation only; no site bills, equipment quotes,
human expert review, or realized emissions reductions.
"""

from __future__ import annotations

import argparse
import os
import sys
from math import fsum

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import eboiler_steam as ebs
import fr_dispatch as frd
import real_load_vfd as rlv
import tariff_revenue_neutral as trn

WACC = 0.07
CONN_LIFE = 25.0
GAS_EFF = ebs.GAS_EFF_LHV
GAS_EF_TH = ebs.GAS_EF_TH
EB_ETA = ebs.EBOILER_ETA
RET = ebs.TES_RET
COP_LT_WH = 3.80   # 40 C waste heat -> 75 C sink (Lorenz eta_L ~ 0.484)


def unit_ann_costs(cat: dict, tes_lt_mode: str = "p5_25") -> dict:
    """Annualized EUR/(MW or MWh)-yr (CRF 7% + FOM) and VOM_other EUR/MWh_th."""
    eb, gb, hp, t141 = cat["eboiler"], cat["gas_boiler"], cat["hthp_125"], cat["tes_dea141"]
    hp_cap = hp["inv_25_dir"]                  # EUR/MW_th (1,044,562)
    eb_cap_e = eb["inv_25"] * EB_ETA           # EUR/MW_e  (94,011)
    t_ht_cap = cat["tes_p5"]["inv_25"]         # EUR/MWh_th (50,000, pressurized 130 C)
    if tes_lt_mode == "p5_25":
        t_lt_cap = cat["tes_p5"]["inv_25"]
        t_lt_ann = t_lt_cap * (ebs.crf(WACC, 25.0) + 0.01)
        t_lt_rte = 0.95
    elif tes_lt_mode == "dea141":
        t_lt_cap = t141["inv_25"]              # EUR 3,817.4/MWh_th (<100 C eligible!)
        t_lt_ann = t_lt_cap * ebs.crf(WACC, t141["life"]) + t141["fom_raw_20"]
        t_lt_rte = t141["rte"]
    else:
        raise ValueError(tes_lt_mode)
    return dict(
        hp_cap=hp_cap, hp_ann=hp_cap * ebs.crf(WACC, hp["life"]) + hp["fom_raw_19"], hp_vom=hp["vom_other_19"],
        eb_cap_e=eb_cap_e, eb_ann_e=eb_cap_e * ebs.crf(WACC, eb["life"]) + eb["fom_raw_19"] * EB_ETA, eb_vom=eb["vom_other_19"],
        gb_vom=gb["vom_other_19"],
        t_ht_cap=t_ht_cap, t_ht_ann=t_ht_cap * (ebs.crf(WACC, 25.0) + 0.01), t_ht_rte=0.95,
        t_lt_cap=t_lt_cap, t_lt_ann=t_lt_ann, t_lt_rte=t_lt_rte,
        conn_ann_mw=1000.0 * ebs.crf(WACC, CONN_LIFE),   # per EUR/kW_e per MW_e-yr
    )


def solve_cascade_lp(
    d_lt: np.ndarray,
    d_ht: np.ndarray,
    cop_lt: np.ndarray,
    lin_price: np.ndarray,
    gas_fuel: float,
    uc: dict,
    # Fixed capacities if opt_cap=False; upper bounds / ignored if opt_cap=True
    cap_hp_th: float = 0.0,
    cap_eb_e: float = 0.0,
    cap_tes_lt: float = 0.0,
    cap_tes_ht: float = 0.0,
    opt_cap: bool = False,
    conn_eur_kw: float = 0.0,
    conn_free_mw: float = 0.80,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    no_dis_mask: np.ndarray | None = None,
    turpe_classes: np.ndarray | None = None,
    turpe_b_mw: np.ndarray | None = None,
    fixed_yr: float = 0.0,
) -> dict:
    """Exact exergy-safe 2-bus (LT 75 C + HT 130 C) dispatch or capacity-expansion HiGHS LP."""
    T = len(d_lt)
    d_lt = np.asarray(d_lt, dtype=float)
    d_ht = np.asarray(d_ht, dtype=float)
    cop_lt = np.asarray(cop_lt, dtype=float)
    eta_ch_l = eta_dh_l = float(np.sqrt(uc["t_lt_rte"]))
    eta_ch_h = eta_dh_h = float(np.sqrt(uc["t_ht_rte"]))
    t_idx = np.arange(T)

    # Hourly variables (10 * T):
    #  0:e_hp, 1:e_eb_h, 2:e_eb_l, 3:g_h, 4:g_l, 5:c_h, 6:d_hh, 7:d_hl, 8:c_l, 9:d_l, 10:s_h, 11:s_l => 12 * T!
    n_base = 12 * T
    (o_ehp, o_ebh, o_ebl, o_gh, o_gl, o_ch, o_dhh, o_dhl, o_cl, o_dl, o_sh, o_sl) = [k * T for k in range(12)]
    has_turpe = (turpe_classes is not None) and (turpe_b_mw is not None)
    d_terms = dem_terms or []
    n_tp = 5 if has_turpe else 0
    n_dm = len(d_terms)
    n_cap = 5 if opt_cap else 0   # [cap_hp_th, cap_eb_e, cap_tes_lt, cap_tes_ht, cap_conn_add]
    n_var = n_base + n_tp + n_dm + n_cap
    o_tp = n_base
    o_dm = o_tp + n_tp
    o_cp = o_dm + n_dm

    max_dem = float((d_lt + d_ht).max())
    max_hp_e = (max_dem * 2.5 / max(cop_lt.min(), 0.5)) if (opt_cap or cap_hp_th > 0) else 0.0
    max_eb_e = 6.0 if opt_cap else cap_eb_e
    max_e_tot = max_hp_e + max_eb_e

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[o_ehp:o_ebh] = (max_dem * 2.5 / cop_lt) if opt_cap else np.minimum(cap_hp_th / cop_lt, d_lt / cop_lt + (max_dem if cap_tes_lt > 0 else 0.0))
    ub[o_ebh:o_ebl] = max_eb_e
    ub[o_ebl:o_gh] = max_eb_e
    ub[o_gh:o_gl] = d_ht / GAS_EFF
    ub[o_gl:o_ch] = d_lt / GAS_EFF
    ub[o_ch:o_dhh] = max_eb_e * EB_ETA if (opt_cap or cap_tes_ht > 0) else 0.0
    ub[o_dhh:o_dhl] = d_ht if (opt_cap or cap_tes_ht > 0) else 0.0
    ub[o_dhl:o_cl] = d_lt if (opt_cap or cap_tes_ht > 0) else 0.0
    ub[o_cl:o_dl] = (max_dem + max_eb_e * EB_ETA) if (opt_cap or cap_tes_lt > 0) else 0.0
    ub[o_dl:o_sh] = d_lt if (opt_cap or cap_tes_lt > 0) else 0.0
    if no_dis_mask is not None:
        ni = np.where(no_dis_mask)[0]
        ub[o_dhh + ni] = 0.0
        ub[o_dhl + ni] = 0.0
        ub[o_dl + ni] = 0.0
    ub[o_sh:o_sl] = 48.0 if opt_cap else cap_tes_ht
    ub[o_sl:n_base] = 48.0 if opt_cap else cap_tes_lt
    if n_tp + n_dm > 0:
        ub[o_tp:o_cp] = max_e_tot + 1.0
    if opt_cap:
        ub[o_cp + 0] = max_dem * 2.5   # cap_hp_th
        ub[o_cp + 1] = max_eb_e        # cap_eb_e
        ub[o_cp + 2] = 48.0            # cap_tes_lt
        ub[o_cp + 3] = 48.0            # cap_tes_ht
        ub[o_cp + 4] = max_e_tot       # cap_conn_add
    else:
        # Tight hourly cap on e_hp when fixed
        if cap_hp_th > 0:
            ub[o_ehp:o_ebh] = cap_hp_th / cop_lt
        else:
            ub[o_ehp:o_ebh] = 0.0

    cvec = np.zeros(n_var)
    cvec[o_ehp:o_ebh] = lin_price + cop_lt * uc["hp_vom"]
    cvec[o_ebh:o_ebl] = lin_price + EB_ETA * uc["eb_vom"]
    cvec[o_ebl:o_gh] = lin_price + EB_ETA * uc["eb_vom"]
    cvec[o_gh:o_gl] = gas_fuel + GAS_EFF * uc["gb_vom"]
    cvec[o_gl:o_ch] = gas_fuel + GAS_EFF * uc["gb_vom"]
    if has_turpe:
        cvec[o_tp:o_tp + 5] = frd.marginal_power_weights(turpe_b_mw)
    for k, (_, rt) in enumerate(d_terms):
        cvec[o_dm + k] = rt
    if opt_cap:
        cvec[o_cp + 0] = uc["hp_ann"]
        cvec[o_cp + 1] = uc["eb_ann_e"]
        cvec[o_cp + 2] = uc["t_lt_ann"]
        cvec[o_cp + 3] = uc["t_ht_ann"]
        cvec[o_cp + 4] = conn_eur_kw * uc["conn_ann_mw"]

    # Equalities (4 * T):
    #  0: HT bus:  0.99*e_eb_h + 0.90*g_h - c_h + d_hh = d_ht
    #  1: LT bus:  cop_lt*e_hp + 0.99*e_eb_l + 0.90*g_l - c_l + d_l + d_hl = d_lt
    #  2: TES_HT:  s_h[t] - RET*s_h[t-1] - eta_c*c_h[t] + (d_hh[t] + d_hl[t])/eta_d = 0
    #  3: TES_LT:  s_l[t] - RET*s_l[t-1] - eta_c*c_l[t] + d_l[t]/eta_d = 0
    rr = [
        t_idx, t_idx, t_idx, t_idx,
        T + t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx,
        2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx,
        3 * T + t_idx, 3 * T + t_idx, 3 * T + t_idx, 3 * T + t_idx,
    ]
    cc = [
        o_ebh + t_idx, o_gh + t_idx, o_ch + t_idx, o_dhh + t_idx,
        o_ehp + t_idx, o_ebl + t_idx, o_gl + t_idx, o_cl + t_idx, o_dl + t_idx, o_dhl + t_idx,
        o_sh + t_idx, o_sh + np.roll(t_idx, 1), o_ch + t_idx, o_dhh + t_idx, o_dhl + t_idx,
        o_sl + t_idx, o_sl + np.roll(t_idx, 1), o_cl + t_idx, o_dl + t_idx,
    ]
    vv = [
        np.full(T, EB_ETA), np.full(T, GAS_EFF), np.full(T, -1.0), np.ones(T),
        cop_lt, np.full(T, EB_ETA), np.full(T, GAS_EFF), np.full(T, -1.0), np.ones(T), np.ones(T),
        np.ones(T), np.full(T, -RET), np.full(T, -eta_ch_h), np.full(T, 1.0 / eta_dh_h), np.full(T, 1.0 / eta_dh_h),
        np.ones(T), np.full(T, -RET), np.full(T, -eta_ch_l), np.full(T, 1.0 / eta_dh_l),
    ]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(4 * T, n_var)).tocsc()
    b_eq = np.concatenate([d_ht, d_lt, np.zeros(2 * T)])

    # Inequalities
    ur, uc_l, uv, ub_l = [], [], [], []
    r0 = 0
    # Strict exergy anti-dumping: TES_HT cascade discharge d_hl + d_l <= d_lt (d_hl may NOT charge TES_LT!)
    ur.extend([r0 + t_idx, r0 + t_idx]); uc_l.extend([o_dl + t_idx, o_dhl + t_idx])
    uv.extend([np.ones(T), np.ones(T)]); ub_l.append(d_lt); r0 += T
    if opt_cap:
        # cop_lt*e_hp - cap_hp_th <= 0
        ur.extend([r0 + t_idx, r0 + t_idx]); uc_l.extend([o_ehp + t_idx, np.full(T, o_cp + 0)])
        uv.extend([cop_lt, np.full(T, -1.0)]); ub_l.append(np.zeros(T)); r0 += T
        # e_eb_h + e_eb_l - cap_eb_e <= 0
        ur.extend([r0 + t_idx, r0 + t_idx, r0 + t_idx]); uc_l.extend([o_ebh + t_idx, o_ebl + t_idx, np.full(T, o_cp + 1)])
        uv.extend([np.ones(T), np.ones(T), np.full(T, -1.0)]); ub_l.append(np.zeros(T)); r0 += T
        # s_l - cap_tes_lt <= 0
        ur.extend([r0 + t_idx, r0 + t_idx]); uc_l.extend([o_sl + t_idx, np.full(T, o_cp + 2)])
        uv.extend([np.ones(T), np.full(T, -1.0)]); ub_l.append(np.zeros(T)); r0 += T
        # s_h - cap_tes_ht <= 0
        ur.extend([r0 + t_idx, r0 + t_idx]); uc_l.extend([o_sh + t_idx, np.full(T, o_cp + 3)])
        uv.extend([np.ones(T), np.full(T, -1.0)]); ub_l.append(np.zeros(T)); r0 += T
        # e_hp + e_eb_h + e_eb_l - cap_conn_add <= conn_free_mw
        ur.extend([r0 + t_idx, r0 + t_idx, r0 + t_idx, r0 + t_idx])
        uc_l.extend([o_ehp + t_idx, o_ebh + t_idx, o_ebl + t_idx, np.full(T, o_cp + 4)])
        uv.extend([np.ones(T), np.ones(T), np.ones(T), np.full(T, -1.0)])
        ub_l.append(np.full(T, conn_free_mw)); r0 += T
    else:
        # e_eb_h + e_eb_l <= cap_eb_e
        ur.extend([r0 + t_idx, r0 + t_idx]); uc_l.extend([o_ebh + t_idx, o_ebl + t_idx])
        uv.extend([np.ones(T), np.ones(T)]); ub_l.append(np.full(T, cap_eb_e)); r0 += T

    if has_turpe:
        for j in range(4):
            ur.append(np.array([r0, r0])); uc_l.append(np.array([o_tp + j, o_tp + j + 1]))
            uv.append(np.array([1.0, -1.0])); ub_l.append(np.array([0.0])); r0 += 1
        ur.extend([r0 + t_idx, r0 + t_idx, r0 + t_idx, r0 + t_idx])
        uc_l.extend([o_ehp + t_idx, o_ebh + t_idx, o_ebl + t_idx, o_tp + turpe_classes])
        uv.extend([np.ones(T), np.ones(T), np.ones(T), np.full(T, -1.0)])
        ub_l.append(np.zeros(T)); r0 += T

    for k, (msk, _) in enumerate(d_terms):
        idxs = np.where(msk)[0]
        m = len(idxs)
        if m == 0:
            continue
        ur.extend([r0 + np.arange(m), r0 + np.arange(m), r0 + np.arange(m), r0 + np.arange(m)])
        uc_l.extend([o_ehp + idxs, o_ebh + idxs, o_ebl + idxs, np.full(m, o_dm + k)])
        uv.extend([np.ones(m), np.ones(m), np.ones(m), np.full(m, -1.0)])
        ub_l.append(np.zeros(m)); r0 += m

    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc_l))), shape=(r0, n_var)).tocsc()
    b_ub = np.concatenate(ub_l)

    res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    if not res.success:
        raise RuntimeError(f"Cascade LP failed: {res.message}")

    x = res.x
    ehp, ebh, ebl = x[o_ehp:o_ebh], x[o_ebh:o_ebl], x[o_ebl:o_gh]
    gh, gl = x[o_gh:o_gl], x[o_gl:o_ch]
    ch, dhh, dhl = x[o_ch:o_dhh], x[o_dhh:o_dhl], x[o_dhl:o_cl]
    cl, dl = x[o_cl:o_dl], x[o_dl:o_sh]
    sh, sl = x[o_sh:o_sl], x[o_sl:n_base]
    e_tot = ehp + ebh + ebl
    g_tot = gh + gl

    if opt_cap:
        chp, ceb, ctlt, ctht, cadd = [float(x[o_cp + i]) for i in range(5)]
    else:
        chp, ceb, ctlt, ctht = cap_hp_th, cap_eb_e, cap_tes_lt, cap_tes_ht
        cadd = max(0.0, float(e_tot.max()) - conn_free_mw)

    # Exact direct re-bill + fixed/VOM decomposition
    op_e_g = fsum(lin_price * e_tot) + fsum(gas_fuel * g_tot)
    if has_turpe:
        p_sub, _ = frd.turpe_net_fee(e_tot, turpe_classes, turpe_b_mw, np.zeros(5))
        op_e_g += float(p_sub)
    for msk, rt in d_terms:
        if np.any(msk):
            op_e_g += float(e_tot[msk].max()) * rt
    vom_tot = (fsum(cop_lt * ehp) * uc["hp_vom"] + fsum(EB_ETA * (ebh + ebl)) * uc["eb_vom"]
               + fsum(GAS_EFF * g_tot) * uc["gb_vom"])
    cap_ann_opt = (chp * uc["hp_ann"] + ceb * uc["eb_ann_e"] + ctlt * uc["t_lt_ann"]
                   + ctht * uc["t_ht_ann"] + cadd * conn_eur_kw * uc["conn_ann_mw"])
    rebill_primal = op_e_g + vom_tot + (cap_ann_opt if opt_cap else 0.0)
    err = abs(rebill_primal - float(res.fun))
    assert err < 0.01, f"Rebill err={err:.4f}: {rebill_primal:.4f} vs {res.fun:.4f}"

    # Exergy & conservation checks
    hb_ht = float(np.max(np.abs(EB_ETA * ebh + GAS_EFF * gh - ch + dhh - d_ht)))
    hb_lt = float(np.max(np.abs(cop_lt * ehp + EB_ETA * ebl + GAS_EFF * gl - cl + dl + dhl - d_lt)))
    sb_ht = float(np.max(np.abs(sh - RET * np.roll(sh, 1) - eta_ch_h * ch + (dhh + dhl) / eta_dh_h)))
    sb_lt = float(np.max(np.abs(sl - RET * np.roll(sl, 1) - eta_ch_l * cl + dl / eta_dh_l)))
    sim_ht = float(np.max(np.minimum(ch, dhh + dhl)))
    sim_lt = float(np.max(np.minimum(cl, dl)))
    assert max(hb_ht, hb_lt, sb_ht, sb_lt) < 1e-5, f"Bal: {hb_ht}, {hb_lt}, {sb_ht}, {sb_lt}"
    assert max(sim_ht, sim_lt) < 1e-5, f"Sim: ht={sim_ht}, lt={sim_lt}"

    # Total LCOH (including fixed network reservation, equipment/TES/conn CAPEX+FOM, VOM)
    tot_ann = op_e_g + fixed_yr + vom_tot + cap_ann_opt
    inc_capex = chp * uc["hp_cap"] + ceb * uc["eb_cap_e"] + ctlt * uc["t_lt_cap"] + ctht * uc["t_ht_cap"] + cadd * conn_eur_kw * 1000.0
    return dict(
        tot_ann=tot_ann, lcoh=tot_ann / float((d_lt + d_ht).sum()), inc_capex=inc_capex,
        op_bill=op_e_g + fixed_yr, e_tot=e_tot, g_tot=g_tot,
        hp_th_mwh=float((cop_lt * ehp).sum()), eb_ht_mwh=float((EB_ETA * ebh).sum()),
        eb_lt_mwh=float((EB_ETA * ebl).sum()), gas_th_mwh=float(g_tot.sum() * GAS_EFF),
        d_hl_mwh=float(dhl.sum()),
        gsh=100.0 * float(g_tot.sum() * GAS_EFF) / float((d_lt + d_ht).sum()),
        cap_hp_th=chp, cap_eb_e=ceb, cap_tes_lt=ctlt, cap_tes_ht=ctht, cap_conn_add=cadd,
        err=err, max_sim=max(sim_ht, sim_lt), mx_mw=float(e_tot.max()),
        op_var=float(res.fun),
    )


def solve_cascade_milp(d_lt, d_ht, cop_lt, lin_price, gas_fuel, uc,
                       cap_hp_th, cap_eb_e, cap_tes_lt, cap_tes_ht) -> dict:
    """Exact HiGHS MILP prohibiting simultaneous charge/discharge on BOTH TES_HT & TES_LT at <=0 price."""
    T = len(d_lt)
    eta_c = eta_d = float(np.sqrt(0.95))
    neg_idx = np.where(lin_price <= 0.0)[0]
    nb = len(neg_idx)
    n_base = 12 * T
    (o_ehp, o_ebh, o_ebl, o_gh, o_gl, o_ch, o_dhh, o_dhl, o_cl, o_dl, o_sh, o_sl) = [k * T for k in range(12)]
    o_bh, o_bl = n_base, n_base + nb
    n_var = n_base + 2 * nb
    t_idx = np.arange(T)

    ch_h_max = cap_eb_e * EB_ETA
    dh_h_max = float(d_ht.max() + d_lt.max())
    ch_l_max = float(d_lt.max() + cap_eb_e * EB_ETA)
    dl_max = float(d_lt.max())

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[o_ehp:o_ebh] = cap_hp_th / cop_lt
    ub[o_ebh:o_ebl] = cap_eb_e
    ub[o_ebl:o_gh] = cap_eb_e
    ub[o_gh:o_gl] = d_ht / GAS_EFF
    ub[o_gl:o_ch] = d_lt / GAS_EFF
    ub[o_ch:o_dhh] = ch_h_max
    ub[o_dhh:o_dhl] = d_ht
    ub[o_dhl:o_cl] = d_lt
    ub[o_cl:o_dl] = ch_l_max
    ub[o_dl:o_sh] = d_lt
    ub[o_sh:o_sl] = cap_tes_ht
    ub[o_sl:n_base] = cap_tes_lt
    if nb > 0:
        ub[o_bh:] = 1.0

    cvec = np.zeros(n_var)
    cvec[o_ehp:o_ebh] = lin_price + cop_lt * uc["hp_vom"]
    cvec[o_ebh:o_ebl] = lin_price + EB_ETA * uc["eb_vom"]
    cvec[o_ebl:o_gh] = lin_price + EB_ETA * uc["eb_vom"]
    cvec[o_gh:o_gl] = gas_fuel + GAS_EFF * uc["gb_vom"]
    cvec[o_gl:o_ch] = gas_fuel + GAS_EFF * uc["gb_vom"]
    integ = np.zeros(n_var, dtype=int)
    if nb > 0:
        integ[o_bh:] = 1

    rr = [
        t_idx, t_idx, t_idx, t_idx,
        T + t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx,
        2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx, 2 * T + t_idx,
        3 * T + t_idx, 3 * T + t_idx, 3 * T + t_idx, 3 * T + t_idx,
    ]
    cc = [
        o_ebh + t_idx, o_gh + t_idx, o_ch + t_idx, o_dhh + t_idx,
        o_ehp + t_idx, o_ebl + t_idx, o_gl + t_idx, o_cl + t_idx, o_dl + t_idx, o_dhl + t_idx,
        o_sh + t_idx, o_sh + np.roll(t_idx, 1), o_ch + t_idx, o_dhh + t_idx, o_dhl + t_idx,
        o_sl + t_idx, o_sl + np.roll(t_idx, 1), o_cl + t_idx, o_dl + t_idx,
    ]
    vv = [
        np.full(T, EB_ETA), np.full(T, GAS_EFF), np.full(T, -1.0), np.ones(T),
        cop_lt, np.full(T, EB_ETA), np.full(T, GAS_EFF), np.full(T, -1.0), np.ones(T), np.ones(T),
        np.ones(T), np.full(T, -RET), np.full(T, -eta_c), np.full(T, 1.0 / eta_d), np.full(T, 1.0 / eta_d),
        np.ones(T), np.full(T, -RET), np.full(T, -eta_c), np.full(T, 1.0 / eta_d),
    ]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(4 * T, n_var)).tocsc()
    b_eq = np.concatenate([d_ht, d_lt, np.zeros(2 * T)])

    # e_eb_h + e_eb_l <= cap_eb_e  AND  d_l + d_hl <= d_lt (anti-dumping)
    ur = [t_idx, t_idx, T + t_idx, T + t_idx]
    uc_l = [o_ebh + t_idx, o_ebl + t_idx, o_dl + t_idx, o_dhl + t_idx]
    uv = [np.ones(T), np.ones(T), np.ones(T), np.ones(T)]
    ub_l = [np.full(T, cap_eb_e), d_lt]
    r0 = 2 * T
    if nb > 0:
        er, ec, ev, eb = [], [], [], []
        for j, t in enumerate(neg_idx):
            # HT: c_h <= ch_h_max*b_h; d_hh + d_hl <= dh_h_max*(1 - b_h)
            er.extend([r0, r0]); ec.extend([o_ch + t, o_bh + j]); ev.extend([1.0, -ch_h_max]); eb.append(0.0); r0 += 1
            er.extend([r0, r0, r0]); ec.extend([o_dhh + t, o_dhl + t, o_bh + j]); ev.extend([1.0, 1.0, dh_h_max]); eb.append(dh_h_max); r0 += 1
            # LT: c_l <= ch_l_max*b_l; d_l <= dl_max*(1 - b_l)
            er.extend([r0, r0]); ec.extend([o_cl + t, o_bl + j]); ev.extend([1.0, -ch_l_max]); eb.append(0.0); r0 += 1
            er.extend([r0, r0]); ec.extend([o_dl + t, o_bl + j]); ev.extend([1.0, dl_max]); eb.append(dl_max); r0 += 1
        ur.append(np.array(er)); uc_l.append(np.array(ec)); uv.append(np.array(ev)); ub_l.append(np.array(eb))
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc_l))), shape=(r0, n_var)).tocsc()
    b_ub = np.concatenate(ub_l)

    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub),
               constraints=[LinearConstraint(A_eq, b_eq, b_eq), LinearConstraint(A_ub, -np.inf, b_ub)],
               options={"mip_rel_gap": 1e-4, "time_limit": 45.0})
    if res.x is None:
        raise RuntimeError(f"Cascade MILP failed: {res.message}")
    sim_h = float(np.max(np.minimum(res.x[o_ch:o_dhh], res.x[o_dhh:o_dhl] + res.x[o_dhl:o_cl])))
    sim_l = float(np.max(np.minimum(res.x[o_cl:o_dl], res.x[o_dl:o_sh])))
    neg_dis = float(res.x[o_dhh + neg_idx].sum() + res.x[o_dhl + neg_idx].sum() + res.x[o_dl + neg_idx].sum()) if nb > 0 else 0.0
    assert max(sim_h, sim_l) < 1e-5
    return dict(cost=float(res.fun), max_sim=max(sim_h, sim_l), neg_dis=neg_dis, n_bin=2 * nb,
                gap=float(getattr(res, "mip_gap", 0.0) or 0.0))


def net_rev_pct(o: dict, g: dict, des: dict) -> float:
    e = o["e_tot"]
    fee = des["fixed_yr"] + fsum(des["vol_net"] * e)
    if des.get("turpe_classes") is not None:
        p_sub, _ = frd.turpe_net_fee(e, des["turpe_classes"], des["turpe_b_mw"], np.zeros(5))
        fee += float(p_sub)
    for msk, rt in des.get("dem_terms") or []:
        if np.any(msk):
            fee += float(e[msk].max()) * rt
    return 100.0 * fee / g["r_ref"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--nlit", default="/tmp/rgw_heat/nl_it")
    ap.add_argument("--real-load", default="/tmp/rgw_heat/real_load")
    args = ap.parse_args()

    print("=" * 120)
    print("SPLIT-TEMPERATURE INDUSTRIAL CASCADE (75 C LT + 130 C HT): HTHP + E-BOILER + DUAL TES + CAP-EXP (2025, EUR)")
    print("=" * 120)

    cat = ebs.load_dea_catalog(args.real_load)
    grids = trn.build_net_configs(args)
    vea_profs, _, tsv_sha, _ = rlv.load_vea_profiles(args.real_load)
    uc_p5 = unit_ann_costs(cat, "p5_25")
    uc_d141 = unit_ann_costs(cat, "dea141")
    print(f"\n[0] Unit annualized costs (WACC=7%, VEA tsv={tsv_sha}):")
    print(f"  HP_LT (DEA 302.a dir): EUR {uc_p5['hp_cap']:,.0f}/MW_th ({uc_p5['hp_ann']:,.0f}/yr) | EB (310.1): EUR {uc_p5['eb_cap_e']:,.0f}/MW_e ({uc_p5['eb_ann_e']:,.0f}/yr)")
    print(f"  TES_HT (P5 130 C): EUR {uc_p5['t_ht_cap']:,.0f}/MWh ({uc_p5['t_ht_ann']:,.0f}/yr) | TES_LT P5: {uc_p5['t_lt_ann']:,.0f}/yr | DEA 141 (<100C): EUR {uc_d141['t_lt_cap']:,.1f}/MWh ({uc_d141['t_lt_ann']:,.0f}/yr)")

    flat = np.ones(8760)
    gas_co2 = 8760.0 * GAS_EF_TH / 1000.0
    max_err = 0.0
    max_sim = 0.0

    # [1] 5 architectures x 5 EUR grids (50% LT / 50% HT, flat 1.0 MW_th, Legacy & Fix50+t200, conn=0 & 200)
    archs = [
        ("Gas base",         dict(cap_hp_th=0.0, cap_eb_e=0.0, cap_tes_lt=0.0, cap_tes_ht=0.0, opt_cap=False)),
        ("HP-only 0.5/8",    dict(cap_hp_th=0.5, cap_eb_e=0.0, cap_tes_lt=8.0, cap_tes_ht=0.0, opt_cap=False)),
        ("E-b-only 2.0/8",   dict(cap_hp_th=0.0, cap_eb_e=2.0, cap_tes_lt=0.0, cap_tes_ht=8.0, opt_cap=False)),
        ("Stack .5+1.5/4+4", dict(cap_hp_th=0.5, cap_eb_e=1.5, cap_tes_lt=4.0, cap_tes_ht=4.0, opt_cap=False)),
        ("Stack .5+1.5/4+8", dict(cap_hp_th=0.5, cap_eb_e=1.5, cap_tes_lt=4.0, cap_tes_ht=8.0, opt_cap=False)),
        ("Opt Cap-Exp @0",   dict(opt_cap=True, conn_eur_kw=0.0)),
        ("Opt Cap-Exp @200", dict(opt_cap=True, conn_eur_kw=200.0)),
    ]

    for tk, tlbl in (("legacy", "LEGACY HOST TARIFF"), ("alpha_0.50", "FIX50+T200 (BASIS A)")):
        print("\n" + "=" * 120)
        print(f"[1{'A' if tk=='legacy' else 'B'}] 50% LT (75 C) / 50% HT (130 C) FLAT 1.0 MW_th | {tlbl} | P5 TES EUR 50/kWh_th")
        print("=" * 120)
        for nm in ("FR", "DE-LU", "ES", "NL", "IT-N"):
            g = grids[nm]
            des = trn.make_design(g, tk)
            cop75 = frd.lorenz_cop(g["temp"], 75.0, 0.42)
            lp = g["price"] + des["tax_mwh"] + des["vol_net"]
            sc = des["sc_mask"]
            nd = (lp <= 0.0) & (~sc if sc is not None else np.ones(8760, dtype=bool))
            g_fuel = g["gas_th"] * GAS_EFF
            print(f"\n  --- {nm} (COP_75 mean={cop75.mean():.2f}, Gas={g['gas_th']:.2f}, mef={g['mef_lbl']}) ---")
            print(f"  {'Architecture':<17} {'HP/EB/TL/TH':>18} {'CapEX':>9} {'Gas%':>5} {'%Rrf':>5} {'LCOH':>6} {'dAvg%':>6} {'dPhy%':>6} {'Ab_Phy':>7}")
            b_ann = None
            for albl, kw in archs:
                f_yr = 0.0 if albl == "Gas base" else des["fixed_yr"]
                o = solve_cascade_lp(0.5 * flat, 0.5 * flat, cop75, lp, g_fuel, uc_p5,
                                     dem_terms=des.get("dem_terms"), no_dis_mask=nd,
                                     turpe_classes=des.get("turpe_classes"), turpe_b_mw=des.get("turpe_b_mw"),
                                     fixed_yr=f_yr, **kw)
                max_err = max(max_err, o["err"]); max_sim = max(max_sim, o["max_sim"])
                if albl == "Gas base":
                    b_ann = o["tot_ann"]
                c_a = (fsum(g["avg_ci"] * o["e_tot"]) + GAS_EF_TH * o["gas_th_mwh"]) / 1000.0
                c_p = (fsum(g["mef_phys"] * o["e_tot"]) + GAS_EF_TH * o["gas_th_mwh"]) / 1000.0
                dp = c_p - gas_co2
                ab = f"{(o['tot_ann'] - b_ann)/(-dp):+6.0f}" if dp < -1.0 else "   n/a"
                cfg = f"{o['cap_hp_th']:.2f}/{o['cap_eb_e']:.2f}/{o['cap_tes_lt']:.1f}/{o['cap_tes_ht']:.1f}"
                print(f"  {albl:<17} {cfg:>18} {o['inc_capex']:9,.0f} {o['gsh']:4.1f}% {net_rev_pct(o, g, des):4.0f}% "
                      f"{o['lcoh']:6.2f} {100*(c_a-gas_co2)/gas_co2:+5.1f}% {100*dp/gas_co2:+5.1f}% {ab:>7}")

    # [2] Spot baseline + TES_LT=DEA 141 (<100C tank) + Waste-Heat 40C (COP_LT=3.80) + split-T sweep + DE-LU CO2 shadow
    print("\n" + "=" * 120)
    print("[2] OPTIMAL CAPACITY-EXPANSION SENSITIVITIES (TES_LT=DEA 141, 40C WH COP=3.80, split 30/50/70/100%, DE CO2 tau=200)")
    print("=" * 120)
    for nm in ("FR", "DE-LU", "ES", "NL", "IT-N"):
        g = grids[nm]
        des = trn.make_design(g, "alpha_0.50")
        cop75 = frd.lorenz_cop(g["temp"], 75.0, 0.42)
        lp = g["price"] + des["tax_mwh"] + des["vol_net"]
        nd = (lp <= 0.0) & (~des["sc_mask"])
        gf = g["gas_th"] * GAS_EFF
        # DEA 141 on LT tank (<100 C eligible!)
        od = solve_cascade_lp(0.5 * flat, 0.5 * flat, cop75, lp, gf, uc_d141, opt_cap=True,
                              dem_terms=des["dem_terms"], no_dis_mask=nd, fixed_yr=des["fixed_yr"])
        cp_d = (fsum(g["mef_phys"] * od["e_tot"]) + GAS_EF_TH * od["gas_th_mwh"]) / 1000.0
        # Waste heat 40 C -> 75 C (COP=3.80)
        ow = solve_cascade_lp(0.5 * flat, 0.5 * flat, np.full(8760, COP_LT_WH), lp, gf, uc_p5, opt_cap=True,
                              dem_terms=des["dem_terms"], no_dis_mask=nd, fixed_yr=des["fixed_yr"])
        cp_w = (fsum(g["mef_phys"] * ow["e_tot"]) + GAS_EF_TH * ow["gas_th_mwh"]) / 1000.0
        print(f"  {nm:<5} TES_LT=DEA141: HP={od['cap_hp_th']:.2f} EB={od['cap_eb_e']:.2f} TL={od['cap_tes_lt']:4.1f} TH={od['cap_tes_ht']:4.1f} | "
              f"Gas={od['gsh']:4.1f}% LCOH={od['lcoh']:5.2f} dPhys={100*(cp_d-gas_co2)/gas_co2:+5.1f}%")
        print(f"  {nm:<5} WH 40C(3.80) : HP={ow['cap_hp_th']:.2f} EB={ow['cap_eb_e']:.2f} TL={ow['cap_tes_lt']:4.1f} TH={ow['cap_tes_ht']:4.1f} | "
              f"Gas={ow['gsh']:4.1f}% LCOH={ow['lcoh']:5.2f} dPhys={100*(cp_w-gas_co2)/gas_co2:+5.1f}%")

    print("\n  Split-temperature sweep (f_LT = 30%, 50%, 70%, 100% | Opt Cap-Exp @0, Fix50+t200, P5 TES):")
    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = grids[nm]
        des = trn.make_design(g, "alpha_0.50")
        cop75 = frd.lorenz_cop(g["temp"], 75.0, 0.42)
        lp = g["price"] + des["tax_mwh"]
        nd = (lp <= 0.0) & (~des["sc_mask"])
        parts = []
        for flt in (0.30, 0.50, 0.70, 1.00):
            o = solve_cascade_lp(flt * flat, (1.0 - flt) * flat, cop75, lp, g["gas_th"] * GAS_EFF, uc_p5,
                                 opt_cap=True, dem_terms=des["dem_terms"], no_dis_mask=nd, fixed_yr=des["fixed_yr"])
            parts.append(f"{int(flt*100)}%:HP{o['cap_hp_th']:.2f}/EB{o['cap_eb_e']:.2f}/T{o['cap_tes_lt']:.0f}+{o['cap_tes_ht']:.0f}/€{o['lcoh']:.1f}")
        print(f"    {nm:<5}: " + " | ".join(parts))

    # DE-LU grid+gas CO2 shadow check (tau=200 EUR/tCO2, spot, Opt Cap-Exp)
    g_de = grids["DE-LU"]
    cop_de = frd.lorenz_cop(g_de["temp"], 75.0, 0.42)
    tau = 200.0
    o_de_s = solve_cascade_lp(0.5 * flat, 0.5 * flat, cop_de, g_de["price"] + tau * g_de["mef_phys"] / 1000.0,
                              (g_de["gas_th"] + tau * GAS_EF_TH / 1000.0) * GAS_EFF, uc_p5, opt_cap=True,
                              no_dis_mask=(g_de["price"] + tau * g_de["mef_phys"] / 1000.0) <= 0.0)
    cp_de = (fsum(g_de["mef_phys"] * o_de_s["e_tot"]) + GAS_EF_TH * o_de_s["gas_th_mwh"]) / 1000.0
    print(f"\n  DE-LU spot + grid+gas CO2 shadow (tau=EUR 200/t): Opt HP={o_de_s['cap_hp_th']:.2f} EB={o_de_s['cap_eb_e']:.2f} "
          f"TL={o_de_s['cap_tes_lt']:.1f} TH={o_de_s['cap_tes_ht']:.1f} Gas={o_de_s['gsh']:.1f}% dPhys={100*(cp_de-gas_co2)/gas_co2:+.1f}%")

    # [3] Real metered VEA loads (VEA_62 1-shift & VEA_33 2-shift) — FR & DE-LU (50/50 split, Fix50+t200)
    print("\n" + "=" * 120)
    print("[3] REAL METERED VEA LOADS (50% LT / 50% HT, Fix50+t200, P5 TES) — FR & DE-LU")
    print("=" * 120)
    for nm in ("FR", "DE-LU"):
        g = grids[nm]
        des = trn.make_design(g, "alpha_0.50")
        cop75 = frd.lorenz_cop(g["temp"], 75.0, 0.42)
        lp = g["price"] + des["tax_mwh"]
        nd = (lp <= 0.0) & (~des["sc_mask"])
        gf = g["gas_th"] * GAS_EFF
        for plbl in ("VEA_62 1-shift day", "VEA_33 2-shift wd"):
            dem = vea_profs[plbl]
            row = []
            for albl, kw in [("HP.5/8", dict(cap_hp_th=0.5, cap_tes_lt=8.0)),
                             ("Eb2/8", dict(cap_eb_e=2.0, cap_tes_ht=8.0)),
                             ("Stk.5+1.5", dict(cap_hp_th=0.5, cap_eb_e=1.5, cap_tes_lt=4.0, cap_tes_ht=4.0)),
                             ("Opt@0", dict(opt_cap=True, conn_eur_kw=0.0))]:
                o = solve_cascade_lp(0.5 * dem, 0.5 * dem, cop75, lp, gf, uc_p5,
                                     dem_terms=des["dem_terms"], no_dis_mask=nd, fixed_yr=des["fixed_yr"], **kw)
                max_err = max(max_err, o["err"]); max_sim = max(max_sim, o["max_sim"])
                cp = (fsum(g["mef_phys"] * o["e_tot"]) + GAS_EF_TH * o["gas_th_mwh"]) / 1000.0
                extra = f"(HP{o['cap_hp_th']:.2f}/EB{o['cap_eb_e']:.2f}/T{o['cap_tes_lt']:.0f}+{o['cap_tes_ht']:.0f})" if kw.get("opt_cap") else ""
                row.append(f"{albl}:€{o['lcoh']:.2f}/{100*(cp-gas_co2)/gas_co2:+.0f}%{extra}")
            print(f"  {nm:<5} {plbl[:6]}: " + " | ".join(row))

    # [4] Exact HiGHS MILP exclusivity verification (Stack .5+1.5/4+4 under spot, both LT & HT binaries)
    print("\n" + "=" * 120)
    print("[4] EXACT HiGHS MILP EXCLUSIVITY CHECK (Stack 0.5 HP + 1.5 E-b / 4+4 MWh TES, spot, LT & HT binaries)")
    print("=" * 120)
    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = grids[nm]
        cop75 = frd.lorenz_cop(g["temp"], 75.0, 0.42)
        sp = g["price"]
        gf = g["gas_th"] * GAS_EFF
        olp = solve_cascade_lp(0.5 * flat, 0.5 * flat, cop75, sp, gf, uc_p5,
                               cap_hp_th=0.5, cap_eb_e=1.5, cap_tes_lt=4.0, cap_tes_ht=4.0, no_dis_mask=(sp <= 0.0))
        oml = solve_cascade_milp(0.5 * flat, 0.5 * flat, cop75, sp, gf, uc_p5,
                                 cap_hp_th=0.5, cap_eb_e=1.5, cap_tes_lt=4.0, cap_tes_ht=4.0)
        print(f"  {nm:<5}: bins={oml['n_bin']:4d} | guardLP={olp['op_var']:10,.2f} (sim={olp['max_sim']:.1e}) | "
              f"MILP={oml['cost']:10,.2f} (sim={oml['max_sim']:.1e}, neg_dis={oml['neg_dis']:.1f}, gap={oml['gap']:.1e}) | "
              f"diff={olp['op_var']-oml['cost']:+.2f} EUR")
    print(f"  Global LP checks: max|rebill-LP| = EUR {max_err:.6f}/yr, max_sim = {max_sim:.2e}")
    print("\nDONE CASCADE HP + EB AUDIT")


if __name__ == "__main__":
    main()
