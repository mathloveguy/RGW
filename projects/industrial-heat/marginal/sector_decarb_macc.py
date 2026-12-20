"""Sector-by-sector European industrial process-heat MACC (2025, native currencies, zero FX pooling).

Translates P5's 1.0 MW_th hourly dispatch into an open-data, sector-by-sector, country-by-country
technical-potential Marginal Abatement Cost Curve (MACC: native currency/tCO2 vs MtCO2/yr) across:
  - 6 Eurozone EUR grids (strictly EUR ex-tax/ex-VAT): DE-LU, FR, ES, NL, IT-N, BE
  - 3 non-EUR native-currency grids (separate tables, zero FX pooling): DK1 (DKK), PL (PLN), SE3 (SEK)

Open-access demand & fuel-mix sources (CC BY 4.0 / public EU data, zero PJM data):
  - IndustryHeat-EU v1.0.0 (DOI 10.5281/zenodo.17414346, JRC-IDEES 2021 useful energy, TWh)
  - Eurostat nrg_bal_c (2021, zero-auth JSON API): fossil share excluding biomass/black liquor
    (e.g., SE Pulp & Paper = 4.4% fossil!) and fossil fuel mix (gas/oil/coal EF_fos_th).

Methodological rigor:
  - Strictly causal 2024->2025 Basis A Fix50 + pwl_90 vs Legacy host tariff.
  - Exact lazy-cut HiGHS MILP (c_t * d_t = 0) eliminating dissipative cycling on ALL 8,760 hours,
    including positive-price troughs on low-LF VEA_33/VEA_62 industrial load shapes.
  - Reports BOTH AvgCI and empirical marginal (CurtNL/CurtPB/CurtF/CurtNL_All100) accounting,
    explicitly quantifying technical-potential MtCO2/yr in the short-run fossil-increase trap.

Epistemic status: AI-check modeled LP/MILP simulation of TECHNICAL potential only — NOT realized
emissions reductions, adoption forecasts, site bills, utility filings, vendor quotes, or human review.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from math import fsum
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import cascade_hp_eb as chb  # noqa: E402
import de_dispatch as ded  # noqa: E402
import eboiler_steam as ebs  # noqa: E402
import es_dispatch as esd  # noqa: E402
import fr_dispatch as frd  # noqa: E402
import nl_it_dispatch as nlit  # noqa: E402
import nordic_cl_dispatch as ncd  # noqa: E402
import pl_dk_dispatch as pldk  # noqa: E402
import real_load_vfd as rlv  # noqa: E402
import tariff_revenue_neutral as trn  # noqa: E402
from storage import Model, Plant, certify, check  # noqa: E402

GAS_EFF = ebs.GAS_EFF_LHV         # 0.90 LHV
GAS_EF_TH = ebs.GAS_EF_TH         # 224.0 kg CO2 / MWh_th
EB_ETA = ebs.EBOILER_ETA          # 0.99
ETA_C = float(np.sqrt(0.95))
ETA_D = float(np.sqrt(0.95))
RET = ebs.TES_RET                 # 0.999
BASE_MW_E = 0.40
COP_LT_WH = 3.80                  # 40 C waste heat -> 75 C sink

# IPCC 2006 / EU default emission factors (kg CO2 / MWh_LHV) -> useful thermal at eta=0.90
EF_LHV = {"G3000": 201.6, "O4000XBIO": 266.8, "C0000X0350-0370": 340.6}

# 7 sectors mapped 1-to-1 from IndustryHeat-EU columns to Eurostat nrg_bal_c codes & shift proxies
SECTORS = [
    ("Chemicals",                    "FC_IND_CPC_E", "Flat"),
    ("Pulp and Paper",               "FC_IND_PPP_E", "Flat"),
    ("Food, Beverages and Tobacco",  "FC_IND_FBT_E", "VEA_33"),
    ("Textiles and Leather",         "FC_IND_TL_E",  "VEA_62"),
    ("Machinery and Equipment",      "FC_IND_MAC_E", "VEA_62"),
    ("Transport Equipment",          "FC_IND_TE_E",  "VEA_33"),
    ("Wood and Wood Products",       "FC_IND_WP_E",  "VEA_33"),
]

COL_MAP = {
    "Chemicals": "Chemicals (TWh)",
    "Pulp and Paper": "Pulp and Paper (TWh)",
    "Food, Beverages and Tobacco": "Food, Beverages and Tobacco (TWh)",
    "Textiles and Leather": "Textiles and Leather (TWh)",
    "Machinery and Equipment": "Machinery and Equipment (TWh)",
    "Transport Equipment": "Transport Equipment (TWh)",
    "Wood and Wood Products": "Wood and Wood Products (TWh)",
}

CC_FOR_GRID = {
    "DE-LU": "DE", "FR": "FR", "ES": "ES", "NL": "NL", "IT-N": "IT", "BE": "BE",
    "DK1": "DK", "PL": "PL", "SE3": "SE",
}


def sha256_prefix(path: str | Path, n: int = 12) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:n]


def load_ec_nl_2024(pp_path: str | Path) -> np.ndarray:
    """Compute hourly 2024 VRE residual load (Load - Wind - Solar) from Energy-Charts JSON."""
    d = json.load(open(pp_path))
    ts = d["unix_seconds"]
    by_name = {x["name"]: x["data"] for x in d["production_types"]}
    load = np.asarray([np.nan if v is None else float(v) for v in by_name["Load"]], float)
    vre = np.zeros(len(ts), float)
    for nm in ("Wind onshore", "Wind offshore", "Solar"):
        if nm in by_name:
            vre += np.asarray([0.0 if v is None else float(v) for v in by_name[nm]], float)
    nl = load - vre
    # Aggregate sub-hourly to UTC hour buckets
    hb = defaultdict(list)
    for u, v in zip(ts, nl):
        if np.isfinite(v):
            h = int(u) // 3600 * 3600
            if datetime.fromtimestamp(h, timezone.utc).year == 2024:
                hb[h].append(float(v))
    arr = np.array([np.mean(hb[h]) for h in sorted(hb)], float)
    assert 8700 <= len(arr) <= 8784, f"{pp_path}: got {len(arr)} hrs"
    return arr


def load_industry_heat_eu(macc_dir: Path) -> tuple[dict, float, float]:
    """Load IndustryHeat-EU useful demand (TWh) for 9 countries & verify sum(27 MS) == EU27."""
    u_dir = macc_dir / "industry_heat_eu" / "industry_useful_energy_demand"
    eu_rows = list(csv.DictReader(open(u_dir / "industry_useful_energy_demand_EU27.csv")))
    eu_map = {r["energy_demand_type"]: r for r in eu_rows}
    all_ms = [p for p in sorted(u_dir.glob("*.csv")) if not p.stem.endswith("EU27")]
    assert len(all_ms) == 27
    lt_key = "Non-electric process heat (<100 C)"
    st_key = "Steam (non-electric boilers)"
    lt_cols = [c for c in eu_rows[0] if c != "energy_demand_type"]
    eu_tot = sum(float(eu_map[lt_key][c]) + float(eu_map[st_key][c]) for c in lt_cols)
    ms_sum = 0.0
    for p in all_ms:
        rm = {r["energy_demand_type"]: r for r in csv.DictReader(open(p))}
        ms_sum += sum(float(rm[lt_key][c]) + float(rm[st_key][c]) for c in lt_cols)
    assert abs(ms_sum - eu_tot) < 0.01, f"EU27 recon fail: {ms_sum} vs {eu_tot}"

    out = {}
    cov_tot = 0.0
    for cc in CC_FOR_GRID.values():
        rm = {r["energy_demand_type"]: r for r in csv.DictReader(open(u_dir / f"industry_useful_energy_demand_{cc}.csv"))}
        out[cc] = {}
        for snm, _, _ in SECTORS:
            col = COL_MAP[snm]
            lt = float(rm[lt_key][col])
            st = float(rm[st_key][col])
            out[cc][snm] = dict(lt_twh=lt, steam_twh=st)
            cov_tot += lt + st
    return out, eu_tot, cov_tot


def load_eurostat_fossil_mix(json_path: Path) -> dict:
    """Compute exact fossil share f_fos and fossil-weighted EF_th (kg CO2/MWh_th) per (cc, nrg_bal)."""
    d = json.load(open(json_path))
    ids = d["id"]
    sizes = d["size"]
    im = {k: d["dimension"][k]["category"]["index"] for k in ids}

    def get(bal: str, siec: str, geo: str) -> float:
        pos = (((im["nrg_bal"][bal] * sizes[2] + im["siec"][siec]) * sizes[3] + 0) * sizes[4] + im["geo"][geo]) * sizes[5]
        return float(d["value"].get(str(pos), 0.0))

    out = {}
    for cc in CC_FOR_GRID.values():
        out[cc] = {}
        for _, bal, _ in SECTORS:
            gas = get(bal, "G3000", cc)
            oil = get(bal, "O4000XBIO", cc)
            coal = get(bal, "C0000X0350-0370", cc)
            bio = get(bal, "RA000", cc)
            wst = get(bal, "W6100_6220", cc)
            fos = gas + oil + coal
            tot_fuel = fos + bio + wst
            f_fos = fos / tot_fuel if tot_fuel > 0 else 1.0
            if fos > 0:
                ef_lhv = (gas * EF_LHV["G3000"] + oil * EF_LHV["O4000XBIO"] + coal * EF_LHV["C0000X0350-0370"]) / fos
                gas_sh = gas / fos
            else:
                ef_lhv = EF_LHV["G3000"]
                gas_sh = 1.0
            out[cc][bal] = dict(f_fos=f_fos, ef_fos_th=ef_lhv / GAS_EFF, gas_sh=gas_sh)
    return out


def make_pwl90_cal(nl24: np.ndarray, r_var: float) -> tuple[float, float]:
    q90 = float(np.quantile(nl24, 0.90))
    s0 = np.maximum(0.0, nl24 - q90)
    k = r_var / (BASE_MW_E * float(s0.sum()) * (8760.0 / len(nl24)))
    return q90, k


def solve_hybrid_exact(demand: np.ndarray, tech_eta: np.ndarray | float, cap_e: float, tes_cap: float,
                       lin_price: np.ndarray, gas_fuel: float, vom_e_th: float, vom_gb_th: float,
                       dem_terms=None, turpe_classes=None, turpe_b_mw=None, fixed_yr: float = 0.0,
                       floor_mask: np.ndarray | None = None) -> dict:
    """Exact certified HiGHS LP with lazy-cut MILP enforcing c_t * d_t = 0 on ALL 8,760 hours."""
    T = len(lin_price)
    eta_arr = np.broadcast_to(np.asarray(tech_eta, float), (T,))
    chg = float(max(np.max(demand), 1.0))
    dis = float(max(np.max(demand), 1.0))
    pl = Plant(demand=demand, cop=eta_arr, import_cap=cap_e, charge=chg, discharge=dis,
               store=tes_cap, eta_c=ETA_C, eta_d=ETA_D, retention=RET,
               gas=True, gas_eff=GAS_EFF, gas_price=gas_fuel + GAS_EFF * vom_gb_th)
    m = Model(pl, T)
    bl = m.blocks
    n_base = 5 * T
    dem_terms = dem_terms or []
    n_d = len(dem_terms)
    n_tu = 5 if turpe_classes is not None else 0
    n_var = n_base + n_d + n_tu

    lb = np.r_[m.lb, np.zeros(n_d + n_tu)]
    ub = np.r_[m.ub, np.full(n_d + n_tu, max(cap_e * 1.1, 1.0))]
    if floor_mask is not None:
        ub[bl["d"][floor_mask]] = 0.0

    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price + eta_arr * vom_e_th
    cvec[bl["g"]] = gas_fuel + GAS_EFF * vom_gb_th
    for k, (_, rt) in enumerate(dem_terms):
        cvec[n_base + k] = rt
    if n_tu > 0:
        w = frd.marginal_power_weights(turpe_b_mw)
        for j in range(5):
            cvec[n_base + n_d + j] = float(w[j])

    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsr()
    rr, cc, vv = [], [], []
    row = 0
    for k, (msk, _) in enumerate(dem_terms):
        for t in np.where(msk)[0]:
            rr.extend([row, row]); cc.extend([int(bl["e"][t]), n_base + k]); vv.extend([1.0, -1.0]); row += 1
    if n_tu > 0:
        for t in range(T):
            cl = int(turpe_classes[t])
            rr.extend([row, row]); cc.extend([int(bl["e"][t]), n_base + n_d + cl]); vv.extend([1.0, -1.0]); row += 1
        for j in range(1, 5):
            rr.extend([row, row]); cc.extend([n_base + n_d + j - 1, n_base + n_d + j]); vv.extend([1.0, -1.0]); row += 1
    A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsr() if row > 0 else None
    b_ub = np.zeros(row) if row > 0 else None

    for opts in ({}, dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)):
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=m.b,
                      bounds=np.c_[lb, ub], method="highs", options=opts)
        if res.status != 0:
            raise RuntimeError(f"HiGHS LP failed: {res.message}")
        z = None if A_ub is None else res.ineqlin.marginals
        cert = certify(cvec, A_eq, m.b, lb, ub, res.x, res.eqlin.marginals, A_ub, b_ub, z)
        if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
            break
    check(cert, abs(cert["primal"]), tol=1e-5)

    x = res.x
    e, g, c_arr, d_arr = x[bl["e"]], x[bl["g"]], x[bl["c"]], x[bl["d"]]
    max_sim = float(np.max(np.minimum(c_arr, d_arr)))
    n_cuts = 0
    if max_sim >= 1e-6:
        cut_set = set(int(t) for t in np.where(np.minimum(c_arr, d_arr) >= 1e-6)[0])
        for _ in range(30):
            cuts = sorted(cut_set)
            nb = len(cuts)
            nv = n_var + nb
            c_m = np.r_[cvec, np.zeros(nb)]
            lb_m = np.r_[lb, np.zeros(nb)]
            ub_m = np.r_[ub, np.ones(nb)]
            integ = np.r_[np.zeros(n_var), np.ones(nb)]
            Ae_m = coo_matrix((A_eq.data, A_eq.nonzero()), shape=(2 * T, nv)).tocsc()
            cons = [LinearConstraint(Ae_m, m.b, m.b)]
            if A_ub is not None:
                Au_m = coo_matrix((A_ub.data, A_ub.nonzero()), shape=(A_ub.shape[0], nv)).tocsc()
                cons.append(LinearConstraint(Au_m, -np.inf, b_ub))
            rr2, cc2, vv2, bup2 = [], [], [], []
            r2 = 0
            for k, t in enumerate(cuts):
                rr2.extend([r2, r2]); cc2.extend([int(bl["c"][t]), n_var + k]); vv2.extend([1.0, -chg]); bup2.append(0.0); r2 += 1
                rr2.extend([r2, r2]); cc2.extend([int(bl["d"][t]), n_var + k]); vv2.extend([1.0, dis]); bup2.append(dis); r2 += 1
            cons.append(LinearConstraint(coo_matrix((vv2, (rr2, cc2)), shape=(r2, nv)).tocsc(), -np.inf, np.array(bup2)))
            mres = milp(c=c_m, integrality=integ, bounds=Bounds(lb_m, ub_m), constraints=cons,
                        options={"mip_rel_gap": 1e-6})
            if not mres.success:
                raise RuntimeError(f"Lazy-cut MILP failed: {mres.message}")
            x = mres.x[:n_var]
            e, g, c_arr, d_arr = x[bl["e"]], x[bl["g"]], x[bl["c"]], x[bl["d"]]
            max_sim = float(np.max(np.minimum(c_arr, d_arr)))
            n_cuts = nb
            new_bad = [int(t) for t in np.where(np.minimum(c_arr, d_arr) >= 1e-5)[0] if int(t) not in cut_set]
            if not new_bad:
                op_cost = float(mres.fun)
                break
            cut_set.update(new_bad)
        else:
            raise RuntimeError(f"Lazy-cut MILP non-converged: max_sim={max_sim}, n_cuts={n_cuts}")
    else:
        op_cost = float(cert["primal"])

    assert max_sim < 1e-5, f"Simultaneous TES cycling: {max_sim}"
    # Independent direct re-bill + heat balance check
    rebill = float(fsum((lin_price + eta_arr * vom_e_th) * e) + fsum((gas_fuel + GAS_EFF * vom_gb_th) * g))
    for msk, rt in dem_terms:
        rebill += rt * (float(e[msk].max()) if np.any(msk) else 0.0)
    if n_tu > 0:
        t_fee, _ = frd.turpe_net_fee(e, turpe_classes, turpe_b_mw, np.zeros(5))
        rebill += float(t_fee)
    err = abs(rebill - op_cost)
    assert err < 1.0, f"Re-bill mismatch: {err:.4f}"
    hb = float(np.max(np.abs(eta_arr * e + GAS_EFF * g - c_arr + d_arr - demand)))
    assert hb < 1e-5, f"Heat balance err: {hb}"
    return dict(op_cost=op_cost + fixed_yr, e=e, g=g, gas_th_mwh=float(g.sum() * GAS_EFF),
                gsh=100.0 * float(g.sum() * GAS_EFF) / float(demand.sum()),
                max_sim=max_sim, err=err, hb=hb, n_cuts=n_cuts)


def build_all_9_grids(args) -> dict[str, dict]:
    """Load 6 EUR + 3 non-EUR grids (strictly native currencies, causal 2024 NL caches)."""
    eur5 = trn.build_net_configs(args)
    nl24_map = {
        "FR": load_ec_nl_2024(Path(args.fr) / "ec_pp_fr_2024.json"),
        "ES": load_ec_nl_2024(Path(args.es) / "ec_public_power_es_2024.json"),
        "NL": load_ec_nl_2024(Path(args.nlit) / "ec_nl_power_2024.json"),
        "IT-N": load_ec_nl_2024(Path(args.nlit) / "ec_it_power_2024.json"),
    }
    sm24 = json.load(open(Path(args.de) / "smard_delu_2024_2025.json"))
    _, _, a24 = ded.load_smard_berlin(sm24, 2024)
    nl24_map["DE-LU"] = np.nan_to_num(a24["load_resid"])

    out = {}
    for nm in ("DE-LU", "FR", "ES", "NL", "IT-N"):
        g = eur5[nm]
        des_leg = trn.make_design(g, "legacy")
        out[nm] = dict(
            cur="EUR", fx=1.0, is_eur=True,
            price=g["price"], temp=g["temp"], gas_th=g["gas_th"], gas_lbl="P5_host/ETS",
            r_ref=g["r_ref"], tax_mwh=g["tax_mwh"], nl24=nl24_map[nm], nl25=g["nl_arr"],
            avg_ci=np.broadcast_to(np.asarray(g["avg_ci"], float), (8760,)),
            mef_phys=np.asarray(g["mef_phys"], float), mef_lbl=g["mef_lbl"],
            legacy_lbl=g["legacy_lbl"],
            leg_vol=des_leg["vol_net"], leg_dem=des_leg.get("dem_terms"),
            leg_tu_cls=des_leg.get("turpe_classes"), leg_tu_b=des_leg.get("turpe_b_mw"),
            floor_val=0.0,
        )

    # BE (EUR, Fluvius Antwerpen MS host, ETS gas)
    be = ncd.load_be(args.nordic)
    bins_be = [("<= 0", lambda x: x <= 0.0), ("(0, 50]", lambda x: (x > 0.0) & (x <= 50.0)),
               ("(50, 100]", lambda x: (x > 50.0) & (x <= 100.0)), ("(100, 150]", lambda x: (x > 100.0) & (x <= 150.0)),
               ("> 150", lambda x: x > 150.0)]
    be_mf = ncd.build_mefs(be, bins_be)
    be_t, _ = ncd.load_era5_utc(args.nordic, "be_antwerp", be["hs"])
    be_mos = ncd.month_masks(be["dt_loc"])
    be_dem = [(np.ones(8760, bool), ncd.BE_FLUV_CONT_MW_YR)] + [(m, ncd.BE_FLUV_PEAK_MW_MO) for m in be_mos]
    be_rref = (ncd.BE_FLUV_CONT_MW_YR + 12.0 * ncd.BE_FLUV_PEAK_MW_MO) * BASE_MW_E + 8760.0 * BASE_MW_E * ncd.BE_FLUV_ODV_IND
    out["BE"] = dict(
        cur="EUR", fx=1.0, is_eur=True,
        price=be["price"], temp=be_t, gas_th=ncd.BE_GAS_ETS_TH, gas_lbl="ETS(EBO)",
        r_ref=be_rref, tax_mwh=ncd.BE_ACC_B5, nl24=load_ec_nl_2024(Path(args.nordic) / "ec_be_power_2024.json"),
        nl25=np.where(np.isfinite(be["nl"]), be["nl"], np.nanmedian(be["nl"])),
        avg_ci=np.full(8760, be_mf["avg_ci"]), mef_phys=be_mf["nl_pb"], mef_lbl="dNL",
        legacy_lbl="Fluvius_MS_host", leg_vol=np.full(8760, ncd.BE_FLUV_ODV_IND), leg_dem=be_dem,
        leg_tu_cls=None, leg_tu_b=None, floor_val=0.0,
    )

    # DK1 (DKK, N1 B1 EFF + B1D, ETS gas)
    dk = pldk.load_dk1_2025(args.pldk)
    dk_mefs, _, dk_cons_avg, _ = pldk.build_dk1_mefs(dk)
    dk_t, _ = pldk.load_era5_utc(args.pldk, "dk_aarhus", [d.timestamp() for d in dk["dt_utc"]])
    dk_rref = float(fsum(dk["n1_b1d"] * BASE_MW_E) + dk["b1_eff_yr"] * BASE_MW_E)
    out["DK1"] = dict(
        cur="DKK", fx=pldk.FX_EUR_DKK, is_eur=False,
        price=dk["price_dkk"], temp=dk_t, gas_th=pldk.DK_GAS_PRICE_ETS / pldk.GAS_EFF_HHV, gas_lbl="ETS",
        r_ref=dk_rref, tax_mwh=pldk.DK_TSO_DKK_MWH + pldk.DK_ELAFGIFT_PROC_DKK_MWH,
        nl24=load_ec_nl_2024(Path(args.pldk) / "ec_dk_power_2024.json"),
        nl25=dk["nl_fill"],
        avg_ci=np.full(8760, dk_cons_avg), mef_phys=dk_mefs["CurtConsNL"], mef_lbl="CurtConsNL",
        legacy_lbl="N1_B1_EFF", leg_vol=dk["n1_b1d"], leg_dem=[(np.ones(8760, bool), float(dk["b1_eff_yr"]))],
        leg_tu_cls=None, leg_tu_b=None, floor_val=0.0,
    )

    # PL (PLN, B23 + K1/K4 capacity fee dynamically matched to load flatness, ETS gas)
    pl = pldk.load_pl_2025(args.pldk)
    pl_mefs, _, pl_avg, _ = pldk.build_pl_mefs(pl)
    pl_t, _ = pldk.load_era5_utc(args.pldk, "pl_katowice", [d.timestamp() for d in pl["dt_utc"]])
    morn, aft, moc_pk, moc_off, _ = pldk.pl_b23_masks(pl["dt_loc"])
    b23_var = np.where(aft, pldk.PL_B23_AFT, np.where(morn, pldk.PL_B23_MORN, pldk.PL_B23_OFF))
    moc_k1 = np.where(moc_pk, pldk.PL_MOC_BASE * pldk.PL_MOC_MULT["K1"], 0.0)
    pl_rref = float(fsum((b23_var + moc_k1) * BASE_MW_E) + pldk.PL_B23_CAP_MW_YR * BASE_MW_E)
    out["PL"] = dict(
        cur="PLN", fx=pldk.FX_EUR_PLN, is_eur=False,
        price=pl["price_h"], temp=pl_t, gas_th=pldk.PL_GAS_PRICE_ETS / pldk.GAS_EFF_HHV, gas_lbl="ETS",
        r_ref=pl_rref, tax_mwh=pldk.PL_FLAT_LEVIES,
        nl24=load_ec_nl_2024(Path(args.pldk) / "ec_pl_power_2024.json"),
        nl25=pl["nl"],
        avg_ci=np.full(8760, pl_avg), mef_phys=pl_mefs["CurtNL_All100"], mef_lbl="CurtNL_100",
        legacy_lbl="B23+Moc(K1/K4)", leg_vol=b23_var, leg_dem=[(np.ones(8760, bool), pldk.PL_B23_CAP_MW_YR)],
        leg_tu_cls=None, leg_tu_b=None, floor_val=0.0,
        pl_moc=(moc_pk, moc_off),
    )

    # SE3 (SEK, Ellevio L10L + 6 SEK/MWh ind eltax, ETS+etax gas, dNL avoiding dFoss artifact)
    se3 = ncd.load_eds_zone(args.nordic, "SE3", ncd.STO, ncd.FX_EUR_SEK, "eds_se3_elspot_2024.json", "eds",
                            "ec_se_power_2025.json", "ec_se_cbpf_2025.json", ncd.EF_SE, 2000.0)
    bins_std = [("<= 0", lambda x: x <= 0.0), ("(0, 30]", lambda x: (x > 0.0) & (x <= 30.0)),
                ("(30, 60]", lambda x: (x > 30.0) & (x <= 60.0)), ("(60, 120]", lambda x: (x > 60.0) & (x <= 120.0)),
                ("> 120", lambda x: x > 120.0)]
    se_mf = ncd.build_mefs(se3, bins_std)
    se_t, _ = ncd.load_era5_utc(args.nordic, "se_stockholm", se3["hs"])
    se_pk = ncd.se_peak_masks(se3["dt_loc"])
    se_dem = [(np.ones(8760, bool), ncd.SE_L10L_YR_KW)] + [(m, ncd.SE_L10L_PK_KW_MO) for m in se_pk]
    se_rref = (ncd.SE_L10L_YR_KW + len(se_pk) * ncd.SE_L10L_PK_KW_MO) * BASE_MW_E + 8760.0 * BASE_MW_E * ncd.SE_L10L_VAR_MWH
    out["SE3"] = dict(
        cur="SEK", fx=ncd.FX_EUR_SEK, is_eur=False,
        price=se3["price"], temp=se_t, gas_th=ncd.SE_GAS_ETS_TH, gas_lbl="ETS+etax",
        r_ref=se_rref, tax_mwh=ncd.SE_ELTAX_IND,
        nl24=load_ec_nl_2024(Path(args.nordic) / "ec_se_power_2024.json"),
        nl25=np.where(np.isfinite(se3["nl"]), se3["nl"], np.nanmedian(se3["nl"])),
        avg_ci=np.full(8760, se_mf["avg_ci"]), mef_phys=se_mf["nl_pb"], mef_lbl="dNL",
        legacy_lbl="Ellevio_L10L", leg_vol=np.full(8760, ncd.SE_L10L_VAR_MWH), leg_dem=se_dem,
        leg_tu_cls=None, leg_tu_b=None, floor_val=0.0,
    )
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--macc-dir", default="/tmp/rgw_heat/sector_macc")
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr")
    ap.add_argument("--de", default="/tmp/rgw_de_heat")
    ap.add_argument("--es", default="workspace/agy/industrial-heat/es")
    ap.add_argument("--nlit", default="/tmp/rgw_heat/nl_it")
    ap.add_argument("--nordic", default="/tmp/rgw_heat/nordic_cl")
    ap.add_argument("--pldk", default="/tmp/rgw_heat/pl_dk")
    ap.add_argument("--real-load", default="/tmp/rgw_heat/real_load")
    args = ap.parse_args()

    md = Path(args.macc_dir)
    zip_sha = sha256_prefix(md / "industry_heat_eu.zip")
    est_sha = sha256_prefix(md / "eurostat_nrg_bal_2021.json")
    heat_eu, eu_tot, cov_tot = load_industry_heat_eu(md)
    fos_mix = load_eurostat_fossil_mix(md / "eurostat_nrg_bal_2021.json")
    cat = ebs.load_dea_catalog(args.real_load)
    uc = chb.unit_ann_costs(cat, "p5_25")
    vea_profs, vea_meta, vea_sha, _ = rlv.load_vea_profiles(args.real_load)
    shapes = {
        "Flat": np.ones(8760),
        "VEA_33": vea_profs["VEA_33 2-shift wd"],
        "VEA_62": vea_profs["VEA_62 1-shift day"],
    }

    print("=" * 124)
    print("EUROPEAN INDUSTRIAL PROCESS-HEAT MACC (2025, NATIVE CURRENCIES, ZERO FX POOLING, ZERO PJM)")
    print("=" * 124)
    print(f"\n[0] PROVENANCE & COVERAGE")
    print(f"  IndustryHeat-EU v1.0.0 (10.5281/zenodo.17414346, CC BY 4.0): zip sha12={zip_sha}")
    print(f"  Eurostat nrg_bal_c (2021, zero-auth JSON API)             : json sha12={est_sha}")
    print(f"  VEA 2016 industrial load shapes (tsv sha12={vea_sha})     : Flat=1.000, VEA_33=0.410, VEA_62=0.233")
    print(f"  EU27 <100C + Steam useful heat = {eu_tot:.2f} TWh | 9-country 7-sector slice = {cov_tot:.2f} TWh ({100*cov_tot/eu_tot:.1f}%)")
    print(f"  DEA uc_p5 (EUR, WACC=7%): HP75={uc['hp_cap']:,.0f}/MW_th ({uc['hp_ann']:,.0f}/yr), "
          f"EB={uc['eb_cap_e']:,.0f}/MW_e ({uc['eb_ann_e']:,.0f}/yr), TES={uc['t_ht_cap']:,.0f}/MWh ({uc['t_ht_ann']:,.0f}/yr)")

    print("\n  Eurostat 2021 fossil share / fossil EF_th (kg/MWh_th) by sector:")
    hdr_cc = " | ".join(f"{c:>10s}" for c in CC_FOR_GRID.values())
    print(f"  {'Sector':28s} | {hdr_cc}")
    for snm, bal, sh in SECTORS:
        vals = " | ".join(f"{100*fos_mix[c][bal]['f_fos']:4.1f}%/{fos_mix[c][bal]['ef_fos_th']:3.0f}" for c in CC_FOR_GRID.values())
        print(f"  {snm:28s} | {vals}")

    # Load all 9 grids
    grids = build_all_9_grids(args)
    print("\n[1] GRID PARAMETERS (2024->2025 CAUSAL pwl_90, NATIVE CURRENCIES EX-TAX/EX-VAT)")
    print(f"  {'Grid':5s} {'Cur':3s} {'FX/EUR':>7s} {'R_ref':>10s} {'Gas_th':>7s} {'Tax':>6s} {'p_avg':>6s} {'n<=0':>4s} {'COP75':>5s} {'AvgCI':>5s} {'PhysM':>5s} {'q90_24':>7s} {'k_24':>9s} {'mef_lbl':>10s}")
    for nm, g in grids.items():
        g["nl24"] = np.where(np.isfinite(g["nl24"]), g["nl24"], np.nanmedian(g["nl24"]))
        g["nl25"] = np.where(np.isfinite(g["nl25"]), g["nl25"], np.nanmedian(g["nl25"]))
        cop75 = frd.lorenz_cop(g["temp"], 75.0, 0.42)
        q90, k_p = make_pwl90_cal(g["nl24"], 0.50 * g["r_ref"])
        g["cop75"] = cop75
        g["q90"] = q90
        g["k_pwl"] = k_p
        g["pwl_add"] = k_p * np.maximum(0.0, g["nl25"] - q90)
        print(f"  {nm:5s} {g['cur']:3s} {g['fx']:7.4f} {g['r_ref']:10,.0f} {g['gas_th']:7.2f} {g['tax_mwh']:6.2f} "
              f"{g['price'].mean():6.1f} {int((g['price']<=g['floor_val']).sum()):4d} {cop75.mean():5.2f} "
              f"{g['avg_ci'].mean():5.1f} {g['mef_phys'].mean():5.1f} {q90:7,.0f} {k_p:9.5f} {g['mef_lbl']:>10s}")

    # [2] Solve unit dispatch once per (grid, tariff, shift, tech)
    print("\n[2] UNIT 1.0 MW_th_mean DISPATCH (LAZY-CUT MILP ANTI-CYCLING, max_sim < 1e-5 ON ALL 8,760h)")
    unit_res = {}
    max_err_by_cur = defaultdict(float)
    max_sim_all = 0.0
    max_hb_all = 0.0
    total_cuts = 0
    techs = [("LT_HP75", "hp75"), ("LT_HP75_WH40", "wh40"), ("Steam_EB20", "eb20")]

    for nm, g in grids.items():
        fx = g["fx"]
        g_fuel = g["gas_th"] * GAS_EFF
        base_gas_op = 8760.0 * (g["gas_th"] + uc["gb_vom"] * fx)
        cop75 = g["cop75"]
        cop_min = float(cop75.min())
        print(f"\n  --- {nm} ({g['cur']}, Gas={g['gas_th']:.2f}/MWh_th [{g['gas_lbl']}], GasBase={base_gas_op/8760:.2f}/MWh_th) ---")
        for tk in ("legacy", "pwl90"):
            for sh_nm, shp in shapes.items():
                if tk == "legacy":
                    vol = g["leg_vol"]
                    dem = g["leg_dem"]
                    if nm == "PL":
                        moc_pk, moc_off = g["pl_moc"]
                        # Art. 70a: Flat qualifies for K1 (0.17x), VEA_33/62 pay K4 (1.00x)
                        mult = pldk.PL_MOC_MULT["K1"] if sh_nm == "Flat" else pldk.PL_MOC_MULT["K4"]
                        vol = vol + np.where(moc_pk, pldk.PL_MOC_BASE * mult, 0.0)
                    lp = g["price"] + g["tax_mwh"] + vol
                    tu_c, tu_b, f_yr = g["leg_tu_cls"], g["leg_tu_b"], 0.0
                else:
                    lp = g["price"] + g["tax_mwh"] + g["pwl_add"]
                    dem, tu_c, tu_b, f_yr = [], None, None, 0.50 * g["r_ref"]
                nd = lp <= g["floor_val"]
                for tnm, tkey in techs:
                    if tkey == "hp75":
                        eta, cap_e, tes = cop75, max(0.80, 1.0 / cop_min), 8.0
                        cap_ann = (1.0 * uc["hp_ann"] + tes * uc["t_lt_ann"]) * fx
                        vom_e = uc["hp_vom"] * fx
                    elif tkey == "wh40":
                        eta, cap_e, tes = COP_LT_WH, 0.80, 8.0
                        cap_ann = (1.0 * uc["hp_ann"] + tes * uc["t_lt_ann"]) * fx
                        vom_e = uc["hp_vom"] * fx
                    else:
                        eta, cap_e, tes = EB_ETA, 2.00, 8.0
                        cap_ann = (cap_e * uc["eb_ann_e"] + tes * uc["t_ht_ann"]) * fx
                        vom_e = uc["eb_vom"] * fx
                    sol = solve_hybrid_exact(shp, eta, cap_e, tes, lp, g_fuel, vom_e, uc["gb_vom"] * fx,
                                             dem_terms=dem, turpe_classes=tu_c, turpe_b_mw=tu_b,
                                             fixed_yr=f_yr, floor_mask=nd)
                    tot_ann = sol["op_cost"] + cap_ann
                    d_cost = tot_ann - base_gas_op
                    # Store unit electricity & gas MWh for exact fossil-mix EF_th scaling per sector!
                    e_avg_t = float(fsum(g["avg_ci"] * sol["e"])) / 1000.0
                    e_phy_t = float(fsum(g["mef_phys"] * sol["e"])) / 1000.0
                    unit_res[(nm, tk, sh_nm, tnm)] = dict(
                        tot_ann=tot_ann, d_cost=d_cost, lcoh=tot_ann / 8760.0, gsh=sol["gsh"],
                        e_mwh=float(sol["e"].sum()), g_th_mwh=sol["gas_th_mwh"],
                        e_avg_t=e_avg_t, e_phy_t=e_phy_t, cuts=sol["n_cuts"],
                        err=sol["err"], max_sim=sol["max_sim"],
                    )
                    max_err_by_cur[g["cur"]] = max(max_err_by_cur[g["cur"]], sol["err"])
                    max_sim_all = max(max_sim_all, sol["max_sim"])
                    max_hb_all = max(max_hb_all, sol["hb"])
                    total_cuts += sol["n_cuts"]
            # Compact 1-line summary for Flat per tariff
            parts = []
            for tnm, _ in techs:
                r = unit_res[(nm, tk, "Flat", tnm)]
                g0 = 8760.0 * GAS_EF_TH / 1000.0
                da = 100.0 * (r["e_avg_t"] + r["g_th_mwh"] * GAS_EF_TH / 1000.0 - g0) / g0
                dp = 100.0 * (r["e_phy_t"] + r["g_th_mwh"] * GAS_EF_TH / 1000.0 - g0) / g0
                parts.append(f"{tnm}:{r['lcoh']:.1f}(G={r['gsh']:.0f}%,A={da:+.0f}%,P={dp:+.0f}%)")
            print(f"    {tk:6s} Flat: " + " | ".join(parts))

    # [3] BUILD SECTOR-BY-SECTOR MACC (6 EUR COUNTRIES SEPARATE FROM DKK/PLN/SEK)
    def build_macc_rows(grid_list, tk, lt_tech="LT_HP75"):
        rows = []
        for nm in grid_list:
            cc = CC_FOR_GRID[nm]
            for snm, bal, sh in SECTORS:
                fm = fos_mix[cc][bal]
                q_lt_fos = heat_eu[cc][snm]["lt_twh"] * fm["f_fos"]
                q_st_fos = heat_eu[cc][snm]["steam_twh"] * fm["f_fos"]
                for bnd, q_twh, tnm in (("LT <100C", q_lt_fos, lt_tech), ("Steam", q_st_fos, "Steam_EB20")):
                    if q_twh < 1e-4:
                        continue
                    r = unit_res[(nm, tk, sh, tnm)]
                    mw_eq = q_twh * 1e6 / 8760.0  # mean MW_th equivalent
                    base_mt = mw_eq * 8760.0 * fm["ef_fos_th"] / 1e9
                    base_mt_gas = mw_eq * 8760.0 * GAS_EF_TH / 1e9
                    e_avg_mt = mw_eq * r["e_avg_t"] / 1e6
                    e_phy_mt = mw_eq * r["e_phy_t"] / 1e6
                    g_mt = mw_eq * r["g_th_mwh"] * fm["ef_fos_th"] / 1e9
                    g_mt_gas = mw_eq * r["g_th_mwh"] * GAS_EF_TH / 1e9
                    cut_avg = base_mt - (e_avg_mt + g_mt)          # + = MtCO2/yr cut
                    cut_phy = base_mt - (e_phy_mt + g_mt)
                    cut_phy_gas = base_mt_gas - (e_phy_mt + g_mt_gas)
                    dc_m = mw_eq * r["d_cost"] / 1e6               # M native/yr (+ = extra cost)
                    mac_avg = dc_m / cut_avg if cut_avg > 1e-6 else float("inf")
                    mac_phy = dc_m / cut_phy if cut_phy > 1e-6 else float("inf")
                    rows.append(dict(
                        grid=nm, cur=grids[nm]["cur"], sector=snm, band=bnd, shift=sh, tech=tnm,
                        q_twh=q_twh, base_mt=base_mt, base_mt_gas=base_mt_gas,
                        cut_avg=cut_avg, cut_phy=cut_phy, cut_phy_gas=cut_phy_gas,
                        dc_m=dc_m, mac_avg=mac_avg, mac_phy=mac_phy,
                        gsh=r["gsh"], ef_fos=fm["ef_fos_th"], f_fos=fm["f_fos"],
                    ))
        return rows

    def summarize_ladder(rows, key_cut, key_mac, lbl):
        tot_q = sum(r["q_twh"] for r in rows)
        tot_b = sum(r["base_mt"] for r in rows)
        tot_c = sum(r[key_cut] for r in rows)
        trap = sum(-r[key_cut] for r in rows if r[key_cut] < 0)
        b_lt0 = sum(r[key_cut] for r in rows if r[key_cut] > 0 and r[key_mac] < 0)
        b_0_100 = sum(r[key_cut] for r in rows if r[key_cut] > 0 and 0 <= r[key_mac] < 100)
        b_100_200 = sum(r[key_cut] for r in rows if r[key_cut] > 0 and 100 <= r[key_mac] < 200)
        b_200_400 = sum(r[key_cut] for r in rows if r[key_cut] > 0 and 200 <= r[key_mac] < 400)
        b_gt400 = sum(r[key_cut] for r in rows if r[key_cut] > 0 and r[key_mac] >= 400)
        net_pos = b_lt0 + b_0_100 + b_100_200 + b_200_400 + b_gt400
        print(f"  {lbl:32s} | Q={tot_q:6.1f} TWh | Base={tot_b:5.2f} | Net={tot_c:+6.2f} | "
              f"<0:{b_lt0:5.2f} | 0-100:{b_0_100:5.2f} | 100-200:{b_100_200:5.2f} | 200-400:{b_200_400:5.2f} | >400:{b_gt400:5.2f} | TRAP:{trap:5.2f} (pos={net_pos:5.2f})")

    eur_grids = ["DE-LU", "FR", "ES", "NL", "IT-N", "BE"]
    print("\n" + "=" * 124)
    print("[3] EUROZONE 6-COUNTRY EUR MACC (DE-LU, FR, ES, NL, IT-N, BE — STRICTLY EUR EX-TAX, ZERO FX POOLING)")
    print("=" * 124)
    r_leg = build_macc_rows(eur_grids, "legacy", "LT_HP75")
    r_pwl = build_macc_rows(eur_grids, "pwl90", "LT_HP75")
    r_wh = build_macc_rows(eur_grids, "pwl90", "LT_HP75_WH40")
    print("\n  MACC Ladder Summary (MtCO2/yr technical potential; + = cut, TRAP = short-run increase):")
    summarize_ladder(r_leg, "cut_avg", "mac_avg", "Legacy (air75+EB20)  AvgCI")
    summarize_ladder(r_leg, "cut_phy", "mac_phy", "Legacy (air75+EB20)  PhysM")
    summarize_ladder(r_pwl, "cut_avg", "mac_avg", "Fix50+pwl90 (air75)  AvgCI")
    summarize_ladder(r_pwl, "cut_phy", "mac_phy", "Fix50+pwl90 (air75)  PhysM")
    summarize_ladder(r_wh,  "cut_avg", "mac_avg", "Fix50+pwl90 (WH40)   AvgCI")
    summarize_ladder(r_wh,  "cut_phy", "mac_phy", "Fix50+pwl90 (WH40)   PhysM")
    print(f"  (Gas-only 224.0 kg/MWh_th check on Fix50+pwl90 air75 PhysM: Base={sum(r['base_mt_gas'] for r in r_pwl):.2f} Mt, Net={sum(r['cut_phy_gas'] for r in r_pwl):+.2f} Mt)")

    print("\n  Top/Full EUR Segment MACC — Fix50 + pwl_90 (air-source LT_HP75 + Steam_EB20), sorted by PhysM EUR/tCO2:")
    print(f"  {'Grid':5s} {'Sector':27s} {'Band':8s} {'Shf':6s} {'Q_fos':>6s} {'BaseMt':>6s} {'Gas%':>5s} {'dAvgMt':>7s} {'dPhyMt':>7s} {'EUR/tA':>7s} {'EUR/tP':>7s} {'M€/yr':>7s} {'Flag'}")
    for r in sorted(r_pwl, key=lambda x: (x["cut_phy"] <= 0, x["mac_phy"])):
        fa = f"{r['mac_avg']:+6.0f}" if r["cut_avg"] > 1e-4 else "  TRAP"
        fp = f"{r['mac_phy']:+6.0f}" if r["cut_phy"] > 1e-4 else "  TRAP"
        flg = "TRAP_PHY" if r["cut_phy"] < -1e-4 else ("NEG_COST" if r["mac_phy"] < 0 else "")
        print(f"  {r['grid']:5s} {r['sector']:27s} {r['band']:8s} {r['shift']:6s} {r['q_twh']:6.2f} {r['base_mt']:6.2f} "
              f"{r['gsh']:4.1f}% {r['cut_avg']:+7.3f} {r['cut_phy']:+7.3f} {fa:>7s} {fp:>7s} {r['dc_m']:+7.1f} {flg}")

    # [4] NON-EUR NATIVE-CURRENCY TABLES & 9-COUNTRY PHYSICAL SUMMARY
    print("\n" + "=" * 124)
    print("[4] NON-EUR NATIVE-CURRENCY EXTENSIONS (DK1=DKK, PL=PLN, SE3=SEK — SEPARATE, ZERO FX POOLING)")
    print("=" * 124)
    all_phys_rows = list(r_pwl)
    for gnm in ("DK1", "PL", "SE3"):
        cur = grids[gnm]["cur"]
        rl = build_macc_rows([gnm], "legacy", "LT_HP75")
        rp = build_macc_rows([gnm], "pwl90", "LT_HP75")
        all_phys_rows.extend(rp)
        print(f"\n  --- {gnm} ({cur} ex-VAT, CAPEX scaled from EUR via ECB 2025 FX={grids[gnm]['fx']:.4f}) ---")
        summarize_ladder(rl, "cut_phy", "mac_phy", f"{gnm} Legacy       PhysM ({cur})")
        summarize_ladder(rp, "cut_phy", "mac_phy", f"{gnm} Fix50+pwl90  PhysM ({cur})")
        for r in sorted(rp, key=lambda x: -x["base_mt"])[:8]:
            fa = f"{r['mac_avg']:+7.0f}" if r["cut_avg"] > 1e-4 else "   TRAP"
            fp = f"{r['mac_phy']:+7.0f}" if r["cut_phy"] > 1e-4 else "   TRAP"
            print(f"    {r['sector']:27s} {r['band']:8s} {r['shift']:6s} Q={r['q_twh']:5.2f}TWh Base={r['base_mt']:5.2f}Mt "
                  f"G={r['gsh']:4.1f}% Avg={r['cut_avg']:+6.3f}({fa}) Phy={r['cut_phy']:+6.3f}({fp}) {cur}/t")

    print("\n  --- 9-COUNTRY COMBINED PHYSICAL-ONLY SUMMARY (NO CURRENCY POOLING; Fix50+pwl90 air75+EB20) ---")
    tot_q9 = sum(r["q_twh"] for r in all_phys_rows)
    tot_b9 = sum(r["base_mt"] for r in all_phys_rows)
    tot_ca9 = sum(r["cut_avg"] for r in all_phys_rows)
    tot_cp9 = sum(r["cut_phy"] for r in all_phys_rows)
    trap_p9 = sum(-r["cut_phy"] for r in all_phys_rows if r["cut_phy"] < 0)
    pos_p9 = sum(r["cut_phy"] for r in all_phys_rows if r["cut_phy"] > 0)
    print(f"  9-country fossil <100C+Steam: Q_fos={tot_q9:.2f} TWh | Base={tot_b9:.2f} MtCO2/yr | "
          f"AvgCI cut={tot_ca9:+.2f} Mt | PhysM net={tot_cp9:+.2f} Mt (pos={pos_p9:.2f} Mt, TRAP={trap_p9:.2f} Mt)")
    print(f"  (6 EUR-only slice: Q_fos={sum(r['q_twh'] for r in r_pwl):.2f} TWh, Base={sum(r['base_mt'] for r in r_pwl):.2f} Mt, "
          f"AvgCI cut={sum(r['cut_avg'] for r in r_pwl):+.2f} Mt, PhysM net={sum(r['cut_phy'] for r in r_pwl):+.2f} Mt)")

    print("\n[5] VERIFICATION FOOTER")
    print(f"  max|rebill-opt| by currency: " + ", ".join(f"{c} {v:.4f}" for c, v in sorted(max_err_by_cur.items())))
    print(f"  max_sim={max_sim_all:.2e} | max_hb_err={max_hb_all:.2e} | total_MILP_lazy_cuts={total_cuts}")
    print("\nDONE SECTOR DECARB MACC")


if __name__ == "__main__":
    main()
