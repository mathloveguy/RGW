"""Netherlands (NL) & Italy (IT-North) 2024-2025 industrial heat-pump, TES & congestion-tariff audit.

Extends P5 to two major European industrial-heat & grid-congestion archetypes (strictly in EUR, ex-VAT):
  - NL (Netherlands): acute grid congestion ('netcongestie') & ATR85/TDTR non-firm transport
    reform; 584 hrs < EUR 0 (650 <= 0, 7.42%); gas+coal+offshore wind+PV (AvgCI 245.7 kg/MWh);
    published 2025 Liander MS (>136-2,000 kW), Belastingdienst Energiebelasting (Schijf 4 EUR 38.68
    vs Schijf 5 zakelijk host-meter EUR 3.21/MWh), TTF + gas EB + EU ETS / NL CO2-heffing baseline.
  - IT-North (Italy): CCGT-dominated manufacturing hub (45.9% gas, 1.4% coal, AvgCI 227.3 kg/MWh,
    0 hrs < EUR 0, 10 == EUR 0.00); published 2025 ARERA/IRETI MTA3 (>500 kW), ADM accise,
    official 2025 ARERA PSV monthly gas average (EUR 38.60/MWh_Hs).
    License discipline: ONLY CC BY 4.0 Energy-Charts /price zones (NL, IT-North) are fetched and
    modeled. Non-CC-BY-4.0 Italian zonal /price endpoints (IT-South, IT-Sicily, IT-Calabria,
    IT-Sardinia, IT-Centre-North) are NOT used; published 2025 GME zonal averages are cited only
    for context with zero synthetic hourly profiles.

Run from repository root:
  python3 projects/industrial-heat/marginal/nl_it_dispatch.py --data /tmp/rgw_heat/nl_it
"""
import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from math import fsum
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from storage import Model, Plant, certify, check  # noqa: E402

AMS = ZoneInfo("Europe/Amsterdam")
ROM = ZoneInfo("Europe/Rome")

# Shared EU industrial gas-boiler basis (HHV consistent: eta_HHV = 0.81 == eta_LHV = 0.90)
GAS_EFF_HHV = 0.81
GAS_EF_TH = 224.0                     # kg CO2/MWh_th
GAS_EF_HHV = GAS_EF_TH * GAS_EFF_HHV  # 181.44 kg CO2/MWh_Hs
EU_ETS_2025_EUR = 73.43               # primary auction avg EUR/tCO2

# --- Netherlands 2025 published rates (EUR, ex-VAT) ---
# Liander MS >136 t/m 2,000 kW (2025 tarievenblad, ex-VAT; fixed vastrecht EUR 36.75/mo cancels in savings)
NL_MS_KW_CONT_MW_YR = 2.2900 * 12 * 1000.0   # EUR 27,480/MW-yr (contracted GTV)
NL_MS_KW_MAX_MW_MO = 3.5700 * 1000.0         # EUR 3,570/MW-mo (monthly max peak; 12 mo = 42,840/MW-yr)
NL_MS_VAR_MWH = 22.60                        # EUR 0.0226/kWh variable transport
# ACM 2025 ATR85 / TDTR (TenneT HS >=110 kV contract applied analogously onto Liander MS): -65% capacity for 15% non-firm curtailment
NL_ATR85_DISC = 0.35
# Belastingdienst 2025 Energiebelasting electricity (ex-VAT)
NL_EB_ELEC_S4 = 38.68   # Schijf 4: 50,001 - 10,000,000 kWh/yr (standalone 1 MW_th ~3.5-4.3 GWh)
NL_EB_ELEC_S5 = 3.21    # Schijf 5 zakelijk (business): >10,000,000 kWh/yr host industrial meter (niet-zakelijk=3.88)
# NL 2025 gas baseline (EUR/MWh_Hs, ex-VAT; 35.17 MJ/m3 = 0.00976944 MWh_Hs/m3)
NL_M3_MWH_HS = 35.17 / 3600.0
NL_TTF_2025 = float(np.mean([48.14, 51.12, 41.85, 35.32, 34.97, 36.48,
                             33.34, 32.34, 31.99, 32.01, 30.57, 27.65]))  # EUR 36.315/MWh_Hs
NL_GAS_GRID_SUP = 4.00                        # indicative industrial gas grid + supply
NL_GAS_EB_S3 = 0.31573 / NL_M3_MWH_HS         # EUR 32.32/MWh_Hs (170k-1M m3/yr)
NL_GAS_EB_S4 = 0.20347 / NL_M3_MWH_HS         # EUR 20.83/MWh_Hs (1M-10M m3/yr marginal; 1 MW_th ~1.11M m3/yr)
NL_GAS_ETS_TAX = EU_ETS_2025_EUR * (GAS_EF_HHV / 1000.0)   # EUR 13.32/MWh_Hs
NL_CO2_HEF_NET = 21.14 * (GAS_EF_HHV / 1000.0)             # EUR 3.84/MWh_Hs (NEa 2025: 87.90 - 66.76)
NL_GAS_NONETS = NL_TTF_2025 + NL_GAS_GRID_SUP + NL_GAS_EB_S4
NL_GAS_NONETS_S3 = NL_TTF_2025 + NL_GAS_GRID_SUP + NL_GAS_EB_S3
NL_GAS_ETS = NL_TTF_2025 + NL_GAS_GRID_SUP + NL_GAS_ETS_TAX + NL_CO2_HEF_NET

# --- Italy 2025 published rates (EUR, ex-VAT) ---
# ARERA / IRETI 2025 MTA3 (>500 kW medium voltage, non-energivori; fixed POD EUR 383/yr cancels)
IT_TRAS_POW_MW_YR = 30.4655 * 1000.0          # EUR 30,465.50/MW-yr (TRAS+DIS quota potenza)
IT_ASOS_POW_MW_YR = 12.4824 * 1000.0          # EUR 12,482.40/MW-yr
IT_ARIM_POW_MW_YR = 1.5600 * 1000.0           # EUR 1,560.00/MW-yr
IT_TOT_POW_MW_YR = IT_TRAS_POW_MW_YR + IT_ASOS_POW_MW_YR + IT_ARIM_POW_MW_YR  # EUR 44,507.90/MW-yr
IT_ASOS_ENE = 41.494                          # EUR/MWh (Q1 2025 IRETI non-energivori)
IT_ARIM_ENE = 5.020                           # EUR/MWh
IT_TRAS_ENE_IND = 10.00                       # indicative TRAS+DIS+UC3/UC6 energy component (EUR/MWh)
IT_ACCISE_M1 = 12.50                          # EUR/MWh first 200 MWh/mo
IT_ACCISE_M2 = 7.50                           # EUR/MWh 200-1,200 MWh/mo (marginal for 0.8 MW)
IT_ACCISE_HOST = 0.00                         # >1.2 GWh/mo flat EUR 4,820/mo cap -> EUR 0.00/MWh marginal (ADM TUA)
IT_ENE_NONCAP = IT_ASOS_ENE + IT_ARIM_ENE + IT_TRAS_ENE_IND + IT_ACCISE_M2  # EUR 64.014/MWh
# Official ARERA 2025 PSV monthly averages (EUR/MWh_Hs)
IT_PSV_2025 = float(np.mean([49.87, 52.91, 42.53, 37.60, 37.66, 39.14,
                             36.68, 35.60, 34.89, 33.05, 32.59, 30.65]))  # EUR 38.5975/MWh_Hs
IT_GAS_ACCISE = 0.012498 / (38.52 / 3600.0)   # EUR 1.17/MWh_Hs (<=1.2M Smc/yr industrial)
IT_GAS_GRID_SUP = 5.00                        # indicative industrial gas grid + supply
IT_GAS_NONETS = IT_PSV_2025 + IT_GAS_GRID_SUP + IT_GAS_ACCISE
IT_GAS_ETS = IT_PSV_2025 + IT_GAS_GRID_SUP + IT_GAS_ACCISE + EU_ETS_2025_EUR * (GAS_EF_HHV / 1000.0)

# Direct net combustion EFs (kg CO2/MWh_el, UBA/ISPRA aligned)
EF_NL = {"Fossil hard coal": 900.0, "Fossil gas": 385.0, "Waste": 300.0, "Others": 300.0}
EF_IT = {"Fossil hard coal": 900.0, "Fossil gas": 385.0, "Fossil coal-derived gas": 800.0,
         "Fossil oil": 700.0, "Waste": 300.0, "Others": 300.0}

HP_CAPEX_EUR = (350_000.0, 550_000.0, 1_120_000.0)
TES_CAPEX_EUR = 50_000.0
WACC, LIFE = 0.07, 15
CRF = WACC * (1.0 + WACC) ** LIFE / ((1.0 + WACC) ** LIFE - 1.0)
ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RETENTION = 0.999


def sha256_prefix(path, n=12):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def lorenz_cop(t_air_c, t_sink_c=90.0, eta_l=0.50, pinch_sink=5.0, pinch_src=5.0):
    t_air_c = np.asarray(t_air_c, float)
    t_h = (t_sink_c + pinch_sink) + 273.15
    t_c = (t_air_c - pinch_src) + 273.15
    return eta_l * t_h / np.maximum(t_h - t_c, 1.0)


def fit_ols_slope(x, y):
    xm, ym = x - x.mean(), y - y.mean()
    den = float(xm @ xm)
    return float((xm @ ym) / den) if den > 1e-12 else 0.0


def load_era5_utc(data_dir, name, target_ts_unix):
    p = os.path.join(data_dir, f"era5_{name}_2024_2025.json")
    d = json.load(open(p))
    assert int(d["utc_offset_seconds"]) == 0
    t_epoch = np.array([
        datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()
        for ts in d["hourly"]["time"]
    ], dtype=float)
    temps = np.array(d["hourly"]["temperature_2m"], dtype=float)
    assert np.all(np.diff(t_epoch) == 3600.0) and np.all(np.isfinite(temps))
    req = np.asarray(target_ts_unix, dtype=float)
    assert req[0] >= t_epoch[0] and req[-1] <= t_epoch[-1]
    return np.interp(req, t_epoch, temps), sha256_prefix(p)


def solve_lp(plant, lin_price, dem_terms=None, no_dis_mask=None, zero_e_mask=None):
    """Exact certified HiGHS LP supporting monthly/annual demand charges & ATR85 outage windows."""
    T = len(lin_price)
    m = Model(plant, T)
    bl = m.blocks
    n_base = 5 * T
    dem_terms = dem_terms or []
    n_d = len(dem_terms)
    n_var = n_base + n_d

    lb = np.r_[m.lb, np.zeros(n_d)]
    ub = np.r_[m.ub, np.full(n_d, max(plant.import_cap * 1.1, 1.0))]
    if no_dis_mask is not None:
        ub[bl["d"][no_dis_mask]] = 0.0
    if zero_e_mask is not None:
        ub[bl["e"][zero_e_mask]] = 0.0

    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price
    cvec[bl["g"]] = plant.gas_price
    for k, (_, rate) in enumerate(dem_terms):
        cvec[n_base + k] = rate

    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsr()
    b_eq = m.b
    rr, cc, vv = [], [], []
    row = 0
    for k, (msk, _) in enumerate(dem_terms):
        for t in np.where(msk)[0]:
            rr.extend([row, row]); cc.extend([int(bl["e"][t]), n_base + k]); vv.extend([1.0, -1.0]); row += 1
    A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsr() if row > 0 else None
    b_ub = np.zeros(row) if row > 0 else None

    for opts in ({}, dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)):
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                      bounds=np.c_[lb, ub], method="highs", options=opts)
        if res.status == 2:
            return None
        if res.status != 0:
            raise RuntimeError(f"HiGHS failed: {res.message}")
        z = None if A_ub is None else res.ineqlin.marginals
        cert = certify(cvec, A_eq, b_eq, lb, ub, res.x, res.eqlin.marginals, A_ub, b_ub, z)
        if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
            break
    check(cert, abs(cert["primal"]), tol=1e-5)

    x = res.x
    e, g, c_arr, d_arr, s_arr = (x[bl[k]] for k in ("e", "g", "c", "d", "s"))
    max_sim = float(np.max(np.minimum(c_arr, d_arr)))
    assert max_sim < 1e-6, f"Simultaneous TES cycling: {max_sim}"
    hb = float(np.max(np.abs(m.cop * e + plant.gas_eff * g - c_arr + d_arr - plant.demand)))
    assert hb < 1e-6, f"Heat balance residual {hb}"
    sb = float(np.max(np.abs(s_arr - plant.retention * np.roll(s_arr, 1) - plant.eta_c * c_arr + d_arr / plant.eta_d)))
    assert sb < 1e-6, f"Storage balance residual {sb}"

    rebill = fsum(lin_price * e) + fsum(np.full(T, plant.gas_price) * g)
    pks = []
    for msk, rate in dem_terms:
        pk = float(e[msk].max()) if np.any(msk) else 0.0
        pks.append(pk)
        rebill += rate * pk
    abs_err = abs(rebill - cert["primal"])
    rel_err = abs_err / max(1.0, abs(cert["primal"]))
    assert rel_err < 1e-5, f"Re-bill mismatch: {rebill:.2f} vs {cert['primal']:.2f}"

    return dict(
        cost=float(cert["primal"]), rebill=rebill, abs_err=abs_err, rel_err=rel_err,
        gap=float(cert["gap"]), max_sim=max_sim, hb=hb, sb=sb,
        e=e, g=g, c=c_arr, d=d_arr, s=s_arr, pks=pks,
        elec_mwh=float(e.sum()), gas_mwh=float(g.sum()), peak_mw=float(e.max()),
    )


def solve_milp_check(plant, lin_price):
    T = len(lin_price)
    m = Model(plant, T)
    bl = m.blocks
    neg = np.where(lin_price <= 0.0)[0]
    n_bin = len(neg)
    n_var = 5 * T + n_bin
    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price
    cvec[bl["g"]] = plant.gas_price
    lb = np.r_[m.lb, np.zeros(n_bin)]
    ub = np.r_[m.ub, np.ones(n_bin)]
    integ = np.r_[np.zeros(5 * T), np.ones(n_bin)]
    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsc()
    M_val = max(plant.charge, plant.discharge)
    rr, cc, vv, bup = [], [], [], []
    row = 0
    for k, t in enumerate(neg):
        rr.extend([row, row]); cc.extend([int(bl["c"][t]), 5 * T + k]); vv.extend([1.0, -M_val]); bup.append(0.0); row += 1
        rr.extend([row, row]); cc.extend([int(bl["d"][t]), 5 * T + k]); vv.extend([1.0, M_val]); bup.append(M_val); row += 1
    constraints = [LinearConstraint(A_eq, m.b, m.b)]
    if n_bin > 0:
        constraints.append(LinearConstraint(coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsc(), -np.inf, np.array(bup)))
    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=constraints, options={"mip_rel_gap": 1e-6})
    if not res.success:
        raise RuntimeError(res.message)
    return float(res.fun), float(np.max(np.minimum(res.x[bl["c"]], res.x[bl["d"]]))), n_bin, float(res.x[bl["d"]][neg].sum())


def load_country(data_dir, tag, p_fn, pp_fn, cbp_fn, p24_fn, tz, ef_map):
    p_path = os.path.join(data_dir, p_fn)
    pp_path = os.path.join(data_dir, pp_fn)
    cb_path = os.path.join(data_dir, cbp_fn)
    p24_path = os.path.join(data_dir, p24_fn)

    pr = json.load(open(p_path))
    assert "CC BY 4.0" in str(pr.get("license_info", "")), f"{tag}: non-CC-BY-4.0 /price!"
    cut = int(datetime(2025, 9, 30, 22, 0, tzinfo=timezone.utc).timestamp())
    pb, q4_map = defaultdict(list), {}
    for u, v in zip(pr["unix_seconds"], pr["price"]):
        dt = datetime.fromtimestamp(int(u), timezone.utc)
        if dt.astimezone(tz).year == 2025 and v is not None:
            pb[int(u) // 3600 * 3600].append(float(v))
            if int(u) >= cut:
                q4_map[int(u)] = float(v)
    hs = sorted(pb)
    assert len(hs) == 8760, f"{tag}: expected 8760 hrs, got {len(hs)}"
    assert len(q4_map) == 8836, f"{tag}: expected 8836 Q4 15m, got {len(q4_map)}"
    price = np.array([np.mean(pb[h]) for h in hs], dtype=float)
    q4_ts = sorted(q4_map)
    q4_15 = np.array([q4_map[t] for t in q4_ts], dtype=float)
    dt_utc = [datetime.fromtimestamp(h, timezone.utc) for h in hs]
    dt_loc = [d.astimezone(tz) for d in dt_utc]

    p24 = json.load(open(p24_path))
    assert "CC BY 4.0" in str(p24.get("license_info", ""))
    b24 = defaultdict(list)
    for u, v in zip(p24["unix_seconds"], p24["price"]):
        dt = datetime.fromtimestamp(int(u), timezone.utc)
        if dt.astimezone(tz).year == 2024 and v is not None:
            b24[int(u) // 3600 * 3600].append(float(v))
    hs24 = sorted(b24)
    assert len(hs24) == 8784
    y24_price = np.array([np.mean(b24[h]) for h in hs24], dtype=float)

    pp = json.load(open(pp_path))
    pts = np.array(pp["unix_seconds"], dtype=np.int64)
    hidx = defaultdict(list)
    for i, u in enumerate(pts):
        hidx[int(u) // 3600 * 3600].append(i)
    raw = {x["name"]: np.array([np.nan if v is None else float(v) for v in x["data"]], dtype=float)
           for x in pp["production_types"]}

    def hser(name):
        a = raw[name]
        return np.array([np.nanmean(a[hidx[h]]) if h in hidx and np.any(np.isfinite(a[hidx[h]])) else np.nan for h in hs])

    skip = {"Load", "Residual load", "Cross border electricity trading",
            "Hydro pumped storage consumption", "Battery Consumption",
            "Renewable share of load", "Renewable share of generation"}
    gen = {k: np.nan_to_num(hser(k), nan=0.0) for k in raw if k not in skip}
    tot_gen = sum(gen.values())
    load = hser("Load")
    xb = hser("Cross border electricity trading")
    wnd = gen.get("Wind onshore", 0.0) + gen.get("Wind offshore", 0.0)
    sol = gen.get("Solar", 0.0)
    nl = load - wnd - sol
    co2_rate = sum(gen[k] * ef for k, ef in ef_map.items() if k in gen)
    co2_no_oth = co2_rate - gen.get("Others", 0.0) * ef_map.get("Others", 0.0)
    fos_keys = [k for k in ef_map if k in gen and k not in ("Waste", "Others")]
    fos = sum(gen[k] for k in fos_keys)
    valid = np.isfinite(load) & (load > 5000.0) & np.isfinite(xb)

    cb = json.load(open(cb_path))
    cts = np.array(cb["unix_seconds"], dtype=np.int64)
    cidx = defaultdict(list)
    for i, u in enumerate(cts):
        cidx[int(u) // 3600 * 3600].append(i)
    cbpf = {}
    for x in cb["countries"]:
        arr = np.array([np.nan if v is None else float(v) * 1000.0 for v in x["data"]], dtype=float)
        cbpf[x["name"]] = np.array([np.nanmean(arr[cidx[h]]) if h in cidx and np.any(np.isfinite(arr[cidx[h]])) else np.nan for h in hs])
    cb_sum = cbpf["sum"]
    ok_cb = np.isfinite(cb_sum) & np.isfinite(xb)
    r_cb_pos = float(np.corrcoef(cb_sum[ok_cb], xb[ok_cb])[0, 1])
    cb_sign = 1.0 if r_cb_pos >= 0 else -1.0
    cbpf_corr = abs(r_cb_pos)

    return dict(
        tag=tag, hs=hs, dt_utc=dt_utc, dt_loc=dt_loc, price=price,
        cut=cut, q4_15=q4_15, y24_price=y24_price,
        gen=gen, tot_gen=tot_gen, load=load, nl=nl, xb=xb, wnd=wnd, sol=sol,
        co2_rate=co2_rate, co2_no_oth=co2_no_oth, fos=fos, valid=valid,
        cbpf={k: np.nan_to_num(v * cb_sign) for k, v in cbpf.items()},
        cbpf_sign=cb_sign, cbpf_corr=cbpf_corr,
        shas={k: sha256_prefix(v) for k, v in dict(price25=p_path, pp25=pp_path, cbpf25=cb_path, price24=p24_path).items()},
    )


def build_mefs(ds, bins, shift_h=0):
    T = 8760
    p = ds["price"]
    co2 = ds["co2_rate"].copy()
    fos = ds["fos"].copy()
    nl = ds["nl"].copy()
    hc = ds["gen"].get("Fossil hard coal", np.zeros(T)).copy()
    gas = ds["gen"].get("Fossil gas", np.zeros(T)).copy()
    xb = ds["xb"].copy()
    valid = ds["valid"].copy()
    if shift_h != 0:
        co2, fos, nl, hc, gas, xb, valid = (np.roll(a, shift_h) for a in (co2, fos, nl, hc, gas, xb, valid))
    avg_ci = float(ds["co2_rate"].sum() / ds["tot_gen"].sum())
    avg_no_oth = float(ds["co2_no_oth"].sum() / ds["tot_gen"].sum())
    vd = valid[1:] & valid[:-1]
    dco2, dfos, dnl, dhc, dgas, dxb = (np.diff(a) for a in (co2, fos, nl, hc, gas, xb))
    dp = p[1:]
    f_pb, nl_pb = np.zeros(T), np.zeros(T)
    rows = []
    for lbl, fn in bins:
        md = fn(dp) & vd
        ml = fn(p)
        if md.sum() >= 15:
            sf = fit_ols_slope(dfos[md], dco2[md])
            sn = fit_ols_slope(dnl[md], dco2[md])
            dh, dg, dx = fit_ols_slope(dnl[md], dhc[md]), fit_ols_slope(dnl[md], dgas[md]), fit_ols_slope(dnl[md], dxb[md])
        else:
            sf, sn = avg_ci, 0.0
            dh = dg = dx = 0.0
        f_pb[ml] = sf
        nl_pb[ml] = sn
        rows.append(dict(label=lbl, n=int(md.sum()), s_fos=sf, s_nl=sn, dHC=dh, dGas=dg, dXB=dx))
    neg_le0 = p <= 0.0
    mefs = dict(
        AvgCI=np.full(T, avg_ci),
        Foss=f_pb,
        NL=nl_pb,
        CurtP0=np.where(neg_le0, 0.0, f_pb),
        CurtNL=np.where(neg_le0, 0.0, nl_pb),
    )
    return mefs, rows, avg_ci, avg_no_oth


def score(res, mefs, gas_ef=GAS_EF_HHV):
    return {k: (fsum(v * res["e"]) + gas_ef * res["g"].sum()) / 1000.0 for k, v in mefs.items()}


def run_audit(data_dir):
    print("=" * 106)
    print("NETHERLANDS (NL) & ITALY (IT-North) 2024-2025 INDUSTRIAL HEAT-PUMP, TES & CONGESTION AUDIT (EUR ex-VAT)")
    print("=" * 106)

    nl_bins = [("<= 0", lambda x: x <= 0), ("(0, 50]", lambda x: (x > 0) & (x <= 50)),
               ("(50, 100]", lambda x: (x > 50) & (x <= 100)), ("(100, 150]", lambda x: (x > 100) & (x <= 150)),
               ("> 150", lambda x: x > 150)]
    it_bins = [("<= 0", lambda x: x <= 0), ("(0, 60]", lambda x: (x > 0) & (x <= 60)),
               ("(60, 120]", lambda x: (x > 60) & (x <= 120)), ("(120, 180]", lambda x: (x > 120) & (x <= 180)),
               ("> 180", lambda x: x > 180)]

    nl = load_country(data_dir, "NL", "ec_nl_price_2025.json", "ec_nl_power_2025.json",
                      "ec_nl_cbpf_2025.json", "ec_nl_price_2024.json", AMS, EF_NL)
    it = load_country(data_dir, "IT-North", "ec_itn_price_2025.json", "ec_it_power_2025.json",
                      "ec_it_cbpf_2025.json", "ec_itn_price_2024.json", ROM, EF_IT)

    nl_mefs, nl_rows, nl_avg, nl_no_oth = build_mefs(nl, nl_bins)
    it_mefs, it_rows, it_avg, it_no_oth = build_mefs(it, it_bins)

    print("\n[0] Data provenance & completeness (CC BY 4.0 /price only; SHA-256 prefixes)")
    print(f"  NL      : {nl['shas']} | mean=EUR {nl['price'].mean():.2f}, min={nl['price'].min():.2f}, max={nl['price'].max():.2f} | "
          f"<0: {(nl['price']<0).sum()} ({100*(nl['price']<0).mean():.2f}%), <=0: {(nl['price']<=0).sum()} ({100*(nl['price']<=0).mean():.2f}%) | "
          f"CBPF r={nl['cbpf_corr']:.5f} (sign={nl['cbpf_sign']:+.0f})")
    print(f"  IT-North: {it['shas']} | mean=EUR {it['price'].mean():.2f}, min={it['price'].min():.2f}, max={it['price'].max():.2f} | "
          f"<0: {(it['price']<0).sum()}, <=0: {(it['price']<=0).sum()} ({100*(it['price']<=0).mean():.2f}%) | "
          f"CBPF r={it['cbpf_corr']:.5f} (sign={it['cbpf_sign']:+.0f})")

    print("\n[1] 2025 ERA5 ambient temperatures & Lorenz-Carnot COP (eta_L=0.50, 5K pinches)")
    ts_nl = [d.timestamp() for d in nl["dt_utc"]]
    ts_it = [d.timestamp() for d in it["dt_utc"]]
    era5 = {}
    for city, ts_u in [("nl_rotterdam", ts_nl), ("nl_eindhoven", ts_nl),
                       ("it_milan", ts_it), ("it_bari", ts_it), ("it_palermo", ts_it)]:
        t, sh = load_era5_utc(data_dir, city, ts_u)
        c60, c75, c90 = lorenz_cop(t, 60.0), lorenz_cop(t, 75.0), lorenz_cop(t, 90.0)
        era5[city] = (t, c60, c75, c90)
        print(f"  {city:<14} (sha={sh}): T={t.min():5.1f}..{t.max():4.1f} C (mean {t.mean():4.1f}) | "
              f"60C={c60.mean():.3f}  75C={c75.mean():.3f}  90C={c90.mean():.3f} (min {c90.min():.3f})")

    print(f"\n[2] 2025 Empirical OLS-with-intercept MEFs (kg CO2/MWh_el)")
    print(f"  NL (AvgCI={nl_avg:.1f}, excl.Others={nl_no_oth:.1f}, XB={nl['xb'].sum()/1e6:+.2f} TWh net import):")
    for r in nl_rows:
        print(f"    {r['label']:<11} n={r['n']:4d} dCO2/dF={r['s_fos']:5.1f} dCO2/dNL={r['s_nl']:5.1f} "
              f"dHC={r['dHC']:5.2f} dGas={r['dGas']:5.2f} dXB={r['dXB']:5.2f}")
    vd_nl = nl["valid"][1:] & nl["valid"][:-1]
    m0_nl = (nl["price"][1:] <= 0.0) & vd_nl
    dnl_nl = np.diff(nl["nl"])
    print("    NL CBPF d(flow)/dNL at <=EUR 0: " + ", ".join(
        f"{k}={fit_ols_slope(dnl_nl[m0_nl], np.diff(v)[m0_nl]):+.2f}"
        for k, v in nl["cbpf"].items() if k != "sum"))
    print(f"  IT national PP (AvgCI={it_avg:.1f}, excl.Others={it_no_oth:.1f}, XB={it['xb'].sum()/1e6:+.2f} TWh net import):")
    for r in it_rows:
        print(f"    {r['label']:<11} n={r['n']:4d} dCO2/dF={r['s_fos']:5.1f} dCO2/dNL={r['s_nl']:5.1f} "
              f"dHC={r['dHC']:5.2f} dGas={r['dGas']:5.2f} dXB={r['dXB']:5.2f}")

    # [3] NETHERLANDS ALL-ELECTRIC
    print("\n" + "-" * 106)
    print("[3] NETHERLANDS (NL) ALL-ELECTRIC AUDIT (Liander MS 2025, EB Schijf 4 vs 5, ATR85, top200_nl)")
    print("-" * 106)
    nl_mo = np.array([d.month for d in nl["dt_loc"]])
    all_h = np.ones(8760, dtype=bool)
    pos_h_nl = nl["price"] > 0.0
    nl_sc200 = np.zeros(8760, dtype=bool)
    nl_sc200[np.argsort(nl["nl"])[-200:]] = True
    nl_atr_curt = np.zeros(8760, dtype=bool)
    nl_atr_curt[np.argsort(nl["nl"])[-1314:]] = True
    padded = np.r_[0, nl_atr_curt.astype(int), 0]
    runs = np.where(np.diff(padded) == -1)[0] - np.where(np.diff(padded) == 1)[0]
    print(f"  ATR85 top-15% NL outage windows: n={nl_atr_curt.sum()} hrs, num_blocks={len(runs)}, max_consecutive={runs.max()} hrs")

    def run_nl_block(label, cop_val, cap_mw, tes_mwh):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (8760,))
        min_cap = float(np.max(1.0 / cop_arr))
        base_e = 1.0 / cop_arr
        p0 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw), store=0.0)
        p1 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw),
                   store=tes_mwh, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        sp = nl["price"]
        mo_terms = [(all_h, NL_MS_KW_CONT_MW_YR)] + [(nl_mo == m, NL_MS_KW_MAX_MW_MO) for m in range(1, 13)]
        mo_terms_pos = [(pos_h_nl, NL_MS_KW_CONT_MW_YR)] + [(pos_h_nl & (nl_mo == m), NL_MS_KW_MAX_MW_MO) for m in range(1, 13)]
        ref_ms_net = (fsum(NL_MS_VAR_MWH * base_e)
                      + NL_MS_KW_CONT_MW_YR * float(base_e.max())
                      + sum(NL_MS_KW_MAX_MW_MO * float(base_e[nl_mo == m].max()) for m in range(1, 13)))
        top200_r = ref_ms_net / float(base_e[nl_sc200].max())
        st_lin = np.full(8760, float(sp.mean())) + NL_MS_VAR_MWH + NL_EB_ELEC_S4
        dcap_th = max(0.0, cap_mw - min_cap) * float(cop_arr.mean())
        clo = dcap_th * HP_CAPEX_EUR[0] + tes_mwh * TES_CAPEX_EUR
        chi = dcap_th * HP_CAPEX_EUR[2] + tes_mwh * TES_CAPEX_EUR
        print(f"\n  --- NL {label} (min_cap={min_cap:.3f} MW_e, ref MS net=EUR {ref_ms_net:,.0f}/yr, top200=EUR {top200_r:,.0f}/MW-yr) ---")
        print(f"  {'Tariff':<22} {'Bill EUR':>10} {'Saved EUR':>10} {'Save%':>6} {'Pk':>5} "
              f"{'AvgCI':>7} {'Foss':>7} {'CurtP0':>7} {'CurtNL':>7} {'Paybk':>9}")
        cases = [
            ("spot_only", sp, [], sp <= 0.0),
            ("spot+eb_s5 (host)", sp + NL_EB_ELEC_S5, [], (sp + NL_EB_ELEC_S5) <= 0.0),
            ("spot+eb_s4 (std)", sp + NL_EB_ELEC_S4, [], (sp + NL_EB_ELEC_S4) <= 0.0),
            ("liander_ms_s4 (act)", sp + NL_MS_VAR_MWH + NL_EB_ELEC_S4, mo_terms,
             (sp + NL_MS_VAR_MWH + NL_EB_ELEC_S4) <= 0.0),
            ("liander_ms_s5 (host)", sp + NL_MS_VAR_MWH + NL_EB_ELEC_S5, mo_terms,
             (sp + NL_MS_VAR_MWH + NL_EB_ELEC_S5) <= 0.0),
            ("ms_s5_neg_exempt", sp + np.where(sp <= 0.0, 0.0, NL_MS_VAR_MWH) + NL_EB_ELEC_S5,
             mo_terms_pos, (sp + NL_EB_ELEC_S5) <= 0.0),
            ("top200_nl_s4 (rn)", sp + NL_EB_ELEC_S4, [(nl_sc200, top200_r)],
             (sp + NL_EB_ELEC_S4 <= 0.0) & (~nl_sc200)),
            ("top200_nl_s5 (rn)", sp + NL_EB_ELEC_S5, [(nl_sc200, top200_r)],
             (sp + NL_EB_ELEC_S5 <= 0.0) & (~nl_sc200)),
            ("static_spot+ms_s4", st_lin, mo_terms, np.zeros(8760, dtype=bool)),
        ]
        max_reb = 0.0
        for name, lp, dl, nd in cases:
            r0 = solve_lp(p0, lp, dl, nd)
            r1 = solve_lp(p1, lp, dl, nd)
            max_reb = max(max_reb, r0["abs_err"], r1["abs_err"])
            c0, c1 = score(r0, nl_mefs), score(r1, nl_mefs)
            sav = r0["cost"] - r1["cost"]
            pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
            pb = f"{clo/sav:.1f}-{chi/sav:.1f}" if sav > 1.0 else "n/a"
            print(f"  {name:<22} {r1['cost']:10,.0f} {sav:10,.0f} {100*sav/max(r0['cost'],1):5.1f}% "
                  f"{r1['peak_mw']:4.2f} {pct('AvgCI'):+6.2f}% {pct('Foss'):+6.2f}% "
                  f"{pct('CurtP0'):+6.2f}% {pct('CurtNL'):+6.2f}% {pb:>9}")
        r_atr = solve_lp(p1, sp + NL_MS_VAR_MWH + NL_EB_ELEC_S5,
                         [(all_h, NL_MS_KW_CONT_MW_YR * NL_ATR85_DISC)] + [(nl_mo == m, NL_MS_KW_MAX_MW_MO * NL_ATR85_DISC) for m in range(1, 13)],
                         (sp + NL_MS_VAR_MWH + NL_EB_ELEC_S5) <= 0.0, zero_e_mask=nl_atr_curt)
        print(f"    [check] max re-bill err = EUR {max_reb:.4f}/yr | all-electric ATR85 feasible = {r_atr is not None}")

    run_nl_block("Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0)
    run_nl_block("Const COP=2.5, 0.8/12", 2.5, 0.8, 12.0)
    run_nl_block("Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0)
    run_nl_block("Rotterdam ERA5 90C, 0.8/8", era5["nl_rotterdam"][3], 0.8, 8.0)
    run_nl_block("Rotterdam ERA5 75C, 0.8/8", era5["nl_rotterdam"][2], 0.8, 8.0)
    run_nl_block("Eindhoven ERA5 90C, 0.8/8", era5["nl_eindhoven"][3], 0.8, 8.0)

    # [4] ITALY IT-North ALL-ELECTRIC
    print("\n" + "-" * 106)
    print("[4] ITALY (IT-North, CC BY 4.0) ALL-ELECTRIC AUDIT (ARERA/IRETI MTA3 2025, ADM accise, top200_nl)")
    print("-" * 106)
    it_sc200 = np.zeros(8760, dtype=bool)
    it_sc200[np.argsort(it["nl"])[-200:]] = True
    it_ene_host = IT_ASOS_ENE + IT_ARIM_ENE + IT_TRAS_ENE_IND + IT_ACCISE_HOST

    def run_it_block(label, cop_val, cap_mw, tes_mwh):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (8760,))
        min_cap = float(np.max(1.0 / cop_arr))
        base_e = 1.0 / cop_arr
        p0 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw), store=0.0)
        p1 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw),
                   store=tes_mwh, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        sp = it["price"]
        acc_fixed_yr = 12 * 200.0 * (IT_ACCISE_M1 - IT_ACCISE_M2)
        ref_mta3 = fsum((IT_ASOS_ENE + IT_ARIM_ENE + IT_TRAS_ENE_IND) * base_e) + IT_TOT_POW_MW_YR * float(base_e.max())
        top200_r = ref_mta3 / float(base_e[it_sc200].max())
        st_lin = np.full(8760, float(sp.mean())) + IT_ENE_NONCAP
        dcap_th = max(0.0, cap_mw - min_cap) * float(cop_arr.mean())
        clo = dcap_th * HP_CAPEX_EUR[0] + tes_mwh * TES_CAPEX_EUR
        chi = dcap_th * HP_CAPEX_EUR[2] + tes_mwh * TES_CAPEX_EUR
        print(f"\n  --- IT-North {label} (min_cap={min_cap:.3f} MW_e, ref MTA3=EUR {ref_mta3:,.0f}/yr, top200=EUR {top200_r:,.0f}/MW-yr) ---")
        print(f"  {'Tariff':<22} {'Bill EUR':>10} {'Saved EUR':>10} {'Save%':>6} {'Pk':>5} "
              f"{'AvgCI':>7} {'Foss':>7} {'CurtP0':>7} {'CurtNL':>7} {'Paybk':>9}")
        cases = [
            ("mgp_only", sp, [], sp <= 0.0, 0.0),
            ("mta3_std (act)", sp + IT_ENE_NONCAP, [(all_h, IT_TOT_POW_MW_YR)],
             (sp + IT_ENE_NONCAP) <= 0.0, acc_fixed_yr),
            ("mta3_host (>1.2GWh)", sp + it_ene_host, [(all_h, IT_TOT_POW_MW_YR)],
             (sp + it_ene_host) <= 0.0, 0.0),
            ("top200_nl_std (rn)", sp + IT_ACCISE_M2, [(it_sc200, top200_r)],
             (sp + IT_ACCISE_M2 <= 0.0) & (~it_sc200), acc_fixed_yr),
            ("top200_nl_host (rn)", sp + IT_ACCISE_HOST, [(it_sc200, top200_r)],
             (sp + IT_ACCISE_HOST <= 0.0) & (~it_sc200), 0.0),
            ("static_pun+mta3", st_lin, [(all_h, IT_TOT_POW_MW_YR)], np.zeros(8760, dtype=bool), acc_fixed_yr),
        ]
        max_reb = 0.0
        for name, lp, dl, nd, fx in cases:
            r0 = solve_lp(p0, lp, dl, nd)
            r1 = solve_lp(p1, lp, dl, nd)
            max_reb = max(max_reb, r0["abs_err"], r1["abs_err"])
            c0, c1 = score(r0, it_mefs), score(r1, it_mefs)
            sav = r0["cost"] - r1["cost"]
            pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
            pb = f"{clo/sav:.1f}-{chi/sav:.1f}" if sav > 1.0 else "n/a"
            print(f"  {name:<22} {r1['cost']+fx:10,.0f} {sav:10,.0f} {100*sav/max(r0['cost']+fx,1):5.1f}% "
                  f"{r1['peak_mw']:4.2f} {pct('AvgCI'):+6.2f}% {pct('Foss'):+6.2f}% "
                  f"{pct('CurtP0'):+6.2f}% {pct('CurtNL'):+6.2f}% {pb:>9}")
        print(f"    [check] max re-bill err = EUR {max_reb:.4f}/yr (fixed EUR 12k/yr accisa tier-1 cancels in sav)")

    run_it_block("Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0)
    run_it_block("Const COP=2.5, 0.8/12", 2.5, 0.8, 12.0)
    run_it_block("Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0)
    run_it_block("Milan ERA5 90C, 0.8/8", era5["it_milan"][3], 0.8, 8.0)
    run_it_block("Milan ERA5 75C, 0.8/8", era5["it_milan"][2], 0.8, 8.0)
    run_it_block("Bari ERA5 90C (S ref)", era5["it_bari"][3], 0.8, 8.0)
    run_it_block("Palermo 90C (SI ref)", era5["it_palermo"][3], 0.8, 8.0)

    # [5] Q4 2025 15-MIN VS HOURLY, MILP, 2024 VS 2025, +-1H ROBUSTNESS
    print("\n" + "-" * 106)
    print("[5] Q4 2025 15-MIN VS HOURLY, EXACT HiGHS MILP, 2024 REPLICATION & +-1h ROBUSTNESS")
    print("-" * 106)
    p0_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                 eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    dt = 0.25
    p15_0 = Plant(demand=dt, cop=2.5, import_cap=0.8 * dt, store=0.0)
    p15_1 = Plant(demand=dt, cop=2.5, import_cap=0.8 * dt, store=8.0, charge=dt, discharge=dt,
                  eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION ** dt)
    for ds in (nl, it):
        hm = np.array([h >= ds["cut"] for h in ds["hs"]])
        s15 = solve_lp(p15_0, ds["q4_15"], no_dis_mask=(ds["q4_15"] <= 0))["cost"] - \
              solve_lp(p15_1, ds["q4_15"], no_dis_mask=(ds["q4_15"] <= 0))["cost"]
        sh = solve_lp(p0_c, ds["price"][hm], no_dis_mask=(ds["price"][hm] <= 0))["cost"] - \
             solve_lp(p1_c, ds["price"][hm], no_dis_mask=(ds["price"][hm] <= 0))["cost"]
        print(f"  {ds['tag']:<8} Q4 2025 15-min (8,836): sav EUR {s15:,.0f} vs 1h EUR {sh:,.0f} | diff={100*(s15-sh)/max(sh,1):+.2f}%")

    for ds in (nl, it):
        mm = Model(p1_c, 8760)
        res_u = linprog(mm.cost_vector(ds["price"]), A_eq=mm.A, b_eq=mm.b, bounds=np.c_[mm.lb, mm.ub], method="highs")
        sim_u = float(np.max(np.minimum(res_u.x[mm.blocks["c"]], res_u.x[mm.blocks["d"]])))
        rg = solve_lp(p1_c, ds["price"], no_dis_mask=(ds["price"] <= 0.0))
        mo, ms, nb, nd = solve_milp_check(p1_c, ds["price"])
        print(f"  MILP {ds['tag']:<8}: unguard EUR {res_u.fun:,.2f} (sim={sim_u:.2f}) | guard EUR {rg['cost']:,.2f} (sim={rg['max_sim']:.1e}) | "
              f"MILP({nb} bin) EUR {mo:,.2f} (sim={ms:.1e}, neg_dis={nd:.1f}) | diff={rg['cost']-mo:+.2f}")

    for ds, mf in [(nl, nl_mefs), (it, it_mefs)]:
        p24 = ds["y24_price"]
        r0 = solve_lp(p0_c, p24, no_dis_mask=(p24 <= 0.0))
        r1 = solve_lp(p1_c, p24, no_dis_mask=(p24 <= 0.0))
        neg24 = p24 <= 0.0
        sf = float(np.median(mf["Foss"]))
        c0 = fsum(np.where(neg24, 0.0, sf) * r0["e"]); c1 = fsum(np.where(neg24, 0.0, sf) * r1["e"])
        print(f"  2024 {ds['tag']:<8} (8,784 h, <0={(p24<0).sum()}, <=0={neg24.sum()}, mean={p24.mean():.2f}): "
              f"sav EUR {r0['cost']-r1['cost']:,.0f}, CurtP0_proxy={100*(c1-c0)/c0:+.2f}%")

    print("  MEF ±1h clock-shift robustness (wholesale, 0.8/8, Const COP=2.5):")
    for ds, bins in [(nl, nl_bins), (it, it_bins)]:
        r0 = solve_lp(p0_c, ds["price"], no_dis_mask=(ds["price"] <= 0.0))
        r1 = solve_lp(p1_c, ds["price"], no_dis_mask=(ds["price"] <= 0.0))
        line = []
        for sh_h in (-1, 0, +1):
            ms, *_ = build_mefs(ds, bins, shift_h=sh_h)
            c0, c1 = score(r0, ms), score(r1, ms)
            line.append(f"{sh_h:+d}h: CurtP0={100*(c1['CurtP0']-c0['CurtP0'])/c0['CurtP0']:+.2f}%/CurtNL={100*(c1['CurtNL']-c0['CurtNL'])/c0['CurtNL']:+.2f}%")
        print(f"    {ds['tag']:<8}: " + " | ".join(line))

    # [6] HYBRID GAS-BOILER DISPLACEMENT & COP_be
    print("\n" + "-" * 106)
    print("[6] HYBRID HP+TES VS 100% GAS BOILER (eta_HHV=0.81 [=0.90 LHV], 224.0 kg CO2/MWh_th)")
    print("-" * 106)
    g_co2_base = 8760.0 * GAS_EF_TH / 1000.0
    print(f"  NL COP_be: AvgCI={nl_avg/GAS_EF_TH:.2f}, Foss={np.min(nl_mefs['Foss'])/GAS_EF_TH:.2f}-{np.max(nl_mefs['Foss'])/GAS_EF_TH:.2f}, "
          f"NL={np.min(nl_mefs['NL'])/GAS_EF_TH:.2f}-{np.max(nl_mefs['NL'])/GAS_EF_TH:.2f}")
    print(f"  IT COP_be: AvgCI={it_avg/GAS_EF_TH:.2f}, Foss={np.min(it_mefs['Foss'])/GAS_EF_TH:.2f}-{np.max(it_mefs['Foss'])/GAS_EF_TH:.2f}, "
          f"NL={np.min(it_mefs['NL'])/GAS_EF_TH:.2f}-{np.max(it_mefs['NL'])/GAS_EF_TH:.2f}")

    nl_gb_ne = 8760.0 * NL_GAS_NONETS / GAS_EFF_HHV
    nl_gb_s3 = 8760.0 * NL_GAS_NONETS_S3 / GAS_EFF_HHV
    nl_gb_ets = 8760.0 * NL_GAS_ETS / GAS_EFF_HHV
    print(f"\n  NL Gas Boiler: Non-ETS(S4) EUR {NL_GAS_NONETS/GAS_EFF_HHV:.2f}/MWh_th ({nl_gb_ne:,.0f}/yr) | "
          f"Non-ETS(S3) {NL_GAS_NONETS_S3/GAS_EFF_HHV:.2f}/MWh_th | ETS+CO2hef {NL_GAS_ETS/GAS_EFF_HHV:.2f}/MWh_th ({nl_gb_ets:,.0f}/yr)")
    for lbl, cop_arr, gp, bcost, tn in [
        ("Rotterdam 90C", era5["nl_rotterdam"][3], NL_GAS_NONETS, nl_gb_ne, "ms_s4"),
        ("Rotterdam 90C", era5["nl_rotterdam"][3], NL_GAS_NONETS, nl_gb_ne, "atr85_s4"),
        ("Rotterdam 90C", era5["nl_rotterdam"][3], NL_GAS_NONETS, nl_gb_ne, "atr85_s5"),
        ("Rotterdam 90C", era5["nl_rotterdam"][3], NL_GAS_NONETS, nl_gb_ne, "top200_s5"),
        ("Rotterdam 90C S3", era5["nl_rotterdam"][3], NL_GAS_NONETS_S3, nl_gb_s3, "atr85_s4"),
        ("Rotterdam 90C ETS", era5["nl_rotterdam"][3], NL_GAS_ETS, nl_gb_ets, "atr85_s5"),
        ("Rotterdam 90C ETS", era5["nl_rotterdam"][3], NL_GAS_ETS, nl_gb_ets, "top200_s5"),
        ("Rotterdam 60C", era5["nl_rotterdam"][1], NL_GAS_NONETS, nl_gb_ne, "atr85_s5"),
        ("Waste-Heat 3.5", np.full(8760, 3.5), NL_GAS_NONETS, nl_gb_ne, "atr85_s5"),
    ]:
        be = 1.0 / cop_arr
        pl_g = Plant(demand=1.0, cop=cop_arr, import_cap=0.8, gas=True, gas_eff=GAS_EFF_HHV,
                     gas_price=gp, gas_ef=GAS_EF_HHV, store=8.0, charge=1.0, discharge=1.0,
                     eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        sp = nl["price"]
        ref_ms = (fsum(NL_MS_VAR_MWH * be) + NL_MS_KW_CONT_MW_YR * float(be.max())
                  + sum(NL_MS_KW_MAX_MW_MO * float(be[nl_mo == m].max()) for m in range(1, 13)))
        zm = None
        if tn == "ms_s4":
            lp = sp + NL_MS_VAR_MWH + NL_EB_ELEC_S4
            dl = [(all_h, NL_MS_KW_CONT_MW_YR)] + [(nl_mo == m, NL_MS_KW_MAX_MW_MO) for m in range(1, 13)]
        elif tn in ("atr85_s4", "atr85_s5"):
            eb = NL_EB_ELEC_S4 if tn == "atr85_s4" else NL_EB_ELEC_S5
            lp = sp + NL_MS_VAR_MWH + eb
            dl = [(all_h, NL_MS_KW_CONT_MW_YR * NL_ATR85_DISC)] + [(nl_mo == m, NL_MS_KW_MAX_MW_MO * NL_ATR85_DISC) for m in range(1, 13)]
            zm = nl_atr_curt
        else:
            lp = sp + NL_EB_ELEC_S5
            dl = [(nl_sc200, ref_ms / float(be[nl_sc200].max()))]
        nd = (lp <= 0.0) & (~nl_sc200 if tn == "top200_s5" else np.ones(8760, bool))
        rh = solve_lp(pl_g, lp, dl, nd, zero_e_mask=zm)
        ch = score(rh, nl_mefs)
        sav = bcost - rh["cost"]
        gsh = 100.0 * rh["gas_mwh"] * GAS_EFF_HHV / 8760.0
        cap_th = 0.8 * float(cop_arr.mean())
        clo, chi = cap_th * HP_CAPEX_EUR[0] + 8.0 * TES_CAPEX_EUR, cap_th * HP_CAPEX_EUR[2] + 8.0 * TES_CAPEX_EUR
        pb = f"{clo/sav:.1f}-{chi/sav:.1f}" if sav > 0 else "n/a"
        print(f"    NL {lbl:<17} {tn:<10}: sav EUR {sav:9,.0f} gas={gsh:4.1f}% "
              f"AvgCI={100*(ch['AvgCI']-g_co2_base)/g_co2_base:+5.1f}% "
              f"Foss={100*(ch['Foss']-g_co2_base)/g_co2_base:+5.1f}% "
              f"CurtP0={100*(ch['CurtP0']-g_co2_base)/g_co2_base:+5.1f}% "
              f"CurtNL={100*(ch['CurtNL']-g_co2_base)/g_co2_base:+5.1f}% pb={pb} yr")

    it_gb_ne = 8760.0 * IT_GAS_NONETS / GAS_EFF_HHV
    it_gb_ets = 8760.0 * IT_GAS_ETS / GAS_EFF_HHV
    print(f"\n  IT-North Gas Boiler: Non-ETS EUR {IT_GAS_NONETS/GAS_EFF_HHV:.2f}/MWh_th ({it_gb_ne:,.0f}/yr) | "
          f"ETS {IT_GAS_ETS/GAS_EFF_HHV:.2f}/MWh_th ({it_gb_ets:,.0f}/yr)")
    for lbl, cop_arr, gp, bcost, tn in [
        ("Milan 90C", era5["it_milan"][3], IT_GAS_NONETS, it_gb_ne, "mta3_std"),
        ("Milan 90C", era5["it_milan"][3], IT_GAS_NONETS, it_gb_ne, "top200_std"),
        ("Milan 90C", era5["it_milan"][3], IT_GAS_NONETS, it_gb_ne, "top200_hst"),
        ("Milan 90C ETS", era5["it_milan"][3], IT_GAS_ETS, it_gb_ets, "mta3_std"),
        ("Milan 90C ETS", era5["it_milan"][3], IT_GAS_ETS, it_gb_ets, "top200_hst"),
        ("Milan 75C", era5["it_milan"][2], IT_GAS_NONETS, it_gb_ne, "top200_hst"),
        ("Bari 90C ETS", era5["it_bari"][3], IT_GAS_ETS, it_gb_ets, "top200_hst"),
        ("Palermo 90C ETS", era5["it_palermo"][3], IT_GAS_ETS, it_gb_ets, "top200_hst"),
    ]:
        be = 1.0 / cop_arr
        pl_g = Plant(demand=1.0, cop=cop_arr, import_cap=0.8, gas=True, gas_eff=GAS_EFF_HHV,
                     gas_price=gp, gas_ef=GAS_EF_HHV, store=8.0, charge=1.0, discharge=1.0,
                     eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        sp = it["price"]
        ref_mta3 = fsum((IT_ASOS_ENE + IT_ARIM_ENE + IT_TRAS_ENE_IND) * be) + IT_TOT_POW_MW_YR * float(be.max())
        # Exact Italian monthly accisa check for std (<1.2 GWh/mo): 12.50 EUR/MWh <=200 MWh/mo, 7.50 above
        if tn in ("mta3_std", "top200_std"):
            base_ene = IT_ASOS_ENE + IT_ARIM_ENE + IT_TRAS_ENE_IND if tn == "mta3_std" else 0.0
            dl = [(all_h, IT_TOT_POW_MW_YR)] if tn == "mta3_std" else [(it_sc200, ref_mta3 / float(be[it_sc200].max()))]
            # Evaluate both marginal tier-1 (€12.50, no offset) and tier-2 (€7.50 + €12k/yr if all months >=200 MWh)
            cands = []
            for acc_r in (IT_ACCISE_M1, IT_ACCISE_M2):
                lp_c = sp + base_ene + acc_r
                nd_c = (lp_c <= 0.0) & (~it_sc200 if "top200" in tn else np.ones(8760, bool))
                rc = solve_lp(pl_g, lp_c, dl, nd_c)
                # Compute EXACT monthly tiered accisa bill on realized monthly MWh!
                it_mo = np.array([d.month for d in it["dt_loc"]])
                exact_acc = 0.0
                for mo in range(1, 13):
                    em = float(rc["e"][it_mo == mo].sum())
                    exact_acc += min(em, 200.0) * IT_ACCISE_M1 + max(0.0, em - 200.0) * IT_ACCISE_M2
                exact_cost = rc["cost"] - acc_r * rc["elec_mwh"] + exact_acc
                cands.append((exact_cost, rc))
            # Also include 100% gas baseline explicitly (optimal hybrid can never be worse than 100% gas!)
            if bcost < min(c[0] for c in cands):
                exact_cost = bcost
                rh = solve_lp(Plant(demand=1.0, cop=cop_arr, import_cap=0.0, gas=True, gas_eff=GAS_EFF_HHV,
                                    gas_price=gp, gas_ef=GAS_EF_HHV, store=0.0), sp, [], None)
            else:
                exact_cost, rh = min(cands, key=lambda t: t[0])
            ch = score(rh, it_mefs)
            sav = bcost - exact_cost
        else:
            lp, dl = sp + IT_ACCISE_HOST, [(it_sc200, ref_mta3 / float(be[it_sc200].max()))]
            nd = (lp <= 0.0) & (~it_sc200)
            rh = solve_lp(pl_g, lp, dl, nd)
            ch = score(rh, it_mefs)
            sav = bcost - rh["cost"]
        gsh = 100.0 * rh["gas_mwh"] * GAS_EFF_HHV / 8760.0
        cap_th = 0.8 * float(cop_arr.mean())
        clo, chi = cap_th * HP_CAPEX_EUR[0] + 8.0 * TES_CAPEX_EUR, cap_th * HP_CAPEX_EUR[2] + 8.0 * TES_CAPEX_EUR
        pb = f"{clo/sav:.1f}-{chi/sav:.1f}" if sav > 1.0 else "n/a"
        print(f"    IT {lbl:<17} {tn:<10}: sav EUR {sav:9,.0f} gas={gsh:4.1f}% "
              f"AvgCI={100*(ch['AvgCI']-g_co2_base)/g_co2_base:+5.1f}% "
              f"Foss={100*(ch['Foss']-g_co2_base)/g_co2_base:+5.1f}% "
              f"CurtP0={100*(ch['CurtP0']-g_co2_base)/g_co2_base:+5.1f}% "
              f"CurtNL={100*(ch['CurtNL']-g_co2_base)/g_co2_base:+5.1f}% pb={pb} yr")

    print("\nDONE NL & IT-NORTH 2024-2025 AUDIT")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/tmp/rgw_heat/nl_it")
    args = ap.parse_args()
    run_audit(args.data)


if __name__ == "__main__":
    main()
