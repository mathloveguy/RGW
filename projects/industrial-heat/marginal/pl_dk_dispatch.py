"""Denmark (DK1) & Poland (PL) 2024-2025 industrial heat-pump & thermal-storage audit.

Extends P5 to a sharp European contrast pair:
  - DK1 (West Denmark, DKK ex-VAT): extreme wind/solar + Nordic/German
    interconnector coupling (441 hrs < EUR 0, 521 <= 0; load-weighted Cons AvgCI 86.0,
    unweighted 84.6, Terr AvgCI 41.4 kg CO2/MWh) — European analog of SA1.
  - PL (Poland, PLN net/ex-VAT): lignite/hard-coal-dominated EU grid (52.1%
    coal, AvgCI 581.9 kg CO2/MWh) with 1.38 TWh official PSE non-market
    wind+PV curtailment (poze-redoze) — European analog of VIC1 and stress
    test of hybrid gas-boiler break-even COP_be.

Zero cross-currency pooling: DK1 is evaluated strictly in DKK, PL strictly in
PLN. ECB 2025 average FX rates (EUR/DKK = 7.4634, EUR/PLN = 4.2397) are used
only to scale identical EUR-denominated CAPEX tiers into native currencies and
for prose reference.

Public zero-auth data sources (cached outside repo in --data dir):
  - DK1: Energinet Energi Data Service (Elspotprices 2024-2025Q3,
    DayAheadPrices 2025Q4 15-min, CO2Emis 2024-2025 5-min,
    ElectricityProdex5MinRealtime 2025 5-min, DeclarationProduction 2025
    hourly, N1 A/S DatahubPricelist 2025 D03 B1D/B2D/CD/B1 EFF).
  - PL: PSE Open API (rce-pln 2025 15-min, his-wlk-cal 2025 15-min,
    poze-redoze 2025 15-min curtailment) + Fraunhofer Energy-Charts
    public_power & price (PL 2024-2025, DK1 price cross-check; CC BY 4.0).
  - Weather: Open-Meteo ERA5 archive 2 m air temperature (UTC: Aarhus,
    Esbjerg; Katowice, Lodz, Warsaw).

Run from repository root:
  python3 projects/industrial-heat/marginal/pl_dk_dispatch.py \
      --data /tmp/rgw_heat/pl_dk
"""
import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from math import fsum
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from storage import Model, Plant, certify, check  # noqa: E402

CET = ZoneInfo("Europe/Berlin")   # Denmark DK1 (CET/CEST)
WAR = ZoneInfo("Europe/Warsaw")   # Poland PL (CET/CEST)

# ECB 2025 average reference FX rates (used ONLY to map shared EUR CAPEX tiers
# and EU ETS EUR/tCO2 into native currencies; zero cross-currency pooling)
FX_EUR_DKK = 7.4634
FX_EUR_PLN = 4.2397
EU_ETS_2025_EUR = 73.43  # primary auction average EUR/tCO2

# --- Denmark DK1 2025 statutory tariffs (DKK, ex-VAT) ---
# Energinet 2025 consumer tariffs (ex-VAT): Systemtarif 7.40 + Transmissionsnettarif 6.10 øre/kWh
DK_TSO_DKK_MWH = 135.00
# Elafgift 2025 (procesvarme / VAT-registered business): EU min 0.4 øre/kWh
DK_ELAFGIFT_PROC_DKK_MWH = 4.00
# DK N1 A/S B1 EFF 2025 (DKK/kW/day from DatahubPricelist, loaded dynamically too)
# Gas boiler baseline (HHV consistent: eta_HHV = 0.81 == eta_LHV = 0.90)
GAS_EFF_HHV = 0.81
GAS_EF_HHV = 224.0 * GAS_EFF_HHV   # 181.44 kg CO2/MWh_Hs -> exact 224.00 kg CO2/MWh_th
GAS_EF_TH = 224.0

# DK gas 2025 (DKK/MWh_Hs, ex-VAT):
# TTF 2025 monthly avg EUR 36.317/MWh * 7.4634 = 271.05 DKK/MWh_Hs
# Evida 2025 vol 0.134 DKK/Nm3 / (0.01100 MWh_Hi/Nm3 * 1.11) = 10.97 + ~19.03 supplier/transm = 30.00 DKK/MWh_Hs (indicative)
# Non-ETS DK CO2-afgift 2025 (after 53.33% refund): 0.897 DKK/Nm3 / (0.01100 * 1.11) = 73.46 DKK/MWh_Hs
DK_TTF_2025_EUR = float(np.mean([48.14, 51.12, 41.85, 35.32, 34.97, 36.48,
                                 33.34, 32.34, 31.99, 32.01, 30.57, 27.65]))  # 36.315 EUR/MWh_Hs
DK_GAS_WHOLESALE_DKK = DK_TTF_2025_EUR * FX_EUR_DKK        # 271.03 DKK/MWh_Hs
DK_GAS_GRID_SUP_DKK = 30.00                                # Evida vol (10.97) + indicative supply/transm
DK_GAS_CO2TAX_DKK = 0.897 / (0.01100 * 1.11)               # 73.46 DKK/MWh_Hs (energiafgift 100% refunded)
DK_GAS_ETS_DKK = EU_ETS_2025_EUR * FX_EUR_DKK * (GAS_EF_HHV / 1000.0)  # 99.43 DKK/MWh_Hs
DK_GAS_PRICE_NONETS = DK_GAS_WHOLESALE_DKK + DK_GAS_GRID_SUP_DKK + DK_GAS_CO2TAX_DKK
DK_GAS_PRICE_ETS = DK_GAS_WHOLESALE_DKK + DK_GAS_GRID_SUP_DKK + DK_GAS_ETS_DKK

# --- Poland PL 2025 statutory tariffs (PLN, net/ex-VAT) ---
# Official 2025 national fees (netto, PLN/MWh):
PL_QUALITY_PLN = 32.12       # stawka jakościowa (OSP/OSD B-group 2025)
PL_OZE_PLN = 3.50            # opłata OZE 2025
PL_CHP_PLN = 3.00            # opłata kogeneracyjna 2025
PL_EXCISE_PLN = 5.00         # akcyza (non-exempt industrial)
PL_FLAT_LEVIES = PL_QUALITY_PLN + PL_OZE_PLN + PL_CHP_PLN + PL_EXCISE_PLN  # 43.62 PLN/MWh

# PGE Dystrybucja 2025 B23 (verified netto = published brutto / 1.23 exact to grosz):
#   składnik stały: 25,079.70 / 1.23 = 20,390.00 PLN/MW/mo = 244,680.00 PLN/MW-yr
#   składnik zmienny:
#     szczyt przedpołudniowy (07:00-13:00 wd all year): 81.32 / 1.23 = 66.11 PLN/MWh
#     szczyt popołudniowy (16:00-21:00 wd Oct-Mar; 19:00-22:00 wd Apr-Sep): 152.99 / 1.23 = 124.38 PLN/MWh
#     pozostałe godziny doby (off-peak, weekends, holidays): 28.27 / 1.23 = 22.98 PLN/MWh
PL_B23_CAP_MW_YR = 20_390.00 * 12.0   # 244,680.00 PLN/MW-yr
PL_B23_MORN = 66.11                   # PLN/MWh
PL_B23_AFT = 124.38                   # PLN/MWh (alt PGE branch: 197.76/1.23 = 160.78)
PL_B23_AFT_ALT = 160.78               # sensitivity check
PL_B23_OFF = 22.98                    # PLN/MWh
# Opłata mocowa (URE 2025 base = 0.1412 PLN/kWh = 141.20 PLN/MWh on workdays 07:00-21:59)
PL_MOC_BASE = 141.20
PL_MOC_MULT = {"K1": 0.17, "K2": 0.50, "K3": 0.83, "K4": 1.00}

# Statutory Polish public holidays 2025 (including Dec 24 Wigilia, enacted effective 2025!)
PL_HOLIDAYS_2025 = {
    date(2025, 1, 1), date(2025, 1, 6), date(2025, 4, 20), date(2025, 4, 21),
    date(2025, 5, 1), date(2025, 5, 3), date(2025, 6, 8), date(2025, 6, 19),
    date(2025, 8, 15), date(2025, 11, 1), date(2025, 11, 11),
    date(2025, 12, 24), date(2025, 12, 25), date(2025, 12, 26),
}

# PL gas 2025 (PLN/MWh_Hs, net/ex-VAT):
# TGE 2025 official volume-weighted spot avg (RDNg+RDBg / TGEgasDA): 185.77 PLN/MWh_Hs
# Indicative PSG Taryfa 13 + supply/transm toll: 35.00 PLN/MWh_Hs
PL_GAS_SPOT_PLN = 185.77
PL_GAS_GRID_SUP_PLN = 35.00
PL_GAS_ETS_PLN = EU_ETS_2025_EUR * FX_EUR_PLN * (GAS_EF_HHV / 1000.0)  # 56.49 PLN/MWh_Hs
PL_GAS_PRICE_NONETS = PL_GAS_SPOT_PLN + PL_GAS_GRID_SUP_PLN             # 220.77 PLN/MWh_Hs -> 272.56/MWh_th
PL_GAS_PRICE_ETS = PL_GAS_PRICE_NONETS + PL_GAS_ETS_PLN                 # 277.26 PLN/MWh_Hs -> 342.29/MWh_th

# Poland direct net combustion EFs (kg CO2/MWh_el, KOBiZE/UBA aligned)
EF_PL = {
    "Fossil brown coal / lignite": 1100.0,
    "Fossil hard coal": 900.0,
    "Fossil gas": 385.0,
    "Fossil coal-derived gas": 800.0,
    "Fossil oil": 700.0,
    "Others": 300.0,
}

# Shared EUR CAPEX tiers mapped cleanly to native currencies via ECB 2025 FX
HP_CAPEX_EUR = (350_000.0, 550_000.0, 1_120_000.0)  # EUR/MW_th
TES_CAPEX_EUR = 50_000.0                             # EUR/MWh_th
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
    assert int(d["utc_offset_seconds"]) == 0, f"{name}: expected UTC offset 0"
    t_epoch = np.array([
        datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()
        for ts in d["hourly"]["time"]
    ], dtype=float)
    temps = np.array(d["hourly"]["temperature_2m"], dtype=float)
    assert np.all(np.diff(t_epoch) == 3600.0), f"{name}: non-hourly ERA5"
    assert np.all(np.isfinite(temps)), f"{name}: NaN in ERA5"
    req = np.asarray(target_ts_unix, dtype=float)
    assert req[0] >= t_epoch[0] and req[-1] <= t_epoch[-1], f"{name}: ERA5 gap"
    return np.interp(req, t_epoch, temps), sha256_prefix(p)


def solve_lp(plant, lin_price, dem_terms=None, no_dis_mask=None):
    """Exact certified HiGHS LP with demand-charge variables and negative-price guard."""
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
    """Exact HiGHS MILP forbidding simultaneous c_t > 0 and d_t > 0 when p_t <= 0."""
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


def load_dk1_2025(data_dir):
    """Load complete 8,760 CET hours of 2025 DK1 data + Q4 15-min + N1 DatahubPricelist."""
    p_el = os.path.join(data_dir, "dk1_elspot_2024_2025q3.json")
    p_da = os.path.join(data_dir, "dk1_dayahead_2025q4.json")
    p_c25 = os.path.join(data_dir, "dk1_co2emis_2025.json")
    p_px = os.path.join(data_dir, "dk1_prodex5m_2025.json")
    p_dp = os.path.join(data_dir, "dk1_decl_prod_2025.json")
    p_n1 = os.path.join(data_dir, "dk1_n1_pricelist_2025.json")
    p_ec = os.path.join(data_dir, "ec_dk1_price_2025.json")

    cut = int(datetime(2025, 9, 30, 22, 0, tzinfo=timezone.utc).timestamp())  # 2025-10-01 00:00 CEST
    el = json.load(open(p_el))
    da = json.load(open(p_da))
    dkk_map, eur_map = {}, {}
    for r in el:
        dt = datetime.fromisoformat(r["HourUTC"]).replace(tzinfo=timezone.utc)
        ts = int(dt.timestamp())
        if dt.astimezone(CET).year == 2025 and ts < cut:
            dkk_map[ts] = float(r["SpotPriceDKK"])
            eur_map[ts] = float(r["SpotPriceEUR"])
    q_dkk_b, q_eur_b = defaultdict(list), defaultdict(list)
    q4_15 = {}
    for r in da:
        dt = datetime.fromisoformat(r["TimeUTC"]).replace(tzinfo=timezone.utc)
        ts = int(dt.timestamp())
        if dt.astimezone(CET).year == 2025 and ts >= cut:
            dval, eval_ = float(r["DayAheadPriceDKK"]), float(r["DayAheadPriceEUR"])
            q4_15[ts] = (dval, eval_)
            q_dkk_b[ts // 3600 * 3600].append(dval)
            q_eur_b[ts // 3600 * 3600].append(eval_)
    for h in q_dkk_b:
        assert len(q_dkk_b[h]) == 4, f"DK1 Q4 hour {h} has {len(q_dkk_b[h])} slots"
        dkk_map[h] = float(np.mean(q_dkk_b[h]))
        eur_map[h] = float(np.mean(q_eur_b[h]))
    hs = sorted(dkk_map)
    assert len(hs) == 8760, f"DK1 expected 8760 hours, got {len(hs)}"
    assert len(q4_15) == 8836, f"DK1 Q4 expected 8836 15-min slots, got {len(q4_15)}"
    price_dkk = np.array([dkk_map[h] for h in hs], dtype=float)
    price_eur = np.array([eur_map[h] for h in hs], dtype=float)
    dt_utc = [datetime.fromtimestamp(h, timezone.utc) for h in hs]
    dt_loc = [d.astimezone(CET) for d in dt_utc]

    # Cross-check vs Energy-Charts DK1 EUR prices (15-min properly averaged)
    ec = json.load(open(p_ec))
    ecb = defaultdict(list)
    for u, v in zip(ec["unix_seconds"], ec["price"]):
        if v is not None:
            ecb[int(u) // 3600 * 3600].append(float(v))
    max_ec_diff = max(abs(eur_map[h] - np.mean(ecb[h])) for h in hs if h in ecb)
    assert max_ec_diff < 1e-3, f"DK1 EDS vs EC mismatch: {max_ec_diff}"

    # 2025 CO2Emis (5-min -> hourly; interpolate 44 outage hours for scoring, mask from OLS!)
    cb = defaultdict(list)
    for r in json.load(open(p_c25)):
        dt = datetime.fromisoformat(r["Minutes5UTC"]).replace(tzinfo=timezone.utc)
        if dt.astimezone(CET).year == 2025 and r["CO2Emission"] is not None:
            cb[int(dt.timestamp()) // 3600 * 3600].append(float(r["CO2Emission"]))
    co2_raw = np.array([np.mean(cb[h]) if h in cb else np.nan for h in hs], dtype=float)
    has_co2 = np.isfinite(co2_raw)

    # 2025 Prodex5m (5-min -> hourly)
    pxb = defaultdict(list)
    for r in json.load(open(p_px)):
        dt = datetime.fromisoformat(r["Minutes5UTC"]).replace(tzinfo=timezone.utc)
        if dt.astimezone(CET).year == 2025:
            pxb[int(dt.timestamp()) // 3600 * 3600].append(r)

    def pser(k):
        return np.array([np.mean([float(x[k] or 0.0) for x in pxb[h]]) if h in pxb else np.nan for h in hs], dtype=float)

    lt100 = pser("ProductionLt100MW")
    ge100 = pser("ProductionGe100MW")
    woff = pser("OffshoreWindPower")
    won = pser("OnshoreWindPower")
    sol = pser("SolarPower")
    ex = {
        "DE": pser("ExchangeGermany"),
        "NO": pser("ExchangeNorway"),
        "SE": pser("ExchangeSweden"),
        "GB": pser("ExchangeGreatBritain"),
        "NL": pser("ExchangeNetherlands"),
        "DK2": pser("ExchangeGreatBelt"),
    }
    tot_ex = sum(ex.values())  # + = import into DK1
    tot_prod = lt100 + ge100 + woff + won + sol
    load = tot_prod + tot_ex
    nl = load - woff - won - sol
    has_px = np.isfinite(load) & (load > 500.0)

    # Direct territorial generation & CO2 from DeclarationProduction (125% CHP allocation)
    t_co2_b = defaultdict(float)
    t_fos_b = defaultdict(float)
    t_coal_b = defaultdict(float)
    t_gas_b = defaultdict(float)
    t_wst_b = defaultdict(float)
    t_fuel_tot = defaultdict(float)
    t_co2_tot = defaultdict(float)
    for r in json.load(open(p_dp)):
        if r.get("DeliveryType") != "Grid":
            continue
        dt = datetime.fromisoformat(r["HourUTC"]).replace(tzinfo=timezone.utc)
        if dt.astimezone(CET).year != 2025:
            continue
        hk = int(dt.timestamp())
        mwh = float(r["Production_MWh"] or 0.0)
        ef = float(r["CO2PerkWh"] or 0.0)
        pt = r["ProductionType"]
        t_co2_b[hk] += mwh * ef
        t_fuel_tot[pt] += mwh
        t_co2_tot[pt] += mwh * ef
        if pt in ("Coal", "FossilGas", "Fossil Oil", "Waste"):
            t_fos_b[hk] += mwh
        if pt == "Coal":
            t_coal_b[hk] += mwh
        if pt == "FossilGas":
            t_gas_b[hk] += mwh
        if pt == "Waste":
            t_wst_b[hk] += mwh

    terr_co2 = np.array([t_co2_b[h] if h in t_co2_b else np.nan for h in hs], dtype=float)
    terr_fos = np.array([t_fos_b[h] if h in t_fos_b else np.nan for h in hs], dtype=float)
    has_dp = np.isfinite(terr_co2)
    valid = has_co2 & has_px & has_dp

    # Fill tiny 44-hr Energinet feed outage linearly only for non-regression arrays (load/nl/cons_ci)
    idx_all = np.arange(8760)
    co2_cons_fill = np.interp(idx_all, idx_all[has_co2], co2_raw[has_co2])
    load_fill = np.interp(idx_all, idx_all[has_px], load[has_px])
    nl_fill = np.interp(idx_all, idx_all[has_px], nl[has_px])
    tot_ex_fill = np.interp(idx_all, idx_all[has_px], tot_ex[has_px])

    # Load N1 A/S 2025 official DatahubPricelist (ex-VAT, DKK/kWh -> DKK/MWh)
    n1_recs = json.load(open(p_n1))["records"]
    n1_rates = {}
    for code in ("B1D", "B2D", "CD"):
        day_map = {}
        for r in n1_recs:
            if r["ChargeTypeCode"] != code:
                continue
            d0 = datetime.fromisoformat(r["ValidFrom"]).date()
            d1 = datetime.fromisoformat(r["ValidTo"]).date() if r["ValidTo"] else date(2026, 1, 1)
            prices_24 = [float(r[f"Price{i}"]) * 1000.0 for i in range(1, 25)]  # DKK/MWh
            d = d0
            while d < d1 and d.year == 2025:
                day_map[d] = prices_24
                d += timedelta(days=1)
        # Note: API query end=2025-12-31T00:00 omitted Wed 2025-12-31; identical weekday profile to Tue 2025-12-30
        if date(2025, 12, 31) not in day_map:
            assert date(2025, 12, 30) in day_map
            day_map[date(2025, 12, 31)] = day_map[date(2025, 12, 30)]
        assert len(day_map) == 365, f"N1 {code}: {len(day_map)} days"
        n1_rates[code] = np.array([day_map[dl.date()][dl.hour] for dl in dt_loc], dtype=float)

    # N1 B1 EFF (Effektbetaling B høj, P1D = DKK/kW/day -> DKK/MW-yr)
    b1_eff_yr = 0.0
    for r in n1_recs:
        if r["ChargeTypeCode"] == "B1 EFF":
            d0 = datetime.fromisoformat(r["ValidFrom"]).date()
            d1 = datetime.fromisoformat(r["ValidTo"]).date() if r["ValidTo"] else date(2026, 1, 1)
            days = (min(d1, date(2026, 1, 1)) - max(d0, date(2025, 1, 1))).days
            b1_eff_yr += days * float(r["Price1"]) * 1000.0  # DKK/MW-yr

    # 2024 DK1 replication arrays (Elspotprices + CO2Emis 2024)
    dk24_dkk, dk24_eur = {}, {}
    for r in el:
        dt = datetime.fromisoformat(r["HourUTC"]).replace(tzinfo=timezone.utc)
        if dt.astimezone(CET).year == 2024:
            ts = int(dt.timestamp())
            dk24_dkk[ts] = float(r["SpotPriceDKK"])
            dk24_eur[ts] = float(r["SpotPriceEUR"])
    hs24 = sorted(dk24_dkk)
    assert len(hs24) == 8784
    c24b = defaultdict(list)
    for r in json.load(open(os.path.join(data_dir, "dk1_co2emis_2024.json"))):
        dt = datetime.fromisoformat(r["Minutes5UTC"]).replace(tzinfo=timezone.utc)
        if dt.astimezone(CET).year == 2024 and r["CO2Emission"] is not None:
            c24b[int(dt.timestamp()) // 3600 * 3600].append(float(r["CO2Emission"]))
    c24_raw = np.array([np.mean(c24b[h]) if h in c24b else np.nan for h in hs24])
    ok24 = np.isfinite(c24_raw)
    c24_fill = np.interp(np.arange(8784), np.arange(8784)[ok24], c24_raw[ok24])

    return dict(
        hs=hs, dt_utc=dt_utc, dt_loc=dt_loc, price_dkk=price_dkk, price_eur=price_eur,
        q4_15=q4_15, cut=cut, max_ec_diff=max_ec_diff,
        co2_cons=co2_raw, co2_cons_fill=co2_cons_fill, has_co2=has_co2,
        tot_prod=tot_prod, load=load, load_fill=load_fill, nl=nl, nl_fill=nl_fill,
        ex=ex, tot_ex=tot_ex, tot_ex_fill=tot_ex_fill,
        woff=woff, won=won, sol=sol,
        terr_co2=terr_co2, terr_fos=terr_fos, valid=valid,
        t_fuel_tot=dict(t_fuel_tot), t_co2_tot=dict(t_co2_tot),
        n1_b1d=n1_rates["B1D"], n1_b2d=n1_rates["B2D"], n1_cd=n1_rates["CD"], b1_eff_yr=b1_eff_yr,
        y24_dkk=np.array([dk24_dkk[h] for h in hs24]),
        y24_eur=np.array([dk24_eur[h] for h in hs24]),
        y24_co2=c24_fill, y24_co2_valid=int(ok24.sum()),
        shas={k: sha256_prefix(v) for k, v in dict(
            elspot=p_el, dayahead=p_da, co2emis25=p_c25,
            co2emis24=os.path.join(data_dir, "dk1_co2emis_2024.json"),
            prodex=p_px, decl_prod=p_dp, n1_pricelist=p_n1, ec_dk1=p_ec,
        ).items()},
    )


def load_pl_2025(data_dir):
    """Load complete 35,040 15-min & 8,760 CET hours of 2025 PL data + 2024 replication."""
    p_rce = os.path.join(data_dir, "pl_pse_rce_2025.json")
    p_his = os.path.join(data_dir, "pl_pse_his_2025.json")
    p_red = os.path.join(data_dir, "pl_pse_redoze_2025.json")
    p_ecp = os.path.join(data_dir, "ec_pl_power_2025.json")
    p_ecpr = os.path.join(data_dir, "ec_pl_price_2025.json")
    p_ecp24 = os.path.join(data_dir, "ec_pl_power_2024.json")
    p_ecpr24 = os.path.join(data_dir, "ec_pl_price_2024.json")

    rce_15, rce_hb = {}, defaultdict(list)
    for r in json.load(open(p_rce)):
        ts_s = int(datetime.fromisoformat(r["dtime_utc"]).replace(tzinfo=timezone.utc).timestamp()) - 900
        if datetime.fromtimestamp(ts_s, timezone.utc).astimezone(WAR).year == 2025:
            val = float(r["rce_pln"])
            rce_15[ts_s] = val
            rce_hb[ts_s // 3600 * 3600].append(val)
    qs = sorted(rce_15)
    hs = sorted(rce_hb)
    assert len(qs) == 35040 and len(hs) == 8760, f"PL PSE counts: {len(qs)}, {len(hs)}"
    price_15 = np.array([rce_15[q] for q in qs], dtype=float)
    price_h = np.array([np.mean(rce_hb[h]) for h in hs], dtype=float)
    dt_utc = [datetime.fromtimestamp(h, timezone.utc) for h in hs]
    dt_loc = [d.astimezone(WAR) for d in dt_utc]

    # PSE official non-market renewable curtailment (poze-redoze; API stores negative MW -> flip to positive curtailed MW!)
    curt_pv_15, curt_wi_15 = {}, {}
    curt_pv_b, curt_wi_b = defaultdict(list), defaultdict(list)
    for r in json.load(open(p_red)):
        ts_s = int(datetime.fromisoformat(r["dtime_utc"]).replace(tzinfo=timezone.utc).timestamp()) - 900
        if datetime.fromtimestamp(ts_s, timezone.utc).astimezone(WAR).year == 2025:
            pv_c = -(float(r["pv_red_balance"] or 0.0) + float(r["pv_red_network"] or 0.0))
            wi_c = -(float(r["wi_red_balance"] or 0.0) + float(r["wi_red_network"] or 0.0))
            curt_pv_15[ts_s] = max(0.0, pv_c)
            curt_wi_15[ts_s] = max(0.0, wi_c)
            curt_pv_b[ts_s // 3600 * 3600].append(max(0.0, pv_c))
            curt_wi_b[ts_s // 3600 * 3600].append(max(0.0, wi_c))
    assert len(curt_pv_15) == 35040
    curt_pv_h = np.array([np.mean(curt_pv_b[h]) for h in hs], dtype=float)
    curt_wi_h = np.array([np.mean(curt_wi_b[h]) for h in hs], dtype=float)
    curt_tot_h = curt_pv_h + curt_wi_h
    curt_tot_15 = np.array([curt_pv_15[q] + curt_wi_15[q] for q in qs], dtype=float)

    # Energy-Charts PL 2025 15-min generation mix
    ecp = json.load(open(p_ecp))
    ec_ts = np.array(ecp["unix_seconds"], dtype=np.int64)
    ec_hb = defaultdict(list)
    for i, t in enumerate(ec_ts):
        ec_hb[int(t) // 3600 * 3600].append(i)
    m_raw = {x["name"]: np.array([0.0 if v is None else float(v) for v in x["data"]], dtype=float)
             for x in ecp["production_types"]}

    def hser(name):
        a = m_raw[name]
        return np.array([a[ec_hb[h]].mean() for h in hs], dtype=float)

    gen_keys = [
        "Fossil brown coal / lignite", "Fossil hard coal", "Fossil gas",
        "Fossil coal-derived gas", "Fossil oil", "Others",
        "Biomass", "Other renewables", "Hydro Run-of-River",
        "Hydro water reservoir", "Hydro pumped storage", "Wind onshore", "Solar",
    ]
    gen = {k: hser(k) for k in gen_keys}
    tot_gen = sum(gen[k] for k in gen_keys)
    load = hser("Load")
    ps_c = hser("Hydro pumped storage consumption")  # negative
    xb = hser("Cross border electricity trading")    # + = net import (verified corr=0.974)
    nl = load - gen["Wind onshore"] - gen["Solar"]
    co2_rate = sum(gen[k] * ef for k, ef in EF_PL.items())  # kg/h
    co2_no_oth = co2_rate - gen["Others"] * EF_PL["Others"]
    fos = sum(gen[k] for k in ("Fossil brown coal / lignite", "Fossil hard coal",
                               "Fossil gas", "Fossil coal-derived gas", "Fossil oil"))
    valid = np.isfinite(load) & (load > 5000.0)

    # Cross-check PSE rce-pln vs EC PL EUR price
    ecpr = json.load(open(p_ecpr))
    epb = defaultdict(list)
    for u, v in zip(ecpr["unix_seconds"], ecpr["price"]):
        if v is not None:
            epb[int(u) // 3600 * 3600].append(float(v))
    ec_eur_h = np.array([np.mean(epb[h]) for h in hs], dtype=float)
    corr_ec = float(np.corrcoef(price_h, ec_eur_h * FX_EUR_PLN)[0, 1])

    # 2024 EC PL replication (8,784 hrs, EUR converted via ECB 2024/2025 FX ref -> use 2025 EUR->PLN 4.2397 proxy clearly labeled!)
    ep24 = json.load(open(p_ecpr24))
    p24_b = defaultdict(list)
    for u, v in zip(ep24["unix_seconds"], ep24["price"]):
        if v is not None:
            dt = datetime.fromtimestamp(int(u), timezone.utc)
            if dt.astimezone(WAR).year == 2024:
                p24_b[int(u) // 3600 * 3600].append(float(v))
    hs24 = sorted(p24_b)
    assert len(hs24) == 8784
    y24_eur = np.array([np.mean(p24_b[h]) for h in hs24], dtype=float)
    y24_pln_proxy = y24_eur * FX_EUR_PLN

    return dict(
        qs=qs, hs=hs, dt_utc=dt_utc, dt_loc=dt_loc,
        price_15=price_15, price_h=price_h, ec_eur_h=ec_eur_h, corr_ec=corr_ec,
        curt_pv_h=curt_pv_h, curt_wi_h=curt_wi_h, curt_tot_h=curt_tot_h, curt_tot_15=curt_tot_15,
        gen=gen, tot_gen=tot_gen, load=load, nl=nl, xb=xb, ps_net=gen["Hydro pumped storage"] + ps_c,
        co2_rate=co2_rate, co2_no_oth=co2_no_oth, fos=fos, valid=valid,
        y24_eur=y24_eur, y24_pln_proxy=y24_pln_proxy,
        shas={k: sha256_prefix(v) for k, v in dict(
            pse_rce=p_rce, pse_his=p_his, pse_redoze=p_red,
            ec_power25=p_ecp, ec_price25=p_ecpr, ec_power24=p_ecp24, ec_price24=p_ecpr24,
        ).items()},
    )


def build_dk1_mefs(dk, shift_h=0):
    """Build DK1 territorial (DeclarationProduction) and consumption-based (CO2Emis) MEFs."""
    T = 8760
    p = dk["price_eur"]
    t_co2 = dk["terr_co2"].copy()
    t_fos = dk["terr_fos"].copy()
    c_rate = dk["co2_cons_fill"] * dk["load_fill"]
    nl = dk["nl_fill"].copy()
    ex_de = np.interp(np.arange(T), np.arange(T)[dk["valid"]], dk["ex"]["DE"][dk["valid"]])
    ex_no = np.interp(np.arange(T), np.arange(T)[dk["valid"]], dk["ex"]["NO"][dk["valid"]])
    ex_se = np.interp(np.arange(T), np.arange(T)[dk["valid"]], dk["ex"]["SE"][dk["valid"]])
    ex_gb = np.interp(np.arange(T), np.arange(T)[dk["valid"]], dk["ex"]["GB"][dk["valid"]])
    tot_ex = dk["tot_ex_fill"].copy()
    valid = dk["valid"].copy()

    if shift_h != 0:
        t_co2 = np.roll(t_co2, shift_h)
        t_fos = np.roll(t_fos, shift_h)
        c_rate = np.roll(c_rate, shift_h)
        nl = np.roll(nl, shift_h)
        ex_de = np.roll(ex_de, shift_h)
        ex_no = np.roll(ex_no, shift_h)
        ex_se = np.roll(ex_se, shift_h)
        ex_gb = np.roll(ex_gb, shift_h)
        tot_ex = np.roll(tot_ex, shift_h)
        valid = np.roll(valid, shift_h)

    terr_avg = float(np.nansum(dk["terr_co2"]) / np.nansum(dk["tot_prod"]))
    cons_avg = float(np.sum(dk["co2_cons_fill"] * dk["load_fill"]) / np.sum(dk["load_fill"]))
    vd = valid[1:] & valid[:-1]
    dt_c = np.diff(np.nan_to_num(t_co2))
    dt_f = np.diff(np.nan_to_num(t_fos))
    dc_r = np.diff(c_rate)
    dnl = np.diff(nl)
    dde, dno, dse, dgb = np.diff(ex_de), np.diff(ex_no), np.diff(ex_se), np.diff(ex_gb)
    dp = p[1:]

    bins = [
        ("<= 0", lambda x: x <= 0.0),
        ("(0, 50]", lambda x: (x > 0.0) & (x <= 50.0)),
        ("(50, 100]", lambda x: (x > 50.0) & (x <= 100.0)),
        ("(100, 150]", lambda x: (x > 100.0) & (x <= 150.0)),
        ("> 150", lambda x: x > 150.0),
    ]
    rows = []
    tf_pb, tnl_pb, cnl_pb = np.zeros(T), np.zeros(T), np.zeros(T)
    for lbl, fn in bins:
        md = fn(dp) & vd
        ml = fn(p)
        stf = fit_ols_slope(dt_f[md], dt_c[md])
        stnl = fit_ols_slope(dnl[md], dt_c[md])
        scnl = fit_ols_slope(dnl[md], dc_r[md])
        tf_pb[ml] = stf
        tnl_pb[ml] = stnl
        cnl_pb[ml] = scnl
        rows.append(dict(
            label=lbl, n=int(md.sum()), s_tf=stf, s_tnl=stnl, s_cnl=scnl,
            dfos=fit_ols_slope(dnl[md], dt_f[md]),
            dde=fit_ols_slope(dnl[md], dde[md]), dno=fit_ols_slope(dnl[md], dno[md]),
            dse=fit_ols_slope(dnl[md], dse[md]), dgb=fit_ols_slope(dnl[md], dgb[md]),
        ))

    # Surplus/curtailment proxy on DK1 <= 0 EUR: fraction absorbed within net-export headroom (-tot_ex > 0)
    # Note: EDS does NOT publish metered DK1 wind/solar curtailment; this is a transparent export-headroom proxy!
    neg_le0 = p <= 0.0
    exp_head = np.maximum(0.0, -tot_ex_fill_or(tot_ex))
    f10 = np.where(neg_le0, np.minimum(exp_head / 10.0, 1.0), 0.0)
    f100 = np.where(neg_le0, np.minimum(exp_head / 100.0, 1.0), 0.0)
    f1000 = np.where(neg_le0, np.minimum(exp_head / 1000.0, 1.0), 0.0)

    mefs = dict(
        ConsAvg=np.full(T, cons_avg),
        TerrAvg=np.full(T, terr_avg),
        TerrFoss=tf_pb,
        CurtP0=np.where(neg_le0, 0.0, tf_pb),
        Curt10=tf_pb * (1.0 - f10),
        Curt100=tf_pb * (1.0 - f100),
        Curt1000=tf_pb * (1.0 - f1000),
        CurtNL=np.where(neg_le0, 0.0, tnl_pb),
        ConsNL=cnl_pb,
        CurtConsNL=np.where(neg_le0, 0.0, cnl_pb),
        ConsHr=dk["co2_cons_fill"] if shift_h == 0 else np.roll(dk["co2_cons_fill"], shift_h),
    )
    return mefs, rows, cons_avg, terr_avg


def tot_ex_fill_or(arr):
    return np.nan_to_num(arr, nan=0.0)


def build_pl_mefs(pl, shift_h=0):
    """Build PL empirical OLS-with-intercept MEFs + official PSE poze-redoze curtailment scoring."""
    T = 8760
    p = pl["price_h"]
    co2 = pl["co2_rate"].copy()
    fos = pl["fos"].copy()
    nl = pl["nl"].copy()
    lig = pl["gen"]["Fossil brown coal / lignite"].copy()
    hc = pl["gen"]["Fossil hard coal"].copy()
    gas = pl["gen"]["Fossil gas"].copy()
    ps = pl["ps_net"].copy()
    xb = pl["xb"].copy()
    curt = pl["curt_tot_h"].copy()
    valid = pl["valid"].copy()

    if shift_h != 0:
        co2 = np.roll(co2, shift_h)
        fos = np.roll(fos, shift_h)
        nl = np.roll(nl, shift_h)
        lig = np.roll(lig, shift_h)
        hc = np.roll(hc, shift_h)
        gas = np.roll(gas, shift_h)
        ps = np.roll(ps, shift_h)
        xb = np.roll(xb, shift_h)
        valid = np.roll(valid, shift_h)

    avg_ci = float(pl["co2_rate"].sum() / pl["tot_gen"].sum())
    avg_no_oth = float(pl["co2_no_oth"].sum() / pl["tot_gen"].sum())
    vd = valid[1:] & valid[:-1]
    dco2, dfos, dnl, dlig, dhc, dgas, dps, dxb = (np.diff(a) for a in (co2, fos, nl, lig, hc, gas, ps, xb))
    dp = p[1:]
    bins = [
        ("<= 0", lambda x: x <= 0.0),
        ("(0, 200]", lambda x: (x > 0.0) & (x <= 200.0)),
        ("(200, 400]", lambda x: (x > 200.0) & (x <= 400.0)),
        ("(400, 600]", lambda x: (x > 400.0) & (x <= 600.0)),
        ("(600, 900]", lambda x: (x > 600.0) & (x <= 900.0)),
        ("> 900", lambda x: x > 900.0),
    ]
    rows = []
    f_pb, nl_pb = np.zeros(T), np.zeros(T)
    for lbl, fn in bins:
        md = fn(dp) & vd
        ml = fn(p)
        sf = fit_ols_slope(dfos[md], dco2[md])
        sn = fit_ols_slope(dnl[md], dco2[md])
        f_pb[ml] = sf
        nl_pb[ml] = sn
        rows.append(dict(
            label=lbl, n=int(md.sum()), s_fos=sf, s_nl=sn,
            dlig=fit_ols_slope(dnl[md], dlig[md]),
            dhc=fit_ols_slope(dnl[md], dhc[md]),
            dgas=fit_ols_slope(dnl[md], dgas[md]),
            dps=fit_ols_slope(dnl[md], dps[md]),
            dimp=fit_ols_slope(dnl[md], dxb[md]),
        ))

    neg_le0 = p <= 0.0
    # (a) RCE <= 0 gated official PSE curtailment (matches AU_NEM convention)
    f10 = np.where(neg_le0, np.minimum(curt / 10.0, 1.0), 0.0)
    f100 = np.where(neg_le0, np.minimum(curt / 100.0, 1.0), 0.0)
    f1000 = np.where(neg_le0, np.minimum(curt / 1000.0, 1.0), 0.0)
    # (b) Ungated official PSE curtailment (captures 62.8% of poze-redoze occurring at RCE > 0!)
    fa10 = np.minimum(curt / 10.0, 1.0)
    fa100 = np.minimum(curt / 100.0, 1.0)
    fa1000 = np.minimum(curt / 1000.0, 1.0)

    mefs = dict(
        AvgCI=np.full(T, avg_ci),
        Foss=f_pb,
        NL=nl_pb,
        CurtP0=np.where(neg_le0, 0.0, f_pb),
        Curt10=f_pb * (1.0 - f10),
        Curt100=f_pb * (1.0 - f100),
        Curt1000=f_pb * (1.0 - f1000),
        CurtAll10=f_pb * (1.0 - fa10),
        CurtAll100=f_pb * (1.0 - fa100),
        CurtAll1000=f_pb * (1.0 - fa1000),
        CurtNL=np.where(neg_le0, 0.0, nl_pb),
        CurtNL_All100=nl_pb * (1.0 - fa100),
    )
    return mefs, rows, avg_ci, avg_no_oth


def score(res, mefs, gas_ef=GAS_EF_HHV):
    return {k: (fsum(v * res["e"]) + gas_ef * res["g"].sum()) / 1000.0 for k, v in mefs.items()}


def pl_b23_masks(dt_loc):
    wd = np.array([d.weekday() < 5 and d.date() not in PL_HOLIDAYS_2025 for d in dt_loc])
    hr = np.array([d.hour for d in dt_loc])
    mo = np.array([d.month for d in dt_loc])
    morn = wd & (hr >= 7) & (hr < 13)
    win = np.isin(mo, [10, 11, 12, 1, 2, 3])
    aft = wd & ((win & (hr >= 16) & (hr < 21)) | ((~win) & (hr >= 19) & (hr < 22)))
    moc_pk = wd & (hr >= 7) & (hr < 22)
    moc_off = wd & (~moc_pk)
    sol_mid = (hr >= 10) & (hr < 16)
    return morn, aft, moc_pk, moc_off, sol_mid


def pl_k_tier(e_arr, moc_pk, moc_off):
    """Statutory art. 70a capacity-fee flatness classification K1-K4."""
    avg_pk = float(e_arr[moc_pk].mean())
    avg_of = float(e_arr[moc_off].mean())
    if avg_of < 1e-6:
        return "K4", 999.0
    delta_pct = 100.0 * (avg_pk - avg_of) / avg_of
    if delta_pct < 5.0:
        return "K1", delta_pct
    if delta_pct < 10.0:
        return "K2", delta_pct
    if delta_pct < 15.0:
        return "K3", delta_pct
    return "K4", delta_pct


def run_audit(data_dir):
    print("=" * 106)
    print("DENMARK (DK1, DKK ex-VAT) & POLAND (PL, PLN net) 2024-2025 INDUSTRIAL HEAT-PUMP & TES AUDIT")
    print("=" * 106)
    dk = load_dk1_2025(data_dir)
    pl = load_pl_2025(data_dir)
    ts_dk = [d.timestamp() for d in dk["dt_utc"]]
    ts_pl = [d.timestamp() for d in pl["dt_utc"]]

    print("\n[0] Data provenance & completeness (SHA-256 prefixes)")
    print("  DK1:", dk["shas"])
    print(f"    DK1 8,760 CET hrs, Q4 15-min={len(dk['q4_15'])}, EDS-vs-EC max_diff={dk['max_ec_diff']:.6f} EUR/MWh")
    print(f"    DK1 valid CO2/Prodex/DeclProd={dk['valid'].sum()}/8,760 (46 excluded from OLS: 44 CO2Emis/Prodex outage + 1 missing DeclProd + 1 DST glitch)")
    print(f"    DK1 N1 2025 DatahubPricelist: B1 EFF={dk['b1_eff_yr']:,.2f} DKK/MW-yr; B1D max={dk['n1_b1d'].max():.2f}, CD max={dk['n1_cd'].max():.2f} DKK/MWh")
    print("  PL :", pl["shas"])
    print(f"    PL PSE rce-pln: 35,040 15-min / 8,760 hrs, corr vs EC*4.2397 = {pl['corr_ec']:.5f}")
    print(f"    PL PSE poze-redoze 2025: PV={pl['curt_pv_h'].sum()/1000:.1f} GWh, Wind={pl['curt_wi_h'].sum()/1000:.1f} GWh, TOT={pl['curt_tot_h'].sum()/1000:.1f} GWh")
    curt_tot = pl["curt_tot_h"].sum()
    p_pl = pl["price_h"]
    print(f"    PL curtailment price shares: RCE<=0: {100*pl['curt_tot_h'][p_pl<=0].sum()/curt_tot:.1f}% | "
          f"<=50: {100*pl['curt_tot_h'][p_pl<=50].sum()/curt_tot:.1f}% | "
          f"<=100: {100*pl['curt_tot_h'][p_pl<=100].sum()/curt_tot:.1f}% | "
          f">100: {100*pl['curt_tot_h'][p_pl>100].sum()/curt_tot:.1f}%")

    # ERA5 temperatures & Lorenz-Carnot COPs
    print("\n[1] 2025 ERA5 ambient temperatures & Lorenz-Carnot COP (eta_L=0.50, 5K pinches)")
    era5_dk, era5_pl = {}, {}
    for city in ("dk_aarhus", "dk_esbjerg"):
        t, sh = load_era5_utc(data_dir, city, ts_dk)
        c60, c75, c90 = lorenz_cop(t, 60.0), lorenz_cop(t, 75.0), lorenz_cop(t, 90.0)
        era5_dk[city] = (t, c60, c75, c90)
        print(f"  DK1 {city:<11} (sha={sh}): T={t.min():5.1f}..{t.max():4.1f} C (mean {t.mean():4.1f}) | "
              f"60C={c60.mean():.3f}  75C={c75.mean():.3f}  90C={c90.mean():.3f} (min {c90.min():.3f})")
    for city in ("pl_katowice", "pl_lodz", "pl_warsaw"):
        t, sh = load_era5_utc(data_dir, city, ts_pl)
        c60, c75, c90 = lorenz_cop(t, 60.0), lorenz_cop(t, 75.0), lorenz_cop(t, 90.0)
        era5_pl[city] = (t, c60, c75, c90)
        print(f"  PL  {city:<11} (sha={sh}): T={t.min():5.1f}..{t.max():4.1f} C (mean {t.mean():4.1f}) | "
              f"60C={c60.mean():.3f}  75C={c75.mean():.3f}  90C={c90.mean():.3f} (min {c90.min():.3f})")

    # Empirical MEF regressions
    dk_mefs, dk_rows, dk_cons_avg, dk_terr_avg = build_dk1_mefs(dk)
    pl_mefs, pl_rows, pl_avg, pl_avg_no_oth = build_pl_mefs(pl)
    print(f"\n[2] 2025 Empirical OLS-with-intercept MEFs")
    print(f"  DK1: mean={dk['price_dkk'].mean():.2f} DKK/MWh ({dk['price_eur'].mean():.2f} EUR/MWh) | "
          f"<0: {(dk['price_eur']<0).sum()} ({100*(dk['price_eur']<0).mean():.2f}%) | <=0: {(dk['price_eur']<=0).sum()} ({100*(dk['price_eur']<=0).mean():.2f}%) | "
          f"ConsAvg={dk_cons_avg:.1f}, TerrAvg={dk_terr_avg:.1f} kg/MWh")
    print(f"    {'Bin (EUR)':<12} {'n':>5} {'dT/dF':>7} {'dT/dNL':>7} {'dC/dNL':>7} {'dFos':>6} {'dDE':>6} {'dNO':>6} {'dSE':>6} {'dGB':>6}")
    for r in dk_rows:
        print(f"    {r['label']:<12} {r['n']:5d} {r['s_tf']:7.1f} {r['s_tnl']:7.1f} {r['s_cnl']:7.1f} "
              f"{r['dfos']:6.2f} {r['dde']:6.2f} {r['dno']:6.2f} {r['dse']:6.2f} {r['dgb']:6.2f}")

    # DK1 negative-price import/export check (explaining dCons/dNL!)
    neg_dk = dk["price_eur"] <= 0.0
    ex_de_neg = np.nanmean(dk["ex"]["DE"][neg_dk])
    ex_no_neg = np.nanmean(dk["ex"]["NO"][neg_dk])
    print(f"    DK1 mean flows during <=EUR 0: DE={ex_de_neg:+.0f} MW, NO={ex_no_neg:+.0f} MW, "
          f"TotEx={np.nanmean(dk['tot_ex'][neg_dk]):+.0f} MW (+ = import), "
          f"Wind+Sol={np.nanmean((dk['woff']+dk['won']+dk['sol'])[neg_dk]):.0f} MW")

    print(f"\n  PL : mean={pl['price_h'].mean():.2f} PLN/MWh (min {pl['price_h'].min():.2f}, max {pl['price_h'].max():.2f}) | "
          f"<0: {(pl['price_h']<0).sum()} ({100*(pl['price_h']<0).mean():.2f}%) | <=0: {(pl['price_h']<=0).sum()} ({100*(pl['price_h']<=0).mean():.2f}%) | "
          f"AvgCI={pl_avg:.1f} (excl.Others={pl_avg_no_oth:.1f}) kg/MWh")
    print(f"    {'Bin (PLN)':<12} {'n':>5} {'dCO2/dF':>8} {'dCO2/dNL':>8} {'dLig':>6} {'dHC':>6} {'dGas':>6} {'dPS':>6} {'dImp':>6}")
    for r in pl_rows:
        print(f"    {r['label']:<12} {r['n']:5d} {r['s_fos']:8.1f} {r['s_nl']:8.1f} "
              f"{r['dlig']:6.2f} {r['dhc']:6.2f} {r['dgas']:6.2f} {r['dps']:6.2f} {r['dimp']:6.2f}")

    # =========================================================================
    # [3] DK1 ALL-ELECTRIC AUDIT (DKK, ex-VAT)
    # =========================================================================
    print("\n" + "-" * 106)
    print("[3] DENMARK DK1 ALL-ELECTRIC TARIFF AUDIT (DKK, ex-VAT, 95% RTE, 0.1%/h loss)")
    print("-" * 106)
    dk_hp = tuple(x * FX_EUR_DKK for x in HP_CAPEX_EUR)
    dk_tes = TES_CAPEX_EUR * FX_EUR_DKK
    dk_nl_sc = np.zeros(8760, dtype=bool)
    dk_nl_sc[np.argsort(dk["nl_fill"])[-200:]] = True
    dk_levy = DK_TSO_DKK_MWH + DK_ELAFGIFT_PROC_DKK_MWH  # 139.00 DKK/MWh

    def run_dk_block(label, cop_val, cap_mw, tes_mwh):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (8760,))
        min_cap = float(np.max(1.0 / cop_arr))
        base_e = 1.0 / cop_arr
        p0 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw), store=0.0)
        p1 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw),
                   store=tes_mwh, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        sp = dk["price_dkk"]
        b1d, b2d, cd, eff = dk["n1_b1d"], dk["n1_b2d"], dk["n1_cd"], dk["b1_eff_yr"]
        all_h = np.ones(8760, dtype=bool)
        pos_h = sp > 0.0
        # Revenue-neutral top200_nl replacing N1 B-høj (B1D + B1 EFF)
        ref_b1 = fsum(b1d * base_e) + eff * float(base_e.max())
        top200_rate = ref_b1 / float(base_e[dk_nl_sc].max())
        # Static fixed-price contract + N1 C (blind to negative spot!)
        static_c = np.full(8760, float(sp.mean())) + dk_levy + cd
        dcap_th = max(0.0, cap_mw - min_cap) * float(cop_arr.mean())
        capex_lo = dcap_th * dk_hp[0] + tes_mwh * dk_tes
        capex_hi = dcap_th * dk_hp[2] + tes_mwh * dk_tes
        print(f"\n  --- DK1 {label} (min_cap={min_cap:.3f} MW_e, ref N1 B1={ref_b1:,.0f} DKK/yr, top200={top200_rate:,.0f} DKK/MW-yr) ---")
        print(f"  {'Tariff':<22} {'Bill DKK':>11} {'Saved DKK':>10} {'Save%':>6} {'Pk':>5} "
              f"{'ConsHr':>7} {'TerrF':>7} {'CurtP0':>7} {'C1000':>7} {'CurtNL':>7} {'ConsNL':>7} {'Paybk':>9}")
        cases = [
            ("spot_only", sp, [], sp <= 0.0),
            ("spot+tso+tax", sp + dk_levy, [], (sp + dk_levy) <= 0.0),
            ("n1_b_hoj (actual)", sp + dk_levy + b1d, [(all_h, eff)], (sp + dk_levy + b1d) <= 0.0),
            ("n1_b_lav (actual)", sp + dk_levy + b2d, [], (sp + dk_levy + b2d) <= 0.0),
            ("n1_c (17-21 peak)", sp + dk_levy + cd, [], (sp + dk_levy + cd) <= 0.0),
            ("n1_b1_neg_exempt", sp + dk_levy + np.where(sp <= 0.0, 0.0, b1d), [(pos_h, eff)],
             (sp + dk_levy <= 0.0)),
            ("top200_nl (rev-neut)", sp + dk_levy, [(dk_nl_sc, top200_rate)],
             (sp + dk_levy <= 0.0) & (~dk_nl_sc)),
            ("static_spot+n1_c", static_c, [], np.zeros(8760, dtype=bool)),
        ]
        max_reb = 0.0
        for name, lp, dt_list, nd in cases:
            r0 = solve_lp(p0, lp, dt_list, nd)
            r1 = solve_lp(p1, lp, dt_list, nd)
            max_reb = max(max_reb, r0["abs_err"], r1["abs_err"])
            c0, c1 = score(r0, dk_mefs), score(r1, dk_mefs)
            sav = r0["cost"] - r1["cost"]
            pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 else "n/a"
            print(f"  {name:<22} {r1['cost']:11,.0f} {sav:10,.0f} {100*sav/max(r0['cost'],1):5.1f}% "
                  f"{r1['peak_mw']:4.2f} "
                  f"{pct('ConsHr'):+6.2f}% {pct('TerrFoss'):+6.2f}% {pct('CurtP0'):+6.2f}% "
                  f"{pct('Curt1000'):+6.2f}% {pct('CurtNL'):+6.2f}% {pct('ConsNL'):+6.2f}% {pb:>9}")
        print(f"    [check] max re-bill abs error = DKK {max_reb:.4f}/yr")

    run_dk_block("Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0)
    run_dk_block("Const COP=2.5, 0.8/12", 2.5, 0.8, 12.0)
    run_dk_block("Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0)
    run_dk_block("Aarhus ERA5 90C, 0.8/8", era5_dk["dk_aarhus"][3], 0.8, 8.0)
    run_dk_block("Aarhus ERA5 75C, 0.8/8", era5_dk["dk_aarhus"][2], 0.8, 8.0)
    run_dk_block("Esbjerg ERA5 90C, 0.8/8", era5_dk["dk_esbjerg"][3], 0.8, 8.0)

    # =========================================================================
    # [4] PL ALL-ELECTRIC AUDIT (PLN, net/ex-VAT)
    # =========================================================================
    print("\n" + "-" * 106)
    print("[4] POLAND PL ALL-ELECTRIC TARIFF AUDIT (PLN net, 95% RTE, 0.1%/h loss, PSE rce-pln & poze-redoze)")
    print("-" * 106)
    pl_hp = tuple(x * FX_EUR_PLN for x in HP_CAPEX_EUR)
    pl_tes = TES_CAPEX_EUR * FX_EUR_PLN
    pl_nl_sc = np.zeros(8760, dtype=bool)
    pl_nl_sc[np.argsort(pl["nl"])[-200:]] = True
    morn, aft, moc_pk, moc_off, sol_mid = pl_b23_masks(pl["dt_loc"])
    b23_var = np.where(aft, PL_B23_AFT, np.where(morn, PL_B23_MORN, PL_B23_OFF))
    b23_var_alt = np.where(aft, PL_B23_AFT_ALT, np.where(morn, PL_B23_MORN, PL_B23_OFF))
    moc_k1 = np.where(moc_pk, PL_MOC_BASE * PL_MOC_MULT["K1"], 0.0)
    moc_k4 = np.where(moc_pk, PL_MOC_BASE * PL_MOC_MULT["K4"], 0.0)
    moc_sol = np.where(moc_pk & (~sol_mid), PL_MOC_BASE * PL_MOC_MULT["K4"], 0.0)

    def run_pl_block(label, cop_val, cap_mw, tes_mwh, b23_v=b23_var):
        cop_arr = np.broadcast_to(np.asarray(cop_val, float), (8760,))
        min_cap = float(np.max(1.0 / cop_arr))
        base_e = 1.0 / cop_arr
        p0 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw), store=0.0)
        p1 = Plant(demand=1.0, cop=cop_arr, import_cap=max(min_cap * 1.001, cap_mw),
                   store=tes_mwh, charge=1.0, discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        rce = pl["price_h"]
        all_h = np.ones(8760, dtype=bool)
        pos_h = rce > 0.0
        # Flat baseline qualifies for K1 (0% peak-vs-off-peak delta)
        ref_b23_k1 = fsum((b23_v + moc_k1) * base_e) + PL_B23_CAP_MW_YR * float(base_e.max())
        top200_k1 = ref_b23_k1 / float(base_e[pl_nl_sc].max())
        static_b23_k4 = np.full(8760, float(rce.mean())) + PL_FLAT_LEVIES + b23_v + moc_k4

        dcap_th = max(0.0, cap_mw - min_cap) * float(cop_arr.mean())
        capex_lo = dcap_th * pl_hp[0] + tes_mwh * pl_tes
        capex_hi = dcap_th * pl_hp[2] + tes_mwh * pl_tes
        print(f"\n  --- PL {label} (min_cap={min_cap:.3f} MW_e, ref B23+K1={ref_b23_k1:,.0f} PLN/yr, top200={top200_k1:,.0f} PLN/MW-yr) ---")
        print(f"  {'Tariff':<22} {'Bill PLN':>11} {'Saved PLN':>10} {'Save%':>6} {'Pk':>5} {'K_ex':>5} "
              f"{'AvgCI':>7} {'Foss':>7} {'Curt10':>7} {'C1000':>7} {'CAll10':>7} {'CurtNL':>7} {'Paybk':>9}")
        cases = [
            ("rce_only", rce, [], rce <= 0.0),
            ("rce+levies", rce + PL_FLAT_LEVIES, [], (rce + PL_FLAT_LEVIES) <= 0.0),
            ("pge_b23_k1 (actual)", rce + PL_FLAT_LEVIES + b23_v + moc_k1, [(all_h, PL_B23_CAP_MW_YR)],
             (rce + PL_FLAT_LEVIES + b23_v + moc_k1) <= 0.0),
            ("pge_b23_k4 (full)", rce + PL_FLAT_LEVIES + b23_v + moc_k4, [(all_h, PL_B23_CAP_MW_YR)],
             (rce + PL_FLAT_LEVIES + b23_v + moc_k4) <= 0.0),
            ("pge_b23_k4_sol_ex", rce + PL_FLAT_LEVIES + b23_v + moc_sol, [(all_h, PL_B23_CAP_MW_YR)],
             (rce + PL_FLAT_LEVIES + b23_v + moc_sol) <= 0.0),
            ("pge_b23_neg_exempt", rce + PL_FLAT_LEVIES + np.where(rce <= 0.0, 0.0, b23_v + moc_k1),
             [(pos_h, PL_B23_CAP_MW_YR)], (rce + PL_FLAT_LEVIES) <= 0.0),
            ("top200_nl (rev-neut)", rce + PL_FLAT_LEVIES, [(pl_nl_sc, top200_k1)],
             (rce + PL_FLAT_LEVIES <= 0.0) & (~pl_nl_sc)),
            ("static_rce+b23_k4", static_b23_k4, [(all_h, PL_B23_CAP_MW_YR)], np.zeros(8760, dtype=bool)),
        ]
        max_reb = 0.0
        for name, lp, dt_list, nd in cases:
            r0 = solve_lp(p0, lp, dt_list, nd)
            r1 = solve_lp(p1, lp, dt_list, nd)
            max_reb = max(max_reb, r0["abs_err"], r1["abs_err"])
            c0, c1 = score(r0, pl_mefs), score(r1, pl_mefs)
            sav = r0["cost"] - r1["cost"]
            kt, kd = pl_k_tier(r1["e"], moc_pk, moc_off)
            pct = lambda k: 100.0 * (c1[k] - c0[k]) / max(c0[k], 1e-6)
            pb = f"{capex_lo/sav:.1f}-{capex_hi/sav:.1f}" if sav > 0 else "n/a"
            print(f"  {name:<22} {r1['cost']:11,.0f} {sav:10,.0f} {100*sav/max(r0['cost'],1):5.1f}% "
                  f"{r1['peak_mw']:4.2f} {kt:>5} "
                  f"{pct('AvgCI'):+6.2f}% {pct('Foss'):+6.2f}% {pct('Curt10'):+6.2f}% "
                  f"{pct('Curt1000'):+6.2f}% {pct('CurtAll10'):+6.2f}% {pct('CurtNL'):+6.2f}% {pb:>9}")
            if name in ("rce_only", "pge_b23_k1 (actual)", "pge_b23_k4 (full)", "top200_nl (rev-neut)"):
                print(f"    -> ex-post art.70a delta={kd:+.1f}% ({kt}), CAll100={pct('CurtAll100'):+.2f}%, CAll1000={pct('CurtAll1000'):+.2f}%")
        print(f"    [check] max re-bill abs error = PLN {max_reb:.4f}/yr")

    run_pl_block("Const COP=2.5, 0.8/8", 2.5, 0.8, 8.0)
    run_pl_block("Const COP=2.5, 0.8/12", 2.5, 0.8, 12.0)
    run_pl_block("Const COP=2.5, 1.6/8", 2.5, 1.6, 8.0)
    run_pl_block("Katowice ERA5 90C, 0.8/8", era5_pl["pl_katowice"][3], 0.8, 8.0)
    run_pl_block("Katowice ERA5 75C, 0.8/8", era5_pl["pl_katowice"][2], 0.8, 8.0)
    run_pl_block("Warsaw ERA5 90C, 0.8/8", era5_pl["pl_warsaw"][3], 0.8, 8.0)
    run_pl_block("Alt PGE branch (160.78 aft), Const 0.8/8", 2.5, 0.8, 8.0, b23_v=b23_var_alt)

    # =========================================================================
    # [5] 15-MIN VS HOURLY, 2024 VS 2025, MILP CROSS-CHECK, & +-1H ROBUSTNESS
    # =========================================================================
    print("\n" + "-" * 106)
    print("[5] 15-MIN VS HOURLY, EXACT HiGHS MILP CROSS-CHECK, 2024 REPLICATION & +-1h MEF ROBUSTNESS")
    print("-" * 106)
    p0_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
    p1_c = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                 eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)

    # PL full-year 15-min (35,040) vs hourly (8,760)
    dt = 0.25
    p15 = Plant(demand=dt, cop=2.5, import_cap=0.8 * dt, store=8.0, charge=dt, discharge=dt,
                eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION ** dt)
    p15_0 = Plant(demand=dt, cop=2.5, import_cap=0.8 * dt, store=0.0)
    r15_0 = solve_lp(p15_0, pl["price_15"], no_dis_mask=(pl["price_15"] <= 0.0))
    r15_1 = solve_lp(p15, pl["price_15"], no_dis_mask=(pl["price_15"] <= 0.0))
    rh_0 = solve_lp(p0_c, pl["price_h"], no_dis_mask=(pl["price_h"] <= 0.0))
    rh_1 = solve_lp(p1_c, pl["price_h"], no_dis_mask=(pl["price_h"] <= 0.0))
    s15, sh = r15_0["cost"] - r15_1["cost"], rh_0["cost"] - rh_1["cost"]
    print(f"  PL 2025 full-year 15-min (35,040): sav PLN {s15:,.0f} (<=0_E={100*r15_1['e'][pl['price_15']<=0].sum()/r15_1['elec_mwh']:.1f}%) vs "
          f"1h sav PLN {sh:,.0f} (<=0_E={100*rh_1['e'][pl['price_h']<=0].sum()/rh_1['elec_mwh']:.1f}%) | diff={100*(s15-sh)/sh:+.2f}%")

    # DK1 Q4 2025 (post Oct 1 15-min MTU transition!) 15-min (8,836) vs hourly (2,209)
    q4_ts = sorted(dk["q4_15"])
    dk_q4_15 = np.array([dk["q4_15"][t][0] for t in q4_ts], dtype=float)  # DKK
    h_q4_mask = np.array([h >= dk["cut"] for h in dk["hs"]])
    dk_q4_h = dk["price_dkk"][h_q4_mask]
    rq15_0 = solve_lp(p15_0, dk_q4_15, no_dis_mask=(dk_q4_15 <= 0.0))
    rq15_1 = solve_lp(p15, dk_q4_15, no_dis_mask=(dk_q4_15 <= 0.0))
    rqh_0 = solve_lp(p0_c, dk_q4_h, no_dis_mask=(dk_q4_h <= 0.0))
    rqh_1 = solve_lp(p1_c, dk_q4_h, no_dis_mask=(dk_q4_h <= 0.0))
    dq15, dqh = rq15_0["cost"] - rq15_1["cost"], rqh_0["cost"] - rqh_1["cost"]
    print(f"  DK1 Q4 2025 15-min (8,836, Oct 1 MTU): sav DKK {dq15:,.0f} (<0={100*(dk_q4_15<0).mean():.2f}%) vs "
          f"1h (2,209) sav DKK {dqh:,.0f} | diff={100*(dq15-dqh)/dqh:+.2f}%")

    # Exact HiGHS MILP cross-check on BOTH DK1 (521 <=0 hrs) and PL (356 <=0 hrs)
    for lbl, arr, cur in [("DK1", dk["price_dkk"], "DKK"), ("PL ", pl["price_h"], "PLN")]:
        mm = Model(p1_c, 8760)
        res_u = linprog(mm.cost_vector(arr), A_eq=mm.A, b_eq=mm.b, bounds=np.c_[mm.lb, mm.ub], method="highs")
        sim_u = float(np.max(np.minimum(res_u.x[mm.blocks["c"]], res_u.x[mm.blocks["d"]])))
        rg = solve_lp(p1_c, arr, no_dis_mask=(arr <= 0.0))
        m_obj, m_sim, nbin, m_negd = solve_milp_check(p1_c, arr)
        print(f"  MILP {lbl}: unguard {cur} {res_u.fun:,.2f} (sim={sim_u:.2f}) | "
              f"guard {cur} {rg['cost']:,.2f} (sim={rg['max_sim']:.1e}) | "
              f"MILP({nbin} bin) {cur} {m_obj:,.2f} (sim={m_sim:.1e}, neg_dis={m_negd:.1f}) | diff={rg['cost']-m_obj:+.2f}")

    # 2024 vs 2025 replication (wholesale hourly)
    r24_0 = solve_lp(p0_c, dk["y24_dkk"], no_dis_mask=(dk["y24_dkk"] <= 0.0))
    r24_1 = solve_lp(p1_c, dk["y24_dkk"], no_dis_mask=(dk["y24_dkk"] <= 0.0))
    dc24_0 = fsum(dk["y24_co2"] * r24_0["e"]) / 1000.0
    dc24_1 = fsum(dk["y24_co2"] * r24_1["e"]) / 1000.0
    print(f"  2024 DK1 (8,784 h, <0={(dk['y24_eur']<0).sum()}, <=0={(dk['y24_eur']<=0).sum()}, mean={dk['y24_eur'].mean():.2f} EUR): "
          f"sav DKK {r24_0['cost']-r24_1['cost']:,.0f}, ConsHr={100*(dc24_1-dc24_0)/dc24_0:+.2f}% (valid CO2Emis={dk['y24_co2_valid']}/8,784)")
    p24_0 = solve_lp(p0_c, pl["y24_pln_proxy"], no_dis_mask=(pl["y24_pln_proxy"] <= 0.0))
    p24_1 = solve_lp(p1_c, pl["y24_pln_proxy"], no_dis_mask=(pl["y24_pln_proxy"] <= 0.0))
    sf_pl = float(np.median(pl_mefs["Foss"]))
    neg24_pl = pl["y24_pln_proxy"] <= 0.0
    pc0 = fsum(np.where(neg24_pl, 0.0, sf_pl) * p24_0["e"])
    pc1 = fsum(np.where(neg24_pl, 0.0, sf_pl) * p24_1["e"])
    print(f"  2024 PL  (8,784 h, EC EURx4.2397 proxy, <0={(pl['y24_eur']<0).sum()}, <=0={neg24_pl.sum()}, mean={pl['y24_eur'].mean():.2f} EUR): "
          f"sav PLN {p24_0['cost']-p24_1['cost']:,.0f}, CurtP0_proxy={100*(pc1-pc0)/pc0:+.2f}%")

    # +-1h MEF clock-shift robustness
    print("  MEF ±1h clock-shift robustness (wholesale, 0.8/8, Const COP=2.5):")
    r0d = solve_lp(p0_c, dk["price_dkk"], no_dis_mask=(dk["price_dkk"] <= 0.0))
    r1d = solve_lp(p1_c, dk["price_dkk"], no_dis_mask=(dk["price_dkk"] <= 0.0))
    d_line = []
    for sh_h in (-1, 0, +1):
        ms, *_ = build_dk1_mefs(dk, shift_h=sh_h)
        c0, c1 = score(r0d, ms), score(r1d, ms)
        d_line.append(f"{sh_h:+d}h: CurtP0={100*(c1['CurtP0']-c0['CurtP0'])/c0['CurtP0']:+.2f}%/CurtNL={100*(c1['CurtNL']-c0['CurtNL'])/c0['CurtNL']:+.2f}%")
    print("    DK1: " + " | ".join(d_line))
    p_line = []
    for sh_h in (-1, 0, +1):
        ms, *_ = build_pl_mefs(pl, shift_h=sh_h)
        c0, c1 = score(rh_0, ms), score(rh_1, ms)
        p_line.append(f"{sh_h:+d}h: C10={100*(c1['Curt10']-c0['Curt10'])/c0['Curt10']:+.2f}%/C1k={100*(c1['Curt1000']-c0['Curt1000'])/c0['Curt1000']:+.2f}%")
    print("    PL : " + " | ".join(p_line))

    # =========================================================================
    # [6] HYBRID GAS-BOILER DISPLACEMENT & THERMODYNAMIC BREAK-EVEN COP_be
    # =========================================================================
    print("\n" + "-" * 106)
    print("[6] HYBRID HP+TES VS 100% GAS BOILER (eta_HHV=0.81 [=0.90 LHV], 224.0 kg CO2/MWh_th)")
    print("-" * 106)
    g_co2_base = 8760.0 * GAS_EF_TH / 1000.0  # 1,962.24 tCO2/yr
    print(f"  Gas baseline CO2 = {g_co2_base:,.1f} tCO2/yr")
    print(f"  DK1 COP_be: ConsAvg={dk_cons_avg/GAS_EF_TH:.2f}, TerrAvg={dk_terr_avg/GAS_EF_TH:.2f}, "
          f"TerrFoss_med={np.median(dk_mefs['TerrFoss'])/GAS_EF_TH:.2f}")
    print(f"  PL  COP_be: AvgCI={pl_avg/GAS_EF_TH:.2f}, Foss_range={np.min(pl_mefs['Foss'])/GAS_EF_TH:.2f}-{np.max(pl_mefs['Foss'])/GAS_EF_TH:.2f}, "
          f"NL_range={np.min(pl_mefs['NL'])/GAS_EF_TH:.2f}-{np.max(pl_mefs['NL'])/GAS_EF_TH:.2f}")

    # DK1 Hybrid (DKK)
    dk_gb_nonets = 8760.0 * DK_GAS_PRICE_NONETS / GAS_EFF_HHV
    dk_gb_ets = 8760.0 * DK_GAS_PRICE_ETS / GAS_EFF_HHV
    print(f"\n  DK1 Gas Boiler: Non-ETS (DK CO2-afgift 0.897/Nm3) = DKK {DK_GAS_PRICE_NONETS/GAS_EFF_HHV:.2f}/MWh_th (DKK {dk_gb_nonets:,.0f}/yr) | "
          f"EU ETS ref = DKK {DK_GAS_PRICE_ETS/GAS_EFF_HHV:.2f}/MWh_th (DKK {dk_gb_ets:,.0f}/yr)")
    for lbl, cop_arr, gp, base_cost, tn in [
        ("Aarhus 90C", era5_dk["dk_aarhus"][3], DK_GAS_PRICE_NONETS, dk_gb_nonets, "n1_b_hoj"),
        ("Aarhus 90C", era5_dk["dk_aarhus"][3], DK_GAS_PRICE_NONETS, dk_gb_nonets, "n1_c"),
        ("Aarhus 90C", era5_dk["dk_aarhus"][3], DK_GAS_PRICE_NONETS, dk_gb_nonets, "top200_nl"),
        ("Aarhus 90C (ETS)", era5_dk["dk_aarhus"][3], DK_GAS_PRICE_ETS, dk_gb_ets, "top200_nl"),
        ("Aarhus 60C", era5_dk["dk_aarhus"][1], DK_GAS_PRICE_NONETS, dk_gb_nonets, "top200_nl"),
        ("Waste-Heat 3.5", np.full(8760, 3.5), DK_GAS_PRICE_NONETS, dk_gb_nonets, "top200_nl"),
    ]:
        be = 1.0 / cop_arr
        pl_g = Plant(demand=1.0, cop=cop_arr, import_cap=0.8, gas=True, gas_eff=GAS_EFF_HHV,
                     gas_price=gp, gas_ef=GAS_EF_HHV, store=8.0, charge=1.0, discharge=1.0,
                     eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        sp = dk["price_dkk"]
        ref_b1 = fsum(dk["n1_b1d"] * be) + dk["b1_eff_yr"] * float(be.max())
        if tn == "n1_b_hoj":
            lp, dl = sp + dk_levy + dk["n1_b1d"], [(np.ones(8760, bool), dk["b1_eff_yr"])]
        elif tn == "n1_c":
            lp, dl = sp + dk_levy + dk["n1_cd"], []
        else:
            lp, dl = sp + dk_levy, [(dk_nl_sc, ref_b1 / float(be[dk_nl_sc].max()))]
        nd = (lp <= 0.0) & (~dk_nl_sc if tn == "top200_nl" else np.ones(8760, bool))
        rh = solve_lp(pl_g, lp, dl, nd)
        ch = score(rh, dk_mefs)
        sav = base_cost - rh["cost"]
        gsh = 100.0 * rh["gas_mwh"] * GAS_EFF_HHV / 8760.0
        cap_th = 0.8 * float(cop_arr.mean())
        clo = cap_th * dk_hp[0] + 8.0 * dk_tes
        chi = cap_th * dk_hp[2] + 8.0 * dk_tes
        pb = f"{clo/sav:.1f}-{chi/sav:.1f}" if sav > 0 else "n/a"
        print(f"    DK1 {lbl:<16} {tn:<10}: sav DKK {sav:10,.0f} gas={gsh:4.1f}% "
              f"ConsAvg={100*(ch['ConsAvg']-g_co2_base)/g_co2_base:+5.1f}% "
              f"TerrF={100*(ch['TerrFoss']-g_co2_base)/g_co2_base:+5.1f}% "
              f"CurtP0={100*(ch['CurtP0']-g_co2_base)/g_co2_base:+5.1f}% pb={pb} yr")

    # PL Hybrid (PLN) — THE VIC1 ANALOG TEST!
    pl_gb_nonets = 8760.0 * PL_GAS_PRICE_NONETS / GAS_EFF_HHV
    pl_gb_ets = 8760.0 * PL_GAS_PRICE_ETS / GAS_EFF_HHV
    print(f"\n  PL  Gas Boiler: Non-ETS (TGE 185.77+35) = PLN {PL_GAS_PRICE_NONETS/GAS_EFF_HHV:.2f}/MWh_th (PLN {pl_gb_nonets:,.0f}/yr) | "
          f"EU ETS (73.43 EUR/t) = PLN {PL_GAS_PRICE_ETS/GAS_EFF_HHV:.2f}/MWh_th (PLN {pl_gb_ets:,.0f}/yr)")
    for lbl, cop_arr, gp, base_cost, tn in [
        ("Katowice 90C", era5_pl["pl_katowice"][3], PL_GAS_PRICE_NONETS, pl_gb_nonets, "pge_b23_k1"),
        ("Katowice 90C", era5_pl["pl_katowice"][3], PL_GAS_PRICE_NONETS, pl_gb_nonets, "pge_b23_k4"),
        ("Katowice 90C", era5_pl["pl_katowice"][3], PL_GAS_PRICE_NONETS, pl_gb_nonets, "top200_nl"),
        ("Katowice 90C ETS", era5_pl["pl_katowice"][3], PL_GAS_PRICE_ETS, pl_gb_ets, "pge_b23_k1"),
        ("Katowice 90C ETS", era5_pl["pl_katowice"][3], PL_GAS_PRICE_ETS, pl_gb_ets, "top200_nl"),
        ("Katowice 75C", era5_pl["pl_katowice"][2], PL_GAS_PRICE_NONETS, pl_gb_nonets, "top200_nl"),
        ("Katowice 60C", era5_pl["pl_katowice"][1], PL_GAS_PRICE_NONETS, pl_gb_nonets, "top200_nl"),
        ("Waste-Heat 3.5", np.full(8760, 3.5), PL_GAS_PRICE_NONETS, pl_gb_nonets, "top200_nl"),
        ("Waste-Heat 4.0", np.full(8760, 4.0), PL_GAS_PRICE_NONETS, pl_gb_nonets, "top200_nl"),
    ]:
        be = 1.0 / cop_arr
        pl_g = Plant(demand=1.0, cop=cop_arr, import_cap=0.8, gas=True, gas_eff=GAS_EFF_HHV,
                     gas_price=gp, gas_ef=GAS_EF_HHV, store=8.0, charge=1.0, discharge=1.0,
                     eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        rce = pl["price_h"]
        ref_b23 = fsum((b23_var + moc_k1) * be) + PL_B23_CAP_MW_YR * float(be.max())
        if tn == "pge_b23_k1":
            lp, dl = rce + PL_FLAT_LEVIES + b23_var + moc_k1, [(np.ones(8760, bool), PL_B23_CAP_MW_YR)]
        elif tn == "pge_b23_k4":
            lp, dl = rce + PL_FLAT_LEVIES + b23_var + moc_k4, [(np.ones(8760, bool), PL_B23_CAP_MW_YR)]
        else:
            lp, dl = rce + PL_FLAT_LEVIES, [(pl_nl_sc, ref_b23 / float(be[pl_nl_sc].max()))]
        nd = (lp <= 0.0) & (~pl_nl_sc if tn == "top200_nl" else np.ones(8760, bool))
        rh = solve_lp(pl_g, lp, dl, nd)
        ch = score(rh, pl_mefs)
        sav = base_cost - rh["cost"]
        gsh = 100.0 * rh["gas_mwh"] * GAS_EFF_HHV / 8760.0
        cap_th = 0.8 * float(cop_arr.mean())
        clo = cap_th * pl_hp[0] + 8.0 * pl_tes
        chi = cap_th * pl_hp[2] + 8.0 * pl_tes
        pb = f"{clo/sav:.1f}-{chi/sav:.1f}" if sav > 0 else "n/a"
        print(f"    PL  {lbl:<16} {tn:<10}: sav PLN {sav:10,.0f} gas={gsh:4.1f}% "
              f"AvgCI={100*(ch['AvgCI']-g_co2_base)/g_co2_base:+5.1f}% "
              f"Foss={100*(ch['Foss']-g_co2_base)/g_co2_base:+5.1f}% "
              f"C10={100*(ch['Curt10']-g_co2_base)/g_co2_base:+5.1f}% "
              f"CAll10={100*(ch['CurtAll10']-g_co2_base)/g_co2_base:+5.1f}% "
              f"CurtNL={100*(ch['CurtNL']-g_co2_base)/g_co2_base:+5.1f}% pb={pb} yr")

    print("\nDONE DK1 & PL 2024-2025 AUDIT")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/tmp/rgw_heat/pl_dk")
    args = ap.parse_args()
    run_audit(args.data)


if __name__ == "__main__":
    main()
