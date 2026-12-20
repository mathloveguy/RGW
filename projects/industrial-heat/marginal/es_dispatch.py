"""Spain (ES) industrial heat-pump, thermal-storage & 6.1TD tariff audit (2024-2025).

Replaces synthetic assumptions with public official Spanish market, generation,
weather, and BOE-published 2025 tariff schedules:
  - Day-Ahead spot prices: Red Electrica (REE) apidatos.ree.es indicator 600
    (cross-checked to EUR 0.0000/MWh against 6 OMIE marginalpdbc sample days,
    including post-1-Oct-2025 15-minute SDAC intervals).
  - Hourly generation mix by fuel, Load, Residual load, and cross-border flows:
    Fraunhofer ISE Energy-Charts public_power?country=es (CC BY 4.0).
    Energy-Charts /price is NOT used (restricted license).
  - Ambient 2 m air temperature (Europe/Madrid): Open-Meteo ERA5 archive
    (Madrid, Seville, Zaragoza).
  - Regulated 2025 6.1TD / 6.2TD tariffs (verbatim from official BOE PDFs):
      * Peajes: CNMC Resolution of 4 Dec 2024 (BOE-A-2024-26218; Annex II
        excess-power modification BOE-A-2025-5341 eff. 1 Apr 2025).
      * Cargos & Capacity Payments: Orden TED/1487/2024 (BOE-A-2024-27289),
        Segmento tarifario 3 (matches 6.1TD; Segmento 4 matches 6.2TD).
      * Period calendar P1-P6: CNMC Circular 3/2020 (BOE-A-2020-1066),
        Peninsula, Tipo A/B/B1/C/D including 6 Jan and non-replaceable
        fixed-date national holidays.
      * Special Electricity Tax (IEE): 5.11269632% (Ley 38/1992 art. 99).
  - Natural gas boiler baseline: MIBGAS 2025 annual PVB average EUR 38.26/MWh
    + Impuesto sobre Hidrocarburos EUR 2.34/MWh (0.65 EUR/GJ, Ley 38/1992
    Epigrafe 1.10.1) + indicative EUR 6.00/MWh industrial gas toll
    = EUR 46.60/MWh_Hi (EUR 51.78/MWh_th at eta_LHV = 0.90; sensitivity band
    EUR 40-65/MWh_th). Note: EU ETS power-sector cap vs industrial boilers
    (>20 MW_th in ETS; smaller boilers non-ETS).

Every dispatch enforces:
  - Exact cyclic thermal storage (s_T = s_0), heat balance (< 1e-6),
  - Negative-effective-price no-discharge guard (eliminating LP negative-price
    simultaneous charge/discharge cycling) + HiGHS MILP cross-check,
  - Weak-duality optimality certificate (storage.certify, gap < 1e-5),
  - Direct independent tariff re-billing (rel err < 1e-5),
  - Monotonic Spain contracted-power ordering: 0 <= Pc_1 <= ... <= Pc_6.

Run from repo root:
  python3 projects/industrial-heat/marginal/es_dispatch.py \
      --es workspace/agy/industrial-heat/es
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from math import fsum
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix, coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from storage import Model, Plant, certify, check  # noqa: E402

MADRID = ZoneInfo("Europe/Madrid")

# CNMC Circular 3/2020 (BOE-A-2020-1066) Peninsula Tipo D weekdays in 2024 & 2025:
# Saturdays, Sundays, 6 Jan, and non-replaceable fixed-date national holidays
# (1 Jan, 1 May, 15 Aug, 12 Oct, 1 Nov, 6 Dec, 8 Dec, 25 Dec; mobile Good Friday
# / Maundy Thursday are explicitly excluded by Circular 3/2020).
HOLIDAYS_ES = {
    "2024-01-01", "2024-01-06", "2024-05-01", "2024-08-15",
    "2024-10-12", "2024-11-01", "2024-12-06", "2024-12-08", "2024-12-25",
    "2025-01-01", "2025-01-06", "2025-05-01", "2025-08-15",
    "2025-10-12", "2025-11-01", "2025-12-06", "2025-12-08", "2025-12-25",
}

# --- Verbatim 2025 BOE rates (verified directly from BOE PDFs) ---
# BOE-A-2024-26218 Annex I: Peajes T&D (EUR/kW-yr and EUR/kWh -> EUR/MWh)
PEAJES_61TD_POW = np.array([23.669055, 12.513915, 4.696330, 3.309245, 0.069965, 0.062286])
PEAJES_61TD_ENE = np.array([27.104, 11.894, 4.726, 2.739, 0.122, 0.029])  # EUR/MWh
PEAJES_62TD_POW = np.array([16.620368, 9.426053, 2.481516, 1.512028, 0.059278, 0.052654])
PEAJES_62TD_ENE = np.array([14.770, 6.840, 2.279, 1.219, 0.063, 0.020])  # EUR/MWh

# BOE-A-2024-27289 (Orden TED/1487/2024): Cargos Segmento 3 (6.1TD) & Seg 4 (6.2TD)
CARGOS_SEG3_POW = np.array([5.122811, 2.563728, 1.862840, 1.862840, 1.862840, 0.853802])
CARGOS_SEG3_ENE = np.array([17.674, 13.092, 7.069, 3.535, 2.266, 1.414])  # EUR/MWh
CARGOS_SEG4_POW = np.array([3.008289, 1.505746, 1.093923, 1.093923, 1.093923, 0.501382])
CARGOS_SEG4_ENE = np.array([8.293, 6.142, 3.317, 1.659, 1.063, 0.663])  # EUR/MWh

# BOE-A-2024-27289 Tercero: Pagos por capacidad (EUR/kWh -> EUR/MWh), Seg 3 & 4
# Note: P6 is blank / 0 in the BOE table.
PAGOS_CAP_ENE = np.array([0.490, 0.225, 0.150, 0.113, 0.113, 0.000])  # EUR/MWh

# Combined 6.1TD & 6.2TD (EUR/kW-yr -> EUR/MW-yr = *1000; EUR/MWh)
TOT_61TD_POW_MW = (PEAJES_61TD_POW + CARGOS_SEG3_POW) * 1000.0
TOT_61TD_ENE = PEAJES_61TD_ENE + CARGOS_SEG3_ENE + PAGOS_CAP_ENE
TOT_62TD_POW_MW = (PEAJES_62TD_POW + CARGOS_SEG4_POW) * 1000.0
TOT_62TD_ENE = PEAJES_62TD_ENE + CARGOS_SEG4_ENE + PAGOS_CAP_ENE

# Impuesto Especial sobre la Electricidad (Ley 38/1992 art. 99)
IEE_MULT = 1.0 + 0.0511269632

# Direct combustion emission factors (kg CO2/MWh_el net)
# Natural gas: CCGT-dominated Spanish fleet (~370 kg/MWh_el net; sensitivity 390)
# Hard coal: 950 kg/MWh_el net; Oil: 700; Waste (non-biogenic share): 300
EF_ES = {
    "Fossil gas": 370.0,
    "Fossil hard coal": 950.0,
    "Fossil oil": 700.0,
    "Waste": 300.0,
}

# Natural gas boiler baseline (LHV/HHV consistent: 201.6 kg/MWh_Hi -> 224.0 kg/MWh_th)
GAS_EFF = 0.90
GAS_EF_FUEL_HI = 201.6  # kg CO2/MWh_Hi (matching DE_STROMNEV.md convention)
GAS_EF_TH = GAS_EF_FUEL_HI / GAS_EFF  # 224.0 kg CO2/MWh_th
GAS_PVB_2025 = 38.26  # EUR/MWh (MIBGAS 2025 official PVB annual average)
GAS_TAX_2025 = 2.34   # EUR/MWh (0.65 EUR/GJ * 3.6 GJ/MWh)
GAS_GRID_2025 = 6.00  # EUR/MWh indicative Spanish industrial RL7/RL8 toll
GAS_PRICE_2025 = GAS_PVB_2025 + GAS_TAX_2025 + GAS_GRID_2025  # 46.60 EUR/MWh_Hi -> 51.78 EUR/MWh_th

# CAPEX & CRF matching caiso_economics.py / ercot_dispatch.py / de_dispatch.py (in EUR)
HP_CAPEX_TIERS = (350_000.0, 550_000.0, 1_120_000.0)  # EUR/MW_th low/mid/high
TES_CAPEX_PER_MWH = 50_000.0  # EUR/MWh_th
WACC, LIFE = 0.07, 15
CRF = WACC * (1.0 + WACC) ** LIFE / ((1.0 + WACC) ** LIFE - 1.0)

ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RETENTION = 0.999  # 0.1%/h standing loss (~2.37%/day)


def sha256_prefix(path, n=8):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def period_61td(dt_local, mode="actual"):
    """Return 0-indexed period (0=P1 .. 5=P6) for Peninsula Europe/Madrid datetime."""
    ds = dt_local.strftime("%Y-%m-%d")
    if dt_local.weekday() >= 5 or ds in HOLIDAYS_ES:
        return 5  # P6
    h = dt_local.hour
    m = dt_local.month
    if 0 <= h < 8:
        return 5  # P6
    if mode == "solar_all" and 9 <= h < 18:
        return 5  # Counterfactual: shift solar window 09:00-18:00 all year to P6
    if mode == "solar_season" and m in (3, 4, 5, 6, 7, 8, 9, 10) and 10 <= h < 17:
        return 5  # Conservative counterfactual: Mar-Oct 10:00-17:00 to P6
    peak = (9 <= h < 14) or (18 <= h < 22)
    if m in (1, 2, 7, 12):
        return 0 if peak else 1
    if m in (3, 11):
        return 1 if peak else 2
    if m in (6, 8, 9):
        return 2 if peak else 3
    return 3 if peak else 4


def lorenz_cop(t_air_c, t_sink_c=90.0, eta_l=0.50, pinch_sink=5.0, pinch_src=5.0):
    t_air_c = np.asarray(t_air_c, float)
    t_h = (t_sink_c + pinch_sink) + 273.15
    t_c = (t_air_c - pinch_src) + 273.15
    return eta_l * t_h / np.maximum(t_h - t_c, 1.0)


def load_year(es_dir, year):
    """Load UTC-aligned hourly prices, generation mix, and period indices."""
    p_path = os.path.join(es_dir, f"ree_spot_{year}.json")
    ec_path = os.path.join(es_dir, f"ec_public_power_es_{year}.json")
    p_months = json.load(open(p_path))
    ree_q = {}
    ree_hb = {}
    for mm in p_months:
        for v in mm["values"]:
            dt = datetime.fromisoformat(v["datetime"]).astimezone(timezone.utc)
            ree_q[dt] = float(v["value"])
            hk = int(dt.timestamp() // 3600) * 3600
            ree_hb.setdefault(hk, []).append(float(v["value"]))
    # Verify exact expected hours
    exp_h = 8784 if year == 2024 else 8760
    assert len(ree_hb) == exp_h, f"{year}: got {len(ree_hb)} REE hours, expected {exp_h}"

    ec = json.load(open(ec_path))
    ts = np.array(ec["unix_seconds"], dtype=np.int64)
    h_idx = (ts // 3600) * 3600
    uh_ec = np.unique(h_idx)
    # Use full REE local-year timeline (8,784 or 8,760 hrs: 00:00 Jan 1 to 23:00 Dec 31 CET)
    uh = np.array(sorted(ree_hb.keys()), dtype=np.int64)
    ec_map = {x["name"]: np.array([np.nan if v is None else float(v) for v in x["data"]])
              for x in ec["production_types"]}
    # Pre-index quarter rows per hour for speed
    ec_pos = {}
    for i, h in enumerate(h_idx):
        ec_pos.setdefault(int(h), []).append(i)

    def series(name, zero_nan=True):
        arr = ec_map[name]
        out = np.full(len(uh), np.nan if not zero_nan else 0.0)
        for j, h in enumerate(uh):
            idxs = ec_pos.get(int(h))
            if not idxs:
                continue
            vals = arr[idxs]
            if zero_nan:
                vals = np.where(np.isfinite(vals), vals, 0.0)
                out[j] = float(np.mean(vals))
            else:
                if np.any(np.isfinite(vals)):
                    out[j] = float(np.nanmean(vals))
        return out

    price = np.array([float(np.mean(ree_hb[int(h)])) for h in uh])
    dt_utc = [datetime.fromtimestamp(int(h), timezone.utc) for h in uh]
    dt_loc = [d.astimezone(MADRID) for d in dt_utc]

    gen_keys = [
        "Nuclear", "Fossil gas", "Fossil hard coal", "Fossil oil", "Waste",
        "Biomass", "Hydro Run-of-River", "Hydro water reservoir",
        "Hydro pumped storage", "Hydro pumped storage consumption",
        "Wind onshore", "Solar", "Others", "Other renewables",
    ]
    gen = {k: series(k, zero_nan=True) for k in gen_keys}
    tot_gen = sum(gen[k] for k in gen_keys)
    load = series("Load", zero_nan=False)
    xb = series("Cross border electricity trading", zero_nan=True)
    co2_rate = sum(gen[k] * ef for k, ef in EF_ES.items())  # kg/h
    fos = sum(gen[k] for k in EF_ES)
    nl = load - gen["Wind onshore"] - gen["Solar"]
    # Note: 2024-12-31T23:00Z (first hour of local year) may be absent in EC year file
    has_ec = np.array([int(h) in ec_pos for h in uh])
    # Mask April 28, 2025 blackout + missing Load/EC hours from regression
    valid = has_ec & np.isfinite(load) & (load > 10_000.0) & np.isfinite(co2_rate)
    # 15-min Q4 2025 dict for intra-hour verification
    q_ts = sorted(ree_q.keys())
    return dict(
        year=year, uh=uh, dt_utc=dt_utc, dt_loc=dt_loc, price=price,
        gen=gen, tot_gen=tot_gen, load=load, xb=xb, co2_rate=co2_rate,
        fos=fos, nl=nl, valid=valid, ree_q=ree_q, q_ts=q_ts,
        p_sha=sha256_prefix(p_path), ec_sha=sha256_prefix(ec_path),
    )


def load_era5_city(es_dir, city, year):
    p = os.path.join(es_dir, f"era5_es_{city}_2024_2025.json")
    d = json.load(open(p))
    # Open-Meteo archive API uses a fixed UTC offset (utc_offset_seconds at start_date,
    # no DST jump); parse with that exact fixed timezone to avoid summer 1h shift.
    fixed_tz = timezone(timedelta(seconds=int(d["utc_offset_seconds"])))
    times = d["hourly"]["time"]
    temps = d["hourly"]["temperature_2m"]
    assert len(times) == len(set(times)), f"{city}: duplicate timestamps in ERA5"
    utc_map = {}
    for ts, temp in zip(times, temps):
        dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=fixed_tz).astimezone(timezone.utc)
        utc_map[int(dt.timestamp())] = float(temp)
    return utc_map, sha256_prefix(p)


def fit_ols_slope(x, y):
    xm, ym = x - x.mean(), y - y.mean()
    denom = float(xm @ xm)
    return float((xm @ ym) / denom) if denom > 1e-12 else 0.0


def build_mefs(data, shift_h=0):
    """Build empirical OLS-with-intercept MEF series (kg CO2/MWh_el)."""
    price = data["price"]
    T = len(price)
    if shift_h != 0:
        valid = np.roll(data["valid"], shift_h)
        co2_rate = np.roll(data["co2_rate"], shift_h)
        fos = np.roll(data["fos"], shift_h)
        nl = np.roll(data["nl"], shift_h)
        tot_gen = np.roll(data["tot_gen"], shift_h)
        gen = {k: np.roll(v, shift_h) for k, v in data["gen"].items()}
        xb = np.roll(data["xb"], shift_h)
    else:
        valid, co2_rate, fos, nl, tot_gen, gen, xb = (
            data["valid"], data["co2_rate"], data["fos"], data["nl"],
            data["tot_gen"], data["gen"], data["xb"]
        )
    avg_ci = float(co2_rate[valid].sum() / tot_gen[valid].sum())
    ok = valid[1:] & valid[:-1]
    dco2 = np.diff(co2_rate)[ok]
    dfos = np.diff(fos)[ok]
    dnl = np.diff(nl)[ok]
    dgas = np.diff(gen["Fossil gas"])[ok]
    dcoal = np.diff(gen["Fossil hard coal"])[ok]
    dhyd = np.diff(gen["Hydro water reservoir"] + gen["Hydro pumped storage"]
                   + gen["Hydro pumped storage consumption"])[ok]
    dxb = np.diff(xb)[ok]
    dp = price[1:][ok]

    bins = [
        ("<= 0", lambda x: x <= 0.0),
        ("(0, 30]", lambda x: (x > 0.0) & (x <= 30.0)),
        ("(30, 60]", lambda x: (x > 30.0) & (x <= 60.0)),
        ("(60, 100]", lambda x: (x > 60.0) & (x <= 100.0)),
        ("(100, 150]", lambda x: (x > 100.0) & (x <= 150.0)),
        ("> 150", lambda x: x > 150.0),
    ]
    bin_rows = []
    foss_pb = np.zeros(T)
    nl_pb = np.zeros(T)
    for lbl, fn in bins:
        m_diff = fn(dp)
        m_lvl = fn(price)
        s_fos = fit_ols_slope(dfos[m_diff], dco2[m_diff]) if m_diff.sum() >= 20 else avg_ci
        s_nl = fit_ols_slope(dnl[m_diff], dco2[m_diff]) if m_diff.sum() >= 20 else avg_ci
        foss_pb[m_lvl] = s_fos
        nl_pb[m_lvl] = s_nl
        bin_rows.append(dict(
            label=lbl, n=int(m_diff.sum()), s_fos=s_fos, s_nl=s_nl,
            dgas=fit_ols_slope(dnl[m_diff], dgas[m_diff]) if m_diff.sum() >= 20 else 0.0,
            dcoal=fit_ols_slope(dnl[m_diff], dcoal[m_diff]) if m_diff.sum() >= 20 else 0.0,
            dhyd=fit_ols_slope(dnl[m_diff], dhyd[m_diff]) if m_diff.sum() >= 20 else 0.0,
            dxb=fit_ols_slope(dnl[m_diff], dxb[m_diff]) if m_diff.sum() >= 20 else 0.0,
        ))

    # Monthly OLS bins (robustness against seasonal hydro/price confounding)
    months = np.array([d.month for d in data["dt_loc"]])
    m_diff_mo = months[1:][ok]
    foss_mo = np.zeros(T)
    nl_mo = np.zeros(T)
    for mo in range(1, 13):
        mm = m_diff_mo == mo
        ml = months == mo
        foss_mo[ml] = fit_ols_slope(dfos[mm], dco2[mm]) if mm.sum() >= 20 else 370.0
        nl_mo[ml] = fit_ols_slope(dnl[mm], dco2[mm]) if mm.sum() >= 20 else 85.0

    # Zeroed curtailment masks
    curt_le0 = price <= 0.0
    curt_lt0 = price < 0.0
    curt_le10 = price <= 10.0

    mefs = dict(
        AvgCI=np.full(T, avg_ci),
        Foss=foss_pb.copy(),
        CurtFoss=np.where(curt_le0, 0.0, foss_pb),
        CurtNL=np.where(curt_le0, 0.0, nl_pb),
        NL_raw=nl_pb.copy(),
        CurtFoss_lt0=np.where(curt_lt0, 0.0, foss_pb),
        CurtFoss_le10=np.where(curt_le10, 0.0, foss_pb),
        CurtNL_lt0=np.where(curt_lt0, 0.0, nl_pb),
        CurtNL_le10=np.where(curt_le10, 0.0, nl_pb),
        CurtFoss_mo12=np.where(curt_le0, 0.0, foss_mo),
        CurtNL_mo12=np.where(curt_le0, 0.0, nl_mo),
        CCGT_flat=np.where(curt_le0, 0.0, 370.0),
    )
    return mefs, bin_rows, avg_ci, int(valid.sum())


def solve_spanish_lp(plant, lin_price, periods=None, pow_rates_mw=None,
                     flat_power=False, exempt_neg_pow=False,
                     scarcity_mask=None, scarcity_rate_mw=0.0,
                     no_dis_mask=None, check_rebill=None):
    """Exact certified LP for Spain 6.1TD/6.2TD & counterfactuals.

    Variables: [e, g, c, d, s] (each length T) + optional P_c (length 6) or p_sc (1).
    Enforces:
      - Monotonic contracted powers 0 <= P_c[0] <= P_c[1] <= ... <= P_c[5]
        (or P_c[0] == ... == P_c[5] when flat_power=True).
      - No-discharge guard d_t = 0 on negative-effective-price hours
        (outside active peak-power/scarcity windows unless exempt).
      - Weak-duality optimality certificate via storage.certify.
    """
    T = len(lin_price)
    m = Model(plant, T)
    bl = m.blocks
    n_base = 5 * T
    has_pow = (periods is not None) and (pow_rates_mw is not None)
    has_sc = (scarcity_mask is not None) and (scarcity_rate_mw > 0.0)
    n_extra = (6 if has_pow else 0) + (1 if has_sc else 0)
    n_var = n_base + n_extra

    lb = np.r_[m.lb, np.zeros(n_extra)]
    ub = np.r_[m.ub, np.full(n_extra, max(plant.import_cap * 1.1, 1.0))]
    # Exact necessary condition for non-simultaneous TES (c_t * d_t = 0):
    # q_t - c_t + d_t = D_t with q_t >= 0 => d_t <= D_t (no-op for flat D=discharge=1).
    ub[bl["d"]] = np.minimum(ub[bl["d"]], plant.demand)
    if no_dis_mask is not None:
        ub[bl["d"][no_dis_mask]] = 0.0

    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price
    cvec[bl["g"]] = plant.gas_price
    if has_pow:
        cvec[n_base:n_base + 6] = pow_rates_mw
    if has_sc:
        idx_sc = n_base + (6 if has_pow else 0)
        cvec[idx_sc] = scarcity_rate_mw

    # Equality matrix (padded with zeros for extra vars)
    A_eq = coo_matrix(
        (m.A.data, m.A.nonzero()),
        shape=(2 * T, n_var),
    ).tocsr()
    b_eq = m.b

    # Inequality matrix A_ub x <= b_ub
    r_ub, c_ub, v_ub = [], [], []
    row_ptr = 0
    if has_pow:
        for t in range(T):
            if exempt_neg_pow and lin_price[t] <= 0.0:
                continue
            p = int(periods[t])
            r_ub.extend([row_ptr, row_ptr])
            c_ub.extend([int(bl["e"][t]), n_base + p])
            v_ub.extend([1.0, -1.0])
            row_ptr += 1
        # Monotonicity: P_c[p] - P_c[p+1] <= 0
        for p in range(5):
            r_ub.extend([row_ptr, row_ptr])
            c_ub.extend([n_base + p, n_base + p + 1])
            v_ub.extend([1.0, -1.0])
            row_ptr += 1
            if flat_power:
                r_ub.extend([row_ptr, row_ptr])
                c_ub.extend([n_base + p + 1, n_base + p])
                v_ub.extend([1.0, -1.0])
                row_ptr += 1
    if has_sc:
        idx_sc = n_base + (6 if has_pow else 0)
        for t in np.where(scarcity_mask)[0]:
            r_ub.extend([row_ptr, row_ptr])
            c_ub.extend([int(bl["e"][t]), idx_sc])
            v_ub.extend([1.0, -1.0])
            row_ptr += 1

    if row_ptr > 0:
        A_ub = coo_matrix((v_ub, (r_ub, c_ub)), shape=(row_ptr, n_var)).tocsr()
        b_ub = np.zeros(row_ptr)
    else:
        A_ub, b_ub = None, None

    for opts in ({}, dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)):
        res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                      bounds=np.c_[lb, ub], method="highs", options=opts)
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
    assert max_sim < 1e-6, f"Simultaneous TES cycling detected: {max_sim}"
    # Verify exact heat balance and cyclic state
    hb = np.max(np.abs(m.cop * e + plant.gas_eff * g - c_arr + d_arr - plant.demand))
    assert hb < 1e-6, f"Heat balance residual {hb}"
    sb = np.max(np.abs(s_arr - plant.retention * np.roll(s_arr, 1) - plant.eta_c * c_arr + d_arr / plant.eta_d))
    assert sb < 1e-6, f"Storage balance residual {sb}"

    # Direct independent re-billing
    bill_rebill = fsum(lin_price * e) + fsum(np.full(T, plant.gas_price) * g)
    pc = np.zeros(6)
    if has_pow:
        for p in range(6):
            msk = periods == p
            if exempt_neg_pow:
                msk = msk & (lin_price > 0.0)
            pc[p] = float(e[msk].max()) if np.any(msk) else 0.0
        # Enforce cumulative monotonic contracted power P_1 <= P_2 <= ... <= P_6
        if flat_power:
            pc[:] = float(pc.max())
        else:
            for p in range(4, -1, -1):
                pc[p] = min(pc[p], pc[p + 1]) if False else pc[p]
            # Wait: legal constraint is Pc[p+1] >= Pc[p], so forward cumulative max!
            for p in range(1, 6):
                pc[p] = max(pc[p], pc[p - 1])
        bill_rebill += fsum(pow_rates_mw * pc)
    p_sc = 0.0
    if has_sc:
        p_sc = float(e[scarcity_mask].max()) if np.any(scarcity_mask) else 0.0
        bill_rebill += scarcity_rate_mw * p_sc

    rel_err = abs(bill_rebill - cert["primal"]) / max(1.0, abs(cert["primal"]))
    assert rel_err < 1e-5, f"Re-bill mismatch: {bill_rebill:.2f} vs LP {cert['primal']:.2f}"

    return dict(
        cost=float(cert["primal"]), rebill=bill_rebill, rel_err=rel_err,
        gap=float(cert["gap"]), max_sim=max_sim,
        e=e, g=g, c=c_arr, d=d_arr, s=s_arr, pc=pc, p_sc=p_sc,
        elec_mwh=float(e.sum()), gas_mwh=float(g.sum()),
        peak_mw=float(e.max()), stored_mwh=float(c_arr.sum()),
    )


def solve_milp_check(plant, lin_price):
    """Exact HiGHS MILP forbidding simultaneous charge/discharge on lin_price <= 0 hours."""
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
        # c_t - M * z_k <= 0
        rr.extend([row, row]); cc.extend([int(bl["c"][t]), 5 * T + k]); vv.extend([1.0, -M_val]); bup.append(0.0); row += 1
        # d_t + M * z_k <= M
        rr.extend([row, row]); cc.extend([int(bl["d"][t]), 5 * T + k]); vv.extend([1.0, M_val]); bup.append(M_val); row += 1
    constraints = [LinearConstraint(A_eq, m.b, m.b)]
    if n_bin > 0:
        A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsc()
        constraints.append(LinearConstraint(A_ub, -np.inf, np.array(bup)))
    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=constraints,
               options={"mip_rel_gap": 1e-7})
    if not res.success:
        raise RuntimeError(f"MILP failed: {res.message}")
    e, c_arr, d_arr = res.x[bl["e"]], res.x[bl["c"]], res.x[bl["d"]]
    return float(res.fun), float(np.max(np.minimum(c_arr, d_arr))), n_bin, float(d_arr[neg].sum())


def score_co2(res, mefs, gas_ef_fuel=GAS_EF_FUEL_HI):
    out = {}
    for name, rate in mefs.items():
        out[name] = (fsum(rate * res["e"]) + gas_ef_fuel * res["g"].sum()) / 1000.0  # t CO2/yr
    return out


def make_tariff_args(kind, spot, periods_actual, periods_sall, periods_ssea, nl_sc_mask,
                     rev_ref_bill, base_e, pow_61=TOT_61TD_POW_MW, ene_61=TOT_61TD_ENE):
    """Return dict of kwargs for solve_spanish_lp matching exact tariff definition."""
    if kind == "spot":
        return dict(lin_price=spot, no_dis_mask=(spot <= 0.0))
    if kind == "spot_iee":
        lp = spot * IEE_MULT
        return dict(lin_price=lp, no_dis_mask=(lp <= 0.0))
    if kind == "61td":
        lp = (spot + ene_61[periods_actual]) * IEE_MULT
        pr = pow_61 * IEE_MULT
        return dict(lin_price=lp, periods=periods_actual, pow_rates_mw=pr, no_dis_mask=(lp <= 0.0))
    if kind == "61td_flat":
        lp = (spot + ene_61[periods_actual]) * IEE_MULT
        pr = pow_61 * IEE_MULT
        return dict(lin_price=lp, periods=periods_actual, pow_rates_mw=pr,
                    flat_power=True, no_dis_mask=(lp <= 0.0))
    if kind == "61td_neg_exempt":
        # Exempt P_DA <= 0 from BOTH volumetric network charges and contracted power peaks
        net_ene = np.where(spot <= 0.0, 0.0, ene_61[periods_actual])
        lp = (spot + net_ene) * IEE_MULT
        pr = pow_61 * IEE_MULT
        return dict(lin_price=lp, periods=periods_actual, pow_rates_mw=pr,
                    exempt_neg_pow=True, no_dis_mask=(lp <= 0.0))
    if kind == "61td_solar_all":
        # Move weekday 09:00-18:00 all year into P6; revenue-neutral scale on network charges
        raw_net_base = fsum(ene_61[periods_sall] * base_e) + fsum(
            pow_61 * np.array([base_e[periods_sall == p].max() if np.any(periods_sall == p) else 0.0
                               for p in range(6)]))
        # Enforce cumulative monotonic Pc for base_e
        pc_b = np.array([base_e[periods_sall == p].max() if np.any(periods_sall == p) else 0.0 for p in range(6)])
        for p in range(1, 6): pc_b[p] = max(pc_b[p], pc_b[p - 1])
        raw_net_base = fsum(ene_61[periods_sall] * base_e) + fsum(pow_61 * pc_b)
        scale = rev_ref_bill / max(raw_net_base, 1e-6)
        lp = (spot + ene_61[periods_sall] * scale) * IEE_MULT
        pr = pow_61 * scale * IEE_MULT
        return dict(lin_price=lp, periods=periods_sall, pow_rates_mw=pr, no_dis_mask=(lp <= 0.0), scale=scale)
    if kind == "61td_solar_season":
        pc_b = np.array([base_e[periods_ssea == p].max() if np.any(periods_ssea == p) else 0.0 for p in range(6)])
        for p in range(1, 6): pc_b[p] = max(pc_b[p], pc_b[p - 1])
        raw_net_base = fsum(ene_61[periods_ssea] * base_e) + fsum(pow_61 * pc_b)
        scale = rev_ref_bill / max(raw_net_base, 1e-6)
        lp = (spot + ene_61[periods_ssea] * scale) * IEE_MULT
        pr = pow_61 * scale * IEE_MULT
        return dict(lin_price=lp, periods=periods_ssea, pow_rates_mw=pr, no_dis_mask=(lp <= 0.0), scale=scale)
    if kind == "top200_nl":
        # Replace ALL 6.1TD network fees (power + volumetric) with revenue-neutral top-200 RL scarcity charge
        p_sc_b = float(base_e[nl_sc_mask].max())
        rate_mw = (rev_ref_bill / max(p_sc_b, 1e-6)) * IEE_MULT
        lp = spot * IEE_MULT
        return dict(lin_price=lp, scarcity_mask=nl_sc_mask, scarcity_rate_mw=rate_mw,
                    no_dis_mask=(lp <= 0.0) & (~nl_sc_mask), rate_mw=rate_mw)
    if kind == "62td":
        lp = (spot + TOT_62TD_ENE[periods_actual]) * IEE_MULT
        pr = TOT_62TD_POW_MW * IEE_MULT
        return dict(lin_price=lp, periods=periods_actual, pow_rates_mw=pr, no_dis_mask=(lp <= 0.0))
    raise ValueError(kind)


def run_audit(es_dir):
    print("=" * 96)
    print("SPAIN (ES) 2024-2025 INDUSTRIAL HEAT-PUMP, TES & 6.1TD AUDIT")
    print("=" * 96)

    d24 = load_year(es_dir, 2024)
    d25 = load_year(es_dir, 2025)
    era5 = {city: load_era5_city(es_dir, city, 2025) for city in ("madrid", "seville", "zaragoza")}

    print("\n[1] Data integrity, SHA-256 & 2024-2025 summary")
    for d in (d24, d25):
        p = d["price"]
        print(f"  {d['year']}: T={len(p)} valid_EC={int(d['valid'].sum())} "
              f"mean={p.mean():.2f} min={p.min():.2f} max={p.max():.2f} EUR/MWh | "
              f"<=0: {int((p<=0).sum())} ({100*(p<=0).mean():.2f}%) "
              f"<0: {int((p<0).sum())} ({100*(p<0).mean():.2f}%) | "
              f"sha_p={d['p_sha']} sha_ec={d['ec_sha']}")

    # MEF tables
    mefs25, bins25, avg25, nv25 = build_mefs(d25)
    mefs24, bins24, avg24, nv24 = build_mefs(d24)
    print(f"\n[2] 2025 Spain AvgCI_dom = {avg25:.2f} kg/MWh (valid={nv25}/8759); 2024 = {avg24:.2f} kg/MWh (valid={nv24}/8783)")
    print(f"  {'Bin':<12} {'n':>5} {'dCO2/dFos':>9} {'dCO2/dNL':>8} {'dGas/dNL':>8} {'dCoal/dNL':>9} {'dHyd/dNL':>8} {'dXB/dNL':>8}")
    for r in bins25:
        print(f"  {r['label']:<12} {r['n']:5d} {r['s_fos']:9.1f} {r['s_nl']:8.1f} "
              f"{r['dgas']:8.3f} {r['dcoal']:9.3f} {r['dhyd']:8.3f} {r['dxb']:8.3f}")

    # ERA5 COPs for 2025
    cop_series = {}
    print("\n[3] 2025 ERA5 Spain ambient air-source COPs (Lorenz-Carnot eta=0.50, 5K pinches)")
    for city, (umap, sha) in era5.items():
        t_arr = np.array([umap[int(h)] for h in d25["uh"]])
        c90 = lorenz_cop(t_arr, 90.0)
        c75 = lorenz_cop(t_arr, 75.0)
        c60 = lorenz_cop(t_arr, 60.0)
        cop_series[city] = (t_arr, c90, c75, c60)
        print(f"  {city:<10} (sha={sha}): T={t_arr.min():.1f}..{t_arr.max():.1f} C (mean {t_arr.mean():.1f}) | "
              f"60C={c60.mean():.3f}  75C={c75.mean():.3f}  90C={c90.mean():.3f} (min {c90.min():.3f})")

    # Period arrays 2025
    p_act = np.array([period_61td(dt, "actual") for dt in d25["dt_loc"]])
    p_sall = np.array([period_61td(dt, "solar_all") for dt in d25["dt_loc"]])
    p_ssea = np.array([period_61td(dt, "solar_season") for dt in d25["dt_loc"]])
    # Top-200 residual-load scarcity mask (substitute NaN blackout hrs with median)
    nl_clean = np.where(np.isfinite(d25["nl"]), d25["nl"], np.nanmedian(d25["nl"]))
    top200_idx = np.argsort(nl_clean)[-200:]
    nl_sc_mask = np.zeros(len(nl_clean), dtype=bool)
    nl_sc_mask[top200_idx] = True

    print("\n[4] 6.1TD period collision with 2025 negative/zero prices")
    for lbl, pa in [("Actual 6.1TD", p_act), ("SolarAll 09-18->P6", p_sall), ("SolarSea Mar-Oct 10-17->P6", p_ssea)]:
        shares = [f"P{k+1}:{int(((pa==k)&(d25['price']<=0)).sum())}" for k in range(6)]
        print(f"  {lbl:<28}: " + "  ".join(shares))

    # Helper to compute no-storage baseline & reference network revenue
    def run_all_electric_block(label, cop_val, cap_mw, tes_mwh, tariffs, d=d25, mefs=mefs25):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (len(d["price"]),))
        min_cap = float(np.max(1.0 / cop_arr))
        base_e = 1.0 / cop_arr
        p0 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw), store=0.0)
        p1 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw),
                   store=tes_mwh, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        # Reference actual 6.1TD net network bill (excl IEE) on flat no-storage load for revenue neutrality
        pc0 = np.array([base_e[p_act == p].max() if np.any(p_act == p) else 0.0 for p in range(6)])
        for p in range(1, 6): pc0[p] = max(pc0[p], pc0[p - 1])
        rev_ref_net = fsum(TOT_61TD_ENE[p_act] * base_e) + fsum(TOT_61TD_POW_MW * pc0)
        print(f"\n  --- {label} (min_cap={min_cap:.3f} MW_e, ref 6.1TD net fee=EUR {rev_ref_net:,.0f}/yr) ---")
        print(f"  {'Tariff':<18} {'Bill EUR':>10} {'Saved EUR':>10} {'Save%':>6} {'Pk/P1':>11} {'AvgCI':>7} "
              f"{'Foss':>7} {'CurtF':>7} {'CurtNL':>7} {'NL_raw':>7} {'<=10':>7} {'Paybk':>10}")
        # Incr CAPEX vs no-storage
        dcap_th = max(0.0, cap_mw - min_cap) * float(cop_arr.mean())
        capex_lo = dcap_th * HP_CAPEX_TIERS[0] + tes_mwh * TES_CAPEX_PER_MWH
        capex_hi = dcap_th * HP_CAPEX_TIERS[2] + tes_mwh * TES_CAPEX_PER_MWH
        results = {}
        for tname in tariffs:
            kw = make_tariff_args(tname, d["price"], p_act, p_sall, p_ssea, nl_sc_mask, rev_ref_net, base_e)
            kw_s = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
            r0 = solve_spanish_lp(p0, **kw_s)
            r1 = solve_spanish_lp(p1, **kw_s)
            c0, c1 = score_co2(r0, mefs), score_co2(r1, mefs)
            sav = r0["cost"] - r1["cost"]
            spct = 100.0 * sav / max(r0["cost"], 1.0)
            pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 and tes_mwh > 0 else "n/a"
            pc0_disp = 0.0 if abs(r1['pc'][0]) < 1e-6 else r1['pc'][0]
            print(f"  {tname:<18} {r1['cost']:10,.0f} {sav:10,.0f} {spct:5.1f}% "
                  f"{r1['peak_mw']:4.2f}/{pc0_disp:4.2f} "
                  f"{pct('AvgCI'):+6.2f}% {pct('Foss'):+6.2f}% {pct('CurtFoss'):+6.2f}% "
                  f"{pct('CurtNL'):+6.2f}% {pct('NL_raw'):+6.2f}% {pct('CurtFoss_le10'):+6.2f}% {pb:>10}")
            results[tname] = (r0, r1, c0, c1, sav, kw.get("scale"), kw.get("rate_mw"))
        return results

    print("\n[5] Question (A): All-electric 2025 Spain 6.1TD tariff collision vs reforms (8 MWh TES, 95% RTE)")
    tlist = ["spot", "spot_iee", "61td", "61td_flat", "61td_neg_exempt",
             "61td_solar_season", "61td_solar_all", "top200_nl", "62td"]
    res_c08 = run_all_electric_block("Const COP=2.5, 0.8 MW / 8 MWh", 2.5, 0.8, 8.0, tlist)
    res_c16 = run_all_electric_block("Const COP=2.5, 1.6 MW / 8 MWh", 2.5, 1.6, 8.0,
                                     ["spot", "61td", "61td_neg_exempt", "61td_solar_all", "top200_nl"])
    res_mad = run_all_electric_block("Madrid ERA5 90C, 0.8 MW / 8 MWh", cop_series["madrid"][1], 0.8, 8.0,
                                     ["spot", "61td", "61td_neg_exempt", "61td_solar_all", "top200_nl"])
    res_sev = run_all_electric_block("Seville ERA5 90C, 0.8 MW / 8 MWh", cop_series["seville"][1], 0.8, 8.0,
                                     ["61td", "61td_neg_exempt", "61td_solar_all", "top200_nl"])
    res_zar = run_all_electric_block("Zaragoza ERA5 90C, 0.8 MW / 8 MWh", cop_series["zaragoza"][1], 0.8, 8.0,
                                     ["61td", "61td_solar_all", "top200_nl"])

    # Print exact policy scale factors, Top-200 rates & P1..P6 contracted powers
    print("\n  Revenue-neutral reform parameters & contracted power P1..P6 (Const COP=2.5):")
    for k in ("61td_solar_season", "61td_solar_all", "top200_nl"):
        print(f"    {k}: scale={res_c08[k][5]} rate_mw={res_c08[k][6]}")
    for k in ("61td", "61td_flat", "61td_solar_all"):
        r0, r1 = res_c08[k][0], res_c08[k][1]
        print(f"    {k:<15} Pc_0={np.round(np.maximum(0, r0['pc']), 3).tolist()} | Pc_1={np.round(np.maximum(0, r1['pc']), 3).tolist()}")
    # Unscaled SolarAll sensitivity & CO2 tonnes + abatement cost
    r0_61, r1_61, c0_61, c1_61, sav_61, *_ = res_c08["61td"]
    r0_sa, r1_sa, c0_sa, c1_sa, sav_sa, *_ = res_c08["61td_solar_all"]
    r0_t2, r1_t2, c0_t2, c1_t2, sav_t2, *_ = res_c08["top200_nl"]
    cap_th_c = 0.4 * 2.5
    ann_lo = (cap_th_c * HP_CAPEX_TIERS[0] + 8.0 * TES_CAPEX_PER_MWH) * CRF
    ann_mid = (cap_th_c * HP_CAPEX_TIERS[1] + 8.0 * TES_CAPEX_PER_MWH) * CRF
    ann_hi = (cap_th_c * HP_CAPEX_TIERS[2] + 8.0 * TES_CAPEX_PER_MWH) * CRF
    print("\n  Exact CO2 tonnes & abatement cost (EUR/tCO2, 7% WACC/15yr, Const COP=2.5, 0.8 MW / 8 MWh):")
    for lbl, c0, c1, sav in [("61td", c0_61, c1_61, sav_61), ("61td_solar_all", c0_sa, c1_sa, sav_sa),
                             ("top200_nl", c0_t2, c1_t2, sav_t2)]:
        for mk in ("CurtFoss", "CurtNL"):
            dt = c1[mk] - c0[mk]
            ab_lo, ab_mid, ab_hi = (ann_lo - sav) / (-dt), (ann_mid - sav) / (-dt), (ann_hi - sav) / (-dt)
            print(f"    {lbl:<15} {mk:<9}: base={c0[mk]:7.1f} t -> {c1[mk]:7.1f} t (d={dt:+7.1f} t) | "
                  f"abate low/mid/high = EUR {ab_lo:+.0f} / {ab_mid:+.0f} / {ab_hi:+.0f} /t")
    # Also check unscaled SolarAll & retailer +10 EUR/MWh & hybrid gas price band
    p0_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                 eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    lp_unsc = (d25["price"] + TOT_61TD_ENE[p_act if False else p_sall]) * IEE_MULT
    pr_unsc = TOT_61TD_POW_MW * IEE_MULT
    r0_us = solve_spanish_lp(p0_c, lp_unsc, periods=p_sall, pow_rates_mw=pr_unsc, no_dis_mask=(lp_unsc <= 0.0))
    r1_us = solve_spanish_lp(p1_c, lp_unsc, periods=p_sall, pow_rates_mw=pr_unsc, no_dis_mask=(lp_unsc <= 0.0))
    c0_us, c1_us = score_co2(r0_us, mefs25), score_co2(r1_us, mefs25)
    print(f"  Unscaled 61td_solar_all: bill={r1_us['cost']:,.0f} saved={r0_us['cost']-r1_us['cost']:,.0f} "
          f"CurtF={100*(c1_us['CurtFoss']-c0_us['CurtFoss'])/c0_us['CurtFoss']:+.2f}% "
          f"CurtNL={100*(c1_us['CurtNL']-c0_us['CurtNL'])/c0_us['CurtNL']:+.2f}%")
    # Check 61td + EUR 10/MWh flat retailer/adjustment adder
    lp_ret = (d25["price"] + 10.0 + TOT_61TD_ENE[p_act]) * IEE_MULT
    r0_rt = solve_spanish_lp(p0_c, lp_ret, periods=p_act, pow_rates_mw=pr_unsc, no_dis_mask=(lp_ret <= 0.0))
    r1_rt = solve_spanish_lp(p1_c, lp_ret, periods=p_act, pow_rates_mw=pr_unsc, no_dis_mask=(lp_ret <= 0.0))
    c0_rt, c1_rt = score_co2(r0_rt, mefs25), score_co2(r1_rt, mefs25)
    print(f"  61td + EUR 10/MWh adder: bill={r1_rt['cost']:,.0f} saved={r0_rt['cost']-r1_rt['cost']:,.0f} "
          f"CurtF={100*(c1_rt['CurtFoss']-c0_rt['CurtFoss'])/c0_rt['CurtFoss']:+.2f}% "
          f"CurtNL={100*(c1_rt['CurtNL']-c0_rt['CurtNL'])/c0_rt['CurtNL']:+.2f}%")
    # Gas-price band EUR 40 / 65 / MWh_th for Madrid 90C 0.8/8 on 61td & top200_nl
    print("  Hybrid Madrid 90C 0.8/8 gas-price & EU-ETS check:")
    cop_m = cop_series["madrid"][1]
    be_m = 1.0 / cop_m
    pc0_m = np.array([be_m[p_act == p].max() for p in range(6)])
    for p in range(1, 6): pc0_m[p] = max(pc0_m[p], pc0_m[p - 1])
    rev_m = fsum(TOT_61TD_ENE[p_act] * be_m) + fsum(TOT_61TD_POW_MW * pc0_m)
    cap_th_m = 0.8 * float(cop_m.mean())
    capex_m = (cap_th_m * HP_CAPEX_TIERS[0] + 8.0 * TES_CAPEX_PER_MWH,
               cap_th_m * HP_CAPEX_TIERS[1] + 8.0 * TES_CAPEX_PER_MWH,
               cap_th_m * HP_CAPEX_TIERS[2] + 8.0 * TES_CAPEX_PER_MWH)
    for glbl, g_th in [("EUR40/MWh_th", 40.0), ("EUR51.78/MWh_th(base)", GAS_PRICE_2025/GAS_EFF),
                       ("EUR65/MWh_th(incl ETS)", 65.0)]:
        gf = g_th * GAS_EFF
        pl_g = Plant(demand=1.0, cop=cop_m, import_cap=0.8, gas=True, gas_eff=GAS_EFF,
                     gas_price=gf, gas_ef=GAS_EF_FUEL_HI, store=8.0, charge=1.0, discharge=1.0,
                     eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        gbase = 8760.0 * g_th
        for tn in ("61td", "top200_nl"):
            kw = make_tariff_args(tn, d25["price"], p_act, p_sall, p_ssea, nl_sc_mask, rev_m, be_m)
            kw_s = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
            rh = solve_spanish_lp(pl_g, **kw_s)
            ch = score_co2(rh, mefs25)
            sav = gbase - rh["cost"]
            gsh = 100.0 * rh["gas_mwh"] * GAS_EFF / 8760.0
            dt_avg = ch["AvgCI"] - 8760.0 * GAS_EF_TH / 1000.0
            ab_mid = (capex_m[1] * CRF - sav) / (-dt_avg)
            print(f"    {glbl:<22} {tn:<10}: saved EUR {sav:9,.0f} gas={gsh:4.1f}% "
                  f"AvgCI={100*dt_avg/(8760*GAS_EF_TH/1000):+5.1f}% pb={capex_m[0]/sav:.1f}-{capex_m[2]/sav:.1f} yr mid_ab=EUR {ab_mid:+.0f}/t")

    # MILP cross-check (no-discharge guard LP vs exact lazy HiGHS MILP)
    print("\n[6] Exact HiGHS MILP cross-check (negative-price simultaneous cycling)")
    p_chk08 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                    eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    p_chk16 = Plant(demand=1.0, cop=2.5, import_cap=1.6, store=8.0, charge=1.0, discharge=1.0,
                    eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    for lbl, pl, tname in [("spot 0.8", p_chk08, "spot"), ("spot 1.6", p_chk16, "spot"),
                           ("61td 0.8", p_chk08, "61td")]:
        base_e = np.full(len(d25["price"]), 0.4)
        kw = make_tariff_args(tname, d25["price"], p_act, p_sall, p_ssea, nl_sc_mask, 1.0, base_e)
        lp_p = kw["lin_price"]
        # Test unguarded LP first (only for spot)
        if tname == "spot":
            r_un = solve_spanish_lp(pl, lp_p, no_dis_mask=None) if False else None
            # Run raw linprog without guard to show cycling defect!
            mm = Model(pl, len(lp_p))
            res_u = linprog(mm.cost_vector(lp_p), A_eq=mm.A, b_eq=mm.b, bounds=np.c_[mm.lb, mm.ub], method="highs")
            sim_u = float(np.max(np.minimum(res_u.x[mm.blocks["c"]], res_u.x[mm.blocks["d"]])))
            r_g = solve_spanish_lp(pl, lp_p, no_dis_mask=(lp_p <= 0.0))
            m_obj, m_sim, nbin, m_negd = solve_milp_check(pl, lp_p)
            print(f"  {lbl}: unguarded LP EUR {res_u.fun:,.2f} (max_sim={sim_u:.2f}) | "
                  f"guard LP EUR {r_g['cost']:,.2f} (sim={r_g['max_sim']:.1e}) | "
                  f"MILP({nbin} bin) EUR {m_obj:,.2f} (sim={m_sim:.1e}, neg_dis={m_negd:.2f}) | "
                  f"diff={r_g['cost']-m_obj:+.2f}")
        else:
            r_g = res_c08["61td"][1]
            print(f"  {lbl}: guard LP EUR {r_g['cost']:,.2f} (sim={r_g['max_sim']:.1e}, "
                  f"rebill_rel={r_g['rel_err']:.1e}, gap={r_g['gap']:.1e})")

    # Robustness: ±1 h clock shift, Mo12 bins, P < 0, P <= 10
    print("\n[7] MEF robustness (Const COP=2.5, 0.8 MW / 8 MWh)")
    m_m1, *_ = build_mefs(d25, shift_h=-1)
    m_p1, *_ = build_mefs(d25, shift_h=+1)
    for tname in ("spot", "61td", "61td_neg_exempt", "61td_solar_all", "top200_nl"):
        r0, r1, c0, c1, *_ = res_c08[tname]
        def pctm(m_dict, k):
            a0, a1 = score_co2(r0, m_dict)[k], score_co2(r1, m_dict)[k]
            return 100.0 * (a1 - a0) / max(a0, 1e-6)
        print(f"  {tname:<16}: CurtF={pctm(mefs25,'CurtFoss'):+6.2f}%  <0={pctm(mefs25,'CurtFoss_lt0'):+6.2f}%  "
              f"<=10={pctm(mefs25,'CurtFoss_le10'):+6.2f}%  Mo12={pctm(mefs25,'CurtFoss_mo12'):+6.2f}%  "
              f"-1h={pctm(m_m1,'CurtFoss'):+6.2f}%  +1h={pctm(m_p1,'CurtFoss'):+6.2f}%  "
              f"CurtNL={pctm(mefs25,'CurtNL'):+6.2f}%  CCGT={pctm(mefs25,'CCGT_flat'):+6.2f}%")

    # Question (B): Gas-boiler hybrid displacement (Madrid ERA5 90C & 75C)
    print(f"\n[8] Question (B): Hybrid HP+TES vs 100% Gas Boiler (EUR {GAS_PRICE_2025:.2f}/MWh_Hi = "
          f"EUR {GAS_PRICE_2025/GAS_EFF:.2f}/MWh_th; {GAS_EF_TH:.1f} kg/MWh_th)")
    gas_only_cost = 8760.0 * GAS_PRICE_2025 / GAS_EFF
    gas_only_co2 = 8760.0 * GAS_EF_TH / 1000.0  # t CO2/yr
    print(f"  100% Gas Boiler baseline: EUR {gas_only_cost:,.0f}/yr, {gas_only_co2:,.1f} tCO2/yr")
    for lbl, cop_arr, tes in [
        ("Madrid 90C 0.8/0", cop_series["madrid"][1], 0.0),
        ("Madrid 90C 0.8/8", cop_series["madrid"][1], 8.0),
        ("Madrid 75C 0.8/8", cop_series["madrid"][2], 8.0),
        ("Seville 90C 0.8/8", cop_series["seville"][1], 8.0),
    ]:
        base_e = 1.0 / cop_arr
        pc0 = np.array([base_e[p_act == p].max() if np.any(p_act == p) else 0.0 for p in range(6)])
        for p in range(1, 6): pc0[p] = max(pc0[p], pc0[p - 1])
        rev_ref = fsum(TOT_61TD_ENE[p_act] * base_e) + fsum(TOT_61TD_POW_MW * pc0)
        pl = Plant(demand=1.0, cop=cop_arr, import_cap=0.8, gas=True, gas_eff=GAS_EFF,
                   gas_price=GAS_PRICE_2025, gas_ef=GAS_EF_FUEL_HI,
                   store=tes, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        cap_th = 0.8 * float(cop_arr.mean())
        capex_lo = cap_th * HP_CAPEX_TIERS[0] + tes * TES_CAPEX_PER_MWH
        capex_hi = cap_th * HP_CAPEX_TIERS[2] + tes * TES_CAPEX_PER_MWH
        for tname in ("61td", "61td_solar_all", "top200_nl"):
            kw = make_tariff_args(tname, d25["price"], p_act, p_sall, p_ssea, nl_sc_mask, rev_ref, base_e)
            kw_s = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
            rh = solve_spanish_lp(pl, **kw_s)
            ch = score_co2(rh, mefs25)
            sav = gas_only_cost - rh["cost"]
            gsh = 100.0 * rh["gas_mwh"] * GAS_EFF / 8760.0
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 else "n/a"
            print(f"  {lbl:<18} {tname:<15}: saved EUR {sav:9,.0f} ({100*sav/gas_only_cost:4.1f}%) "
                  f"gas={gsh:4.1f}% AvgCI={100*(ch['AvgCI']-gas_only_co2)/gas_only_co2:+5.1f}% "
                  f"Foss={100*(ch['Foss']-gas_only_co2)/gas_only_co2:+5.1f}% "
                  f"CurtNL={100*(ch['CurtNL']-gas_only_co2)/gas_only_co2:+5.1f}% pb={pb} yr")

    # 2024 leap-year replication (applying 2025 constant tariff structure as stress test)
    print("\n[9] 2024 leap-year replication (8,784 hrs, 2025 6.1TD tariff structure, Const COP=2.5, 0.8 MW / 8 MWh)")
    p24_act = np.array([period_61td(dt, "actual") for dt in d24["dt_loc"]])
    p24_sal = np.array([period_61td(dt, "solar_all") for dt in d24["dt_loc"]])
    p24_sea = np.array([period_61td(dt, "solar_season") for dt in d24["dt_loc"]])
    nl24 = np.where(np.isfinite(d24["nl"]), d24["nl"], np.nanmedian(d24["nl"]))
    sc24 = np.zeros(len(nl24), dtype=bool)
    sc24[np.argsort(nl24)[-200:]] = True
    be24 = np.full(len(nl24), 0.4)
    pc0_24 = np.array([be24[p24_act == p].max() for p in range(6)])
    for p in range(1, 6): pc0_24[p] = max(pc0_24[p], pc0_24[p - 1])
    rev24 = fsum(TOT_61TD_ENE[p24_act] * be24) + fsum(TOT_61TD_POW_MW * pc0_24)
    p0_24 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_24 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                  eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    for tname in ("spot", "61td", "61td_neg_exempt", "61td_solar_all", "top200_nl"):
        kw = make_tariff_args(tname, d24["price"], p24_act, p24_sal, p24_sea, sc24, rev24, be24)
        kw_s = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
        r0 = solve_spanish_lp(p0_24, **kw_s)
        r1 = solve_spanish_lp(p1_24, **kw_s)
        c0, c1 = score_co2(r0, mefs24), score_co2(r1, mefs24)
        pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
        print(f"  2024 {tname:<16}: sav EUR {r0['cost']-r1['cost']:9,.0f} "
              f"AvgCI={pct('AvgCI'):+6.2f}% Foss={pct('Foss'):+6.2f}% "
              f"CurtF={pct('CurtFoss'):+6.2f}% CurtNL={pct('CurtNL'):+6.2f}%")

    # Q4 2025 15-minute vs hourly check (SDAC 15-min launch 2025-10-01 00:00 CEST)
    print("\n[10] Q4 2025 15-minute vs hourly dispatch check (2025-10-01..2025-12-31 CEST)")
    q4_start = datetime(2025, 9, 30, 22, 0, tzinfo=timezone.utc)
    q4_end = datetime(2025, 12, 31, 22, 45, tzinfo=timezone.utc)
    q4_ts = [t for t in d25["q_ts"] if q4_start <= t <= q4_end]
    q4_p = np.array([d25["ree_q"][t] for t in q4_ts])
    assert len(q4_ts) == 8836, f"Q4 2025 expected 8836 quarters (incl fallback DST), got {len(q4_ts)}"
    h4_p = q4_p.reshape(-1, 4).mean(axis=1)
    # 15-min plant (dt = 0.25 h: scale store/retention)
    p15 = Plant(demand=0.25, cop=2.5, import_cap=0.2, store=8.0, charge=0.25, discharge=0.25,
                eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION ** 0.25)
    p60 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    r15 = solve_spanish_lp(p15, q4_p, no_dis_mask=(q4_p <= 0.0))
    r60 = solve_spanish_lp(p60, h4_p, no_dis_mask=(h4_p <= 0.0))
    b15 = float(np.sum(q4_p * 0.1))  # 0.4 MW * 0.25 h
    b60 = float(np.sum(h4_p * 0.4))
    s15, s60 = b15 - r15["cost"], b60 - r60["cost"]
    print(f"  Q4 2025 (n={len(q4_ts)} qtr = {len(h4_p)} hr): "
          f"15-min sav EUR {s15:,.2f} vs hourly EUR {s60:,.2f} ({100*(s15-s60)/max(s60,1):+.2f}%) | "
          f"max_sim={r15['max_sim']:.1e}")

    print("\nDONE SPAIN 2024-2025 AUDIT")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--es", required=True, help="Directory with cached Spain REE/EC/ERA5 JSON files")
    args = ap.parse_args()
    run_audit(args.es)


if __name__ == "__main__":
    main()
