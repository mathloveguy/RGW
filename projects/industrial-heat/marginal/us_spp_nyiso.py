"""U.S. non-PJM industrial heat-pump & thermal-storage audit: NYISO & MISO (+ SWPP EIA-930 context).

Extends P5's U.S. empirical coverage beyond CAISO and ERCOT with two sanctioned,
zero-auth, zero-PJM public RTO archetypes (plus EIA-930 2025 SWPP wind-share context;
SPP portal.spp.org timed out 3/3 on automated fetches with zero bypass attempted):

  1. NYISO (mis.nyiso.com/public/csv/, 8,760/8,760 EST hrs, zero DST drift):
     - Upstate hydro/nuclear/wind surplus zones (NORTH, WEST, GENESE, CENTRL) vs
       congested gas-fired downstate (N.Y.C. Zone J, LONGIL)
     - 2025 Real-Time 5-min time-weighted LBMPs (realtime_zone_csv.zip), 2025 & 2024
       Day-Ahead LBMPs (damlbmp_zone_csv.zip), 2025 rtfuelmix, 2025 pal zonal loads
     - Measured 2025 EPA CAMPD NY CEMS (emissions-hourly-2025-ny.csv, verified SHA-256)
     - Published ConEd SC-9 Rate I (Low Tension $44.05/$34.50, High Tension $30.41/$21.17
       $/kW-mo, $0.0154/kWh delivery) & NYISO Q1-2025 ICAP 1CP ($8.12/kW-mo NYC lower bound;
       2025/26 Capability Year Zone J avg ~$132/kW-yr ≈ $11/kW-mo)
       vs indicative National Grid NY SC-3A ($14.00/$3.20/kW-mo) vs top200_nl
     - EIA 2025 NY industrial gas: $11.96/Mcf ($48.60/MWh_th at eta_HHV=0.81 = 0.90 LHV)

  2. MISO (docs.misoenergy.org/marketreports/, 8,760 EST hrs; replacing timed-out SPP portal):
     - Wind-belt nodes/zones (MDU.BEPC 10.21% <= $0, MEC.ALTW 6.86%, OTP.BEPC1 6.05%,
       ALTW.ALTW 3.11%, MINN.HUB 1.20%) vs central/south load hubs (ILLINOIS.HUB 1.27%,
       ARKANSAS.HUB 0.54%, LOUISIANA.HUB 0.05%, INDIANA.HUB 0.00%)
     - 2025 RT final LMPs (rt_lmp_final.csv) & DA ex-post LMPs (da_expost_lmp.csv)
     - Measured 2025 EPA CAMPD CEMS: MN+IA wind-belt (CST->EST +1h!) vs IN central (EST)
       (note: MN+IA also used as proxy for AR/LA hubs; IN as proxy for ILLINOIS.HUB)
     - EIA-930 2025 MISO hourly generation mix (dem 663.83, wind 98.95, coal 192.10, gas 233.22 TWh)
     - Published 2025 Xcel Energy MN Rate A14 ($16.49/$11.90/kW-mo, 50% 11-mo ratchet!),
       Ameren Illinois Rider TS DS-3/DS-6 ($0.30452/$0.30070/kW-day: NCP vs interval 12CP
       monthly system-peak hour; plus DS-1 Residential 2.272/2.264 c/kWh volumetric
       counterfactual only), MISO 2025/26 PRA ($666.50/MW-day summer CP),
       and revenue-neutral top200_nl
     - EIA 2025 industrial gas: MN $6.63/Mcf ($26.93/MWh_th), IN $5.66 ($22.99), IL $7.00 ($28.44)

  3. SWPP (EIA-930 2025 context only; no fabricated hourly LMPs):
     - Verified wind penetration (110.45 / 299.48 TWh = 36.9%!), OK $3.89/Mcf & KS $6.78/Mcf gas context.

Strict audit checks enforced on every solve:
  - Exact EST alignment (NYISO explicit EST/EDT offset; MN/IA CEMS +1h CST->EST;
    EIA-930 UTC end-of-hour - 1h -> EST; Open-Meteo ERA5 UTC -> EST).
  - Exact SHA-256 verification against observed_inputs.csv for EIA-930 & EPA CAMPD.
  - Heat balance (< 1e-6), cyclic TES closure (< 1e-6), zero simultaneous cycling
    (max(min(c, d)) < 1e-6), weak-duality optimality certificate (gap < 1e-6),
    direct tariff re-billing (< $1.00/yr), and HiGHS MILP check on MDU.BEPC, MEC.ALTW, NORTH.
  - Zero fabricated curtailment telemetry: parametric wind-surplus fleet bounds
    (250 / 1,000 / 2,000 MW median MISO; 100 / 500 MW NYISO) are explicitly labeled.

Run from the repository root:
    python3 projects/industrial-heat/marginal/us_spp_nyiso.py --data /tmp/rgw_heat/us_spp_nyiso
"""
import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cems_mef import level_table, read_campd  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from storage import certify, check  # noqa: E402

EST = timezone(timedelta(hours=-5))
EDT = timezone(timedelta(hours=-4))
START_EST = datetime(2025, 1, 1, 0, 0, tzinfo=EST)
START_UTC = START_EST.astimezone(timezone.utc)

# Financial & P5 engineering CAPEX parameters (USD, matching caiso_economics.py / ercot_dispatch.py)
CRF_7_15 = 0.07 * (1.07 ** 15) / (1.07 ** 15 - 1.0)
HP_CAPS_USD = (("low", 350.0), ("mid", 550.0), ("high", 1120.0))  # $/kW_th
TES_USD_KWH = 50.0                                                # $/kWh_th

# EIA-930 net-generation fuel EFs (kg-CO2/MWh net; used for EIA residual-load OLS decomposition alongside measured CEMS!)
EF_COAL_NET = 950.0
EF_GAS_NET = 400.0
EF_OIL_NET = 750.0

# Natural gas boiler baseline (EPA 53.06 kg CO2/MMBtu_HHV; EIA 1.037 MMBtu/Mcf; eta_LHV=0.90 -> eta_HHV=0.81)
MMBTU_PER_MCF = 1.037
MWH_HHV_PER_MCF = MMBTU_PER_MCF / 3.4121416                       # 0.303915 MWh_HHV/Mcf
ETA_LHV = 0.90
ETA_HHV = 0.81
GAS_EF_MWH_TH = (53.06 * 3.4121416) / ETA_HHV                     # 223.52 kg-CO2/MWh_th (223.5163)

# EIA 2025 state industrial natural gas prices ($/Mcf)
# NY: Jan-Dec 2025 monthly avg (12.22,12.72,13.52,12.54,13.58,11.30,11.52,10.23,9.93,10.18,12.18,13.65)
GAS_MCF = {
    "NY": float(np.mean([12.22, 12.72, 13.52, 12.54, 13.58, 11.30, 11.52, 10.23, 9.93, 10.18, 12.18, 13.65])),
    "MN": 6.63,
    "IN": 5.66,
    "IL": 7.00,
    "OK": float(np.mean([5.21, 4.96, 4.41, 4.01, 3.29, 3.54, 3.21, 3.28, 3.12, 3.14, 3.64, 4.83])),
    "KS": float(np.mean([9.59, 11.03, 7.43, 5.97, 5.10, 5.25, 5.05, 4.89, 4.82, 6.03, 6.83, 9.35])),
}

# Published 2025 tariff rates ($/MW-mo = 1000 * $/kW-mo; $/MWh = 1000 * $/kWh)
CONED_LT_SUM = 44050.0     # ConEd SC-9 Rate I Low Tension Jun-Sep
CONED_LT_WIN = 34500.0     # Oct-May
CONED_HT_SUM = 30410.0     # ConEd SC-9 Rate I High Tension Jun-Sep
CONED_HT_WIN = 21170.0     # Oct-May
CONED_VOL_DEL = 15.40      # $0.0154/kWh delivery energy charge
NYISO_ICAP_NYC_1CP = 8120.0  # Q1 2025 Potomac Economics spot avg $/MW-mo (NYC Zone J; lower bound vs ~$132/kW-yr 2025/26)
NGRID_PRIM_IND = 14000.0   # Indicative National Grid NY SC-3A Sec/Prim midpoint ($9-$19/kW-mo)
NGRID_TRANS_IND = 3200.0   # Indicative National Grid NY SC-3A Trans midpoint ($2.80-$3.60/kW-mo)

XCEL_A14_SUM = 16490.0     # Xcel Energy MN Rate A14 Sec Jun-Sep
XCEL_A14_WIN = 11900.0     # Oct-May
XCEL_A14_RATCHET = 0.50    # 50% of highest billing kW in preceding 11 months
XCEL_A14_RET_E = 47.65     # ~$0.04765/kWh static retail base energy benchmark
# Ameren Illinois Rider TS (23rd Info Sheet Jan 2025, 24th Jun 2025; Ill. C. C. No. 1)
AMEREN_DS3_KW_DAY_1 = 304.52  # DS-3/DS-6 (150-1,000 kW) Jan-May 2025 ($/MW-day; $110.33/kW-yr)
AMEREN_DS3_KW_DAY_2 = 300.70  # DS-3/DS-6 Jun-Dec 2025 ($/MW-day; interval = monthly system-peak 12CP)
AMEREN_DS1_VOL_1 = 22.72      # DS-1 Residential (NOT DS-3!) interval volumetric counterfactual Jan-May ($/MWh)
AMEREN_DS1_VOL_2 = 22.64      # DS-1 Residential (NOT DS-3!) interval volumetric counterfactual Jun-Dec ($/MWh)
MISO_PRA_SUMMER_CAP = 666.50 * 92.0  # $666.50/MW-day * 92 Jun-Aug days = $61,318/MW-yr

# Expected SHA-256 prefixes from observed_inputs.csv
EXPECTED_SHA = {
    "EIA930_BALANCE_2025_Jan_Jun.csv": "fac4bb991dfa",
    "EIA930_BALANCE_2025_Jul_Dec.csv": "1146158b9724",
    "emissions-hourly-2025-ny.csv": "a2d0cfba9466",
    "emissions-hourly-2025-mn.csv": "07bd02ed5883",
    "emissions-hourly-2025-ia.csv": "7f66df5cd4eb",
    "emissions-hourly-2025-in.csv": "5e2ef0e1dc28",
}

PRICE_BINS = (
    ("<=0", -1e9, 0.0),
    ("0-20", 0.0, 20.0),
    ("20-40", 20.0, 40.0),
    ("40-75", 40.0, 75.0),
    (">75", 75.0, 1e9),
)
CAP_SCALES = (10.0, 100.0, 1000.0)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_era5_cop_est(path, sink_c=95.0):
    """Hourly EST air-source COP = 0.5 * Carnot(sink_c, T_air - 5 K)."""
    d = json.loads(Path(path).read_text())["hourly"]
    i0 = d["time"].index("2025-01-01T05:00")  # 00:00 EST = 05:00 UTC
    tc = np.array(d["temperature_2m"][i0:i0 + 8760], float)
    assert len(tc) == 8760 and not np.isnan(tc).any()
    cop = 0.5 * (sink_c + 273.15) / ((sink_c + 273.15) - (tc - 5.0 + 273.15))
    return tc, cop


def load_nyiso_da(ndir, year=2025, zones=("WEST", "GENESE", "NORTH", "CENTRL", "CAPITL", "N.Y.C.", "LONGIL")):
    n_hrs = 8784 if year == 2024 else 8760
    out = {z: [] for z in zones}
    h = hashlib.sha256()
    tot_b = 0
    for m in range(1, 13):
        zp = Path(ndir) / f"{year}{m:02d}01damlbmp_zone_csv.zip"
        b = zp.read_bytes()
        tot_b += len(b)
        h.update(b)
        with zipfile.ZipFile(io.BytesIO(b)) as zf:
            for nm in sorted(zf.namelist()):
                for r in csv.DictReader(io.StringIO(zf.read(nm).decode("utf-8", "replace"))):
                    z = r["Name"].strip()
                    if z in out:
                        out[z].append(float(r["LBMP ($/MWHr)"]))
    for z in zones:
        assert len(out[z]) == n_hrs, (z, len(out[z]))
        out[z] = np.array(out[z], float)
    return out, (tot_b, h.hexdigest()[:12])


def load_nyiso_rt_hourly(ndir, da_fallback=None, zones=("WEST", "GENESE", "NORTH", "CENTRL", "CAPITL", "N.Y.C.", "LONGIL")):
    """Time-weighted hourly EST average of NYISO 5-min (+ event RTD) LBMPs."""
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
    w_sum = {z: np.zeros(8760) for z in zones}
    w_tot = {z: np.zeros(8760) for z in zones}
    raw_neg = {z: 0 for z in zones}
    raw_n = {z: 0 for z in zones}
    h = hashlib.sha256()
    tot_b = 0
    for m in range(1, 13):
        zp = Path(ndir) / f"2025{m:02d}01realtime_zone_csv.zip"
        b = zp.read_bytes()
        tot_b += len(b)
        h.update(b)
        with zipfile.ZipFile(io.BytesIO(b)) as zf:
            for nm in sorted(zf.namelist()):
                by_z = {z: [] for z in zones}
                for r in csv.DictReader(io.StringIO(zf.read(nm).decode("utf-8", "replace"))):
                    z = r["Name"].strip()
                    if z not in by_z:
                        continue
                    ts = datetime.strptime(r["Time Stamp"].strip(), "%m/%d/%Y %H:%M:%S")
                    by_z[z].append((ts, float(r["LBMP ($/MWHr)"])))
                for z, pts in by_z.items():
                    seen_fb = set()
                    ts_utc, vals = [], []
                    for ts, val in pts:
                        fold = 0
                        if ts.month == 11 and ts.day == 2 and ts.hour == 1:
                            if ts in seen_fb:
                                fold = 1
                            seen_fb.add(ts)
                        tu = ts.replace(tzinfo=ny, fold=fold).astimezone(timezone.utc)
                        ts_utc.append(tu)
                        vals.append(val)
                        raw_n[z] += 1
                        if val <= 0.0:
                            raw_neg[z] += 1
                    for k in range(len(ts_utc)):
                        dur = 300.0 if k == 0 else min(300.0, max(1.0, (ts_utc[k] - ts_utc[k - 1]).total_seconds()))
                        mid = ts_utc[k] - timedelta(seconds=dur / 2.0)
                        idx = int((mid - START_UTC).total_seconds() // 3600)
                        if 0 <= idx < 8760:
                            w_sum[z][idx] += vals[k] * dur
                            w_tot[z][idx] += dur
    out = {}
    n_fb = {}
    for z in zones:
        miss = np.flatnonzero(w_tot[z] == 0)
        assert len(miss) <= 10, f"Too many missing RT hours in {z}: {len(miss)}"
        n_fb[z] = len(miss)
        arr = np.where(w_tot[z] > 0, w_sum[z] / np.maximum(w_tot[z], 1.0), 0.0)
        if len(miss):
            assert da_fallback is not None, f"Missing RT hours in {z}: {miss}"
            arr[miss] = da_fallback[z][miss]
        out[z] = arr
    return out, (tot_b, h.hexdigest()[:12]), raw_neg, raw_n, n_fb


def load_nyiso_fuel_and_load(ndir):
    """Load 2025 NYISO 5-min rtfuelmix & pal zonal load -> hourly EST arrays."""
    fm_s, fm_c = {}, {}
    h_fm = hashlib.sha256()
    b_fm = 0
    for m in range(1, 13):
        zp = Path(ndir) / f"2025{m:02d}01rtfuelmix_csv.zip"
        b = zp.read_bytes()
        b_fm += len(b)
        h_fm.update(b)
        with zipfile.ZipFile(io.BytesIO(b)) as zf:
            for nm in sorted(zf.namelist()):
                for r in csv.DictReader(io.StringIO(zf.read(nm).decode("utf-8", "replace"))):
                    ts = datetime.strptime(r["Time Stamp"].strip(), "%m/%d/%Y %H:%M:%S")
                    tz = EST if r["Time Zone"].strip() == "EST" else EDT
                    idx = int((ts.replace(tzinfo=tz).astimezone(timezone.utc) - START_UTC).total_seconds() // 3600)
                    if 0 <= idx < 8760:
                        fc = r["Fuel Category"].strip()
                        v = float(r["Gen MW"]) if r["Gen MW"].strip() else 0.0
                        fm_s.setdefault(fc, np.zeros(8760))[idx] += v
                        fm_c.setdefault(fc, np.zeros(8760, dtype=int))[idx] += 1
    fm = {fc: fm_s[fc] / fm_c[fc] for fc in fm_s}
    for fc, c in fm_c.items():
        assert np.all(c > 0), f"Missing fuelmix hour in {fc}"

    pl_s, pl_c = {}, {}
    h_pl = hashlib.sha256()
    b_pl = 0
    for m in range(1, 13):
        zp = Path(ndir) / f"2025{m:02d}01pal_csv.zip"
        b = zp.read_bytes()
        b_pl += len(b)
        h_pl.update(b)
        with zipfile.ZipFile(io.BytesIO(b)) as zf:
            for nm in sorted(zf.namelist()):
                for r in csv.DictReader(io.StringIO(zf.read(nm).decode("utf-8", "replace"))):
                    ts = datetime.strptime(r["Time Stamp"].strip(), "%m/%d/%Y %H:%M:%S")
                    tz = EST if r["Time Zone"].strip() == "EST" else EDT
                    idx = int((ts.replace(tzinfo=tz).astimezone(timezone.utc) - START_UTC).total_seconds() // 3600)
                    if 0 <= idx < 8760 and r["Load"].strip():
                        z = r["Name"].strip()
                        pl_s.setdefault(z, np.zeros(8760))[idx] += float(r["Load"])
                        pl_c.setdefault(z, np.zeros(8760, dtype=int))[idx] += 1
    pal = {z: pl_s[z] / pl_c[z] for z in pl_s}
    tot_load = sum(pal.values())
    assert len(tot_load) == 8760 and not np.isnan(tot_load).any()
    return fm, pal, tot_load, (b_fm, h_fm.hexdigest()[:12]), (b_pl, h_pl.hexdigest()[:12])


def load_miso_csv(path, col="node"):
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["date"].startswith("2025-"):
                key = r[col] if col in r else r["hub"]
                out.setdefault(key, []).extend(float(r[f"HE{k}"]) for k in range(1, 25))
    for k in list(out):
        assert len(out[k]) == 8760, (k, len(out[k]))
        out[k] = np.array(out[k], float)
    return out


def load_eia_ba(eia_dir, ba):
    cols = {
        "dem": (("Demand (MW) (Adjusted)", "Demand (MW)"),),
        "coal": (("Net Generation (MW) from Coal (Adjusted)", "Net Generation (MW) from Coal"),),
        "gas": (("Net Generation (MW) from Natural Gas (Adjusted)", "Net Generation (MW) from Natural Gas"),),
        "oil": (("Net Generation (MW) from All Petroleum Products (Adjusted)",
                 "Net Generation (MW) from All Petroleum Products"),),
        "nuc": (("Net Generation (MW) from Nuclear (Adjusted)", "Net Generation (MW) from Nuclear"),),
        "hyd": (("Net Generation (MW) from Hydropower Excluding Pumped Storage (Adjusted)",
                 "Net Generation (MW) from Hydropower Excluding Pumped Storage"),),
        "wind": (
            ("Net Generation (MW) from Wind without Integrated Battery Storage (Adjusted)",
             "Net Generation (MW) from Wind without Integrated Battery Storage"),
            ("Net Generation (MW) from Wind with Integrated Battery Storage (Adjusted)",
             "Net Generation (MW) from Wind with Integrated Battery Storage"),
        ),
        "sol": (
            ("Net Generation (MW) from Solar without Integrated Battery Storage (Adjusted)",
             "Net Generation (MW) from Solar without Integrated Battery Storage"),
            ("Net Generation (MW) from Solar witho Integrated Battery Storage (Adjusted)",
             "Net Generation (MW) from Solar with Integrated Battery Storage"),
        ),
        "interc": (("Total Interchange (MW) (Adjusted)", "Total Interchange (MW)"),),
    }
    out = {k: np.full(8760, np.nan) for k in cols}
    for fn in ("EIA930_BALANCE_2025_Jan_Jun.csv", "EIA930_BALANCE_2025_Jul_Dec.csv"):
        with open(Path(eia_dir) / fn, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Balancing Authority"] != ba:
                    continue
                end = datetime.strptime(r["UTC Time at End of Hour"], "%m/%d/%Y %I:%M:%S %p").replace(tzinfo=timezone.utc)
                i = int((end - timedelta(hours=1) - START_EST).total_seconds() // 3600)
                if 0 <= i < 8760:
                    for k, pairs in cols.items():
                        vals = []
                        for c_adj, c_raw in pairs:
                            v = (r.get(c_adj) or "").replace(",", "").strip()
                            if not v:
                                v = (r.get(c_raw) or "").replace(",", "").strip()
                            if v:
                                vals.append(float(v))
                        if vals:
                            out[k][i] = sum(vals)
    # Fill tiny isolated NaNs cleanly for residual-load arrays while reporting counts
    n_miss = {k: int(np.isnan(v).sum()) for k, v in out.items()}
    for k, v in out.items():
        if np.isnan(v).any() and k in ("oil", "sol", "hyd", "nuc"):
            out[k] = np.nan_to_num(v, nan=0.0)
        elif np.isnan(v).any():
            idx = np.arange(8760)
            ok = ~np.isnan(v)
            out[k] = np.interp(idx, idx[ok], v[ok])
    out["n_miss"] = n_miss
    return out


def load_cems_group(paths, shift_map):
    tot, n_units, n_rows = read_campd([str(p) for p in paths], shift_map)
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    chg = hourly(marginal_table(series, 0, 0))
    lvl = hourly(level_table(tot))
    gross_twh = sum(v[0] for v in tot.values()) / 1e6
    co2_mt = sum(v[1] for v in tot.values()) / 1e6
    return dict(chg=chg, lvl=lvl, n_units=n_units, n_rows=n_rows, n_hrs=len(tot),
                gross_twh=gross_twh, mean_ci=co2_mt / gross_twh * 1000.0)


def fit_price_bin_mef(price, co2_kg_h, fos, nl, cems_chg, cems_lvl, avgci):
    """OLS-with-intercept first-difference dCO2/dNL and dCO2/dFossil by price bin."""
    dco2 = np.diff(co2_kg_h)
    dfos = np.diff(fos)
    dnl = np.diff(nl)
    p_t = price[1:]
    g_nl = float(np.polyfit(dnl, dco2, 1)[0])
    g_fos = float(np.polyfit(dfos, dco2, 1)[0])
    mef_nl = np.empty(8760)
    mef_fos = np.empty(8760)
    rows = []
    for nm, lo, hi in PRICE_BINS:
        m_d = (p_t <= hi) if nm == "<=0" else ((p_t > lo) & (p_t <= hi))
        m_l = (price <= hi) if nm == "<=0" else ((price > lo) & (price <= hi))
        cnt = int(m_d.sum())
        s_nl = float(np.polyfit(dnl[m_d], dco2[m_d], 1)[0]) if (cnt >= 25 and np.std(dnl[m_d]) > 1.0) else g_nl
        s_fos = float(np.polyfit(dfos[m_d], dco2[m_d], 1)[0]) if (cnt >= 25 and np.std(dfos[m_d]) > 1.0) else g_fos
        mef_nl[m_l] = max(0.0, s_nl)
        mef_fos[m_l] = max(0.0, s_fos)
        rows.append((nm, int(m_l.sum()), s_fos, s_nl))
    out = dict(
        avgci=avgci,
        cems_chg=cems_chg,
        cems_lvl=cems_lvl,
        foss=mef_fos,
        curt_nl=mef_nl,
        curtP0_chg=np.where(price <= 0.0, 0.0, cems_chg),
        curtP0_nl=np.where(price <= 0.0, 0.0, mef_nl),
        bins=rows,
    )
    return out


def direct_bill_usd(e, price_e, month_idx, dem_rates, ratchet=0.0, cp_rate_yr=0.0, cp_hours=None, dem_hours=None):
    energy = float(fsum(e * price_e))
    dem = 0.0
    if dem_rates is not None:
        dr = np.asarray(dem_rates, float)
        if dem_hours is not None:
            p_mo = np.array([float(e[dem_hours[m]].max()) for m in range(12)])
        else:
            p_mo = np.array([float(e[month_idx == m].max()) for m in range(12)])
        b_mo = np.maximum(p_mo, ratchet * float(p_mo.max()))
        dem = float(fsum(dr * b_mo))
    cp = 0.0
    if cp_rate_yr > 0.0 and cp_hours is not None and len(cp_hours) > 0:
        cp = float(cp_rate_yr * float(e[cp_hours].max()))
    return energy + dem + cp, energy, dem, cp


def solve_dispatch_us(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999,
                      month_idx=None, dem_rates=None, ratchet=0.0,
                      cp_rate_yr=0.0, cp_hours=None, gas_price=None, gas_eff=ETA_LHV,
                      forbid_neg_dis=True, dem_hours=None):
    """Weak-duality-certified HiGHS LP for cyclic HP+TES (all-electric or hybrid gas boiler)."""
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    D = np.ones(T, float)
    has_gas = gas_price is not None

    if tes_cap <= 0.0:
        if has_gas:
            use_hp = (price_e / cop_arr) <= (gas_price / gas_eff)
            e = np.where(use_hp, np.minimum(cap_e, D / cop_arr), 0.0)
            g = np.maximum(0.0, (D - cop_arr * e) / gas_eff)
        else:
            e = D / cop_arr
            assert np.all(e <= cap_e + 1e-9), (cap_e, e.max())
            g = np.zeros(T)
        be, en, dm, cp = direct_bill_usd(e, price_e, month_idx, dem_rates, ratchet, cp_rate_yr, cp_hours, dem_hours)
        gb = float(fsum(g * (gas_price or 0.0)))
        return dict(e=e, g=g, c=np.zeros(T), d=np.zeros(T), s=np.zeros(T),
                    bill=be + gb, energy_bill=en, dem_bill=dm, cp_bill=cp, gas_bill=gb,
                    gap=0.0, max_sim=0.0, rebill_err=0.0)

    eta_c = np.sqrt(eta_rt)
    eta_d = np.sqrt(eta_rt)
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))

    has_dem = dem_rates is not None and np.any(np.asarray(dem_rates) > 0.0)
    has_cp = cp_rate_yr > 0.0 and cp_hours is not None and len(cp_hours) > 0
    n_base = 5 * T
    n_dem = 25 if has_dem else 0
    n_cp = 1 if has_cp else 0
    nvar = n_base + n_dem + n_cp

    c_obj = np.zeros(nvar)
    c_obj[:T] = np.asarray(price_e, float)
    c_obj[T:2 * T] = float(gas_price) if has_gas else 0.0
    tie = 1e-7
    c_obj[2 * T:3 * T] = tie
    if has_dem:
        c_obj[n_base + 13:n_base + 25] = np.asarray(dem_rates, float)
    if has_cp:
        c_obj[n_base + n_dem] = float(cp_rate_yr)

    idx = np.arange(T)
    eq_rows = np.concatenate([idx, idx, idx, idx, T + idx, T + idx, T + idx, T + idx])
    eq_cols = np.concatenate([idx, T + idx, 2 * T + idx, 3 * T + idx,
                              4 * T + idx, 4 * T + ((idx - 1) % T), 2 * T + idx, 3 * T + idx])
    eq_vals = np.concatenate([cop_arr, np.full(T, gas_eff), np.full(T, -1.0), np.ones(T),
                              np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)])
    A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)), shape=(2 * T, nvar)).tocsr()
    b_eq = np.r_[D, np.zeros(T)]

    ub_rows, ub_cols, ub_vals, b_ub_list = [], [], [], []
    rc = 0
    if has_dem:
        if dem_hours is not None:
            dh_i = np.concatenate([np.asarray(dem_hours[m], int) for m in range(12)])
            dh_m = np.concatenate([np.full(len(dem_hours[m]), m, dtype=int) for m in range(12)])
            nd = len(dh_i)
            ub_rows += [rc + np.arange(nd), rc + np.arange(nd)]
            ub_cols += [dh_i, n_base + dh_m]
            ub_vals += [np.ones(nd), np.full(nd, -1.0)]
            b_ub_list.append(np.zeros(nd))
            rc += nd
        else:
            ub_rows += [rc + idx, rc + idx]
            ub_cols += [idx, n_base + month_idx]
            ub_vals += [np.ones(T), np.full(T, -1.0)]
            b_ub_list.append(np.zeros(T))
            rc += T
        m12 = np.arange(12)
        ub_rows += [rc + m12, rc + m12]
        ub_cols += [n_base + m12, np.full(12, n_base + 12)]
        ub_vals += [np.ones(12), np.full(12, -1.0)]
        b_ub_list.append(np.zeros(12))
        rc += 12
        ub_rows += [rc + m12, rc + m12]
        ub_cols += [n_base + m12, n_base + 13 + m12]
        ub_vals += [np.ones(12), np.full(12, -1.0)]
        b_ub_list.append(np.zeros(12))
        rc += 12
        if ratchet > 0.0:
            ub_rows += [rc + m12, rc + m12]
            ub_cols += [np.full(12, n_base + 12), n_base + 13 + m12]
            ub_vals += [np.full(12, ratchet), np.full(12, -1.0)]
            b_ub_list.append(np.zeros(12))
            rc += 12
    if has_cp:
        ah = np.asarray(cp_hours, int)
        na = len(ah)
        ub_rows += [rc + np.arange(na), rc + np.arange(na)]
        ub_cols += [ah, np.full(na, n_base + n_dem)]
        ub_vals += [np.ones(na), np.full(na, -1.0)]
        b_ub_list.append(np.zeros(na))
        rc += na

    if rc > 0:
        A_ub = coo_matrix((np.concatenate(ub_vals), (np.concatenate(ub_rows), np.concatenate(ub_cols))),
                          shape=(rc, nvar)).tocsr()
        b_ub = np.concatenate(b_ub_list)
    else:
        A_ub, b_ub = None, None

    dis_ub = np.ones(T, float)
    if forbid_neg_dis:
        blk = np.asarray(price_e, float) <= 0.0
        if has_cp:
            blk[cp_hours] = False
        if has_dem and dem_hours is not None:
            for mh in dem_hours:
                blk[mh] = False
        dis_ub = np.where(blk, 0.0, 1.0)
    g_ub = np.full(T, D.max() / gas_eff) if has_gas else np.zeros(T)
    lb = np.zeros(nvar)
    ub = np.r_[np.full(T, cap_e), g_ub, np.full(T, chg_cap), dis_ub, np.full(T, tes_cap)]
    if has_dem:
        ub = np.r_[ub, np.full(25, cap_e)]
    if has_cp:
        ub = np.r_[ub, [cap_e]]

    res = cert = None
    last_err = None
    for method, opts in (("highs", {"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10}),
                         ("highs", {}), ("highs-ds", {})):
        r_try = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                        bounds=np.c_[lb, ub], method=method, options=opts)
        if not r_try.success:
            last_err = r_try.message
            continue
        z = None if A_ub is None else r_try.ineqlin.marginals
        c_try = certify(c_obj, A_eq, b_eq, lb, ub, r_try.x, r_try.eqlin.marginals, A_ub, b_ub, z)
        res, cert = r_try, c_try
        if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
            break
    assert res is not None, f"LP failed: {last_err}"
    check(cert, abs(cert["primal"]))

    x = res.x
    e, g, c, d, s = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T], x[4 * T:5 * T]
    max_sim = float(np.max(np.minimum(c, d)))
    assert float(np.max(np.abs(cop_arr * e + gas_eff * g + d - c - D))) < 1e-6
    assert float(np.max(np.abs(s - retention * np.roll(s, 1) - eta_c * c + d / eta_d))) < 1e-6
    if forbid_neg_dis:
        assert max_sim < 1e-6, f"Simultaneous cycling: {max_sim}"

    be, en, dm, cp = direct_bill_usd(e, price_e, month_idx, dem_rates, ratchet, cp_rate_yr, cp_hours, dem_hours)
    gb = float(fsum(g * (gas_price or 0.0)))
    opt_no_tie = cert["primal"] - float(tie * np.sum(c))
    rebill_err = abs((be + gb) - opt_no_tie)
    assert rebill_err < 1.0, f"Re-billing error ${rebill_err:.4f}"
    return dict(e=e, g=g, c=c, d=d, s=s, bill=be + gb, energy_bill=en, dem_bill=dm, cp_bill=cp, gas_bill=gb,
                gap=cert["gap"], max_sim=max_sim, rebill_err=rebill_err)


def solve_milp_check(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999):
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    D = np.ones(T, float)
    eta_c = np.sqrt(eta_rt)
    eta_d = np.sqrt(eta_rt)
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))
    slots = np.flatnonzero(price_e <= 0.0)
    k = len(slots)
    nvar = 4 * T + k
    c_obj = np.zeros(nvar)
    c_obj[:T] = price_e
    c_obj[T:2 * T] = 1e-7
    idx = np.arange(T)
    kj = np.arange(k)
    rows = np.concatenate([idx, idx, idx, T + idx, T + idx, T + idx, T + idx,
                           2 * T + kj, 2 * T + kj, 2 * T + k + kj, 2 * T + k + kj])
    cols = np.concatenate([idx, T + idx, 2 * T + idx, 3 * T + idx, 3 * T + ((idx - 1) % T), T + idx, 2 * T + idx,
                           T + slots, 4 * T + kj, 2 * T + slots, 4 * T + kj])
    vals = np.concatenate([cop_arr, np.full(T, -1.0), np.ones(T), np.ones(T), np.full(T, -retention),
                           np.full(T, -eta_c), np.full(T, 1.0 / eta_d),
                           np.ones(k), np.full(k, -chg_cap), np.ones(k), np.ones(k)])
    A = coo_matrix((vals, (rows, cols)), shape=(2 * T + 2 * k, nvar)).tocsc()
    lb_c = np.concatenate([D, np.zeros(T), np.full(2 * k, -np.inf)])
    ub_c = np.concatenate([D, np.zeros(T), np.zeros(k), np.ones(k)])
    ub_v = np.r_[np.full(T, cap_e), np.full(T, chg_cap), np.ones(T), np.full(T, tes_cap), np.ones(k)]
    integ = np.zeros(nvar)
    integ[4 * T:] = 1
    res = milp(c=c_obj, integrality=integ, bounds=Bounds(np.zeros(nvar), ub_v),
               constraints=LinearConstraint(A, lb_c, ub_c), options={"mip_rel_gap": 1e-6})
    assert res.success, res.message
    x = res.x
    e, c, d = x[:T], x[T:2 * T], x[2 * T:3 * T]
    assert float(np.max(np.minimum(c, d))) < 1e-6
    return dict(bill=float(fsum(e * price_e)), n_bins=k, neg_dis=float(d[slots].sum()))


def make_top_cp_alert(load_arr, months=(6, 7, 8), top_days=5, hrs=(14, 15, 16, 17)):
    """Top `top_days` peak-load days per month in `months` x `hrs` (EST)."""
    dts = [START_EST + timedelta(hours=i) for i in range(8760)]
    alert = []
    for m in months:
        by_day = {}
        for i, dt in enumerate(dts):
            if dt.month == m:
                by_day[dt.date()] = max(by_day.get(dt.date(), -1.0), float(load_arr[i]))
        pick = {d for d, _ in sorted(by_day.items(), key=lambda x: -x[1])[:top_days]}
        for i, dt in enumerate(dts):
            if dt.date() in pick and dt.hour in hrs:
                alert.append(i)
    return np.array(sorted(alert), dtype=int)


def make_monthly_cp_alert(load_arr, month_idx, top_k=4):
    """Top `top_k` system-peak hours in each calendar month (12CP alert window, EST)."""
    out = []
    for m in range(12):
        hi = np.flatnonzero(month_idx == m)
        top = hi[np.argsort(load_arr[hi])[-top_k:]]
        out.append(np.sort(top))
    return out


def make_top200_adder(nl, e_ref, rev_usd):
    top = np.argsort(nl)[-200:]
    denom = float(fsum(e_ref[top]))
    add = np.zeros(8760)
    add[top] = rev_usd / denom
    return add, rev_usd / denom


def score(s1, s0, mefs, gas_ef=0.0):
    out = {}
    for k, r in mefs.items():
        if k == "bins":
            continue
        r0 = float(fsum(s0["e"] * r + s0["g"] * ETA_LHV * gas_ef))
        r1 = float(fsum(s1["e"] * r + s1["g"] * ETA_LHV * gas_ef))
        out[k] = ((r1 - r0) / r0 * 100.0 if r0 > 0 else 0.0, (r1 - r0) / 1000.0)
    return out


def pb_range(sv, dkw_th, tes_kwh=8000.0):
    if sv <= 1.0:
        return float("inf"), float("inf")
    return ((dkw_th * HP_CAPS_USD[0][1] + tes_kwh * TES_USD_KWH) / sv,
            (dkw_th * HP_CAPS_USD[2][1] + tes_kwh * TES_USD_KWH) / sv)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="/tmp/rgw_heat/us_spp_nyiso")
    args = ap.parse_args()
    d = Path(args.data)

    print("=== 1. DATA PROVENANCE, SHA-256 VERIFICATION & GAS BASELINE ===", flush=True)
    for fn, exp in EXPECTED_SHA.items():
        p = d / ("eia" if fn.startswith("EIA930") else "cems") / fn
        got = sha256_file(p)[:12]
        assert got == exp, f"SHA mismatch {fn}: {got} != {exp}"
        print(f"  VERIFIED {fn}: {p.stat().st_size:,} B sha256={got} (matches observed_inputs.csv)")
    for fn in ("miso_hubs_2025.csv", "miso_rt_hubs_2025.csv"):
        p = d / fn
        print(f"  MISO {fn}: {p.stat().st_size:,} B sha256={sha256_file(p)[:12]}")
    for p in sorted((d / "era5").glob("*.json")):
        print(f"  ERA5 {p.name}: {p.stat().st_size:,} B sha256={sha256_file(p)[:12]}")

    print(f"  Gas EF (EPA 53.06 kg/MMBtu_HHV, eta_HHV=0.81 = 0.90 LHV): {GAS_EF_MWH_TH:.2f} kg-CO2/MWh_th "
          f"({GAS_EF_MWH_TH * 8.76:,.1f} t/yr)")
    for st, mcf in GAS_MCF.items():
        mwh_th = (mcf / MWH_HHV_PER_MCF) / ETA_HHV
        print(f"  EIA 2025 {st} ind. gas: ${mcf:.2f}/Mcf -> ${mwh_th:.2f}/MWh_th (${mwh_th*8760:,.0f}/yr)")

    # Calendar month index (0..11) for 8,760 EST hours
    dts = [START_EST + timedelta(hours=i) for i in range(8760)]
    mo_idx = np.array([dt.month - 1 for dt in dts], dtype=int)

    # Load EIA-930 2025 for MISO, NYIS, SWPP
    eia_ny = load_eia_ba(d / "eia", "NYIS")
    eia_mi = load_eia_ba(d / "eia", "MISO")
    eia_sp = load_eia_ba(d / "eia", "SWPP")
    print("\n=== 2. EIA-930 2025 GENERATION MIX (TWh) & SWPP CONTEXT ===")
    for nm, eb in (("NYIS", eia_ny), ("MISO", eia_mi), ("SWPP", eia_sp)):
        print(f"  {nm:4s}: dem={eb['dem'].sum()/1e6:6.2f} wind={eb['wind'].sum()/1e6:6.2f} "
              f"({100*eb['wind'].sum()/eb['dem'].sum():4.1f}%) sol={eb['sol'].sum()/1e6:5.2f} "
              f"coal={eb['coal'].sum()/1e6:6.2f} gas={eb['gas'].sum()/1e6:6.2f} "
              f"nuc={eb['nuc'].sum()/1e6:5.2f} hyd={eb['hyd'].sum()/1e6:5.2f} | miss={eb['n_miss']}")

    # Load EPA CAMPD 2025 CEMS (CST -> EST +1h for MN/IA!)
    print("\n=== 3. EPA CAMPD 2025 MEASURED CEMS ===")
    cems_ny = load_cems_group([d / "cems/emissions-hourly-2025-ny.csv"], {})
    cems_mnia = load_cems_group([d / "cems/emissions-hourly-2025-mn.csv",
                                 d / "cems/emissions-hourly-2025-ia.csv"], {"MN": 1, "IA": 1})
    cems_in = load_cems_group([d / "cems/emissions-hourly-2025-in.csv"], {})
    for nm, cm in (("NY", cems_ny), ("MN+IA (CST->EST)", cems_mnia), ("IN", cems_in)):
        print(f"  {nm:18s}: units={cm['n_units']:3d} hrs={cm['n_hrs']} gross={cm['gross_twh']:5.2f} TWh "
              f"mean_CI={cm['mean_ci']:5.1f} kg/MWh chg_mean={cm['chg'].mean():5.1f} lvl_mean={cm['lvl'].mean():5.1f}")

    # Load NYISO
    ny_da, h_da = load_nyiso_da(d / "nyiso", 2025)
    ny_da24, h_da24 = load_nyiso_da(d / "nyiso", 2024)
    ny_rt, h_rt, ny_rneg, ny_rn, ny_nfb = load_nyiso_rt_hourly(d / "nyiso", da_fallback=ny_da)
    ny_fm, ny_pal, ny_load, h_fm, h_pl = load_nyiso_fuel_and_load(d / "nyiso")
    print(f"\n=== 4. NYISO 2025 (DA zip={h_da[1]}, DA24={h_da24[1]}, RT={h_rt[1]}, FM={h_fm[1]}, PAL={h_pl[1]}, RT_DA_fb={ny_nfb['WEST']}h) ===")
    ny_fos = ny_fm["Natural Gas"] + ny_fm["Dual Fuel"] + ny_fm["Other Fossil Fuels"]
    ny_gen = sum(ny_fm.values())
    # Fuel-weighted CO2: use measured NY CEMS mean gross-to-net approx 515? Better: EIA gas/oil or CEMS mean_ci * ny_fos!
    ny_co2 = (ny_fm["Natural Gas"] + ny_fm["Dual Fuel"]) * cems_ny["mean_ci"] + ny_fm["Other Fossil Fuels"] * EF_OIL_NET
    ny_avgci = ny_co2 / ny_gen
    ny_nl = ny_load - ny_fm["Wind"] - ny_fm["Nuclear"] - ny_fm["Other Renewables"]
    print(f"  NYISO RT fuelmix total={ny_gen.sum()/1e6:.2f} TWh | PAL load={ny_load.sum()/1e6:.2f} TWh | "
          f"AvgCI_dom={ny_co2.sum()/ny_gen.sum():.1f} kg/MWh (using NY CEMS mean_ci={cems_ny['mean_ci']:.1f})")
    ny_mefs = {}
    for z in ("NORTH", "WEST", "GENESE", "CENTRL", "N.Y.C.", "LONGIL"):
        p_rt = ny_rt[z]
        p_da = ny_da[z]
        p24 = ny_da24[z]
        ny_mefs[z] = fit_price_bin_mef(p_rt, ny_co2, ny_fos, ny_nl, cems_ny["chg"], cems_ny["lvl"], ny_avgci)
        print(f"  {z:7s}: RT=${p_rt.mean():5.2f} (<=0 hr: {(p_rt<=0).sum():3d}, 5m: {ny_rneg[z]:4d}/{ny_rn[z]}) | "
              f"DA=${p_da.mean():5.2f} (<=0: {(p_da<=0).sum():2d}) | DA24=${p24.mean():5.2f} | "
              f"dNL(<=0)={ny_mefs[z]['bins'][0][3]:5.1f} (>75)={ny_mefs[z]['bins'][-1][3]:5.1f}")

    # Load MISO
    mi_da = load_miso_csv(d / "miso_hubs_2025.csv", "hub")
    mi_rt = load_miso_csv(d / "miso_rt_hubs_2025.csv", "node")
    mi_fos = eia_mi["coal"] + eia_mi["gas"] + eia_mi["oil"]
    mi_gen = mi_fos + eia_mi["nuc"] + eia_mi["hyd"] + eia_mi["wind"] + eia_mi["sol"]
    mi_co2 = eia_mi["coal"] * EF_COAL_NET + eia_mi["gas"] * EF_GAS_NET + eia_mi["oil"] * EF_OIL_NET
    mi_avgci = mi_co2 / np.maximum(mi_gen, 1.0)
    mi_nl = eia_mi["dem"] - eia_mi["wind"] - eia_mi["sol"] - eia_mi["nuc"]
    print(f"\n=== 5. MISO 2025 (EIA-930 gen={mi_gen.sum()/1e6:.2f} TWh, AvgCI={mi_co2.sum()/mi_gen.sum():.1f} kg/MWh) ===")
    mi_nodes = ("MDU.BEPC", "MEC.ALTW", "OTP.BEPC1", "ALTW.ALTW", "MINN.HUB", "ILLINOIS.HUB", "ARKANSAS.HUB", "LOUISIANA.HUB", "INDIANA.HUB")
    mi_mefs = {}
    for nd in mi_nodes:
        cm = cems_in if nd in ("INDIANA.HUB", "ILLINOIS.HUB") else cems_mnia
        mi_mefs[nd] = fit_price_bin_mef(mi_rt[nd], mi_co2, mi_fos, mi_nl, cm["chg"], cm["lvl"], mi_avgci)
        da_s = f"DA=${mi_da[nd].mean():5.2f} (<=0:{(mi_da[nd]<=0).sum():2d})" if nd in mi_da else "DA=node-only"
        print(f"  {nd:14s}: RT=${mi_rt[nd].mean():5.2f} (<=0: {(mi_rt[nd]<=0).sum():3d}, {100*(mi_rt[nd]<=0).mean():5.2f}%, "
              f"min=${mi_rt[nd].min():7.2f}) | {da_s} | dNL(<=0)={mi_mefs[nd]['bins'][0][3]:5.1f} (>75)={mi_mefs[nd]['bins'][-1][3]:5.1f}")

    # ERA5 COP
    tc_nyc, cop_nyc = load_era5_cop_est(d / "era5/era5_nyc.json")
    tc_buf, cop_buf = load_era5_cop_est(d / "era5/era5_buffalo.json")
    tc_mas, cop_mas = load_era5_cop_est(d / "era5/era5_massena.json")
    tc_msp, cop_msp = load_era5_cop_est(d / "era5/era5_minneapolis.json")
    tc_ind, cop_ind = load_era5_cop_est(d / "era5/era5_indianapolis.json")
    tc_chi, cop_chi = load_era5_cop_est(d / "era5/era5_chicago.json")
    print("\n=== 6. ERA5 2025 COP(90 C) & THERMODYNAMIC BREAK-EVEN COP_be (vs 223.52 kg/MWh_th) ===")
    for nm, tc, cp, av, cm in (
        ("NY NYC", tc_nyc, cop_nyc, ny_co2.sum() / ny_gen.sum(), cems_ny["mean_ci"]),
        ("NY Buffalo", tc_buf, cop_buf, ny_co2.sum() / ny_gen.sum(), cems_ny["mean_ci"]),
        ("NY Massena", tc_mas, cop_mas, ny_co2.sum() / ny_gen.sum(), cems_ny["mean_ci"]),
        ("MISO Minneapolis", tc_msp, cop_msp, mi_co2.sum() / mi_gen.sum(), cems_mnia["mean_ci"]),
        ("MISO Chicago", tc_chi, cop_chi, mi_co2.sum() / mi_gen.sum(), cems_in["mean_ci"]),
        ("MISO Indianapolis", tc_ind, cop_ind, mi_co2.sum() / mi_gen.sum(), cems_in["mean_ci"]),
    ):
        print(f"  {nm:18s}: T={tc.mean():4.1f}C ({tc.min():5.1f}..{tc.max():4.1f}) COP90={cp.mean():.3f} (min {cp.min():.3f}) | "
              f"AvgCI COP_be={av/GAS_EF_MWH_TH:.2f} | CEMS COP_be={cm/GAS_EF_MWH_TH:.2f}")

    # 7. Wholesale energy-only + parametric curtailment-free fleet scaling check
    print("\n=== 7. 2025 WHOLESALE RT ENERGY-ONLY (0.8 MW / 8 MWh, 95% RTE, Const COP=2.5) ===")
    for grp, zones, prices, mefs in (
        ("NYISO", ("NORTH", "CENTRL", "GENESE", "WEST", "N.Y.C."), ny_rt, ny_mefs),
        ("MISO", mi_nodes, mi_rt, mi_mefs),
    ):
        for z in zones:
            p = prices[z]
            s0 = solve_dispatch_us(p, 2.5, 0.8, tes_cap=0.0, month_idx=mo_idx)
            s1 = solve_dispatch_us(p, 2.5, 0.8, tes_cap=8.0, month_idx=mo_idx)
            sc = score(s1, s0, mefs[z])
            sv = s0["bill"] - s1["bill"]
            de = (s1["e"].sum() - s0["e"].sum()) / s0["e"].sum() * 100.0
            print(f"  {grp:5s} {z:14s}: bill1=${s1['bill']:9,.0f} saved=${sv:8,.0f} ({100*sv/s0['bill']:4.1f}%) dE={de:+5.2f}% | "
                  f"AvgCI={sc['avgci'][0]:+5.2f}% CEMS={sc['cems_chg'][0]:+5.2f}% lvl={sc['cems_lvl'][0]:+5.2f}% "
                  f"NL={sc['curt_nl'][0]:+5.2f}% CP0_chg={sc['curtP0_chg'][0]:+6.2f}% CP0_nl={sc['curtP0_nl'][0]:+6.2f}% "
                  f"gap={s1['gap']:.1e} sim={s1['max_sim']:.1e}")

    # Parametric wind-curtailment scaling sensitivity on MISO wind-belt (MDU.BEPC & MEC.ALTW) & NYISO NORTH
    print("\n--- 7b. Parametric wind-curtailment fleet-scaling bound (NO open curtailment CSV; explicitly parametric!) ---")
    for lbl, p, mef_base, medians in (
        ("MISO MDU.BEPC", mi_rt["MDU.BEPC"], mi_mefs["MDU.BEPC"]["cems_chg"], (250, 1000, 2000)),
        ("MISO MEC.ALTW", mi_rt["MEC.ALTW"], mi_mefs["MEC.ALTW"]["cems_chg"], (250, 1000, 2000)),
        ("NYISO NORTH", ny_rt["NORTH"], ny_mefs["NORTH"]["cems_chg"], (100, 500)),
    ):
        s0 = solve_dispatch_us(p, 2.5, 0.8, tes_cap=0.0, month_idx=mo_idx)
        s1 = solve_dispatch_us(p, 2.5, 0.8, tes_cap=8.0, month_idx=mo_idx)
        out_s = []
        for med in medians:
            vals = []
            for F in CAP_SCALES:
                f_abs = min(1.0, med / F)
                r = np.where(p <= 0.0, (1.0 - f_abs) * mef_base, mef_base)
                r0, r1 = float(fsum(s0["e"] * r)), float(fsum(s1["e"] * r))
                vals.append(f"{100*(r1-r0)/r0:+.2f}%")
            out_s.append(f"med={med}MW: 10/100/1k={ '/'.join(vals) }")
        print(f"  {lbl:14s}: " + " | ".join(out_s))

    # 1.6 MW / 8 MWh & 0.8 / 12 MWh (96.04%) + DA 2025 vs 2024 check
    print("\n--- 7c. Oversizing (1.6/8, 0.8/12, 1.6/12) & NYISO DA 2025 vs 2024 ---")
    for lbl, p, cm in (("NYISO NORTH RT", ny_rt["NORTH"], ny_mefs["NORTH"]),
                       ("NYISO N.Y.C. RT", ny_rt["N.Y.C."], ny_mefs["N.Y.C."]),
                       ("MISO MDU.BEPC RT", mi_rt["MDU.BEPC"], mi_mefs["MDU.BEPC"]),
                       ("MISO MEC.ALTW RT", mi_rt["MEC.ALTW"], mi_mefs["MEC.ALTW"]),
                       ("MISO INDIANA RT", mi_rt["INDIANA.HUB"], mi_mefs["INDIANA.HUB"])):
        s0 = solve_dispatch_us(p, 2.5, 0.8, tes_cap=0.0, month_idx=mo_idx)
        for cfg, cap, tes, rte in (("1.6/8/95%", 1.6, 8.0, 0.95), ("0.8/12/96%", 0.8, 12.0, 0.9604), ("1.6/12/96%", 1.6, 12.0, 0.9604)):
            s1 = solve_dispatch_us(p, 2.5, cap, tes_cap=tes, eta_rt=rte, month_idx=mo_idx)
            sc = score(s1, s0, cm)
            print(f"  {lbl:17s} {cfg:10s}: saved=${s0['bill']-s1['bill']:9,.0f} | CEMS={sc['cems_chg'][0]:+5.2f}% CP0_chg={sc['curtP0_chg'][0]:+6.2f}%")

    # MILP exclusivity check on negative-price hours
    print("\n--- 7d. HiGHS MILP exclusivity check (guard LP vs exact MILP) ---")
    for lbl, p in (("MISO MDU.BEPC", mi_rt["MDU.BEPC"]), ("MISO MEC.ALTW", mi_rt["MEC.ALTW"]), ("NYISO NORTH", ny_rt["NORTH"])):
        lp = solve_dispatch_us(p, 2.5, 0.8, tes_cap=8.0, month_idx=mo_idx, forbid_neg_dis=True)
        mp = solve_milp_check(p, 2.5, 0.8, tes_cap=8.0)
        print(f"  {lbl:14s}: guardLP=${lp['bill']:10,.2f} vs MILP=${mp['bill']:10,.2f} "
              f"(diff=${lp['bill']-mp['bill']:+.2f}, bins={mp['n_bins']}, neg_dis={mp['neg_dis']:.1f} MWh_th)")

    # 8. Tariff design matrix (NYISO ConEd / National Grid; MISO Xcel A14 / Ameren DS-3 & DS-1 CF / PRA)
    print("\n=== 8. 2025 UTILITY TARIFF MATRIX (USD, direct re-billing < $1.00) ===", flush=True)
    ny_cp_hrs = make_top_cp_alert(ny_load, months=(7, 8), top_days=5, hrs=(14, 15, 16, 17))
    mi_cp_hrs = make_top_cp_alert(eia_mi["dem"], months=(6, 7, 8), top_days=5, hrs=(14, 15, 16, 17))
    mi_12cp_4h = make_monthly_cp_alert(eia_mi["dem"], mo_idx, top_k=4)
    coned_lt = np.array([CONED_LT_SUM if m in (5, 6, 7, 8) else CONED_LT_WIN for m in range(12)])
    coned_ht = np.array([CONED_HT_SUM if m in (5, 6, 7, 8) else CONED_HT_WIN for m in range(12)])
    xcel_a14 = np.array([XCEL_A14_SUM if m in (5, 6, 7, 8) else XCEL_A14_WIN for m in range(12)])
    days_mo = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
    ameren_kw_mo = np.where(np.arange(12) < 5, AMEREN_DS3_KW_DAY_1 * days_mo, AMEREN_DS3_KW_DAY_2 * days_mo)
    ameren_ds1_vol = np.where(mo_idx < 5, AMEREN_DS1_VOL_1, AMEREN_DS1_VOL_2)

    def run_tariff_suite(lbl, p, cop_val, mefs, nl_arr, suite):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (8760,))
        dkw_th = max(0.0, (0.8 - 1.0 / float(cop_arr.min())) * 2.5 * 1000.0)
        print(f"\n  [{lbl}] mean_COP={cop_arr.mean():.3f} min_COP={cop_arr.min():.3f} incr_kW_th={dkw_th:.0f}")
        for row in suite:
            tn, pr, dm, rt, cpr, cph = row[:6]
            dmh = row[6] if len(row) > 6 else None
            s0 = solve_dispatch_us(pr, cop_arr, 0.8, tes_cap=0.0, month_idx=mo_idx, dem_rates=dm, ratchet=rt, cp_rate_yr=cpr, cp_hours=cph, dem_hours=dmh)
            s1 = solve_dispatch_us(pr, cop_arr, 0.8, tes_cap=8.0, month_idx=mo_idx, dem_rates=dm, ratchet=rt, cp_rate_yr=cpr, cp_hours=cph, dem_hours=dmh)
            sc = score(s1, s0, mefs)
            sv = s0["bill"] - s1["bill"]
            lo, hi = pb_range(sv, dkw_th)
            print(f"    {tn:18s}: bill0=${s0['bill']:10,.0f} bill1=${s1['bill']:10,.0f} saved=${sv:9,.0f} ({100*sv/s0['bill']:4.1f}%) "
                  f"pk={s1['e'].max():.2f} | CEMS={sc['cems_chg'][0]:+5.2f}% NL={sc['curt_nl'][0]:+5.2f}% "
                  f"CP0_chg={sc['curtP0_chg'][0]:+6.2f}% | PB={lo:4.1f}-{hi:4.1f}y err=${s1['rebill_err']:.3f}")

    # NYISO N.Y.C. (ConEd SC-9 Rate I)
    for cl, cv in (("Const2.5", 2.5), ("NYC ERA5 90C", cop_nyc)):
        ca = np.broadcast_to(np.asarray(cv, float), (8760,))
        e0r = 1.0 / ca
        p_nyc = ny_rt["N.Y.C."]
        s_lt = solve_dispatch_us(p_nyc + CONED_VOL_DEL, ca, 0.8, 0.0, month_idx=mo_idx, dem_rates=coned_lt)
        add_lt, r_lt = make_top200_adder(ny_nl, e0r, s_lt["dem_bill"])
        run_tariff_suite(f"NYISO N.Y.C. | {cl} (top200=${r_lt:,.0f}/MWh)", p_nyc, cv, ny_mefs["N.Y.C."], ny_nl, [
            ("rt_only", p_nyc, None, 0.0, 0.0, None),
            ("coned_sc9_lt", p_nyc + CONED_VOL_DEL, coned_lt, 0.0, 0.0, None),
            ("coned_sc9_ht", p_nyc + CONED_VOL_DEL, coned_ht, 0.0, 0.0, None),
            ("nyc_icap_1cp_40h", p_nyc + CONED_VOL_DEL, None, 0.0, 12.0 * NYISO_ICAP_NYC_1CP, ny_cp_hrs),
            ("coned_lt_top200", p_nyc + CONED_VOL_DEL + add_lt, None, 0.0, 0.0, None),
        ])

    # NYISO NORTH & WEST (National Grid NY SC-3A indicative)
    for z, cl, cv in (("NORTH", "Const2.5", 2.5), ("NORTH", "Massena 90C", cop_mas), ("WEST", "Buffalo 90C", cop_buf)):
        ca = np.broadcast_to(np.asarray(cv, float), (8760,))
        e0r = 1.0 / ca
        pz = ny_rt[z]
        s_pr = solve_dispatch_us(pz, ca, 0.8, 0.0, month_idx=mo_idx, dem_rates=np.full(12, NGRID_PRIM_IND))
        add_pr, r_pr = make_top200_adder(ny_nl, e0r, s_pr["dem_bill"])
        run_tariff_suite(f"NYISO {z} | {cl} (top200=${r_pr:,.0f}/MWh)", pz, cv, ny_mefs[z], ny_nl, [
            ("rt_only", pz, None, 0.0, 0.0, None),
            ("ngrid_sc3a_prim*", pz, np.full(12, NGRID_PRIM_IND), 0.0, 0.0, None),
            ("ngrid_sc3a_trans*", pz, np.full(12, NGRID_TRANS_IND), 0.0, 0.0, None),
            ("ngrid_top200", pz + add_pr, None, 0.0, 0.0, None),
        ])

    # MISO Wind-Belt (MDU.BEPC & MEC.ALTW) + Load-Side (ILLINOIS.HUB & INDIANA.HUB)
    for nd, cl, cv in (("MDU.BEPC", "Const2.5", 2.5), ("MEC.ALTW", "Const2.5", 2.5), ("MEC.ALTW", "MSP 90C", cop_msp),
                       ("ILLINOIS.HUB", "Const2.5", 2.5), ("INDIANA.HUB", "Indy 90C", cop_ind)):
        ca = np.broadcast_to(np.asarray(cv, float), (8760,))
        e0r = 1.0 / ca
        pn = mi_rt[nd]
        s_xc = solve_dispatch_us(pn, ca, 0.8, 0.0, month_idx=mo_idx, dem_rates=xcel_a14, ratchet=XCEL_A14_RATCHET)
        add_xc, r_xc = make_top200_adder(mi_nl, e0r, s_xc["dem_bill"])
        suite = [
            ("rt_only", pn, None, 0.0, 0.0, None),
            ("xcel_a14_r50", pn, xcel_a14, XCEL_A14_RATCHET, 0.0, None),
            ("xcel_a14_r0", pn, xcel_a14, 0.0, 0.0, None),
            ("xcel_top200", pn + add_xc, None, 0.0, 0.0, None),
            ("miso_pra_cp_60h", pn, None, 0.0, MISO_PRA_SUMMER_CAP, mi_cp_hrs),
        ]
        if nd in ("MEC.ALTW", "ILLINOIS.HUB"):
            suite.append(("ameren_ds3_ncp", pn, ameren_kw_mo, 0.0, 0.0, None))
            suite.append(("ameren_ds3_12cp4h", pn, ameren_kw_mo, 0.0, 0.0, None, mi_12cp_4h))
            suite.append(("ds1_vol_cf*", pn + ameren_ds1_vol, None, 0.0, 0.0, None))
        if nd == "MEC.ALTW" and cl == "Const2.5":
            suite.append(("xcel_static_r50", np.full(8760, XCEL_A14_RET_E), xcel_a14, XCEL_A14_RATCHET, 0.0, None))
        run_tariff_suite(f"MISO {nd} | {cl} (top200=${r_xc:,.0f}/MWh)", pn, cv, mi_mefs[nd], mi_nl, suite)

    # 9. Hybrid gas-boiler displacement (90 C ERA5 & 75 C / WH sensitivity!)
    print("\n=== 9. 2025 HYBRID HP+TES vs 100% STATE GAS BOILER (0.8 MW / 8 MWh, 95% RTE, EPA 223.52 kg/MWh_th) ===")
    hyb_cases = [
        ("NYISO N.Y.C.", ny_rt["N.Y.C."], cop_nyc, ny_mefs["N.Y.C."], ny_nl, GAS_MCF["NY"],
         "coned_lt", CONED_VOL_DEL, coned_lt, 0.0),
        ("NYISO NORTH", ny_rt["NORTH"], cop_mas, ny_mefs["NORTH"], ny_nl, GAS_MCF["NY"],
         "ngrid_prim*", 0.0, np.full(12, NGRID_PRIM_IND), 0.0),
        ("NYISO WEST", ny_rt["WEST"], cop_buf, ny_mefs["WEST"], ny_nl, GAS_MCF["NY"],
         "ngrid_prim*", 0.0, np.full(12, NGRID_PRIM_IND), 0.0),
        ("MISO MEC.ALTW", mi_rt["MEC.ALTW"], cop_msp, mi_mefs["MEC.ALTW"], mi_nl, GAS_MCF["MN"],
         "xcel_r50", 0.0, xcel_a14, XCEL_A14_RATCHET),
        ("MISO MDU.BEPC", mi_rt["MDU.BEPC"], cop_msp, mi_mefs["MDU.BEPC"], mi_nl, GAS_MCF["MN"],
         "xcel_r50", 0.0, xcel_a14, XCEL_A14_RATCHET),
        ("MISO ILLINOIS", mi_rt["ILLINOIS.HUB"], cop_chi, mi_mefs["ILLINOIS.HUB"], mi_nl, GAS_MCF["IL"],
         "ds3_ncp", 0.0, ameren_kw_mo, 0.0),
        ("MISO INDIANA", mi_rt["INDIANA.HUB"], cop_ind, mi_mefs["INDIANA.HUB"], mi_nl, GAS_MCF["IN"],
         "xcel_r50", 0.0, xcel_a14, XCEL_A14_RATCHET),
    ]
    for lbl, p, cop_arr, mefs, nl_arr, mcf, tn, vol, dm, rat in hyb_cases:
        g_mwh_f = (mcf / MWH_HHV_PER_MCF) / 0.90  # $/MWh_LHV fuel -> /0.90 == $/MWh_th
        full_kw_th = 0.8 * float(cop_arr.mean()) * 1000.0
        s_gas = solve_dispatch_us(p, cop_arr, 0.0, 0.0, month_idx=mo_idx, gas_price=g_mwh_f)
        e0r = 1.0 / cop_arr
        s_base_e = solve_dispatch_us(p + vol, cop_arr, 0.8, 0.0, month_idx=mo_idx, dem_rates=dm, ratchet=rat)
        add_t, _ = make_top200_adder(nl_arr, e0r, s_base_e["dem_bill"])
        for tname, pr, dmr, rtr in ((tn, p + vol, dm, rat), ("top200_nl", p + vol + add_t, None, 0.0)):
            s1 = solve_dispatch_us(pr, cop_arr, 0.8, 8.0, month_idx=mo_idx, dem_rates=dmr, ratchet=rtr, gas_price=g_mwh_f)
            sc = score(s1, s_gas, mefs, gas_ef=GAS_EF_MWH_TH)
            gas_sh = 100.0 * (s1["g"].sum() * ETA_LHV) / 8760.0
            sv = s_gas["bill"] - s1["bill"]
            lo, hi = pb_range(sv, full_kw_th)
            print(f"  {lbl:14s} {tname:11s} (${mcf:5.2f}/Mcf): saved=${sv:10,.0f} ({100*sv/s_gas['bill']:+5.1f}%) gas={gas_sh:5.1f}% | "
                  f"AvgCI={sc['avgci'][0]:+6.1f}% CEMS={sc['cems_chg'][0]:+6.1f}% lvl={sc['cems_lvl'][0]:+6.1f}% "
                  f"NL={sc['curt_nl'][0]:+6.1f}% CP0_chg={sc['curtP0_chg'][0]:+6.1f}% | PB={lo:4.1f}-{hi:4.1f}y")

    # Also test 2024 vs 2025 NYISO DA
    print("\n--- 9b. NYISO 2024 vs 2025 DA energy-only check (Const 2.5, 0.8/8) ---")
    for z in ("NORTH", "WEST", "N.Y.C."):
        p25, p24 = ny_da[z], ny_da24[z]
        m24 = np.array([(datetime(2024, 1, 1) + timedelta(hours=i)).month - 1 for i in range(8784)], dtype=int)
        s0_25 = solve_dispatch_us(p25, 2.5, 0.8, 0.0, month_idx=mo_idx)
        s1_25 = solve_dispatch_us(p25, 2.5, 0.8, 8.0, month_idx=mo_idx)
        s0_24 = solve_dispatch_us(p24, 2.5, 0.8, 0.0, month_idx=m24)
        s1_24 = solve_dispatch_us(p24, 2.5, 0.8, 8.0, month_idx=m24)
        print(f"  {z:7s}: 2025 DA saved=${s0_25['bill']-s1_25['bill']:8,.0f} (mean ${p25.mean():.2f}) | "
              f"2024 DA saved=${s0_24['bill']-s1_24['bill']:8,.0f} (mean ${p24.mean():.2f})")

    print("\nALL SELF-CHECKS PASSED.")


if __name__ == "__main__":
    main()
