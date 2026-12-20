"""Great Britain (GB, GBP), Austria (AT, EUR), and Switzerland (CH, CHF) industrial heat audit (2024-2025).

Brings GB, AT, and CH up to Wave 3-6 P5 parity (E-boiler + pressurized TES vs HTHP 90/120 C
vs Gas backup, Basis A Fix50 + pwl_90 vs legacy tariffs, dual-fuel free-riding, 2024->2025
strictly causal ex-ante transition, grid-connection CAPEX break-even, Q4 15-min check for AT,
and exact HiGHS MILP exclusivity checks).

Data licensing gate:
  - IE(SEM) on energy-charts.info returned "for private and internal use only" (NOT CC BY 4.0)
    and is therefore EXCLUDED from automated modeling.
  - GB: NESO Carbon Intensity API + Elexon BMRS APXMIDP (public UK open data, 17,568 HH in 2024,
    17,520 HH in 2025 matching gb2025.csv bit-for-bit) + Open-Meteo ERA5 (Birmingham).
  - AT: energy-charts.info bzn=AT (asserts "CC BY 4.0", Bundesnetzagentur | SMARD.de, Q4 15-min
    SDAC shift verified!) + Open-Meteo ERA5 (Vienna & Linz).
  - CH: energy-charts.info bzn=CH (asserts "CC BY 4.0", Bundesnetzagentur | SMARD.de; price unit
    is EUR/MWh, converted to CHF solely via explicit ECB 2025 annual avg EUR/CHF = 0.9370) +
    Open-Meteo ERA5 (Zurich).

Currency policy: ZERO FX pooling across grids. GB reports strictly in GBP ex-VAT (DEA EUR
equipment CAPEX translated with single disclosed ECB 2025 avg EUR/GBP = 0.8568); AT strictly
in EUR ex-VAT; CH strictly in CHF ex-VAT (ECB 2025 avg EUR/CHF = 0.9370 disclosed).

Epistemic status: AI-check modeled LP/MILP simulation only on public historical 2024-2025
datasets; no site bills, vendor quotes, human expert review, or realized emissions reductions.
Zero PJM data.

Run from repository root:
  python3 -u projects/industrial-heat/marginal/gb_ie_at_dispatch.py
"""

from __future__ import annotations

import csv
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

import de_dispatch as ded  # noqa: E402
import eboiler_steam as ebs  # noqa: E402
import real_load_vfd as rlv  # noqa: E402

DATA_DIR = Path("/tmp/rgw_heat/gb_ie_at")
REAL_LOAD_DIR = "/tmp/rgw_heat/real_load"
GB_CSV = Path(HERE).parent / "gb2025.csv"
VIE_TZ = ZoneInfo("Europe/Vienna")
ZRH_TZ = ZoneInfo("Europe/Zurich")

# Explicit single-year ECB 2025 annual average FX constants (ZERO cross-grid FX pooling!)
ECB_2025_EUR_GBP = 0.8568
ECB_2025_EUR_CHF = 0.9370

WACC = 0.07
CONN_LIFE = 25.0
BASE_MW_E = 0.40
GAS_EFF = 0.90
GAS_EF_HI = 201.6               # kg CO2 / MWh_Hi (EU P5 LHV basis)
GAS_EF_TH = GAS_EF_HI / GAS_EFF # 224.0 kg CO2 / MWh_th (UK GCV note: 200 kg/MWh_th in uk_dispatch.py)
GAS_HS_OVER_HI = 1.11
EBOILER_ETA = 0.99              # DEA 310.1
TES_RTE = 0.95
TES_RET_H = 0.999               # 0.1%/h standing loss (hourly)

# --- Great Britain (GBP ex-VAT, 2025 published benchmarks) ---
GB_CCL_MWH = 7.75               # gov.uk CCL 2025/26 main rate (gas & elec, £0.00775/kWh)
GB_LEV40_MWH = 40.0             # uk_dispatch.py benchmark industrial levies (£/MWh)
GB_LEV55_MWH = 55.0             # Unexempted RO+CfD+FiT+BSUoS+CCL proxy (£/MWh)
GB_DUOS_RED, GB_DUOS_AMB, GB_DUOS_GRN = 100.0, 15.0, 2.0  # uk_dispatch.py RAG benchmark (£/MWh)
GB_E7_LO, GB_E7_HI = 60.0, 140.0
GB_UK_ETS_2025 = 48.05          # ICAP 2025 UK ETS auction average (£/tCO2)
GB_GAS_BASE_HI = 45.0           # uk_dispatch.py base (£45/MWh_fuel = £50.00/MWh_th)
GB_GAS_DESNZ_HI = 53.0          # DESNZ QEP 2025 provisional non-domestic avg incl. CCL (£/MWh)
GB_GAS_ETS_HI = GB_GAS_BASE_HI + GB_UK_ETS_2025 * GAS_EF_HI / 1000.0  # £54.69/MWh_Hi

# --- Austria (EUR ex-VAT, 2025 published SNE-V / BGBl. II Nr. 416/2024 & 419/2024 / NEHG 2022) ---
AT_WIEN_LP_MW = 55_320.0        # Wiener Netze NE5 (MV) Leistungspreis (EUR/MW-yr)
AT_WIEN_AP_MWH = 13.10 + 1.75   # Arbeitspreis 1.31 ct + Netzverlust 0.175 ct/kWh
AT_OOE_NE5_LP_MW = 54_240.0     # Netz OÖ NE5 (MV) Leistungspreis (EUR/MW-yr, 2025)
AT_OOE_NE5_AP_MWH = 12.10 + 2.10  # Arbeitspreis 1.21 ct + Netzverlust 0.210 ct/kWh
AT_OOE_NE3_LP_MW = 24_120.0     # Netz OÖ NE3 (110 kV HV) Leistungspreis (EUR/MW-yr, 2025)
AT_OOE_NE3_AP_MWH = 4.60 + 0.20 # Arbeitspreis 0.46 ct + NE3 Netzverlust 0.020 ct/kWh
AT_EAG_RATE = 0.1032            # Erneuerbaren-Förderbeitrag 2025 (BGBl. II Nr. 419/2024) = 10.32% of net+loss
AT_EAG_PAUSCHALE_YR = 8_992.14  # BGBl. II Nr. 416/2024 NE5 fixed/yr/meter (disclosed separately)
AT_EAG_PAUSCHALE_NE3_YR = 60_524.03  # BGBl. II Nr. 416/2024 NE1-NE3 fixed/yr/meter (disclosed separately)
AT_EABG_MWH = 15.00             # Elektrizitätsabgabe 2025 (1.5 ct/kWh)
AT_ERDGASABG_HS = 5.98          # 6.6 ct/m3 ~= 0.598 ct/kWh_Hs
AT_NEHG_2025_T = 55.0           # NEHG 2022 fixed 2025 carbon price (EUR/tCO2)
AT_GAS_GRID_HS = 4.00           # Industrial gas grid/balancing proxy (EUR/MWh_Hs)
# THE 2025 monthly avg (proxy for CEGH; matches DE P5) -> mean 37.255 EUR/MWh_Hs
AT_GAS_HS_NEHG = float(np.mean(ded.THE_2025_MONTHLY_HS)) + AT_ERDGASABG_HS + AT_NEHG_2025_T * (GAS_EF_HI / GAS_HS_OVER_HI / 1000.0) + AT_GAS_GRID_HS
AT_GAS_HI_NEHG = AT_GAS_HS_NEHG * GAS_HS_OVER_HI
AT_GAS_TH_NEHG = AT_GAS_HI_NEHG / GAS_EFF
AT_GAS_TH_ETS = (float(np.mean(ded.THE_2025_MONTHLY_HS)) + AT_ERDGASABG_HS + ded.EU_ETS_2025_EUR_T * (GAS_EF_HI / GAS_HS_OVER_HI / 1000.0) + AT_GAS_GRID_HS) * GAS_HS_OVER_HI / GAS_EFF

# --- Switzerland (CHF ex-VAT, 2025 EKZ Tarifblatt & Federal CO2 Act) ---
CH_EKZ_16L_LP_MO = 8_950.0      # CHF/MW-mo (Mon-Fri 07:00-20:00 local)
CH_EKZ_16L_AP_MWH = 12.50       # 1.25 Rp/kWh
CH_EKZ_16LS_LP_MO = 3_800.0     # CHF/MW-mo irregular MS
CH_EKZ_16LS_AP_MWH = 35.00      # 3.50 Rp/kWh
CH_FED_SURCH_MWH = 5.50 + 2.30 + 1.60 + 23.00  # SDL + Stromreserve + Effizienz + Netzzuschlag = 32.40 CHF/MWh
CH_CO2_LEVY_T = 120.0           # Federal CO2 Act 2025 (CHF 120/tCO2)
CH_TTF_AVG_EUR_HS = 35.33       # 2025 TTF annual avg (EUR/MWh_Hs, Cefic)
CH_GAS_GRID_HI = 12.00          # Import/grid/supplier margin proxy (CHF/MWh_Hi)
CH_GAS_HI_EXEMPT = CH_TTF_AVG_EUR_HS * ECB_2025_EUR_CHF * GAS_HS_OVER_HI + CH_GAS_GRID_HI
CH_GAS_HI_CO2 = CH_GAS_HI_EXEMPT + CH_CO2_LEVY_T * GAS_EF_HI / 1000.0
CH_GAS_TH_CO2 = CH_GAS_HI_CO2 / GAS_EFF
CH_GAS_TH_EXEMPT = CH_GAS_HI_EXEMPT / GAS_EFF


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


def build_tech_costs(cat: dict, fx_from_eur: float = 1.0) -> dict[str, dict]:
    """Annualized CAPEX + FOM + VOM_other per tech in native currency (WACC=7%)."""
    f = fx_from_eur
    hp_a = cat["hthp_125"]  # DEA 302.a direct nominal
    hp_b = cat["hthp_150"]  # DEA 302.b direct nominal
    eb = cat["eboiler"]     # DEA 310.1 (EUR/MW_th -> *0.99 for MW_e)
    return {
        "HP90a": dict(
            cap_e=0.80, tes=8.0,
            capex=(hp_a["inv_25_dir"] * 1.0 + 50_000.0 * 8.0) * f,
            ann=(hp_a["inv_25_dir"] * (crf(WACC, hp_a["life"])) + hp_a["fom_raw_19"] + 8.0 * 50_000.0 * (crf(WACC, 25.0) + 0.01)) * f,
            vom_th=hp_a["vom_other_19"] * f,
        ),
        "HP120a": dict(
            cap_e=0.80, tes=8.0,
            capex=(hp_b["inv_25_dir"] * 1.0 + 50_000.0 * 8.0) * f,
            ann=(hp_b["inv_25_dir"] * crf(WACC, hp_b["life"]) + hp_b["fom_raw_19"] + 8.0 * 50_000.0 * (crf(WACC, 25.0) + 0.01)) * f,
            vom_th=hp_b["vom_other_19"] * f,
        ),
        "HP120w": dict(
            cap_e=0.80, tes=8.0,
            capex=(hp_b["inv_25_dir"] * 1.0 + 50_000.0 * 8.0) * f,
            ann=(hp_b["inv_25_dir"] * crf(WACC, hp_b["life"]) + hp_b["fom_raw_19"] + 8.0 * 50_000.0 * (crf(WACC, 25.0) + 0.01)) * f,
            vom_th=hp_b["vom_other_19"] * f,
        ),
        "E-b 1.5/8": dict(
            cap_e=1.50, tes=8.0,
            capex=(eb["inv_25"] * EBOILER_ETA * 1.5 + 50_000.0 * 8.0) * f,
            ann=((eb["inv_25"] * crf(WACC, eb["life"]) + eb["fom_raw_19"]) * EBOILER_ETA * 1.5 + 8.0 * 50_000.0 * (crf(WACC, 25.0) + 0.01)) * f,
            vom_th=eb["vom_other_19"] * f,
        ),
        "E-b 2.0/8": dict(
            cap_e=2.00, tes=8.0,
            capex=(eb["inv_25"] * EBOILER_ETA * 2.0 + 50_000.0 * 8.0) * f,
            ann=((eb["inv_25"] * crf(WACC, eb["life"]) + eb["fom_raw_19"]) * EBOILER_ETA * 2.0 + 8.0 * 50_000.0 * (crf(WACC, 25.0) + 0.01)) * f,
            vom_th=eb["vom_other_19"] * f,
        ),
        "E-b 4.0/24": dict(
            cap_e=4.00, tes=24.0,
            capex=(eb["inv_25"] * EBOILER_ETA * 4.0 + 50_000.0 * 24.0) * f,
            ann=((eb["inv_25"] * crf(WACC, eb["life"]) + eb["fom_raw_19"]) * EBOILER_ETA * 4.0 + 24.0 * 50_000.0 * (crf(WACC, 25.0) + 0.01)) * f,
            vom_th=eb["vom_other_19"] * f,
        ),
    }


def solve_dt_lp(
    demand: np.ndarray,
    cop: np.ndarray | float,
    cap_e: float,
    tes_mwh: float,
    lin_price: np.ndarray,
    gas_fuel_price: float,
    dt: float,
    *,
    vom_th: float = 0.0,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    gas_enabled: bool = True,
    force_milp_neg: bool = False,
) -> dict:
    """Exact certified HiGHS LP (with automatic lazy-cut MILP on any simultaneous cycling)."""
    T = len(demand)
    dem_arr = np.asarray(demand, dtype=float)
    cop_arr = np.full(T, float(cop), dtype=float) if np.ndim(cop) == 0 else np.asarray(cop, dtype=float)
    eta_c = eta_d = float(np.sqrt(TES_RTE))
    ret = float(TES_RET_H ** dt)
    ch_cap = float((cap_e * cop_arr).max()) if tes_mwh > 0 else 0.0
    dis_cap = float(dem_arr.max()) if tes_mwh > 0 else 0.0
    d_terms = dem_terms or []
    n_dem = len(d_terms)

    n_base = 5 * T
    n_var = n_base + n_dem
    oe, og, oc, od, os_ = 0, T, 2 * T, 3 * T, 4 * T
    t_idx = np.arange(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[oe:og] = cap_e
    ub[og:oc] = (dem_arr / GAS_EFF) if gas_enabled else 0.0
    ub[oc:od] = ch_cap
    ub[od:os_] = np.minimum(dis_cap, dem_arr)
    ub[os_:n_base] = tes_mwh
    if n_dem > 0:
        ub[n_base:] = cap_e + 1.0

    cvec = np.zeros(n_var)
    cvec[oe:og] = dt * (lin_price + vom_th * cop_arr)
    cvec[og:oc] = dt * gas_fuel_price
    for k, (_, rt) in enumerate(d_terms):
        cvec[n_base + k] = rt

    rr, cc, vv = [], [], []
    rr.append(t_idx); cc.append(oe + t_idx); vv.append(cop_arr)
    rr.append(t_idx); cc.append(og + t_idx); vv.append(np.full(T, GAS_EFF))
    rr.append(t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -1.0))
    rr.append(t_idx); cc.append(od + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(os_ + np.roll(t_idx, 1)); vv.append(np.full(T, -ret))
    rr.append(T + t_idx); cc.append(oc + t_idx); vv.append(np.full(T, -dt * eta_c))
    rr.append(T + t_idx); cc.append(od + t_idx); vv.append(np.full(T, dt / eta_d))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, n_var)).tocsc()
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

    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, n_var)).tocsc() if r0 > 0 else None
    b_ub = np.concatenate(bup) if r0 > 0 else None

    if not force_milp_neg:
        # Guard: disallow discharge when net marginal elec+vom <= 0 (exact only for no-sim check; re-verified below)
        net_mc = lin_price + vom_th * cop_arr
        ub_g = ub.copy()
        ub_g[od + np.where(net_mc <= 0.0)[0]] = 0.0
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub_g], method="highs")
        if not res.success:
            raise RuntimeError(f"HiGHS LP failed: {res.message}")
        x = res.x
        cost = float(res.fun)
        max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_]))) if tes_mwh > 0 else 0.0
        n_bins = 0
        gap = 0.0
        if max_sim >= 1e-6:
            cut_set = set(int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-6)[0])
            for _ in range(25):
                cuts = sorted(cut_set)
                nb = len(cuts)
                nv = n_var + nb
                c_m = np.r_[cvec, np.zeros(nb)]
                lb_m = np.r_[lb, np.zeros(nb)]
                ub_m = np.r_[ub, np.ones(nb)]
                integ = np.r_[np.zeros(n_var), np.ones(nb)]
                Ae_c = A_eq.tocoo()
                cons = [LinearConstraint(coo_matrix((Ae_c.data, (Ae_c.row, Ae_c.col)), shape=(2 * T, nv)).tocsc(), b_eq, b_eq)]
                if A_ub is not None:
                    Au_c = A_ub.tocoo()
                    cons.append(LinearConstraint(coo_matrix((Au_c.data, (Au_c.row, Au_c.col)), shape=(A_ub.shape[0], nv)).tocsc(), -np.inf, b_ub))
                rr2, cc2, vv2, bb2 = [], [], [], []
                rk = 0
                for k, t in enumerate(cuts):
                    rr2.extend([rk, rk]); cc2.extend([oc + t, n_var + k]); vv2.extend([1.0, -ch_cap]); bb2.append(0.0); rk += 1
                    rr2.extend([rk, rk]); cc2.extend([od + t, n_var + k]); vv2.extend([1.0, dis_cap]); bb2.append(dis_cap); rk += 1
                cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(rk, nv)).tocsc(), -np.inf, np.array(bb2)))
                mres = milp(c=c_m, integrality=integ, bounds=Bounds(lb_m, ub_m), constraints=cons, options={"mip_rel_gap": 1e-6})
                if not mres.success:
                    raise RuntimeError(f"Lazy MILP failed: {mres.message}")
                x = mres.x[:n_var]
                cost = float(mres.fun)
                n_bins = nb
                gap = float(getattr(mres, "mip_gap", 0.0) or 0.0)
                max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_])))
                new_bad = [int(t) for t in np.where(np.minimum(x[oc:od], x[od:os_]) >= 1e-5)[0] if int(t) not in cut_set]
                if not new_bad:
                    break
                cut_set.update(new_bad)
    else:
        neg = np.where((lin_price + vom_th * cop_arr) <= 0.0)[0]
        nb = len(neg)
        nv = n_var + nb
        c_m = np.r_[cvec, np.zeros(nb)]
        lb_m = np.r_[lb, np.zeros(nb)]
        ub_m = np.r_[ub, np.ones(nb)]
        integ = np.r_[np.zeros(n_var), np.ones(nb)]
        Ae_c = A_eq.tocoo()
        cons = [LinearConstraint(coo_matrix((Ae_c.data, (Ae_c.row, Ae_c.col)), shape=(2 * T, nv)).tocsc(), b_eq, b_eq)]
        if A_ub is not None:
            Au_c = A_ub.tocoo()
            cons.append(LinearConstraint(coo_matrix((Au_c.data, (Au_c.row, Au_c.col)), shape=(A_ub.shape[0], nv)).tocsc(), -np.inf, b_ub))
        if nb > 0:
            rr2, cc2, vv2, bb2 = [], [], [], []
            rk = 0
            for k, t in enumerate(neg):
                rr2.extend([rk, rk]); cc2.extend([oc + t, n_var + k]); vv2.extend([1.0, -ch_cap]); bb2.append(0.0); rk += 1
                rr2.extend([rk, rk]); cc2.extend([od + t, n_var + k]); vv2.extend([1.0, dis_cap]); bb2.append(dis_cap); rk += 1
            cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(rk, nv)).tocsc(), -np.inf, np.array(bb2)))
        mres = milp(c=c_m, integrality=integ, bounds=Bounds(lb_m, ub_m), constraints=cons, options={"mip_rel_gap": 1e-6})
        if not mres.success:
            raise RuntimeError(f"MILP failed: {mres.message}")
        x = mres.x[:n_var]
        cost = float(mres.fun)
        n_bins = nb
        gap = float(getattr(mres, "mip_gap", 0.0) or 0.0)
        max_sim = float(np.max(np.minimum(x[oc:od], x[od:os_]))) if tes_mwh > 0 else 0.0

    e, g, c_arr, dis_arr, s_arr = x[oe:og], x[og:oc], x[oc:od], x[od:os_], x[os_:n_base]
    hb = float(np.max(np.abs(cop_arr * e + GAS_EFF * g - c_arr + dis_arr - dem_arr)))
    sb = float(np.max(np.abs(s_arr - ret * np.roll(s_arr, 1) - dt * eta_c * c_arr + dt * dis_arr / eta_d)))
    assert hb < 1e-5 and sb < 1e-5, f"Balance err hb={hb} sb={sb}"
    assert max_sim < 1e-5, f"Simultaneous cycling: {max_sim}"

    rebill = fsum(dt * (lin_price + vom_th * cop_arr) * e) + fsum(dt * gas_fuel_price * g)
    for msk, rt in d_terms:
        rebill += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    err = abs(rebill - cost)
    assert err < 1.0, f"Re-bill err {err:.6f}"
    return dict(e=e, g=g, c=c_arr, d=dis_arr, s=s_arr, cost=cost, err=err, max_sim=max_sim, n_bins=n_bins, gap=gap)


def solve_cascade_gb(
    d_lt: np.ndarray, d_ht: np.ndarray, cop_lt: np.ndarray, cap_hp_th: float, cap_eb_e: float,
    tes_lt: float, tes_ht: float, lin_price: np.ndarray, gas_fuel: float, dt: float,
    hp_vom_th: float, eb_vom_th: float, dem_terms: list[tuple[np.ndarray, float]] | None = None,
) -> dict:
    """Quick 50/50 LT+HT exergy-hierarchy cascade check for GB (d_l + d_hl <= d_lt anti-dumping)."""
    T = len(d_lt)
    eta = float(np.sqrt(TES_RTE))
    ret = float(TES_RET_H ** dt)
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    names = ["ehp", "ebh", "ebl", "gh", "gl", "cl", "dl", "sl", "ch", "dh", "dhl", "sh"]
    nv = 12 * T + n_dem
    off = {k: i * T for i, k in enumerate(names)}
    t_idx = np.arange(T)

    lb = np.zeros(nv)
    ub = np.full(nv, np.inf)
    ub[off["ehp"]:off["ehp"] + T] = cap_hp_th / cop_lt
    ub[off["ebh"]:off["ebh"] + T] = cap_eb_e
    ub[off["ebl"]:off["ebl"] + T] = cap_eb_e
    ub[off["gh"]:off["gh"] + T] = d_ht / GAS_EFF
    ub[off["gl"]:off["gl"] + T] = d_lt / GAS_EFF
    ub[off["cl"]:off["cl"] + T] = cap_hp_th + EBOILER_ETA * cap_eb_e if tes_lt > 0 else 0.0
    ub[off["dl"]:off["dl"] + T] = d_lt if tes_lt > 0 else 0.0
    ub[off["sl"]:off["sl"] + T] = tes_lt
    ub[off["ch"]:off["ch"] + T] = EBOILER_ETA * cap_eb_e if tes_ht > 0 else 0.0
    ub[off["dh"]:off["dh"] + T] = d_ht if tes_ht > 0 else 0.0
    ub[off["dhl"]:off["dhl"] + T] = d_lt if tes_ht > 0 else 0.0
    ub[off["sh"]:off["sh"] + T] = tes_ht
    ub[off["dl"] + np.where(lin_price + hp_vom_th * cop_lt <= 0.0)[0]] = 0.0
    ub[off["dh"] + np.where(lin_price + eb_vom_th * EBOILER_ETA <= 0.0)[0]] = 0.0
    ub[off["dhl"] + np.where(lin_price + eb_vom_th * EBOILER_ETA <= 0.0)[0]] = 0.0
    if n_dem > 0:
        ub[12 * T:] = cap_hp_th / float(cop_lt.min()) + cap_eb_e + 1.0

    c = np.zeros(nv)
    c[off["ehp"]:off["ehp"] + T] = dt * (lin_price + hp_vom_th * cop_lt)
    c[off["ebh"]:off["ebh"] + T] = dt * (lin_price + eb_vom_th * EBOILER_ETA)
    c[off["ebl"]:off["ebl"] + T] = dt * (lin_price + eb_vom_th * EBOILER_ETA)
    c[off["gh"]:off["gh"] + T] = dt * gas_fuel
    c[off["gl"]:off["gl"] + T] = dt * gas_fuel
    for k, (_, rt) in enumerate(d_terms):
        c[12 * T + k] = rt

    rr, cc, vv = [], [], []
    # 0: HT bus, 1: LT bus, 2: TES_LT, 3: TES_HT
    for col, val in [(off["ebh"], EBOILER_ETA), (off["gh"], GAS_EFF), (off["ch"], -1.0), (off["dh"], 1.0)]:
        rr.append(t_idx); cc.append(col + t_idx); vv.append(np.full(T, val))
    for col, val in [(off["ehp"], cop_lt), (off["ebl"], np.full(T, EBOILER_ETA)), (off["gl"], np.full(T, GAS_EFF)), (off["cl"], np.full(T, -1.0)), (off["dl"], np.ones(T)), (off["dhl"], np.ones(T))]:
        rr.append(T + t_idx); cc.append(col + t_idx); vv.append(val)
    for col, val in [(off["sl"] + t_idx, 1.0), (off["sl"] + np.roll(t_idx, 1), -ret), (off["cl"] + t_idx, -dt * eta), (off["dl"] + t_idx, dt / eta)]:
        rr.append(2 * T + t_idx); cc.append(col); vv.append(np.full(T, val))
    for col, val in [(off["sh"] + t_idx, 1.0), (off["sh"] + np.roll(t_idx, 1), -ret), (off["ch"] + t_idx, -dt * eta), (off["dh"] + t_idx, dt / eta), (off["dhl"] + t_idx, dt / eta)]:
        rr.append(3 * T + t_idx); cc.append(col); vv.append(np.full(T, val))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(4 * T, nv)).tocsc()
    b_eq = np.concatenate([d_ht, d_lt, np.zeros(2 * T)])

    ur, uc, uv, bup = [], [], [], []
    r0 = 0
    # ebh + ebl <= cap_eb_e
    ur.append(r0 + t_idx); uc.append(off["ebh"] + t_idx); uv.append(np.ones(T))
    ur.append(r0 + t_idx); uc.append(off["ebl"] + t_idx); uv.append(np.ones(T))
    bup.append(np.full(T, cap_eb_e)); r0 += T
    # dl + dhl <= d_lt (anti-dumping)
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
    res = linprog(c, A_ub=A_ub, b_ub=np.concatenate(bup), A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    assert res.success, res.message
    x = res.x
    e = x[off["ehp"]:off["ehp"] + T] + x[off["ebh"]:off["ebh"] + T] + x[off["ebl"]:off["ebl"] + T]
    g = x[off["gh"]:off["gh"] + T] + x[off["gl"]:off["gl"] + T]
    sim = max(float(np.max(np.minimum(x[off["cl"]:off["cl"] + T], x[off["dl"]:off["dl"] + T]))),
              float(np.max(np.minimum(x[off["ch"]:off["ch"] + T], x[off["dh"]:off["dh"] + T] + x[off["dhl"]:off["dhl"] + T]))))
    assert sim < 1e-5, f"Cascade sim={sim}"
    reb = fsum(dt * lin_price * e) + fsum(dt * hp_vom_th * cop_lt * x[off["ehp"]:off["ehp"] + T]) \
          + fsum(dt * eb_vom_th * EBOILER_ETA * (x[off["ebh"]:off["ebh"] + T] + x[off["ebl"]:off["ebl"] + T])) + fsum(dt * gas_fuel * g)
    for msk, rt in d_terms:
        reb += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    err = abs(reb - float(res.fun))
    assert err < 1.0, err
    return dict(e=e, g=g, cost=float(res.fun), err=err, max_sim=sim)


def load_gb(year: int) -> dict:
    if year == 2024:
        start_utc = datetime.datetime(2024, 1, 1, 0, 0)
        T = 17568
        neso = json.loads((DATA_DIR / "neso_mix_2024.json").read_text())["result"]["records"]
        mid = json.loads((DATA_DIR / "elexon_mid_2024.json").read_text())
    else:
        start_utc = datetime.datetime(2024, 12, 31, 18, 0)
        T = 17520
        raw = json.loads((DATA_DIR / "neso_mix_2025.json").read_text())["result"]["records"]
        neso = [r for r in raw if r["DATETIME"] < "2025-12-31T18:00:00"]
        mid = json.loads((DATA_DIR / "elexon_mid_2025.json").read_text())
    assert len(neso) == T, f"GB {year}: got {len(neso)}, expected {T}"
    era = json.loads((DATA_DIR / "era5_gb_birmingham_2024_2025.json").read_text())["hourly"]
    t_map = {t: float(v) for t, v in zip(era["time"], era["temperature_2m"])}

    ci = np.array([float(r["CARBON_INTENSITY"]) for r in neso])
    gen = np.array([float(r["GENERATION"] or 0) for r in neso])
    wind = np.array([float(r["WIND"] or 0) + float(r["WIND_EMB"] or 0) for r in neso])
    solar = np.array([float(r["SOLAR"] or 0) for r in neso])
    gas = np.array([float(r["GAS"] or 0) for r in neso])
    imports = np.array([float(r["IMPORTS"] or 0) for r in neso])
    nl = gen - wind - solar

    if year == 2025:
        gb_rows = list(csv.DictReader(GB_CSV.open(encoding="ascii")))
        assert np.array_equal(ci.reshape(365, 48)[:, :24].sum(axis=1), np.array([int(r["night_sum_24"]) for r in gb_rows]))
        assert np.array_equal(ci.reshape(365, 48)[:, 24:].sum(axis=1), np.array([int(r["day_sum_24"]) for r in gb_rows]))

    prices = np.empty(T)
    temp = np.empty(T)
    is_wk = np.empty(T, bool)
    hr = np.empty(T, int)
    missing_ts = []
    for i in range(T):
        dt = start_utc + datetime.timedelta(minutes=30 * i)
        ts = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        if ts not in mid:
            assert year == 2024 and ts == "2024-04-13T07:00:00Z", f"Unexpected missing Elexon {ts}"
            prices[i] = np.nan
            missing_ts.append(ts)
        else:
            prices[i] = float(mid[ts]["price"])
        temp[i] = t_map[dt.strftime("%Y-%m-%dT%H:00")]
        is_wk[i] = dt.weekday() < 5
        hr[i] = dt.hour
    if missing_ts:
        idx_all = np.arange(T)
        ok = np.isfinite(prices)
        prices = np.interp(idx_all, idx_all[ok], prices[ok])
        print(f"      Note: Elexon {year} upstream omitted {len(missing_ts)}/{T} HH slot ({missing_ts[0]}); linearly interpolated.")

    # Empirical price-bin MEF slope d(CI*GEN)/d(GEN-WIND-SOLAR)
    d_co2 = np.diff(ci * gen)
    d_nl = np.diff(nl)
    d_gas = np.diff(gas)
    emp_mef = np.empty(T)
    bins = []
    for lbl, msk in [("<=0", prices <= 0.0), ("0-40", (prices > 0.0) & (prices <= 40.0)),
                     ("40-100", (prices > 40.0) & (prices <= 100.0)), (">100", prices > 100.0)]:
        m = msk[:-1]
        sl = float((d_nl[m] @ d_co2[m]) / (d_nl[m] @ d_nl[m]))
        rg = float(np.corrcoef(d_nl[m], d_gas[m])[0, 1])
        emp_mef[msk] = sl
        bins.append((lbl, int(msk.sum()), sl, rg))

    phys_mef = np.where(prices <= 0.0, 0.0, np.where(prices >= 150.0, 550.0, 394.0))
    phys_mef10 = np.where(prices <= 10.0, 0.0, np.where(prices >= 150.0, 550.0, 394.0))
    duos = np.where(is_wk & (hr >= 16) & (hr < 19), GB_DUOS_RED,
                    np.where(is_wk & (((hr >= 7) & (hr < 16)) | ((hr >= 19) & (hr < 22))), GB_DUOS_AMB, GB_DUOS_GRN))
    return dict(
        T=T, dt=0.5, price=prices, ci=ci, gen=gen, wind=wind, solar=solar, gas=gas,
        imports=imports, nl=nl, temp=temp, is_wk=is_wk, hr=hr, duos=duos,
        emp_mef=emp_mef, phys_mef=phys_mef, phys_mef10=phys_mef10, bins=bins,
    )


def load_ec_country(cc: str, year: int, tz: ZoneInfo, era_file: str, gas_ef: float = 400.0) -> dict:
    jp = json.loads((DATA_DIR / f"ec_price_{cc}_{year}.json").read_text())
    lic = jp.get("license_info", "")
    assert "CC BY 4.0" in lic, f"{cc} {year} license not CC BY 4.0: {lic!r}"
    assert jp.get("unit") == "EUR / MWh", f"{cc} {year} unexpected unit: {jp.get('unit')}"

    pp = json.loads((DATA_DIR / f"ec_pp_{cc}_{year}.json").read_text())
    era = json.loads((DATA_DIR / era_file).read_text())["hourly"]
    t_map = {
        int(datetime.datetime.fromisoformat(t).replace(tzinfo=datetime.timezone.utc).timestamp()): float(v)
        for t, v in zip(era["time"], era["temperature_2m"])
    }

    t0 = int(datetime.datetime(year, 1, 1, 0, 0, tzinfo=tz).timestamp())
    t1 = int(datetime.datetime(year + 1, 1, 1, 0, 0, tzinfo=tz).timestamp())
    T = (t1 - t0) // 3600

    # Aggregate price (handles Q4 15-min SDAC cleanly)
    pb = {}
    for ts, v in zip(jp["unix_seconds"], jp["price"]):
        pb.setdefault((int(ts) // 3600) * 3600, []).append(float(v))
    price = np.array([float(np.mean(pb[t0 + 3600 * i])) for i in range(T)])

    # Aggregate public_power to hourly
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

    gas = np.nan_to_num(agg("Fossil gas"))
    waste = np.nan_to_num(agg("Waste"))
    others = np.nan_to_num(agg("Others"))
    hydro_ror = np.nan_to_num(agg("Hydro Run-of-River"))
    hydro_res = np.nan_to_num(agg("Hydro water reservoir"))
    hydro_ps = np.nan_to_num(agg("Hydro pumped storage"))
    wind = np.nan_to_num(agg("Wind onshore"))
    solar = np.nan_to_num(agg("Solar"))
    nuclear = np.nan_to_num(agg("Nuclear"))
    biomass = np.nan_to_num(agg("Biomass"))
    geoth = np.nan_to_num(agg("Geothermal"))
    cb = np.nan_to_num(agg("Cross border electricity trading"))  # + = import, - = export
    load = agg("Load")
    nl = agg("Residual load")
    n_nl_nan = int(np.isnan(nl).sum())
    if n_nl_nan > 0:
        nl = np.where(np.isfinite(nl), nl, np.nanmedian(nl))

    dom_gen = np.maximum(1.0, gas + waste + others + hydro_ror + hydro_res + hydro_ps + wind + solar + nuclear + biomass + geoth)
    # Domestic direct generation CI proxy (AT: gas+waste+others at 400; CH: others at 400)
    fossil_gen = gas + waste + others
    dom_ci = (fossil_gen * gas_ef) / dom_gen
    # With-import AvgCI proxy (positive net import weighted at 400 kg/MWh CCGT/neighbor proxy)
    imp = np.maximum(0.0, cb)
    imp_ci = (fossil_gen * gas_ef + imp * gas_ef) / np.maximum(1.0, dom_gen + imp)

    # Empirical residual-load slope d(fossil_gen * 400) / d(nl)
    d_co2 = np.diff(fossil_gen * gas_ef)
    d_nl = np.diff(nl)
    d_gas = np.diff(gas)
    emp_mef = np.empty(T)
    bins = []
    for lbl, msk in [("<=0", price <= 0.0), ("0-60", (price > 0.0) & (price <= 60.0)),
                     ("60-120", (price > 60.0) & (price <= 120.0)), (">120", price > 120.0)]:
        m = msk[:-1]
        if int(m.sum()) < 20 or float(d_nl[m] @ d_nl[m]) == 0.0:
            bins.append((lbl, int(msk.sum()), 0.0, 0.0))
            emp_mef[msk] = 0.0
            continue
        sl = float((d_nl[m] @ d_co2[m]) / (d_nl[m] @ d_nl[m]))
        rg = float(np.corrcoef(d_nl[m], d_gas[m])[0, 1]) if np.std(d_gas[m]) > 0 else 0.0
        emp_mef[msk] = sl
        bins.append((lbl, int(msk.sum()), sl, rg))

    # Physical MEF: 0 at <=0 or exporting surplus w/ negligible gas; 400 CCGT otherwise
    if cc == "at":
        phys_dom = np.where((price <= 0.0) | ((cb < 0.0) & (gas < 150.0)), 0.0, gas_ef)
    else:  # CH: nearly zero domestic fossil; positive net imports face European marginal fossil
        phys_dom = np.where((price <= 0.0) | (cb < 0.0), 0.0, gas_ef)
    phys_zero_dom = np.where((price <= 0.0) | (gas < 150.0), 0.0, gas_ef)

    dt_loc = [datetime.datetime.fromtimestamp(t0 + 3600 * i, datetime.timezone.utc).astimezone(tz) for i in range(T)]
    temp = np.array([t_map[t0 + 3600 * i] for i in range(T)])

    # Save Q4 raw 15-min arrays for AT
    q4 = None
    if cc == "at" and year == 2025:
        q4_t0 = int(datetime.datetime(2025, 10, 1, 0, 0, tzinfo=tz).timestamp())
        # Verify 15-min prices exist for every 900s slot in Q4
        p_map = {int(ts): float(v) for ts, v in zip(jp["unix_seconds"], jp["price"])}
        n15 = (t1 - q4_t0) // 900
        if all((q4_t0 + 900 * j) in p_map for j in range(n15)):
            p15 = np.array([p_map[q4_t0 + 900 * j] for j in range(n15)])
            t15 = np.array([t_map[((q4_t0 + 900 * j) // 3600) * 3600] for j in range(n15)])
            q4 = dict(p15=p15, t15=t15, n15=n15, h_start=(q4_t0 - t0) // 3600, h_end=T)

    return dict(
        T=T, dt=1.0, price=price, nl=nl, n_nl_nan=n_nl_nan, load=load, gas=gas, cb=cb,
        hydro=hydro_ror + hydro_res + hydro_ps, wind=wind, solar=solar, nuclear=nuclear,
        dom_ci=dom_ci, imp_ci=imp_ci, emp_mef=emp_mef, phys_mef=phys_dom,
        phys_zero_dom=phys_zero_dom, bins=bins, dt_loc=dt_loc, temp=temp,
        n_neg_raw=sum(float(v) <= 0.0 for v in jp["price"]), n_raw=len(jp["price"]),
        lic=lic, q4=q4,
    )


def causal_transition(label: str, cur: str, d0: dict, d1: dict, r_ref: float, tax: float,
                      gas_th: float, techs: dict, cop90_1: np.ndarray) -> list[str]:
    """Strictly causal 2024->2025 top200_cliff vs pwl_90 (alpha=0.00 & 0.50)."""
    dt = d1["dt"]
    T0, T1 = d0["T"], d1["T"]
    k_top = int(round(200.0 / dt))
    nl0, nl1 = d0["nl"], d1["nl"]
    p1 = d1["price"]
    base_e = np.full(T1, BASE_MW_E)
    gas_fuel = gas_th * GAS_EFF
    gas_co2 = 8760.0 * GAS_EF_TH / 1000.0

    # Pure physics baseline (All-el HP 0.8/8 Const 2.5 vs Hybrid HP90a 0.8/8 vs Hybrid E-b 2.0/8)
    lines = [f"  {label} ({cur}, causal 2024->2025, R_ref={cur} {r_ref:,.0f}/yr):"]
    for alpha in (0.00, 0.50):
        f_yr = alpha * r_ref
        r_var = (1.0 - alpha) * r_ref
        thr = float(np.sort(nl0)[-k_top])
        sc_msk = nl1 >= thr
        q90 = float(np.quantile(nl0, 0.90))
        s0 = np.maximum(0.0, nl0 - q90)
        k_pwl = r_var / (BASE_MW_E * float(dt * s0.sum()))
        pwl_add = k_pwl * np.maximum(0.0, nl1 - q90)

        for tnm, cfg in [
            ("top200_cliff", (np.zeros(T1), [(sc_msk, r_var / BASE_MW_E)])),
            ("pwl_90", (pwl_add, [])),
        ]:
            add_v, d_trm = cfg
            # Static 0.40 MW_e baseline
            stat_rev = f_yr + fsum(dt * add_v * base_e) + sum(rt * (float(base_e[m].max()) if np.any(m) else 0.0) for m, rt in d_trm)
            # Hybrid E-b 2.0/8 (tax + adder)
            r_eb = solve_dt_lp(np.ones(T1), EBOILER_ETA, 2.0, 8.0, p1 + tax + add_v, gas_fuel, dt,
                               vom_th=techs["E-b 2.0/8"]["vom_th"], dem_terms=d_trm)
            eb_rev = f_yr + fsum(dt * add_v * r_eb["e"]) + sum(rt * (float(r_eb["e"][m].max()) if np.any(m) else 0.0) for m, rt in d_trm)
            eb_co2 = (fsum(dt * d1["phys_mef"] * r_eb["e"]) + fsum(dt * GAS_EF_HI * r_eb["g"])) / 1000.0
            # Hybrid HP90a 0.8/8
            r_hp = solve_dt_lp(np.ones(T1), cop90_1, 0.8, 8.0, p1 + tax + add_v, gas_fuel, dt,
                               vom_th=techs["HP90a"]["vom_th"], dem_terms=d_trm)
            hp_rev = f_yr + fsum(dt * add_v * r_hp["e"]) + sum(rt * (float(r_hp["e"][m].max()) if np.any(m) else 0.0) for m, rt in d_trm)
            hp_co2 = (fsum(dt * d1["phys_mef"] * r_hp["e"]) + fsum(dt * GAS_EF_HI * r_hp["g"])) / 1000.0
            # All-el HP 0.8/8 Const 2.5
            r_ae = solve_dt_lp(np.ones(T1), 2.5, 0.8, 8.0, p1 + tax + add_v, gas_fuel, dt, gas_enabled=False, dem_terms=d_trm)
            ae_rev = f_yr + fsum(dt * add_v * r_ae["e"]) + sum(rt * (float(r_ae["e"][m].max()) if np.any(m) else 0.0) for m, rt in d_trm)
            # 1-full-hour sustained peak spike per MW_e (for GB 0.5h HH, single-HH pwl cost is 0.5x this value)
            spk = float(add_v.max()) + (r_var / BASE_MW_E if tnm == "top200_cliff" else 0.0)
            lines.append(
                f"    a={alpha:.2f} {tnm:12s} | Stat={100*stat_rev/r_ref:5.1f}% | AE_HP={100*ae_rev/r_ref:5.1f}% | "
                f"HP90={100*hp_rev/r_ref:5.1f}%({100*(hp_co2/gas_co2-1):+5.1f}%) | "
                f"Eb2/8={100*eb_rev/r_ref:5.1f}%({100*(eb_co2/gas_co2-1):+5.1f}%) | 1hSpk={cur} {spk:,.0f}/MW"
            )
    return lines


def print_grid_table(title: str, cur: str, d: dict, gas_th: float, techs: dict, cop90: np.ndarray,
                     cop120: np.ndarray, tariffs: list[tuple[str, np.ndarray, list, float, float, bool]],
                     r_ref: float, avg_ci: np.ndarray, phys_mef: np.ndarray, show_conn_be: bool = False):
    print(f"\n  --- {title} (Gas={cur} {gas_th:.2f}/MWh_th, R_ref={cur} {r_ref:,.0f}/yr) ---")
    print(f"  {'Tariff':16s} {'Tech':11s} {'Gas%':>6s} {'%Rrf':>6s} {'LCOH':>7s} {'dAvg%':>7s} {'dPhy%':>7s} {'Ab_Phy':>7s} {'err':>6s}")
    dt = d["dt"]
    T = d["T"]
    dem = np.ones(T)
    gas_fuel = gas_th * GAS_EFF
    g_co2 = 8760.0 * GAS_EF_TH / 1000.0
    g_cost = 8760.0 * gas_th
    rows_cache = {}
    for tname, lin_p, d_trm, f_yr, tax_only, is_spot in tariffs:
        net_v = lin_p - d["price"] - tax_only
        for nm in ["Gas base", "HP90a", "HP120a", "HP120w", "E-b 1.5/8", "E-b 2.0/8", "E-b 4.0/24"]:
            if nm == "Gas base":
                print(f"  {tname:16s} {nm:11s} {'100.0%':>6s} {'0%':>6s} {gas_th:7.2f} {'+0.0%':>7s} {'+0.0%':>7s} {'n/a':>7s} {'0.00':>6s}")
                continue
            tc = techs[nm]
            cop = cop90 if nm == "HP90a" else (cop120 if nm == "HP120a" else (3.0 if nm == "HP120w" else EBOILER_ETA))
            r = solve_dt_lp(dem, cop, tc["cap_e"], tc["tes"], lin_p, gas_fuel, dt, vom_th=tc["vom_th"], dem_terms=d_trm)
            tot_cost = r["cost"] + tc["ann"] + f_yr
            lcoh = tot_cost / 8760.0
            gas_sh = 100.0 * fsum(dt * GAS_EFF * r["g"]) / 8760.0
            net_rev = f_yr + fsum(dt * net_v * r["e"]) + sum(rt * (float(r["e"][m].max()) if np.any(m) else 0.0) for m, rt in d_trm)
            avg_co2 = (fsum(dt * avg_ci * r["e"]) + fsum(dt * GAS_EF_HI * r["g"])) / 1000.0
            phy_co2 = (fsum(dt * phys_mef * r["e"]) + fsum(dt * GAS_EF_HI * r["g"])) / 1000.0
            d_avg = 100.0 * (avg_co2 / g_co2 - 1.0)
            d_phy = 100.0 * (phy_co2 / g_co2 - 1.0)
            ab = f"{(tot_cost - g_cost) / (g_co2 - phy_co2):+7.0f}" if (g_co2 - phy_co2) > 5.0 else "    n/a"
            print(f"  {tname:16s} {nm:11s} {gas_sh:5.1f}% {100*net_rev/r_ref:5.0f}% {lcoh:7.2f} {d_avg:+6.1f}% {d_phy:+6.1f}% {ab} {r['err']:6.3f}")
            rows_cache[(tname, nm)] = (tot_cost, phy_co2)

    if show_conn_be:
        cf = crf(WACC, CONN_LIFE)
        print(f"  Grid-connection CAPEX break-even ({cur}/kW_e above 0.80 MW_e, 25 yr, 7% WACC):")
        for tname in [t[0] for t in tariffs if t[5]]:
            for eb_nm in ("E-b 2.0/8", "E-b 4.0/24"):
                dkw = (techs[eb_nm]["cap_e"] - 0.80) * 1000.0
                c_eb = rows_cache[(tname, eb_nm)][0]
                be_120a = (rows_cache[(tname, "HP120a")][0] - c_eb) / (dkw * cf)
                be_120w = (rows_cache[(tname, "HP120w")][0] - c_eb) / (dkw * cf)
                print(f"    {tname:16s} {eb_nm:10s} (Δ{dkw:4.0f} kW_e): vs HP120a={be_120a:+7.0f} {cur}/kW_e | vs HP120w={be_120w:+7.0f} {cur}/kW_e")


def main():
    print("=" * 120)
    print("GREAT BRITAIN (GB, GBP), AUSTRIA (AT, EUR) & SWITZERLAND (CH, CHF) — 2024-2025 INDUSTRIAL HEAT AUDIT")
    print("=" * 120)
    print("  [0] Licensing & Provenance:")
    print("      IE(SEM): EXCLUDED — energy-charts.info bzn=IE(SEM) returned non-CC-BY-4.0 ('private and internal use only').")
    print(f"      FX policy: ZERO cross-grid FX pooling. Single ECB 2025 avg rates used solely for DEA/SMARD translation:")
    print(f"                 EUR/GBP = {ECB_2025_EUR_GBP:.4f} (GB DEA CAPEX only) | EUR/CHF = {ECB_2025_EUR_CHF:.4f} (CH SMARD+DEA)")
    for fn in sorted(DATA_DIR.glob("*.json")):
        print(f"      {fn.name:36s} sha256={sha12(fn)}")

    cat = ebs.load_dea_catalog(REAL_LOAD_DIR)
    tech_eur = build_tech_costs(cat, 1.0)
    tech_gbp = build_tech_costs(cat, ECB_2025_EUR_GBP)
    tech_chf = build_tech_costs(cat, ECB_2025_EUR_CHF)

    gb24 = load_gb(2024)
    gb25 = load_gb(2025)
    at24 = load_ec_country("at", 2024, VIE_TZ, "era5_at_vienna_2024_2025.json", 400.0)
    at25 = load_ec_country("at", 2025, VIE_TZ, "era5_at_vienna_2024_2025.json", 400.0)
    ch24 = load_ec_country("ch", 2024, ZRH_TZ, "era5_ch_zurich_2024_2025.json", 400.0)
    ch25 = load_ec_country("ch", 2025, ZRH_TZ, "era5_ch_zurich_2024_2025.json", 400.0)

    # Linz temperature sensitivity for AT
    era_linz = json.loads((DATA_DIR / "era5_at_linz_2024_2025.json").read_text())["hourly"]
    t_linz_map = {int(datetime.datetime.fromisoformat(t).replace(tzinfo=datetime.timezone.utc).timestamp()): float(v)
                  for t, v in zip(era_linz["time"], era_linz["temperature_2m"])}
    t0_at = int(datetime.datetime(2025, 1, 1, 0, 0, tzinfo=VIE_TZ).timestamp())
    temp_linz = np.array([t_linz_map[t0_at + 3600 * i] for i in range(8760)])

    # Check cbpf GW units & summaries
    print("\n  [0B] Grid Summary & Marginal Emissions Diagnostics (2025):")
    for nm, cur, d, avg_c in [("GB", "GBP", gb25, gb25["ci"]), ("AT", "EUR", at25, at25["dom_ci"]), ("CH", "CHF", ch25, ch25["dom_ci"])]:
        p_disp = d["price"] * (ECB_2025_EUR_CHF if nm == "CH" else 1.0)
        n_neg = int(np.sum(d["price"] <= 0.0))
        hr_neg = n_neg * d["dt"]
        print(f"    {nm} ({cur}, T={d['T']} x {d['dt']}h): mean={p_disp.mean():.2f}, <=0: {n_neg} slots ({hr_neg:.1f} h), "
              f"T_air={d['temp'].mean():.2f} C, AvgCI={avg_c.mean():.1f} kg/MWh"
              + (f", impCI={d['imp_ci'].mean():.1f}" if nm != "GB" else ""))
        print("      EmpMEF bins: " + ", ".join(f"{l}={s:.1f}(n={n},r_g={r:.2f})" for l, n, s, r in d["bins"]))
    print(f"    AT 2025 raw price pts={at25['n_raw']} (<=0 raw={at25['n_neg_raw']}), Q4 15-min available={at25['q4'] is not None}, nl_NaN={at25['n_nl_nan']}")
    print(f"    CH 2025 raw price pts={ch25['n_raw']} (<=0 raw={ch25['n_neg_raw']}), nl_NaN={ch25['n_nl_nan']}, net_import_mean={ch25['cb'].mean():.1f} MW")
    print(f"    GB 2025 bit-for-bit match to gb2025.csv: PASS (17,520 HH). Gas EF=224.0 kg/MWh_th (UK GCV 200.0 note).")

    # =========================================================================
    # [1] GREAT BRITAIN (GB, GBP ex-VAT)
    # =========================================================================
    print("\n" + "=" * 120)
    print("[1] GREAT BRITAIN (GB, GBP ex-VAT, 17,520 HH x 0.5h, ERA5 Birmingham)")
    print("=" * 120)
    gb_cop75 = lorenz_cop(gb25["temp"], 75.0)
    gb_cop90 = lorenz_cop(gb25["temp"], 90.0)
    gb_cop120 = lorenz_cop(gb25["temp"], 120.0)
    gb_rref = float(0.5 * np.sum(gb25["duos"] * BASE_MW_E))
    gb_sc200 = np.zeros(gb25["T"], dtype=bool)
    gb_sc200[np.argsort(gb25["nl"])[-400:]] = True
    gb_q90_24 = float(np.quantile(gb24["nl"], 0.90))
    gb_pwl_add = (0.5 * gb_rref / (BASE_MW_E * 0.5 * float(np.maximum(0.0, gb24["nl"] - gb_q90_24).sum()))) * np.maximum(0.0, gb25["nl"] - gb_q90_24)
    gb_tariffs = [
        ("spot_ccl7.75", gb25["price"] + GB_CCL_MWH, [], 0.0, GB_CCL_MWH, True),
        ("spot_lev40", gb25["price"] + GB_LEV40_MWH, [], 0.0, GB_LEV40_MWH, True),
        ("spot_lev55", gb25["price"] + GB_LEV55_MWH, [], 0.0, GB_LEV55_MWH, False),
        ("duos_rag+40", gb25["price"] + gb25["duos"] + GB_LEV40_MWH, [], 0.0, GB_LEV40_MWH, False),
        ("e7_static", np.where((gb25["hr"] >= 0) & (gb25["hr"] < 7), GB_E7_LO, GB_E7_HI), [], 0.0, 0.0, False),
        ("naive_top200+40", gb25["price"] + GB_LEV40_MWH, [(gb_sc200, gb_rref / BASE_MW_E)], 0.0, GB_LEV40_MWH, False),
        ("fix50_t200+40", gb25["price"] + GB_LEV40_MWH, [(gb_sc200, 0.5 * gb_rref / BASE_MW_E)], 0.5 * gb_rref, GB_LEV40_MWH, False),
        ("fix50_pwl90+40", gb25["price"] + GB_LEV40_MWH + gb_pwl_add, [], 0.5 * gb_rref, GB_LEV40_MWH, True),
    ]
    print(f"  COP means: 75C={gb_cop75.mean():.2f}, 90C={gb_cop90.mean():.2f}, 120C={gb_cop120.mean():.2f} | Gas base=£{GB_GAS_BASE_HI/GAS_EFF:.2f}/MWh_th (£{GB_GAS_BASE_HI:.2f}/MWh_Hi)")
    print_grid_table("GB Base Gas £45/MWh_Hi (uk_dispatch.py)", "GBP", gb25, GB_GAS_BASE_HI / GAS_EFF, tech_gbp,
                     gb_cop90, gb_cop120, gb_tariffs, gb_rref, gb25["ci"], gb25["phys_mef"], show_conn_be=True)

    # GB Gas sensitivity (DESNZ £53/MWh & UK ETS £54.69/MWh_Hi)
    print("\n  GB Gas-price sensitivity (fix50_pwl90+40 & spot_ccl7.75):")
    for glbl, g_hi in [("DESNZ £53", GB_GAS_DESNZ_HI), ("£45+UK_ETS £54.69", GB_GAS_ETS_HI)]:
        g_th = g_hi / GAS_EFF
        for tnm, lp, dt_t, f_yr, _, _ in [gb_tariffs[0], gb_tariffs[7]]:
            r_eb = solve_dt_lp(np.ones(gb25["T"]), EBOILER_ETA, 2.0, 8.0, lp, g_hi, 0.5, vom_th=tech_gbp["E-b 2.0/8"]["vom_th"], dem_terms=dt_t)
            r_hp = solve_dt_lp(np.ones(gb25["T"]), gb_cop90, 0.8, 8.0, lp, g_hi, 0.5, vom_th=tech_gbp["HP90a"]["vom_th"], dem_terms=dt_t)
            c_eb = (r_eb["cost"] + tech_gbp["E-b 2.0/8"]["ann"] + f_yr) / 8760.0
            c_hp = (r_hp["cost"] + tech_gbp["HP90a"]["ann"] + f_yr) / 8760.0
            p_eb = 100 * ((fsum(0.5 * gb25["phys_mef"] * r_eb["e"]) + fsum(0.5 * GAS_EF_HI * r_eb["g"])) / (8760 * GAS_EF_TH) - 1)
            p_hp = 100 * ((fsum(0.5 * gb25["phys_mef"] * r_hp["e"]) + fsum(0.5 * GAS_EF_HI * r_hp["g"])) / (8760 * GAS_EF_TH) - 1)
            print(f"    {glbl:18s} (Gas={g_th:.2f}) | {tnm:15s} | Eb2/8: £{c_eb:.2f} ({p_eb:+5.1f}%) | HP90a: £{c_hp:.2f} ({p_hp:+5.1f}%)")

    # GB quick 50/50 split-T cascade check (Fix50+pwl90+40)
    print("\n  GB Split-T Cascade Check (50% 75C / 50% 130C, fix50_pwl90+40, P5 TES):")
    gb_d05 = np.full(gb25["T"], 0.5)
    gb_lp_p = gb25["price"] + GB_LEV40_MWH + gb_pwl_add
    eb_ann = (cat["eboiler"]["inv_25"] * crf(WACC, cat["eboiler"]["life"]) + cat["eboiler"]["fom_raw_19"]) * EBOILER_ETA * ECB_2025_EUR_GBP
    hp_ann = (cat["hthp_125"]["inv_25_dir"] * crf(WACC, cat["hthp_125"]["life"]) + cat["hthp_125"]["fom_raw_19"]) * ECB_2025_EUR_GBP
    tes_ann = 50_000.0 * (crf(WACC, 25.0) + 0.01) * ECB_2025_EUR_GBP
    for lbl, h, eb_mw, tl, th in [("HP-only 0.5/8", 0.5, 0.0, 8.0, 0.0), ("E-b-only 2.0/8", 0.0, 2.0, 0.0, 8.0), ("Stack .5+1.5/4+4", 0.5, 1.5, 4.0, 4.0)]:
        rc = solve_cascade_gb(gb_d05, gb_d05, gb_cop75, h, eb_mw, tl, th, gb_lp_p, GB_GAS_BASE_HI, 0.5,
                              cat["hthp_125"]["vom_other_19"] * ECB_2025_EUR_GBP, cat["eboiler"]["vom_other_19"] * ECB_2025_EUR_GBP)
        lcoh = (rc["cost"] + h * hp_ann + eb_mw * eb_ann + (tl + th) * tes_ann + 0.5 * gb_rref) / 8760.0
        dphy = 100 * ((fsum(0.5 * gb25["phys_mef"] * rc["e"]) + fsum(0.5 * GAS_EF_HI * rc["g"])) / (8760 * GAS_EF_TH) - 1)
        print(f"    {lbl:18s}: LCOH=£{lcoh:.2f}/MWh_th | Gas={100*fsum(0.5*GAS_EFF*rc['g'])/8760:5.1f}% | dPhy={dphy:+5.1f}% | err={rc['err']:.4f}")

    # =========================================================================
    # [2] AUSTRIA (AT, EUR ex-VAT)
    # =========================================================================
    print("\n" + "=" * 120)
    print("[2] AUSTRIA (AT, EUR ex-VAT, 8,760 h, CC BY 4.0 SMARD.de, ERA5 Vienna / Linz)")
    print("=" * 120)
    at_cop90 = lorenz_cop(at25["temp"], 90.0)
    at_cop120 = lorenz_cop(at25["temp"], 120.0)
    at_cop90_linz = lorenz_cop(temp_linz, 90.0)
    all_at = np.ones(8760, dtype=bool)
    at_rref = float(BASE_MW_E * AT_WIEN_LP_MW * (1.0 + AT_EAG_RATE) + 8760.0 * BASE_MW_E * AT_WIEN_AP_MWH * (1.0 + AT_EAG_RATE))
    at_sc200 = np.zeros(8760, dtype=bool)
    at_sc200[np.argsort(at25["nl"])[-200:]] = True
    at_q90_24 = float(np.quantile(at24["nl"], 0.90))
    at_pwl_add = (0.5 * at_rref / (BASE_MW_E * float(np.maximum(0.0, at24["nl"] - at_q90_24).sum()))) * np.maximum(0.0, at25["nl"] - at_q90_24)
    at_tariffs = [
        ("ne5_wien", at25["price"] + AT_EABG_MWH + AT_WIEN_AP_MWH * (1.0 + AT_EAG_RATE), [(all_at, AT_WIEN_LP_MW * (1.0 + AT_EAG_RATE))], 0.0, AT_EABG_MWH, False),
        ("ne5_ooe", at25["price"] + AT_EABG_MWH + AT_OOE_NE5_AP_MWH * (1.0 + AT_EAG_RATE), [(all_at, AT_OOE_NE5_LP_MW * (1.0 + AT_EAG_RATE))], 0.0, AT_EABG_MWH, False),
        ("ne3_ooe_110kV", at25["price"] + AT_EABG_MWH + AT_OOE_NE3_AP_MWH * (1.0 + AT_EAG_RATE), [(all_at, AT_OOE_NE3_LP_MW * (1.0 + AT_EAG_RATE))], 0.0, AT_EABG_MWH, False),
        ("spot_eabg15", at25["price"] + AT_EABG_MWH, [], 0.0, AT_EABG_MWH, True),
        ("naive_top200", at25["price"] + AT_EABG_MWH, [(at_sc200, at_rref / BASE_MW_E)], 0.0, AT_EABG_MWH, False),
        ("fix50_t200", at25["price"] + AT_EABG_MWH, [(at_sc200, 0.5 * at_rref / BASE_MW_E)], 0.5 * at_rref, AT_EABG_MWH, False),
        ("fix50_pwl90", at25["price"] + AT_EABG_MWH + at_pwl_add, [], 0.5 * at_rref, AT_EABG_MWH, True),
    ]
    print(f"  COP means Vienna: 90C={at_cop90.mean():.2f}, 120C={at_cop120.mean():.2f} (Linz 90C={at_cop90_linz.mean():.2f}) | Gas NEHG=€{AT_GAS_TH_NEHG:.2f}/MWh_th (ETS €{AT_GAS_TH_ETS:.2f})")
    print(f"  Note: BGBl. II Nr. 416/2024 EAG-Förderpauschale = EUR {AT_EAG_PAUSCHALE_YR:,.2f}/yr fixed per NE5 meter (+EUR {AT_EAG_PAUSCHALE_YR/8760:.2f}/MWh_th) vs EUR {AT_EAG_PAUSCHALE_NE3_YR:,.2f}/yr for NE1-NE3 (+EUR {AT_EAG_PAUSCHALE_NE3_YR/8760:.2f}/MWh_th standalone; omitted from marginal dispatch). BGBl. II Nr. 419/2024 Förderbeitrag = 10.32%.")
    print_grid_table(f"AT Gas NEHG €55/t (€{AT_GAS_TH_NEHG:.2f}/MWh_th, PhysMEF hydro/gas)", "EUR", at25, AT_GAS_TH_NEHG, tech_eur,
                     at_cop90, at_cop120, at_tariffs, at_rref, at25["dom_ci"], at25["phys_mef"], show_conn_be=True)

    # AT Gas EU ETS + Q4 15-min vs hourly check
    print("\n  AT EU ETS €73.43/t & Q4 2025 15-min vs hourly check (spot_eabg15):")
    for glbl, gth in [("EUR 55/MWh_th", 55.0), (f"EU ETS €{AT_GAS_TH_ETS:.2f}", AT_GAS_TH_ETS), ("EUR 85/MWh_th", 85.0)]:
        r_eb = solve_dt_lp(np.ones(8760), EBOILER_ETA, 2.0, 8.0, at25["price"] + AT_EABG_MWH + at_pwl_add, gth * GAS_EFF, 1.0, vom_th=tech_eur["E-b 2.0/8"]["vom_th"])
        lcoh = (r_eb["cost"] + tech_eur["E-b 2.0/8"]["ann"] + 0.5 * at_rref) / 8760.0
        print(f"    {glbl:15s} fix50_pwl90 E-b 2.0/8: €{lcoh:.2f}/MWh_th | Gas={100*fsum(GAS_EFF*r_eb['g'])/8760:5.1f}%")
    if at25["q4"] is not None:
        q4 = at25["q4"]
        hs, he = q4["h_start"], q4["h_end"]
        c_h = lorenz_cop(at25["temp"][hs:he], 90.0)
        c_15 = lorenz_cop(q4["t15"], 90.0)
        for nm, cap, tes, cp_h, cp_15 in [("E-b 2.0/8", 2.0, 8.0, EBOILER_ETA, EBOILER_ETA), ("HP90a 0.8/8", 0.8, 8.0, c_h, c_15)]:
            rh = solve_dt_lp(np.ones(he - hs), cp_h, cap, tes, at25["price"][hs:he] + AT_EABG_MWH, AT_GAS_HI_NEHG, 1.0, vom_th=tech_eur[nm if nm == "E-b 2.0/8" else "HP90a"]["vom_th"])
            r15 = solve_dt_lp(np.ones(q4["n15"]), cp_15, cap, tes, q4["p15"] + AT_EABG_MWH, AT_GAS_HI_NEHG, 0.25, vom_th=tech_eur[nm if nm == "E-b 2.0/8" else "HP90a"]["vom_th"])
            print(f"    Q4 2025 {nm:12s} ({q4['n15']} x 15m vs {he-hs} x 1h): 1h=€{rh['cost']:,.0f} | 15m=€{r15['cost']:,.0f} | diff={r15['cost']-rh['cost']:+,.0f} EUR ({100*(r15['cost']/rh['cost']-1):+.2f}%)")

    # =========================================================================
    # [3] SWITZERLAND (CH, CHF ex-VAT; SMARD EUR * 0.9370)
    # =========================================================================
    print("\n" + "=" * 120)
    print(f"[3] SWITZERLAND (CH, CHF ex-VAT, 8,760 h, CC BY 4.0 SMARD.de x ECB {ECB_2025_EUR_CHF:.4f}, ERA5 Zurich)")
    print("=" * 120)
    ch_p25 = ch25["price"] * ECB_2025_EUR_CHF
    ch_p24 = ch24["price"] * ECB_2025_EUR_CHF
    ch_cop90 = lorenz_cop(ch25["temp"], 90.0)
    ch_cop120 = lorenz_cop(ch25["temp"], 120.0)
    ch_pk_msk = np.array([(dt.weekday() < 5) and (7 <= dt.hour < 20) for dt in ch25["dt_loc"]])
    ch_mo = np.array([dt.month for dt in ch25["dt_loc"]])
    ch_dem_16l = [(ch_pk_msk & (ch_mo == m), CH_EKZ_16L_LP_MO) for m in range(1, 13)]
    ch_dem_16ls = [(ch_pk_msk & (ch_mo == m), CH_EKZ_16LS_LP_MO) for m in range(1, 13)]
    ch_rref = float(12.0 * CH_EKZ_16L_LP_MO * BASE_MW_E + 8760.0 * BASE_MW_E * CH_EKZ_16L_AP_MWH)
    ch_sc200 = np.zeros(8760, dtype=bool)
    ch_sc200[np.argsort(ch25["nl"])[-200:]] = True
    ch_q90_24 = float(np.quantile(ch24["nl"], 0.90))
    ch_pwl_add = (0.5 * ch_rref / (BASE_MW_E * float(np.maximum(0.0, ch24["nl"] - ch_q90_24).sum()))) * np.maximum(0.0, ch25["nl"] - ch_q90_24)
    ch_tariffs = [
        ("ekz_16l", ch_p25 + CH_FED_SURCH_MWH + CH_EKZ_16L_AP_MWH, ch_dem_16l, 0.0, CH_FED_SURCH_MWH, False),
        ("ekz_16ls", ch_p25 + CH_FED_SURCH_MWH + CH_EKZ_16LS_AP_MWH, ch_dem_16ls, 0.0, CH_FED_SURCH_MWH, False),
        ("spot_fed32.4", ch_p25 + CH_FED_SURCH_MWH, [], 0.0, CH_FED_SURCH_MWH, True),
        ("naive_top200", ch_p25 + CH_FED_SURCH_MWH, [(ch_sc200, ch_rref / BASE_MW_E)], 0.0, CH_FED_SURCH_MWH, False),
        ("fix50_t200", ch_p25 + CH_FED_SURCH_MWH, [(ch_sc200, 0.5 * ch_rref / BASE_MW_E)], 0.5 * ch_rref, CH_FED_SURCH_MWH, False),
        ("fix50_pwl90", ch_p25 + CH_FED_SURCH_MWH + ch_pwl_add, [], 0.5 * ch_rref, CH_FED_SURCH_MWH, True),
    ]
    print(f"  COP means Zurich: 90C={ch_cop90.mean():.2f}, 120C={ch_cop120.mean():.2f} | Gas CO2-levy CHF 120/t = CHF {CH_GAS_TH_CO2:.2f}/MWh_th (exempt: CHF {CH_GAS_TH_EXEMPT:.2f})")
    ch_d_chf = dict(ch25, price=ch_p25)
    print_grid_table("CH Gas CO2 CHF 120/t (CHF 81.04/MWh_th, PhysMEF import/export)", "CHF", ch_d_chf, CH_GAS_TH_CO2,
                     tech_chf, ch_cop90, ch_cop120, ch_tariffs, ch_rref, ch25["dom_ci"], ch25["phys_mef"], show_conn_be=True)
    # CO2-exempt sensitivity check
    r_ex = solve_dt_lp(np.ones(8760), EBOILER_ETA, 2.0, 8.0, ch_p25 + CH_FED_SURCH_MWH + ch_pwl_add, CH_GAS_HI_EXEMPT, 1.0, vom_th=tech_chf["E-b 2.0/8"]["vom_th"])
    r_exh = solve_dt_lp(np.ones(8760), ch_cop90, 0.8, 8.0, ch_p25 + CH_FED_SURCH_MWH + ch_pwl_add, CH_GAS_HI_EXEMPT, 1.0, vom_th=tech_chf["HP90a"]["vom_th"])
    print(f"  CH CO2-levy-exempt (EnAW/ETS, Gas=CHF {CH_GAS_TH_EXEMPT:.2f}) fix50_pwl90: "
          f"Eb2/8=CHF {(r_ex['cost']+tech_chf['E-b 2.0/8']['ann']+0.5*ch_rref)/8760:.2f} (Gas {100*fsum(GAS_EFF*r_ex['g'])/8760:.1f}%) | "
          f"HP90a=CHF {(r_exh['cost']+tech_chf['HP90a']['ann']+0.5*ch_rref)/8760:.2f} (Gas {100*fsum(GAS_EFF*r_exh['g'])/8760:.1f}%)")
    print(f"  CH cross-border CO2 contrast (fix50_pwl90 E-b 2.0/8): domestic-only zero-fossil vs import-tagged 400 kg/MWh shown above (AvgCI dom={ch25['dom_ci'].mean():.1f} vs imp={ch25['imp_ci'].mean():.1f} kg/MWh).")

    # =========================================================================
    # [4] STRICTLY CAUSAL 2024 -> 2025 EX-ANTE TRANSITION (top200_cliff vs pwl_90)
    # =========================================================================
    print("\n" + "=" * 120)
    print("[4] STRICTLY CAUSAL 2024 -> 2025 TRANSITION (top200_cliff vs pwl_90, zero year-2025 peeking)")
    print("=" * 120)
    for ln in causal_transition("GB", "GBP", gb24, gb25, gb_rref, GB_LEV40_MWH, GB_GAS_BASE_HI / GAS_EFF, tech_gbp, gb_cop90):
        print(ln)
    for ln in causal_transition("AT", "EUR", at24, at25, at_rref, AT_EABG_MWH, AT_GAS_TH_NEHG, tech_eur, at_cop90):
        print(ln)
    ch24_c = dict(ch24, price=ch24["price"] * ECB_2025_EUR_CHF)
    for ln in causal_transition("CH", "CHF", ch24_c, ch_d_chf, ch_rref, CH_FED_SURCH_MWH, CH_GAS_TH_CO2, tech_chf, ch_cop90):
        print(ln)

    # =========================================================================
    # [5] EXACT HiGHS MILP EXCLUSIVITY CHECKS (E-b 2.0/8, pure spot)
    # =========================================================================
    print("\n" + "=" * 120)
    print("[5] EXACT HiGHS MILP EXCLUSIVITY CHECKS (E-b 2.0/8, pure wholesale spot, ALL <=0 slots binary)")
    print("=" * 120)
    for nm, cur, d, gas_f, tc in [
        ("GB", "GBP", gb25, GB_GAS_BASE_HI, tech_gbp["E-b 2.0/8"]),
        ("AT", "EUR", at25, AT_GAS_HI_NEHG, tech_eur["E-b 2.0/8"]),
        ("CH", "CHF", ch_d_chf, CH_GAS_HI_CO2, tech_chf["E-b 2.0/8"]),
    ]:
        rl = solve_dt_lp(np.ones(d["T"]), EBOILER_ETA, 2.0, 8.0, d["price"], gas_f, d["dt"], vom_th=tc["vom_th"])
        rm = solve_dt_lp(np.ones(d["T"]), EBOILER_ETA, 2.0, 8.0, d["price"], gas_f, d["dt"], vom_th=tc["vom_th"], force_milp_neg=True)
        neg = (d["price"] + tc["vom_th"] * EBOILER_ETA) <= 0.0
        ndis = float(d["dt"] * rm["d"][neg].sum())
        print(f"  {nm} ({cur}): bins={rm['n_bins']:4d} | guardLP={rl['cost']:,.2f} (sim={rl['max_sim']:.1e}, err={rl['err']:.4f}) | "
              f"MILP={rm['cost']:,.2f} (sim={rm['max_sim']:.1e}, neg_dis={ndis:.1f}, gap={rm['gap']:.1e}) | diff={rl['cost']-rm['cost']:+.2f} {cur}")
    print("\nDONE GB/AT/CH AUDIT")


if __name__ == "__main__":
    main()
