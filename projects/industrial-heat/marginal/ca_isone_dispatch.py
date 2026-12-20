"""Ontario (IESO Class A 5CP) & New England (ISO-NE) 2024-2025 industrial heat-pump & TES audit.

Extends P5 into two contrasting North American cold-climate markets (strictly native
currency per grid: CAD ex-HST for Ontario, USD for New England — ZERO FX pooling,
ZERO PJM data, ZERO CAPTCHA/login bypass):

  1. Ontario IESO (reports-public.ieso.ca, EST year-round, zero coal since 2014):
     - Complete CY2024 (8,784 exact hrs: PUB_PriceHOEPPredispOR_2024.csv,
       PUB_Demand_2024.csv, PUB_GenOutputbyFuelHourly_2024.xml) + Jan-Apr 2025
       MRP-eve HOEP (2,880 hrs ending right before May 1, 2025 MRP transition!)
       + full CY2025 Demand/GenFuel & official Final 5CP (PUB_ICIPeakTracker_2025.xml).
       Note: reports-public.ieso.ca retains only rolling 90 days of post-May-1-2025
       MRP OZP XMLs, so NO May-Dec 2025 prices are fabricated.
     - World's most extreme coincident-peak tariff: Class A 5CP Global Adjustment
       (2024 pool CAD 8.007B / 116,234 MW = CAD 344,425/MW-yr = CAD 68,885/MW/CP;
       plus 2025 pool ~CAD 5.27B / 122,975 MW = CAD 214,271/MW-yr; plus Edgecom
       blended benchmark CAD 405,000/MW-yr) vs Class B GA (CAD 70.10/MWh 2024 avg,
       CAD 45.65/MWh 2025 avg) + Toronto Hydro GS 50-999 kW (OEB EB-2023-0195:
       CAD 10.5170/kVA/30d dist + CAD 2.8543/kW/30d RTSR Conn + CAD 14.00/MWh RTSR Net).
     - Ex-ante 2024 -> 2025 causal 5CP alert test against official Final 2025 5CP hours
       (1-peak-hour-per-day ICI rule!) vs forgiving top200_nl single-hour spike cliff.
     - Hybrid 90 C gas boiler (Enbridge Rate 110 EGD, HHV 38.8 MJ/m3, eta_HHV=0.81):
       Canada's Apr 1, 2025 federal fuel-charge repeal (15.25 -> 0.00 c/m3) vs
       Ontario EPS CAD 80/t (2025) and CAD 95/t (2026)!

  2. New England ISO-NE (iso-ne.com/histRpts, exact 8,760 physical EST/EDT hrs):
     - Full CY2025 DA & RT final LMPs across .Z.NEMASSBOST (Boston), .H.INTERNAL_HUB,
       .Z.MAINE (wind), .Z.CONNECTICUT, .Z.NEWHAMPSHIRE (DST 02/02X verified).
     - EIA-930 2025 ISNE mix (115.28 TWh dem, 60.09 gas, 27.46 nuc, 0.28 coal, 1.22 oil).
     - Eversource Greater Boston G-3 ($14.64 dist + $12.87 trans = $27.51/kW-mo,
       $330,120/MW-yr!) + ISO-NE FCA 16 SENE ($2.639/kW-mo = $31,668/MW-yr) vs top200_nl.
     - EIA 2025 MA industrial natural gas: $14.88/Mcf ($60.45/MWh_th; Dec $18.44/Mcf!).

Run from repository root:
    python3 projects/industrial-heat/marginal/ca_isone_dispatch.py
"""
import csv
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import us_spp_nyiso as usn  # noqa: E402
from storage import certify, check  # noqa: E402

DATA = Path("/tmp/rgw_heat/ca_isone")
EIA_DIR = Path("/tmp/rgw_heat/us_spp_nyiso/eia")
EST = timezone(timedelta(hours=-5))
ET_ZONE = ZoneInfo("America/New_York")

# Engineering & P5 CAPEX parameters (native currency: CAD for ON, USD for ISO-NE — NO FX pooling)
CRF_7_15 = 0.07 * (1.07 ** 15) / (1.07 ** 15 - 1.0)
TES_USD_KWH = 50.0
HP_USD_KW = (350.0, 1120.0)
# CAD indicative P5 equivalents (~1.37 CAD/USD, labeled strictly CAD — never pooled with USD!)
TES_CAD_KWH = 68.5
HP_CAD_KW = (480.0, 1535.0)
ETA_RT = 0.95
RETENTION = 0.999

# Direct net-generation combustion EFs (kg CO2/MWh_el)
EF_GAS = 400.0
EF_OIL = 750.0
EF_COAL = 950.0

# --- Ontario IESO 2024-2025 published rates (CAD, ex-HST) ---
ON_GA_POOL_2024 = 8_006_790_000.0   # Edgecom/IESO 2024 settled total GA pool (CAD)
ON_GA_POOL_2025 = 5_270_000_000.0   # 2025 approximate total GA pool (CAD, enorb/IESO)
ON_CLASS_A_EDGECOM = 405_000.0      # CAD/MW-yr blended market benchmark (Edgecom)
ON_CLASS_B_2024 = 70.10             # CAD/MWh (IESO Year in Review 2024: 7.01 c/kWh)
ON_CLASS_B_2025_MO = (41.09, 3.00, 69.48, 69.15, 134.93, 59.72, 14.38, 30.10, 61.85, 48.85, 18.16, -2.92)
# Toronto Hydro GS 50-999 kW (OEB EB-2023-0195, eff. Jan 1, 2025, PF=1.0; /30 days -> *365/12/30)
TH_DIST_MW_MO = 10.5170 * (365.0 / 12.0 / 30.0) * 1000.0   # CAD 10,663.07/MW-mo (127,957/MW-yr)
TH_RTSR_CONN_MW_MO = 2.8543 * (365.0 / 12.0 / 30.0) * 1000.0  # CAD 2,893.94/MW-mo (34,727/MW-yr)
TH_RTSR_NET_MWH = 14.00                                     # CAD 0.01400/kWh (OEB schedule)
# Enbridge Gas Rate 110 (EGD Zone, 2025, HHV 38.8 MJ/m3 = 10.7778 kWh_HHV/m3, eta_HHV=0.81 = 0.90 LHV)
ENBRIDGE_MWH_HHV_M3 = 38.8 / 3600.0
ENBRIDGE_ETA_HHV = 0.81
ENBRIDGE_BASE_CAD_M3 = 0.122351 - 0.023917 + 0.009420 + 0.010165 + 0.000145  # 0.118164 CAD/m3 (Oct/Jul 2025)
ENBRIDGE_FED_CARBON_M3 = 0.1525     # pre-Apr 1, 2025 (15.25 c/m3 == CAD 80/tCO2 -> 1.90625 kg CO2/m3)
ENBRIDGE_EF_M3 = ENBRIDGE_FED_CARBON_M3 / 0.080  # 1.90625 kg CO2/m3
ON_GAS_EF_MWH_TH = (ENBRIDGE_EF_M3 / ENBRIDGE_MWH_HHV_M3) / ENBRIDGE_ETA_HHV  # 218.36 kg CO2/MWh_th
ON_GAS_POST_APR = (ENBRIDGE_BASE_CAD_M3 / ENBRIDGE_MWH_HHV_M3) / ENBRIDGE_ETA_HHV
ON_GAS_PRE_APR = ((ENBRIDGE_BASE_CAD_M3 + ENBRIDGE_FED_CARBON_M3) / ENBRIDGE_MWH_HHV_M3) / ENBRIDGE_ETA_HHV
ON_GAS_EPS95 = ON_GAS_POST_APR + 95.0 * (ON_GAS_EF_MWH_TH / 1000.0)

# --- New England ISO-NE 2025 published rates (USD) ---
EV_G3_DIST_MW_MO = 14640.0   # Eversource Greater Boston G-3 (mass.gov, $14.64/kW-mo)
EV_G3_TRANS_MW_MO = 12870.0  # Transmission demand ($12.87/kW-mo)
EV_G3_TOT_MW_MO = EV_G3_DIST_MW_MO + EV_G3_TRANS_MW_MO  # $27.51/kW-mo = $330,120/MW-yr
ISONE_FCA16_SENE = 2639.0 * 12.0   # $2.639/kW-mo (2025-26 CCP, Boston/SENE) = $31,668/MW-yr
ISONE_FCA16_ROP = 2591.0 * 12.0    # $2.591/kW-mo (Rest-of-Pool)
# EIA 2025 MA industrial natural gas ($14.88/Mcf annual avg; Dec $18.44/Mcf!)
MA_GAS_MCF_2025 = 14.88
MA_GAS_MCF_DEC = 18.44
MA_GAS_MMBTU_MCF = 1.037
US_GAS_EF_MWH_TH = (53.06 * 3.4121416) / 0.81  # 223.52 kg CO2/MWh_th


def sha12(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:12]


def load_ieso_year(year):
    """Load IESO EST hourly Demand, GenOutputbyFuelHourly, and (for 2024/Jan-Apr 25) HOEP."""
    dem_rows = [r for r in csv.reader(open(DATA / f"ieso/PUB_Demand_{year}.csv")) if len(r) == 4 and r[0][:4] == str(year)]
    dem_map = {(r[0], int(r[1])): (float(r[2]), float(r[3])) for r in dem_rows}
    # Expected hours in EST calendar year
    from datetime import date
    d = date(year, 1, 1)
    keys = []
    while d.year == year:
        for h in range(1, 25):
            keys.append((d.isoformat(), h))
        d += timedelta(days=1)
    n = len(keys)
    on_dem = np.array([dem_map[k][1] if k in dem_map else np.nan for k in keys], float)
    n_dem_miss = int(np.isnan(on_dem).sum())
    if n_dem_miss > 0:
        good = np.flatnonzero(~np.isnan(on_dem))
        on_dem[np.isnan(on_dem)] = np.interp(np.flatnonzero(np.isnan(on_dem)), good, on_dem[good])

    # GenOutputbyFuelHourly XML
    root = ET.parse(DATA / f"ieso/PUB_GenOutputbyFuelHourly_{year}.xml").getroot()
    ns = {"x": "http://www.ieso.ca/schema"}
    gen = {fl: np.zeros(n) for fl in ("BIOFUEL", "GAS", "HYDRO", "NUCLEAR", "SOLAR", "WIND", "OTHER")}
    kidx = {k: i for i, k in enumerate(keys)}
    for dd in root.findall(".//x:DailyData", ns):
        ds = dd.find("x:Day", ns).text
        for hd in dd.findall("x:HourlyData", ns):
            hh = int(hd.find("x:Hour", ns).text)
            ii = kidx.get((ds, hh))
            if ii is None:
                continue
            for ft in hd.findall(".//x:FuelTotal", ns):
                fl = ft.find("x:Fuel", ns).text
                ov = ft.find(".//x:Output", ns)
                if fl in gen and ov is not None and ov.text:
                    gen[fl][ii] = float(ov.text)

    # HOEP (full 2024; Jan-Apr 2025 only!)
    p_rows = [r for r in csv.reader(open(DATA / f"ieso/PUB_PriceHOEPPredispOR_{year}.csv"))
              if len(r) >= 4 and r[0][:4] == str(year)]
    p_map = {(r[0], int(r[1])): (float(r[2]), float(r[3]) if r[3].strip() else np.nan) for r in p_rows}
    hoep = np.array([p_map[k][0] if k in p_map else np.nan for k in keys], float)
    pd1 = np.array([p_map[k][1] if k in p_map else np.nan for k in keys], float)
    nl = on_dem - gen["WIND"] - gen["SOLAR"] - gen["NUCLEAR"]
    co2 = gen["GAS"] * EF_GAS
    tot_gen = sum(gen.values())
    mo = np.array([int(k[0][5:7]) - 1 for k in keys], int)
    return dict(keys=keys, kidx=kidx, on_dem=on_dem, n_dem_miss=n_dem_miss,
                gen=gen, hoep=hoep, pd1=pd1, nl=nl, co2=co2, tot_gen=tot_gen,
                avg_ci=co2 / np.maximum(tot_gen, 1.0), mo=mo)


def load_ici_final_5cp(xml_path, kidx):
    root = ET.parse(xml_path).getroot()
    ns = {"x": "http://www.ieso.ca/schema"}
    out = []
    for dp in root.findall(".//x:datapoint", ns):
        st = dp.find("x:status", ns)
        if st is None or (st.text or "").strip() != "Final":
            continue
        dd = dp.find(".//x:deliveryDate", ns).text
        hh = int(dp.find(".//x:deliveryHour", ns).text)
        vv = float(dp.find("x:value", ns).text)
        if (dd, hh) in kidx and vv > 0:
            out.append((vv, dd, hh, kidx[(dd, hh)]))
    out.sort(reverse=True)
    return out[:5]


def load_isone_csv(path):
    rows = list(csv.DictReader(open(path)))
    zones = sorted({r["LocName"] for r in rows})
    out = {z: [] for z in zones}
    for r in rows:
        out[r["LocName"]].append(float(r["LMP"]))
    for z in zones:
        a = np.array(out[z], float)
        assert len(a) == 8760 and np.all(np.isfinite(a)), f"Bad ISO-NE {z}: {len(a)}"
        out[z] = a
    # Build EST-equivalent calendar month array matching physical 8,760 hours (America/New_York)
    dts = []
    t0 = datetime(2025, 1, 1, 0, 0, tzinfo=ET_ZONE).astimezone(timezone.utc)
    for h in range(8760):
        dts.append((t0 + timedelta(hours=h)).astimezone(ET_ZONE))
    mo = np.array([d.month - 1 for d in dts], int)
    return out, dts, mo


def load_era5_cop(path, tz_out, year=2025, sink_c=95.0):
    d = json.loads(Path(path).read_text())["hourly"]
    t0 = datetime(year, 1, 1, 0, 0, tzinfo=tz_out).astimezone(timezone.utc)
    t1 = datetime(year + 1, 1, 1, 0, 0, tzinfo=tz_out).astimezone(timezone.utc)
    n = int((t1 - t0).total_seconds() // 3600)
    i0 = d["time"].index(t0.strftime("%Y-%m-%dT%H:%M"))
    tc = np.array(d["temperature_2m"][i0:i0 + n], float)
    assert len(tc) == n and not np.isnan(tc).any()
    cop = 0.5 * (sink_c + 273.15) / ((sink_c + 273.15) - (tc - 5.0 + 273.15))
    return tc, cop


def fit_mefs(price, co2, fos, nl, avgci):
    dco2, dfos, dnl = np.diff(co2), np.diff(fos), np.diff(nl)
    pt = price[1:]
    g_nl = float(np.polyfit(dnl, dco2, 1)[0]) if np.std(dnl) > 1.0 else float(avgci.mean())
    g_fos = float(np.polyfit(dfos, dco2, 1)[0]) if np.std(dfos) > 1.0 else float(avgci.mean())
    mef_nl = np.empty(len(price))
    mef_fos = np.empty(len(price))
    for nm, lo, hi in (("<=0", -1e9, 0.0), ("0-30", 0.0, 30.0), ("30-70", 30.0, 70.0), (">70", 70.0, 1e9)):
        md = (pt <= hi) if nm == "<=0" else ((pt > lo) & (pt <= hi))
        ml = (price <= hi) if nm == "<=0" else ((price > lo) & (price <= hi))
        sn = float(np.polyfit(dnl[md], dco2[md], 1)[0]) if (md.sum() >= 25 and np.std(dnl[md]) > 1.0) else g_nl
        sf = float(np.polyfit(dfos[md], dco2[md], 1)[0]) if (md.sum() >= 25 and np.std(dfos[md]) > 1.0) else g_fos
        mef_nl[ml] = max(0.0, sn)
        mef_fos[ml] = max(0.0, sf)
    return dict(
        avgci=avgci,
        foss=mef_fos,
        curt_nl=mef_nl,
        curtP0_nl=np.where(price <= 0.0, 0.0, mef_nl),
        curtP0_fos=np.where(price <= 0.0, 0.0, mef_fos),
    )


def direct_bill(e, pr, mo, dem_rates=None, cp_rate_yr=0.0, cp_hours=None, cp_mode="mean"):
    tot = float(fsum(e * pr))
    if dem_rates is not None:
        dr = np.asarray(dem_rates, float)
        p_mo = np.array([float(e[mo == m].max()) for m in range(12)])
        tot += float(fsum(dr * p_mo))
    if cp_rate_yr > 0.0 and cp_hours is not None and len(cp_hours) > 0:
        if cp_mode == "mean":
            tot += float(cp_rate_yr * float(np.mean(e[cp_hours])))
        else:
            tot += float(cp_rate_yr * float(e[cp_hours].max()))
    return tot


def solve_lp(pr, cop, cap_e, tes_cap, mo, eta_rt=ETA_RT, retention=RETENTION,
             dem_rates=None, cp_rate_yr=0.0, cp_hours=None, cp_mode="mean",
             gas_price=None, gas_eff=0.90, forbid_neg_dis=True):
    T = len(pr)
    p = np.asarray(pr, float).copy()
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    has_cp = cp_rate_yr > 0.0 and cp_hours is not None and len(cp_hours) > 0
    if has_cp and cp_mode == "mean":
        # Linear exact representation of mean-CP billing (e.g., IESO 5CP, ERCOT 4CP!)
        p[cp_hours] += cp_rate_yr / len(cp_hours)
        cp_lin_only = True
    else:
        cp_lin_only = False
    has_gas = gas_price is not None

    if tes_cap <= 0.0:
        if has_gas:
            use_hp = (p / cop_arr) <= (gas_price / gas_eff)
            e = np.where(use_hp, np.minimum(cap_e, 1.0 / cop_arr), 0.0)
            g = np.maximum(0.0, (1.0 - cop_arr * e) / gas_eff)
        else:
            e = 1.0 / cop_arr
            assert np.all(e <= cap_e + 1e-9)
            g = np.zeros(T)
        b = direct_bill(e, pr, mo, dem_rates, cp_rate_yr, cp_hours, cp_mode) + float(fsum(g * (gas_price or 0.0)))
        return dict(e=e, g=g, bill=b, max_sim=0.0, rebill_err=0.0, gap=0.0)

    eta_c = eta_d = float(np.sqrt(eta_rt))
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))
    has_dem = dem_rates is not None and np.any(np.asarray(dem_rates) > 0.0)
    has_cp_var = has_cp and not cp_lin_only
    n_base = 5 * T
    n_dem = 12 if has_dem else 0
    n_cp = 1 if has_cp_var else 0
    nvar = n_base + n_dem + n_cp
    c_obj = np.zeros(nvar)
    c_obj[:T] = p
    c_obj[T:2 * T] = float(gas_price) if has_gas else 0.0
    tie = 1e-7
    c_obj[2 * T:3 * T] = tie
    if has_dem:
        c_obj[n_base:n_base + 12] = np.asarray(dem_rates, float)
    if has_cp_var:
        c_obj[n_base + n_dem] = float(cp_rate_yr)

    idx = np.arange(T)
    eq_rows = np.concatenate([idx, idx, idx, idx, T + idx, T + idx, T + idx, T + idx])
    eq_cols = np.concatenate([idx, T + idx, 2 * T + idx, 3 * T + idx,
                              4 * T + idx, 4 * T + ((idx - 1) % T), 2 * T + idx, 3 * T + idx])
    eq_vals = np.concatenate([cop_arr, np.full(T, gas_eff), np.full(T, -1.0), np.ones(T),
                              np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)])
    A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)), shape=(2 * T, nvar)).tocsr()
    b_eq = np.r_[np.ones(T), np.zeros(T)]

    ur, uc, uv, bu = [], [], [], []
    rc = 0
    if has_dem:
        ur += [rc + idx, rc + idx]
        uc += [idx, n_base + mo]
        uv += [np.ones(T), np.full(T, -1.0)]
        bu.append(np.zeros(T))
        rc += T
    if has_cp_var:
        ah = np.asarray(cp_hours, int)
        ur += [rc + np.arange(len(ah)), rc + np.arange(len(ah))]
        uc += [ah, np.full(len(ah), n_base + n_dem)]
        uv += [np.ones(len(ah)), np.full(len(ah), -1.0)]
        bu.append(np.zeros(len(ah)))
        rc += len(ah)
    A_ub = coo_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))),
                      shape=(rc, nvar)).tocsr() if rc > 0 else None
    b_ub = np.concatenate(bu) if rc > 0 else None

    dis_ub = np.ones(T, float)
    if forbid_neg_dis:
        blk = np.asarray(pr, float) <= 0.0
        if has_cp:
            blk[cp_hours] = False
        dis_ub[blk] = 0.0
    g_ub = np.full(T, 1.0 / gas_eff) if has_gas else np.zeros(T)
    lb = np.zeros(nvar)
    ub = np.r_[np.full(T, cap_e), g_ub, np.full(T, chg_cap), dis_ub, np.full(T, tes_cap),
               np.full(n_dem + n_cp, cap_e)]
    res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub],
                  method="highs", options={"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10})
    if not res.success:
        res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=np.c_[lb, ub], method="highs-ds")
    assert res.success, res.message
    z = None if A_ub is None else res.ineqlin.marginals
    cert = certify(c_obj, A_eq, b_eq, lb, ub, res.x, res.eqlin.marginals, A_ub, b_ub, z)
    check(cert, abs(cert["primal"]))
    x = res.x
    e, g, c, d, s = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T], x[4 * T:5 * T]
    max_sim = float(np.max(np.minimum(c, d)))
    assert max_sim < 1e-6
    assert float(np.max(np.abs(cop_arr * e + gas_eff * g + d - c - 1.0))) < 1e-6
    assert float(np.max(np.abs(s - retention * np.roll(s, 1) - eta_c * c + d / eta_d))) < 1e-6
    bill = direct_bill(e, pr, mo, dem_rates, cp_rate_yr, cp_hours, cp_mode) + float(fsum(g * (gas_price or 0.0)))
    err = abs(bill - (cert["primal"] - float(tie * np.sum(c))))
    assert err < 1.0, f"Rebill err {err:.4f}"
    return dict(e=e, g=g, c=c, d=d, s=s, bill=bill, max_sim=max_sim, rebill_err=err, gap=cert["gap"])


def solve_milp_check(pr, cop=2.5, cap_e=0.8, tes_cap=8.0, eta_rt=ETA_RT, retention=RETENTION):
    T = len(pr)
    eta_c = eta_d = float(np.sqrt(eta_rt))
    chg_cap = cap_e * cop - 1.0
    slots = np.flatnonzero(pr <= 0.0)
    k = len(slots)
    nvar = 4 * T + k
    c_obj = np.zeros(nvar)
    c_obj[:T] = pr
    c_obj[T:2 * T] = 1e-7
    idx, kj = np.arange(T), np.arange(k)
    rows = np.concatenate([idx, idx, idx, T + idx, T + idx, T + idx, T + idx,
                           2 * T + kj, 2 * T + kj, 2 * T + k + kj, 2 * T + k + kj])
    cols = np.concatenate([idx, T + idx, 2 * T + idx, 3 * T + idx, 3 * T + ((idx - 1) % T), T + idx, 2 * T + idx,
                           T + slots, 4 * T + kj, 2 * T + slots, 4 * T + kj])
    vals = np.concatenate([np.full(T, cop), np.full(T, -1.0), np.ones(T),
                           np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d),
                           np.ones(k), np.full(k, -chg_cap), np.ones(k), np.ones(k)])
    A = coo_matrix((vals, (rows, cols)), shape=(2 * T + 2 * k, nvar)).tocsc()
    lb_c = np.concatenate([np.ones(T), np.zeros(T), np.full(2 * k, -np.inf)])
    ub_c = np.concatenate([np.ones(T), np.zeros(T), np.zeros(k), np.ones(k)])
    ub_v = np.r_[np.full(T, cap_e), np.full(T, chg_cap), np.ones(T), np.full(T, tes_cap), np.ones(k)]
    integ = np.zeros(nvar)
    integ[4 * T:] = 1
    res = milp(c=c_obj, integrality=integ, bounds=Bounds(np.zeros(nvar), ub_v),
               constraints=LinearConstraint(A, lb_c, ub_c), options={"mip_rel_gap": 1e-6})
    assert res.success, res.message
    e, c, d = res.x[:T], res.x[T:2 * T], res.x[2 * T:3 * T]
    assert float(np.max(np.minimum(c, d))) < 1e-6
    return dict(bill=float(fsum(e * pr)), n_bins=k, neg_dis=float(d[slots].sum()))


def score(s1, s0, mefs, gas_ef=0.0):
    out = {}
    for k, r in mefs.items():
        r0 = float(fsum(s0["e"] * r + s0["g"] * 0.90 * gas_ef))
        r1 = float(fsum(s1["e"] * r + s1["g"] * 0.90 * gas_ef))
        out[k] = 100.0 * (r1 - r0) / r0 if r0 > 0 else 0.0
    return out


def pb_range(sv, dkw_th, tiers, tes_kwh_cost, tes_kwh=8000.0):
    if sv <= 1.0:
        return float("inf"), float("inf")
    return ((dkw_th * tiers[0] + tes_kwh * tes_kwh_cost) / sv,
            (dkw_th * tiers[1] + tes_kwh * tes_kwh_cost) / sv)


def make_top200_adder(nl, e_ref, rev_amt):
    top = np.argsort(nl)[-200:]
    den = float(fsum(e_ref[top]))
    add = np.zeros(len(nl))
    add[top] = rev_amt / den
    return add, rev_amt / den, top


def main():
    print("=== 1. DATA PROVENANCE & SHA-256 VERIFICATION ===")
    for fn in ("ieso/PUB_Demand_2024.csv", "ieso/PUB_Demand_2025.csv",
               "ieso/PUB_GenOutputbyFuelHourly_2024.xml", "ieso/PUB_GenOutputbyFuelHourly_2025.xml",
               "ieso/PUB_PriceHOEPPredispOR_2024.csv", "ieso/PUB_PriceHOEPPredispOR_2025.csv",
               "ieso/PUB_ICIPeakTracker_2025.xml", "ieso/PUB_GlobalAdjustment_202512.xml",
               "isone/isone_da_2025.csv", "isone/isone_rt_2025.csv",
               "era5/era5_toronto_2024.json", "era5/era5_boston_2024_2025.json"):
        p = DATA / fn
        print(f"  {fn:42s}: {p.stat().st_size:10,d} B sha256={sha12(p)}")

    # Verify EIA-930 SHA-256 against observed_inputs.csv
    for fn, exp in (("EIA930_BALANCE_2025_Jan_Jun.csv", "fac4bb991dfa"),
                    ("EIA930_BALANCE_2025_Jul_Dec.csv", "1146158b9724")):
        got = sha12(EIA_DIR / fn)
        assert got == exp, f"{fn}: {got} != {exp}"
        print(f"  VERIFIED {fn}: sha256={got} (matches observed_inputs.csv)")

    # --- Load Ontario IESO ---
    on24 = load_ieso_year(2024)
    on25 = load_ieso_year(2025)
    # 2024 distinct-day top 5 Ontario peaks (official ICI 1-peak-hour-per-day rule)
    by_day24 = {}
    for i, (dd, hh) in enumerate(on24["keys"]):
        v = on24["on_dem"][i]
        if dd not in by_day24 or v > by_day24[dd][0]:
            by_day24[dd] = (v, i, dd, hh)
    cp5_24 = sorted(by_day24.values(), reverse=True)[:5]
    cp5_24_hrs = np.array([x[1] for x in cp5_24], int)
    sum_cp5_24 = sum(x[0] for x in cp5_24)
    rate_5cp_24 = ON_GA_POOL_2024 / sum_cp5_24 * 5.0  # CAD/MW-yr

    cp5_25 = load_ici_final_5cp(DATA / "ieso/PUB_ICIPeakTracker_2025.xml", on25["kidx"])
    sum_cp5_25 = sum(x[0] for x in cp5_25)
    rate_5cp_25 = ON_GA_POOL_2025 / sum_cp5_25 * 5.0  # CAD/MW-yr
    cp5_25_hrs = np.array([x[3] for x in cp5_25], int)

    print(f"\n=== 2. ONTARIO IESO 2024 (8,784 h) & 2025 MRP-EVE / FINAL 5CP (CAD ex-HST) ===")
    print(f"  2024 Gen (TWh): total={on24['tot_gen'].sum()/1e6:.2f} | Nuc={on24['gen']['NUCLEAR'].sum()/1e6:.2f} "
          f"Hyd={on24['gen']['HYDRO'].sum()/1e6:.2f} Gas={on24['gen']['GAS'].sum()/1e6:.2f} "
          f"Wnd={on24['gen']['WIND'].sum()/1e6:.2f} Sol={on24['gen']['SOLAR'].sum()/1e6:.2f} | "
          f"AvgCI={on24['co2'].sum()/on24['tot_gen'].sum():.1f} kg/MWh")
    print(f"  2025 Gen (TWh): total={on25['tot_gen'].sum()/1e6:.2f} | Nuc={on25['gen']['NUCLEAR'].sum()/1e6:.2f} "
          f"Hyd={on25['gen']['HYDRO'].sum()/1e6:.2f} Gas={on25['gen']['GAS'].sum()/1e6:.2f} "
          f"Wnd={on25['gen']['WIND'].sum()/1e6:.2f} Sol={on25['gen']['SOLAR'].sum()/1e6:.2f} | "
          f"AvgCI={on25['co2'].sum()/on25['tot_gen'].sum():.1f} kg/MWh | dem_miss={on25['n_dem_miss']} (2025-05-01 HE1)")
    print(f"  2024 HOEP (8,784 h): mean=CAD {on24['hoep'].mean():.2f}, min={on24['hoep'].min():.2f}, max={on24['hoep'].max():.2f}, <=0={(on24['hoep']<=0).sum()} ({100*(on24['hoep']<=0).mean():.2f}%)")
    h25_v = on25["hoep"][~np.isnan(on25["hoep"])]
    print(f"  2025 Jan-Apr HOEP ({len(h25_v)} h, pre-MRP): mean=CAD {h25_v.mean():.2f} (+{100*(h25_v.mean()/on24['hoep'].mean()-1):.1f}% vs FY/CY24), <=0={(h25_v<=0).sum()} ({100*(h25_v<=0).mean():.2f}%)")
    print(f"  2024 5CP (sum={sum_cp5_24:,.0f} MW, pool CAD 8.007B): CAD {rate_5cp_24:,.0f}/MW-yr (CAD {rate_5cp_24/5:,.0f}/MW per CP hr)")
    for x in cp5_24:
        print(f"    2024 {x[2]} HE{x[3]}: {x[0]:,.0f} MW")
    print(f"  2025 Final 5CP (ICIPeakTracker XML, sum={sum_cp5_25:,.2f} MW, pool CAD 5.27B): CAD {rate_5cp_25:,.0f}/MW-yr (CAD {rate_5cp_25/5:,.0f}/MW per CP hr)")
    for x in cp5_25:
        print(f"    2025 {x[1]} HE{x[2]}: {x[0]:,.2f} MW")
    print(f"  Enbridge Rate 110 (HHV 38.8 MJ/m3, EF={ON_GAS_EF_MWH_TH:.2f} kg/MWh_th): "
          f"Post-Apr-1 (0 c/m3)=CAD {ON_GAS_POST_APR:.2f}/MWh_th (CAD {ON_GAS_POST_APR*8784:,.0f}/2024 yr) | "
          f"Pre-Apr-1 / EPS $80=CAD {ON_GAS_PRE_APR:.2f}/MWh_th | EPS $95=CAD {ON_GAS_EPS95:.2f}/MWh_th")

    # Exact 2024 ERA5 Toronto (EST = 05:00 UTC, 8,784 hrs) & 2025 Boston (America/New_York, 8,760 hrs)
    tc_tor, cop_tor = load_era5_cop(DATA / "era5/era5_toronto_2024.json", EST, year=2024)
    tc_bos, cop_bos = load_era5_cop(DATA / "era5/era5_boston_2024_2025.json", ET_ZONE, year=2025)
    print(f"  ERA5 Toronto (2024 exact): T={tc_tor.mean():.1f}C ({tc_tor.min():.1f}..{tc_tor.max():.1f}) COP90={cop_tor.mean():.3f} (min {cop_tor.min():.3f})")
    print(f"  ERA5 Boston  (2025): T={tc_bos.mean():.1f}C ({tc_bos.min():.1f}..{tc_bos.max():.1f}) COP90={cop_bos.mean():.3f} (min {cop_bos.min():.3f})")

    # --- ONTARIO DISPATCH MATRIX (CY2024, 8,784 h, CAD ex-HST) ---
    on_mef = fit_mefs(on24["hoep"], on24["co2"], on24["gen"]["GAS"], on24["nl"], on24["avg_ci"])
    print(f"\n  ON 2024 MEF check: AvgCI={on24['avg_ci'].mean():.1f} (COP_be={on24['avg_ci'].mean()/ON_GAS_EF_MWH_TH:.2f}) | "
          f"dNL={on_mef['curt_nl'].mean():.1f} (COP_be={on_mef['curt_nl'].mean()/ON_GAS_EF_MWH_TH:.2f}) | "
          f"dFoss={on_mef['foss'].mean():.1f} (COP_be={on_mef['foss'].mean()/ON_GAS_EF_MWH_TH:.2f})")
    th_ncp = np.full(12, TH_DIST_MW_MO + TH_RTSR_CONN_MW_MO)
    print("\n=== 3. ONTARIO IESO 2024 ALL-ELECTRIC DISPATCH (CAD ex-HST, 0.8 MW / 8 MWh, 95% RTE) ===")
    for cl, cv in (("Const 2.5", 2.5), ("Toronto 90C", cop_tor)):
        ca = np.broadcast_to(np.asarray(cv, float), (8784,))
        dkw = max(0.0, (0.8 - 1.0 / float(ca.min())) * 2.5 * 1000.0)
        e0r = 1.0 / ca
        rev_5cp_th = float(fsum(th_ncp * np.array([e0r[on24["mo"] == m].max() for m in range(12)]))) + rate_5cp_24 * float(np.mean(e0r[cp5_24_hrs]))
        add_200, r_200, top200_on = make_top200_adder(on24["nl"], e0r, rev_5cp_th)
        print(f"\n  [ON 2024 | {cl} | top200=CAD {r_200:,.0f}/MWh | incr_kW={dkw:.0f}]")
        suite = [
            ("hoep_only", on24["hoep"], None, 0.0, None),
            ("class_b_th", on24["hoep"] + ON_CLASS_B_2024 + TH_RTSR_NET_MWH, th_ncp, 0.0, None),
            ("class_a_5cp_24_th", on24["hoep"] + TH_RTSR_NET_MWH, th_ncp, rate_5cp_24, cp5_24_hrs),
            ("class_a_5cp_24_only", on24["hoep"], None, rate_5cp_24, cp5_24_hrs),
            ("class_a_5cp_25pool", on24["hoep"], None, rate_5cp_25, cp5_24_hrs),
            ("class_a_5cp_405k", on24["hoep"], None, ON_CLASS_A_EDGECOM, cp5_24_hrs),
            ("top200_nl_ga_th", on24["hoep"] + TH_RTSR_NET_MWH + add_200, None, 0.0, None),
        ]
        for tn, pr, dm, cpr, cph in suite:
            s0 = solve_lp(pr, ca, 0.8, 0.0, on24["mo"], dem_rates=dm, cp_rate_yr=cpr, cp_hours=cph)
            s1 = solve_lp(pr, ca, 0.8, 8.0, on24["mo"], dem_rates=dm, cp_rate_yr=cpr, cp_hours=cph)
            sc = score(s1, s0, on_mef)
            sv = s0["bill"] - s1["bill"]
            lo, hi = pb_range(sv, dkw, HP_CAD_KW, TES_CAD_KWH)
            print(f"    {tn:20s}: b0=CAD {s0['bill']:9,.0f} b1={s1['bill']:9,.0f} sav={sv:9,.0f} ({100*sv/s0['bill']:4.1f}%) "
                  f"pk={s1['e'].max():.2f} | Avg={sc['avgci']:+5.2f}% Foss={sc['foss']:+5.2f}% NL={sc['curt_nl']:+5.2f}% CP0={sc['curtP0_nl']:+5.2f}% | PB={lo:4.1f}-{hi:4.1f}y err={s1['rebill_err']:.3f}")

    # Causal 2024 -> 2025 5CP alert test against official Final 2025 ICIPeakTracker peaks!
    print("\n--- 3b. ZERO-LOOKAHEAD 2024->2025 ONTARIO 5CP ALERT TEST (Final ICIPeakTracker 2025!) ---")
    e0_on = np.full(8760, 0.4)
    # 1-hr miss cliff on 2024 pool (CAD 68,885/MW/CP * 0.80 = CAD 55,108!), 2025 pool (CAD 34,283!), 405k (CAD 64,800!)
    print(f"  1 single missed 5CP hr (0.80 MW vs 0.00 MW): "
          f"2024 pool=-CAD {0.8*rate_5cp_24/5:,.0f} | 2025 pool=-CAD {0.8*rate_5cp_25/5:,.0f} | $405k=-CAD {0.8*ON_CLASS_A_EDGECOM/5:,.0f}")
    print(f"  1 single missed top200_nl hr (0.80 MW, 2024 rev=CAD {rev_5cp_th:,.0f}): "
          f"-CAD {0.8*r_200:,.0f} ({rate_5cp_24/5/r_200:.1f}x smaller per missed hr!)")
    for k_al in (5, 15, 30, 60, 100):
        # Ex-ante threshold from 2024 Jun-Aug Ontario demand (100% causal!)
        m24_ja = (on24["mo"] >= 5) & (on24["mo"] <= 7)
        d24_ja = on24["on_dem"][m24_ja]
        tq = float(np.quantile(d24_ja, 1.0 - k_al / len(d24_ja)))
        al_25 = [i for i in range(8760) if 5 <= on25["mo"][i] <= 7 and on25["on_dem"][i] >= tq]
        hits = int(sum(1 for h in cp5_25_hrs if h in set(al_25)))
        print(f"  Ex-ante 2024 top-{k_al:3d}h (Jun-Aug, tau={tq:,.0f} MW): n_alert_2025={len(al_25):3d}h | hits={hits}/5 ({100*hits/5:.0f}% 5CP saved!)")

    # Hybrid 90 C Ontario gas boiler (all 3 real 2025 carbon regimes!)
    print("\n=== 4. ONTARIO 2024 HYBRID 90C vs ENBRIDGE RATE 110 (218.36 kg/MWh_th, CAD ex-HST) ===")
    rev_h = float(fsum(th_ncp * np.array([(1.0 / cop_tor)[on24["mo"] == m].max() for m in range(12)]))) + rate_5cp_24 * float(np.mean((1.0 / cop_tor)[cp5_24_hrs]))
    add_200_h, _, _ = make_top200_adder(on24["nl"], 1.0 / cop_tor, rev_h)
    full_kw_on = 0.8 * float(cop_tor.mean()) * 1000.0
    for glbl, g_th in (("Post-Apr1 (0 c/m3)", ON_GAS_POST_APR),
                       ("Pre-Apr1 / EPS $80", ON_GAS_PRE_APR),
                       ("2026 EPS $95/t", ON_GAS_EPS95)):
        s_g = solve_lp(on24["hoep"], cop_tor, 0.0, 0.0, on24["mo"], gas_price=g_th * 0.90)
        for tn, pr, dm, cpr, cph in (
            ("class_b_th", on24["hoep"] + ON_CLASS_B_2024 + TH_RTSR_NET_MWH, th_ncp, 0.0, None),
            ("class_a_5cp_24", on24["hoep"] + TH_RTSR_NET_MWH, th_ncp, rate_5cp_24, cp5_24_hrs),
            ("top200_nl_ga", on24["hoep"] + TH_RTSR_NET_MWH + add_200_h, None, 0.0, None),
        ):
            s1 = solve_lp(pr, cop_tor, 0.8, 8.0, on24["mo"], dem_rates=dm, cp_rate_yr=cpr, cp_hours=cph, gas_price=g_th * 0.90)
            sc = score(s1, s_g, on_mef, gas_ef=ON_GAS_EF_MWH_TH)
            sv = s_g["bill"] - s1["bill"]
            gsh = 100.0 * (s1["g"].sum() * 0.90) / 8784.0
            lo, hi = pb_range(sv, full_kw_on, HP_CAD_KW, TES_CAD_KWH)
            print(f"  {glbl:20s} {tn:15s}: sav=CAD {sv:9,.0f} ({100*sv/s_g['bill']:+5.1f}%) gas={gsh:5.1f}% | "
                  f"Avg={sc['avgci']:+6.1f}% Foss={sc['foss']:+6.1f}% NL={sc['curt_nl']:+6.1f}% CP0={sc['curtP0_nl']:+6.1f}% | PB={lo:4.1f}-{hi:4.1f}y")

    # --- Load & run NEW ENGLAND ISO-NE 2025 (USD, exact 8,760 physical EST/EDT hrs) ---
    ne_da, ne_dts, ne_mo = load_isone_csv(DATA / "isone/isone_da_2025.csv")
    ne_rt, _, _ = load_isone_csv(DATA / "isone/isone_rt_2025.csv")
    eia_ne = usn.load_eia_ba(EIA_DIR, "ISNE")
    ne_coal = np.nan_to_num(eia_ne["coal"], nan=0.0)
    ne_oil = np.nan_to_num(eia_ne["oil"], nan=0.0)
    ne_fos = eia_ne["gas"] + ne_oil + ne_coal
    ne_gen = ne_fos + eia_ne["nuc"] + eia_ne["hyd"] + eia_ne["wind"] + eia_ne["sol"]
    ne_co2 = eia_ne["gas"] * EF_GAS + ne_oil * EF_OIL + ne_coal * EF_COAL
    ne_avgci = ne_co2 / np.maximum(ne_gen, 1.0)
    ne_nl = eia_ne["dem"] - eia_ne["wind"] - eia_ne["sol"] - eia_ne["nuc"]
    # Align EIA-930 EST 2025 arrays to ISO-NE physical America/New_York UTC instants
    utc_est = np.array([(datetime(2025, 1, 1, 0, 0, tzinfo=EST) + timedelta(hours=h)).timestamp() for h in range(8760)])
    utc_ne = np.array([d.astimezone(timezone.utc).timestamp() for d in ne_dts])
    ne_co2_a = np.interp(utc_ne, utc_est, ne_co2)
    ne_fos_a = np.interp(utc_ne, utc_est, ne_fos)
    ne_nl_a = np.interp(utc_ne, utc_est, ne_nl)
    ne_avg_a = np.interp(utc_ne, utc_est, ne_avgci)
    ne_dem_a = np.interp(utc_ne, utc_est, eia_ne["dem"])

    print(f"\n=== 5. NEW ENGLAND ISO-NE 2025 (USD, EIA-930 ISNE AvgCI={ne_co2.sum()/ne_gen.sum():.1f} kg/MWh, coal/oil NaN zeroed) ===")
    ne_mefs = {}
    for z in (".Z.NEMASSBOST", ".H.INTERNAL_HUB", ".Z.MAINE", ".Z.CONNECTICUT", ".Z.NEWHAMPSHIRE"):
        ne_mefs[z] = fit_mefs(ne_rt[z], ne_co2_a, ne_fos_a, ne_nl_a, ne_avg_a)
        s0 = solve_lp(ne_rt[z], 2.5, 0.8, 0.0, ne_mo)
        s1 = solve_lp(ne_rt[z], 2.5, 0.8, 8.0, ne_mo)
        sda = solve_lp(ne_da[z], 2.5, 0.8, 8.0, ne_mo)
        sv_rt = s0["bill"] - s1["bill"]
        sv_dart = s0["bill"] - float(fsum(sda["e"] * ne_rt[z]))
        sc = score(s1, s0, ne_mefs[z])
        print(f"  {z:16s}: RT=${ne_rt[z].mean():5.2f} (<=0:{(ne_rt[z]<=0).sum():3d}, min=${ne_rt[z].min():6.2f}) DA=${ne_da[z].mean():5.2f} | "
              f"rt_only=${sv_rt:7,.0f} (DA@RT {100*sv_dart/sv_rt:4.1f}%) | Avg={sc['avgci']:+5.2f}% Foss={sc['foss']:+5.2f}% NL={sc['curt_nl']:+5.2f}% CP0={sc['curtP0_nl']:+5.2f}%")

    # Eversource Greater Boston G-3 & FCA 16 vs top200_nl on .Z.NEMASSBOST & .Z.MAINE
    ev_g3 = np.full(12, EV_G3_TOT_MW_MO)
    # Top-40 summer peak hours (Jul-Aug top-5 days x 14-17 EST) for FCA 16 1CP alert
    cp_ne = []
    for m in (7, 8):
        by_d = {}
        for i, d in enumerate(ne_dts):
            if d.month == m:
                by_d[d.date()] = max(by_d.get(d.date(), -1.0), float(ne_dem_a[i]))
        pick = {dd for dd, _ in sorted(by_d.items(), key=lambda x: -x[1])[:5]}
        cp_ne.extend([i for i, d in enumerate(ne_dts) if d.date() in pick and 14 <= d.hour <= 17])
    cp_ne = np.array(sorted(cp_ne), int)

    print("\n=== 6. ISO-NE 2025 EVERSOURCE G-3 ($27.51/kW-mo) & FCA 16 SENE ($2.639/kW-mo) vs top200_nl (USD) ===")
    for z, cl, cv in ((".Z.NEMASSBOST", "Const 2.5", 2.5), (".Z.NEMASSBOST", "Boston 90C", cop_bos), (".Z.MAINE", "Const 2.5", 2.5)):
        ca = np.broadcast_to(np.asarray(cv, float), (8760,))
        dkw = max(0.0, (0.8 - 1.0 / float(ca.min())) * 2.5 * 1000.0)
        e0r = 1.0 / ca
        rev_g3 = float(fsum(ev_g3 * np.array([e0r[ne_mo == m].max() for m in range(12)]))) + ISONE_FCA16_SENE * float(e0r[cp_ne].max())
        add_ne, r_ne, _ = make_top200_adder(ne_nl_a, e0r, rev_g3)
        print(f"\n  [{z} | {cl} | top200=${r_ne:,.0f}/MWh | incr_kW={dkw:.0f}]")
        for tn, pr, dm, cpr, cph in (
            ("rt_only", ne_rt[z], None, 0.0, None),
            ("eversource_g3+fca", ne_rt[z], ev_g3, ISONE_FCA16_SENE, cp_ne),
            ("isone_fca16_40h", ne_rt[z], None, ISONE_FCA16_SENE, cp_ne),
            ("g3_fca_top200_nl", ne_rt[z] + add_ne, None, 0.0, None),
        ):
            s0 = solve_lp(pr, ca, 0.8, 0.0, ne_mo, dem_rates=dm, cp_rate_yr=cpr, cp_hours=cph, cp_mode="max")
            s1 = solve_lp(pr, ca, 0.8, 8.0, ne_mo, dem_rates=dm, cp_rate_yr=cpr, cp_hours=cph, cp_mode="max")
            sc = score(s1, s0, ne_mefs[z])
            sv = s0["bill"] - s1["bill"]
            lo, hi = pb_range(sv, dkw, HP_USD_KW, TES_USD_KWH)
            print(f"    {tn:18s}: b0=${s0['bill']:9,.0f} b1=${s1['bill']:9,.0f} sav=${sv:9,.0f} ({100*sv/s0['bill']:4.1f}%) "
                  f"pk={s1['e'].max():.2f} | Avg={sc['avgci']:+5.2f}% Foss={sc['foss']:+5.2f}% NL={sc['curt_nl']:+5.2f}% CP0={sc['curtP0_nl']:+5.2f}% | PB={lo:4.1f}-{hi:4.1f}y err=${s1['rebill_err']:.3f}")

    # Hybrid 90 C Boston vs EIA 2025 MA industrial gas ($14.88/Mcf annual & Dec $18.44/Mcf!)
    print("\n=== 7. ISO-NE BOSTON 2025 HYBRID 90C vs EIA MA GAS ($14.88/Mcf = $60.45/MWh_th, 223.52 kg/MWh_th) ===")
    ma_g_th = (MA_GAS_MCF_2025 / (MA_GAS_MMBTU_MCF / 3.4121416)) / 0.81
    ma_g_dec = (MA_GAS_MCF_DEC / (MA_GAS_MMBTU_MCF / 3.4121416)) / 0.81
    print(f"  MA gas: 2025 avg=${ma_g_th:.2f}/MWh_th (${ma_g_th*8760:,.0f}/yr) | Dec peak=${ma_g_dec:.2f}/MWh_th | "
          f"COP_be AvgCI={ne_co2.sum()/ne_gen.sum()/US_GAS_EF_MWH_TH:.2f} | Foss={ne_mefs['.Z.NEMASSBOST']['foss'].mean()/US_GAS_EF_MWH_TH:.2f} | NL={ne_mefs['.Z.NEMASSBOST']['curt_nl'].mean()/US_GAS_EF_MWH_TH:.2f}")
    s_g_ne = solve_lp(ne_rt[".Z.NEMASSBOST"], cop_bos, 0.0, 0.0, ne_mo, gas_price=ma_g_th * 0.90)
    rev_ne_h = float(fsum(ev_g3 * np.array([(1.0 / cop_bos)[ne_mo == m].max() for m in range(12)]))) + ISONE_FCA16_SENE * float((1.0 / cop_bos)[cp_ne].max())
    add_ne_h, _, _ = make_top200_adder(ne_nl_a, 1.0 / cop_bos, rev_ne_h)
    full_kw_ne = 0.8 * float(cop_bos.mean()) * 1000.0
    for tn, pr, dm, cpr, cph in (
        ("eversource_g3+fca", ne_rt[".Z.NEMASSBOST"], ev_g3, ISONE_FCA16_SENE, cp_ne),
        ("isone_fca16_40h", ne_rt[".Z.NEMASSBOST"], None, ISONE_FCA16_SENE, cp_ne),
        ("g3_fca_top200_nl", ne_rt[".Z.NEMASSBOST"] + add_ne_h, None, 0.0, None),
    ):
        s1 = solve_lp(pr, cop_bos, 0.8, 8.0, ne_mo, dem_rates=dm, cp_rate_yr=cpr, cp_hours=cph, cp_mode="max", gas_price=ma_g_th * 0.90)
        sc = score(s1, s_g_ne, ne_mefs[".Z.NEMASSBOST"], gas_ef=US_GAS_EF_MWH_TH)
        sv = s_g_ne["bill"] - s1["bill"]
        gsh = 100.0 * (s1["g"].sum() * 0.90) / 8760.0
        lo, hi = pb_range(sv, full_kw_ne, HP_USD_KW, TES_USD_KWH)
        print(f"  {tn:18s}: sav=${sv:9,.0f} ({100*sv/s_g_ne['bill']:+5.1f}%) gas={gsh:5.1f}% | "
              f"Avg={sc['avgci']:+6.1f}% Foss={sc['foss']:+6.1f}% NL={sc['curt_nl']:+6.1f}% CP0={sc['curtP0_nl']:+6.1f}% | PB={lo:4.1f}-{hi:4.1f}y")

    # --- MILP exclusivity spot-checks ---
    print("\n=== 8. HiGHS MILP EXCLUSIVITY SPOT-CHECKS (guard LP vs exact MILP) ===")
    for lbl, pr, mo in (("ON 2024 HOEP", on24["hoep"], on24["mo"]),
                        ("ISONE MAINE RT", ne_rt[".Z.MAINE"], ne_mo),
                        ("ISONE BOSTON RT", ne_rt[".Z.NEMASSBOST"], ne_mo)):
        lp = solve_lp(pr, 2.5, 0.8, 8.0, mo, forbid_neg_dis=True)
        mp = solve_milp_check(pr)
        print(f"  {lbl:16s}: guardLP={lp['bill']:10,.2f} vs MILP={mp['bill']:10,.2f} (diff={lp['bill']-mp['bill']:+.2f}, bins={mp['n_bins']}, neg_dis={mp['neg_dis']:.1f} MWh_th)")

    print("\nALL CA_ISONE SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
