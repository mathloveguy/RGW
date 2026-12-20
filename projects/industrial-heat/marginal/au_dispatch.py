"""Australia NEM (SA1, VIC1, NSW1, QLD1, TAS1) industrial heat-pump & TES audit (2024-2025).

Uses official AEMO Nemweb MMSDM public data (general reuse with attribution):
  - 5-minute DISPATCHPRICE (INTERVENTION == 0, RRP in AUD/MWh, fixed AEST UTC+10:00)
  - 5-minute DISPATCHREGIONSUM (TOTALDEMAND, NETINTERCHANGE, SS_SOLAR_UIGF/CLEAREDMW,
    SS_WIND_UIGF/CLEAREDMW, BDU_CLEAREDMW_GEN/LOAD)
  - 5-minute DISPATCH_UNIT_SCADA (2025 full year) mapped via djouallah/aemo_data
    duid_data.csv (Apache-2.0) + 29 verified active 2025 DUID additions from
    AEMO DUDETAILSUMMARY (>99.9% of 196.8 TWh accounted for).
  - Open-Meteo ERA5 2 m air temperature (Adelaide, Melbourne, Sydney, Brisbane;
    parsed with exact fixed utc_offset_seconds to avoid DST shift).
  - Published 2025-26 DNSP tariffs (AUD, ex-GST; unity PF baseline):
      * SA Power Networks LBAD (eff. 1 Jul 2025, ex-GST, AER approved):
          Peak Energy 7am-9pm workdays ACDT/ACST: AUD 95.80/MWh
          Off-Peak Energy (all other): AUD 59.90/MWh
          Peak Annual Demand (Nov-Mar 5pm-9pm Non-CBD all days, billed 365 d):
            AUD 0.3049/kVA/day = AUD 111,288.50/MW-yr
          Anytime Annual Demand (12-mo max 30-min, billed 365 d):
            AUD 0.0630/kVA/day = AUD 22,995.00/MW-yr
      * CitiPower CLLV1 structure (Melbourne VIC1, 2025-26):
          Rolling 12-mo 7am-7pm workday demand: ~AUD 10.61/kVA-mo (127,320/MW-yr)
          Summer incentive Dec-Mar 1pm-4pm workday: ~AUD 12.72/kVA-mo (4 mo)
          (labeled indicative / AER-summary sourced; excludes volumetric DUoS)
      * Ausgrid EA305 structure (Sydney NSW1, 2025-26, ex-GST = list / 1.10):
          Capacity 3pm-9pm workdays: ~AUD 48.99 c/kVA/day (178,828/MW-yr)
          Peak / Off-Peak energy: ~AUD 67.02 / 15.27 /MWh (ex-GST)
      * Statutory environmental + market fees (CER 2025 RPP 17.91%, STP 13.89%):
          indicative AUD 14.50/MWh flat (LRET ~8.0 + SRES ~5.56 + AEMO fee ~1.0).
  - Gas-boiler baseline: AUD 12.00/GJ wholesale (2025 VIC DWGM quarterly mean
    11.98 AUD/GJ) + indicative AUD 3.00/GJ network/retail = AUD 15.00/GJ HHV
    (AUD 54.00/MWh_HHV; at eta_HHV = 0.81 [= 0.90 LHV] -> AUD 66.67/MWh_th).
    DCCEEW NGA Scope 1 gas: 51.53 kg CO2-e/GJ = 185.51 kg/MWh_HHV
    (229.02 kg CO2-e/MWh_th at eta_HHV = 0.81).

Run from repo root (after building nem_cache.npz):
  python3 projects/industrial-heat/marginal/au_dispatch.py \
      --au workspace/agy/industrial-heat/au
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
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from storage import Model, Plant, certify, check  # noqa: E402

AEST = timezone(timedelta(hours=10))
TZ_MAP = {
    "SA1": ZoneInfo("Australia/Adelaide"),
    "VIC1": ZoneInfo("Australia/Melbourne"),
    "NSW1": ZoneInfo("Australia/Sydney"),
    "QLD1": ZoneInfo("Australia/Brisbane"),
    "TAS1": ZoneInfo("Australia/Hobart"),
}
CITY_MAP = {
    "SA1": "adelaide",
    "VIC1": "melbourne",
    "NSW1": "sydney",
    "QLD1": "brisbane",
}

# Scope 1 combustion emission factors (kg CO2-e / MWh_el, AEMO IASR / DCCEEW NGA range)
EF_AU = {
    "brown_coal": 1150.0,  # VIC1 Loy Yang A/B, Yallourn (~1.07-1.28 t/MWh)
    "black_coal": 870.0,   # NSW1/QLD1 (~0.82-0.95 t/MWh)
    "gas_ccgt": 390.0,
    "gas_steam": 520.0,    # SA1 Torrens Island / Pelican Point steam units
    "gas_ocgt": 600.0,
    "liquid": 750.0,       # diesel peakers
    "wind": 0.0,
    "solar": 0.0,
    "hydro": 0.0,
    "battery": 0.0,
    "bio": 0.0,            # biogenic excluded per Scope 1
}

# SA Power Networks LBAD 2025-26 (eff. 1 Jul 2025, ex-GST, unity PF baseline)
SAPN_PEAK_ENE = 95.80          # AUD/MWh (7am-9pm workdays local Adelaide time)
SAPN_OFFP_ENE = 59.90          # AUD/MWh (all other hours)
SAPN_PEAK_DEM_MW = 0.3049 * 365 * 1000.0     # AUD 111,288.50/MW-yr (Nov-Mar 5-9pm all days)
SAPN_ANYTIME_DEM_MW = 0.0630 * 365 * 1000.0  # AUD 22,995.00/MW-yr (12-mo max)

# CitiPower CLLV1 2025-26 indicative demand components (AUD/MW-mo, ex-GST)
CITI_ROLL_DEM_MW_YR = 10.61 * 12 * 1000.0    # AUD 127,320/MW-yr (7am-7pm workdays)
CITI_SUM_INC_MW_MO = 12.72 * 1000.0          # AUD 12,720/MW-mo (Dec-Mar 1pm-4pm workdays)

# Ausgrid EA305 2025-26 (list incl. 10% GST -> divide by 1.10 for ex-GST)
AUSG_PEAK_ENE = 73.723 / 1.10
AUSG_OFFP_ENE = 16.800 / 1.10
AUSG_CAP_MW_YR = (0.538935 / 1.10) * 365 * 1000.0  # AUD 178,828/MW-yr (3pm-9pm workdays)

# Statutory environmental + AEMO market fees (CER 2025: RPP 17.91%, STP 13.89%)
ENV_FEE_MWH = 14.50  # AUD/MWh flat

# Gas-boiler baseline (HHV consistent: 0.81 HHV == 0.90 LHV)
GAS_EFF_HHV = 0.81
GAS_EF_HHV = 51.53 * 3.6  # 185.508 kg CO2-e / MWh_HHV
GAS_EF_TH = GAS_EF_HHV / GAS_EFF_HHV  # 229.022 kg CO2-e / MWh_th
GAS_PRICE_HHV = 15.00 * 3.6  # AUD 15/GJ = AUD 54.00/MWh_HHV -> AUD 66.67/MWh_th

# CAPEX & CRF in AUD (matching ercot_dispatch.py / caiso_economics.py scale, clearly labeled AUD)
HP_CAPEX_TIERS = (550_000.0, 850_000.0, 1_700_000.0)  # AUD/MW_th (~USD 350/550/1120 at 0.65)
TES_CAPEX_PER_MWH = 75_000.0  # AUD/MWh_th (~USD 50/kWh)
WACC, LIFE = 0.07, 15
CRF = WACC * (1.0 + WACC) ** LIFE / ((1.0 + WACC) ** LIFE - 1.0)

ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RETENTION = 0.999


def sha256_prefix(path, n=8):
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


def load_era5(au_dir, city, dts_utc):
    p = os.path.join(au_dir, f"era5_au_{city}_2024_2025.json")
    d = json.load(open(p))
    fixed_tz = timezone(timedelta(seconds=int(d["utc_offset_seconds"])))
    t_epoch = np.array([
        datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=fixed_tz).astimezone(timezone.utc).timestamp()
        for ts in d["hourly"]["time"]
    ], dtype=float)
    temps = np.array(d["hourly"]["temperature_2m"], dtype=float)
    assert np.all(np.diff(t_epoch) == 3600.0), f"{city}: non-hourly ERA5 grid"
    req = np.array([dt.timestamp() for dt in dts_utc], dtype=float)
    # Cached Open-Meteo DST-zone files use a fixed Jan-1 offset (+10:30 Adelaide,
    # +11:00 Melbourne/Sydney), ending 0.5-1.0 h before 2025-12-31 23:00 AEST (13:00Z).
    # np.interp clamps that final 0.5-1.0 h to the last 2025 reading (<=0.011% of year).
    assert req[0] >= t_epoch[0] and req[-1] <= t_epoch[-1] + 3600.0, f"{city}: ERA5 coverage gap"
    # Linear interpolation handles Adelaide's +10:30 half-hour offset cleanly (exact at integer offsets).
    arr = np.interp(req, t_epoch, temps)
    return arr, sha256_prefix(p)


def fit_ols_slope(x, y):
    xm, ym = x - x.mean(), y - y.mean()
    den = float(xm @ xm)
    return float((xm @ ym) / den) if den > 1e-12 else 0.0


def solve_au_lp(plant, lin_price, dem_terms=None, no_dis_mask=None):
    """Exact certified LP for Australia NEM tariffs.

    dem_terms: list of (mask_bool, rate_aud_per_mw) peak demand charges.
    """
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
            rr.extend([row, row])
            cc.extend([int(bl["e"][t]), n_base + k])
            vv.extend([1.0, -1.0])
            row += 1
    if row > 0:
        A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsr()
        b_ub = np.zeros(row)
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
    assert max_sim < 1e-6, f"Simultaneous TES cycling: {max_sim}"
    hb = np.max(np.abs(m.cop * e + plant.gas_eff * g - c_arr + d_arr - plant.demand))
    assert hb < 1e-6, f"Heat balance residual {hb}"
    sb = np.max(np.abs(s_arr - plant.retention * np.roll(s_arr, 1) - plant.eta_c * c_arr + d_arr / plant.eta_d))
    assert sb < 1e-6, f"Storage balance residual {sb}"

    rebill = fsum(lin_price * e) + fsum(np.full(T, plant.gas_price) * g)
    pks = []
    for msk, rate in dem_terms:
        pk = float(e[msk].max()) if np.any(msk) else 0.0
        pks.append(pk)
        rebill += rate * pk
    rel_err = abs(rebill - cert["primal"]) / max(1.0, abs(cert["primal"]))
    assert rel_err < 1e-5, f"Re-bill mismatch: {rebill:.2f} vs {cert['primal']:.2f}"

    return dict(
        cost=float(cert["primal"]), rebill=rebill, rel_err=rel_err,
        gap=float(cert["gap"]), max_sim=max_sim,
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
    c_arr, d_arr = res.x[bl["c"]], res.x[bl["d"]]
    return float(res.fun), float(np.max(np.minimum(c_arr, d_arr))), n_bin, float(d_arr[neg].sum())


def build_region_mefs(reg, rrp_h, dem_h, ni_h, ss_curt_h, fuel_h, cats, shift_h=0):
    """OLS-with-intercept MEFs + exact AEMO 5-min volume-weighted curtailment scoring."""
    cat_idx = {c: i for i, c in enumerate(cats)}
    T = len(rrp_h)
    ef_vec = np.array([EF_AU[c] for c in cats], dtype=float)
    co2_rate = ef_vec @ fuel_h  # kg/h
    tot_gen = np.maximum(fuel_h.sum(axis=0), 0.0)
    fos_h = (fuel_h[cat_idx["brown_coal"]] + fuel_h[cat_idx["black_coal"]]
             + fuel_h[cat_idx["gas_ccgt"]] + fuel_h[cat_idx["gas_ocgt"]]
             + fuel_h[cat_idx["gas_steam"]] + fuel_h[cat_idx["liquid"]])
    bcoal_h = fuel_h[cat_idx["brown_coal"]] + fuel_h[cat_idx["black_coal"]]
    gas_h = fuel_h[cat_idx["gas_ccgt"]] + fuel_h[cat_idx["gas_ocgt"]] + fuel_h[cat_idx["gas_steam"]]
    hyd_h = fuel_h[cat_idx["hydro"]]
    bat_h = fuel_h[cat_idx["battery"]]
    nl_h = dem_h - fuel_h[cat_idx["wind"]] - fuel_h[cat_idx["solar"]]

    if shift_h != 0:
        co2_rate = np.roll(co2_rate, shift_h)
        fos_h = np.roll(fos_h, shift_h)
        bcoal_h = np.roll(bcoal_h, shift_h)
        gas_h = np.roll(gas_h, shift_h)
        hyd_h = np.roll(hyd_h, shift_h)
        bat_h = np.roll(bat_h, shift_h)
        ni_h = np.roll(ni_h, shift_h)
        nl_h = np.roll(nl_h, shift_h)
        tot_gen = np.roll(tot_gen, shift_h)

    avg_ci = float(co2_rate.sum() / max(tot_gen.sum(), 1.0))
    dco2 = np.diff(co2_rate)
    dfos = np.diff(fos_h)
    dnl = np.diff(nl_h)
    dcoal = np.diff(bcoal_h)
    dgas = np.diff(gas_h)
    dhyd = np.diff(hyd_h)
    dbat = np.diff(bat_h)
    dni = np.diff(ni_h)  # + = export
    dp = rrp_h[1:]

    bins = [
        ("<= 0", lambda x: x <= 0.0),
        ("(0, 60]", lambda x: (x > 0.0) & (x <= 60.0)),
        ("(60, 120]", lambda x: (x > 60.0) & (x <= 120.0)),
        ("(120, 250]", lambda x: (x > 120.0) & (x <= 250.0)),
        ("> 250", lambda x: x > 250.0),
    ]
    rows = []
    foss_pb = np.zeros(T)
    nl_pb = np.zeros(T)
    for lbl, fn in bins:
        md = fn(dp)
        ml = fn(rrp_h)
        sf = fit_ols_slope(dfos[md], dco2[md]) if md.sum() >= 20 else avg_ci
        sn = fit_ols_slope(dnl[md], dco2[md]) if md.sum() >= 20 else avg_ci
        foss_pb[ml] = sf
        nl_pb[ml] = sn
        rows.append(dict(
            label=lbl, n=int(md.sum()), s_fos=sf, s_nl=sn,
            dcoal=fit_ols_slope(dnl[md], dcoal[md]) if md.sum() >= 20 else 0.0,
            dgas=fit_ols_slope(dnl[md], dgas[md]) if md.sum() >= 20 else 0.0,
            dhyd=fit_ols_slope(dnl[md], dhyd[md]) if md.sum() >= 20 else 0.0,
            dbat=fit_ols_slope(dnl[md], dbat[md]) if md.sum() >= 20 else 0.0,
            dni=fit_ols_slope(dnl[md], dni[md]) if md.sum() >= 20 else 0.0,
        ))

    # Exact hourly curtailment absorption fraction at fleet scales 10, 100, 1000 MW
    # Weighted by actual AEMO SS_SOLAR+SS_WIND curtailment MW (only on RRP <= 0 hours!)
    neg_le0 = rrp_h <= 0.0
    neg_lt0 = rrp_h < 0.0
    f10 = np.where(neg_le0, np.minimum(ss_curt_h / 10.0, 1.0), 0.0)
    f100 = np.where(neg_le0, np.minimum(ss_curt_h / 100.0, 1.0), 0.0)
    f1000 = np.where(neg_le0, np.minimum(ss_curt_h / 1000.0, 1.0), 0.0)
    # Also unweighted price-gated sensitivity (proxies rooftop PV + semi-sched surplus <= 0)
    mefs = dict(
        AvgCI=np.full(T, avg_ci),
        Foss=foss_pb.copy(),
        Curt10=foss_pb * (1.0 - f10),
        Curt100=foss_pb * (1.0 - f100),
        Curt1000=foss_pb * (1.0 - f1000),
        CurtP0=np.where(neg_le0, 0.0, foss_pb),
        CurtLt0=np.where(neg_lt0, 0.0, foss_pb),
        CurtNL=np.where(neg_le0, 0.0, nl_pb),
        CurtNL_100=nl_pb * (1.0 - f100),
        CurtNL_1000=nl_pb * (1.0 - f1000),
    )
    return mefs, rows, avg_ci


def score(res, mefs, gas_ef=GAS_EF_HHV):
    return {k: (fsum(v * res["e"]) + gas_ef * res["g"].sum()) / 1000.0 for k, v in mefs.items()}


def run_audit(au_dir):
    cache_path = os.path.join(au_dir, "nem_cache.npz")
    z = np.load(cache_path)
    regs = [str(x) for x in z["regs"]]
    cats = [str(x) for x in z["cats"]]
    print("=" * 100)
    print("AUSTRALIA NEM (SA1, VIC1, NSW1, QLD1, TAS1) 2024-2025 INDUSTRIAL HEAT-PUMP & TES AUDIT")
    print("=" * 100)
    print(f"Cache: {cache_path} ({os.path.getsize(cache_path):,} B, sha256={sha256_prefix(cache_path)})")

    # 2025 hourly UTC timestamps (AEMO 2025/01/01 00:05..2026/01/01 00:00 AEST = interval-ending;
    # hour h starts at 2025-01-01 h:00 AEST)
    t0_aest = datetime(2025, 1, 1, 0, 0, tzinfo=AEST)
    dts_utc = [(t0_aest + timedelta(hours=h)).astimezone(timezone.utc) for h in range(8760)]

    # [1] 2025 regional mix, curtailment & empirical MEF regressions
    print("\n[1] 2025 NEM regional RRP, semi-scheduled curtailment & SCADA generation mix")
    mefs_by_reg = {}
    rrp_h_by_reg = {}
    curt_h_by_reg = {}
    nl_h_by_reg = {}
    for ri, reg in enumerate(regs):
        rrp5 = z["y25_rrp"][ri].astype(float)
        dem5 = z["y25_dem"][ri].astype(float)
        ni5 = z["y25_net_int"][ri].astype(float)
        sc5 = np.maximum(0.0, z["y25_ss_sol_u"][ri] - z["y25_ss_sol_c"][ri]).astype(float)
        wc5 = np.maximum(0.0, z["y25_ss_wnd_u"][ri] - z["y25_ss_wnd_c"][ri]).astype(float)
        rrp_h = rrp5.reshape(-1, 12).mean(axis=1)
        dem_h = dem5.reshape(-1, 12).mean(axis=1)
        ni_h = ni5.reshape(-1, 12).mean(axis=1)
        curt_h = (sc5 + wc5).reshape(-1, 12).mean(axis=1)
        fh = z["y25_fuel_h"][ri].astype(float)
        mefs, rows, avg_ci = build_region_mefs(reg, rrp_h, dem_h, ni_h, curt_h, fh, cats)
        mefs_by_reg[reg] = (mefs, rows, avg_ci, fh)
        rrp_h_by_reg[reg] = rrp_h
        curt_h_by_reg[reg] = curt_h
        ci = {c: i for i, c in enumerate(cats)}
        nl_h_by_reg[reg] = dem_h - fh[ci["wind"]] - fh[ci["solar"]]
        neg5 = rrp5 <= 0.0
        negh = rrp_h <= 0.0
        print(f"  {reg}: 5m mean=${rrp5.mean():6.2f} <=0:{100*neg5.mean():5.2f}% (hr:{100*negh.mean():5.2f}%) | "
              f"SolC={sc5.sum()/12e6:4.2f} WndC={wc5.sum()/12e6:4.2f} TWh | "
              f"AvgCI_SCADA={avg_ci:5.1f} kg/MWh")
        if reg in ("SA1", "VIC1", "NSW1", "QLD1"):
            print(f"    {'Bin':<10} {'n':>5} {'dCO2/dF':>8} {'dCO2/dNL':>8} {'dCoal':>6} {'dGas':>6} {'dHyd':>6} {'dBat':>6} {'dExp':>6}")
            for r in rows:
                print(f"    {r['label']:<10} {r['n']:5d} {r['s_fos']:8.1f} {r['s_nl']:8.1f} "
                      f"{r['dcoal']:6.2f} {r['dgas']:6.2f} {r['dhyd']:6.2f} {r['dbat']:6.2f} {r['dni']:6.2f}")

    # Load ERA5 COPs
    era5_cop = {}
    print("\n[2] 2025 ERA5 Australian air-source COPs (Lorenz-Carnot eta=0.50, 5K pinches)")
    for reg, city in CITY_MAP.items():
        t_arr, sha = load_era5(au_dir, city, dts_utc)
        c90, c75, c60 = lorenz_cop(t_arr, 90.0), lorenz_cop(t_arr, 75.0), lorenz_cop(t_arr, 60.0)
        era5_cop[reg] = (t_arr, c90, c75, c60)
        print(f"  {reg} ({city:<9}, sha={sha}): T={t_arr.min():.1f}..{t_arr.max():.1f} C (mean {t_arr.mean():.1f}) | "
              f"60C={c60.mean():.3f}  75C={c75.mean():.3f}  90C={c90.mean():.3f} (min {c90.min():.3f})")

    # [3] Wholesale energy-only across all 5 NEM regions (Const COP=2.5, 0.8 MW / 8 MWh, 95% RTE)
    print("\n[3] Question (A): Wholesale RRP energy-only across all 5 NEM regions (2025, Const COP=2.5, 0.8 MW / 8 MWh)")
    print(f"  {'Reg':<5} {'Bill AUD':>10} {'Saved AUD':>10} {'Save%':>6} {'AvgCI':>7} {'Foss':>7} "
          f"{'Curt10':>7} {'C100':>7} {'C1000':>7} {'CurtP0':>7} {'CurtNL':>7}")
    p0_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                 eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    for reg in regs:
        rrp_h = rrp_h_by_reg[reg]
        mefs = mefs_by_reg[reg][0]
        r0 = solve_au_lp(p0_c, rrp_h, no_dis_mask=(rrp_h <= 0.0))
        r1 = solve_au_lp(p1_c, rrp_h, no_dis_mask=(rrp_h <= 0.0))
        c0, c1 = score(r0, mefs), score(r1, mefs)
        sav = r0["cost"] - r1["cost"]
        pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
        print(f"  {reg:<5} {r1['cost']:10,.0f} {sav:10,.0f} {100*sav/max(r0['cost'],1):5.1f}% "
              f"{pct('AvgCI'):+6.2f}% {pct('Foss'):+6.2f}% {pct('Curt10'):+6.2f}% "
              f"{pct('Curt100'):+6.2f}% {pct('Curt1000'):+6.2f}% {pct('CurtP0'):+6.2f}% {pct('CurtNL'):+6.2f}%")

    # [3b] 2025 5-min (105,120) vs hourly check on SA1 and VIC1 (wholesale RRP!)
    print("\n[3b] 2025 5-minute (105,120 slots) vs hourly wholesale RRP check (SA1 & VIC1, 0.8 MW / 8 MWh)")
    for ri, reg in [(0, "SA1"), (1, "VIC1")]:
        rrp5 = z["y25_rrp"][ri].astype(float)
        sc5 = np.maximum(0.0, z["y25_ss_sol_u"][ri] - z["y25_ss_sol_c"][ri]).astype(float)
        wc5 = np.maximum(0.0, z["y25_ss_wnd_u"][ri] - z["y25_ss_wnd_c"][ri]).astype(float)
        dt = 1.0 / 12.0
        p5 = Plant(demand=dt, cop=2.5, import_cap=0.8 * dt, store=8.0, charge=dt, discharge=dt,
                   eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION ** dt)
        r5 = solve_au_lp(p5, rrp5, no_dis_mask=(rrp5 <= 0.0))
        b5 = float(np.sum(rrp5 * 0.4 * dt))
        rh = solve_au_lp(p1_c, rrp_h_by_reg[reg], no_dis_mask=(rrp_h_by_reg[reg] <= 0.0))
        bh = float(np.sum(rrp_h_by_reg[reg] * 0.4))
        s5, sh = b5 - r5["cost"], bh - rh["cost"]
        # Quick % of negative-price charging MWh
        neg_share_5 = 100.0 * float(r5["e"][rrp5 <= 0.0].sum()) / r5["elec_mwh"]
        neg_share_h = 100.0 * float(rh["e"][rrp_h_by_reg[reg] <= 0.0].sum()) / rh["elec_mwh"]
        print(f"  {reg}: 5m sav AUD {s5:,.0f} (base {b5:,.0f}, <=0_E={neg_share_5:.1f}%) vs "
              f"1h sav AUD {sh:,.0f} (base {bh:,.0f}, <=0_E={neg_share_h:.1f}%) | "
              f"diff={100*(s5-sh)/max(sh,1):+.1f}%")

    # [3c] 2024 leap-year replication (hourly wholesale RRP across SA1/VIC1/NSW1/QLD1)
    print("\n[3c] 2024 leap-year replication (hourly RRP, 8,784 hrs, 2025 MEFs proxy check, 0.8 MW / 8 MWh)")
    for ri, reg in enumerate(regs[:4]):
        rrp24_h = z["y24_rrp"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        sc24 = np.maximum(0.0, z["y24_ss_sol_u"][ri] - z["y24_ss_sol_c"][ri]).astype(float)
        wc24 = np.maximum(0.0, z["y24_ss_wnd_u"][ri] - z["y24_ss_wnd_c"][ri]).astype(float)
        c24_h = (sc24 + wc24).reshape(-1, 12).mean(axis=1)
        m25 = mefs_by_reg[reg][0]
        # Build flat proxy using 2025 average fossil slope for 2024 price-gated curtailment
        sf_25 = float(np.median(m25["Foss"]))
        neg24 = rrp24_h <= 0.0
        f10_24 = np.where(neg24, np.minimum(c24_h / 10.0, 1.0), 0.0)
        f1k_24 = np.where(neg24, np.minimum(c24_h / 1000.0, 1.0), 0.0)
        r0 = solve_au_lp(p0_c, rrp24_h, no_dis_mask=neg24)
        r1 = solve_au_lp(p1_c, rrp24_h, no_dis_mask=neg24)
        c0_10 = fsum(sf_25 * (1 - f10_24) * r0["e"]); c1_10 = fsum(sf_25 * (1 - f10_24) * r1["e"])
        c0_1k = fsum(sf_25 * (1 - f1k_24) * r0["e"]); c1_1k = fsum(sf_25 * (1 - f1k_24) * r1["e"])
        print(f"  2024 {reg}: sav AUD {r0['cost']-r1['cost']:9,.0f} (<=0: {100*neg24.mean():.1f}%) | "
              f"Curt10={100*(c1_10-c0_10)/c0_10:+6.2f}%  Curt1k={100*(c1_1k-c0_1k)/c0_1k:+6.2f}%")

    # [4] Question (B): Published 2025-26 DNSP tariffs vs Solar Sponge vs Top-200 RL vs Static TOU
    print("\n[4] Question (B): SA1 (SA Power Networks LBAD 2025-26 ex-GST) & VIC1 (CitiPower CLLV1) & NSW1 (Ausgrid EA305)")
    def run_sa1_block(label, cop_val, cap_mw, tes_mwh):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (8760,))
        min_cap = float(np.max(1.0 / cop_arr))
        base_e = 1.0 / cop_arr
        p0 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw), store=0.0)
        p1 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw),
                   store=tes_mwh, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        dt_loc = [d.astimezone(TZ_MAP["SA1"]) for d in dts_utc]
        wd = np.array([d.weekday() < 5 for d in dt_loc])
        hr = np.array([d.hour for d in dt_loc])
        mo = np.array([d.month for d in dt_loc])
        is_pk_ene = wd & (hr >= 7) & (hr < 21)
        is_pk_dem = np.isin(mo, [11, 12, 1, 2, 3]) & (hr >= 17) & (hr < 21)
        is_any = np.ones(8760, dtype=bool)
        is_sponge = (hr >= 10) & (hr < 15)  # Solar Sponge 10am-3pm all days
        rrp = rrp_h_by_reg["SA1"]
        mefs = mefs_by_reg["SA1"][0]
        # Reference SAPN LBAD network bill (excl RRP & env) on flat no-storage load
        lbad_ene = np.where(is_pk_ene, SAPN_PEAK_ENE, SAPN_OFFP_ENE)
        ref_net = fsum(lbad_ene * base_e) + (SAPN_PEAK_DEM_MW * float(base_e[is_pk_dem].max())
                                             + SAPN_ANYTIME_DEM_MW * float(base_e.max()))
        # Revenue-neutral Solar Sponge scale (zero 10-3pm vol, drop Anytime demand)
        sp_ene_raw = np.where(is_sponge, 0.0, np.where(is_pk_ene, SAPN_PEAK_ENE, SAPN_OFFP_ENE))
        raw_sp = fsum(sp_ene_raw * base_e) + SAPN_PEAK_DEM_MW * float(base_e[is_pk_dem].max())
        sp_scale = ref_net / raw_sp
        # Revenue-neutral Top-200 residual-load scarcity adder
        nl_sc = np.zeros(8760, dtype=bool)
        nl_sc[np.argsort(nl_h_by_reg["SA1"])[-200:]] = True
        top200_rate = ref_net / float(base_e[nl_sc].max())

        dcap_th = max(0.0, cap_mw - min_cap) * float(cop_arr.mean())
        capex_lo = dcap_th * HP_CAPEX_TIERS[0] + tes_mwh * TES_CAPEX_PER_MWH
        capex_hi = dcap_th * HP_CAPEX_TIERS[2] + tes_mwh * TES_CAPEX_PER_MWH
        print(f"\n  --- SA1 {label} (min_cap={min_cap:.3f} MW_e, ref LBAD net=AUD {ref_net:,.0f}/yr, "
              f"sp_scale={sp_scale:.3f}, top200={top200_rate:,.0f}/MW-yr) ---")
        print(f"  {'Tariff':<22} {'Bill AUD':>10} {'Saved AUD':>10} {'Save%':>6} {'Pk/EPk':>11} "
              f"{'Foss':>7} {'Curt10':>7} {'C100':>7} {'C1000':>7} {'CurtP0':>7} {'Paybk':>10}")
        cases = [
            ("rrp_only", rrp, [], rrp <= 0.0),
            ("rrp+env", rrp + ENV_FEE_MWH, [], (rrp + ENV_FEE_MWH) <= 0.0),
            ("sapn_lbad (actual)", rrp + ENV_FEE_MWH + lbad_ene,
             [(is_pk_dem, SAPN_PEAK_DEM_MW), (is_any, SAPN_ANYTIME_DEM_MW)],
             (rrp + ENV_FEE_MWH + lbad_ene <= 0.0) & (~is_pk_dem)),
            ("sapn_sponge (rev-neut)", rrp + ENV_FEE_MWH + sp_ene_raw * sp_scale,
             [(is_pk_dem, SAPN_PEAK_DEM_MW * sp_scale)],
             (rrp + ENV_FEE_MWH + sp_ene_raw * sp_scale <= 0.0) & (~is_pk_dem)),
            ("pure_anytime_ncp", rrp + ENV_FEE_MWH,
             [(is_any, SAPN_PEAK_DEM_MW + SAPN_ANYTIME_DEM_MW)],
             (rrp + ENV_FEE_MWH <= 0.0)),
            ("top200_nl (rev-neut)", rrp + ENV_FEE_MWH,
             [(nl_sc, top200_rate)],
             (rrp + ENV_FEE_MWH <= 0.0) & (~nl_sc)),
            ("static_tou (100/220)", np.where(is_pk_ene, 220.0, 100.0), [], np.zeros(8760, dtype=bool)),
        ]
        out = {}
        for name, lp, dt_list, nd in cases:
            r0 = solve_au_lp(p0, lp, dt_list, nd)
            r1 = solve_au_lp(p1, lp, dt_list, nd)
            c0, c1 = score(r0, mefs), score(r1, mefs)
            sav = r0["cost"] - r1["cost"]
            pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
            epk = r1["pks"][0] if dt_list else 0.0
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 and tes_mwh > 0 else "n/a"
            print(f"  {name:<22} {r1['cost']:10,.0f} {sav:10,.0f} {100*sav/max(r0['cost'],1):5.1f}% "
                  f"{r1['peak_mw']:4.2f}/{epk:4.2f} "
                  f"{pct('Foss'):+6.2f}% {pct('Curt10'):+6.2f}% {pct('Curt100'):+6.2f}% "
                  f"{pct('Curt1000'):+6.2f}% {pct('CurtP0'):+6.2f}% {pb:>10}")
            out[name] = (r0, r1, c0, c1, sav)
        return out

    sa_c08 = run_sa1_block("Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0)
    sa_era = run_sa1_block("Adelaide ERA5 90C, 0.8/8", era5_cop["SA1"][1], 0.8, 8.0)
    sa_c16 = run_sa1_block("Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0)

    # VIC1 CitiPower CLLV1 (highlighting 1pm-4pm summer afternoon demand trap!)
    print("\n  --- VIC1 (brown coal + 25% <=$0) CitiPower CLLV1 structure (0.8/8, Const COP=2.5) ---")
    dt_vic = [d.astimezone(TZ_MAP["VIC1"]) for d in dts_utc]
    wd_v = np.array([d.weekday() < 5 for d in dt_vic])
    hr_v = np.array([d.hour for d in dt_vic])
    mo_v = np.array([d.month for d in dt_vic])
    roll_m = wd_v & (hr_v >= 7) & (hr_v < 19)
    sum_m = np.isin(mo_v, [12, 1, 2, 3]) & wd_v & (hr_v >= 13) & (hr_v < 16)
    rrp_v = rrp_h_by_reg["VIC1"]
    mef_v = mefs_by_reg["VIC1"][0]
    nl_sc_v = np.zeros(8760, dtype=bool)
    nl_sc_v[np.argsort(nl_h_by_reg["VIC1"])[-200:]] = True
    ref_vic = (CITI_ROLL_DEM_MW_YR + 4 * CITI_SUM_INC_MW_MO) * 0.4
    vic_cases = [
        ("rrp+env", rrp_v + ENV_FEE_MWH, [], (rrp_v + ENV_FEE_MWH) <= 0.0),
        ("citipower_cllv1", rrp_v + ENV_FEE_MWH,
         [(roll_m, CITI_ROLL_DEM_MW_YR)] + [(sum_m & (mo_v == m), CITI_SUM_INC_MW_MO) for m in (12, 1, 2, 3)],
         (rrp_v + ENV_FEE_MWH <= 0.0) & (~roll_m)),
        ("top200_nl (rev-neut)", rrp_v + ENV_FEE_MWH, [(nl_sc_v, ref_vic / 0.4)],
         (rrp_v + ENV_FEE_MWH <= 0.0) & (~nl_sc_v)),
        ("static_tou (100/220)", np.where(roll_m, 220.0, 100.0), [], np.zeros(8760, dtype=bool)),
    ]
    for name, lp, dt_list, nd in vic_cases:
        r0 = solve_au_lp(p0_c, lp, dt_list, nd)
        r1 = solve_au_lp(p1_c, lp, dt_list, nd)
        c0, c1 = score(r0, mef_v), score(r1, mef_v)
        pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
        print(f"  {name:<22} sav AUD {r0['cost']-r1['cost']:9,.0f} pk={r1['peak_mw']:.2f} "
              f"AvgCI={pct('AvgCI'):+6.2f}% Foss={pct('Foss'):+6.2f}% "
              f"Curt10={pct('Curt10'):+6.2f}% C1k={pct('Curt1000'):+6.2f}% CurtNL={pct('CurtNL'):+6.2f}%")

    # NSW1 Ausgrid EA305
    print("\n  --- NSW1 (black coal + 15% <=$0) Ausgrid EA305 structure (0.8/8, Const COP=2.5) ---")
    dt_nsw = [d.astimezone(TZ_MAP["NSW1"]) for d in dts_utc]
    wd_n = np.array([d.weekday() < 5 for d in dt_nsw])
    hr_n = np.array([d.hour for d in dt_nsw])
    cap_n = wd_n & (hr_n >= 15) & (hr_n < 21)
    ea_ene = np.where(cap_n, AUSG_PEAK_ENE, AUSG_OFFP_ENE)
    rrp_n = rrp_h_by_reg["NSW1"]
    mef_n = mefs_by_reg["NSW1"][0]
    nl_sc_n = np.zeros(8760, dtype=bool)
    nl_sc_n[np.argsort(nl_h_by_reg["NSW1"])[-200:]] = True
    ref_nsw = fsum(ea_ene * 0.4) + AUSG_CAP_MW_YR * 0.4
    for name, lp, dt_list, nd in [
        ("rrp+env", rrp_n + ENV_FEE_MWH, [], (rrp_n + ENV_FEE_MWH) <= 0.0),
        ("ausgrid_ea305", rrp_n + ENV_FEE_MWH + ea_ene, [(cap_n, AUSG_CAP_MW_YR)],
         (rrp_n + ENV_FEE_MWH + ea_ene <= 0.0) & (~cap_n)),
        ("top200_nl (rev-neut)", rrp_n + ENV_FEE_MWH, [(nl_sc_n, ref_nsw / 0.4)],
         (rrp_n + ENV_FEE_MWH <= 0.0) & (~nl_sc_n)),
    ]:
        r0 = solve_au_lp(p0_c, lp, dt_list, nd)
        r1 = solve_au_lp(p1_c, lp, dt_list, nd)
        c0, c1 = score(r0, mef_n), score(r1, mef_n)
        pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
        print(f"  {name:<22} sav AUD {r0['cost']-r1['cost']:9,.0f} pk={r1['peak_mw']:.2f} "
              f"AvgCI={pct('AvgCI'):+6.2f}% Foss={pct('Foss'):+6.2f}% "
              f"Curt10={pct('Curt10'):+6.2f}% C1k={pct('Curt1000'):+6.2f}% CurtNL={pct('CurtNL'):+6.2f}%")

    # [5] MILP cross-check on SA1 wholesale RRP (hundreds of negative hours!)
    print("\n[5] Exact HiGHS MILP cross-check (SA1 wholesale RRP, negative-price cycling guard)")
    rrp_sa = rrp_h_by_reg["SA1"]
    mm = Model(p1_c, 8760)
    res_u = linprog(mm.cost_vector(rrp_sa), A_eq=mm.A, b_eq=mm.b, bounds=np.c_[mm.lb, mm.ub], method="highs")
    sim_u = float(np.max(np.minimum(res_u.x[mm.blocks["c"]], res_u.x[mm.blocks["d"]])))
    r_g = solve_au_lp(p1_c, rrp_sa, no_dis_mask=(rrp_sa <= 0.0))
    m_obj, m_sim, nbin, m_negd = solve_milp_check(p1_c, rrp_sa)
    print(f"  SA1 0.8/8: unguarded LP AUD {res_u.fun:,.2f} (max_sim={sim_u:.2f}) | "
          f"guard LP AUD {r_g['cost']:,.2f} (sim={r_g['max_sim']:.1e}) | "
          f"MILP({nbin} bin) AUD {m_obj:,.2f} (sim={m_sim:.1e}, neg_dis={m_negd:.1f}) | diff={r_g['cost']-m_obj:+.2f}")

    # [6] Question (C): Hybrid gas-boiler displacement in SA1 vs VIC1 (AUD 66.67/MWh_th; 229.0 kg/MWh_th)
    print(f"\n[6] Question (C): Hybrid HP+TES vs 100% Gas Boiler (AUD {GAS_PRICE_HHV:.2f}/MWh_HHV = "
          f"AUD {GAS_PRICE_HHV/GAS_EFF_HHV:.2f}/MWh_th; {GAS_EF_TH:.1f} kg/MWh_th)")
    g_base_cost = 8760.0 * GAS_PRICE_HHV / GAS_EFF_HHV
    g_base_co2 = 8760.0 * GAS_EF_TH / 1000.0
    print(f"  100% Gas Boiler baseline: AUD {g_base_cost:,.0f}/yr, {g_base_co2:,.1f} tCO2/yr")
    for reg, lbl in [("SA1", "SA1 Adelaide 90C"), ("VIC1", "VIC1 Melbourne 90C")]:
        cop_arr = era5_cop[reg][1]
        rrp = rrp_h_by_reg[reg]
        mefs = mefs_by_reg[reg][0]
        nl_sc = np.zeros(8760, dtype=bool)
        nl_sc[np.argsort(nl_h_by_reg[reg])[-200:]] = True
        base_e = 1.0 / cop_arr
        pl_g = Plant(demand=1.0, cop=cop_arr, import_cap=0.8, gas=True, gas_eff=GAS_EFF_HHV,
                     gas_price=GAS_PRICE_HHV, gas_ef=GAS_EF_HHV, store=8.0, charge=1.0, discharge=1.0,
                     eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        if reg == "SA1":
            dt_loc = [d.astimezone(TZ_MAP["SA1"]) for d in dts_utc]
            wd = np.array([d.weekday() < 5 for d in dt_loc])
            hr = np.array([d.hour for d in dt_loc])
            mo = np.array([d.month for d in dt_loc])
            is_pk_ene = wd & (hr >= 7) & (hr < 21)
            is_pk_dem = np.isin(mo, [11, 12, 1, 2, 3]) & (hr >= 17) & (hr < 21)
            lbad_ene = np.where(is_pk_ene, SAPN_PEAK_ENE, SAPN_OFFP_ENE)
            ref_net = fsum(lbad_ene * base_e) + SAPN_PEAK_DEM_MW * float(base_e[is_pk_dem].max()) + SAPN_ANYTIME_DEM_MW * float(base_e.max())
            is_sponge = (hr >= 10) & (hr < 15)
            sp_ene = np.where(is_sponge, 0.0, lbad_ene)
            sp_sc = ref_net / (fsum(sp_ene * base_e) + SAPN_PEAK_DEM_MW * float(base_e[is_pk_dem].max()))
            tdefs = [
                ("sapn_lbad", rrp + ENV_FEE_MWH + lbad_ene, [(is_pk_dem, SAPN_PEAK_DEM_MW), (np.ones(8760, bool), SAPN_ANYTIME_DEM_MW)]),
                ("sapn_sponge", rrp + ENV_FEE_MWH + sp_ene * sp_sc, [(is_pk_dem, SAPN_PEAK_DEM_MW * sp_sc)]),
                ("top200_nl", rrp + ENV_FEE_MWH, [(nl_sc, ref_net / float(base_e[nl_sc].max()))]),
            ]
        else:
            ref_vic = (CITI_ROLL_DEM_MW_YR + 4 * CITI_SUM_INC_MW_MO) * float(base_e.max())
            tdefs = [
                ("rrp+env", rrp + ENV_FEE_MWH, []),
                ("top200_nl", rrp + ENV_FEE_MWH, [(nl_sc, ref_vic / float(base_e[nl_sc].max()))]),
            ]
        cap_th = 0.8 * float(cop_arr.mean())
        capex_lo = cap_th * HP_CAPEX_TIERS[0] + 8.0 * TES_CAPEX_PER_MWH
        capex_hi = cap_th * HP_CAPEX_TIERS[2] + 8.0 * TES_CAPEX_PER_MWH
        for tn, lp, dl in tdefs:
            nd = (lp <= 0.0) & (~(dl[0][0] if dl else np.zeros(8760, bool)))
            rh = solve_au_lp(pl_g, lp, dl, nd)
            ch = score(rh, mefs)
            sav = g_base_cost - rh["cost"]
            gsh = 100.0 * rh["gas_mwh"] * GAS_EFF_HHV / 8760.0
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 else "n/a"
            print(f"  {lbl:<19} {tn:<12}: sav AUD {sav:9,.0f} gas={gsh:4.1f}% "
                  f"AvgCI={100*(ch['AvgCI']-g_base_co2)/g_base_co2:+5.1f}% "
                  f"Foss={100*(ch['Foss']-g_base_co2)/g_base_co2:+5.1f}% "
                  f"Curt10={100*(ch['Curt10']-g_base_co2)/g_base_co2:+5.1f}% pb={pb} yr")

    # [7] Clock ±1h robustness for SA1 & VIC1
    print("\n[7] MEF ±1h clock-shift robustness (rrp_only, 0.8/8, Const COP=2.5)")
    for ri, reg in [(0, "SA1"), (1, "VIC1"), (2, "NSW1"), (3, "QLD1")]:
        rrp_h = rrp_h_by_reg[reg]
        fh = mefs_by_reg[reg][3]
        ni_h = z["y25_net_int"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        dem_h = z["y25_dem"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        r0 = solve_au_lp(p0_c, rrp_h, no_dis_mask=(rrp_h <= 0.0))
        r1 = solve_au_lp(p1_c, rrp_h, no_dis_mask=(rrp_h <= 0.0))
        line = []
        for sh in (-1, 0, +1):
            ms, *_ = build_region_mefs(reg, rrp_h, dem_h, ni_h, curt_h_by_reg[reg], fh, cats, shift_h=sh)
            c0, c1 = score(r0, ms), score(r1, ms)
            line.append(f"{sh:+d}h: C10={100*(c1['Curt10']-c0['Curt10'])/c0['Curt10']:+.2f}%/C1k={100*(c1['Curt1000']-c0['Curt1000'])/c0['Curt1000']:+.2f}%")
        print(f"  {reg}: " + " | ".join(line))

    print("\nDONE AUSTRALIA NEM 2024-2025 AUDIT")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--au", required=True)
    args = ap.parse_args()
    run_audit(args.au)


if __name__ == "__main__":
    main()
