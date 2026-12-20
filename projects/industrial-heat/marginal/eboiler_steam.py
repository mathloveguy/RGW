"""High-temperature industrial steam (100-180 C): electric boiler + TES vs HTHP + TES audit (2025).

Closes the high-temperature steam & low-CAPEX electrification gap across:
  - 5 EUR industrial grids (full CAPEX / LCOH / abatement EUR/tCO2, zero FX pooling):
      FR (TURPE 7 LU + accise EI, top200_nl_ei, spot)
      DE-LU (E+Lev 13.03, std_100 annual peak, top200_nl, spot)
      ES (6.1TD seg4 + IEE, top200_nl, spot)
      NL (ATR85 S5, top200_nl_s5, spot)
      IT-North (MTA3 host, top200_nl_host, spot)
  - 5 non-EUR contrast grids (native-currency P_e/P_g threshold & physical CI <= CI_be hours only):
      DK1 (DKK), PL (PLN), AU SA1 (AUD), AU VIC1 (AUD), JP Kyushu (JPY)

All inputs are free, zero-auth, openly licensed (CC BY 4.0 / public) local 2025 caches
(zero PJM data). Reuses verified loaders and tariff rules from sibling P5 scripts.

Epistemic status: AI-check modeled LP/MILP dispatch using public historical prices/generation
and DEA Technology Data Catalogue parameters; no site bills, vendor quotes, human expert review,
or realized emissions reductions.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timedelta, timezone
from math import fsum

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix, csc_matrix, hstack as sp_hstack, vstack as sp_vstack

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import au_dispatch as aud
import de_dispatch as ded
import es_dispatch as esd
import fr_dispatch as frd
import jp_dispatch as jpd
import nl_it_dispatch as nlit
import pl_dk_dispatch as pldk
import process_realism as pr
import real_load_vfd as rlv

NS_X = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
WACC = 0.07
GAS_EFF_LHV = 0.90
GAS_EF_FUEL_HI = 201.6          # kg CO2 / MWh_Hi (PCI), EU P5 convention
GAS_EF_TH = GAS_EF_FUEL_HI / GAS_EFF_LHV  # 224.0 kg CO2 / MWh_th
EBOILER_ETA = 0.99              # DEA 310.1 annual average net efficiency
TES_LOSS_H = 0.001              # 0.1%/h standing loss (P5 convention)
TES_RET = 1.0 - TES_LOSS_H      # 0.999 hourly retention
PE_PG_LHV_THRESH = EBOILER_ETA / GAS_EFF_LHV  # 1.100 => P_e < 0.99 * P_g_th
CI_BE_DIRECT = EBOILER_ETA * GAS_EF_TH        # 221.76 kg CO2 / MWh_el


def sha256_prefix(path: str, n: int = 12) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def crf(r: float, n: float) -> float:
    return r * (1.0 + r) ** n / ((1.0 + r) ** n - 1.0)


def read_dea_sheet_map(path: str, sheet_substr: str) -> dict[str, dict[str, str]]:
    """Read rows of a DEA Excel sheet keyed by label column (A or B) -> {col: val}."""
    with zipfile.ZipFile(path) as z:
        ss = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS_X):
                ss.append("".join(t.text or "" for t in si.findall(".//m:t", NS_X)))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rmap = {r.attrib["Id"]: r.attrib["Target"] for r in rels}
        for sh in wb.findall(".//m:sheet", NS_X):
            if sheet_substr.lower() in sh.attrib["name"].lower():
                tgt = rmap[sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]].lstrip("/")
                if not tgt.startswith("xl/"):
                    tgt = "xl/" + tgt
                root = ET.fromstring(z.read(tgt))
                out = {}
                for row in root.findall(".//m:sheetData/m:row", NS_X):
                    cells = {}
                    for c in row.findall("m:c", NS_X):
                        col = "".join(ch for ch in c.attrib["r"] if ch.isalpha())
                        v = c.find("m:v", NS_X)
                        if v is None:
                            is_el = c.find("m:is", NS_X)
                            val = "".join(x.text or "" for x in is_el.findall(".//m:t", NS_X)) if is_el is not None else ""
                        elif c.attrib.get("t") == "s":
                            val = ss[int(v.text)]
                        else:
                            val = v.text
                        cells[col] = str(val).strip()
                    lbl = cells.get("A", "") or cells.get("B", "")
                    if lbl:
                        out[lbl] = cells
                return out
    raise KeyError(f"Sheet matching {sheet_substr!r} not found in {path}")


def load_dea_catalog(real_load_dir: str) -> dict:
    """Extract verbatim DEA industrial-heat & storage rows plus PyPSA 2025 EUR mirror."""
    p_ih = os.path.join(real_load_dir, "dea_ind_heat.xlsx")
    p_st = os.path.join(real_load_dir, "dea_storage.xlsx")
    p_py = os.path.join(real_load_dir, "pypsa_costs_2025.csv")

    s310 = read_dea_sheet_map(p_ih, "310.1")
    s311 = read_dea_sheet_map(p_ih, "311.1c")
    s302a = read_dea_sheet_map(p_ih, "302.a")
    s302b = read_dea_sheet_map(p_ih, "302.b")
    s141 = read_dea_sheet_map(p_st, "141 ")
    s143a = read_dea_sheet_map(p_st, "143a")
    s143b = read_dea_sheet_map(p_st, "143b")

    py = {}
    with open(p_py) as f:
        for r in csv.DictReader(f):
            py[(r["technology"], r["parameter"])] = float(r["value"])

    # Exact DEA 2020-col values (2019 EUR for ind_heat; 2020 EUR for storage) & PyPSA 2025 EUR mirror
    eb_inv_25 = py[("electric boiler steam", "investment")] * 1000.0  # EUR/MW_th (94,960.2)
    gb_inv_25 = py[("gas boiler steam", "investment")] * 1000.0       # EUR/MW_th (63,306.8)
    hp125_dir_25 = py[("industrial heat pump medium temperature", "investment")] * 1000.0  # 1,044,562.2 (direct nominal)
    hp150_dir_25 = py[("industrial heat pump high temperature", "investment")] * 1000.0    # 1,253,474.6 (direct nominal)
    tes141_25 = py[("central water tank storage", "investment")] * 1000.0                 # 3,817.4 EUR/MWh_th

    cat = {
        "shas": {
            "dea_ind_heat.xlsx": sha256_prefix(p_ih),
            "dea_storage.xlsx": sha256_prefix(p_st),
            "pypsa_costs_2025.csv": sha256_prefix(p_py),
        },
        "eboiler": {
            "eta": float(s310["Total efficiency, net (%), annual average"]["B"]) / 100.0,
            "min_load": float(s310["Minimum load (% of full load)"]["B"]) / 100.0,
            "life": float(s310["Technical lifetime (years)"]["B"]),
            "inv_raw_19": float(s310["Nominal investment (M€ per MW)"]["B"]) * 1e6,
            "inv_25": eb_inv_25,
            "fom_raw_19": float(s310["Fixed O&M (€/MJ/s/year)"]["B"]),
            "vom_other_19": float(s310["- of which is other O&M costs (€/MWh)"]["B"]),
        },
        "gas_boiler": {
            "eta_ann": float(s311["Total efficiency, net (%), annual average"]["B"]) / 100.0,
            "min_load": float(s311["Minimum load (% of full load)"]["B"]) / 100.0,
            "life": float(s311["Technical lifetime (years)"]["B"]),
            "inv_raw_19": float(s311["Nominal investment (M€ per MW)"]["B"]) * 1e6,
            "inv_25": gb_inv_25,
            "fom_raw_19": float(s311["Fixed O&M (€/MJ/s/year)"]["B"]),
            "vom_other_19": float(s311["- of which is other O&M costs (€/MWh)"]["B"]),
        },
        "hthp_125": {
            "cop_ann": float(s302a["Total efficiency, net (%), annual average"]["B"]) / 100.0,
            "min_load": float(s302a["Minimum load (% of full load)"]["B"]) / 100.0,
            "life": float(s302a["Technical lifetime (years)"]["B"]),
            "inv_raw_19": float(s302a["Nominal investment (M€ per MW)"]["B"]) * 1e6,
            "ind_raw_19": float(s302a["Indirect investments cost (M€ per MW)"]["B"]) * 1e6,
            "inv_25_dir": hp125_dir_25,
            "fom_raw_19": float(s302a["Fixed O&M (€/MJ/s/year)"]["B"]),
            "vom_other_19": float(s302a["- of which is other O&M costs (€/MWh)"]["B"]),
        },
        "hthp_150": {
            "cop_ann": float(s302b["Total efficiency, net (%), annual average"]["B"]) / 100.0,
            "min_load": float(s302b["Minimum load (% of full load)"]["B"]) / 100.0,
            "life": float(s302b["Technical lifetime (years)"]["B"]),
            "inv_raw_19": float(s302b["Nominal investment (M€ per MW)"]["B"]) * 1e6,
            "ind_raw_19": float(s302b["Indirect investments cost (M€ per MW)"]["B"]) * 1e6,
            "inv_25_dir": hp150_dir_25,
            "fom_raw_19": float(s302b["Fixed O&M (€/MJ/s/year)"]["B"]),
            "vom_other_19": float(s302b["- of which is other O&M costs (€/MWh)"]["B"]),
        },
        "tes_dea141": {
            "inv_raw_20": float(s141["Specific investment [M€/GWhCapacity]"]["D"]) * 1000.0,
            "inv_25": tes141_25,
            "fom_raw_20": float(s141["Fixed O&M [€/MWh Capacity/year]"]["D"]),
            "life": float(s141["Technical lifetime [years]"]["D"]),
            "rte": float(s141["Round trip efficiency [%]"]["D"]) / 100.0,
            "loss_day_pct": float(s141["Energy losses during storage [%/day]"]["D"]),
        },
        "tes_143a_rock": {
            "inv_25": float(s143a["Specific investment [k€/MWh Capacity]"]["C"]) * 1000.0,
            "dt_k": float(s143a["Typical temperature difference in storage"]["C"]),
        },
        "tes_143b_salt": {
            "inv_raw_20": float(s143b["Specific investment [KEUR2020/MWhCapacity]"]["C"]) * 1000.0,
            "steam_c": float(s143b["Steam temperature [°C]"]["C"]),
        },
        "tes_p5": {"inv_25": 50_000.0, "fom_frac": 0.01, "life": 25.0, "life_cons": 15.0},
        "tes_ruths": {"inv_25": 100_000.0, "fom_frac": 0.01, "life": 25.0},
    }
    assert abs(cat["eboiler"]["eta"] - EBOILER_ETA) < 1e-9
    return cat


def solve_steam_lp(
    demand: np.ndarray,
    cop: np.ndarray | float,
    cap_e: float,
    tes_mwh: float,
    lin_price: np.ndarray,
    gas_price_fuel: float,
    gas_eff: float = GAS_EFF_LHV,
    rte: float = 0.95,
    retention: float = TES_RET,
    dem_terms: list[tuple[np.ndarray, float]] | None = None,
    no_dis_mask: np.ndarray | None = None,
    zero_e_mask: np.ndarray | None = None,
    turpe_classes: np.ndarray | None = None,
    turpe_b_mw: np.ndarray | None = None,
) -> dict:
    """Exact HiGHS LP for hybrid Gas + Electric (e-boiler or HTHP) + TES with strict re-billing."""
    T = len(demand)
    d_arr = np.asarray(demand, dtype=float)
    cop_arr = np.full(T, float(cop), dtype=float) if np.ndim(cop) == 0 else np.asarray(cop, dtype=float)
    eta_c = eta_d = float(np.sqrt(rte))
    max_q_e = cap_e * cop_arr
    ch_cap = float(max_q_e.max()) if tes_mwh > 0 else 0.0
    dis_cap = float(d_arr.max()) if tes_mwh > 0 else 0.0

    has_turpe = (turpe_classes is not None) and (turpe_b_mw is not None)
    d_terms = dem_terms or []
    n_dem = len(d_terms)
    n_tpow = 5 if has_turpe else 0

    # Variables: e(T), g(T), c(T), d(T), s(T), [turpe P_c(5)], [dem P_k(n_dem)]
    n_base = 5 * T
    n_var = n_base + n_tpow + n_dem
    off_e, off_g, off_c, off_d, off_s = 0, T, 2 * T, 3 * T, 4 * T
    off_tp = n_base
    off_dm = n_base + n_tpow
    t_idx = np.arange(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_e:off_g] = cap_e
    if zero_e_mask is not None:
        ub[off_e + np.where(zero_e_mask)[0]] = 0.0
    ub[off_g:off_c] = d_arr / gas_eff
    ub[off_c:off_d] = ch_cap
    ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
    if no_dis_mask is not None:
        ub[off_d + np.where(no_dis_mask)[0]] = 0.0
    ub[off_s:n_base] = tes_mwh
    if n_tpow + n_dem > 0:
        ub[n_base:] = cap_e + 1.0

    cvec = np.zeros(n_var)
    cvec[off_e:off_g] = lin_price
    cvec[off_g:off_c] = gas_price_fuel
    if has_turpe:
        cvec[off_tp:off_tp + 5] = frd.marginal_power_weights(turpe_b_mw)
    for k, (_, rate) in enumerate(d_terms):
        cvec[off_dm + k] = rate

    # Equalities:
    #   (1) cop*e + gas_eff*g - c + d = demand
    #   (2) s_t - retention*s_{t-1} - eta_c*c_t + d_t/eta_d = 0  (cyclic)
    rr, cc, vv = [], [], []
    rr.append(t_idx); cc.append(off_e + t_idx); vv.append(cop_arr)
    rr.append(t_idx); cc.append(off_g + t_idx); vv.append(np.full(T, gas_eff))
    rr.append(t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -1.0))
    rr.append(t_idx); cc.append(off_d + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(off_s + t_idx); vv.append(np.ones(T))
    rr.append(T + t_idx); cc.append(off_s + np.roll(t_idx, 1)); vv.append(np.full(T, -retention))
    rr.append(T + t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -eta_c))
    rr.append(T + t_idx); cc.append(off_d + t_idx); vv.append(np.full(T, 1.0 / eta_d))
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, n_var)).tocsc()
    b_eq = np.concatenate([d_arr, np.zeros(T)])

    # Inequalities
    ur, uc, uv, ub_list = [], [], [], []
    r0 = 0
    if has_turpe:
        # P_{c+1} >= P_c
        for j in range(4):
            ur.append(np.array([r0, r0])); uc.append(np.array([off_tp + j, off_tp + j + 1]))
            uv.append(np.array([1.0, -1.0])); ub_list.append(np.array([0.0])); r0 += 1
        # e_t <= P_{cls[t]}
        ur.append(r0 + t_idx); uc.append(off_e + t_idx); uv.append(np.ones(T))
        ur.append(r0 + t_idx); uc.append(off_tp + turpe_classes); uv.append(np.full(T, -1.0))
        ub_list.append(np.zeros(T)); r0 += T
    for k, (mask, _) in enumerate(d_terms):
        idxs = np.where(mask)[0]
        m = len(idxs)
        if m == 0:
            continue
        ur.append(r0 + np.arange(m)); uc.append(off_e + idxs); uv.append(np.ones(m))
        ur.append(r0 + np.arange(m)); uc.append(np.full(m, off_dm + k)); uv.append(np.full(m, -1.0))
        ub_list.append(np.zeros(m)); r0 += m

    if r0 > 0:
        A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(r0, n_var)).tocsc()
        b_ub = np.concatenate(ub_list)
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")
    else:
        res = linprog(cvec, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs")

    if not res.success:
        raise RuntimeError(f"HiGHS LP failed: {res.message}")

    x = res.x
    e, g, c, d, s = x[off_e:off_g], x[off_g:off_c], x[off_c:off_d], x[off_d:off_s], x[off_s:n_base]
    rebill = fsum(lin_price * e) + fsum(gas_price_fuel * g)
    if has_turpe:
        p_sub, _ = frd.turpe_net_fee(e, turpe_classes, turpe_b_mw, np.zeros(5))
        rebill += float(p_sub)
    for mask, rate in d_terms:
        if np.any(mask):
            rebill += float(e[mask].max()) * rate
    err = abs(rebill - float(res.fun))
    max_sim = float(np.max(np.minimum(c, d)))
    hb = float(np.max(np.abs(cop_arr * e + gas_eff * g - c + d - d_arr)))
    sb = float(np.max(np.abs(s - retention * np.roll(s, 1) - eta_c * c + d / eta_d)))
    assert err < 1.0, f"Re-bill mismatch: {rebill:.4f} vs LP {res.fun:.4f} (diff={err:.4f})"
    assert max_sim < 1e-5, f"Simultaneous charge/discharge: {max_sim}"
    assert hb < 1e-5 and sb < 1e-5, f"Balance residual hb={hb}, sb={sb}"
    return dict(
        cost=float(res.fun), rebill=rebill, err=err, max_sim=max_sim, hb=hb, sb=sb,
        e=e, g=g, c=c, d=d, s=s,
        elec_mwh=float(e.sum()),
        gas_th_mwh=float(g.sum() * gas_eff),
        elec_th_mwh=float((cop_arr * e).sum()),
        peak_mw=float(e.max()),
        tes_cyc=float(d.sum() / tes_mwh) if tes_mwh > 0 else 0.0,
    )


def solve_steam_milp_check(
    demand: np.ndarray,
    cop: float,
    cap_e: float,
    tes_mwh: float,
    lin_price: np.ndarray,
    gas_price_fuel: float,
    gas_eff: float = GAS_EFF_LHV,
    rte: float = 0.95,
    retention: float = TES_RET,
    time_limit: float = 30.0,
) -> dict:
    """Exact HiGHS MILP prohibiting simultaneous charge/discharge on all <= 0 price hours."""
    T = len(demand)
    d_arr = np.asarray(demand, dtype=float)
    eta_c = eta_d = float(np.sqrt(rte))
    ch_cap = cap_e * cop
    dis_cap = float(d_arr.max())
    neg_idx = np.where(lin_price <= 0.0)[0]
    nb = len(neg_idx)
    n_base = 5 * T
    n_var = n_base + nb
    off_e, off_g, off_c, off_d, off_s, off_b = 0, T, 2 * T, 3 * T, 4 * T, n_base
    t_idx = np.arange(T)

    lb = np.zeros(n_var)
    ub = np.full(n_var, np.inf)
    ub[off_e:off_g] = cap_e
    ub[off_g:off_c] = d_arr / gas_eff
    ub[off_c:off_d] = ch_cap
    ub[off_d:off_s] = np.minimum(dis_cap, d_arr)
    ub[off_s:n_base] = tes_mwh
    if nb > 0:
        ub[off_b:] = 1.0

    cvec = np.zeros(n_var)
    cvec[off_e:off_g] = lin_price
    cvec[off_g:off_c] = gas_price_fuel
    integ = np.zeros(n_var, dtype=int)
    if nb > 0:
        integ[off_b:] = 1

    rr = [t_idx, t_idx, t_idx, t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx]
    cc = [off_e + t_idx, off_g + t_idx, off_c + t_idx, off_d + t_idx,
          off_s + t_idx, off_s + np.roll(t_idx, 1), off_c + t_idx, off_d + t_idx]
    vv = [np.full(T, cop), np.full(T, gas_eff), np.full(T, -1.0), np.ones(T),
          np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)]
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))), shape=(2 * T, n_var)).tocsc()
    b_eq = np.concatenate([d_arr, np.zeros(T)])

    cons = [LinearConstraint(A_eq, b_eq, b_eq)]
    if nb > 0:
        er, ec, ev, eb = [], [], [], []
        r0 = 0
        for j, t in enumerate(neg_idx):
            er.extend([r0, r0]); ec.extend([off_c + t, off_b + j]); ev.extend([1.0, -ch_cap]); eb.append(0.0); r0 += 1
            d_hi = min(dis_cap, float(d_arr[t]))
            er.extend([r0, r0]); ec.extend([off_d + t, off_b + j]); ev.extend([1.0, d_hi]); eb.append(d_hi); r0 += 1
        A_ub = coo_matrix((ev, (er, ec)), shape=(r0, n_var)).tocsc()
        cons.append(LinearConstraint(A_ub, -np.inf, np.array(eb)))

    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=cons,
               options={"mip_rel_gap": 1e-4, "time_limit": time_limit})
    if res.x is None:
        raise RuntimeError(f"MILP failed: {res.message}")
    c_arr, d_arr_s = res.x[off_c:off_d], res.x[off_d:off_s]
    e_arr = res.x[off_e:off_g]
    neg_dis = float(d_arr_s[neg_idx].sum()) if nb > 0 else 0.0
    max_sim = float(np.max(np.minimum(c_arr, d_arr_s)))
    assert max_sim < 1e-5, f"MILP sim={max_sim}"
    return dict(cost=float(res.fun), max_sim=max_sim, neg_dis=neg_dis, n_bin=nb,
                gap=float(getattr(res, "mip_gap", 0.0) or 0.0), elec=float(e_arr.sum()))


def score_co2_t(res: dict, mef_arr: np.ndarray, gas_ef_th: float = GAS_EF_TH) -> float:
    return (fsum(mef_arr * res["e"]) + gas_ef_th * res["gas_th_mwh"]) / 1000.0


def arch_annual_fixed(
    arch: dict,
    cat: dict,
    cop_mean: float,
    tes_mode: str = "p5_25",
    demand_max_th: float = 1.0,
) -> tuple[float, float, float, float]:
    """Return (inc_capex_eur, ann_capex_eur, fom_eur, vom_other_rate_th)."""
    kind = arch["kind"]
    cap_e = arch["cap_e"]
    tes = arch["tes"]
    if kind == "gas":
        return 0.0, 0.0, 0.0, cat["gas_boiler"]["vom_other_19"]
    if kind == "eb":
        cap_th = cap_e * EBOILER_ETA
        eq_cap = cap_th * cat["eboiler"]["inv_25"]
        eq_ann = eq_cap * crf(WACC, cat["eboiler"]["life"])
        eq_fom = cap_th * cat["eboiler"]["fom_raw_19"]
        eq_vom = cat["eboiler"]["vom_other_19"]
    elif kind in ("hp90a", "hp90a50", "hp120a", "hp120w", "hp150w"):
        # Match nl_it_dispatch.py convention: size HTHP thermal rating at cap_e * mean(COP)
        cap_th = cap_e * cop_mean
        hp_c = cat["hthp_150"] if kind == "hp150w" else cat["hthp_125"]
        eq_cap = cap_th * hp_c["inv_25_dir"]
        eq_ann = eq_cap * crf(WACC, hp_c["life"])
        eq_fom = cap_th * hp_c["fom_raw_19"]
        eq_vom = hp_c["vom_other_19"]
    else:
        raise ValueError(kind)

    if tes <= 0.0:
        return eq_cap, eq_ann, eq_fom, eq_vom

    if tes_mode == "p5_25":
        t_cap = tes * cat["tes_p5"]["inv_25"]
        t_ann = t_cap * crf(WACC, cat["tes_p5"]["life"])
        t_fom = t_cap * cat["tes_p5"]["fom_frac"]
    elif tes_mode == "p5_15":
        t_cap = tes * cat["tes_p5"]["inv_25"]
        t_ann = t_cap * crf(WACC, cat["tes_p5"]["life_cons"])
        t_fom = t_cap * cat["tes_p5"]["fom_frac"]
    elif tes_mode == "dea141":
        t_cap = tes * cat["tes_dea141"]["inv_25"]
        t_ann = t_cap * crf(WACC, cat["tes_dea141"]["life"])
        t_fom = tes * cat["tes_dea141"]["fom_raw_20"]
    elif tes_mode == "ruths":
        t_cap = tes * cat["tes_ruths"]["inv_25"]
        t_ann = t_cap * crf(WACC, cat["tes_ruths"]["life"])
        t_fom = t_cap * cat["tes_ruths"]["fom_frac"]
    else:
        raise ValueError(tes_mode)
    return eq_cap + t_cap, eq_ann + t_ann, eq_fom + t_fom, eq_vom


def build_eur_grids(args) -> dict[str, dict]:
    """Load 5 verified 2025 EUR industrial grids (FR, DE-LU, ES, NL, IT-North)."""
    # 1. FR
    fr_d = frd.load_year(args.fr, 2025)
    fr_mefs, *_ = frd.build_mefs(fr_d)
    fr_tmap, _ = frd.load_era5_city(args.fr, "lyon")
    fr_temp = np.array([fr_tmap[int(h)] for h in fr_d["uh"]], dtype=float)
    fr_cls = np.array([frd.turpe_class(dt, "trad") for dt in fr_d["dt_loc"]])
    fr_nl = np.where(np.isfinite(fr_d["nl"]), fr_d["nl"], np.nanmedian(fr_d["nl"]))
    fr_sc = np.zeros(8760, dtype=bool); fr_sc[np.argsort(fr_nl)[-200:]] = True
    fr_base_e = np.full(8760, 0.4)
    fr_rev, _ = frd.turpe_net_fee(fr_base_e, fr_cls, frd.T7_LU_B, frd.T7_LU_C)
    fr_t200_rate = fr_rev / 0.4
    fr_g_th = frd.GAS_PRICE_TH
    fr_tariffs = {
        "spot": dict(lp=fr_d["price"], nd=fr_d["price"] <= 0.0),
        "host": dict(lp=fr_d["price"] + frd.T7_LU_C[fr_cls] + frd.ACCISE_EI,
                     turpe_classes=fr_cls, turpe_b_mw=frd.T7_LU_B,
                     nd=(fr_d["price"] + frd.T7_LU_C[fr_cls] + frd.ACCISE_EI) <= 0.0),
        "top200": dict(lp=fr_d["price"] + frd.ACCISE_EI,
                       dem_terms=[(fr_sc, fr_t200_rate)],
                       nd=((fr_d["price"] + frd.ACCISE_EI) <= 0.0) & (~fr_sc)),
    }
    assert not np.any((fr_d["price"] <= 0.0) & fr_sc)

    # 2. DE-LU
    de = pr.load_de_2025(args.de)
    de_sp = de["price"]
    de_nl = de["net_load"] if "net_load" in de else None
    if de_nl is None:
        sm = __import__("json").load(open(os.path.join(args.de, "smard_delu_2024_2025.json")))
        _, _, a25 = ded.load_smard_berlin(sm, 2025)
        de_nl = a25["load_resid"]
    de_sc = np.zeros(8760, dtype=bool); de_sc[np.argsort(np.nan_to_num(de_nl))[-200:]] = True
    de_the = np.mean(ded.THE_2025_MONTHLY_HS)
    de_g_behg = (de_the + ded.GAS_BEHG_HS + ded.GAS_ENERGIESTEUER_MFG_HS + ded.GAS_GRID_IND_HS) * ded.GAS_HS_OVER_HI / ded.BOILER_ETA_LHV
    de_g_ets = (de_the + ded.GAS_ETS_HS + ded.GAS_ENERGIESTEUER_MFG_HS + ded.GAS_GRID_IND_HS) * ded.GAS_HS_OVER_HI / ded.BOILER_ETA_LHV
    all_h = np.ones(8760, dtype=bool)
    de_tariffs = {
        "spot": dict(lp=de_sp, nd=de_sp <= 0.0),
        "host": dict(lp=de_sp + ded.IND_LEVIES_2025, nd=(de_sp + ded.IND_LEVIES_2025) <= 0.0),
        "std100": dict(lp=de_sp + ded.IND_LEVIES_2025, dem_terms=[(all_h, 100_000.0)],
                       nd=(de_sp + ded.IND_LEVIES_2025) <= 0.0),
        "top200": dict(lp=de_sp + ded.IND_LEVIES_2025, dem_terms=[(de_sc, 100_000.0)],
                       nd=((de_sp + ded.IND_LEVIES_2025) <= 0.0) & (~de_sc)),
    }

    # 3. ES
    es_d = esd.load_year(args.es, 2025)
    es_mefs, *_ = esd.build_mefs(es_d)
    es_tmap, _ = esd.load_era5_city(args.es, "madrid", 2025)
    es_temp = np.array([es_tmap[int(h)] for h in es_d["uh"]], dtype=float)
    es_sp = es_d["price"]
    es_per = np.array([esd.period_61td(dt) for dt in es_d["dt_loc"]])
    es_ene = (esd.PEAJES_61TD_ENE[es_per] + esd.CARGOS_SEG4_ENE[es_per]) * esd.IEE_MULT
    es_pow = (esd.PEAJES_61TD_POW + esd.CARGOS_SEG4_POW) * esd.IEE_MULT * 1000.0  # EUR/MW-yr per period
    es_nl = np.where(np.isfinite(es_d["nl"]), es_d["nl"], np.nanmedian(es_d["nl"]))
    es_sc = np.zeros(8760, dtype=bool); es_sc[np.argsort(es_nl)[-200:]] = True
    # Flat 0.4 MW_e revenue reference for ES 6.1TD seg4 (P1..P6 power + energy)
    es_rev_pow = float(es_pow.sum()) * 0.4
    es_rev_ene = float((es_ene * 0.4).sum())
    es_t200_rate = (es_rev_pow + es_rev_ene) / 0.4
    # Exact 6-period non-decreasing P1>=P2>=...>=P6 via incremental dem_terms on cumulative masks? No: use nested max!
    # ES marginal period weights: if P1>=P2>=...>=P6, add each rate on cum mask P1..Pk; if NOT monotone, exact is per-period.
    # Let's enforce exact ES 6-period nested (P1 >= P2 >= ... >= P6) via dedicated helper mask:
    es_dem_6 = [(es_per <= k, float(es_pow[k])) for k in range(6)]
    es_g_th = esd.GAS_PRICE_2025 / esd.GAS_EFF
    es_tariffs = {
        "spot": dict(lp=es_sp, nd=es_sp <= 0.0),
        "host": dict(lp=es_sp + es_ene, dem_terms=es_dem_6, nd=(es_sp + es_ene) <= 0.0),
        "top200": dict(lp=es_sp, dem_terms=[(es_sc, es_t200_rate)], nd=(es_sp <= 0.0) & (~es_sc)),
    }

    # 4. NL
    nl_bins = [("<= 0", lambda x: x <= 0), ("(0, 50]", lambda x: (x > 0) & (x <= 50)),
               ("(50, 100]", lambda x: (x > 50) & (x <= 100)), ("(100, 150]", lambda x: (x > 100) & (x <= 150)),
               ("> 150", lambda x: x > 150)]
    nl_d = nlit.load_country(args.nlit, "NL", "ec_nl_price_2025.json", "ec_nl_power_2025.json",
                             "ec_nl_cbpf_2025.json", "ec_nl_price_2024.json", nlit.AMS, nlit.EF_NL)
    nl_mefs, *_ = nlit.build_mefs(nl_d, nl_bins)
    nl_temp, _ = nlit.load_era5_utc(args.nlit, "nl_rotterdam", [d.timestamp() for d in nl_d["dt_utc"]])
    nl_sp = nl_d["price"]
    nl_mo = np.array([d.month for d in nl_d["dt_loc"]])
    nl_nl = np.where(np.isfinite(nl_d["nl"]), nl_d["nl"], np.nanmedian(nl_d["nl"]))
    nl_order = np.argsort(nl_nl)
    nl_sc = np.zeros(8760, dtype=bool); nl_sc[nl_order[-200:]] = True
    nl_atr_curt = np.zeros(8760, dtype=bool); nl_atr_curt[nl_order[-1314:]] = True
    nl_rev_ms = nlit.NL_MS_KW_CONT_MW_YR + 12.0 * nlit.NL_MS_KW_MAX_MW_MO + 8760.0 * nlit.NL_MS_VAR_MWH
    nl_g_ne = nlit.NL_GAS_NONETS / nlit.GAS_EFF_HHV
    nl_g_ets = nlit.NL_GAS_ETS / nlit.GAS_EFF_HHV
    nl_tariffs = {
        "spot": dict(lp=nl_sp, nd=nl_sp <= 0.0),
        "host": dict(lp=nl_sp + nlit.NL_MS_VAR_MWH + nlit.NL_EB_ELEC_S5,
                     dem_terms=[(all_h, nlit.NL_MS_KW_CONT_MW_YR * nlit.NL_ATR85_DISC)]
                     + [(nl_mo == m, nlit.NL_MS_KW_MAX_MW_MO * nlit.NL_ATR85_DISC) for m in range(1, 13)],
                     zero_e_mask=nl_atr_curt,
                     nd=(nl_sp + nlit.NL_MS_VAR_MWH + nlit.NL_EB_ELEC_S5) <= 0.0),
        "top200": dict(lp=nl_sp + nlit.NL_EB_ELEC_S5, dem_terms=[(nl_sc, nl_rev_ms)],
                       nd=((nl_sp + nlit.NL_EB_ELEC_S5) <= 0.0) & (~nl_sc)),
    }

    # 5. IT-North
    it_bins = [("<= 0", lambda x: x <= 0), ("(0, 60]", lambda x: (x > 0) & (x <= 60)),
               ("(60, 120]", lambda x: (x > 60) & (x <= 120)), ("(120, 180]", lambda x: (x > 120) & (x <= 180)),
               ("> 180", lambda x: x > 180)]
    it_d = nlit.load_country(args.nlit, "IT-North", "ec_itn_price_2025.json", "ec_it_power_2025.json",
                             "ec_it_cbpf_2025.json", "ec_itn_price_2024.json", nlit.ROM, nlit.EF_IT)
    it_mefs, *_ = nlit.build_mefs(it_d, it_bins)
    it_temp, _ = nlit.load_era5_utc(args.nlit, "it_milan", [d.timestamp() for d in it_d["dt_utc"]])
    it_sp = it_d["price"]
    it_nl = np.where(np.isfinite(it_d["nl"]), it_d["nl"], np.nanmedian(it_d["nl"]))
    it_sc = np.zeros(8760, dtype=bool); it_sc[np.argsort(it_nl)[-200:]] = True
    it_ene_host = nlit.IT_ASOS_ENE + nlit.IT_ARIM_ENE + nlit.IT_TRAS_ENE_IND + nlit.IT_ACCISE_HOST  # 56.514
    it_rev_host = nlit.IT_TOT_POW_MW_YR + 8760.0 * it_ene_host
    it_g_ne = nlit.IT_GAS_NONETS / nlit.GAS_EFF_HHV
    it_g_ets = nlit.IT_GAS_ETS / nlit.GAS_EFF_HHV
    it_tariffs = {
        "spot": dict(lp=it_sp, nd=it_sp <= 0.0),
        "host": dict(lp=it_sp + it_ene_host, dem_terms=[(all_h, nlit.IT_TOT_POW_MW_YR)],
                     nd=(it_sp + it_ene_host) <= 0.0),
        "top200": dict(lp=it_sp + nlit.IT_ACCISE_HOST, dem_terms=[(it_sc, it_rev_host)],
                       nd=((it_sp + nlit.IT_ACCISE_HOST) <= 0.0) & (~it_sc)),
    }

    return {
        "FR": dict(price=fr_d["price"], temp=fr_temp, avg_ci=fr_mefs["AvgCI"], mef_phys=fr_mefs["CurtNL"],
                   mef_foss=fr_mefs.get("Foss"), mef_lbl="CurtNL", gas_th=fr_g_th, gas_alt_lbl="—", gas_alt=None,
                   tariffs=fr_tariffs, host_lbl="TURPE7_LU_EI", nl_sc=fr_sc, city="Lyon"),
        "DE-LU": dict(price=de_sp, temp=de["temp"], avg_ci=de["mef_avg"], mef_phys=de["mef_primary"],
                      mef_foss=de.get("mef_foss"), mef_lbl="CurtPB", gas_th=de_g_behg, gas_alt_lbl="ETS", gas_alt=de_g_ets,
                      tariffs=de_tariffs, host_lbl="E+Lev(13.03)", nl_sc=de_sc, city="Ruhr"),
        "ES": dict(price=es_sp, temp=es_temp, avg_ci=es_mefs["AvgCI"], mef_phys=es_mefs["CurtFoss"],
                   mef_foss=es_mefs.get("Foss"), mef_lbl="CurtF", gas_th=es_g_th, gas_alt_lbl="—", gas_alt=None,
                   tariffs=es_tariffs, host_lbl="6.1TD_seg4", nl_sc=es_sc, city="Madrid"),
        "NL": dict(price=nl_sp, temp=nl_temp, avg_ci=nl_mefs["AvgCI"], mef_phys=nl_mefs["CurtNL"],
                   mef_foss=nl_mefs.get("Foss"), mef_lbl="CurtNL", gas_th=nl_g_ne, gas_alt_lbl="ETS+hef", gas_alt=nl_g_ets,
                   tariffs=nl_tariffs, host_lbl="ATR85_S5", nl_sc=nl_sc, city="Rotterdam"),
        "IT-N": dict(price=it_sp, temp=it_temp, avg_ci=it_mefs["AvgCI"], mef_phys=it_mefs["CurtNL"],
                     mef_foss=it_mefs.get("Foss"), mef_lbl="CurtNL", gas_th=it_g_ne, gas_alt_lbl="ETS", gas_alt=it_g_ets,
                     tariffs=it_tariffs, host_lbl="MTA3_host", nl_sc=it_sc, city="Milan"),
    }


def run_global_thresholds(eur_grids: dict, args) -> None:
    """Section 2: native-currency P_e <= 0.99 * P_g_th & physical CI <= CI_be across 10 grids."""
    print("\n" + "=" * 114)
    print("[2] ELECTRICITY-TO-GAS THRESHOLD (P_e <= 0.99*P_g_th, P_e/P_g_LHV <= 1.100) & GRID CO2 BREAK-EVEN (CI <= 221.8 kg/MWh_el)")
    print("=" * 114)
    print(f"  {'Grid':<9} {'Cur':<4} {'P_g_th':>10} {'P_e_thr':>10} {'P_e_mean':>10} | {'<=0 h':>6} {'<=thr h':>8} {'<=thr%':>7} | "
          f"{'host<=thr':>9} | {'AvgCI':>6} {'CI<=222%':>8} {'mef<=222%':>9} {'fos<=222%':>9}")

    for nm, g in eur_grids.items():
        p = g["price"]
        g_th = g["gas_th"]
        thr = EBOILER_ETA * g_th
        hp = g["tariffs"]["host"]["lp"]
        ci_be = EBOILER_ETA * GAS_EF_TH
        fos_str = f"{100*(g['mef_foss']<=ci_be).mean():8.1f}%" if g["mef_foss"] is not None else "      n/a"
        print(f"  {nm:<9} {'EUR':<4} {g_th:10.2f} {thr:10.2f} {p.mean():10.2f} | "
              f"{int((p<=0).sum()):6d} {int((p<=thr).sum()):8d} {100*(p<=thr).mean():6.2f}% | "
              f"{int((hp<=thr).sum()):9d} | {g['avg_ci'].mean():6.1f} {100*(g['avg_ci']<=ci_be).mean():7.1f}% "
              f"{100*(g['mef_phys']<=ci_be).mean():8.1f}% {fos_str}")

    # Non-EUR native-currency physical/price-ratio checks (ZERO FX pooling!)
    dk = pldk.load_dk1_2025(args.pldk)
    dk_mefs, *_ = pldk.build_dk1_mefs(dk)
    dk_p = dk["price_dkk"]
    dk_g_th = pldk.DK_GAS_PRICE_NONETS / pldk.GAS_EFF_HHV
    dk_thr = EBOILER_ETA * dk_g_th
    dk_ci_be = EBOILER_ETA * pldk.GAS_EF_TH
    dk_m = dk_mefs["CurtNL"]
    dk_avg = dk_mefs["TerrAvg"]
    print(f"  {'DK1':<9} {'DKK':<4} {dk_g_th:10.2f} {dk_thr:10.2f} {dk_p.mean():10.2f} | "
          f"{int((dk_p<=0).sum()):6d} {int((dk_p<=dk_thr).sum()):8d} {100*(dk_p<=dk_thr).mean():6.2f}% | "
          f"{'n/a':>9} | {float(np.mean(dk_avg)):6.1f} {100*(np.asarray(dk_avg)<=dk_ci_be).mean():7.1f}% "
          f"{100*(np.asarray(dk_m)<=dk_ci_be).mean():8.1f}%")

    pl = pldk.load_pl_2025(args.pldk)
    pl_mefs, *_ = pldk.build_pl_mefs(pl)
    pl_p = pl["price_h"]
    pl_g_th = pldk.PL_GAS_PRICE_NONETS / pldk.GAS_EFF_HHV
    pl_thr = EBOILER_ETA * pl_g_th
    print(f"  {'PL':<9} {'PLN':<4} {pl_g_th:10.2f} {pl_thr:10.2f} {pl_p.mean():10.2f} | "
          f"{int((pl_p<=0).sum()):6d} {int((pl_p<=pl_thr).sum()):8d} {100*(pl_p<=pl_thr).mean():6.2f}% | "
          f"{'n/a':>9} | {float(np.mean(pl_mefs['AvgCI'])):6.1f} {100*(np.asarray(pl_mefs['AvgCI'])<=dk_ci_be).mean():7.1f}% "
          f"{100*(np.asarray(pl_mefs['CurtNL'])<=dk_ci_be).mean():8.1f}%")

    au_z = np.load(os.path.join(args.au, "nem_cache.npz"))
    au_cats = [str(x) for x in au_z["cats"]]
    au_regs = [str(x) for x in au_z["regs"]]
    au_g_th = aud.GAS_PRICE_HHV / aud.GAS_EFF_HHV
    au_thr = EBOILER_ETA * au_g_th
    au_ci_be = EBOILER_ETA * aud.GAS_EF_TH
    for reg in ("SA1", "VIC1"):
        ri = au_regs.index(reg)
        rrp = au_z["y25_rrp"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        dem = au_z["y25_dem"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        ni = au_z["y25_net_int"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        curt = (np.maximum(0.0, au_z["y25_ss_sol_u"][ri] - au_z["y25_ss_sol_c"][ri])
                + np.maximum(0.0, au_z["y25_ss_wnd_u"][ri] - au_z["y25_ss_wnd_c"][ri])).astype(float).reshape(-1, 12).mean(axis=1)
        mefs, *_ = aud.build_region_mefs(reg, rrp, dem, ni, curt, au_z["y25_fuel_h"][ri].astype(float), au_cats)
        print(f"  {reg:<9} {'AUD':<4} {au_g_th:10.2f} {au_thr:10.2f} {rrp.mean():10.2f} | "
              f"{int((rrp<=0).sum()):6d} {int((rrp<=au_thr).sum()):8d} {100*(rrp<=au_thr).mean():6.2f}% | "
              f"{'n/a':>9} | {mefs['AvgCI'].mean():6.1f} {100*(mefs['AvgCI']<=au_ci_be).mean():7.1f}% "
              f"{100*(mefs['Curt100']<=au_ci_be).mean():8.1f}%")

    # JP Kyushu (CY2025 vs FY2025 if cached; use FY2025 matching JAPAN_JEPX.md)
    try:
        jepx, _ = jpd.load_jepx_all(args.jp)
        ky_tso, _ = jpd.load_direct_tso(os.path.join(args.jp, "raw", "kyushu"), interval_end=True, flip_interc=True)
        _, ky_h = jpd.build_window(ky_tso, jepx, "Kyushu", datetime(2025, 4, 1))
        ky_m = jpd.fit_empirical_mefs(ky_h)
        ky_p = ky_h["price"]
        ky_g_th = jpd.GAS_MWH_TH_BASE
        ky_thr = EBOILER_ETA * ky_g_th
        ky_ci_be = EBOILER_ETA * jpd.GAS_EF_MWH_TH_MOEJ
        ky_avg = float(ky_h["co2_kg_h"].sum() / ky_h["pos_gen"].sum())
        print(f"  {'Kyushu*':<9} {'JPY':<4} {ky_g_th:10.0f} {ky_thr:10.0f} {ky_p.mean():10.0f} | "
              f"{int((ky_p<=10.01).sum()):6d} {int((ky_p<=ky_thr).sum()):8d} {100*(ky_p<=ky_thr).mean():6.2f}% | "
              f"{'n/a':>9} | {ky_avg:6.1f} {100.0 if ky_avg<=ky_ci_be else 0.0:7.1f}% "
              f"{100*(ky_m['curt100']<=ky_ci_be).mean():8.1f}% {'      n/a'}")
    except Exception as ex:
        print(f"  [note] JP Kyushu skipped: {ex}")
    print("  *Kyushu uses FY2025 (Apr 2025-Mar 2026) JEPX floor <=0.01 JPY/kWh (=10 JPY/MWh), MOEJ gas 218.6 kg/MWh_th (CI_be=216.4), Curt100.")


def get_cop_array(kind: str, temp: np.ndarray) -> np.ndarray:
    if kind == "gas":
        return np.ones(len(temp))
    if kind == "eb":
        return np.full(len(temp), EBOILER_ETA)
    if kind == "hp90a":
        return frd.lorenz_cop(temp, t_sink_c=90.0, eta_l=0.42)
    if kind == "hp90a50":
        return frd.lorenz_cop(temp, t_sink_c=90.0, eta_l=0.50)
    if kind == "hp120a":
        return frd.lorenz_cop(temp, t_sink_c=120.0, eta_l=0.42)
    if kind == "hp120w":
        return np.full(len(temp), 2.55)
    if kind == "hp150w":
        return np.full(len(temp), 2.95)
    raise ValueError(kind)


ARCHS = [
    dict(label="Gas base",         kind="gas",    cap_e=0.0, tes=0.0,  rte=0.95),
    dict(label="E-b 1.0/0",        kind="eb",     cap_e=1.0, tes=0.0,  rte=0.95),
    dict(label="E-b 1.5/8 (95%)",  kind="eb",     cap_e=1.5, tes=8.0,  rte=0.95),
    dict(label="E-b 1.5/8 (98%)",  kind="eb",     cap_e=1.5, tes=8.0,  rte=0.98),
    dict(label="E-b 2.0/8 (95%)",  kind="eb",     cap_e=2.0, tes=8.0,  rte=0.95),
    dict(label="E-b 2.0/24 (95%)", kind="eb",     cap_e=2.0, tes=24.0, rte=0.95),
    dict(label="E-b 4.0/24 (95%)", kind="eb",     cap_e=4.0, tes=24.0, rte=0.95),
    dict(label="HP90a 0.8/8",      kind="hp90a",  cap_e=0.8, tes=8.0,  rte=0.95),
    dict(label="HP120a 0.8/8",     kind="hp120a", cap_e=0.8, tes=8.0,  rte=0.95),
    dict(label="HP120w 0.8/8",     kind="hp120w", cap_e=0.8, tes=8.0,  rte=0.95),
]


def run_single_arch(demand, g, tariff_key, arch, cat, tes_mode="p5_25",
                    gas_th_override=None, e_adder=None):
    tf = g["tariffs"][tariff_key]
    gas_th = g["gas_th"] if gas_th_override is None else gas_th_override
    gas_fuel = gas_th * GAS_EFF_LHV
    cop_arr = get_cop_array(arch["kind"], g["temp"])
    lp = tf["lp"] if e_adder is None else (tf["lp"] + e_adder)
    # Recompute negative-price discharge guard whenever price array is shifted
    sc_mask = tf["dem_terms"][0][0] if (tariff_key == "top200" and "dem_terms" in tf) else None
    nd = (lp <= 0.0) & (~sc_mask if sc_mask is not None else np.ones(len(lp), dtype=bool))
    res = solve_steam_lp(
        demand=demand, cop=cop_arr, cap_e=arch["cap_e"], tes_mwh=arch["tes"],
        lin_price=lp, gas_price_fuel=gas_fuel, gas_eff=GAS_EFF_LHV, rte=arch["rte"],
        dem_terms=tf.get("dem_terms"), no_dis_mask=nd, zero_e_mask=tf.get("zero_e_mask"),
        turpe_classes=tf.get("turpe_classes"), turpe_b_mw=tf.get("turpe_b_mw"),
    )
    inc_cap, ann_cap, fom, vom_th = arch_annual_fixed(arch, cat, float(cop_arr.mean()), tes_mode=tes_mode)
    # Evaluate true ex-shadow OPEX using baseline tariff & gas_th (keeps carbon shadow separate!)
    op_bill_base = res["cost"]
    if (e_adder is not None) or (gas_th_override is not None):
        lp_base = tf["lp"]
        g_base_fuel = g["gas_th"] * GAS_EFF_LHV
        op_bill_base = fsum(lp_base * res["e"]) + fsum(g_base_fuel * res["g"])
        if "turpe_classes" in tf:
            p_sub, _ = frd.turpe_net_fee(res["e"], tf["turpe_classes"], tf["turpe_b_mw"], np.zeros(5))
            op_bill_base += float(p_sub)
        for mask, rate in tf.get("dem_terms", []):
            if np.any(mask):
                op_bill_base += float(res["e"][mask].max()) * rate
    # Gas backup VOM (only on gas MWh_th served) + electric asset VOM (on electric MWh_th served)
    vom_tot = (res["gas_th_mwh"] * cat["gas_boiler"]["vom_other_19"]
               + res["elec_th_mwh"] * (0.0 if arch["kind"] == "gas" else vom_th))
    tot_ann = op_bill_base + ann_cap + fom + vom_tot
    lcoh = tot_ann / float(demand.sum())
    co2_avg = score_co2_t(res, g["avg_ci"])
    co2_phys = score_co2_t(res, g["mef_phys"])
    return dict(
        res=res, inc_cap=inc_cap, ann_cap=ann_cap, fom=fom, vom=vom_tot,
        op_bill=op_bill_base, tot_ann=tot_ann, lcoh=lcoh,
        gsh=100.0 * res["gas_th_mwh"] / float(demand.sum()),
        co2_avg=co2_avg, co2_phys=co2_phys, cop_mean=float(cop_arr.mean()),
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--nlit", default="/tmp/rgw_heat/nl_it")
    ap.add_argument("--pldk", default="/tmp/rgw_heat/pl_dk")
    ap.add_argument("--au", default="workspace/agy/industrial-heat/au")
    ap.add_argument("--jp", default="/tmp/rgw_heat/jp")
    ap.add_argument("--real-load", default="/tmp/rgw_heat/real_load")
    args = ap.parse_args()

    print("=" * 114)
    print("HIGH-TEMPERATURE INDUSTRIAL STEAM (100-180 C): ELECTRIC BOILER + TES vs HTHP + TES AUDIT (2025, EUR)")
    print("=" * 114)

    cat = load_dea_catalog(args.real_load)
    print("\n[1] DEA Technology Data Catalogue & PyPSA 2025 EUR mirror (WACC = 7.0%; zero FX pooling)")
    print("  SHA-256 prefixes:", cat["shas"])
    eb, gb, h125, h150, t141 = cat["eboiler"], cat["gas_boiler"], cat["hthp_125"], cat["hthp_150"], cat["tes_dea141"]
    print(f"  310.1 E-boiler steam (10 kV, 15 MW, 25 yr): eta={eb['eta']:.2f}, min={eb['min_load']:.0%}, "
          f"inv_19=EUR {eb['inv_raw_19']:,.0f}/MW_th | pypsa_25=EUR {eb['inv_25']:,.0f}/MW_th | FOM={eb['fom_raw_19']:.0f} EUR/MW/yr (2019) | VOM_oth={eb['vom_other_19']:.2f}")
    print(f"  311.1c Gas boiler steam (20 MW, 25 yr): eta_ann={gb['eta_ann']:.2f} (P5 base=0.90), min={gb['min_load']:.0%}, "
          f"inv_19=EUR {gb['inv_raw_19']:,.0f}/MW_th | pypsa_25=EUR {gb['inv_25']:,.0f}/MW_th | FOM={gb['fom_raw_19']:.0f} | VOM_oth={gb['vom_other_19']:.2f}")
    print(f"  302.a HTHP <=125C (40C WH, 1.5 MW, 20 yr): COP_ann={h125['cop_ann']:.2f}, min={h125['min_load']:.0%}, "
          f"dir_25=EUR {h125['inv_25_dir']:,.0f}/MW_th (+20% ind={h125['ind_raw_19']*1.199:,.0f}) | FOM={h125['fom_raw_19']:.0f} | VOM_oth={h125['vom_other_19']:.2f}")
    print(f"  302.b HTHP <=150C (80C WH, 1.5 MW, 20 yr): COP_ann={h150['cop_ann']:.2f}, "
          f"dir_25=EUR {h150['inv_25_dir']:,.0f}/MW_th | FOM={h150['fom_raw_19']:.0f} | VOM_oth={h150['vom_other_19']:.2f}")
    print(f"  TES tiers: P5 pressurized mid = EUR {cat['tes_p5']['inv_25']:,.0f}/MWh_th (25 yr, 1% FOM; 15 yr sens) | "
          f"DEA 141 (<100C tank low) = EUR {t141['inv_25']:,.1f}/MWh_th (40 yr, FOM {t141['fom_raw_20']:.2f}, RTE {t141['rte']:.0%}) | "
          f"Ruths high = EUR {cat['tes_ruths']['inv_25']:,.0f}/MWh_th")
    print(f"  Context: DEA 143a rock-bed (2025, 225 K, 300 MWh) = EUR {cat['tes_143a_rock']['inv_25']:,.0f}/MWh_th | "
          f"143b molten salt (2020 EUR, 250C, 200 MWh) = EUR {cat['tes_143b_salt']['inv_raw_20']:,.0f}/MWh_th")

    eur_grids = build_eur_grids(args)
    run_global_thresholds(eur_grids, args)

    flat = np.ones(8760)
    max_reb_err = 0.0
    max_sim_all = 0.0

    # [3] Full 4-architecture table under (A) wholesale spot and (B) 2025 host vs top200_nl
    for t_key, title in [
        ("spot", "[3A] EQUAL-HEAT-SERVICE (1.0 MW_th flat, 8,760 h) — WHOLESALE SPOT (EUR/MWh_th, P5 TES EUR 50/kWh_th, 25 yr)"),
        ("host", "[3B] EQUAL-HEAT-SERVICE (1.0 MW_th flat, 8,760 h) — 2025 INDUSTRIAL HOST TARIFF (FR T7_LU_EI, DE E+Lev, ES 6.1TD, NL ATR85, IT MTA3)"),
        ("top200", "[3C] EQUAL-HEAT-SERVICE (1.0 MW_th flat, 8,760 h) — REFORMED TOP-200 NET-LOAD DEMAND TARIFF (all 5 EUR grids)"),
    ]:
        print("\n" + "=" * 114)
        print(title)
        print("=" * 114)
        for nm, g in eur_grids.items():
            base = run_single_arch(flat, g, t_key, ARCHS[0], cat)
            b_co2_a, b_co2_p = base["co2_avg"], base["co2_phys"]
            print(f"\n  --- {nm} ({g['city']}, host={g['host_lbl']}, Gas={g['gas_th']:.2f} EUR/MWh_th, "
                  f"HP90a COP={frd.lorenz_cop(g['temp'], 90.0, 0.42).mean():.2f}, HP120a COP={frd.lorenz_cop(g['temp'], 120.0, 0.42).mean():.2f}, "
                  f"mef={g['mef_lbl']}) ---")
            print(f"  {'Arch':<18} {'CapEX':>9} {'Gas%':>6} {'Elec':>7} {'OPEX':>9} {'LCOH':>7} {'dLCOH':>7} | "
                  f"{'dAvg%':>7} {'dPhys%':>7} {'Ab_Avg':>8} {'Ab_Phy':>8} {'cyc/y':>6}")
            for arch in ARCHS:
                out = run_single_arch(flat, g, t_key, arch, cat)
                r = out["res"]
                max_reb_err = max(max_reb_err, r["err"])
                max_sim_all = max(max_sim_all, r["max_sim"])
                d_lcoh = out["lcoh"] - base["lcoh"]
                d_avg_t = out["co2_avg"] - b_co2_a
                d_phy_t = out["co2_phys"] - b_co2_p
                ab_avg = f"{(out['tot_ann'] - base['tot_ann'])/(-d_avg_t):+7.0f}" if d_avg_t < -1.0 else "   n/a "
                ab_phy = f"{(out['tot_ann'] - base['tot_ann'])/(-d_phy_t):+7.0f}" if d_phy_t < -1.0 else "   n/a "
                print(f"  {arch['label']:<18} {out['inc_cap']:9,.0f} {out['gsh']:5.1f}% {r['elec_mwh']:7.0f} "
                      f"{out['op_bill']:9,.0f} {out['lcoh']:7.2f} {d_lcoh:+7.2f} | "
                      f"{100*d_avg_t/b_co2_a:+6.1f}% {100*d_phy_t/b_co2_p:+6.1f}% {ab_avg:>8} {ab_phy:>8} {r['tes_cyc']:6.0f}")

    # [3D] Sensitivities: DE std100 annual peak killer, TES CAPEX tiers, 15yr life, HP90a eta_L=0.50 & HP150w
    print("\n" + "=" * 114)
    print("[3D] SENSITIVITIES: DE-LU ANNUAL PEAK (EUR 100/kW-yr), TES CAPEX TIERS, HP90a(eta_L=0.50), HP150w(80C WH)")
    print("=" * 114)
    de_g = eur_grids["DE-LU"]
    de_b = run_single_arch(flat, de_g, "std100", ARCHS[0], cat)
    print("  DE-LU std100 (E+Lev 13.03 + EUR 100/kW-yr annual peak):")
    for lbl in ("E-b 1.0/0", "E-b 1.5/8 (95%)", "E-b 2.0/24 (95%)", "HP120a 0.8/8", "HP120w 0.8/8"):
        arch = [a for a in ARCHS if a["label"] == lbl][0]
        o = run_single_arch(flat, de_g, "std100", arch, cat)
        print(f"    {lbl:<18}: Gas={o['gsh']:5.1f}%, peak={o['res']['peak_mw']:.2f} MW, OPEX={o['op_bill']:9,.0f}, "
              f"LCOH={o['lcoh']:6.2f} (d={o['lcoh']-de_b['lcoh']:+6.2f}), dAvg={100*(o['co2_avg']-de_b['co2_avg'])/de_b['co2_avg']:+5.1f}%, "
              f"dPhys={100*(o['co2_phys']-de_b['co2_phys'])/de_b['co2_phys']:+5.1f}%")

    print("\n  TES CAPEX & lifetime sensitivity (FR top200_nl_ei & DE-LU top200_nl, E-b 2.0/24 & E-b 1.0/8):")
    for nm in ("FR", "DE-LU"):
        g = eur_grids[nm]
        b = run_single_arch(flat, g, "top200", ARCHS[0], cat)
        for lbl in ("E-b 1.5/8 (95%)", "E-b 2.0/24 (95%)"):
            arch = [a for a in ARCHS if a["label"] == lbl][0]
            parts = []
            for tm in ("dea141", "p5_25", "p5_15", "ruths"):
                o = run_single_arch(flat, g, "top200", arch, cat, tes_mode=tm)
                d_phy = b["co2_phys"] - o["co2_phys"]
                ab_str = f"{(o['tot_ann'] - b['tot_ann']) / d_phy:+.0f}/t" if d_phy > 5.0 else "n/a"
                parts.append(f"{tm}={o['lcoh']:.2f}({ab_str})")
            print(f"    {nm:<5} {lbl:<16}: " + " | ".join(parts))

    print("\n  HP90a(eta_L=0.50) & HP150w(80C WH, DEA 302.b) on FR & DE-LU (top200):")
    for nm in ("FR", "DE-LU"):
        g = eur_grids[nm]
        b = run_single_arch(flat, g, "top200", ARCHS[0], cat)
        for arch in [
            dict(label="HP90a50 0.8/8", kind="hp90a50", cap_e=0.8, tes=8.0, rte=0.95),
            dict(label="HP150w 0.8/8",  kind="hp150w",  cap_e=0.8, tes=8.0, rte=0.95),
        ]:
            o = run_single_arch(flat, g, "top200", arch, cat)
            d_phy = b["co2_phys"] - o["co2_phys"]
            ab_s = f"{(o['tot_ann']-b['tot_ann'])/d_phy:+5.0f}/t" if d_phy > 5.0 else "  n/a"
            print(f"    {nm:<5} {arch['label']:<14}: COP={o['cop_mean']:.2f}, CapEX={o['inc_cap']:9,.0f}, "
                  f"Gas={o['gsh']:4.1f}%, LCOH={o['lcoh']:6.2f} (d={o['lcoh']-b['lcoh']:+6.2f}), "
                  f"dPhys={-100*d_phy/b['co2_phys']:+5.1f}%, Ab_Phy={ab_s}")

    # [4] Real metered VEA 2016 loads (VEA_33 2-shift & VEA_62 1-shift) in FR & DE-LU
    print("\n" + "=" * 114)
    print("[4] REAL METERED INDUSTRIAL LOADS (VEA 2016 -> 2025): VEA_33 2-shift (max 2.44) & VEA_62 1-shift (max 4.30)")
    print("=" * 114)
    vea_profs, _, tsv_sha, mast_sha = rlv.load_vea_profiles(args.real_load)
    print(f"  VEA SHA-256: tsv={tsv_sha}, master={mast_sha} (mean 1.000 MW_th, 8,760 MWh_th/yr)")
    vea_archs = [
        dict(label="Gas base",         kind="gas",    cap_e=0.0, tes=0.0,  rte=0.95),
        dict(label="E-b 2.0/0",        kind="eb",     cap_e=2.0, tes=0.0,  rte=0.95),
        dict(label="E-b 2.0/24 (95%)", kind="eb",     cap_e=2.0, tes=24.0, rte=0.95),
        dict(label="HP120a 1.6/8",     kind="hp120a", cap_e=1.6, tes=8.0,  rte=0.95),
        dict(label="HP120w 0.8/8",     kind="hp120w", cap_e=0.8, tes=8.0,  rte=0.95),
    ]
    for nm in ("FR", "DE-LU"):
        g = eur_grids[nm]
        for plbl in ("VEA_33 2-shift wd", "VEA_62 1-shift day"):
            dem = vea_profs[plbl]
            for tk in ("host", "top200"):
                b = run_single_arch(dem, g, tk, vea_archs[0], cat)
                print(f"\n  {nm} | {plbl} | {tk}:")
                for arch in vea_archs[1:]:
                    o = run_single_arch(dem, g, tk, arch, cat)
                    r = o["res"]
                    max_reb_err = max(max_reb_err, r["err"])
                    max_sim_all = max(max_sim_all, r["max_sim"])
                    d_phy = b["co2_phys"] - o["co2_phys"]
                    ab_p = f"{(o['tot_ann']-b['tot_ann'])/d_phy:+6.0f}" if d_phy > 1 else "  n/a "
                    print(f"    {arch['label']:<18}: CapEX={o['inc_cap']:9,.0f} Gas={o['gsh']:4.1f}% "
                          f"LCOH={o['lcoh']:6.2f} ({o['lcoh']-b['lcoh']:+6.2f}) dAvg={100*(o['co2_avg']-b['co2_avg'])/b['co2_avg']:+5.1f}% "
                          f"dPhys={-100*d_phy/b['co2_phys']:+5.1f}% Ab_Phy={ab_p}/t")

    # [5] Exact HiGHS MILP exclusivity checks (E-b 2.0/24 under spot, FR / DE-LU / ES / NL)
    print("\n" + "=" * 114)
    print("[5] EXACT HiGHS MILP EXCLUSIVITY CHECK (E-b 2.0/24, 95% RTE, spot, <= 0 EUR/MWh binaries)")
    print("=" * 114)
    for nm in ("FR", "DE-LU", "ES", "NL"):
        g = eur_grids[nm]
        sp = g["price"]
        lp_r = solve_steam_lp(flat, EBOILER_ETA, 2.0, 24.0, sp, g["gas_th"] * GAS_EFF_LHV,
                              rte=0.95, no_dis_mask=(sp <= 0.0))
        ml_r = solve_steam_milp_check(flat, EBOILER_ETA, 2.0, 24.0, sp, g["gas_th"] * GAS_EFF_LHV, rte=0.95)
        diff = lp_r["cost"] - ml_r["cost"]
        print(f"  {nm:<6}: bins={ml_r['n_bin']:4d} | guardLP={lp_r['cost']:10,.2f} (sim={lp_r['max_sim']:.1e}) | "
              f"MILP={ml_r['cost']:10,.2f} (sim={ml_r['max_sim']:.1e}, neg_dis={ml_r['neg_dis']:.1f}, gap={ml_r['gap']:.1e}) | diff={diff:+.2f} EUR")
    print(f"  LP global checks: max|rebill-LP| = EUR {max_reb_err:.6f}/yr, max_sim = {max_sim_all:.2e}")

    # [6] Dispatch-time CO2 shadow-price sweep (tau = 0, 50, 100, 200, 300 EUR/tCO2 above 2025 baseline)
    print("\n" + "=" * 114)
    print("[6] DISPATCH-TIME CO2 SHADOW-PRICE SWEEP (spot, flat 1.0 MW_th, ex-shadow LCOH & marginal abatement EUR/tCO2)")
    print("=" * 114)
    sw_archs = [
        dict(label="E-b 1.5/8",  kind="eb",     cap_e=1.5, tes=8.0,  rte=0.95),
        dict(label="E-b 2.0/24", kind="eb",     cap_e=2.0, tes=24.0, rte=0.95),
        dict(label="HP120a",     kind="hp120a", cap_e=0.8, tes=8.0,  rte=0.95),
        dict(label="HP120w",     kind="hp120w", cap_e=0.8, tes=8.0,  rte=0.95),
    ]
    for mode in ("gas_only", "grid_plus_gas"):
        print(f"\n  --- Mode: {mode} (tau in [0, 50, 100, 200, 300] EUR/tCO2; LCOH excludes shadow adder!) ---")
        for nm, g in eur_grids.items():
            base = run_single_arch(flat, g, "spot", ARCHS[0], cat)
            print(f"\n  {nm} (Gas={g['gas_th']:.2f}, mef={g['mef_lbl']}):")
            print(f"    {'tau':>4} | " + " | ".join(f"{a['label']:<22}" for a in sw_archs))
            for tau in (0, 50, 100, 200, 300):
                g_ov = g["gas_th"] + tau * GAS_EF_TH / 1000.0
                e_add = (tau * g["mef_phys"] / 1000.0) if mode == "grid_plus_gas" else None
                cols = []
                for arch in sw_archs:
                    o = run_single_arch(flat, g, "spot", arch, cat, gas_th_override=g_ov, e_adder=e_add)
                    d_phy = base["co2_phys"] - o["co2_phys"]
                    d_pct = -100.0 * d_phy / base["co2_phys"]
                    ab = f"{(o['tot_ann']-base['tot_ann'])/d_phy:+4.0f}" if d_phy > 5.0 else " n/a"
                    cols.append(f"{o['lcoh']:5.1f} {d_pct:+5.1f}% {ab:>4}/t")
                print(f"    {tau:4d} | " + " | ".join(f"{c:<22}" for c in cols))

    print("\nDONE E-BOILER STEAM AUDIT")


if __name__ == "__main__":
    main()
