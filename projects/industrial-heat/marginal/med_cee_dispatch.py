"""Central & Southern Europe expansion: Czechia (CZ, CZK), Hungary (HU, HUF) & Slovenia (SI, EUR).

Strict CC BY 4.0 licensing gate on energy-charts.info /price endpoints:
  - PT, GR, SK, FI, NO1 returned "private and internal use only" (NOT CC BY 4.0) -> EXCLUDED.
  - CZ (CZK), HU (HUF), SI (EUR) all assert "CC BY 4.0" (Bundesnetzagentur | SMARD.de).

Distinct grid & tariff archetypes (2024-2025, native currencies ex-VAT, ZERO FX pooling, ZERO PJM):
  - CZ (CZK, ECB 2025 EUR/CZK=24.688): lignite/hard-coal + nuclear; ERÚ CR 11/2024 ČEZ Distribuce
    VN (237,309 CZK/MW-mo + 87.41 use + 170.92 ČEPS + 495.00 POZE cap + 28.30 tax).
  - HU (HUF, ECB 2025 EUR/HUF=397.77): Europe's fastest utility-solar boom + Paks nuclear + gas;
    MEKH H 4437/2024 OPUS TITÁSZ KÖF (15,924 HUF/kW-yr + 14.11 Ft/kWh + 398 Ft/MWh energiaadó).
  - SI (EUR native): Europe's 5-time-block dynamic capacity tariff (Agencija za energijo Skupina 2
    SN 10/20/35 kV, Oct 2024-Dec 2026 schedule, €1.87985/1.05262/0.12837/0/0 per kW-mo + €11.64-12.82/MWh)
    + hydro/nuclear/lignite!

Epistemic status: AI-check modeled LP/MILP simulations on public 2024-2025 open data; no site bills,
vendor quotes, human expert review, adoption, or realized emissions reductions.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/med_cee_dispatch.py
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import sys
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import eboiler_steam as ebs  # noqa: E402

DATA_DIR = Path("/tmp/rgw_heat/med_cee")
REAL_LOAD_DIR = "/tmp/rgw_heat/real_load"

# Explicit single-year ECB 2025 annual avg FX (ZERO cross-grid FX pooling!)
ECB_2025_EUR_CZK = 24.688
ECB_2025_EUR_HUF = 397.77

WACC = 0.07
BASE_MW_E = 0.40
GAS_EFF = 0.90
GAS_EF_HI = 201.6
GAS_EF_TH = GAS_EF_HI / GAS_EFF  # 224.0 kg CO2/MWh_th
GAS_HS_OVER_HI = 1.11
EBOILER_ETA = 0.99
TES_RTE = 0.95
TES_RET = 0.999
TTF_2025_EUR_HS = 35.33
EU_ETS_2025_EUR_T = 73.43

# Generation combustion EFs (kg CO2/MWh_el, aligned with DE/PL/EU P5 conventions)
EF_GEN = {
    "Fossil brown coal / lignite": 1100.0,
    "Fossil hard coal": 900.0,
    "Fossil coal-derived gas": 800.0,
    "Fossil oil": 700.0,
    "Fossil gas": 385.0,
    "Others": 400.0,
    "Waste": 400.0,
}

# --- Czechia (CZK ex-VAT, ERÚ CR 11/2024 ČEZ Distribuce VN, 2025) ---
CZ_VN_CAP_MW_MO = 237_309.0     # Annual reserved capacity (CZK/MW-mo)
CZ_VN_USE_MWH = 87.41           # Cena za použití sítí VN (CZK/MWh)
CZ_SYS_MWH = 170.92             # ČEPS systémové služby (CZK/MWh)
CZ_POZE_MWH = 495.00            # POZE statutory cap (CZK/MWh)
CZ_TAX_MWH = 28.30              # Daň z elektřiny (CZK/MWh)
CZ_GAS_HI_NONETS = TTF_2025_EUR_HS * ECB_2025_EUR_CZK * GAS_HS_OVER_HI + 30.60 * GAS_HS_OVER_HI + 120.0
CZ_GAS_TH_NONETS = CZ_GAS_HI_NONETS / GAS_EFF
CZ_GAS_TH_ETS = (CZ_GAS_HI_NONETS + EU_ETS_2025_EUR_T * ECB_2025_EUR_CZK * GAS_EF_HI / 1000.0) / GAS_EFF

# --- Hungary (HUF ex-VAT, MEKH H 4437/2024 OPUS TITÁSZ KÖF, 2025) ---
HU_KOF_CAP_MW_YR = 15_924_000.0 # Elosztói lekötött teljesítménydíj (15,924 HUF/kW-yr)
HU_KOF_VOL_MWH = 14_110.0       # 9.27 dist + 4.84 transm = 14.11 Ft/kWh
HU_KOF_FIX_YR = 216_504.0       # Alapdíj (fixed/yr/connection, disclosed separately)
HU_TAX_MWH = 398.0              # Energiaadó 2025 (nav.gov.hu)
HU_GAS_HI_NONETS = TTF_2025_EUR_HS * ECB_2025_EUR_HUF * GAS_HS_OVER_HI + 387.9 * GAS_HS_OVER_HI + 2_000.0
HU_GAS_TH_NONETS = HU_GAS_HI_NONETS / GAS_EFF
HU_GAS_TH_ETS = (HU_GAS_HI_NONETS + EU_ETS_2025_EUR_T * ECB_2025_EUR_HUF * GAS_EF_HI / 1000.0) / GAS_EFF

# --- Slovenia (EUR ex-VAT, Agencija za energijo Skupina 2 SN 10/20/35 kV, 2025) ---
SI_POW_MW_MO = np.array([1879.85, 1052.62, 128.37, 0.0, 0.0])  # Blocks 1..5 (EUR/MW-mo)
SI_ENE_MWH = np.array([12.82, 12.16, 11.86, 11.64, 11.75])     # Blocks 1..5 (EUR/MWh)
SI_EXCISE_ACTIVE = 1.53         # 2025 ZTro-1 active reduced I.-III. stopnja (<=10 GWh/yr; >10 GWh/yr IV. = 1.80)
SI_EXCISE_STAT = 3.05           # Regular unreduced ZTro-1 I.-III. stopnja statutory baseline (EUR/MWh, sensitivity)
SI_CO2_TAX_HS = 5.61            # Uradni list RS 75/2024 (eff. 10 Sep 2024): EUR 30.85/tCO2 -> 0.00561 EUR/kWh_Hs ex-VAT
SI_GAS_HI_NONETS = TTF_2025_EUR_HS * GAS_HS_OVER_HI + (0.86 + SI_CO2_TAX_HS) * GAS_HS_OVER_HI + 5.00
SI_GAS_TH_NONETS = SI_GAS_HI_NONETS / GAS_EFF
# EU ETS replaces national CO2 tax (okoljska dajatev 5.61 EUR/MWh_Hs)
SI_GAS_TH_ETS = (TTF_2025_EUR_HS * GAS_HS_OVER_HI + 0.86 * GAS_HS_OVER_HI + EU_ETS_2025_EUR_T * GAS_EF_HI / 1000.0 + 5.00) / GAS_EFF


def sha12(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:12]


def crf(r: float, n: float) -> float:
    return r * (1.0 + r) ** n / ((1.0 + r) ** n - 1.0)


def lorenz_cop(t_air: np.ndarray, t_sink: float, eta_l: float = 0.42) -> np.ndarray:
    t_hot = t_sink + 273.15 + 5.0
    t_cold = np.asarray(t_air, dtype=float) + 273.15 - 5.0
    return np.clip(eta_l * t_hot / np.maximum(t_hot - t_cold, 15.0), 1.2, 6.0)


def si_block(dt: datetime.datetime) -> int:
    """Agencija za energijo 2024-2026 5-block tariff schedule (returns 0..4 for Blocks 1..5)."""
    hi_season = dt.month in (11, 12, 1, 2)
    is_wd = dt.weekday() < 5
    h = dt.hour
    if (7 <= h < 14) or (16 <= h < 20):
        slot = 0  # peak
    elif (6 <= h < 7) or (14 <= h < 16) or (20 <= h < 22):
        slot = 1  # shoulder
    else:
        slot = 2  # off-peak
    return slot + (0 if hi_season else 1) + (0 if is_wd else 1)


def solve_lp(demand: np.ndarray, cop: np.ndarray | float, cap_e: float, tes_mwh: float,
             lin_price: np.ndarray, gas_fuel: float, *, vom_th: float = 0.0,
             dem_terms: list[tuple[np.ndarray, float]] | None = None,
             gas_enabled: bool = True, force_milp_neg: bool = False) -> dict:
    """Exact certified HiGHS LP with lazy-cut MILP fallback on any simultaneous cycling."""
    T = len(demand)
    dem_arr = np.asarray(demand, dtype=float)
    cop_arr = np.full(T, float(cop), dtype=float) if np.ndim(cop) == 0 else np.asarray(cop, dtype=float)
    eta = float(np.sqrt(TES_RTE))
    ch_cap = float((cap_e * cop_arr).max()) if tes_mwh > 0 else 0.0
    dis_cap = float(dem_arr.max()) if tes_mwh > 0 else 0.0
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    n_base = 5 * T
    nv = n_base + n_dem
    oe, og, oc, od, os_ = 0, T, 2 * T, 3 * T, 4 * T
    t_idx = np.arange(T)

    lb = np.zeros(nv)
    ub = np.full(nv, np.inf)
    ub[oe:og] = cap_e
    ub[og:oc] = (dem_arr / GAS_EFF) if gas_enabled else 0.0
    ub[oc:od] = ch_cap
    ub[od:os_] = np.minimum(dis_cap, dem_arr)
    ub[os_:n_base] = tes_mwh
    if n_dem > 0:
        ub[n_base:] = cap_e + 1.0

    cvec = np.zeros(nv)
    cvec[oe:og] = lin_price + vom_th * cop_arr
    cvec[og:oc] = gas_fuel
    for k, (_, rt) in enumerate(d_terms):
        cvec[n_base + k] = rt

    rr, cc, vv = [], [], []
    rr.append(t_idx); cc.append(oe + t_idx); vv.append(cop_arr)
    rr.append(t_idx); cc.append(og + t_idx); vv.append(np.full(T, GAS_EFF))
    rr.append(t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -1.0))
    rr.append(t_idx); cc.append(od + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + np.roll(t_idx, 1)); vv.append(np.full(T, -TES_RET))
    rr.append(T + t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -eta))
    rr.append(T + t_idx); cc.append(od + t_idx); vv.append(np.full(T, 1.0 / eta))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, nv)).tocsc()
    b_eq = np.concatenate([dem_arr, np.zeros(T)])

    ur, uc, uv, bup = [], [], [], []
    r0 = 0
    for k, (msk, _) in enumerate(d_terms):
        idxs = np.where(msk)[0]
        if len(idxs) == 0:
            continue
        ur.append(r0 + np.arange(len(idxs))); uc.append(oe + idxs); uv.append(np.ones(len(idxs)))
        ur.append(r0 + np.arange(len(idxs))); uc.append(np.full(len(idxs), n_base + k)); uv.append(np.full(len(idxs), -1.0))
        bup.append(np.zeros(len(idxs))); r0 += len(idxs)
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, nv)).tocsc() if r0 > 0 else None
    b_ub = np.concatenate(bup) if r0 > 0 else None

    net_mc = lin_price + vom_th * cop_arr
    if not force_milp_neg:
        ub_g = ub.copy()
        ub_g[od + np.where(net_mc <= 0.0)[0]] = 0.0
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub_g], method="highs")
        assert res.success, res.message
        x, cost = res.x, float(res.fun)
        max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_]))) if tes_mwh > 0 else 0.0
        nb_out, gap = 0, 0.0
        if max_sim >= 1e-6:
            cut_set = set(int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-6)[0])
            ae_c = A_eq.tocoo()
            au_c = A_ub.tocoo() if A_ub is not None else None
            for _ in range(25):
                cuts = sorted(cut_set); nb = len(cuts); nv_m = nv + nb
                cons = [LinearConstraint(coo_matrix((ae_c.data, (ae_c.row, ae_c.col)), shape=(2 * T, nv_m)).tocsc(), b_eq, b_eq)]
                if au_c is not None:
                    cons.append(LinearConstraint(coo_matrix((au_c.data, (au_c.row, au_c.col)), shape=(au_c.shape[0], nv_m)).tocsc(), -np.inf, b_ub))
                rr2, cc2, vv2, bb2 = [], [], [], []
                rk = 0
                for k, t in enumerate(cuts):
                    rr2.extend([rk, rk]); cc2.extend([oc + t, nv + k]); vv2.extend([1.0, -ch_cap]); bb2.append(0.0); rk += 1
                    rr2.extend([rk, rk]); cc2.extend([od + t, nv + k]); vv2.extend([1.0, dis_cap]); bb2.append(dis_cap); rk += 1
                cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(rk, nv_m)).tocsc(), -np.inf, np.array(bb2)))
                mr = milp(c=np.r_[cvec, np.zeros(nb)], integrality=np.r_[np.zeros(nv), np.ones(nb)],
                          bounds=Bounds(np.r_[lb, np.zeros(nb)], np.r_[ub, np.ones(nb)]),
                          constraints=cons, options={"mip_rel_gap": 1e-6})
                assert mr.success, mr.message
                x, cost, nb_out = mr.x[:nv], float(mr.fun), nb
                gap = float(getattr(mr, "mip_gap", 0.0) or 0.0)
                max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_])))
                bad = [int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-5)[0] if int(t) not in cut_set]
                if not bad:
                    break
                cut_set.update(bad)
    else:
        neg = np.where(net_mc <= 0.0)[0]
        nb = len(neg); nv_m = nv + nb
        ae_c = A_eq.tocoo()
        cons = [LinearConstraint(coo_matrix((ae_c.data, (ae_c.row, ae_c.col)), shape=(2 * T, nv_m)).tocsc(), b_eq, b_eq)]
        if A_ub is not None:
            au_c = A_ub.tocoo()
            cons.append(LinearConstraint(coo_matrix((au_c.data, (au_c.row, au_c.col)), shape=(au_c.shape[0], nv_m)).tocsc(), -np.inf, b_ub))
        if nb > 0:
            rr2, cc2, vv2, bb2 = [], [], [], []
            rk = 0
            for k, t in enumerate(neg):
                rr2.extend([rk, rk]); cc2.extend([oc + t, nv + k]); vv2.extend([1.0, -ch_cap]); bb2.append(0.0); rk += 1
                rr2.extend([rk, rk]); cc2.extend([od + t, nv + k]); vv2.extend([1.0, dis_cap]); bb2.append(dis_cap); rk += 1
            cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(rk, nv_m)).tocsc(), -np.inf, np.array(bb2)))
        mr = milp(c=np.r_[cvec, np.zeros(nb)], integrality=np.r_[np.zeros(nv), np.ones(nb)],
                  bounds=Bounds(np.r_[lb, np.zeros(nb)], np.r_[ub, np.ones(nb)]),
                  constraints=cons, options={"mip_rel_gap": 1e-6})
        assert mr.success, mr.message
        x, cost, nb_out = mr.x[:nv], float(mr.fun), nb
        gap = float(getattr(mr, "mip_gap", 0.0) or 0.0)
        max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_]))) if tes_mwh > 0 else 0.0

    e, g, c_arr, dis_arr, s_arr = x[oe:og], x[og:oc], x[oc:od], x[od:os_], x[os_:n_base]
    hb = float(np.max(np.abs(cop_arr * e + GAS_EFF * g - c_arr + dis_arr - dem_arr)))
    sb = float(np.max(np.abs(s_arr - TES_RET * np.roll(s_arr, 1) - eta * c_arr + dis_arr / eta)))
    assert hb < 1e-5 and sb < 1e-5 and max_sim < 1e-5, f"hb={hb} sb={sb} sim={max_sim}"
    reb = fsum(net_mc * e) + fsum(gas_fuel * g)
    for msk, rt in d_terms:
        reb += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    err = abs(reb - cost)
    assert err < 1.0, f"rebill err {err}"
    return dict(e=e, g=g, c=c_arr, d=dis_arr, cost=cost, err=err, max_sim=max_sim, n_bins=nb_out, gap=gap)


def solve_cascade_50_50(cop_lt: np.ndarray, lin_price: np.ndarray, gas_fuel: float,
                        hp_vom_th: float, eb_vom_th: float, dem_terms: list | None = None) -> dict:
    """Stack 0.5 MW_th HP_LT (75 C) + 1.5 MW_e E-b (130 C) / 4+4 MWh dual TES with anti-dumping."""
    T = len(lin_price)
    d_lt = np.full(T, 0.5)
    d_ht = np.full(T, 0.5)
    eta = float(np.sqrt(TES_RTE))
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    names = ["ehp", "ebh", "ebl", "gh", "gl", "cl", "dl", "sl", "ch", "dh", "dhl", "sh"]
    nv = 12 * T + n_dem
    off = {k: i * T for i, k in enumerate(names)}
    t_idx = np.arange(T)

    ub = np.full(nv, np.inf)
    ub[off["ehp"]:off["ehp"] + T] = 0.5 / cop_lt
    ub[off["ebh"]:off["ebh"] + T] = 1.5
    ub[off["ebl"]:off["ebl"] + T] = 1.5
    ub[off["gh"]:off["gh"] + T] = d_ht / GAS_EFF
    ub[off["gl"]:off["gl"] + T] = d_lt / GAS_EFF
    ub[off["cl"]:off["cl"] + T] = 0.5 + 1.5 * EBOILER_ETA
    ub[off["dl"]:off["dl"] + T] = d_lt
    ub[off["sl"]:off["sl"] + T] = 4.0
    ub[off["ch"]:off["ch"] + T] = 1.5 * EBOILER_ETA
    ub[off["dh"]:off["dh"] + T] = d_ht
    ub[off["dhl"]:off["dhl"] + T] = d_lt
    ub[off["sh"]:off["sh"] + T] = 4.0
    ub[off["dl"] + np.where(lin_price + hp_vom_th * cop_lt <= 0.0)[0]] = 0.0
    ub[off["dh"] + np.where(lin_price + eb_vom_th * EBOILER_ETA <= 0.0)[0]] = 0.0
    ub[off["dhl"] + np.where(lin_price + eb_vom_th * EBOILER_ETA <= 0.0)[0]] = 0.0
    if n_dem > 0:
        ub[12 * T:] = 0.5 / float(cop_lt.min()) + 2.5

    c = np.zeros(nv)
    c[off["ehp"]:off["ehp"] + T] = lin_price + hp_vom_th * cop_lt
    c[off["ebh"]:off["ebh"] + T] = lin_price + eb_vom_th * EBOILER_ETA
    c[off["ebl"]:off["ebl"] + T] = lin_price + eb_vom_th * EBOILER_ETA
    c[off["gh"]:off["gh"] + T] = gas_fuel
    c[off["gl"]:off["gl"] + T] = gas_fuel
    for k, (_, rt) in enumerate(d_terms):
        c[12 * T + k] = rt

    rr, cc, vv = [], [], []
    for col, val in [(off["ebh"], EBOILER_ETA), (off["gh"], GAS_EFF), (off["ch"], -1.0), (off["dh"], 1.0)]:
        rr.append(t_idx); cc.append(col + t_idx); vv.append(np.full(T, val))
    for col, val in [(off["ehp"], cop_lt), (off["ebl"], np.full(T, EBOILER_ETA)), (off["gl"], np.full(T, GAS_EFF)),
                     (off["cl"], np.full(T, -1.0)), (off["dl"], np.ones(T)), (off["dhl"], np.ones(T))]:
        rr.append(T + t_idx); cc.append(col + t_idx); vv.append(val)
    for col, val in [(off["sl"] + t_idx, 1.0), (off["sl"] + np.roll(t_idx, 1), -TES_RET), (off["cl"] + t_idx, -eta), (off["dl"] + t_idx, 1.0 / eta)]:
        rr.append(2 * T + t_idx); cc.append(col); vv.append(np.full(T, val))
    for col, val in [(off["sh"] + t_idx, 1.0), (off["sh"] + np.roll(t_idx, 1), -TES_RET), (off["ch"] + t_idx, -eta), (off["dh"] + t_idx, 1.0 / eta), (off["dhl"] + t_idx, 1.0 / eta)]:
        rr.append(3 * T + t_idx); cc.append(col); vv.append(np.full(T, val))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(4 * T, nv)).tocsc()
    b_eq = np.concatenate([d_ht, d_lt, np.zeros(2 * T)])

    ur, uc, uv, bup = [], [], [], []
    r0 = 0
    ur.append(r0 + t_idx); uc.append(off["ebh"] + t_idx); uv.append(np.ones(T))
    ur.append(r0 + t_idx); uc.append(off["ebl"] + t_idx); uv.append(np.ones(T))
    bup.append(np.full(T, 1.5)); r0 += T
    ur.append(r0 + t_idx); uc.append(off["dl"] + t_idx); uv.append(np.ones(T))
    ur.append(r0 + t_idx); uc.append(off["dhl"] + t_idx); uv.append(np.ones(T))
    bup.append(d_lt); r0 += T
    for k, (msk, _) in enumerate(d_terms):
        idxs = np.where(msk)[0]
        if len(idxs) == 0:
            continue
        ur.append(r0 + np.arange(len(idxs))); uc.append(off["ehp"] + idxs); uv.append(np.ones(len(idxs)))
        ur.append(r0 + np.arange(len(idxs))); uc.append(off["ebh"] + idxs); uv.append(np.ones(len(idxs)))
        ur.append(r0 + np.arange(len(idxs))); uc.append(off["ebl"] + idxs); uv.append(np.ones(len(idxs)))
        ur.append(r0 + np.arange(len(idxs))); uc.append(np.full(len(idxs), 12 * T + k)); uv.append(np.full(len(idxs), -1.0))
        bup.append(np.zeros(len(idxs))); r0 += len(idxs)
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, nv)).tocsc()
    res = linprog(c, A_ub=A_ub, b_ub=np.concatenate(bup), A_eq=A_eq, b_eq=b_eq, bounds=np.c_[np.zeros(nv), ub], method="highs")
    assert res.success, res.message
    x = res.x
    e = x[off["ehp"]:off["ehp"] + T] + x[off["ebh"]:off["ebh"] + T] + x[off["ebl"]:off["ebl"] + T]
    g = x[off["gh"]:off["gh"] + T] + x[off["gl"]:off["gl"] + T]
    sim = max(float(np.max(np.minimum(x[off["cl"]:off["cl"] + T], x[off["dl"]:off["dl"] + T]))),
              float(np.max(np.minimum(x[off["ch"]:off["ch"] + T], x[off["dh"]:off["dh"] + T] + x[off["dhl"]:off["dhl"] + T]))))
    assert sim < 1e-5, f"cascade sim={sim}"
    reb = fsum(lin_price * e) + fsum(hp_vom_th * cop_lt * x[off["ehp"]:off["ehp"] + T]) \
          + fsum(eb_vom_th * EBOILER_ETA * (x[off["ebh"]:off["ebh"] + T] + x[off["ebl"]:off["ebl"] + T])) + fsum(gas_fuel * g)
    for msk, rt in d_terms:
        reb += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    err = abs(reb - float(res.fun))
    assert err < 1.0, err
    return dict(e=e, g=g, cost=float(res.fun), err=err, max_sim=sim)


def load_ec(cc: str, year: int, tz: ZoneInfo, era_file: str, fx_from_eur: float) -> dict:
    jp = json.loads((DATA_DIR / f"ec_price_{cc}_{year}.json").read_text())
    lic = jp.get("license_info", "")
    assert "CC BY 4.0" in lic, f"{cc} {year} NOT CC BY 4.0: {lic!r}"
    assert jp.get("unit") == "EUR / MWh", f"{cc} {year} unit={jp.get('unit')}"
    pp = json.loads((DATA_DIR / f"ec_pp_{cc}_{year}.json").read_text())
    era = json.loads((DATA_DIR / era_file).read_text())["hourly"]
    t_map = {int(datetime.datetime.fromisoformat(t).replace(tzinfo=datetime.timezone.utc).timestamp()): float(v)
             for t, v in zip(era["time"], era["temperature_2m"])}

    t0 = int(datetime.datetime(year, 1, 1, 0, 0, tzinfo=tz).timestamp())
    t1 = int(datetime.datetime(year + 1, 1, 1, 0, 0, tzinfo=tz).timestamp())
    T = (t1 - t0) // 3600

    pb = {}
    for ts, v in zip(jp["unix_seconds"], jp["price"]):
        pb.setdefault((int(ts) // 3600) * 3600, []).append(float(v))
    price_eur = np.array([float(np.mean(pb[t0 + 3600 * i])) for i in range(T)])

    pts = {p["name"]: p["data"] for p in pp["production_types"]}
    p_ts = pp["unix_seconds"]
    def agg(name):
        if name not in pts:
            return np.zeros(T)
        b = {}
        for ts, v in zip(p_ts, pts[name]):
            if v is not None:
                b.setdefault((int(ts) // 3600) * 3600, []).append(float(v))
        return np.array([float(np.mean(b[t0 + 3600 * i])) if (t0 + 3600 * i) in b else np.nan for i in range(T)])

    gen_map = {k: np.nan_to_num(agg(k)) for k in pts if k not in ("Load", "Residual load", "Cross border electricity trading",
                                                                   "Hydro pumped storage consumption", "Renewable share of load",
                                                                   "Renewable share of generation")}
    dom_gen = np.maximum(1.0, sum(gen_map.values()))
    co2_rate = sum(gen_map[k] * ef for k, ef in EF_GEN.items() if k in gen_map)
    fos_gen = sum(gen_map[k] for k in EF_GEN if k in gen_map)
    coal_gen = sum(gen_map.get(k, np.zeros(T)) for k in ("Fossil brown coal / lignite", "Fossil hard coal", "Fossil coal-derived gas"))
    solar_gen = gen_map.get("Solar", np.zeros(T))
    nuc_gen = gen_map.get("Nuclear", np.zeros(T))
    cb = np.nan_to_num(agg("Cross border electricity trading"))
    nl = agg("Residual load")
    n_nan = int(np.isnan(nl).sum())
    if n_nan > 0:
        nl = np.where(np.isfinite(nl), nl, np.nanmedian(nl))

    avg_ci = co2_rate / dom_gen
    # Empirical residual-load slope by price bin
    d_co2 = np.diff(co2_rate)
    d_nl = np.diff(nl)
    emp_mef = np.empty(T)
    bins = []
    for lbl, msk in [("<=0", price_eur <= 0.0), ("0-60", (price_eur > 0.0) & (price_eur <= 60.0)),
                     ("60-120", (price_eur > 60.0) & (price_eur <= 120.0)), (">120", price_eur > 120.0)]:
        m = msk[:-1]
        if int(m.sum()) < 20 or float(d_nl[m] @ d_nl[m]) == 0.0:
            bins.append((lbl, int(msk.sum()), 0.0))
            emp_mef[msk] = 0.0
        else:
            sl = float((d_nl[m] @ d_co2[m]) / (d_nl[m] @ d_nl[m]))
            emp_mef[msk] = sl
            bins.append((lbl, int(msk.sum()), sl))
    fos_ef = np.where(fos_gen > 50.0, co2_rate / np.maximum(1.0, fos_gen), 0.0)
    # Physical MEF: 0 on <=0 EUR/MWh; else thermal stack EF (disclosing cross-border caveat)
    phys_mef = np.where(price_eur <= 0.0, 0.0, np.where(fos_gen > 50.0, fos_ef, 385.0))
    dt_loc = [datetime.datetime.fromtimestamp(t0 + 3600 * i, datetime.timezone.utc).astimezone(tz) for i in range(T)]
    temp = np.array([t_map[t0 + 3600 * i] for i in range(T)])
    return dict(
        T=T, price=price_eur * fx_from_eur, price_eur=price_eur, nl=nl, n_nan=n_nan,
        avg_ci=avg_ci, fos_ef=fos_ef, phys_mef=phys_mef, emp_mef=emp_mef, bins=bins,
        coal_sh=100.0 * float(coal_gen.sum() / dom_gen.sum()),
        solar_sh=100.0 * float(solar_gen.sum() / dom_gen.sum()),
        nuc_sh=100.0 * float(nuc_gen.sum() / dom_gen.sum()),
        cb_mean=float(cb.mean()), dt_loc=dt_loc, temp=temp,
        n_raw=len(jp["price"]), n_neg_raw=sum(float(v) <= 0.0 for v in jp["price"]),
        dts_raw=sorted(set(jp["unix_seconds"][i + 1] - jp["unix_seconds"][i] for i in range(len(jp["unix_seconds"]) - 1))),
    )


def tech_ann(cat: dict, fx: float) -> dict[str, dict]:
    hp = cat["hthp_125"]
    eb = cat["eboiler"]
    tes = 50_000.0 * (crf(WACC, 25.0) + 0.01) * fx
    hp_a = (hp["inv_25_dir"] * crf(WACC, hp["life"]) + hp["fom_raw_19"]) * fx
    eb_a = (eb["inv_25"] * crf(WACC, eb["life"]) + eb["fom_raw_19"]) * EBOILER_ETA * fx
    return {
        "HP90a": dict(ann=hp_a + 8.0 * tes, vom_th=hp["vom_other_19"] * fx),
        "WH40": dict(ann=hp_a + 8.0 * tes, vom_th=hp["vom_other_19"] * fx),
        "E-b 2.0/8": dict(ann=2.0 * eb_a + 8.0 * tes, vom_th=eb["vom_other_19"] * fx),
        "Stack .5+1.5": dict(ann=0.5 * hp_a + 1.5 * eb_a + 8.0 * tes, hp_vom=hp["vom_other_19"] * fx, eb_vom=eb["vom_other_19"] * fx),
    }


def main():
    print("=" * 124)
    print("CENTRAL & SOUTHERN EUROPE (CZ CZK, HU HUF, SI EUR) — 2024-2025 INDUSTRIAL HEAT AUDIT (CC BY 4.0 SMARD.de)")
    print("=" * 124)
    print("  [0] License gate & provenance:")
    print("      EXCLUDED (non-CC-BY-4.0 'private and internal use only'): PT, GR, SK, FI, NO1.")
    print(f"      FX policy: ZERO cross-grid FX pooling. ECB 2025 avg: EUR/CZK={ECB_2025_EUR_CZK:.3f} | EUR/HUF={ECB_2025_EUR_HUF:.2f} | SI=native EUR.")
    for fn in sorted(DATA_DIR.glob("*.json")):
        print(f"      {fn.name:36s} sha256={sha12(fn)}")

    cat = ebs.load_dea_catalog(REAL_LOAD_DIR)
    cz24 = load_ec("cz", 2024, ZoneInfo("Europe/Prague"), "era5_cz_prague_2024_2025.json", ECB_2025_EUR_CZK)
    cz25 = load_ec("cz", 2025, ZoneInfo("Europe/Prague"), "era5_cz_prague_2024_2025.json", ECB_2025_EUR_CZK)
    hu24 = load_ec("hu", 2024, ZoneInfo("Europe/Budapest"), "era5_hu_budapest_2024_2025.json", ECB_2025_EUR_HUF)
    hu25 = load_ec("hu", 2025, ZoneInfo("Europe/Budapest"), "era5_hu_budapest_2024_2025.json", ECB_2025_EUR_HUF)
    si24 = load_ec("si", 2024, ZoneInfo("Europe/Ljubljana"), "era5_si_ljubljana_2024_2025.json", 1.0)
    si25 = load_ec("si", 2025, ZoneInfo("Europe/Ljubljana"), "era5_si_ljubljana_2024_2025.json", 1.0)

    print("\n  [0B] 2025 Grid Mix, Raw Resolution, COP_be & EmpMEF Diagnostics:")
    configs = [
        ("CZ", "CZK", cz24, cz25, ECB_2025_EUR_CZK, CZ_GAS_TH_ETS, CZ_GAS_TH_NONETS,
         CZ_VN_USE_MWH + CZ_SYS_MWH + CZ_POZE_MWH + CZ_TAX_MWH, CZ_POZE_MWH + CZ_TAX_MWH + CZ_SYS_MWH, "ČEZ_VN"),
        ("HU", "HUF", hu24, hu25, ECB_2025_EUR_HUF, HU_GAS_TH_ETS, HU_GAS_TH_NONETS,
         HU_KOF_VOL_MWH + HU_TAX_MWH, HU_TAX_MWH, "TITÁSZ_KÖF"),
        ("SI", "EUR", si24, si25, 1.0, SI_GAS_TH_ETS, SI_GAS_TH_NONETS,
         SI_EXCISE_ACTIVE, SI_EXCISE_ACTIVE, "AGEN_5blk"),
    ]
    for nm, cur, d24, d25, fx, g_ets, g_ne, _, _, _ in configs:
        print(f"    {nm} ({cur}, raw_pts={d25['n_raw']}, dts={d25['dts_raw']}, nl_NaN={d25['n_nan']}): "
              f"mean={d25['price'].mean():,.2f}, <=0={int((d25['price_eur']<=0).sum())}h (raw={d25['n_neg_raw']}), "
              f"T_air={d25['temp'].mean():.2f}C | Coal={d25['coal_sh']:.1f}% Solar={d25['solar_sh']:.1f}% Nuc={d25['nuc_sh']:.1f}% CB={d25['cb_mean']:+.0f}MW")
        print(f"      AvgCI={d25['avg_ci'].mean():.1f} (COP_be={d25['avg_ci'].mean()/GAS_EF_TH:.2f}), "
              f"PhysMEF={d25['phys_mef'].mean():.1f} (COP_be={d25['phys_mef'].mean()/GAS_EF_TH:.2f}) | "
              + " ".join(f"{l}={s:.0f}(n={n})" for l, n, s in d25["bins"]))

    max_err, max_sim = 0.0, 0.0
    for nm, cur, d24, d25, fx, g_ets, g_ne, _, tax_only, leg_lbl in configs:
        print("\n" + "=" * 124)
        print(f"[{nm}] ({cur} ex-VAT, Gas ETS={cur} {g_ets:,.2f}/MWh_th | non-ETS={cur} {g_ne:,.2f}/MWh_th, {leg_lbl})")
        print("=" * 124)
        ta = tech_ann(cat, fx)
        cop75 = lorenz_cop(d25["temp"], 75.0)
        cop90 = lorenz_cop(d25["temp"], 90.0)
        cop_wh = np.full(8760, 3.50)
        all_h = np.ones(8760, dtype=bool)
        mo = np.array([d.month for d in d25["dt_loc"]])
        base_e = np.full(8760, BASE_MW_E)

        if nm == "CZ":
            r_ref = float((12.0 * CZ_VN_CAP_MW_MO + 8760.0 * CZ_VN_USE_MWH) * BASE_MW_E)
            leg_v = d25["price"] + CZ_VN_USE_MWH + CZ_SYS_MWH + CZ_POZE_MWH + CZ_TAX_MWH
            leg_d = [(all_h, 12.0 * CZ_VN_CAP_MW_MO)]
            leg_net_v = np.full(8760, CZ_VN_USE_MWH)
        elif nm == "HU":
            r_ref = float((HU_KOF_CAP_MW_YR + 8760.0 * HU_KOF_VOL_MWH) * BASE_MW_E)
            leg_v = d25["price"] + HU_KOF_VOL_MWH + HU_TAX_MWH
            leg_d = [(all_h, HU_KOF_CAP_MW_YR)]
            leg_net_v = np.full(8760, HU_KOF_VOL_MWH)
            print(f"  Note: HU standing fee HUF {HU_KOF_FIX_YR:,.0f}/yr (+HUF {HU_KOF_FIX_YR/8760:.2f}/MWh_th) disclosed separately.")
        else:
            blks = np.array([si_block(d) for d in d25["dt_loc"]])
            leg_net_v = SI_ENE_MWH[blks]
            leg_v = d25["price"] + leg_net_v + SI_EXCISE_ACTIVE
            leg_d = [((mo == m) & (blks == b), float(SI_POW_MW_MO[b])) for m in range(1, 13) for b in range(3) if np.any((mo == m) & (blks == b))]
            r_ref = float(fsum(leg_net_v * base_e) + sum(rt * BASE_MW_E for _, rt in leg_d))

        # Strictly causal 2024 -> 2025 tariffs
        thr24 = float(np.sort(d24["nl"])[-200])
        sc_cau = d25["nl"] >= thr24
        sc_ora = np.zeros(8760, dtype=bool); sc_ora[np.argsort(d25["nl"])[-200:]] = True
        q90_24 = float(np.quantile(d24["nl"], 0.90))
        s0_24 = np.maximum(0.0, d24["nl"] - q90_24)
        k_pwl = (0.50 * r_ref) / (BASE_MW_E * float(s0_24.sum()))
        pwl_add = k_pwl * np.maximum(0.0, d25["nl"] - q90_24)
        le0_msk = d25["price_eur"] <= 0.0
        print(f"  COP_75={cop75.mean():.2f}, COP_90={cop90.mean():.2f} | R_ref={cur} {r_ref:,.0f}/yr | "
              f"2024->2025 Stat pwl_90(a=0.50)={100*(0.5*r_ref+fsum(pwl_add*base_e))/r_ref:.1f}% "
              f"| 1hSpk cliff={cur} {0.5*r_ref/BASE_MW_E:,.0f} vs pwl={cur} {pwl_add.max():,.0f}/MW | <=0 Rev%={100*pwl_add[le0_msk].sum()/max(1e-9,pwl_add.sum()):.2f}%")

        tariffs = [
            (leg_lbl, leg_v, leg_d, 0.0, leg_net_v),
            ("naive_top200", d25["price"] + tax_only, [(sc_ora, r_ref / BASE_MW_E)], 0.0, np.zeros(8760)),
            ("fix50_pwl90_c", d25["price"] + tax_only + pwl_add, [], 0.50 * r_ref, pwl_add),
        ]
        if nm == "SI":
            tariffs.append(("AGEN_stat3.05", d25["price"] + leg_net_v + SI_EXCISE_STAT, leg_d, 0.0, leg_net_v))

        print(f"  {'Tariff':14s} {'Tech':13s} {'Gas%':>6s} {'%Rrf':>6s} {'LCOH':>10s} {'dAvg%':>7s} {'dPhy%':>7s} {'Ab_Phy':>10s}")
        g_co2 = 8760.0 * GAS_EF_TH / 1000.0
        g_cost = 8760.0 * g_ets
        for tnm, lp_v, d_trm, f_yr, nv_arr in tariffs:
            print(f"  {tnm:14s} {'Gas base':13s} {'100.0%':>6s} {'0%':>6s} {g_ets:10,.2f} {'+0.0%':>7s} {'+0.0%':>7s} {'n/a':>10s}")
            for tech_nm, cp, cap_e, ge in [
                ("AE_HP 2.5", 2.5, 0.8, False),
                ("AE_HP 90C", cop90, 0.8, False),
                ("HP90a", cop90, 0.8, True),
                ("WH40 (3.5)", cop_wh, 0.8, True),
                ("E-b 2.0/8", EBOILER_ETA, 2.0, True),
                ("Stack .5+1.5", None, None, True),
            ]:
                if tech_nm == "Stack .5+1.5":
                    r = solve_cascade_50_50(cop75, lp_v, g_ets * GAS_EFF, ta[tech_nm]["hp_vom"], ta[tech_nm]["eb_vom"], d_trm)
                    ann = ta[tech_nm]["ann"]
                else:
                    key = "HP90a" if tech_nm.startswith("AE_HP") else tech_nm
                    key = "WH40" if tech_nm.startswith("WH40") else key
                    r = solve_lp(np.ones(8760), cp, cap_e, 8.0, lp_v, g_ets * GAS_EFF, vom_th=ta[key]["vom_th"], dem_terms=d_trm, gas_enabled=ge)
                    ann = ta[key]["ann"]
                max_err = max(max_err, r["err"]); max_sim = max(max_sim, r["max_sim"])
                tot = r["cost"] + ann + f_yr
                gsh = 100.0 * fsum(GAS_EFF * r["g"]) / 8760.0
                nrev = f_yr + fsum(nv_arr * r["e"]) + sum(rt * (float(r["e"][m].max()) if np.any(m) else 0.0) for m, rt in d_trm)
                avg_c = (fsum(d25["avg_ci"] * r["e"]) + fsum(GAS_EF_HI * r["g"])) / 1000.0
                phy_c = (fsum(d25["phys_mef"] * r["e"]) + fsum(GAS_EF_HI * r["g"])) / 1000.0
                d_av, d_ph = 100 * (avg_c / g_co2 - 1), 100 * (phy_c / g_co2 - 1)
                ab = f"{(tot - g_cost)/(g_co2 - phy_c):+10,.0f}" if (g_co2 - phy_c) > 5.0 else "       n/a"
                print(f"  {tnm:14s} {tech_nm:13s} {gsh:5.1f}% {100*nrev/r_ref:5.0f}% {tot/8760:10,.2f} {d_av:+6.1f}% {d_ph:+6.1f}% {ab}")

        # Exact causal 2024->2025 top200_cliff check on AE_HP 2.5 (Fix50)
        rc = solve_lp(np.ones(8760), 2.5, 0.8, 8.0, d25["price"] + tax_only, g_ets * GAS_EFF,
                      dem_terms=[(sc_cau, 0.50 * r_ref / BASE_MW_E)], gas_enabled=False)
        max_err = max(max_err, rc["err"]); max_sim = max(max_sim, rc["max_sim"])
        rc_rev = 0.50 * r_ref + (0.50 * r_ref / BASE_MW_E) * (float(rc["e"][sc_cau].max()) if np.any(sc_cau) else 0.0)
        print(f"  Causal 24->25 AE_HP 2.5 top200_cliff(a=0.50) Rev={100*rc_rev/r_ref:.1f}% | non-ETS E-b 2.0/8 (fix50_pwl90_c): ", end="")
        rn = solve_lp(np.ones(8760), EBOILER_ETA, 2.0, 8.0, d25["price"] + tax_only + pwl_add, g_ne * GAS_EFF, vom_th=ta["E-b 2.0/8"]["vom_th"])
        print(f"{cur} {(rn['cost']+ta['E-b 2.0/8']['ann']+0.5*r_ref)/8760:,.2f} (Gas {100*fsum(GAS_EFF*rn['g'])/8760:.1f}%)")

        # Exact HiGHS MILP check (E-b 2.0/8, pure spot, ALL <=0 bins)
        rl = solve_lp(np.ones(8760), EBOILER_ETA, 2.0, 8.0, d25["price"], g_ets * GAS_EFF, vom_th=ta["E-b 2.0/8"]["vom_th"])
        rm = solve_lp(np.ones(8760), EBOILER_ETA, 2.0, 8.0, d25["price"], g_ets * GAS_EFF, vom_th=ta["E-b 2.0/8"]["vom_th"], force_milp_neg=True)
        neg = (d25["price"] + ta["E-b 2.0/8"]["vom_th"] * EBOILER_ETA) <= 0.0
        print(f"  MILP spot E-b 2.0/8: bins={rm['n_bins']:3d} | guardLP={rl['cost']:,.2f} | MILP={rm['cost']:,.2f} "
              f"(sim={rm['max_sim']:.1e}, neg_dis={rm['d'][neg].sum():.1f}, gap={rm['gap']:.1e}) | diff={rl['cost']-rm['cost']:+.2f} {cur}")

    print(f"\nGlobal LP checks: max|rebill-LP| = {max_err:.6f} (native units), max_sim = {max_sim:.2e}")
    print("DONE MED_CEE AUDIT")


if __name__ == "__main__":
    main()
