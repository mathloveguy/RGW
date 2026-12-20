"""Nordics (SE3, NO2) & Belgium (BE) 2024-2025 industrial heat-pump, TES & tariff audit.

Extends P5 to hydro-reservoir Nordic markets with high carbon taxes on fossil heating and a
nuclear+offshore-wind+gas continental European market (strictly native currencies, ex-VAT):
  - SE3 (Stockholm, Sweden; SEK): Energinet Energi Data Service open data (Elspotprices +
    DayAheadPrices 15-min MTU), Energy-Charts 'se' public_power/cbpf; Ellevio L10L 6-24 kV
    winter-peak effect tariff + Skatteverket 2025 energiskatt (6 SEK/MWh ind vs 439 std) &
    SFS 1994:1776 gas taxes (4,492 SEK/1,000 m3 non-ETS vs EU ETS + 1,259 energiskatt).
  - NO2 (Southern Norway, Kristiansand/Stavanger; NOK): Energinet EDS open data (cross-checked
    vs Energy-Charts CC BY 4.0 NO2), Energy-Charts 'no' public_power/cbpf; Glitre Nett høyspent
    seasonal peak tariff + Skatteetaten 2025 elavgift (6.00 NOK/MWh ind vs 97.90/169.30/125.30
    std) & 2025 CO2-avgift naturgass (2.80 NOK/Sm3 non-ETS vs EU ETS).
  - BE (Belgium, Antwerp/Liege; EUR): Energy-Charts CC BY 4.0 /price (2024-2025, Q4 15-min MTU),
    'be' public_power/cbpf; VREG/Fluvius Antwerpen 2025 MS 1-26 kV (incl. Elia transmission) +
    FOD Financien bijzondere accijns (Programmawet Art. 419) vs low-tax Belgian gas.
  - Chile SEN note: sipub.api.coordinador.cl returned HTTP 403 (requires API user_key) and
    energiaabierta.cl timed out during zero-auth probing; skipped cleanly per P5 license rules.
  - SE4 cross-check: Energinet EDS SE4 vs Energy-Charts CC BY 4.0 SE4 independently validates
    the EDS hourly/15-min parser (max_diff printed). Zero PJM data.

Run from repository root:
  python3 projects/industrial-heat/marginal/nordic_cl_dispatch.py --data /tmp/rgw_heat/nordic_cl
"""
import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timezone
from math import fsum
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from storage import Model, Plant, certify, check  # noqa: E402

STO = ZoneInfo("Europe/Stockholm")
OSL = ZoneInfo("Europe/Oslo")
BRU = ZoneInfo("Europe/Brussels")

# ECB 2025 official annual average FX (ONLY for EU-wide TTF/EU-ETS/CAPEX translation, zero pooling)
FX_EUR_SEK = 11.0671
FX_EUR_NOK = 11.7182

# Shared EU industrial gas-boiler basis (HHV consistent: eta_HHV = 0.81 == eta_LHV = 0.90)
GAS_EFF_HHV = 0.81
GAS_EFF_LHV = 0.90
GAS_EF_TH = 224.0                     # kg CO2/MWh_th
GAS_EF_HHV = GAS_EF_TH * GAS_EFF_HHV  # 181.44 kg CO2/MWh_Hs
EU_ETS_2025_EUR = 73.43               # primary auction avg EUR/tCO2
TTF_2025_EUR = float(np.mean([48.14, 51.12, 41.85, 35.32, 34.97, 36.48,
                              33.34, 32.34, 31.99, 32.01, 30.57, 27.65]))  # EUR 36.315/MWh_Hs

# --- Sweden (SE3) 2025 published rates (SEK, ex-VAT) ---
# Ellevio L10L lokalnät högspänning 6-24 kV (published sheet; fixed 4,600 kr/mo cancels)
# Note: verify exact 2025 vs 2026 vintage disclosed in NORDIC_CL.md
SE_L10L_YR_KW = 370_000.0        # 370 SEK/kW-yr annual max hourly peak
SE_L10L_PK_KW_MO = 101_000.0     # 101 SEK/kW-mo weekdays 06-22 Nov-Mar excl. SE holidays
SE_L10L_VAR_MWH = 50.0           # 5 öre/kWh variable transfer (peak & off-peak)
# Skatteverket 2025 energiskatt electricity (SFS 1994:1776)
SE_ELTAX_IND = 6.0               # 0.6 öre/kWh tillverkningsindustri (EU min)
SE_ELTAX_STD = 439.0             # 43.9 öre/kWh standard non-manufacturing
# SE 2025 gas (SFS 1994:1776 volume-based until Jul 2026; 11.0 MWh_LHV / 1,000 m3)
SE_GAS_LHV_1000M3 = 11.0
SE_GAS_GRID_SUP_SEK = 60.0       # indicative Nordic/SW-SE gas grid + supply (SEK/MWh_Hs)
SE_GAS_ETAX_1000M3 = 1259.0      # energiskatt SEK/1,000 m3 (non-ETS & ETS heating baseline)
SE_GAS_CO2TAX_1000M3 = 3233.0    # koldioxidskatt SEK/1,000 m3 (non-ETS only)
SE_GAS_FUEL_TH = (TTF_2025_EUR * FX_EUR_SEK + SE_GAS_GRID_SUP_SEK) / GAS_EFF_HHV
SE_GAS_ETAX_TH = SE_GAS_ETAX_1000M3 / (SE_GAS_LHV_1000M3 * GAS_EFF_LHV)
SE_GAS_CO2TAX_TH = SE_GAS_CO2TAX_1000M3 / (SE_GAS_LHV_1000M3 * GAS_EFF_LHV)
SE_GAS_NONETS_TH = SE_GAS_FUEL_TH + SE_GAS_ETAX_TH + SE_GAS_CO2TAX_TH
SE_GAS_ETS_TH = SE_GAS_FUEL_TH + SE_GAS_ETAX_TH + EU_ETS_2025_EUR * FX_EUR_SEK * (GAS_EF_TH / 1000.0)
SE_GAS_ETS_NOE_TH = SE_GAS_FUEL_TH + EU_ETS_2025_EUR * FX_EUR_SEK * (GAS_EF_TH / 1000.0)

# --- Norway (NO2) 2025 published rates (NOK, ex-VAT) ---
# Glitre Nett høyspent >100 MWh/yr (fixed 1,000 NOK/mo cancels); summer Apr-Sep, winter Oct-Mar
# Adjusted 1 Sep 2025: 32/96 -> 29.50/88 NOK/kW-mo
NO_GLITRE_VAR_MWH = 66.0         # 6.60 øre/kWh energiledd
NO_GLITRE_SUM_1 = 32_000.0       # Apr-Aug 2025 (32.00 NOK/kW-mo)
NO_GLITRE_WIN_1 = 96_000.0       # Jan-Mar 2025 (96.00 NOK/kW-mo)
NO_GLITRE_WIN_2 = 88_000.0       # Oct-Dec 2025 (88.00 NOK/kW-mo; Sep is summer 29.50)
NO_GLITRE_SUM_2 = 29_500.0       # Sep 2025
# Skatteetaten 2025 elavgift (forbruksavgift på elektrisk kraft)
NO_ELTAX_IND = 6.00              # 0.60 øre/kWh industri (2025/2026 statutory; 2024 = 0.58)
NO_ELTAX_STD_Q1 = 97.90          # Jan-Mar 2025 (9.79 øre/kWh)
NO_ELTAX_STD_Q2Q3 = 169.30       # Apr-Sep 2025 (16.93 øre/kWh)
NO_ELTAX_STD_Q4 = 125.30         # Oct-Dec 2025 (12.53 øre/kWh)
# NO 2025 gas (Skatteetaten CO2-avgift naturgass: 2.80 NOK/Sm3 in 2025; 2026 = 3.26)
# SSB/Miljødirektoratet sales gas LHV ~10.0 kWh/Sm3 (1.99 kg CO2/Sm3)
NO_GAS_LHV_SM3 = 0.010           # MWh_LHV / Sm3
NO_GAS_CO2TAX_SM3 = 2.80         # NOK/Sm3 (2025 general rate)
NO_GAS_GRID_SUP_NOK = 60.0       # indicative NOK/MWh_Hs transport+supply
NO_GAS_FUEL_TH = (TTF_2025_EUR * FX_EUR_NOK + NO_GAS_GRID_SUP_NOK) / GAS_EFF_HHV
NO_GAS_CO2TAX_TH = NO_GAS_CO2TAX_SM3 / (NO_GAS_LHV_SM3 * GAS_EFF_LHV)
NO_GAS_NONETS_TH = NO_GAS_FUEL_TH + NO_GAS_CO2TAX_TH
NO_GAS_ETS_TH = NO_GAS_FUEL_TH + EU_ETS_2025_EUR * FX_EUR_NOK * (GAS_EF_TH / 1000.0)

# --- Belgium (BE) 2025 published rates (EUR, ex-VAT) ---
# VREG / Fluvius Antwerpen 2025 MS 1-26 kV (incl. Elia transmission; databeheer EUR 57.65/yr cancels)
BE_FLUV_CONT_MW_YR = 33.6582672 * 1000.0  # toegangsvermogen EUR/kVA-yr (unity PF)
BE_FLUV_PEAK_MW_MO = 4.5252978 * 1000.0   # maandpiek EUR/kW-mo (12 mo = 54,303.57/MW-yr)
BE_FLUV_ODV_IND = 5.00                    # indicative ODV + toeslagen EUR/MWh on 1-26 kV MS
# FOD Financien bijzondere accijns electricity zakelijk (Programmawet Art. 419, dekamer.be)
BE_ACC_B1, BE_ACC_B2, BE_ACC_B3, BE_ACC_B4, BE_ACC_B5 = 14.21, 12.09, 11.39, 10.69, 2.73
# Fixed annual tier surcharge above marginal B4 (1,000-25,000 MWh/yr):
BE_ACC_T123_FIXED = 20.0 * (BE_ACC_B1 - BE_ACC_B4) + 30.0 * (BE_ACC_B2 - BE_ACC_B4) + 950.0 * (BE_ACC_B3 - BE_ACC_B4)
# BE 2025 gas (TTF + indicative toll + FOD Financien bijzondere accijns + bijdrage op energie)
BE_GAS_GRID_SUP_EUR = 4.50       # indicative industrial gas grid + supply (EUR/MWh_Hs)
BE_GAS_TAX_NONEBO = 0.66 + 0.54  # EUR/MWh_Hs (0-20,000 MWh non-EBO: bijzondere accijns + bijdrage)
BE_GAS_TAX_EBO = 0.54            # EUR/MWh_Hs (EBO reduced minimum)
BE_GAS_NONETS_TH = (TTF_2025_EUR + BE_GAS_GRID_SUP_EUR + BE_GAS_TAX_NONEBO) / GAS_EFF_HHV
BE_GAS_ETS_TH = (TTF_2025_EUR + BE_GAS_GRID_SUP_EUR + BE_GAS_TAX_EBO) / GAS_EFF_HHV + EU_ETS_2025_EUR * (GAS_EF_TH / 1000.0)

# Direct net combustion EFs (kg CO2/MWh_el, UBA/ENTSO-E aligned)
EF_SE = {"Fossil gas": 385.0, "Fossil oil": 700.0, "Fossil hard coal": 900.0, "Waste": 300.0, "Others": 300.0}
EF_NO = {"Fossil gas": 385.0, "Fossil oil": 700.0, "Fossil hard coal": 900.0, "Waste": 300.0, "Others": 300.0}
EF_BE = {"Fossil hard coal": 900.0, "Fossil gas": 385.0, "Fossil oil": 700.0, "Fossil coal-derived gas": 800.0,
         "Waste": 300.0, "Others": 300.0}

HP_CAPEX_EUR = (350_000.0, 550_000.0, 1_120_000.0)
TES_CAPEX_EUR = 50_000.0
WACC, LIFE = 0.07, 15
CRF = WACC * (1.0 + WACC) ** LIFE / ((1.0 + WACC) ** LIFE - 1.0)
ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RETENTION = 0.999

# Swedish public holidays falling on weekdays in Nov-Mar 2025 (excl. Sat/Sun)
SE_HOLIDAYS_2025 = {date(2025, 1, 1), date(2025, 1, 6), date(2025, 12, 24),
                    date(2025, 12, 25), date(2025, 12, 26), date(2025, 12, 31)}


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


def be_acc_annual(mwh):
    """Exact Belgian FOD Financien Programmawet Art. 419 tiered excise (zakelijk, EUR/yr)."""
    if mwh <= 0.0:
        return 0.0
    t1 = min(mwh, 20.0)
    t2 = min(max(mwh - 20.0, 0.0), 30.0)
    t3 = min(max(mwh - 50.0, 0.0), 950.0)
    t4 = max(mwh - 1000.0, 0.0)
    return t1 * BE_ACC_B1 + t2 * BE_ACC_B2 + t3 * BE_ACC_B3 + t4 * BE_ACC_B4


def solve_lp(plant, lin_price, dem_terms=None, no_dis_mask=None, allow_sim=False):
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
    if not allow_sim:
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
    assert rel_err < 1e-5 and abs_err < 1.0, f"Re-bill mismatch: {rebill:.4f} vs {cert['primal']:.4f} (abs={abs_err:.4f})"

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


def load_power_and_cbpf(pp_path, cb_path, hs, ef_map, min_load_mw=2000.0):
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
    valid = np.isfinite(load) & (load > min_load_mw) & np.isfinite(xb)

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

    return dict(gen=gen, tot_gen=tot_gen, load=load, nl=nl, xb=xb, wnd=wnd, sol=sol,
                co2_rate=co2_rate, co2_no_oth=co2_no_oth, fos=fos, valid=valid,
                cbpf={k: np.nan_to_num(v * cb_sign) for k, v in cbpf.items()},
                cbpf_sign=cb_sign, cbpf_corr=cbpf_corr)


def parse_eds_records(path, ts_key, field_eur, tz, target_year, area, min_utc=None, max_utc=None):
    d = json.load(open(path))
    out = {}
    for rec in d["records"]:
        if rec.get("PriceArea") != area:
            continue
        ts = rec[ts_key]
        dt = datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        u = int(dt.timestamp())
        if min_utc is not None and u < min_utc:
            continue
        if max_utc is not None and u >= max_utc:
            continue
        if dt.astimezone(tz).year != target_year:
            continue
        v = rec.get(field_eur)
        if v is not None:
            out[u] = float(v)
    return out


def load_eds_zone(data_dir, area, tz, fx_native, p24_fn, p24_kind, pp_fn, cbp_fn, ef_map, min_load_mw=2000.0):
    p24 = os.path.join(data_dir, p24_fn)
    p25a = os.path.join(data_dir, "eds_nordic_elspot_2025_q1q3.json")
    p25b = os.path.join(data_dir, "eds_nordic_da_2025_q4.json")
    pp_path = os.path.join(data_dir, pp_fn)
    cb_path = os.path.join(data_dir, cbp_fn)

    # Local 2025-10-01 00:00 CEST = 2025-09-30 22:00 UTC
    cut = int(datetime(2025, 9, 30, 22, 0, tzinfo=timezone.utc).timestamp())
    if p24_kind == "eds":
        m24 = parse_eds_records(p24, "HourUTC", "SpotPriceEUR", tz, 2024, area)
        assert len(m24) == 8784, f"{area} 2024: expected 8784, got {len(m24)}"
        y24_eur = np.array([m24[k] for k in sorted(m24)], dtype=float)
    else:
        j24 = json.load(open(p24))
        assert "CC BY 4.0" in str(j24.get("license_info", "")), f"{p24_fn} not CC BY 4.0!"
        b24 = defaultdict(list)
        for u, v in zip(j24["unix_seconds"], j24["price"]):
            dt = datetime.fromtimestamp(int(u), timezone.utc)
            if dt.astimezone(tz).year == 2024 and v is not None:
                b24[int(u) // 3600 * 3600].append(float(v))
        assert len(b24) == 8784, f"{area} EC 2024: expected 8784, got {len(b24)}"
        y24_eur = np.array([np.mean(b24[h]) for h in sorted(b24)], dtype=float)

    m25a = parse_eds_records(p25a, "HourUTC", "SpotPriceEUR", tz, 2025, area, max_utc=cut)
    m25b = parse_eds_records(p25b, "TimeUTC", "DayAheadPriceEUR", tz, 2025, area, min_utc=cut)
    assert len(m25b) == 8836, f"{area} Q4 15m: expected 8836, got {len(m25b)}"

    pb = defaultdict(list)
    for u, v in m25a.items():
        pb[u // 3600 * 3600].append(v)
    for u, v in m25b.items():
        pb[u // 3600 * 3600].append(v)
    hs = sorted(pb)
    assert len(hs) == 8760, f"{area} 2025: expected 8760 hrs, got {len(hs)}"
    price_eur = np.array([np.mean(pb[h]) for h in hs], dtype=float)
    q4_ts = sorted(m25b)
    q4_eur = np.array([m25b[t] for t in q4_ts], dtype=float)

    dt_utc = [datetime.fromtimestamp(h, timezone.utc) for h in hs]
    dt_loc = [d.astimezone(tz) for d in dt_utc]
    pw = load_power_and_cbpf(pp_path, cb_path, hs, ef_map, min_load_mw=min_load_mw)
    shas = {k: sha256_prefix(v) for k, v in dict(p24=p24, eds25_q1q3=p25a, eds25_q4=p25b, pp25=pp_path, cbpf25=cb_path).items()}
    return dict(tag=area, hs=hs, dt_utc=dt_utc, dt_loc=dt_loc,
                price_eur=price_eur, price=price_eur * fx_native,
                cut=cut, q4_15=q4_eur * fx_native, y24_price=y24_eur * fx_native,
                fx=fx_native, shas=shas, **pw)


def load_be(data_dir):
    p_path = os.path.join(data_dir, "ec_be_price_2025.json")
    p24_path = os.path.join(data_dir, "ec_be_price_2024.json")
    pp_path = os.path.join(data_dir, "ec_be_power_2025.json")
    cb_path = os.path.join(data_dir, "ec_be_cbpf_2025.json")

    pr = json.load(open(p_path))
    assert "CC BY 4.0" in str(pr.get("license_info", "")), "BE 2025 /price not CC BY 4.0!"
    cut = int(datetime(2025, 9, 30, 22, 0, tzinfo=timezone.utc).timestamp())
    pb, q4_map = defaultdict(list), {}
    for u, v in zip(pr["unix_seconds"], pr["price"]):
        dt = datetime.fromtimestamp(int(u), timezone.utc)
        if dt.astimezone(BRU).year == 2025 and v is not None:
            pb[int(u) // 3600 * 3600].append(float(v))
            if int(u) >= cut:
                q4_map[int(u)] = float(v)
    hs = sorted(pb)
    assert len(hs) == 8760, f"BE: expected 8760 hrs, got {len(hs)}"
    assert len(q4_map) == 8836, f"BE: expected 8836 Q4 15m, got {len(q4_map)}"
    price = np.array([np.mean(pb[h]) for h in hs], dtype=float)
    q4_15 = np.array([q4_map[t] for t in sorted(q4_map)], dtype=float)

    p24 = json.load(open(p24_path))
    assert "CC BY 4.0" in str(p24.get("license_info", "")), "BE 2024 /price not CC BY 4.0!"
    b24 = defaultdict(list)
    for u, v in zip(p24["unix_seconds"], p24["price"]):
        dt = datetime.fromtimestamp(int(u), timezone.utc)
        if dt.astimezone(BRU).year == 2024 and v is not None:
            b24[int(u) // 3600 * 3600].append(float(v))
    assert len(b24) == 8784
    y24_price = np.array([np.mean(b24[h]) for h in sorted(b24)], dtype=float)

    dt_utc = [datetime.fromtimestamp(h, timezone.utc) for h in hs]
    dt_loc = [d.astimezone(BRU) for d in dt_utc]
    pw = load_power_and_cbpf(pp_path, cb_path, hs, EF_BE, min_load_mw=2000.0)
    shas = {k: sha256_prefix(v) for k, v in dict(price25=p_path, price24=p24_path, pp25=pp_path, cbpf25=cb_path).items()}
    return dict(tag="BE", hs=hs, dt_utc=dt_utc, dt_loc=dt_loc, price_eur=price, price=price,
                cut=cut, q4_15=q4_15, y24_price=y24_price, fx=1.0, shas=shas, **pw)


def cross_check_eds_vs_ec(data_dir, area, tz, ec_fn):
    ec_path = os.path.join(data_dir, ec_fn)
    ec = json.load(open(ec_path))
    assert "CC BY 4.0" in str(ec.get("license_info", "")), f"{ec_fn} not CC BY 4.0!"
    ec_pb = defaultdict(list)
    for u, v in zip(ec["unix_seconds"], ec["price"]):
        dt = datetime.fromtimestamp(int(u), timezone.utc)
        if dt.astimezone(tz).year == 2025 and v is not None:
            ec_pb[int(u) // 3600 * 3600].append(float(v))
    cut = int(datetime(2025, 9, 30, 22, 0, tzinfo=timezone.utc).timestamp())
    m25a = parse_eds_records(os.path.join(data_dir, "eds_nordic_elspot_2025_q1q3.json"), "HourUTC", "SpotPriceEUR", tz, 2025, area, max_utc=cut)
    m25b = parse_eds_records(os.path.join(data_dir, "eds_nordic_da_2025_q4.json"), "TimeUTC", "DayAheadPriceEUR", tz, 2025, area, min_utc=cut)
    eds_pb = defaultdict(list)
    for u, v in list(m25a.items()) + list(m25b.items()):
        eds_pb[u // 3600 * 3600].append(v)
    assert len(eds_pb) == 8760 and len(ec_pb) == 8760
    diffs = [abs(np.mean(eds_pb[h]) - np.mean(ec_pb[h])) for h in sorted(eds_pb)]
    return float(max(diffs)), float(np.mean(diffs)), sha256_prefix(ec_path)


def build_mefs(ds, bins, shift_h=0):
    T = 8760
    p = ds["price_eur"]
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
            sf = fit_ols_slope(dfos[md], dco2[md]) if float(np.var(dfos[md])) > 1e-6 else avg_ci
            sn = fit_ols_slope(dnl[md], dco2[md])
            dh = fit_ols_slope(dnl[md], dhc[md])
            dg = fit_ols_slope(dnl[md], dgas[md])
            dx = fit_ols_slope(dnl[md], dxb[md])
        else:
            sf, sn = avg_ci, 0.0
            dh = dg = dx = 0.0
        f_pb[ml] = sf
        nl_pb[ml] = sn
        rows.append((lbl, int(ml.sum()), sf, sn, dh, dg, dx))

    # Per-neighbor CBPF slope at <= EUR 0
    neg_d = (dp <= 0.0) & vd
    cbpf_neg = {}
    if neg_d.sum() >= 15:
        for k, arr in sorted(ds["cbpf"].items()):
            if k == "sum":
                continue
            a = np.roll(arr, shift_h) if shift_h != 0 else arr
            cbpf_neg[k] = fit_ols_slope(dnl[neg_d], np.diff(a)[neg_d])
    return dict(avg_ci=avg_ci, avg_no_oth=avg_no_oth, f_pb=f_pb, nl_pb=nl_pb, rows=rows, cbpf_neg=cbpf_neg)


def co2_deltas(e, g, base_e, base_g, p_eur, mef, avg_ci, extra_t=0.0):
    de = e - base_e
    base_co2 = (base_e.sum() * avg_ci + base_g.sum() * GAS_EF_TH) / 1000.0
    if base_co2 <= 0:
        return dict(avg=0.0, foss=0.0, cp0=0.0, cnl=0.0, base_t=0.0)
    dg_t = (g.sum() - base_g.sum()) * GAS_EF_TH / 1000.0
    p0 = np.where(p_eur <= 0.0, 0.0, mef["f_pb"])
    return dict(
        avg=100.0 * (de.sum() * avg_ci / 1000.0 + dg_t) / base_co2,
        foss=100.0 * (float(de @ mef["f_pb"]) / 1000.0 + dg_t) / base_co2,
        cp0=100.0 * (float(de @ p0) / 1000.0 + dg_t) / base_co2,
        cnl=100.0 * (float(de @ mef["nl_pb"]) / 1000.0 + dg_t) / base_co2,
        base_t=base_co2,
    )


def month_masks(dt_loc):
    mos = np.array([d.month for d in dt_loc])
    return [(mos == m) for m in range(1, 13)]


def se_peak_masks(dt_loc):
    """Ellevio L10L höglasttid: weekdays 06-22, Nov 1 - Mar 31, excl. Swedish public holidays."""
    out = []
    for mo in (1, 2, 3, 11, 12):
        msk = np.array([
            d.month == mo and d.weekday() < 5 and 6 <= d.hour < 22 and d.date() not in SE_HOLIDAYS_2025
            for d in dt_loc
        ], dtype=bool)
        out.append(msk)
    return out


def top200_mask(ds):
    nl = np.where(np.isfinite(ds["nl"]), ds["nl"], -1e12)
    idx = np.argsort(nl)[-200:]
    m = np.zeros(8760, dtype=bool)
    m[idx] = True
    return m


def payback_range(sav_native, fx, tes_mwh, hp_mw, min_cap_mw, is_hybrid=False):
    if sav_native <= 1.0:
        return "n/a"
    add_mw = max(0.0, hp_mw - min_cap_mw) if not is_hybrid else hp_mw
    vals = [(c * add_mw + TES_CAPEX_EUR * tes_mwh) * fx / sav_native for c in (HP_CAPEX_EUR[0], HP_CAPEX_EUR[2])]
    return f"{vals[0]:.1f}-{vals[1]:.1f}"


def make_plant(cop, hp_mw, tes_mwh, gas_eff=GAS_EFF_HHV, gas_price=1e9, max_gas=0.0):
    return Plant(demand=1.0, cop=cop, import_cap=hp_mw, charge=1.0, discharge=1.0,
                 store=tes_mwh, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION,
                 gas=(max_gas > 0.0), gas_eff=gas_eff, gas_price=gas_price, gas_ef=GAS_EF_TH if gas_eff == 1.0 else GAS_EF_HHV)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/tmp/rgw_heat/nordic_cl")
    args = ap.parse_args()
    dd = args.data

    print("=" * 108)
    print("NORDICS (SE3, NO2) & BELGIUM (BE) 2024-2025 INDUSTRIAL HEAT-PUMP, TES & TARIFF AUDIT (NATIVE CURRENCIES)")
    print("=" * 108)

    se3 = load_eds_zone(dd, "SE3", STO, FX_EUR_SEK, "eds_se3_elspot_2024.json", "eds", "ec_se_power_2025.json", "ec_se_cbpf_2025.json", EF_SE, 2000.0)
    no2 = load_eds_zone(dd, "NO2", OSL, FX_EUR_NOK, "ec_no2_price_2024.json", "ec", "ec_no_power_2025.json", "ec_no_cbpf_2025.json", EF_NO, 2000.0)
    be = load_be(dd)

    se4_md, se4_mean, se4_ec_sha = cross_check_eds_vs_ec(dd, "SE4", STO, "ec_se4_price_2025.json")
    no2_md, no2_mean, no2_ec_sha = cross_check_eds_vs_ec(dd, "NO2", OSL, "ec_no2_price_2025.json")

    print("\n[0] Data provenance, license assertions & EDS-vs-Energy-Charts cross-check")
    for ds, cur in [(se3, "SEK"), (no2, "NOK"), (be, "EUR")]:
        p, pe = ds["price"], ds["price_eur"]
        n_lt0, n_le0 = int((pe < 0).sum()), int((pe <= 0).sum())
        print(f"  {ds['tag']:3s} ({cur}): {ds['shas']} | mean={cur} {p.mean():.2f} (EUR {pe.mean():.2f}), "
              f"min={pe.min():.2f}, max={pe.max():.2f} EUR | <0: {n_lt0} ({100*n_lt0/8760:.2f}%), "
              f"<=0: {n_le0} ({100*n_le0/8760:.2f}%) | CBPF r={ds['cbpf_corr']:.5f} (sign={ds['cbpf_sign']:+.0f})")
    print(f"  EDS vs EC CC-BY-4.0 hourly cross-check: SE4 max={se4_md:.6f} EUR/MWh (mean={se4_mean:.6f}, sha={se4_ec_sha}) | "
          f"NO2 max={no2_md:.6f} EUR/MWh (mean={no2_mean:.6f}, sha={no2_ec_sha})")
    print(f"  Chile SEN skipped: sipub.api.coordinador.cl HTTP 403 (requires user_key); energiaabierta.cl timeout.")
    print(f"  ECB 2025 annual FX (TTF/ETS/CAPEX only, zero pooling): EUR/SEK={FX_EUR_SEK}, EUR/NOK={FX_EUR_NOK}")

    print("\n[1] 2025 ERA5 ambient temperatures & Lorenz-Carnot COP (eta_L=0.50, 5K pinches)")
    cops = {}
    for key, ds in [("se_stockholm", se3), ("se_gothenburg", se3),
                    ("no_kristiansand", no2), ("no_stavanger", no2),
                    ("be_antwerp", be), ("be_liege", be)]:
        t, sha = load_era5_utc(dd, key, ds["hs"])
        c60, c75, c90 = lorenz_cop(t, 60.0), lorenz_cop(t, 75.0), lorenz_cop(t, 90.0)
        cops[key] = dict(t=t, c60=c60, c75=c75, c90=c90, sha=sha)
        print(f"  {key:16s} (sha={sha}): T={t.min():5.1f}..{t.max():4.1f} C (mean {t.mean():4.1f}) | "
              f"60C={c60.mean():.3f}  75C={c75.mean():.3f}  90C={c90.mean():.3f} (min {c90.min():.3f})")

    bins_std = [
        ("<= 0", lambda x: x <= 0.0),
        ("(0, 30]", lambda x: (x > 0.0) & (x <= 30.0)),
        ("(30, 60]", lambda x: (x > 30.0) & (x <= 60.0)),
        ("(60, 120]", lambda x: (x > 60.0) & (x <= 120.0)),
        ("> 120", lambda x: x > 120.0),
    ]
    bins_be = [
        ("<= 0", lambda x: x <= 0.0),
        ("(0, 50]", lambda x: (x > 0.0) & (x <= 50.0)),
        ("(50, 100]", lambda x: (x > 50.0) & (x <= 100.0)),
        ("(100, 150]", lambda x: (x > 100.0) & (x <= 150.0)),
        ("> 150", lambda x: x > 150.0),
    ]

    print("\n[2] 2025 Generation mix, empirical OLS-with-intercept MEFs (kg CO2/MWh_el) & CBPF export response")
    mefs = {}
    for ds, bins in [(se3, bins_std), (no2, bins_std), (be, bins_be)]:
        mf = build_mefs(ds, bins)
        mefs[ds["tag"]] = mf
        xb_twh = float(np.nansum(ds["xb"])) / 1e6
        tot_twh = float(ds["tot_gen"].sum()) / 1e6
        top_mix = ", ".join(f"{k}:{100*v.sum()/ds['tot_gen'].sum():.1f}%"
                            for k, v in sorted(ds["gen"].items(), key=lambda kv: -kv[1].sum())[:5])
        pp_lbl = {"SE3": "SE", "NO2": "NO", "BE": "BE"}[ds["tag"]]
        print(f"  {pp_lbl} national PP ({tot_twh:.2f} TWh; {top_mix}; XB={xb_twh:+.2f} TWh; "
              f"AvgCI={mf['avg_ci']:.1f}, excl.Others={mf['avg_no_oth']:.1f}):")
        for lbl, n, sf, sn, dh, dg, dx in mf["rows"]:
            print(f"    {lbl:10s} n={n:4d} dCO2/dF={sf:5.1f} dCO2/dNL={sn:5.1f} dHC={dh:+.2f} dGas={dg:+.2f} dXB={dx:+.2f}")
        if mf["cbpf_neg"]:
            cb_s = ", ".join(f"{k}={v:+.2f}" for k, v in mf["cbpf_neg"].items() if abs(v) >= 0.01)
            print(f"    {ds['tag']} CBPF d(flow)/dNL at <=EUR 0: {cb_s}")

    # =========================================================================
    # [3] SE3 (SWEDEN, SEK) ALL-ELECTRIC AUDIT
    # =========================================================================
    print("\n" + "-" * 108)
    print("[3] SWEDEN (SE3, SEK ex-VAT) ALL-ELECTRIC AUDIT (Ellevio L10L 6-24 kV, Skatteverket 2025, top200_nl)")
    print("-" * 108)
    se_mos = month_masks(se3["dt_loc"])
    se_pk = se_peak_masks(se3["dt_loc"])
    se_all = np.ones(8760, dtype=bool)
    se_neg_ok = se3["price_eur"] > 0.0
    se_t200 = top200_mask(se3)
    se_all_dem = [(se_all, SE_L10L_YR_KW)] + [(m, SE_L10L_PK_KW_MO) for m in se_pk]
    se_neg_dem = [(se_all & se_neg_ok, SE_L10L_YR_KW)] + [(m & se_neg_ok, SE_L10L_PK_KW_MO) for m in se_pk]

    def run_block(ds, cur, label, cop, hp_mw, tes_mwh, tar_specs, mf, ref_net_fn, fx):
        min_cap = float(np.max(1.0 / np.asarray(cop)))
        # flat baseline e = 1 / cop
        base_e = 1.0 / (np.full(8760, cop) if np.isscalar(cop) else np.asarray(cop))
        base_g = np.zeros(8760)
        ref_net, top200_rate = ref_net_fn(base_e)
        print(f"\n  --- {label} (min_cap={min_cap:.3f} MW_e, ref net={cur} {ref_net:,.0f}/yr, top200={cur} {top200_rate:,.0f}/MW-yr) ---")
        print(f"  {'Tariff':24s} {'Bill '+cur:>12s} {'Saved':>10s} {'Save%':>6s} {'Pk':>5s} {'AvgCI':>7s} {'Foss':>7s} {'CurtP0':>7s} {'CurtNL':>7s} {'Paybk':>10s}")
        max_err = 0.0
        for name, lin_p, dem_t, hp_override, tes_override, fixed_add in tar_specs(top200_rate, base_e):
            pl = make_plant(cop, hp_override, tes_override)
            # static baseline (no TES): charge=discharge=0, exact flat draw
            sol = solve_lp(pl, lin_p, dem_t, no_dis_mask=(lin_p <= 0.0))
            base_bill = float(fsum(lin_p * base_e)) + fixed_add
            for msk, rate in dem_t:
                base_bill += rate * (float(base_e[msk].max()) if np.any(msk) else 0.0)
            bill = sol["cost"] + fixed_add
            sav = base_bill - bill
            pct = 100.0 * sav / base_bill if base_bill > 0 else 0.0
            cd = co2_deltas(sol["e"], sol["g"], base_e, base_g, ds["price_eur"], mf, mf["avg_ci"])
            pb = payback_range(sav, fx, tes_override, hp_override, min_cap)
            max_err = max(max_err, sol["abs_err"])
            print(f"  {name:24s} {bill:12,.0f} {sav:10,.0f} {pct:5.1f}% {sol['peak_mw']:5.2f} "
                  f"{cd['avg']:+6.2f}% {cd['foss']:+6.2f}% {cd['cp0']:+6.2f}% {cd['cnl']:+6.2f}% {pb:>10s}")
        print(f"    [check] max re-bill err = {cur} {max_err:.4f}/yr")

    def se_ref(base_e):
        net = SE_L10L_YR_KW * float(base_e.max()) + sum(SE_L10L_PK_KW_MO * float(base_e[m].max()) for m in se_pk) + float(base_e.sum()) * SE_L10L_VAR_MWH
        return net, net / float(base_e[se_t200].max())

    def se_specs(hp_mw, tes_mwh):
        def fn(t200_rate, _):
            p_spot = se3["price"]
            return [
                ("spot_only", p_spot, [], hp_mw, tes_mwh, 0.0),
                ("spot+ind_tax (6 SEK)", p_spot + SE_ELTAX_IND, [], hp_mw, tes_mwh, 0.0),
                ("spot+std_tax (439 SEK)", p_spot + SE_ELTAX_STD, [], hp_mw, tes_mwh, 0.0),
                ("ellevio_l10l_ind (act)", p_spot + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_all_dem, hp_mw, tes_mwh, 0.0),
                ("ellevio_l10l_std", p_spot + SE_L10L_VAR_MWH + SE_ELTAX_STD, se_all_dem, hp_mw, tes_mwh, 0.0),
                ("l10l_ind_neg_exempt", p_spot + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_neg_dem, hp_mw, tes_mwh, 0.0),
                ("top200_nl_ind (rn)", p_spot + SE_ELTAX_IND, [(se_t200, t200_rate)], hp_mw, tes_mwh, 0.0),
                ("static_spot+l10l_ind", p_spot + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_all_dem, hp_mw, 0.0, 0.0),
            ]
        return fn

    for lbl, cop, hp, tes in [
        ("SE3 Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0),
        ("SE3 Const COP=2.5, 0.8/12", 2.5, 0.8, 12.0),
        ("SE3 Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0),
        ("SE3 Stockholm ERA5 90C, 0.8/8", cops["se_stockholm"]["c90"], 0.8, 8.0),
        ("SE3 Stockholm ERA5 75C, 0.8/8", cops["se_stockholm"]["c75"], 0.8, 8.0),
        ("SE3 Gothenburg ERA5 90C, 0.8/8", cops["se_gothenburg"]["c90"], 0.8, 8.0),
    ]:
        run_block(se3, "SEK", lbl, cop, hp, tes, se_specs(hp, tes), mefs["SE3"], se_ref, FX_EUR_SEK)

    # =========================================================================
    # [4] NO2 (NORWAY, NOK) ALL-ELECTRIC AUDIT
    # =========================================================================
    print("\n" + "-" * 108)
    print("[4] NORWAY (NO2, NOK ex-VAT) ALL-ELECTRIC AUDIT (Glitre Nett høyspent, Skatteetaten 2025, top200_nl)")
    print("-" * 108)
    no_mos = month_masks(no2["dt_loc"])
    no_rates = [NO_GLITRE_WIN_1, NO_GLITRE_WIN_1, NO_GLITRE_WIN_1,
                NO_GLITRE_SUM_1, NO_GLITRE_SUM_1, NO_GLITRE_SUM_1, NO_GLITRE_SUM_1, NO_GLITRE_SUM_1,
                NO_GLITRE_SUM_2, NO_GLITRE_WIN_2, NO_GLITRE_WIN_2, NO_GLITRE_WIN_2]
    no_std_tax = np.array([
        NO_ELTAX_STD_Q1 if d.month <= 3 else (NO_ELTAX_STD_Q2Q3 if d.month <= 9 else NO_ELTAX_STD_Q4)
        for d in no2["dt_loc"]
    ], dtype=float)
    no_neg_ok = no2["price_eur"] > 0.0
    no_t200 = top200_mask(no2)
    no_all_dem = list(zip(no_mos, no_rates))
    no_neg_dem = [(m & no_neg_ok, r) for m, r in zip(no_mos, no_rates)]

    def no_ref(base_e):
        net = sum(r * float(base_e[m].max()) for m, r in zip(no_mos, no_rates)) + float(base_e.sum()) * NO_GLITRE_VAR_MWH
        return net, net / float(base_e[no_t200].max())

    def no_specs(hp_mw, tes_mwh):
        def fn(t200_rate, _):
            p_spot = no2["price"]
            return [
                ("spot_only", p_spot, [], hp_mw, tes_mwh, 0.0),
                ("spot+ind_tax (6.0 NOK)", p_spot + NO_ELTAX_IND, [], hp_mw, tes_mwh, 0.0),
                ("spot+std_tax (2025)", p_spot + no_std_tax, [], hp_mw, tes_mwh, 0.0),
                ("glitre_hs_ind (act)", p_spot + NO_GLITRE_VAR_MWH + NO_ELTAX_IND, no_all_dem, hp_mw, tes_mwh, 0.0),
                ("glitre_hs_std", p_spot + NO_GLITRE_VAR_MWH + no_std_tax, no_all_dem, hp_mw, tes_mwh, 0.0),
                ("glitre_ind_neg_exempt", p_spot + NO_GLITRE_VAR_MWH + NO_ELTAX_IND, no_neg_dem, hp_mw, tes_mwh, 0.0),
                ("top200_nl_ind (rn)", p_spot + NO_ELTAX_IND, [(no_t200, t200_rate)], hp_mw, tes_mwh, 0.0),
                ("static_spot+glitre_ind", p_spot + NO_GLITRE_VAR_MWH + NO_ELTAX_IND, no_all_dem, hp_mw, 0.0, 0.0),
            ]
        return fn

    for lbl, cop, hp, tes in [
        ("NO2 Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0),
        ("NO2 Const COP=2.5, 0.8/12", 2.5, 0.8, 12.0),
        ("NO2 Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0),
        ("NO2 Kristiansand ERA5 90C, 0.8/8", cops["no_kristiansand"]["c90"], 0.8, 8.0),
        ("NO2 Kristiansand ERA5 75C, 0.8/8", cops["no_kristiansand"]["c75"], 0.8, 8.0),
        ("NO2 Stavanger ERA5 90C, 0.8/8", cops["no_stavanger"]["c90"], 0.8, 8.0),
    ]:
        run_block(no2, "NOK", lbl, cop, hp, tes, no_specs(hp, tes), mefs["NO2"], no_ref, FX_EUR_NOK)

    # =========================================================================
    # [5] BELGIUM (BE, EUR, CC BY 4.0) ALL-ELECTRIC AUDIT
    # =========================================================================
    print("\n" + "-" * 108)
    print("[5] BELGIUM (BE, EUR ex-VAT, CC BY 4.0) ALL-ELECTRIC AUDIT (Fluvius Antwerpen MS 1-26 kV, FOD Financien)")
    print("-" * 108)
    be_mos = month_masks(be["dt_loc"])
    be_all = np.ones(8760, dtype=bool)
    be_neg_ok = be["price_eur"] > 0.0
    be_t200 = top200_mask(be)
    be_all_dem = [(be_all, BE_FLUV_CONT_MW_YR)] + [(m, BE_FLUV_PEAK_MW_MO) for m in be_mos]
    be_neg_dem = [(be_all & be_neg_ok, BE_FLUV_CONT_MW_YR)] + [(m & be_neg_ok, BE_FLUV_PEAK_MW_MO) for m in be_mos]

    def be_ref(base_e):
        net = (BE_FLUV_CONT_MW_YR * float(base_e.max())
               + sum(BE_FLUV_PEAK_MW_MO * float(base_e[m].max()) for m in be_mos)
               + float(base_e.sum()) * BE_FLUV_ODV_IND)
        return net, net / float(base_e[be_t200].max())

    def be_specs(hp_mw, tes_mwh):
        def fn(t200_rate, _):
            p_spot = be["price"]
            return [
                ("spot_only", p_spot, [], hp_mw, tes_mwh, 0.0),
                ("spot+exc_std (10.69)", p_spot + BE_ACC_B4, [], hp_mw, tes_mwh, BE_ACC_T123_FIXED),
                ("spot+exc_host (2.73)", p_spot + BE_ACC_B5, [], hp_mw, tes_mwh, 0.0),
                ("fluvius_ms_std (act)", p_spot + BE_FLUV_ODV_IND + BE_ACC_B4, be_all_dem, hp_mw, tes_mwh, BE_ACC_T123_FIXED),
                ("fluvius_ms_host (25-100G)", p_spot + BE_FLUV_ODV_IND + BE_ACC_B5, be_all_dem, hp_mw, tes_mwh, 0.0),
                ("fluvius_host_neg_exempt", p_spot + BE_FLUV_ODV_IND + BE_ACC_B5, be_neg_dem, hp_mw, tes_mwh, 0.0),
                ("top200_nl_std (rn)", p_spot + BE_ACC_B4, [(be_t200, t200_rate)], hp_mw, tes_mwh, BE_ACC_T123_FIXED),
                ("top200_nl_host (rn)", p_spot + BE_ACC_B5, [(be_t200, t200_rate)], hp_mw, tes_mwh, 0.0),
                ("static_spot+fluvius_std", p_spot + BE_FLUV_ODV_IND + BE_ACC_B4, be_all_dem, hp_mw, 0.0, BE_ACC_T123_FIXED),
            ]
        return fn

    for lbl, cop, hp, tes in [
        ("BE Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0),
        ("BE Const COP=2.5, 0.8/12", 2.5, 0.8, 12.0),
        ("BE Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0),
        ("BE Antwerp ERA5 90C, 0.8/8", cops["be_antwerp"]["c90"], 0.8, 8.0),
        ("BE Antwerp ERA5 75C, 0.8/8", cops["be_antwerp"]["c75"], 0.8, 8.0),
        ("BE Liege ERA5 90C, 0.8/8", cops["be_liege"]["c90"], 0.8, 8.0),
    ]:
        run_block(be, "EUR", lbl, cop, hp, tes, be_specs(hp, tes), mefs["BE"], be_ref, 1.0)

    # =========================================================================
    # [6] Q4 2025 15-MIN VS HOURLY, EXACT HiGHS MILP, 2024 & +-1h ROBUSTNESS
    # =========================================================================
    print("\n" + "-" * 108)
    print("[6] Q4 2025 15-MIN VS HOURLY, EXACT HiGHS MILP, 2024 REPLICATION & +-1h ROBUSTNESS")
    print("-" * 108)
    for ds, cur in [(se3, "SEK"), (no2, "NOK"), (be, "EUR")]:
        # Q4 15-min vs hourly (wholesale, Const 2.5, 0.8/8)
        n15 = len(ds["q4_15"])
        p_q4_15 = ds["q4_15"]
        p_q4_1h = np.array([np.mean(p_q4_15[i:i+4]) for i in range(0, n15, 4)], dtype=float)
        # Scale time-step: 0.25 h per slot for 15-min
        pl15 = Plant(demand=0.25, cop=2.5, import_cap=0.20, charge=0.25, discharge=0.25,
                     store=8.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION ** 0.25)
        pl1h = make_plant(2.5, 0.8, 8.0)
        s15 = solve_lp(pl15, p_q4_15, no_dis_mask=(p_q4_15 <= 0.0))
        s1h = solve_lp(pl1h, p_q4_1h, no_dis_mask=(p_q4_1h <= 0.0))
        sav15 = float(p_q4_15.sum() * (0.25 / 2.5)) - s15["cost"]
        sav1h = float(p_q4_1h.sum() * (1.0 / 2.5)) - s1h["cost"]
        pct_d = 100.0 * (sav15 - sav1h) / sav1h if abs(sav1h) > 1e-6 else 0.0
        print(f"  {ds['tag']:3s} Q4 2025 15-min ({n15}): sav {cur} {sav15:,.0f} vs 1h {cur} {sav1h:,.0f} | diff={pct_d:+.2f}%")

    for ds, cur in [(se3, "SEK"), (no2, "NOK"), (be, "EUR")]:
        pl = make_plant(2.5, 0.8, 8.0)
        u = solve_lp(pl, ds["price"], allow_sim=True)
        g = solve_lp(pl, ds["price"], no_dis_mask=(ds["price"] <= 0.0))
        mc, ms, nb, nd = solve_milp_check(pl, ds["price"])
        print(f"  MILP {ds['tag']:3s}: unguard {cur} {u['cost']:,.2f} (sim={u['max_sim']:.2f}) | "
              f"guard {cur} {g['cost']:,.2f} (sim={g['max_sim']:.1e}) | "
              f"MILP({nb} bin) {cur} {mc:,.2f} (sim={ms:.1e}, neg_dis={nd:.1f}) | diff={g['cost']-mc:+.2f}")

    for ds, cur in [(se3, "SEK"), (no2, "NOK"), (be, "EUR")]:
        p24 = ds["y24_price"]
        pe24 = p24 / ds["fx"]
        s24 = solve_lp(make_plant(2.5, 0.8, 8.0), p24, no_dis_mask=(p24 <= 0.0))
        be24 = np.full(len(p24), 1.0 / 2.5)
        sav24 = float(fsum(p24 * be24)) - s24["cost"]
        avg_ci = mefs[ds["tag"]]["avg_ci"]
        # Simple <=0 proxy (avg_ci when >0, 0 when <=0)
        p0_24 = np.where(pe24 <= 0.0, 0.0, avg_ci)
        cd24 = 100.0 * float((s24["e"] - be24) @ p0_24) / float(be24.sum() * avg_ci)
        print(f"  2024 {ds['tag']:3s} ({len(p24)} h, <0={int((pe24<0).sum())}, <=0={int((pe24<=0).sum())}, "
              f"mean={cur} {p24.mean():.2f} / EUR {pe24.mean():.2f}): sav {cur} {sav24:,.0f}, CurtP0_proxy={cd24:+.2f}%")

    print("  MEF +-1h clock-shift robustness (wholesale, 0.8/8, Const COP=2.5):")
    for ds, bins in [(se3, bins_std), (no2, bins_std), (be, bins_be)]:
        s0 = solve_lp(make_plant(2.5, 0.8, 8.0), ds["price"], no_dis_mask=(ds["price"] <= 0.0))
        be_e = np.full(8760, 1.0 / 2.5)
        out = []
        for sh in (-1, 0, 1):
            mf_s = build_mefs(ds, bins, shift_h=sh)
            cd = co2_deltas(s0["e"], s0["g"], be_e, np.zeros(8760), ds["price_eur"], mf_s, mf_s["avg_ci"])
            out.append(f"{sh:+d}h: CurtP0={cd['cp0']:+.2f}%/CurtNL={cd['cnl']:+.2f}%")
        print(f"    {ds['tag']:3s}: " + " | ".join(out))

    # =========================================================================
    # [7] HYBRID HP+TES VS 100% GAS BOILER & COP_be
    # =========================================================================
    print("\n" + "-" * 108)
    print("[7] HYBRID HP+TES VS 100% GAS BOILER (eta_HHV=0.81 [=0.90 LHV], 224.0 kg CO2/MWh_th)")
    print("-" * 108)
    for tag, mf in mefs.items():
        f_vals = [r[2] for r in mf["rows"] if r[1] >= 15 and r[0] != "<= 0"]
        nl_vals = [r[3] for r in mf["rows"] if r[1] >= 15]
        print(f"  {tag:3s} COP_be: AvgCI={mf['avg_ci']/GAS_EF_TH:.2f}, "
              f"Foss={min(f_vals)/GAS_EF_TH:.2f}-{max(f_vals)/GAS_EF_TH:.2f}, "
              f"NL={max(0.0, min(nl_vals))/GAS_EF_TH:.2f}-{max(nl_vals)/GAS_EF_TH:.2f} "
              f"(illustr. continental 400 kg/MWh -> {400.0/GAS_EF_TH:.2f})")

    def run_hyb(ds, cur, label, cop, lin_p, dem_t, gas_th, mf, fx, fixed_add=0.0, exact_be_tier=False, max_gas=10.0, gas_extra_co2_note=None):
        pl = make_plant(cop, 0.8, 8.0, gas_eff=1.0, gas_price=gas_th, max_gas=max_gas)
        base_bill = 8760.0 * gas_th
        sol = solve_lp(pl, lin_p, dem_t)
        bill = sol["cost"] + fixed_add
        if exact_be_tier and sol["elec_mwh"] < 1000.0:
            # Exact comparison against tiered excise with linear B3/B2/B1 or 100% gas fallback
            bill = sol["cost"] - sol["elec_mwh"] * BE_ACC_B4 + be_acc_annual(sol["elec_mwh"])
            if bill >= base_bill:
                bill = base_bill
                sol = dict(sol, e=np.zeros(8760), g=np.ones(8760), elec_mwh=0.0, gas_mwh=8760.0)
        sav = base_bill - bill
        gas_pct = 100.0 * sol["gas_mwh"] / 8760.0
        cd = co2_deltas(sol["e"], sol["g"], np.zeros(8760), np.ones(8760), ds["price_eur"], mf, mf["avg_ci"])
        pb = payback_range(sav, fx, 8.0, 0.8, 0.0, is_hybrid=True)
        # Illustrative continental margin sensitivity (400 kg/MWh when P_eur > 0)
        xb400 = np.where(ds["price_eur"] <= 0.0, 0.0, 400.0)
        co2_xb = 100.0 * ((float(sol["e"] @ xb400) + (sol["gas_mwh"] - 8760.0) * GAS_EF_TH) / 1000.0) / cd["base_t"]
        extra = f" | XB400={co2_xb:+5.1f}%" if gas_extra_co2_note else ""
        print(f"    {label:34s}: sav {cur} {sav:10,.0f} gas={gas_pct:5.1f}% "
              f"AvgCI={cd['avg']:+6.1f}% Foss={cd['foss']:+6.1f}% CurtP0={cd['cp0']:+6.1f}% CurtNL={cd['cnl']:+6.1f}% pb={pb:>9s} yr{extra}")

    # SE3 hybrids
    print(f"\n  SE3 Gas Boiler: Non-ETS SEK {SE_GAS_NONETS_TH:.2f}/MWh_th ({SE_GAS_NONETS_TH*8760:,.0f}/yr) | "
          f"ETS+etax {SE_GAS_ETS_TH:.2f}/MWh_th ({SE_GAS_ETS_TH*8760:,.0f}/yr) | ETS_noE {SE_GAS_ETS_NOE_TH:.2f}/MWh_th")
    se_t200_r = se_ref(1.0 / cops["se_stockholm"]["c90"])[1]
    run_hyb(se3, "SEK", "SE3 Stockholm 90C l10l_ind NonETS", cops["se_stockholm"]["c90"],
            se3["price"] + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_all_dem, SE_GAS_NONETS_TH, mefs["SE3"], FX_EUR_SEK, gas_extra_co2_note=True)
    run_hyb(se3, "SEK", "SE3 Stockholm 90C l10l_std NonETS", cops["se_stockholm"]["c90"],
            se3["price"] + SE_L10L_VAR_MWH + SE_ELTAX_STD, se_all_dem, SE_GAS_NONETS_TH, mefs["SE3"], FX_EUR_SEK, gas_extra_co2_note=True)
    run_hyb(se3, "SEK", "SE3 Stockholm 90C top200_ind NonET", cops["se_stockholm"]["c90"],
            se3["price"] + SE_ELTAX_IND, [(se_t200, se_t200_r)], SE_GAS_NONETS_TH, mefs["SE3"], FX_EUR_SEK, gas_extra_co2_note=True)
    run_hyb(se3, "SEK", "SE3 Stockholm 90C l10l_ind ETS+et", cops["se_stockholm"]["c90"],
            se3["price"] + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_all_dem, SE_GAS_ETS_TH, mefs["SE3"], FX_EUR_SEK, gas_extra_co2_note=True)
    run_hyb(se3, "SEK", "SE3 Stockholm 90C l10l_ind ETS_noE", cops["se_stockholm"]["c90"],
            se3["price"] + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_all_dem, SE_GAS_ETS_NOE_TH, mefs["SE3"], FX_EUR_SEK, gas_extra_co2_note=True)
    run_hyb(se3, "SEK", "SE3 Gothenburg 90C l10l_ind NonETS", cops["se_gothenburg"]["c90"],
            se3["price"] + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_all_dem, SE_GAS_NONETS_TH, mefs["SE3"], FX_EUR_SEK, gas_extra_co2_note=True)
    run_hyb(se3, "SEK", "SE3 Stockholm 60C l10l_ind NonETS", cops["se_stockholm"]["c60"],
            se3["price"] + SE_L10L_VAR_MWH + SE_ELTAX_IND, se_all_dem, SE_GAS_NONETS_TH, mefs["SE3"], FX_EUR_SEK, gas_extra_co2_note=True)

    # NO2 hybrids
    print(f"\n  NO2 Gas Boiler: Non-ETS NOK {NO_GAS_NONETS_TH:.2f}/MWh_th ({NO_GAS_NONETS_TH*8760:,.0f}/yr) | "
          f"ETS {NO_GAS_ETS_TH:.2f}/MWh_th ({NO_GAS_ETS_TH*8760:,.0f}/yr)")
    no_t200_r = no_ref(1.0 / cops["no_kristiansand"]["c90"])[1]
    run_hyb(no2, "NOK", "NO2 Kristians. 90C glitre_ind NonE", cops["no_kristiansand"]["c90"],
            no2["price"] + NO_GLITRE_VAR_MWH + NO_ELTAX_IND, no_all_dem, NO_GAS_NONETS_TH, mefs["NO2"], FX_EUR_NOK, gas_extra_co2_note=True)
    run_hyb(no2, "NOK", "NO2 Kristians. 90C glitre_std NonE", cops["no_kristiansand"]["c90"],
            no2["price"] + NO_GLITRE_VAR_MWH + no_std_tax, no_all_dem, NO_GAS_NONETS_TH, mefs["NO2"], FX_EUR_NOK, gas_extra_co2_note=True)
    run_hyb(no2, "NOK", "NO2 Kristians. 90C top200_ind NonE", cops["no_kristiansand"]["c90"],
            no2["price"] + NO_ELTAX_IND, [(no_t200, no_t200_r)], NO_GAS_NONETS_TH, mefs["NO2"], FX_EUR_NOK, gas_extra_co2_note=True)
    run_hyb(no2, "NOK", "NO2 Kristians. 90C glitre_ind ETS", cops["no_kristiansand"]["c90"],
            no2["price"] + NO_GLITRE_VAR_MWH + NO_ELTAX_IND, no_all_dem, NO_GAS_ETS_TH, mefs["NO2"], FX_EUR_NOK, gas_extra_co2_note=True)
    run_hyb(no2, "NOK", "NO2 Stavanger  90C glitre_ind NonE", cops["no_stavanger"]["c90"],
            no2["price"] + NO_GLITRE_VAR_MWH + NO_ELTAX_IND, no_all_dem, NO_GAS_NONETS_TH, mefs["NO2"], FX_EUR_NOK, gas_extra_co2_note=True)

    # BE hybrids
    print(f"\n  BE Gas Boiler: Non-ETS(non-EBO) EUR {BE_GAS_NONETS_TH:.2f}/MWh_th ({BE_GAS_NONETS_TH*8760:,.0f}/yr) | "
          f"ETS(EBO) {BE_GAS_ETS_TH:.2f}/MWh_th ({BE_GAS_ETS_TH*8760:,.0f}/yr)")
    be_t200_r = be_ref(1.0 / cops["be_antwerp"]["c90"])[1]
    run_hyb(be, "EUR", "BE Antwerp 90C fluv_std NonETS", cops["be_antwerp"]["c90"],
            be["price"] + BE_FLUV_ODV_IND + BE_ACC_B4, be_all_dem, BE_GAS_NONETS_TH, mefs["BE"], 1.0, fixed_add=BE_ACC_T123_FIXED, exact_be_tier=True)
    run_hyb(be, "EUR", "BE Antwerp 90C fluv_hst NonETS", cops["be_antwerp"]["c90"],
            be["price"] + BE_FLUV_ODV_IND + BE_ACC_B5, be_all_dem, BE_GAS_NONETS_TH, mefs["BE"], 1.0)
    run_hyb(be, "EUR", "BE Antwerp 90C top200_std NonETS", cops["be_antwerp"]["c90"],
            be["price"] + BE_ACC_B4, [(be_t200, be_t200_r)], BE_GAS_NONETS_TH, mefs["BE"], 1.0, fixed_add=BE_ACC_T123_FIXED, exact_be_tier=True)
    run_hyb(be, "EUR", "BE Antwerp 90C top200_hst NonETS", cops["be_antwerp"]["c90"],
            be["price"] + BE_ACC_B5, [(be_t200, be_t200_r)], BE_GAS_NONETS_TH, mefs["BE"], 1.0)
    run_hyb(be, "EUR", "BE Antwerp 90C fluv_hst ETS", cops["be_antwerp"]["c90"],
            be["price"] + BE_FLUV_ODV_IND + BE_ACC_B5, be_all_dem, BE_GAS_ETS_TH, mefs["BE"], 1.0)
    run_hyb(be, "EUR", "BE Antwerp 90C top200_hst ETS", cops["be_antwerp"]["c90"],
            be["price"] + BE_ACC_B5, [(be_t200, be_t200_r)], BE_GAS_ETS_TH, mefs["BE"], 1.0)
    run_hyb(be, "EUR", "BE Antwerp 60C fluv_hst NonETS", cops["be_antwerp"]["c60"],
            be["price"] + BE_FLUV_ODV_IND + BE_ACC_B5, be_all_dem, BE_GAS_NONETS_TH, mefs["BE"], 1.0)
    run_hyb(be, "EUR", "BE Waste-Heat 3.5 fluv_hst NonETS", 3.5,
            be["price"] + BE_FLUV_ODV_IND + BE_ACC_B5, be_all_dem, BE_GAS_NONETS_TH, mefs["BE"], 1.0)
    run_hyb(be, "EUR", "BE Liege 90C top200_hst ETS", cops["be_liege"]["c90"],
            be["price"] + BE_ACC_B5, [(be_t200, be_t200_r)], BE_GAS_ETS_TH, mefs["BE"], 1.0)

    print("\nDONE SE3, NO2 & BE 2024-2025 AUDIT")


if __name__ == "__main__":
    main()
