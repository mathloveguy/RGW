"""France (FR) industrial heat-pump, thermal-storage & TURPE 6/7 tariff audit (2024-2025).

Uses free, zero-auth, openly licensed public data cached in --fr (default /tmp/rgw_heat/fr):
  - Day-Ahead spot prices (FR bidding zone): Fraunhofer ISE Energy-Charts
    /price?bzn=FR (CC BY 4.0 from Bundesnetzagentur | SMARD.de; exact match to
    RTE Bilan Electrique 2025 negative-price counts: 352 hrs < EUR 0 in 2024,
    513 hrs < EUR 0 in 2025). Includes post-1-Oct-2025 15-minute SDAC intervals.
  - Hourly generation mix by fuel, Load, Residual load, and cross-border flows:
    Fraunhofer ISE Energy-Charts /public_power?country=fr and /cbpf?country=fr
    (CC BY 4.0). Note /cbpf returns GW (converted x1000 to MW; verified r=0.9866
    against /public_power Cross border electricity trading).
  - Ambient 2 m air temperature (fixed GMT+1 offset, no DST jump): Open-Meteo
    ERA5 archive (Lyon, Dunkirk, Fos-sur-Mer).
  - Published French CRE HTA 5-class pointe fixe tariffs (CU & LU, nationally
    uniform across Enedis and ELDs under perequation tarifaire):
      * TURPE 6 Aug 2024 (CRE 2024-122, eff. 1 Aug 2024 - 31 Jan 2025; CU
        verbatim, LU scaled 1/1.077 from Feb 2025 check against Legifrance snippet
        32.0/28.9/17.2/14.10/13.17 EUR/kW-yr).
      * TURPE 6 Feb 2025 (CRE 2025-08, eff. 1 Feb - 31 Jul 2025, +7.7% CRCP):
        verbatim from SRD Energies official grid.
      * TURPE 7 Aug 2025 (CRE 2025-78, eff. 1 Aug 2025): verbatim from SRD
        Energies, cross-checked against CRE/RTE snippets.
    Exact CRE annual withdrawal formula (0 <= P_1 <= ... <= P_5):
        CS = b_1 * P_1 + sum_{i=2..5} b_i * (P_i - P_{i-1}) + sum_{i=1..5} c_i * E_i
    Note: 0.8-1.6 MW_e sites connect in HTA (>250 kVA up to ~10-12 MW), not HTB.
  - French electricity excise (accise sur l'electricite, ex-TICFE, >250 kVA):
    impots.gouv.fr 2025 schedule: EUR 20.50/MWh (Jan), EUR 22.50/MWh (Feb-Jul),
    EUR 25.79/MWh (Aug-Dec), day-weighted mean EUR 23.71/MWh (23.7092).
    Electro-intensive reduced sensitivity: EUR 0.50/MWh.
  - French natural gas boiler baseline (2025):
      * PEG 2025 annual spot mean: EUR 35.50/MWh PCS (HHV), SDES/MTES.
      * Accise gaz (ex-TICGN, EUR/MWh PCS): EUR 17.16 (Jan-Jul), EUR 15.43
        (Aug-Dec), day-weighted mean EUR 16.435/MWh PCS (impots.gouv.fr).
      * Indicative ATRD T4 industrial grid toll: EUR 4.50/MWh PCS (GRDF T4
        EUR 1.18/MWh variable + EUR 21,706/yr fixed amortized over 10.80 GWh_PCS/yr
        [= 9.73 GWh_PCI/yr * 1.11] ~ EUR 3.19/MWh_PCS, rounded up for transport/
        metering margin; sensitivity band EUR 55-85/MWh_th covers >20 MW_th EU ETS
        sites and T3 sites).
      * PCS -> PCI (LHV): x 1.11 => EUR 62.64/MWh PCI => EUR 69.60/MWh_th at
        eta_LHV = 0.90; EF = 201.6 / 0.90 = 224.0 kg CO2/MWh_th (1,962.2 tCO2/yr).

Every dispatch enforces:
  - Exact heat-service balance (< 1e-6) and cyclic TES closure s_T = s_0 (< 1e-6),
  - Zero simultaneous charge/discharge (max(min(c, d)) < 1e-6) via no-discharge
    guard on non-positive effective prices + exact lazy HiGHS MILP cross-check,
  - Weak-duality optimality certificate (storage.certify, gap < 1e-5),
  - Direct independent tariff re-billing using the original CRE incremental
    formula (|rebill - LP| < EUR 1.00/yr).

Run from repo root:
  python3 projects/industrial-heat/marginal/fr_dispatch.py --fr /tmp/rgw_heat/fr
"""
import argparse
import hashlib
import json
import os
import ssl
import sys
import urllib.request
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

PARIS = ZoneInfo("Europe/Paris")

# --- Verbatim CRE TURPE 6 & TURPE 7 HTA 5-class pointe fixe tariffs ---
# Classes: 0=Pointe, 1=HPH, 2=HCH, 3=HPB, 4=HCB
# b_i in EUR/kW-yr -> EUR/MW-yr (*1000); c_i in cEUR/kWh -> EUR/MWh (*10)
CLASS_NAMES = ("Pointe", "HPH", "HCH", "HPB", "HCB")

# TURPE 6 Aug 2024 (CRE 2024-122, eff. 1 Aug 2024 - 31 Jan 2025)
T6_24_CU_B = np.array([13.12, 13.12, 13.12, 13.12, 13.12]) * 1000.0
T6_24_CU_C = np.array([6.28, 4.50, 2.63, 0.76, 0.50]) * 10.0
# CRE 2024-122 LU b_i verified from Legifrance snippet (32.0/28.9/17.2/14.10/13.17);
# c_i scaled 1/1.077 from verbatim Feb 2025 CRE 2025-08 schedule (for 1-month Jan 2025 blend only).
T6_24_LU_B = np.array([32.00, 28.90, 17.20, 14.10, 13.17]) * 1000.0
T6_24_LU_C = np.array([3.16, 2.41, 1.83, 0.70, 0.53]) * 10.0 / 1.077

# TURPE 6 Feb 2025 (CRE 2025-08, eff. 1 Feb - 31 Jul 2025, +7.7% CRCP; verbatim SRD Energies)
T6_25_CU_B = np.array([14.13, 14.13, 14.13, 14.13, 14.13]) * 1000.0
T6_25_CU_C = np.array([6.76, 4.84, 2.83, 0.82, 0.54]) * 10.0
T6_25_LU_B = np.array([34.48, 31.12, 18.61, 15.18, 14.19]) * 1000.0
T6_25_LU_C = np.array([3.16, 2.41, 1.83, 0.70, 0.53]) * 10.0

# TURPE 7 Aug 2025 (CRE 2025-78, eff. 1 Aug 2025; verbatim SRD Energies, cross-checked CRE/RTE)
T7_CU_B = np.array([14.41, 14.41, 14.41, 12.55, 11.22]) * 1000.0
T7_CU_C = np.array([5.74, 4.23, 1.99, 1.01, 0.69]) * 10.0
T7_LU_B = np.array([35.33, 32.30, 20.39, 14.33, 11.56]) * 1000.0
T7_LU_C = np.array([2.65, 2.10, 1.47, 0.92, 0.68]) * 10.0


def marginal_power_weights(b_mw):
    """Exact telescopic weights w_i >= 0 for b_0*P_0 + sum_{i>=1} b_i*(P_i - P_{i-1})."""
    b = np.asarray(b_mw, float)
    assert np.all(np.diff(b) <= 1e-9), f"b_i must be non-increasing for linear reformulation: {b}"
    w = np.empty_like(b)
    w[:-1] = b[:-1] - b[1:]
    w[-1] = b[-1]
    return w


# 2025 French electricity excise (accise, ex-TICFE, >250 kVA industrial standard, EUR/MWh)
def accise_elec_2025(dt_loc):
    if dt_loc.month == 1:
        return 20.50
    if 2 <= dt_loc.month <= 7:
        return 22.50
    return 25.79


ACCISE_EI = 0.50  # Electro-intensive reduced rate sensitivity (EUR/MWh)

# Direct combustion emission factors (kg CO2/MWh_el net), matching SPAIN_61TD.md EU convention
EF_FR = {
    "Fossil gas": 370.0,
    "Fossil hard coal": 950.0,
    "Fossil oil": 700.0,
    "Waste": 300.0,
}

# French 2025 natural gas boiler baseline (PCS -> PCI x1.11, eta_LHV = 0.90)
PCS_TO_PCI = 1.11
GAS_EFF = 0.90
GAS_EF_FUEL_HI = 201.6  # kg CO2/MWh_Hi (PCI), matching DE_STROMNEV.md / SPAIN_61TD.md
GAS_EF_TH = GAS_EF_FUEL_HI / GAS_EFF  # 224.0 kg CO2/MWh_th
GAS_PEG_PCS = 35.50     # EUR/MWh PCS (SDES/MTES 2025 annual spot mean)
GAS_TICGN_PCS = (212.0 * 17.16 + 153.0 * 15.43) / 365.0  # 16.4348 EUR/MWh PCS (2025 day-weighted)
GAS_TOLL_PCS = 4.50     # EUR/MWh PCS indicative industrial ATRD T4 + transport margin
GAS_PRICE_PCS = GAS_PEG_PCS + GAS_TICGN_PCS + GAS_TOLL_PCS  # 56.435 EUR/MWh PCS
GAS_PRICE_PCI = GAS_PRICE_PCS * PCS_TO_PCI                  # 62.643 EUR/MWh PCI
GAS_PRICE_TH = GAS_PRICE_PCI / GAS_EFF                      # 69.603 EUR/MWh_th

# RTE Bilan Electrique 2025 official curtailed renewable volume (1.6 TWh solar + 1.3 TWh wind)
RTE_CURT_2025_MWH = 3_000_000.0

# CAPEX & CRF matching caiso_economics.py / ercot_dispatch.py / de_dispatch.py / es_dispatch.py
HP_CAPEX_TIERS = (350_000.0, 550_000.0, 1_120_000.0)  # EUR/MW_th low/mid/high
TES_CAPEX_PER_MWH = 50_000.0  # EUR/MWh_th
WACC, LIFE = 0.07, 15
CRF = WACC * (1.0 + WACC) ** LIFE / ((1.0 + WACC) ** LIFE - 1.0)

ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RETENTION = 0.999  # 0.1%/h standing loss (~2.37%/day)

GEN_KEYS = [
    "Nuclear", "Fossil gas", "Fossil hard coal", "Fossil oil", "Waste",
    "Biomass", "Hydro Run-of-River", "Hydro water reservoir",
    "Hydro pumped storage", "Hydro pumped storage consumption",
    "Wind offshore", "Wind onshore", "Solar",
]
BORDERS = ["Belgium", "Germany", "Italy", "Spain", "Switzerland", "United Kingdom"]


def sha256_prefix(path, n=12):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def fetch_inputs(fr_dir):
    """Download public zero-auth datasets into fr_dir if missing."""
    os.makedirs(fr_dir, exist_ok=True)
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ctx = ssl.create_default_context()
    urls = [
        ("ec_price_fr_2024.json", "https://api.energy-charts.info/price?bzn=FR&start=2023-12-31T22:00Z&end=2025-01-01T01:00Z"),
        ("ec_price_fr_2025.json", "https://api.energy-charts.info/price?bzn=FR&start=2024-12-31T22:00Z&end=2026-01-01T01:00Z"),
        ("ec_pp_fr_2024.json", "https://api.energy-charts.info/public_power?country=fr&start=2023-12-31T22:00Z&end=2025-01-01T01:00Z"),
        ("ec_pp_fr_2025.json", "https://api.energy-charts.info/public_power?country=fr&start=2024-12-31T22:00Z&end=2026-01-01T01:00Z"),
        ("ec_cbpf_fr_2025.json", "https://api.energy-charts.info/cbpf?country=fr&start=2024-12-31T22:00Z&end=2026-01-01T01:00Z"),
        ("era5_fr_lyon_2024_2025.json", "https://archive-api.open-meteo.com/v1/archive?latitude=45.764&longitude=4.836&start_date=2024-01-01&end_date=2025-12-31&hourly=temperature_2m&timezone=Europe%2FParis"),
        ("era5_fr_dunkirk_2024_2025.json", "https://archive-api.open-meteo.com/v1/archive?latitude=51.034&longitude=2.377&start_date=2024-01-01&end_date=2025-12-31&hourly=temperature_2m&timezone=Europe%2FParis"),
        ("era5_fr_fos_2024_2025.json", "https://archive-api.open-meteo.com/v1/archive?latitude=43.438&longitude=4.946&start_date=2024-01-01&end_date=2025-12-31&hourly=temperature_2m&timezone=Europe%2FParis"),
    ]
    for fn, url in urls:
        p = os.path.join(fr_dir, fn)
        if os.path.exists(p):
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "RGW-research/1.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
            b = r.read()
        with open(p, "wb") as f:
            f.write(b)
        print(f"Fetched {fn}: {len(b)} bytes, sha256={sha256_prefix(p)}")


def turpe_class(dt_local, mode="trad"):
    """Return 0-indexed HTA class (0=Pointe, 1=HPH, 2=HCH, 3=HPB, 4=HCB).

    Saison Haute: Nov 1 - Mar 31; Saison Basse: Apr 1 - Oct 31.
    Pointe fixe: Dec-Feb, Mon-Sat, 09:00-11:00 and 18:00-20:00 (2h morning + 2h evening).
    Sundays: full-day off-peak (HCH in winter, HCB in summer).
      - 'trad': traditional 8h night off-peak Mon-Sat (22:00-06:00).
      - 'solar_3h': CRE TURPE 7 actual 3h solar HC shift in Apr-Oct:
        5h night (01:00-06:00) + 3h solar (13:00-16:00).
      - 'solar_all': broad solar counterfactual in Apr-Oct: 22:00-06:00 + 10:00-17:00 -> HCB.
    """
    m, h, wd = dt_local.month, dt_local.hour, dt_local.weekday()
    high = m in (11, 12, 1, 2, 3)
    if wd == 6:  # Sunday all-day HC
        return 2 if high else 4
    if m in (12, 1, 2) and h in (9, 10, 18, 19):
        return 0  # Pointe fixe
    if high:
        hc = (h >= 22) or (h < 6)
        return 2 if hc else 1
    if mode == "trad":
        hc = (h >= 22) or (h < 6)
    elif mode == "solar_3h":
        hc = (1 <= h < 6) or (13 <= h < 16)
    elif mode == "solar_all":
        hc = (h >= 22) or (h < 6) or (10 <= h < 17)
    else:
        raise ValueError(mode)
    return 4 if hc else 3


def lorenz_cop(t_air_c, t_sink_c=90.0, eta_l=0.50, pinch_sink=5.0, pinch_src=5.0):
    t_air_c = np.asarray(t_air_c, float)
    t_h = (t_sink_c + pinch_sink) + 273.15
    t_c = (t_air_c - pinch_src) + 273.15
    return eta_l * t_h / np.maximum(t_h - t_c, 1.0)


def load_year(fr_dir, year):
    p_path = os.path.join(fr_dir, f"ec_price_fr_{year}.json")
    pp_path = os.path.join(fr_dir, f"ec_pp_fr_{year}.json")
    p_raw = json.load(open(p_path))
    pp_raw = json.load(open(pp_path))

    pts = np.array(p_raw["unix_seconds"], dtype=np.int64)
    ppr = np.array([np.nan if v is None else float(v) for v in p_raw["price"]])
    q_map = {}
    hb = {}
    for t, v in zip(pts, ppr):
        dt_utc = datetime.fromtimestamp(int(t), timezone.utc)
        dt_loc = dt_utc.astimezone(PARIS)
        if np.isfinite(v):
            q_map[dt_utc] = float(v)
        if dt_loc.year == year:
            hk = (int(t) // 3600) * 3600
            hb.setdefault(hk, []).append(float(v))

    exp_h = 8784 if year == 2024 else 8760
    uh = np.array(sorted(hb.keys()), dtype=np.int64)
    assert len(uh) == exp_h, f"{year}: got {len(uh)} hours, expected {exp_h}"
    price = np.array([float(np.mean(hb[int(h)])) for h in uh])
    assert np.all(np.isfinite(price)), f"{year}: NaN price found"

    dt_utc = [datetime.fromtimestamp(int(h), timezone.utc) for h in uh]
    dt_loc = [d.astimezone(PARIS) for d in dt_utc]

    # Verify DST day lengths in Europe/Paris
    day_counts = {}
    for d in dt_loc:
        day_counts[d.strftime("%Y-%m-%d")] = day_counts.get(d.strftime("%Y-%m-%d"), 0) + 1
    if year == 2025:
        assert day_counts["2025-03-30"] == 23 and day_counts["2025-10-26"] == 25
    elif year == 2024:
        assert day_counts["2024-03-31"] == 23 and day_counts["2024-10-27"] == 25

    ts_pp = np.array(pp_raw["unix_seconds"], dtype=np.int64)
    pos = {}
    for i, t in enumerate(ts_pp):
        pos.setdefault((int(t) // 3600) * 3600, []).append(i)
    pmap = {x["name"]: np.array([np.nan if v is None else float(v) for v in x["data"]])
            for x in pp_raw["production_types"]}

    def ser(name):
        if name not in pmap:
            return np.zeros(len(uh))
        a = pmap[name]
        out = np.full(len(uh), np.nan)
        for j, h in enumerate(uh):
            idxs = pos.get(int(h))
            if idxs:
                vals = a[idxs]
                if np.any(np.isfinite(vals)):
                    out[j] = float(np.nanmean(vals))
        return out

    gen = {k: ser(k) for k in GEN_KEYS}
    load = ser("Load")
    xb = ser("Cross border electricity trading")
    valid = np.isfinite(load) & np.isfinite(gen["Nuclear"]) & np.isfinite(gen["Fossil gas"])
    # Fill NaN within sums only on invalid rows (masked out of regressions)
    g0 = {k: np.where(np.isfinite(v), v, 0.0) for k, v in gen.items()}
    tot_gen = sum(g0[k] for k in GEN_KEYS)
    co2_rate = sum(g0[k] * ef for k, ef in EF_FR.items())  # kg/h
    fos = sum(g0[k] for k in EF_FR)
    vre = g0["Wind onshore"] + g0["Wind offshore"] + g0["Solar"]
    nl = load - vre
    gv = tot_gen - vre
    hyd_flex = g0["Hydro water reservoir"] + g0["Hydro pumped storage"] + g0["Hydro pumped storage consumption"]

    # Optional border-by-border flows (2025 only)
    cbpf = None
    cb_sha = None
    cb_path = os.path.join(fr_dir, f"ec_cbpf_fr_{year}.json")
    if os.path.exists(cb_path):
        cb_raw = json.load(open(cb_path))
        cts = np.array(cb_raw["unix_seconds"], dtype=np.int64)
        cpos = {}
        for i, t in enumerate(cts):
            cpos.setdefault((int(t) // 3600) * 3600, []).append(i)
        cbpf = {}
        for x in cb_raw["countries"]:
            # Energy-Charts /cbpf reports GW (verified against /public_power MW: r=0.9866)
            a = np.array([np.nan if v is None else float(v) * 1000.0 for v in x["data"]])
            cbpf[x["name"]] = np.array([
                float(np.nanmean(a[cpos[int(h)]])) if (int(h) in cpos and np.any(np.isfinite(a[cpos[int(h)]]))) else np.nan
                for h in uh
            ])
        cb_sha = sha256_prefix(cb_path)

    return dict(
        year=year, uh=uh, dt_utc=dt_utc, dt_loc=dt_loc, price=price,
        gen=g0, tot_gen=tot_gen, load=load, xb=xb, co2_rate=co2_rate,
        fos=fos, vre=vre, nl=nl, gv=gv, hyd_flex=hyd_flex, valid=valid,
        cbpf=cbpf, q_map=q_map, p_sha=sha256_prefix(p_path),
        pp_sha=sha256_prefix(pp_path), cb_sha=cb_sha,
        license=p_raw.get("license_info", ""),
    )


def load_era5_city(fr_dir, city):
    p = os.path.join(fr_dir, f"era5_fr_{city}_2024_2025.json")
    d = json.load(open(p))
    # Open-Meteo archive returns fixed UTC offset (GMT+1, no DST jump).
    fixed_tz = timezone(timedelta(seconds=int(d["utc_offset_seconds"])))
    times, temps = d["hourly"]["time"], d["hourly"]["temperature_2m"]
    assert len(times) == len(set(times)), f"{city}: duplicate timestamps"
    umap = {}
    for ts, temp in zip(times, temps):
        dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=fixed_tz).astimezone(timezone.utc)
        umap[int(dt.timestamp())] = float(temp)
    return umap, sha256_prefix(p)


def fit_ols_slope(x, y):
    xm, ym = x - x.mean(), y - y.mean()
    denom = float(xm @ xm)
    return float((xm @ ym) / denom) if denom > 1e-12 else 0.0


def build_mefs(data, shift_h=0):
    """Build empirical OLS-with-intercept MEFs (kg CO2/MWh_el) with nuclear/hydro/gas/XB split."""
    price = data["price"]
    T = len(price)
    if shift_h != 0:
        valid = np.roll(data["valid"], shift_h)
        co2_rate = np.roll(data["co2_rate"], shift_h)
        fos = np.roll(data["fos"], shift_h)
        nl = np.roll(data["nl"], shift_h)
        gv = np.roll(data["gv"], shift_h)
        tot_gen = np.roll(data["tot_gen"], shift_h)
        nuc = np.roll(data["gen"]["Nuclear"], shift_h)
        hyd = np.roll(data["hyd_flex"], shift_h)
        gas = np.roll(data["gen"]["Fossil gas"], shift_h)
        coal = np.roll(data["gen"]["Fossil hard coal"], shift_h)
        oil = np.roll(data["gen"]["Fossil oil"], shift_h)
        xb = np.roll(data["xb"], shift_h)
    else:
        valid, co2_rate, fos, nl, gv, tot_gen = (
            data["valid"], data["co2_rate"], data["fos"], data["nl"], data["gv"], data["tot_gen"]
        )
        nuc, hyd, gas = data["gen"]["Nuclear"], data["hyd_flex"], data["gen"]["Fossil gas"]
        coal, oil, xb = data["gen"]["Fossil hard coal"], data["gen"]["Fossil oil"], data["xb"]

    avg_ci = float(co2_rate[valid].sum() / tot_gen[valid].sum())
    ok = valid[1:] & valid[:-1] & np.isfinite(xb[1:]) & np.isfinite(xb[:-1])
    dco2 = np.diff(co2_rate)[ok]
    dfos = np.diff(fos)[ok]
    dnl = np.diff(nl)[ok]
    dgv = np.diff(gv)[ok]
    dnuc = np.diff(nuc)[ok]
    dhyd = np.diff(hyd)[ok]
    dgas = np.diff(gas)[ok]
    dcoal = np.diff(coal)[ok]
    doil = np.diff(oil)[ok]
    dxb = np.diff(xb)[ok]
    dp = price[1:][ok]

    bins = [
        ("<= 0", lambda x: x <= 0.0),
        ("(0, 20]", lambda x: (x > 0.0) & (x <= 20.0)),
        ("(20, 50]", lambda x: (x > 20.0) & (x <= 50.0)),
        ("(50, 80]", lambda x: (x > 50.0) & (x <= 80.0)),
        ("(80, 120]", lambda x: (x > 80.0) & (x <= 120.0)),
        ("> 120", lambda x: x > 120.0),
    ]
    bin_rows = []
    foss_pb = np.zeros(T)
    nl_pb = np.zeros(T)
    gv_pb = np.zeros(T)
    xb_pb = np.zeros(T)
    for lbl, fn in bins:
        md, ml = fn(dp), fn(price)
        s_fos = fit_ols_slope(dfos[md], dco2[md]) if md.sum() >= 20 else avg_ci
        s_nl = fit_ols_slope(dnl[md], dco2[md]) if md.sum() >= 20 else avg_ci
        s_gv = fit_ols_slope(dgv[md], dco2[md]) if md.sum() >= 20 else avg_ci
        s_xb = fit_ols_slope(dnl[md], dxb[md]) if md.sum() >= 20 else 0.0
        foss_pb[ml] = s_fos
        nl_pb[ml] = s_nl
        gv_pb[ml] = s_gv
        xb_pb[ml] = s_xb
        bin_rows.append(dict(
            label=lbl, n=int(md.sum()), s_fos=s_fos, s_nl=s_nl, s_gv=s_gv,
            dnuc=fit_ols_slope(dnl[md], dnuc[md]) if md.sum() >= 20 else 0.0,
            dhyd=fit_ols_slope(dnl[md], dhyd[md]) if md.sum() >= 20 else 0.0,
            dgas=fit_ols_slope(dnl[md], dgas[md]) if md.sum() >= 20 else 0.0,
            dcoal=fit_ols_slope(dnl[md], dcoal[md]) if md.sum() >= 20 else 0.0,
            doil=fit_ols_slope(dnl[md], doil[md]) if md.sum() >= 20 else 0.0,
            dxb=s_xb,
        ))

    # Monthly OLS bins (seasonal confounding robustness)
    months = np.array([d.month for d in data["dt_loc"]])
    mm_d = months[1:][ok]
    nl_mo = np.zeros(T)
    fos_mo = np.zeros(T)
    for mo in range(1, 13):
        md, ml = mm_d == mo, months == mo
        nl_mo[ml] = fit_ols_slope(dnl[md], dco2[md]) if md.sum() >= 20 else avg_ci
        fos_mo[ml] = fit_ols_slope(dfos[md], dco2[md]) if md.sum() >= 20 else 400.0

    curt_le0 = price <= 0.0
    curt_lt0 = price < 0.0
    curt_le10 = price <= 10.0

    mefs = dict(
        AvgCI=np.full(T, avg_ci),
        Foss=foss_pb.copy(),
        CurtFoss=np.where(curt_le0, 0.0, foss_pb),
        CurtNL=np.where(curt_le0, 0.0, nl_pb),
        CurtGV=np.where(curt_le0, 0.0, gv_pb),
        NL_raw=nl_pb.copy(),
        CCGT_flat=np.where(curt_le0, 0.0, 370.0),
        CurtNL_lt0=np.where(curt_lt0, 0.0, nl_pb),
        CurtNL_le10=np.where(curt_le10, 0.0, nl_pb),
        CurtNL_mo12=np.where(curt_le0, 0.0, nl_mo),
        CurtFoss_mo12=np.where(curt_le0, 0.0, fos_mo),
        # Cross-border export-substitution stress tests:
        # positive dXB/dNL means +1 MW FR load reduces FR exports by dXB/dNL MW.
        # XB200_pos: 200 kg/MWh on reduced exports ONLY in P_FR > 0 (neighbor fossil, P<=0 still curtailed).
        # XB400_all: 400 kg/MWh on reduced exports in ALL hours incl. P_FR <= 0 (extreme upper bound).
        CurtNL_XB200=np.where(curt_le0, 0.0, nl_pb + 200.0 * np.maximum(0.0, xb_pb)),
        NL_XB400_all=nl_pb + 400.0 * np.maximum(0.0, xb_pb),
    )
    return mefs, bin_rows, avg_ci, int(valid.sum())


def rebill_turpe(e, g, lin_price, gas_price, classes=None, b_mw=None,
                 flat_power=False, exempt_neg_mask=None,
                 scarcity_mask=None, scarcity_rate_mw=0.0):
    """Independent direct re-billing using original CRE incremental formula."""
    bill = fsum(lin_price * e) + fsum(np.full(len(e), gas_price) * g)
    pc = np.zeros(5)
    if (classes is not None) and (b_mw is not None):
        for p in range(5):
            msk = classes == p
            if exempt_neg_mask is not None:
                msk = msk & (~exempt_neg_mask)
            pc[p] = float(e[msk].max()) if np.any(msk) else 0.0
        if flat_power:
            pc[:] = float(pc.max())
        else:
            for p in range(1, 5):
                pc[p] = max(pc[p], pc[p - 1])
        # Original CRE formula: b_1*P_1 + sum_{i=2..5} b_i*(P_i - P_{i-1})
        cs_pow = b_mw[0] * pc[0] + fsum(b_mw[i] * (pc[i] - pc[i - 1]) for i in range(1, 5))
        bill += cs_pow
    p_sc = 0.0
    if (scarcity_mask is not None) and (scarcity_rate_mw > 0.0):
        p_sc = float(e[scarcity_mask].max()) if np.any(scarcity_mask) else 0.0
        bill += scarcity_rate_mw * p_sc
    return bill, pc, p_sc


def solve_french_lp(plant, lin_price, classes=None, b_mw=None,
                    flat_power=False, exempt_neg_mask=None,
                    scarcity_mask=None, scarcity_rate_mw=0.0,
                    no_dis_mask=None):
    """Exact certified HiGHS LP for France TURPE 6/7 HTA 5-class & counterfactuals."""
    T = len(lin_price)
    m = Model(plant, T)
    bl = m.blocks
    n_base = 5 * T
    has_pow = (classes is not None) and (b_mw is not None)
    has_sc = (scarcity_mask is not None) and (scarcity_rate_mw > 0.0)
    n_extra = (5 if has_pow else 0) + (1 if has_sc else 0)
    n_var = n_base + n_extra

    lb = np.r_[m.lb, np.zeros(n_extra)]
    ub = np.r_[m.ub, np.full(n_extra, max(plant.import_cap * 1.1, 1.0))]
    ub[bl["d"]] = np.minimum(ub[bl["d"]], plant.demand)
    if no_dis_mask is not None:
        ub[bl["d"][no_dis_mask]] = 0.0

    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price
    cvec[bl["g"]] = plant.gas_price
    if has_pow:
        w = marginal_power_weights(b_mw)
        cvec[n_base:n_base + 5] = w
    if has_sc:
        idx_sc = n_base + (5 if has_pow else 0)
        cvec[idx_sc] = scarcity_rate_mw

    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsr()
    b_eq = m.b

    r_ub, c_ub, v_ub = [], [], []
    row_ptr = 0
    if has_pow:
        for t in range(T):
            if exempt_neg_mask is not None and exempt_neg_mask[t]:
                continue
            p = int(classes[t])
            r_ub.extend([row_ptr, row_ptr])
            c_ub.extend([int(bl["e"][t]), n_base + p])
            v_ub.extend([1.0, -1.0])
            row_ptr += 1
        for p in range(4):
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
        idx_sc = n_base + (5 if has_pow else 0)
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
    hb = float(np.max(np.abs(m.cop * e + plant.gas_eff * g - c_arr + d_arr - plant.demand)))
    assert hb < 1e-6, f"Heat balance residual {hb}"
    sb = float(np.max(np.abs(s_arr - plant.retention * np.roll(s_arr, 1) - plant.eta_c * c_arr + d_arr / plant.eta_d)))
    assert sb < 1e-6, f"Storage balance residual {sb}"

    rebill, pc, p_sc = rebill_turpe(
        e, g, lin_price, plant.gas_price, classes=classes, b_mw=b_mw,
        flat_power=flat_power, exempt_neg_mask=exempt_neg_mask,
        scarcity_mask=scarcity_mask, scarcity_rate_mw=scarcity_rate_mw,
    )
    abs_err = abs(rebill - cert["primal"])
    assert abs_err < 1.0, f"Re-bill mismatch: EUR {rebill:.4f} vs LP EUR {cert['primal']:.4f} (diff={abs_err:.4f})"

    return dict(
        cost=float(cert["primal"]), rebill=rebill, abs_err=abs_err,
        gap=float(cert["gap"]), max_sim=max_sim, hb=hb, sb=sb,
        e=e, g=g, c=c_arr, d=d_arr, s=s_arr, pc=pc, p_sc=p_sc,
        elec_mwh=float(e.sum()), gas_mwh=float(g.sum()),
        peak_mw=float(e.max()), stored_mwh=float(c_arr.sum()),
    )


def solve_milp_check(plant, lin_price, classes=None, b_mw=None, exempt_neg_mask=None):
    """Exact HiGHS MILP forbidding simultaneous charge/discharge on lin_price <= 0 hours."""
    T = len(lin_price)
    m = Model(plant, T)
    bl = m.blocks
    neg = np.where(lin_price <= 0.0)[0]
    n_bin = len(neg)
    has_pow = (classes is not None) and (b_mw is not None)
    n_pow = 5 if has_pow else 0
    n_var = 5 * T + n_pow + n_bin
    cvec = np.zeros(n_var)
    cvec[bl["e"]] = lin_price
    cvec[bl["g"]] = plant.gas_price
    if has_pow:
        cvec[5 * T:5 * T + 5] = marginal_power_weights(b_mw)
    lb = np.r_[m.lb, np.zeros(n_pow + n_bin)]
    ub = np.r_[m.ub, np.full(n_pow, max(plant.import_cap * 1.1, 1.0)), np.ones(n_bin)]
    integ = np.r_[np.zeros(5 * T + n_pow), np.ones(n_bin)]
    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsc()
    M_val = max(plant.charge, plant.discharge)
    rr, cc, vv, bup = [], [], [], []
    row = 0
    if has_pow:
        for t in range(T):
            if exempt_neg_mask is not None and exempt_neg_mask[t]:
                continue
            p = int(classes[t])
            rr.extend([row, row]); cc.extend([int(bl["e"][t]), 5 * T + p]); vv.extend([1.0, -1.0]); bup.append(0.0); row += 1
        for p in range(4):
            rr.extend([row, row]); cc.extend([5 * T + p, 5 * T + p + 1]); vv.extend([1.0, -1.0]); bup.append(0.0); row += 1
    for k, t in enumerate(neg):
        zk = 5 * T + n_pow + k
        rr.extend([row, row]); cc.extend([int(bl["c"][t]), zk]); vv.extend([1.0, -M_val]); bup.append(0.0); row += 1
        rr.extend([row, row]); cc.extend([int(bl["d"][t]), zk]); vv.extend([1.0, M_val]); bup.append(M_val); row += 1
    constraints = [LinearConstraint(A_eq, m.b, m.b)]
    if row > 0:
        A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsc()
        constraints.append(LinearConstraint(A_ub, -np.inf, np.array(bup)))
    res = milp(c=cvec, integrality=integ, bounds=Bounds(lb, ub), constraints=constraints,
               options={"mip_rel_gap": 1e-7})
    if not res.success:
        raise RuntimeError(f"MILP failed: {res.message}")
    c_arr, d_arr = res.x[bl["c"]], res.x[bl["d"]]
    return float(res.fun), float(np.max(np.minimum(c_arr, d_arr))), n_bin, float(d_arr[neg].sum())


def score_co2(res, mefs, gas_ef_fuel=GAS_EF_FUEL_HI):
    return {k: (fsum(rate * res["e"]) + gas_ef_fuel * res["g"].sum()) / 1000.0 for k, rate in mefs.items()}


def turpe_net_fee(base_e, classes, b_mw, c_mwh):
    """Exact net TURPE fee (EUR/yr ex-accise) on a baseline consumption vector."""
    pc = np.array([base_e[classes == p].max() if np.any(classes == p) else 0.0 for p in range(5)])
    for p in range(1, 5):
        pc[p] = max(pc[p], pc[p - 1])
    cs_pow = b_mw[0] * pc[0] + fsum(b_mw[i] * (pc[i] - pc[i - 1]) for i in range(1, 5))
    return fsum(c_mwh[classes] * base_e) + cs_pow, pc


def make_tariff_args(kind, data, cls_trad, cls_sol3, cls_sola, nl_sc_mask, rev_ref_net, base_e,
                     acc_std, extra_adder=0.0):
    spot = data["price"] + extra_adder
    months = np.array([d.month for d in data["dt_loc"]])
    neg_spot = data["price"] <= 0.0

    def blend_arrays(ver):
        c_out = np.zeros(len(spot))
        b_use = T7_LU_B if ver == "lu" else T7_CU_B
        # Monthly volumetric rates (Jan T6_24, Feb-Jul T6_25, Aug-Dec T7)
        if ver == "lu":
            c24, c25, c7 = T6_24_LU_C, T6_25_LU_C, T7_LU_C
            b24, b25, b7 = T6_24_LU_B, T6_25_LU_B, T7_LU_B
        else:
            c24, c25, c7 = T6_24_CU_C, T6_25_CU_C, T7_CU_C
            b24, b25, b7 = T6_24_CU_B, T6_25_CU_B, T7_CU_B
        m1 = months == 1
        m27 = (months >= 2) & (months <= 7)
        m812 = months >= 8
        c_out[m1] = c24[cls_trad[m1]]
        c_out[m27] = c25[cls_trad[m27]]
        c_out[m812] = c7[cls_trad[m812]]
        # Day-weighted annual subscribed power rate (31/365, 181/365, 153/365)
        days = np.array([31.0, 181.0, 153.0]) if len(spot) == 8760 else np.array([31.0, 182.0, 153.0])
        dw = days / days.sum()
        b_blend = dw[0] * b24 + dw[1] * b25 + dw[2] * b7
        return b_blend, c_out

    if kind == "spot":
        lp = spot.copy()
        return dict(lin_price=lp, no_dis_mask=(lp <= 0.0))
    if kind == "spot_accise":
        lp = spot + acc_std
        return dict(lin_price=lp, no_dis_mask=(lp <= 0.0))
    if kind == "spot_ei":
        lp = spot + ACCISE_EI
        return dict(lin_price=lp, no_dis_mask=(lp <= 0.0))
    if kind == "turpe6_cu":
        lp = spot + T6_25_CU_C[cls_trad] + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=T6_25_CU_B, no_dis_mask=(lp <= 0.0))
    if kind == "turpe6_lu":
        lp = spot + T6_25_LU_C[cls_trad] + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=T6_25_LU_B, no_dis_mask=(lp <= 0.0))
    if kind == "turpe7_cu":
        lp = spot + T7_CU_C[cls_trad] + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=T7_CU_B, no_dis_mask=(lp <= 0.0))
    if kind == "turpe7_lu":
        lp = spot + T7_LU_C[cls_trad] + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=T7_LU_B, no_dis_mask=(lp <= 0.0))
    if kind == "turpe7_lu_flat":
        lp = spot + T7_LU_C[cls_trad] + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=T7_LU_B, flat_power=True, no_dis_mask=(lp <= 0.0))
    if kind == "turpe7_lu_ei":
        lp = spot + T7_LU_C[cls_trad] + ACCISE_EI
        return dict(lin_price=lp, classes=cls_trad, b_mw=T7_LU_B, no_dis_mask=(lp <= 0.0))
    if kind == "turpe7_cu_ei":
        lp = spot + T7_CU_C[cls_trad] + ACCISE_EI
        return dict(lin_price=lp, classes=cls_trad, b_mw=T7_CU_B, no_dis_mask=(lp <= 0.0))
    if kind == "turpe25_blend_cu":
        bb, cc = blend_arrays("cu")
        lp = spot + cc + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=bb, no_dis_mask=(lp <= 0.0))
    if kind == "turpe25_blend_lu":
        bb, cc = blend_arrays("lu")
        lp = spot + cc + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=bb, no_dis_mask=(lp <= 0.0))
    if kind == "t7_lu_neg_exempt":
        net_c = np.where(neg_spot, 0.0, T7_LU_C[cls_trad])
        lp = spot + net_c + acc_std
        return dict(lin_price=lp, classes=cls_trad, b_mw=T7_LU_B,
                    exempt_neg_mask=neg_spot, no_dis_mask=(lp <= 0.0))
    if kind == "t7_lu_ei_neg_ex":
        net_c = np.where(neg_spot, 0.0, T7_LU_C[cls_trad])
        lp = spot + net_c + ACCISE_EI
        return dict(lin_price=lp, classes=cls_trad, b_mw=T7_LU_B,
                    exempt_neg_mask=neg_spot, no_dis_mask=(lp <= 0.0))
    if kind == "t7_lu_solar3h":
        raw_net, _ = turpe_net_fee(base_e, cls_sol3, T7_LU_B, T7_LU_C)
        scale = rev_ref_net / max(raw_net, 1e-6)
        lp = spot + T7_LU_C[cls_sol3] * scale + acc_std
        return dict(lin_price=lp, classes=cls_sol3, b_mw=T7_LU_B * scale,
                    no_dis_mask=(lp <= 0.0), scale=scale)
    if kind == "t7_lu_solar_all":
        raw_net, _ = turpe_net_fee(base_e, cls_sola, T7_LU_B, T7_LU_C)
        scale = rev_ref_net / max(raw_net, 1e-6)
        lp = spot + T7_LU_C[cls_sola] * scale + acc_std
        return dict(lin_price=lp, classes=cls_sola, b_mw=T7_LU_B * scale,
                    no_dis_mask=(lp <= 0.0), scale=scale)
    if kind == "t7_lu_ei_sol_all":
        raw_net, _ = turpe_net_fee(base_e, cls_sola, T7_LU_B, T7_LU_C)
        scale = rev_ref_net / max(raw_net, 1e-6)
        lp = spot + T7_LU_C[cls_sola] * scale + ACCISE_EI
        return dict(lin_price=lp, classes=cls_sola, b_mw=T7_LU_B * scale,
                    no_dis_mask=(lp <= 0.0), scale=scale)
    if kind == "top200_nl":
        p_sc_b = float(base_e[nl_sc_mask].max())
        rate_mw = rev_ref_net / max(p_sc_b, 1e-6)
        lp = spot + acc_std
        assert not np.any(neg_spot & nl_sc_mask), "Scarcity hour overlapped negative price"
        return dict(lin_price=lp, scarcity_mask=nl_sc_mask, scarcity_rate_mw=rate_mw,
                    no_dis_mask=(lp <= 0.0) & (~nl_sc_mask), rate_mw=rate_mw)
    if kind == "top200_nl_ei":
        p_sc_b = float(base_e[nl_sc_mask].max())
        rate_mw = rev_ref_net / max(p_sc_b, 1e-6)
        lp = spot + ACCISE_EI
        assert not np.any(neg_spot & nl_sc_mask), "Scarcity hour overlapped negative price"
        return dict(lin_price=lp, scarcity_mask=nl_sc_mask, scarcity_rate_mw=rate_mw,
                    no_dis_mask=(lp <= 0.0) & (~nl_sc_mask), rate_mw=rate_mw)
    raise ValueError(kind)


def run_audit(fr_dir):
    print("=" * 102)
    print("FRANCE (FR) 2024-2025 INDUSTRIAL HEAT-PUMP, TES & TURPE 6/7 AUDIT")
    print("=" * 102)

    d24 = load_year(fr_dir, 2024)
    d25 = load_year(fr_dir, 2025)
    era5 = {c: load_era5_city(fr_dir, c) for c in ("lyon", "dunkirk", "fos")}

    print("\n[1] Data integrity, SHA-256 & 2024-2025 summary")
    print(f"  Price license: {d25['license']}")
    for d in (d24, d25):
        p = d["price"]
        print(f"  {d['year']}: T={len(p)} valid_PP={int(d['valid'].sum())} "
              f"mean={p.mean():.2f} min={p.min():.2f} max={p.max():.2f} EUR/MWh | "
              f"<=0: {int((p<=0).sum())} ({100*(p<=0).mean():.2f}%) "
              f"<0: {int((p<0).sum())} ({100*(p<0).mean():.2f}%) | "
              f"sha_p={d['p_sha']} sha_pp={d['pp_sha']} sha_cb={d['cb_sha']}")
    v25 = d25["valid"]
    print(f"  2025 FR mix (valid={int(v25.sum())}/8760, TWh): "
          + ", ".join(f"{k}={d25['gen'][k][v25].sum()/1e6:.2f}" for k in [
              "Nuclear", "Hydro Run-of-River", "Hydro water reservoir",
              "Wind onshore", "Wind offshore", "Solar", "Fossil gas",
              "Fossil oil", "Fossil hard coal", "Waste", "Biomass",
          ])
          + f", Load={d25['load'][v25].sum()/1e6:.2f}, XB={d25['xb'][v25].sum()/1e6:.2f}")
    # Check missing timestamps in 2025 PP
    miss_idx = np.where(~v25)[0]
    print("  2025 missing PP hours:", [d25["dt_loc"][i].isoformat() for i in miss_idx])
    # CBPF summary
    print("  2025 CBPF borders (TWh, -=export, +=import):",
          ", ".join(f"{b}={np.nansum(d25['cbpf'][b])/1e6:+.2f}" for b in BORDERS + ["sum"]))
    ok_xb = np.isfinite(d25["xb"]) & np.isfinite(d25["cbpf"]["sum"])
    corr_xb = float(np.corrcoef(d25["xb"][ok_xb], d25["cbpf"]["sum"][ok_xb])[0, 1])
    print(f"  PP XB vs CBPF sum*1000: r={corr_xb:.5f}, PP={np.nansum(d25['xb'])/1e6:+.2f} TWh, CBPF={np.nansum(d25['cbpf']['sum'])/1e6:+.2f} TWh")
    # Accise impact on negative-price visibility
    acc25 = np.array([accise_elec_2025(dt) for dt in d25["dt_loc"]])
    acc24 = np.array([accise_elec_2025(dt) for dt in d24["dt_loc"]])
    print(f"  2025 Accise (>250 kVA std): day-weighted mean EUR {acc25.mean():.2f}/MWh; "
          f"hours retail<0: {int((d25['price']+acc25<0).sum())} (vs {int((d25['price']<0).sum())} spot<0; "
          f"{int((d25['price']+ACCISE_EI<0).sum())} at EI EUR {ACCISE_EI:.2f}/MWh)")

    # MEF tables
    mefs25, bins25, avg25, nv25 = build_mefs(d25)
    mefs24, bins24, avg24, nv24 = build_mefs(d24)
    print(f"\n[2] Empirical OLS-with-intercept MEFs — 2025 AvgCI_dom={avg25:.2f} kg/MWh (n={nv25}/8760); 2024={avg24:.2f} (n={nv24}/8784)")
    print(f"  {'Bin':<10} {'n':>5} {'dCO2/dF':>7} {'dCO2/dNL':>8} {'dCO2/dGV':>8} {'dNuc':>7} {'dHyd':>7} {'dGas':>7} {'dCoal':>6} {'dOil':>6} {'dXB':>7}")
    for r in bins25:
        print(f"  {r['label']:<10} {r['n']:5d} {r['s_fos']:7.1f} {r['s_nl']:8.1f} {r['s_gv']:8.1f} "
              f"{r['dnuc']:7.3f} {r['dhyd']:7.3f} {r['dgas']:7.3f} {r['dcoal']:6.3f} {r['doil']:6.3f} {r['dxb']:7.3f}")
    # Cross-border border decomposition
    ok_cb = d25["valid"] & np.isfinite(d25["cbpf"]["sum"])
    ok_cbd = ok_cb[1:] & ok_cb[:-1]
    dnl_cb = np.diff(d25["nl"])[ok_cbd]
    dp_cb = d25["price"][1:][ok_cbd]
    print("  2025 cross-border d(flow)/d(NL) (+ = less export / more import):")
    for lbl, msk in [("<=0", dp_cb <= 0), ("(0,20]", (dp_cb > 0) & (dp_cb <= 20)),
                     ("(20,50]", (dp_cb > 20) & (dp_cb <= 50)), ("(50,80]", (dp_cb > 50) & (dp_cb <= 80)),
                     ("(80,120]", (dp_cb > 80) & (dp_cb <= 120)), (">120", dp_cb > 120)]:
        parts = " ".join(f"{b[:2]}={fit_ols_slope(dnl_cb[msk], np.diff(d25['cbpf'][b])[ok_cbd][msk]):+.3f}" for b in BORDERS + ["sum"])
        print(f"    {lbl:<8} (n={int(msk.sum()):4d}): {parts}")
    # Break-even COP_be
    print(f"  Break-even COP_be = MEF / {GAS_EF_TH:.1f} kg/MWh_th:")
    print(f"    AvgCI={avg25/GAS_EF_TH:.2f} | NL(>120)={bins25[-1]['s_nl']/GAS_EF_TH:.2f} | "
          f"GV(>120)={bins25[-1]['s_gv']/GAS_EF_TH:.2f} | CCGT(370)={370/GAS_EF_TH:.2f} | "
          f"Foss(<=454)={max(r['s_fos'] for r in bins25)/GAS_EF_TH:.2f} | "
          f"NL+XB400={np.max(mefs25['NL_XB400_all'])/GAS_EF_TH:.2f}")

    # ERA5 COPs
    cop_series = {}
    print("\n[3] 2025 ERA5 France ambient air-source COPs (Lorenz-Carnot eta=0.50, 5K pinches)")
    for city, (umap, sha) in era5.items():
        ta = np.array([umap[int(h)] for h in d25["uh"]])
        c60, c75, c90 = lorenz_cop(ta, 60.0), lorenz_cop(ta, 75.0), lorenz_cop(ta, 90.0)
        cop_series[city] = (ta, c90, c75, c60)
        print(f"  {city:<8} (sha={sha}): T={ta.min():.1f}..{ta.max():.1f} C (mean {ta.mean():.1f}) | "
              f"60C={c60.mean():.3f}  75C={c75.mean():.3f}  90C={c90.mean():.3f} (min {c90.min():.3f})")

    # TURPE 5-class collision
    cls_trad = np.array([turpe_class(dt, "trad") for dt in d25["dt_loc"]])
    cls_sol3 = np.array([turpe_class(dt, "solar_3h") for dt in d25["dt_loc"]])
    cls_sola = np.array([turpe_class(dt, "solar_all") for dt in d25["dt_loc"]])
    nl_clean = np.where(np.isfinite(d25["nl"]), d25["nl"], np.nanmedian(d25["nl"]))
    nl_sc_mask = np.zeros(len(nl_clean), dtype=bool)
    nl_sc_mask[np.argsort(nl_clean)[-200:]] = True

    print("\n[4] TURPE HTA 5-class collision with 2025 negative/zero prices (732 hrs <= EUR 0)")
    for lbl, cl in [("Trad 22-06 HC", cls_trad), ("TURPE7 Solar3h (13-16)", cls_sol3), ("SolarAll (10-17->HCB)", cls_sola)]:
        parts = []
        for i, nm in enumerate(CLASS_NAMES):
            mm = cl == i
            neg = int((mm & (d25["price"] <= 0)).sum())
            parts.append(f"{nm}:{neg}/{int(mm.sum())}(avg {d25['price'][mm].mean():.1f})")
        print(f"  {lbl:<24}: " + "  ".join(parts))

    def run_block(label, cop_val, cap_mw, tes_mwh, tariffs, d=d25, mefs=mefs25, acc=acc25,
                  ct=cls_trad, cs3=cls_sol3, csa=cls_sola, sc_mask=nl_sc_mask, extra_adder=0.0):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (len(d["price"]),))
        min_cap = float(np.max(1.0 / cop_arr))
        base_e = 1.0 / cop_arr
        p0 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw), store=0.0)
        p1 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw),
                   store=tes_mwh, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        rev_ref_net, pc_ref = turpe_net_fee(base_e, ct, T7_LU_B, T7_LU_C)
        dcap_th = max(0.0, cap_mw - min_cap) * float(cop_arr.mean())
        capex_lo = dcap_th * HP_CAPEX_TIERS[0] + tes_mwh * TES_CAPEX_PER_MWH
        capex_hi = dcap_th * HP_CAPEX_TIERS[2] + tes_mwh * TES_CAPEX_PER_MWH
        print(f"\n  --- {label} (min_cap={min_cap:.3f} MW_e, ref T7 LU net fee=EUR {rev_ref_net:,.0f}/yr) ---")
        print(f"  {'Tariff':<17} {'Bill EUR':>9} {'Saved EUR':>9} {'Sav%':>5} {'Pk/P1':>10} {'AvgCI':>7} "
              f"{'CurtNL':>7} {'CurtGV':>7} {'NL_raw':>7} {'CurtF':>7} {'XB200':>7} {'Paybk':>10}")
        out = {}
        for tn in tariffs:
            kw = make_tariff_args(tn, d, ct, cs3, csa, sc_mask, rev_ref_net, base_e, acc, extra_adder=extra_adder)
            kws = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
            r0 = solve_french_lp(p0, **kws)
            r1 = solve_french_lp(p1, **kws)
            c0, c1 = score_co2(r0, mefs), score_co2(r1, mefs)
            sav = r0["cost"] - r1["cost"]
            spct = 100.0 * sav / max(r0["cost"], 1.0)
            pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(abs(c0[k]), 1e-6)
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 and tes_mwh > 0 else "n/a"
            p1d = 0.0 if abs(r1["pc"][0]) < 1e-6 else r1["pc"][0]
            print(f"  {tn:<17} {r1['cost']:9,.0f} {sav:9,.0f} {spct:4.1f}% {r1['peak_mw']:4.2f}/{p1d:4.2f} "
                  f"{pct('AvgCI'):+6.2f}% {pct('CurtNL'):+6.2f}% {pct('CurtGV'):+6.2f}% "
                  f"{pct('NL_raw'):+6.2f}% {pct('CurtFoss'):+6.2f}% {pct('CurtNL_XB200'):+6.2f}% {pb:>10}")
            out[tn] = (r0, r1, c0, c1, sav, kw.get("scale"), kw.get("rate_mw"))
        return out

    print("\n[5] Question (A): All-electric 2025 France TURPE 6/7 HTA vs reforms (95% RTE, 0.1%/h loss)")
    t_full = [
        "spot", "spot_accise", "spot_ei",
        "turpe6_cu", "turpe6_lu", "turpe7_cu", "turpe7_lu", "turpe7_lu_flat",
        "turpe25_blend_cu", "turpe25_blend_lu", "turpe7_lu_ei", "turpe7_cu_ei",
        "t7_lu_neg_exempt", "t7_lu_ei_neg_ex",
        "t7_lu_solar3h", "t7_lu_solar_all", "t7_lu_ei_sol_all",
        "top200_nl", "top200_nl_ei",
    ]
    res_c08 = run_block("Const COP=2.5, 0.8 MW / 8 MWh", 2.5, 0.8, 8.0, t_full)
    res_c12 = run_block("Const COP=2.5, 0.8 MW / 12 MWh", 2.5, 0.8, 12.0,
                        ["spot", "turpe7_lu", "turpe7_lu_ei", "t7_lu_solar_all", "top200_nl", "top200_nl_ei"])
    res_c16 = run_block("Const COP=2.5, 1.6 MW / 8 MWh", 2.5, 1.6, 8.0,
                        ["spot", "turpe7_lu", "turpe7_lu_ei", "t7_lu_neg_exempt", "t7_lu_solar_all", "top200_nl", "top200_nl_ei"])
    res_lyon90 = run_block("Lyon ERA5 90C, 0.8 MW / 8 MWh", cop_series["lyon"][1], 0.8, 8.0,
                           ["spot", "turpe7_cu", "turpe7_lu", "turpe7_lu_ei", "t7_lu_solar3h", "t7_lu_solar_all", "top200_nl", "top200_nl_ei"])
    res_dun90 = run_block("Dunkirk ERA5 90C, 0.8 MW / 8 MWh", cop_series["dunkirk"][1], 0.8, 8.0,
                          ["turpe7_lu", "t7_lu_solar_all", "top200_nl"])
    res_fos90 = run_block("Fos-sur-Mer ERA5 90C, 0.8 MW / 8 MWh", cop_series["fos"][1], 0.8, 8.0,
                          ["turpe7_lu", "t7_lu_solar_all", "top200_nl"])
    res_lyon75 = run_block("Lyon ERA5 75C, 0.8 MW / 8 MWh", cop_series["lyon"][2], 0.8, 8.0,
                           ["turpe7_lu", "t7_lu_solar_all", "top200_nl"])

    # Print exact reform scale factors, contracted power vectors, and retailer +10 EUR/MWh sensitivity
    print("\n  Revenue-neutral reform parameters & contracted P1..P5 (Const COP=2.5, 0.8/8):")
    for k in ("t7_lu_solar3h", "t7_lu_solar_all", "top200_nl"):
        print(f"    {k:<17}: scale={res_c08[k][5]} rate_mw={res_c08[k][6]}")
    for k in ("turpe7_cu", "turpe7_lu", "turpe7_lu_flat", "t7_lu_solar3h", "t7_lu_solar_all"):
        r0, r1 = res_c08[k][0], res_c08[k][1]
        print(f"    {k:<17} P0={np.round(r0['pc'], 3).tolist()} | P1={np.round(r1['pc'], 3).tolist()}")
    # Unscaled solar3h & retailer +10 EUR/MWh adder check
    p0_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                 eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    lp_us = d25["price"] + T7_LU_C[cls_sol3] + acc25
    r0_us = solve_french_lp(p0_c, lp_us, classes=cls_sol3, b_mw=T7_LU_B, no_dis_mask=(lp_us <= 0.0))
    r1_us = solve_french_lp(p1_c, lp_us, classes=cls_sol3, b_mw=T7_LU_B, no_dis_mask=(lp_us <= 0.0))
    c0_us, c1_us = score_co2(r0_us, mefs25), score_co2(r1_us, mefs25)
    print(f"  Unscaled t7_lu_solar3h: bill={r1_us['cost']:,.0f} saved={r0_us['cost']-r1_us['cost']:,.0f} "
          f"CurtNL={100*(c1_us['CurtNL']-c0_us['CurtNL'])/c0_us['CurtNL']:+.2f}%")
    res_ret = run_block("Const COP=2.5, 0.8/8 + EUR 10/MWh retail/cap margin", 2.5, 0.8, 8.0,
                        ["turpe7_lu"], extra_adder=10.0)

    # Exact CO2 tonnes & abatement costs (Const COP=2.5, 0.8/8)
    cap_th_c = 0.4 * 2.5
    ann = [(cap_th_c * t + 8.0 * TES_CAPEX_PER_MWH) * CRF for t in HP_CAPEX_TIERS]
    print("\n  Exact CO2 tonnes & abatement cost (EUR/tCO2, 7%/15yr, Const COP=2.5, 0.8/8):")
    for tn in ("turpe7_lu", "turpe7_lu_ei", "t7_lu_solar3h", "t7_lu_solar_all", "top200_nl", "top200_nl_ei"):
        _, _, c0, c1, sav, *_ = res_c08[tn]
        for mk in ("CurtNL", "CurtGV", "CurtFoss", "CCGT_flat"):
            dt = c1[mk] - c0[mk]
            ab = [(a - sav) / (-dt) if dt < -1e-6 else np.nan for a in ann]
            print(f"    {tn:<17} {mk:<10}: {c0[mk]:7.1f} -> {c1[mk]:7.1f} t (d={dt:+7.1f} t) | "
                  f"abate l/m/h = EUR {ab[0]:+.0f} / {ab[1]:+.0f} / {ab[2]:+.0f} /t")

    # Max re-billing error & gap across all runs
    max_abs_err = max(max(v[0]["abs_err"], v[1]["abs_err"]) for grp in (res_c08, res_c12, res_c16, res_lyon90, res_dun90, res_fos90, res_lyon75) for v in grp.values())
    max_sim = max(max(v[0]["max_sim"], v[1]["max_sim"]) for grp in (res_c08, res_c12, res_c16, res_lyon90, res_dun90, res_fos90, res_lyon75) for v in grp.values())
    max_gap = max(max(v[0]["gap"], v[1]["gap"]) for grp in (res_c08, res_c12, res_c16, res_lyon90, res_dun90, res_fos90, res_lyon75) for v in grp.values())
    print(f"\n  Solver audit across all all-electric runs: max|rebill-LP| = EUR {max_abs_err:.4f}, max_sim = {max_sim:.2e}, max_gap = {max_gap:.2e}")

    # MILP cross-check
    print("\n[6] Exact HiGHS MILP cross-check (negative-price simultaneous cycling)")
    p_m08 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                  eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    p_m16 = Plant(demand=1.0, cop=2.5, import_cap=1.6, store=8.0, charge=1.0, discharge=1.0,
                  eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    for lbl, pl, tn in [("spot 0.8", p_m08, "spot"), ("spot 1.6", p_m16, "spot"),
                        ("turpe7_lu_ei 0.8", p_m08, "turpe7_lu_ei")]:
        kw = make_tariff_args(tn, d25, cls_trad, cls_sol3, cls_sola, nl_sc_mask, 1.0, np.full(len(d25["price"]), 0.4), acc25)
        lp_p = kw["lin_price"]
        if tn == "spot":
            mm = Model(pl, len(lp_p))
            ru = linprog(mm.cost_vector(lp_p), A_eq=mm.A, b_eq=mm.b, bounds=np.c_[mm.lb, mm.ub], method="highs")
            sim_u = float(np.max(np.minimum(ru.x[mm.blocks["c"]], ru.x[mm.blocks["d"]])))
            rg = solve_french_lp(pl, lp_p, no_dis_mask=(lp_p <= 0.0))
            mo, ms, nb, mnd = solve_milp_check(pl, lp_p)
            print(f"  {lbl:<17}: unguard LP EUR {ru.fun:,.2f} (sim={sim_u:.2f}) | guard LP EUR {rg['cost']:,.2f} (sim={rg['max_sim']:.1e}) | "
                  f"MILP({nb} bin) EUR {mo:,.2f} (sim={ms:.1e}, neg_dis={mnd:.2f}) | diff={rg['cost']-mo:+.2f}")
        else:
            rg = solve_french_lp(pl, lp_p, classes=cls_trad, b_mw=T7_LU_B, no_dis_mask=(lp_p <= 0.0))
            mo, ms, nb, mnd = solve_milp_check(pl, lp_p, classes=cls_trad, b_mw=T7_LU_B)
            print(f"  {lbl:<17}: guard LP EUR {rg['cost']:,.2f} (sim={rg['max_sim']:.1e}, rebill_err={rg['abs_err']:.4f}) | "
                  f"MILP({nb} bin) EUR {mo:,.2f} (sim={ms:.1e}, neg_dis={mnd:.2f}) | diff={rg['cost']-mo:+.2f}")

    # MEF robustness
    print("\n[7] MEF robustness (Const COP=2.5, 0.8 MW / 8 MWh)")
    mm1, *_ = build_mefs(d25, shift_h=-1)
    mp1, *_ = build_mefs(d25, shift_h=+1)
    for tn in ("spot", "turpe7_lu", "turpe7_lu_ei", "t7_lu_solar3h", "t7_lu_solar_all", "top200_nl", "top200_nl_ei"):
        r0, r1 = res_c08[tn][0], res_c08[tn][1]
        def pm(md, k):
            a0, a1 = score_co2(r0, md)[k], score_co2(r1, md)[k]
            return 100.0 * (a1 - a0) / max(a0, 1e-6)
        print(f"  {tn:<16}: CurtNL={pm(mefs25,'CurtNL'):+6.2f}% <0={pm(mefs25,'CurtNL_lt0'):+6.2f}% "
              f"<=10={pm(mefs25,'CurtNL_le10'):+6.2f}% Mo12={pm(mefs25,'CurtNL_mo12'):+6.2f}% "
              f"-1h={pm(mm1,'CurtNL'):+6.2f}% +1h={pm(mp1,'CurtNL'):+6.2f}% "
              f"XB200={pm(mefs25,'CurtNL_XB200'):+6.2f}% XB400all={pm(mefs25,'NL_XB400_all'):+6.2f}% "
              f"CCGT={pm(mefs25,'CCGT_flat'):+6.2f}%")

    # Question (B): Hybrid gas-boiler displacement
    print(f"\n[8] Question (B): Hybrid HP+TES vs 100% Gas Boiler "
          f"(PEG {GAS_PEG_PCS:.2f} + TICGN {GAS_TICGN_PCS:.2f} + Toll {GAS_TOLL_PCS:.2f} = "
          f"EUR {GAS_PRICE_PCS:.2f}/MWh_PCS = EUR {GAS_PRICE_PCI:.2f}/MWh_PCI = EUR {GAS_PRICE_TH:.2f}/MWh_th; {GAS_EF_TH:.1f} kg/MWh_th)")
    gas_only_cost = 8760.0 * GAS_PRICE_TH
    gas_only_co2 = 8760.0 * GAS_EF_TH / 1000.0
    print(f"  100% Gas Boiler baseline: EUR {gas_only_cost:,.0f}/yr, {gas_only_co2:,.1f} tCO2/yr")
    for lbl, cop_arr, tes in [
        ("Lyon 90C 0.8/0", cop_series["lyon"][1], 0.0),
        ("Lyon 90C 0.8/8", cop_series["lyon"][1], 8.0),
        ("Lyon 75C 0.8/8", cop_series["lyon"][2], 8.0),
        ("Lyon 60C 0.8/8", cop_series["lyon"][3], 8.0),
        ("Dunkirk 90C 0.8/8", cop_series["dunkirk"][1], 8.0),
        ("Fos 90C 0.8/8", cop_series["fos"][1], 8.0),
        ("WasteHt 3.5 0.8/8", np.full(len(d25["price"]), 3.50), 8.0),
    ]:
        base_e = 1.0 / cop_arr
        rev_ref, _ = turpe_net_fee(base_e, cls_trad, T7_LU_B, T7_LU_C)
        pl = Plant(demand=1.0, cop=cop_arr, import_cap=0.8, gas=True, gas_eff=GAS_EFF,
                   gas_price=GAS_PRICE_PCI, gas_ef=GAS_EF_FUEL_HI,
                   store=tes, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        cap_th = 0.8 * float(cop_arr.mean())
        capex_lo = cap_th * HP_CAPEX_TIERS[0] + tes * TES_CAPEX_PER_MWH
        capex_hi = cap_th * HP_CAPEX_TIERS[2] + tes * TES_CAPEX_PER_MWH
        for tn in ("turpe7_lu", "turpe7_lu_ei", "t7_lu_solar_all", "top200_nl", "top200_nl_ei"):
            kw = make_tariff_args(tn, d25, cls_trad, cls_sol3, cls_sola, nl_sc_mask, rev_ref, base_e, acc25)
            kws = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
            rh = solve_french_lp(pl, **kws)
            ch = score_co2(rh, mefs25)
            sav = gas_only_cost - rh["cost"]
            gsh = 100.0 * rh["gas_mwh"] * GAS_EFF / 8760.0
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 else "n/a"
            extra = ""
            if lbl == "Lyon 90C 0.8/8" and tn in ("turpe7_lu", "turpe7_lu_ei", "top200_nl", "top200_nl_ei"):
                dt_avg = gas_only_co2 - ch["AvgCI"]
                ann_h = [(cap_th * tier + tes * TES_CAPEX_PER_MWH) * CRF for tier in HP_CAPEX_TIERS]
                ab = [(a - sav) / dt_avg for a in ann_h]
                extra = f" | ab={ab[0]:+.0f}/{ab[1]:+.0f}/{ab[2]:+.0f} err={rh['abs_err']:.4f}"
            print(f"  {lbl:<17} {tn:<16}: sav EUR {sav:9,.0f} ({100*sav/gas_only_cost:4.1f}%) gas={gsh:4.1f}% "
                  f"AvgCI={100*(ch['AvgCI']-gas_only_co2)/gas_only_co2:+5.1f}% "
                  f"CurtNL={100*(ch['CurtNL']-gas_only_co2)/gas_only_co2:+5.1f}% "
                  f"Foss={100*(ch['Foss']-gas_only_co2)/gas_only_co2:+5.1f}% "
                  f"XB400={100*(ch['NL_XB400_all']-gas_only_co2)/gas_only_co2:+5.1f}% pb={pb}{extra}")

    # Gas-price sensitivity band (Lyon 90C 0.8/8)
    print("  Gas-price band (Lyon 90C 0.8/8, incl. >20 MW_th EU ETS vs TICGN):")
    cop_l = cop_series["lyon"][1]
    be_l = 1.0 / cop_l
    rev_l, _ = turpe_net_fee(be_l, cls_trad, T7_LU_B, T7_LU_C)
    cap_l = 0.8 * float(cop_l.mean())
    cx_l = (cap_l * HP_CAPEX_TIERS[0] + 8.0 * TES_CAPEX_PER_MWH, cap_l * HP_CAPEX_TIERS[2] + 8.0 * TES_CAPEX_PER_MWH)
    for glbl, gth in [("EUR 55/MWh_th", 55.0), ("EUR 69.60 (base)", GAS_PRICE_TH), ("EUR 85/MWh_th", 85.0)]:
        pl_g = Plant(demand=1.0, cop=cop_l, import_cap=0.8, gas=True, gas_eff=GAS_EFF,
                     gas_price=gth * GAS_EFF, gas_ef=GAS_EF_FUEL_HI,
                     store=8.0, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        gb = 8760.0 * gth
        for tn in ("turpe7_lu", "top200_nl"):
            kw = make_tariff_args(tn, d25, cls_trad, cls_sol3, cls_sola, nl_sc_mask, rev_l, be_l, acc25)
            kws = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
            rh = solve_french_lp(pl_g, **kws)
            ch = score_co2(rh, mefs25)
            sav = gb - rh["cost"]
            gsh = 100.0 * rh["gas_mwh"] * GAS_EFF / 8760.0
            print(f"    {glbl:<17} {tn:<10}: sav EUR {sav:9,.0f} gas={gsh:4.1f}% "
                  f"AvgCI={100*(ch['AvgCI']-gas_only_co2)/gas_only_co2:+5.1f}% pb={cx_l[0]/sav:.1f}-{cx_l[1]/sav:.1f} yr")

    # Fleet scaling (10 / 100 / 1,000 MW_e) against RTE 3.0 TWh renewable curtailment depth
    print("\n[9] Fleet scaling (10 / 100 / 1,000 MW_e) vs 2025 negative-price & RTE 3.0 TWh curtailment proxy")
    # Allocate RTE's 3.0 TWh official 2025 renewable curtailment across the 732 P<=0 hrs
    # proportionally to excess depth proxy max(0, -P_t)^0.5 * (VRE_t / mean_VRE_neg) as an
    # illustrative hourly curtailment budget, AND test uniform budget (3 TWh / 732 h = 4,098 MW).
    neg_mask = d25["price"] <= 0.0
    vre_n = np.maximum(d25["vre"], 0.0)
    w_raw = np.where(neg_mask, np.maximum(-d25["price"], 0.05) ** 0.5 * vre_n, 0.0)
    curt_mw_wt = w_raw * (RTE_CURT_2025_MWH / w_raw.sum())
    curt_mw_unif = np.where(neg_mask, RTE_CURT_2025_MWH / neg_mask.sum(), 0.0)
    r0_t2, r1_t2 = res_c08["top200_nl"][0], res_c08["top200_nl"][1]
    r0_ei, r1_ei = res_c08["top200_nl_ei"][0], res_c08["top200_nl_ei"][1]
    for lbl, r0, r1 in [("top200_nl (std acc)", r0_t2, r1_t2), ("top200_nl_ei (0.50)", r0_ei, r1_ei),
                        ("turpe7_lu (std acc)", res_c08["turpe7_lu"][0], res_c08["turpe7_lu"][1])]:
        de = r1["e"] - r0["e"]  # MWh_e delta per 1.0 MW_th unit (0.8 MW_e peak)
        if lbl == "top200_nl (std acc)":
            print(f"  1,000 MW_e (1,250 units) incremental <=0 charging = {np.maximum(0.0, de[neg_mask]).sum()*1250.0/1e6:.4f} TWh/yr (vs RTE 3.0 TWh)")
        base_cnl = score_co2(r0, mefs25)["CurtNL"]
        base_cf = score_co2(r0, mefs25)["CurtFoss"]
        for cap_mode, bud in [("price*VRE-wt", curt_mw_wt), ("uniform 4.1GW", curt_mw_unif)]:
            parts = []
            for fleet_mw in (10.0, 100.0, 1000.0):
                # Number of 0.8 MW_e units to hit fleet_mw
                n_units = fleet_mw / 0.8
                pos_de_neg = np.where(neg_mask & (de > 0), de * n_units, 0.0)
                absorbed = np.minimum(pos_de_neg, bud)
                unabs = pos_de_neg - absorbed
                tot_pos = float(pos_de_neg.sum())
                f_abs = float(absorbed.sum() / tot_pos) if tot_pos > 0 else 1.0
                # Re-score: unabsorbed portion during P<=0 falls back to domestic non-curtailed NL slope (3.1 kg/MWh)
                # and to neighbor export-substitution stress (+200 kg/MWh * 0.703 = 141 kg/MWh)
                d_curt_nl_unit = score_co2(r1, mefs25)["CurtNL"] - base_cnl
                d_nl_raw_add = float(fsum((unabs / n_units) * bins25[0]["s_nl"]) / 1000.0)
                d_xb_add = float(fsum((unabs / n_units) * (200.0 * max(0.0, bins25[0]["dxb"]))) / 1000.0)
                pct_cnl = 100.0 * (d_curt_nl_unit + d_nl_raw_add) / base_cnl
                pct_xb = 100.0 * (d_curt_nl_unit + d_xb_add) / base_cnl
                parts.append(f"{int(fleet_mw)}MW:f={f_abs:.3f},CNL={pct_cnl:+.2f}%,XB={pct_xb:+.2f}%")
            print(f"  {lbl:<21} [{cap_mode:<13}]: " + " | ".join(parts))

    # 2024 leap-year replication
    print("\n[10] 2024 leap-year replication (8,784 hrs, constant 2025 TURPE 7 LU / T6 CU, Const COP=2.5, 0.8/8)")
    c24_t = np.array([turpe_class(dt, "trad") for dt in d24["dt_loc"]])
    c24_s3 = np.array([turpe_class(dt, "solar_3h") for dt in d24["dt_loc"]])
    c24_sa = np.array([turpe_class(dt, "solar_all") for dt in d24["dt_loc"]])
    nl24 = np.where(np.isfinite(d24["nl"]), d24["nl"], np.nanmedian(d24["nl"]))
    sc24 = np.zeros(len(nl24), dtype=bool)
    sc24[np.argsort(nl24)[-200:]] = True
    be24 = np.full(len(nl24), 0.4)
    rev24, _ = turpe_net_fee(be24, c24_t, T7_LU_B, T7_LU_C)
    p0_24 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_24 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                  eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    for tn in ("spot", "turpe6_cu", "turpe7_lu", "turpe7_lu_ei", "t7_lu_solar_all", "top200_nl"):
        kw = make_tariff_args(tn, d24, c24_t, c24_s3, c24_sa, sc24, rev24, be24, acc24)
        kws = {k: v for k, v in kw.items() if k not in ("scale", "rate_mw")}
        r0 = solve_french_lp(p0_24, **kws)
        r1 = solve_french_lp(p1_24, **kws)
        c0, c1 = score_co2(r0, mefs24), score_co2(r1, mefs24)
        pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
        print(f"  2024 {tn:<16}: sav EUR {r0['cost']-r1['cost']:9,.0f} "
              f"AvgCI={pct('AvgCI'):+6.2f}% CurtNL={pct('CurtNL'):+6.2f}% "
              f"CurtGV={pct('CurtGV'):+6.2f}% CurtF={pct('CurtFoss'):+6.2f}% CCGT={pct('CCGT_flat'):+6.2f}%")

    # Q4 2025 15-min SDAC vs hourly check
    print("\n[11] Q4 2025 15-minute SDAC vs hourly dispatch check (2025-10-01..2025-12-31 CET/CEST)")
    q4_start = datetime(2025, 9, 30, 22, 0, tzinfo=timezone.utc)
    q4_end = datetime(2025, 12, 31, 22, 45, tzinfo=timezone.utc)
    q4_ts = sorted(t for t in d25["q_map"] if q4_start <= t <= q4_end)
    q4_p = np.array([d25["q_map"][t] for t in q4_ts])
    assert len(q4_ts) == 8836, f"Expected 8836 quarters incl fallback DST, got {len(q4_ts)}"
    h4_p = q4_p.reshape(-1, 4).mean(axis=1)
    p15 = Plant(demand=0.25, cop=2.5, import_cap=0.2, store=8.0, charge=0.25, discharge=0.25,
                eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION ** 0.25)
    p60 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
    r15 = solve_french_lp(p15, q4_p, no_dis_mask=(q4_p <= 0.0))
    r60 = solve_french_lp(p60, h4_p, no_dis_mask=(h4_p <= 0.0))
    s15 = float(np.sum(q4_p * 0.1)) - r15["cost"]
    s60 = float(np.sum(h4_p * 0.4)) - r60["cost"]
    print(f"  Q4 2025 (n={len(q4_ts)} qtr = {len(h4_p)} hr): 15-min sav EUR {s15:,.2f} vs hourly EUR {s60:,.2f} "
          f"({100*(s15-s60)/max(s60,1):+.2f}%) | max_sim={r15['max_sim']:.1e}")

    print("\nDONE FRANCE 2024-2025 AUDIT")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fr", default="/tmp/rgw_heat/fr", help="Directory with cached France JSON files")
    ap.add_argument("--fetch", action="store_true", help="Download public zero-auth inputs if missing")
    args = ap.parse_args()
    if args.fetch:
        fetch_inputs(args.fr)
    run_audit(args.fr)


if __name__ == "__main__":
    main()
