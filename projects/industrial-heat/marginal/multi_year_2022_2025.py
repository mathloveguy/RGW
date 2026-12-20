"""4-year (2022-2025) multi-regime robustness audit across FR, DE-LU, ES & NL (EUR ex-VAT).

Tests whether P5's core rules survive extreme commodity, nuclear, solar & negative-price
regime shifts (2022 gas crisis -> 2023 correction -> 2024-2025 solar/negative-price surge):
  - All-electric HTHP (0.8/8, Const 2.5 & ERA5 90 C): spot vs Basis A Fix50+t200 vs top200_nl
  - Hybrid HTHP 90 C (0.8/8) vs E-boiler (2.0/8, eta=0.99, DEA 310.1 + P5 TES) across Non-ETS & EU ETS
  - Rolling ex-ante top200_nl (t-1 -> t) across all 12 transitions (2022->23, 2023->24, 2024->25)

Constant 2025 statutory tariff & tax policy is held fixed across 2022-2025 to isolate market,
generation-mix & weather shifts cleanly. Wholesale gas uses World Bank Pink Sheet TTF
(USD/MMBtu -> EUR/MWh_Hs via ECB annual EUR/USD) for FR/DE-LU/NL and MIBGAS PVB D+1 annual
report averages for ES; EU ETS uses primary EUA auction annual averages (EUR/tCO2).
Zero FX pooling, zero PJM data. Strictly CC BY 4.0 Energy-Charts /price (or public REE API for ES).

Run from repository root:
  python3 projects/industrial-heat/marginal/multi_year_2022_2025.py
"""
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

YEARS = (2022, 2023, 2024, 2025)
CET = ZoneInfo("Europe/Paris")
MAD = ZoneInfo("Europe/Madrid")
BER = ZoneInfo("Europe/Berlin")
AMS = ZoneInfo("Europe/Amsterdam")

# Official published 2022-2025 commodity series (EUR/MWh_Hs, EUR/tCO2)
# World Bank Pink Sheet Natural Gas (Europe, TTF) USD/MMBtu converted via ECB annual EUR/USD
# (1 MWh = 3.412142 MMBtu):
WB_TTF_USD = {2022: 40.34, 2023: 13.11, 2024: 10.96, 2025: 11.96}
ECB_EURUSD = {2022: 1.0530, 2023: 1.0813, 2024: 1.0824, 2025: 1.1300}
TTF_HS = {y: WB_TTF_USD[y] * 3.412142 / ECB_EURUSD[y] for y in YEARS}
# Official MIBGAS PVB D+1 annual report averages (EUR/MWh_Hs; Iberia LNG discount in 2022)
MIBGAS_HS = {2022: 98.10, 2023: 39.12, 2024: 34.61, 2025: 36.00}
# EU ETS (EUA) primary auction annual average (europa.eu / instrat.pl)
EUA_EUR_T = {2022: 80.18, 2023: 83.60, 2024: 64.76, 2025: 73.43}

# Shared boiler & technology basis (HHV consistent: eta_HHV = 0.81 == eta_LHV = 0.90)
GAS_EFF_HHV = 0.81
GAS_EF_TH = 224.0  # kg CO2/MWh_th
ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
RETENTION = 0.999

# DEA 2025 EUR / P5 technology CAPEX (for hybrid LCOH & payback, WACC=7%)
HP_CAPEX_EUR = (350_000.0, 550_000.0, 1_120_000.0)
TES_CAPEX_EUR = 50_000.0
EBOIL_CAPEX_MW_EUR = 94_960.0    # DEA 310.1 10 kV e-boiler (2025 EUR; raw EUR 80k 2019)
EBOIL_ETA = 0.99
WACC = 0.07
CRF_15 = WACC * (1.0 + WACC) ** 15 / ((1.0 + WACC) ** 15 - 1.0)
CRF_25 = WACC * (1.0 + WACC) ** 25 / ((1.0 + WACC) ** 25 - 1.0)

# Constant 2025 tariff & tax policy (EUR ex-VAT, isolating market/weather/mix shifts)
# R_ref calibrated on flat 0.40 MW_e / 3,504 MWh_e baseline (matching TARIFF_REVENUE_NEUTRAL.md / Westnetz MS)
GRIDS = {
    "FR": dict(
        tz=CET, city="fr_lyon", pp_prefix="fr", min_load=10000.0,
        r_ref=58_121.80, elec_levy=0.50,        # TURPE 7 LU ex-accise; ACCISE_EI 0.50
        gas_hub=TTF_HS, gas_toll=4.50, gas_tax_nonets=16.4348, gas_extra_ets_t=0.0,
        ef={"Fossil gas": 370.0, "Fossil hard coal": 950.0, "Fossil oil": 700.0, "Waste": 300.0, "Others": 300.0},
        neg_label="FR",
    ),
    "DE-LU": dict(
        tz=BER, city="de_ruhr", pp_prefix="de", min_load=15000.0,
        r_ref=111_964.00, elec_levy=13.03,      # Westnetz MS >=2500h (0.4*166,030 + 3,504*13); IND_LEVIES_2025
        gas_hub=TTF_HS, gas_toll=4.00, gas_tax_nonets=4.12 + 9.98, gas_tax_ets=4.12, gas_extra_ets_t=0.0,
        ef={"Fossil brown coal/lignite": 1100.0, "Fossil hard coal": 870.0, "Fossil gas": 385.0,
            "Fossil oil": 700.0, "Fossil coal-derived gas": 800.0, "Waste": 300.0, "Others": 600.0},
        neg_label="DE-LU",
    ),
    "ES": dict(
        tz=MAD, city="es_madrid", pp_prefix="es", min_load=10000.0,
        r_ref=44_916.03, elec_levy=0.00,        # 6.1TD flat ex-IEE (consistent with TARIFF_REVENUE_NEUTRAL.md)
        gas_hub=MIBGAS_HS, gas_toll=6.00, gas_tax_nonets=2.34, gas_extra_ets_t=0.0,
        ef={"Fossil gas": 370.0, "Fossil hard coal": 950.0, "Fossil oil": 700.0, "Waste": 300.0, "Others": 300.0},
        neg_label="ES",
    ),
    "NL": dict(
        tz=AMS, city="nl_rotterdam", pp_prefix="nl", min_load=5000.0,
        r_ref=107_318.40, elec_levy=3.21,       # Liander MS >136-2000 kW; EB Schijf 5 zakelijk 3.21
        gas_hub=TTF_HS, gas_toll=4.00, gas_tax_nonets=20.827, gas_extra_ets_t=21.14,  # NEa net 2025
        ef={"Fossil hard coal": 900.0, "Fossil gas": 385.0, "Fossil oil": 700.0, "Waste": 300.0, "Others": 300.0},
        neg_label="NL",
    ),
}


def sha12(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()[:12]


def lorenz_cop(t_air_c, t_sink_c=90.0, eta_l=0.50, pinch_sink=5.0, pinch_src=5.0):
    t_air_c = np.asarray(t_air_c, float)
    t_h = (t_sink_c + pinch_sink) + 273.15
    t_c = (t_air_c - pinch_src) + 273.15
    return eta_l * t_h / np.maximum(t_h - t_c, 1.0)


def fit_ols_slope(x, y):
    xm, ym = x - x.mean(), y - y.mean()
    den = float(xm @ xm)
    return float((xm @ ym) / den) if den > 1e-12 else 0.0


def find_existing(candidates):
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Missing cache file; tried {candidates}")


def load_era5_combined(city, target_hs):
    p2223 = f"/tmp/rgw_heat/multi_year/era5_{city}_2022_2023.json"
    p2425 = find_existing([
        f"/tmp/rgw_heat/fr/era5_{city}_2024_2025.json",
        f"/tmp/rgw_de_heat/era5_{city}_2024_2025.json",
        f"workspace/agy/industrial-heat/es/era5_{city}_2024_2025.json",
        f"/tmp/rgw_heat/nl_it/era5_{city}_2024_2025.json",
    ])
    tmap = {}
    for p in (p2223, p2425):
        d = json.load(open(p))
        off = int(d["utc_offset_seconds"])
        ts_list = d["hourly"]["time"]
        val_list = d["hourly"]["temperature_2m"]
        prev_u = None
        for ts, val in zip(ts_list, val_list):
            assert val is not None
            u = int(datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc).timestamp()) - off
            if prev_u is not None:
                assert u - prev_u == 3600, f"Non-hourly step in {p}: {u - prev_u}"
            prev_u = u
            tmap[u] = float(val)
    ks = np.array(sorted(tmap), dtype=float)
    vs = np.array([tmap[int(k)] for k in ks], dtype=float)
    req = np.asarray(target_hs, dtype=float)
    assert req[0] >= ks[0] - 3600.0 and req[-1] <= ks[-1] + 3600.0
    arr = np.interp(req, ks, vs)
    return arr, (sha12(p2223), sha12(p2425))


def load_prices(tag, yr, tz):
    my_dir = "/tmp/rgw_heat/multi_year"
    slug = {"FR": "fr", "DE-LU": "delu", "ES": "es", "NL": "nl"}[tag]
    cands = [
        f"{my_dir}/ec_price_{slug}_{yr}.json",
        f"/tmp/rgw_heat/fr/ec_price_{slug}_{yr}.json",
        f"/tmp/rgw_heat/nl_it/ec_{slug}_price_{yr}.json",
    ]
    for p in cands:
        if os.path.exists(p):
            d = json.load(open(p))
            assert "CC BY 4.0" in str(d.get("license_info", "")), f"Non-CC-BY-4.0 /price: {p}"
            pb = defaultdict(list)
            for u, v in zip(d["unix_seconds"], d["price"]):
                dt = datetime.fromtimestamp(int(u), timezone.utc)
                if dt.astimezone(tz).year == yr and v is not None:
                    pb[int(u) // 3600 * 3600].append(float(v))
            hs = sorted(pb)
            exp = 8784 if yr == 2024 else 8760
            assert len(hs) == exp, f"{tag} {yr}: expected {exp} hrs, got {len(hs)} from {p}"
            return hs, np.array([np.mean(pb[h]) for h in hs], dtype=float), sha12(p), "EC CC-BY-4.0"

    # Fallback: official REE apidatos.ree.es for Spain (flat list or list of monthly dicts with 'values')
    assert tag == "ES"
    p = find_existing([f"{my_dir}/ree_spot_{yr}.json", f"workspace/agy/industrial-heat/es/ree_spot_{yr}.json"])
    d = json.load(open(p))
    if isinstance(d, list) and len(d) > 0 and isinstance(d[0], dict) and "values" in d[0]:
        vals = [row for mm in d for row in mm["values"]]
    else:
        vals = d
    pb = defaultdict(list)
    for row in vals:
        dt = datetime.fromisoformat(row["datetime"]).astimezone(timezone.utc)
        if dt.astimezone(tz).year == yr and row.get("value") is not None:
            pb[int(dt.timestamp()) // 3600 * 3600].append(float(row["value"]))
    hs = sorted(pb)
    exp = 8784 if yr == 2024 else 8760
    assert len(hs) == exp, f"REE {tag} {yr}: expected {exp}, got {len(hs)} from {p}"
    return hs, np.array([np.mean(pb[h]) for h in hs], dtype=float), sha12(p), "REE"


def load_pp(tag, yr, hs, cfg):
    c = cfg["pp_prefix"]
    p = find_existing([
        f"/tmp/rgw_heat/multi_year/ec_pp_{c}_{yr}.json",
        f"/tmp/rgw_heat/fr/ec_pp_{c}_{yr}.json",
        f"workspace/agy/industrial-heat/es/ec_public_power_{c}_{yr}.json",
        f"/tmp/rgw_heat/nl_it/ec_{c}_power_{yr}.json",
    ])
    pp = json.load(open(p))
    pts = np.array(pp["unix_seconds"], dtype=np.int64)
    hidx = defaultdict(list)
    for i, u in enumerate(pts):
        hidx[int(u) // 3600 * 3600].append(i)
    raw = {x["name"]: np.array([np.nan if v is None else float(v) for v in x["data"]], dtype=float)
           for x in pp["production_types"]}

    def hser(name):
        if name not in raw:
            return np.full(len(hs), np.nan)
        a = raw[name]
        return np.array([np.nanmean(a[hidx[h]]) if h in hidx and np.any(np.isfinite(a[hidx[h]])) else np.nan for h in hs])

    skip = {"Load", "Residual load", "Cross border electricity trading",
            "Hydro pumped storage consumption", "Battery Consumption",
            "Renewable share of load", "Renewable share of generation"}
    gen = {k: np.nan_to_num(hser(k), nan=0.0) for k in raw if k not in skip}
    tot_gen = sum(gen.values())
    load = hser("Load")
    wnd = gen.get("Wind onshore", 0.0) + gen.get("Wind offshore", 0.0)
    sol = gen.get("Solar", 0.0)
    nl = load - wnd - sol
    ef = cfg["ef"]
    co2_rate = sum(gen[k] * e for k, e in ef.items() if k in gen)
    co2_no_oth = co2_rate - gen.get("Others", 0.0) * ef.get("Others", 0.0)
    fos_keys = [k for k in ef if k in gen and k not in ("Waste", "Others")]
    fos = sum(gen[k] for k in fos_keys)
    valid = np.isfinite(load) & (load > cfg["min_load"]) & np.isfinite(nl)
    return dict(tot_gen=tot_gen, load=load, nl=nl, co2_rate=co2_rate, co2_no_oth=co2_no_oth,
                fos=fos, valid=valid, pp_sha=sha12(p))


def build_mefs(ds):
    p = ds["price"]
    T = len(p)
    co2, fos, nl, valid = ds["co2_rate"], ds["fos"], ds["nl"], ds["valid"]
    avg_ci = float(co2.sum() / ds["tot_gen"].sum())
    avg_no_oth = float(ds["co2_no_oth"].sum() / ds["tot_gen"].sum())
    vd = valid[1:] & valid[:-1]
    dco2, dfos, dnl = np.diff(co2), np.diff(fos), np.diff(nl)
    dp = p[1:]
    bins = [
        ("<=0", lambda x: x <= 0.0),
        ("(0,50]", lambda x: (x > 0.0) & (x <= 50.0)),
        ("(50,120]", lambda x: (x > 50.0) & (x <= 120.0)),
        (">120", lambda x: x > 120.0),
    ]
    f_pb, nl_pb = np.zeros(T), np.zeros(T)
    f_vals, nl_vals = [], []
    nl_le0 = 0.0
    nl_hi = 0.0
    for lbl, fn in bins:
        md = fn(dp) & vd
        ml = fn(p)
        if md.sum() >= 15 and float(np.var(dfos[md])) > 1e-6:
            sf = fit_ols_slope(dfos[md], dco2[md])
        else:
            sf = avg_ci
        if md.sum() >= 15 and float(np.var(dnl[md])) > 1e-6:
            sn = fit_ols_slope(dnl[md], dco2[md])
        else:
            sn = 0.0
        f_pb[ml] = sf
        nl_pb[ml] = sn
        if lbl != "<=0" and md.sum() >= 15:
            f_vals.append(sf)
        if md.sum() >= 15:
            nl_vals.append(sn)
        if lbl == "<=0":
            nl_le0 = sn
        if lbl == ">120":
            nl_hi = sn
    return dict(avg_ci=avg_ci, avg_no_oth=avg_no_oth, f_pb=f_pb, nl_pb=nl_pb,
                f_min=min(f_vals) if f_vals else avg_ci, f_max=max(f_vals) if f_vals else avg_ci,
                nl_min=min(nl_vals) if nl_vals else 0.0, nl_max=max(nl_vals) if nl_vals else 0.0,
                nl_le0=nl_le0, nl_hi=nl_hi)


def solve_lp(plant, lin_price, dem_terms=None, no_dis_mask=None):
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
    for msk, rate in dem_terms:
        rebill += rate * (float(e[msk].max()) if np.any(msk) else 0.0)
    abs_err = abs(rebill - cert["primal"])
    assert abs_err < 0.01, f"Re-bill err EUR {abs_err:.4f}"
    return dict(cost=float(cert["primal"]), e=e, g=g, max_sim=max_sim, abs_err=abs_err,
                elec_mwh=float(e.sum()), gas_mwh=float(g.sum()), peak_mw=float(e.max()))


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


def top200_mask_and_thr(ds):
    nl = np.where(np.isfinite(ds["nl"]), ds["nl"], -1e12)
    idx = np.argsort(nl)[-200:]
    m = np.zeros(len(nl), dtype=bool)
    m[idx] = True
    return m, float(nl[idx[0]])


def co2_deltas(e, g, base_e, base_g, p_eur, mf):
    de = e - base_e
    base_co2 = (base_e.sum() * mf["avg_ci"] + base_g.sum() * GAS_EF_TH) / 1000.0
    dg_t = (g.sum() - base_g.sum()) * GAS_EF_TH / 1000.0
    p0 = np.where(p_eur <= 0.0, 0.0, mf["f_pb"])
    return dict(
        avg=100.0 * (de.sum() * mf["avg_ci"] / 1000.0 + dg_t) / base_co2,
        foss=100.0 * (float(de @ mf["f_pb"]) / 1000.0 + dg_t) / base_co2,
        cp0=100.0 * (float(de @ p0) / 1000.0 + dg_t) / base_co2,
        cnl=100.0 * (float(de @ mf["nl_pb"]) / 1000.0 + dg_t) / base_co2,
    )


def gas_prices(cfg, yr):
    hub = cfg["gas_hub"][yr]
    nonets = (hub + cfg["gas_toll"] + cfg["gas_tax_nonets"]) / GAS_EFF_HHV
    ets_tax = cfg.get("gas_tax_ets", 0.0)
    ets = (hub + cfg["gas_toll"] + ets_tax) / GAS_EFF_HHV + (EUA_EUR_T[yr] + cfg["gas_extra_ets_t"]) * (GAS_EF_TH / 1000.0)
    return nonets, ets


def main():
    print("=" * 112)
    print("4-YEAR (2022-2025) MULTI-REGIME ROBUSTNESS AUDIT: FR, DE-LU, ES & NL (EUR ex-VAT, CONSTANT 2025 POLICY)")
    print("=" * 112)
    print("\n[0] Commodity & EU ETS series (EUR/MWh_Hs, EUR/tCO2):")
    for y in YEARS:
        print(f"  {y}: WB_TTF=${WB_TTF_USD[y]:.2f}/MMBtu / EURUSD {ECB_EURUSD[y]:.4f} = EUR {TTF_HS[y]:.2f}/MWh_Hs | "
              f"MIBGAS D+1 EUR {MIBGAS_HS[y]:.2f} | EU ETS EUR {EUA_EUR_T[y]:.2f}/tCO2")

    data = {}
    mefs = {}
    print("\n[1] 16 grid-year dataset completeness, SHA-256, negative prices, AvgCI, MEFs & COP_be")
    print(f"  {'Grid':5s} {'Yr':4s} {'Hrs':>4s} {'Mean':>6s} {'<=0':>7s} {'AvgCI':>6s} {'exOth':>6s} "
          f"{'dNL<=0':>6s} {'dNL>120':>7s} {'T_m':>5s} {'COP90':>5s} {'BE_Av':>5s} {'BE_Fo':>10s} {'BE_NL':>9s} {'SHAs (pr/pp/e22/e24)'}")
    for tag, cfg in GRIDS.items():
        data[tag], mefs[tag] = {}, {}
        for y in YEARS:
            hs, pr, pr_sha, pr_src = load_prices(tag, y, cfg["tz"])
            pp = load_pp(tag, y, hs, cfg)
            temps, e_shas = load_era5_combined(cfg["city"], hs)
            c90 = lorenz_cop(temps, 90.0)
            ds = dict(hs=hs, price=pr, temps=temps, c90=c90, pr_sha=pr_sha, pr_src=pr_src, e_shas=e_shas, **pp)
            mf = build_mefs(ds)
            data[tag][y], mefs[tag][y] = ds, mf
            n_le0 = int((pr <= 0.0).sum())
            print(f"  {tag:5s} {y} {len(hs):4d} {pr.mean():6.1f} {n_le0:3d}({100*n_le0/len(hs):4.1f}%) "
                  f"{mf['avg_ci']:6.1f} {mf['avg_no_oth']:6.1f} {mf['nl_le0']:6.1f} {mf['nl_hi']:7.1f} "
                  f"{temps.mean():5.1f} {c90.mean():5.3f} {mf['avg_ci']/GAS_EF_TH:5.2f} "
                  f"{mf['f_min']/GAS_EF_TH:4.2f}-{mf['f_max']/GAS_EF_TH:4.2f} "
                  f"{max(0,mf['nl_min'])/GAS_EF_TH:4.2f}-{mf['nl_max']/GAS_EF_TH:4.2f} "
                  f"{pr_sha}/{pp['pp_sha']}/{e_shas[0]}/{e_shas[1]} ({pr_src})")

    # [2] All-electric HTHP 0.8/8 (Const 2.5 & ERA5 90 C): Basis A Fix50+t200 vs spot+levy
    print("\n" + "-" * 112)
    print("[2] ALL-ELECTRIC HTHP 0.8/8 UNDER BASIS A Fix50+t200 (CONST 2025 TARIFF, 95% RTE, EUR ex-VAT)")
    print("-" * 112)
    print(f"  {'Grid':5s} {'Yr':4s} {'Case':10s} {'RefNet':>8s} {'Bill':>9s} {'Saved':>8s} {'Save%':>6s} {'AvgCI':>7s} {'Foss':>7s} {'CurtP0':>7s} {'CurtNL':>7s} {'Paybk':>9s}")
    max_err = 0.0
    for tag, cfg in GRIDS.items():
        fix_fee = 0.50 * cfg["r_ref"]
        for y in YEARS:
            ds, mf = data[tag][y], mefs[tag][y]
            T = len(ds["price"])
            t200, _ = top200_mask_and_thr(ds)
            t200_r = 0.50 * cfg["r_ref"] / 0.40  # calibrated on flat 0.40 MW_e
            for clbl, cop in [("Const2.5", 2.5), ("ERA5_90C", ds["c90"])]:
                cop_arr = np.full(T, cop) if np.isscalar(cop) else cop
                base_e = 1.0 / cop_arr
                min_cap = float(base_e.max())
                lin_p = ds["price"] + cfg["elec_levy"]
                pl = Plant(demand=1.0, cop=cop, import_cap=0.8, charge=1.0, discharge=1.0,
                           store=8.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
                sol = solve_lp(pl, lin_p, [(t200, t200_r)], no_dis_mask=(lin_p <= 0.0))
                max_err = max(max_err, sol["abs_err"])
                base_bill = float(fsum(lin_p * base_e)) + fix_fee + t200_r * float(base_e[t200].max())
                bill = sol["cost"] + fix_fee
                sav = base_bill - bill
                cd = co2_deltas(sol["e"], sol["g"], base_e, np.zeros(T), ds["price"], mf)
                add_mw = max(0.0, 0.8 - min_cap)
                pb_lo = (HP_CAPEX_EUR[0] * add_mw + TES_CAPEX_EUR * 8.0) / sav
                pb_hi = (HP_CAPEX_EUR[2] * add_mw + TES_CAPEX_EUR * 8.0) / sav
                print(f"  {tag:5s} {y} {clbl:10s} {cfg['r_ref']:8,.0f} {bill:9,.0f} {sav:8,.0f} {100*sav/base_bill:5.1f}% "
                      f"{cd['avg']:+6.2f}% {cd['foss']:+6.2f}% {cd['cp0']:+6.2f}% {cd['cnl']:+6.2f}% {pb_lo:4.1f}-{pb_hi:4.1f}")
    print(f"  [check] max re-bill err across 32 all-el solves = EUR {max_err:.6f}/yr")

    # [3] Hybrids: HTHP 90 C (0.8/8) & E-boiler (2.0/8) vs Gas Boiler (Non-ETS & EU ETS), Basis A Fix50+t200
    print("\n" + "-" * 112)
    print("[3] HYBRIDS: HTHP 90 C (0.8/8) & E-BOILER (2.0/8, eta=0.99) VS GAS BOILER (Basis A Fix50+t200, 25yr TES)")
    print("-" * 112)
    print(f"  {'Grid':5s} {'Yr':4s} {'Reg':6s} {'GasTh':>6s} {'Arch':9s} {'LCOH':>6s} {'Saved':>9s} {'Gas%':>5s} {'AvgCI':>6s} {'Foss':>6s} {'CurtNL':>6s} {'Paybk':>9s}")
    max_err_h = 0.0
    for tag, cfg in GRIDS.items():
        fix_fee = 0.50 * cfg["r_ref"]
        t200_r = 0.50 * cfg["r_ref"] / 0.40
        for y in YEARS:
            ds, mf = data[tag][y], mefs[tag][y]
            T = len(ds["price"])
            t200, _ = top200_mask_and_thr(ds)
            lin_p = ds["price"] + cfg["elec_levy"]
            g_non, g_ets = gas_prices(cfg, y)
            for reg, g_th in [("NonETS", g_non), ("ETS", g_ets)]:
                base_bill = T * g_th
                # (a) HTHP 90 C 0.8/8
                pl_hp = Plant(demand=1.0, cop=ds["c90"], import_cap=0.8, charge=1.0, discharge=1.0,
                              store=8.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION,
                              gas=True, gas_eff=1.0, gas_price=g_th, gas_ef=GAS_EF_TH)
                s_hp = solve_lp(pl_hp, lin_p, [(t200, t200_r)], no_dis_mask=(lin_p <= 0.0))
                max_err_h = max(max_err_h, s_hp["abs_err"])
                # Compare against 100% gas boiler (no Fix50 connection if all-gas)
                hp_bill = s_hp["cost"] + fix_fee
                if hp_bill >= base_bill:
                    hp_bill, s_hp = base_bill, dict(s_hp, e=np.zeros(T), g=np.ones(T), gas_mwh=float(T))
                sav_hp = base_bill - hp_bill
                cap_hp_mid = HP_CAPEX_EUR[1] * 0.8 + TES_CAPEX_EUR * 8.0
                lcoh_hp = (hp_bill + cap_hp_mid * CRF_15) / T
                cd_hp = co2_deltas(s_hp["e"], s_hp["g"], np.zeros(T), np.ones(T), ds["price"], mf)
                pb_hp = f"{(HP_CAPEX_EUR[0]*0.8+TES_CAPEX_EUR*8)/sav_hp:4.1f}-{(HP_CAPEX_EUR[2]*0.8+TES_CAPEX_EUR*8)/sav_hp:4.1f}" if sav_hp > 1 else "n/a"
                print(f"  {tag:5s} {y} {reg:6s} {g_th:6.1f} {'HP90_0.8':9s} {lcoh_hp:6.1f} {sav_hp:9,.0f} {100*s_hp['gas_mwh']/T:4.1f}% "
                      f"{cd_hp['avg']:+5.1f}% {cd_hp['foss']:+5.1f}% {cd_hp['cnl']:+5.1f}% {pb_hp:>9s}")

                # (b) E-boiler 2.0/8 (eta=0.99, charge=2.0*0.99=1.98 MW_th, discharge=1.0 MW_th)
                pl_eb = Plant(demand=1.0, cop=EBOIL_ETA, import_cap=2.0, charge=1.98, discharge=1.0,
                              store=8.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION,
                              gas=True, gas_eff=1.0, gas_price=g_th, gas_ef=GAS_EF_TH)
                s_eb = solve_lp(pl_eb, lin_p, [(t200, t200_r)], no_dis_mask=(lin_p <= 0.0))
                max_err_h = max(max_err_h, s_eb["abs_err"])
                eb_bill = s_eb["cost"] + fix_fee
                if eb_bill >= base_bill:
                    eb_bill, s_eb = base_bill, dict(s_eb, e=np.zeros(T), g=np.ones(T), gas_mwh=float(T))
                sav_eb = base_bill - eb_bill
                cap_eb = EBOIL_CAPEX_MW_EUR * 2.0 + TES_CAPEX_EUR * 8.0
                lcoh_eb = (eb_bill + cap_eb * CRF_25) / T
                cd_eb = co2_deltas(s_eb["e"], s_eb["g"], np.zeros(T), np.ones(T), ds["price"], mf)
                pb_eb = f"{cap_eb/sav_eb:4.1f} yr" if sav_eb > 1 else "n/a"
                print(f"  {tag:5s} {y} {reg:6s} {g_th:6.1f} {'EB_2.0/8':9s} {lcoh_eb:6.1f} {sav_eb:9,.0f} {100*s_eb['gas_mwh']/T:4.1f}% "
                      f"{cd_eb['avg']:+5.1f}% {cd_eb['foss']:+5.1f}% {cd_eb['cnl']:+5.1f}% {pb_eb:>9s}")
    print(f"  [check] max re-bill err across 64 hybrid solves = EUR {max_err_h:.6f}/yr")

    # [4] Rolling ex-ante top200_nl (t-1 -> t) across all 12 transitions
    print("\n" + "-" * 112)
    print("[4] ROLLING EX-ANTE top200_nl (t-1 -> t, ZERO PEEKING; ALL-ELECTRIC 0.8/8 CONST 2.5, Basis A Fix50+t200)")
    print("-" * 112)
    print(f"  {'Grid':5s} {'Trans':7s} {'Thr_t-1':>8s} {'Alerts':>6s} {'Prec':>6s} {'Rec':>6s} {'SavRet':>7s} {'OrcSav':>8s} {'CausSav':>8s} {'CNL_Orc':>8s} {'CNL_Cau':>8s}")
    for tag, cfg in GRIDS.items():
        fix_fee = 0.50 * cfg["r_ref"]
        t200_r = 0.50 * cfg["r_ref"] / 0.40
        for y0, y1 in [(2022, 2023), (2023, 2024), (2024, 2025)]:
            ds0, ds1, mf1 = data[tag][y0], data[tag][y1], mefs[tag][y1]
            T1 = len(ds1["price"])
            _, thr0 = top200_mask_and_thr(ds0)
            orc_m, _ = top200_mask_and_thr(ds1)
            nl1 = np.where(np.isfinite(ds1["nl"]), ds1["nl"], -1e12)
            cau_m = nl1 >= thr0
            hits = int((cau_m & orc_m).sum())
            n_al = int(cau_m.sum())
            prec = 100.0 * hits / n_al if n_al > 0 else 0.0
            rec = 100.0 * hits / 200.0

            lin_p = ds1["price"] + cfg["elec_levy"]
            base_e = np.full(T1, 0.40)
            pl = Plant(demand=1.0, cop=2.5, import_cap=0.8, charge=1.0, discharge=1.0,
                       store=8.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
            s_orc = solve_lp(pl, lin_p, [(orc_m, t200_r)], no_dis_mask=(lin_p <= 0.0))
            base_bill = float(fsum(lin_p * base_e)) + fix_fee + t200_r * 0.40
            orc_sav = base_bill - (s_orc["cost"] + fix_fee)

            # Causal operator optimizes against cau_m alert, THEN billed ex-post on actual orc_m!
            s_cau = solve_lp(pl, lin_p, [(cau_m, t200_r)], no_dis_mask=(lin_p <= 0.0))
            cau_actual_bill = (float(fsum(lin_p * s_cau["e"])) + fix_fee
                               + t200_r * float(s_cau["e"][orc_m].max()))
            cau_sav = base_bill - cau_actual_bill
            sav_ret = 100.0 * cau_sav / orc_sav if orc_sav > 0 else 0.0
            cd_o = co2_deltas(s_orc["e"], s_orc["g"], base_e, np.zeros(T1), ds1["price"], mf1)
            cd_c = co2_deltas(s_cau["e"], s_cau["g"], base_e, np.zeros(T1), ds1["price"], mf1)
            print(f"  {tag:5s} {y0}->{str(y1)[-2:]} {thr0:8,.0f} {n_al:6d} {prec:5.1f}% {rec:5.1f}% {sav_ret:6.1f}% "
                  f"{orc_sav:8,.0f} {cau_sav:8,.0f} {cd_o['cnl']:+7.2f}% {cd_c['cnl']:+7.2f}%")

    # [5] Exact HiGHS MILP spot-checks on highest-negative-price year per grid (wholesale 0.8/8)
    print("\n" + "-" * 112)
    print("[5] EXACT HiGHS MILP SPOT-CHECKS (HIGHEST <=0 YEAR PER GRID, WHOLESALE 0.8/8, CONST COP=2.5)")
    print("-" * 112)
    for tag in GRIDS:
        peak_y = max(YEARS, key=lambda yy: int((data[tag][yy]["price"] <= 0.0).sum()))
        pr = data[tag][peak_y]["price"]
        pl = Plant(demand=1.0, cop=2.5, import_cap=0.8, charge=1.0, discharge=1.0,
                   store=8.0, eta_c=ETA_C, eta_d=ETA_D, retention=RETENTION)
        g = solve_lp(pl, pr, no_dis_mask=(pr <= 0.0))
        mc, ms, nb, nd = solve_milp_check(pl, pr)
        print(f"  {tag:5s} {peak_y} ({nb:3d} <=0 bin): guard EUR {g['cost']:,.2f} (sim={g['max_sim']:.1e}) | "
              f"MILP EUR {mc:,.2f} (sim={ms:.1e}, neg_dis={nd:.1f}) | diff=EUR {g['cost']-mc:+.2f}")

    print("\nDONE 2022-2025 MULTI-YEAR ROBUSTNESS AUDIT")


if __name__ == "__main__":
    main()
