"""Real 2024-2025 Germany (DE-LU) industrial heat-pump, TES, §19 StromNEV & gas-boiler audit.

Evaluates flexible 1.0 MW_th (90 C) industrial process heat pumps with 8 MWh_th
thermal energy storage (95% round-trip efficiency, 0.1%/h standing loss) on
official Bundesnetzagentur SMARD.de hourly DE-LU Day-Ahead prices and generation
by fuel (2024-2025, Europe/Berlin CET/CEST exact DST alignment), Open-Meteo ERA5
German air-source COP(T_air) (Ruhr, Hamburg, Munich), published 2025 German
industrial grid fees (Westnetz MS/HS, 4-TSO HöS, §19 Abs. 2 S. 1 & S. 2 StromNEV),
BNetzA AgNes reform counterfactuals (Negative-Price-Exempt Leistungspreis and
revenue-neutral Top-200 Residual-Load scarcity adder), and 2025 Trading Hub
Europe (THE) + BEHG (€55/t) / EU ETS (€73.43/t) hybrid natural-gas boiler
displacement.

Every LP dispatch is certified via weak duality (gap < 1e-5), enforces zero
simultaneous charge/discharge (max(min(c, d)) < 1e-6, verified against HiGHS
MILP), and is independently re-billed directly from tariff rules (< 1e-5 rel err).
All outputs are modeled LP/MILP dispatches on a synthetic 1.0 MW_th process load
and do not represent metered site savings or realized emissions reductions.

Run from the repository root (pass --fetch once to cache SMARD & ERA5 inputs):
    python3 projects/industrial-heat/marginal/de_dispatch.py --de /tmp/rgw_de_heat --fetch
"""
import argparse
import concurrent.futures
import hashlib
import json
import time
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix

BER = ZoneInfo("Europe/Berlin")

# Official Bundesnetzagentur SMARD.de hourly DE-LU filter IDs
SMARD_FILTERS = {
    "price_delu": 4169,  # EPEX DE-LU Day-Ahead price (EUR/MWh)
    "load_total": 410,   # Total grid load (MWh)
    "load_resid": 4359,  # Residual load = Total load - Wind - Solar (MWh)
    "lignite": 1223,     # Braunkohle (MWh)
    "hard_coal": 4069,   # Steinkohle (MWh)
    "gas": 4071,         # Erdgas (MWh)
    "wind_on": 4067,     # Wind Onshore (MWh)
    "wind_off": 1225,    # Wind Offshore (MWh)
    "solar": 4068,       # Photovoltaik (MWh)
    "ps_gen": 4070,      # Pumped storage generation (MWh)
    "ps_load": 4387,     # Pumped storage consumption (MWh)
    "hydro": 1226,       # Hydro (MWh)
    "biomass": 4066,     # Biomass (MWh)
    "other_conv": 1227,  # Other conventional (MWh)
    "other_ren": 1228,   # Other renewable (MWh)
}

ERA5_DE_LOCS = {
    "era5_de_ruhr_2024_2025.json": (51.456, 7.012),     # Essen / Ruhr industrial hub
    "era5_de_hamburg_2024_2025.json": (53.551, 9.994),  # Hamburg northern wind/industrial hub
    "era5_de_munich_2024_2025.json": (48.135, 11.582),  # Munich southern solar/industrial hub
}

# UBA direct stack CO2 factors for German net electricity generation (kg CO2 / MWh_el)
EF_LIGNITE = 1100.0
EF_HARD_COAL = 870.0
EF_GAS = 385.0
EF_OTHER_CONV = 600.0
EF_CCGT_POST_COAL = 385.0

# 2025 German statutory electricity levies for manufacturing >1 GWh/yr (EUR/MWh, marginal):
# §9b StromStG relief (0.50) + KWKG (2.77) + Offshore-Netzumlage (8.16)
# + Aufschlag besondere Netznutzung >1 GWh Gr. B (0.50; first 1 GWh 15.58 = €15,080 fixed)
# + Konzessionsabgabe Sondervertragskunde (1.10)
STROMSTEUER_MFG = 0.50
KWKG_2025 = 2.77
OFFSHORE_2025 = 8.16
AUFSCHLAG_B_2025 = 0.50
KAV_SONDER = 1.10
IND_LEVIES_2025 = STROMSTEUER_MFG + KWKG_2025 + OFFSHORE_2025 + AUFSCHLAG_B_2025 + KAV_SONDER  # 13.03 EUR/MWh

# Published 2025 German RLM grid fees (EUR/MW-yr Leistungspreis, EUR/MWh Arbeitspreis)
# Westnetz GmbH Preisblatt 1 (eff. 1 Jan 2025; exact 2,500 h kink verified to €0.00):
WN_MS_HI = (166030.0, 13.00)  # Mittelspannung (MS) >= 2,500 h/a: 166.03 €/kW-a + 1.30 ct/kWh
WN_MS_LO = (21030.0, 71.00)   # Mittelspannung (MS) <  2,500 h/a:  21.03 €/kW-a + 7.10 ct/kWh
WN_HS_HI = (206880.0, 3.70)   # Hochspannung (HS)   >= 2,500 h/a: 206.88 €/kW-a + 0.37 ct/kWh
WN_HS_LO = (23130.0, 77.20)   # Hochspannung (HS)   <  2,500 h/a:  23.13 €/kW-a + 7.72 ct/kWh
# Bundeseinheitliche Übertragungsnetzentgelte 2025 (Amprion / TenneT / 50Hertz / TransnetBW):
TSO_HOS_HI = (127740.0, 13.30)  # Höchstspannung (HöS) >= 2,500 h/a: 127.74 €/kW-a + 1.33 ct/kWh
TSO_HOS_LO = (24380.0, 54.60)   # Höchstspannung (HöS) <  2,500 h/a:  24.38 €/kW-a + 5.46 ct/kWh

# Official 2025 Trading Hub Europe (THE) monthly average spot gas prices (EUR/MWh_Hs, Gross Calorific Value)
THE_2025_MONTHLY_HS = (
    49.071, 52.118, 43.017, 36.257, 35.608, 37.207,
    34.240, 33.106, 32.485, 32.809, 31.998, 29.148,
)
# Natural gas conversion & 2025 German industrial taxes/carbon (DVGW G 260 / UBA / EnergieStG / BEHG):
# 201.6 kg CO2/MWh_Hi (LHV) / 1.11 (Hs/Hi) = 181.62 kg CO2/MWh_Hs (HHV)
# Boiler eta_LHV = 0.90 -> 201.6 / 0.90 = 224.0 kg CO2/MWh_th useful heat
GAS_HS_OVER_HI = 1.11
GAS_EF_HI = 201.6               # kg CO2 / MWh_Hi (LHV; ~202 kg/MWh_th fuel)
BOILER_ETA_LHV = 0.90
BOILER_CO2_TH = GAS_EF_HI / BOILER_ETA_LHV  # 224.0 kg CO2 / MWh_th useful heat
BEHG_2025_EUR_T = 55.0          # Fixed 2025 BEHG carbon price (EUR/tCO2 -> 9.98 EUR/MWh_Hs)
EU_ETS_2025_EUR_T = 73.43       # 2025 volume-weighted EU ETS auction avg (EUR/tCO2 -> 13.34 EUR/MWh_Hs)
GAS_BEHG_HS = 9.98              # Published 2025 BEHG natural gas charge (0.998 ct/kWh_Hs)
GAS_ETS_HS = EU_ETS_2025_EUR_T * (GAS_EF_HI / GAS_HS_OVER_HI / 1000.0)  # 13.336 EUR/MWh_Hs
GAS_ENERGIESTEUER_MFG_HS = 4.12 # §2 Abs. 3 (5.50) - §54 EnergieStG manufacturing relief (1.38) = 4.12 EUR/MWh_Hs
GAS_GRID_IND_HS = 4.00          # Typical German industrial gas network + balancing fee (EUR/MWh_Hs)

# CAPEX & Finance benchmarks (matching P5 caiso_economics.py / ercot_dispatch.py in EUR)
HP_CAPS_EUR = (("low", 350.0), ("mid", 550.0), ("high", 1120.0))  # EUR/kW_th
TES_CAP_EUR = 50.0                                                 # EUR/kWh_th
CRF_7_15 = 0.07 / (1.0 - 1.07 ** -15)                              # 0.109795
CRF_10_15 = 0.10 / (1.0 - 1.10 ** -15)                             # 0.131474


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_inputs(de_dir):
    import requests
    de_dir.mkdir(parents=True, exist_ok=True)
    s0 = requests.Session()
    s0.headers["User-Agent"] = "RGW-research/1.0"

    p_smard = de_dir / "smard_delu_2024_2025.json"
    if not p_smard.exists():
        t_min_ms = int(datetime(2023, 12, 24, tzinfo=timezone.utc).timestamp() * 1000)
        t_max_ms = int(datetime(2026, 1, 5, tzinfo=timezone.utc).timestamp() * 1000)
        jobs = []
        for name, fid in SMARD_FILTERS.items():
            idx = s0.get(f"https://www.smard.de/app/chart_data/{fid}/DE/index_hour.json", timeout=30).json()["timestamps"]
            for ts in idx:
                if t_min_ms - 8 * 86400 * 1000 <= ts <= t_max_ms:
                    jobs.append((name, fid, ts))
        print(f"Downloading {len(jobs)} SMARD.de weekly hourly chunks ...", flush=True)

        def fetch_one(job):
            name, fid, ts = job
            url = f"https://www.smard.de/app/chart_data/{fid}/DE/{fid}_DE_hour_{ts}.json"
            for attempt in range(3):
                try:
                    r = requests.get(url, headers={"User-Agent": "RGW-research/1.0"}, timeout=30)
                    r.raise_for_status()
                    return name, r.json()["series"]
                except Exception:
                    if attempt == 2:
                        raise
                    time.sleep(0.5)

        all_data = {name: {} for name in SMARD_FILTERS}
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
            for name, ser in ex.map(fetch_one, jobs):
                d = all_data[name]
                for t_ms, val in ser:
                    if t_min_ms <= t_ms <= t_max_ms and val is not None:
                        d[str(t_ms)] = val
        p_smard.write_text(json.dumps(all_data))

    for fn, (lat, lon) in ERA5_DE_LOCS.items():
        p = de_dir / fn
        if not p.exists():
            print(f"Downloading {fn} ...", flush=True)
            r = s0.get(
                "https://archive-api.open-meteo.com/v1/archive",
                params={
                    "latitude": lat, "longitude": lon,
                    "start_date": "2023-12-31", "end_date": "2026-01-02",
                    "hourly": "temperature_2m", "timezone": "UTC",
                },
                timeout=60,
            )
            r.raise_for_status()
            p.write_bytes(r.content)


def load_smard_berlin(smard_dict, year):
    """Extract exact Europe/Berlin calendar year (8,760 or 8,784 physical hours)."""
    t0 = datetime(year, 1, 1, 0, 0, tzinfo=BER).astimezone(timezone.utc)
    t1 = datetime(year + 1, 1, 1, 0, 0, tzinfo=BER).astimezone(timezone.utc)
    n = int((t1 - t0).total_seconds() // 3600)
    expected = 8784 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 8760
    assert n == expected, f"Unexpected hour count for {year}: {n}"
    dts_u = [t0 + timedelta(hours=h) for h in range(n)]
    dts_b = [dt.astimezone(BER) for dt in dts_u]
    arrs = {}
    for k, pts in smard_dict.items():
        arr = np.array([pts[str(int(dt.timestamp() * 1000))] for dt in dts_u], float)
        assert not np.isnan(arr).any(), f"NaN in {k} ({year})"
        arrs[k] = arr
    # Verify SMARD residual load identity
    nl_calc = arrs["load_total"] - arrs["wind_on"] - arrs["wind_off"] - arrs["solar"]
    assert float(np.max(np.abs(nl_calc - arrs["load_resid"]))) < 0.1, "Residual load mismatch"
    return dts_u, dts_b, arrs


def load_era5_berlin(path, year=2025, t_sink_c=95.0):
    """Load ERA5 2 m hourly air temperature aligned to Europe/Berlin calendar year."""
    d = json.loads(Path(path).read_text())["hourly"]
    t0 = datetime(year, 1, 1, 0, 0, tzinfo=BER).astimezone(timezone.utc)
    t1 = datetime(year + 1, 1, 1, 0, 0, tzinfo=BER).astimezone(timezone.utc)
    n = int((t1 - t0).total_seconds() // 3600)
    key0 = t0.strftime("%Y-%m-%dT%H:%M")
    i0 = d["time"].index(key0)
    tc = np.array(d["temperature_2m"][i0:i0 + n], float)
    assert len(tc) == n and not np.isnan(tc).any(), f"Incomplete ERA5 in {path}"
    cop = 0.5 * (t_sink_c + 273.15) / ((t_sink_c + 273.15) - (tc - 5.0 + 273.15))
    return tc, cop


def build_mefs(dts_b, a):
    """Build Germany DE-LU empirical marginal & average CO2 intensity series (kg/MWh_el).

    All regressions use OLS WITH intercept (np.polyfit(..., 1)[0]) matching P5
    observed_mef.py / bins_check.py. Includes both full-fossil (incl. other_conv)
    and pure-3-fuel (Lignite+HardCoal+Gas) sensitivities.
    """
    co2 = (EF_LIGNITE * a["lignite"] + EF_HARD_COAL * a["hard_coal"]
           + EF_GAS * a["gas"] + EF_OTHER_CONV * a["other_conv"]) / 1000.0  # tCO2/h
    fos = a["lignite"] + a["hard_coal"] + a["gas"] + a["other_conv"]
    co2_3 = (EF_LIGNITE * a["lignite"] + EF_HARD_COAL * a["hard_coal"] + EF_GAS * a["gas"]) / 1000.0
    fos_3 = a["lignite"] + a["hard_coal"] + a["gas"]
    tot_gen = sum(a[k] for k in (
        "lignite", "hard_coal", "gas", "wind_on", "wind_off", "solar",
        "ps_gen", "hydro", "biomass", "other_conv", "other_ren",
    ))
    avg_ci = co2 / tot_gen * 1000.0

    dfos, dco2, dnl = np.diff(fos), np.diff(co2), np.diff(a["load_resid"])
    dfos3, dco23 = np.diff(fos_3), np.diff(co2_3)
    dlig, dhc, dgas = np.diff(a["lignite"]), np.diff(a["hard_coal"]), np.diff(a["gas"])
    dnet = np.diff(tot_gen - a["load_total"])

    p = a["price_delu"]
    p_d = p[1:]
    hrs = np.array([dt.hour for dt in dts_b])
    mos = np.array([dt.month for dt in dts_b])
    warm = (mos >= 4) & (mos <= 9)

    ef_sh = np.empty(len(p))
    nl_sh = np.empty(len(p))
    for wv in (False, True):
        for h in range(24):
            m = (warm[1:] == wv) & (hrs[1:] == h)
            ef_sh[(warm == wv) & (hrs == h)] = float(np.polyfit(dfos[m], dco2[m], 1)[0]) * 1000.0
            nl_sh[(warm == wv) & (hrs == h)] = float(np.polyfit(dnl[m], dco2[m], 1)[0]) * 1000.0

    ef_mo = np.empty(len(p))
    for mo in range(1, 13):
        for h in range(24):
            m = (mos[1:] == mo) & (hrs[1:] == h)
            ef_mo[(mos == mo) & (hrs == h)] = float(np.polyfit(dfos[m], dco2[m], 1)[0]) * 1000.0

    ef_pb = np.empty(len(p))
    ef_pb3 = np.empty(len(p))
    nl_pb = np.empty(len(p))
    bins = [
        ("P <= 0", -1e9, 0.0),
        ("0 < P <= 50", 0.0, 50.0),
        ("50 < P <= 100", 50.0, 100.0),
        ("100 < P <= 150", 100.0, 150.0),
        ("P > 150", 150.0, 1e9),
    ]
    bin_stats = []
    for lbl, lo, hi in bins:
        md = (p_d > lo) & (p_d <= hi)
        mh = (p > lo) & (p <= hi)
        sl_f = float(np.polyfit(dfos[md], dco2[md], 1)[0]) * 1000.0
        sl_f3 = float(np.polyfit(dfos3[md], dco23[md], 1)[0]) * 1000.0
        sl_nl = float(np.polyfit(dnl[md], dco2[md], 1)[0]) * 1000.0
        ef_pb[mh] = sl_f
        ef_pb3[mh] = sl_f3
        nl_pb[mh] = sl_nl
        bin_stats.append(dict(
            label=lbl, n=int(md.sum()), ef=sl_f, ef3=sl_f3, nl=sl_nl,
            lig=float(np.polyfit(dfos[md], dlig[md], 1)[0]),
            hc=float(np.polyfit(dfos[md], dhc[md], 1)[0]),
            gas=float(np.polyfit(dfos[md], dgas[md], 1)[0]),
            dfos_dnl=float(np.polyfit(dnl[md], dfos[md], 1)[0]),
            dnet_dnl=float(np.polyfit(dnl[md], dnet[md], 1)[0]),
        ))

    neg = p <= 0.0
    neg_strict = p < 0.0
    le10 = p <= 10.0
    return dict(
        avg_ci=avg_ci,
        ef_pb=ef_pb,
        ef_sh=ef_sh,
        curt_ef_pb=np.where(neg, 0.0, ef_pb),
        curt_ef_pb3=np.where(neg, 0.0, ef_pb3),
        curt_ef_sh=np.where(neg, 0.0, ef_sh),
        curt_ef_mo=np.where(neg, 0.0, ef_mo),
        curt_ef_strict=np.where(neg_strict, 0.0, ef_pb),
        curt_ef_le10=np.where(le10, 0.0, ef_pb),
        curt_nl_pb=np.where(neg, 0.0, nl_pb),
        curt_nl_sh=np.where(neg, 0.0, nl_sh),
        post_coal=np.where(neg, 0.0, EF_CCGT_POST_COAL),
        clk_m1=np.where(neg, 0.0, np.roll(ef_sh, 1)),
        clk_p1=np.where(neg, 0.0, np.roll(ef_sh, -1)),
        bin_stats=bin_stats,
        avg_ci_mean=float(co2.sum() / tot_gen.sum() * 1000.0),
        tot_gen=tot_gen,
    )


def direct_rebill(e, g, price_e, lp_rate=0.0, ap_rate=0.0, lp_mask=None,
                  hlzf_mask=None, hlzf_floor=0.20, gas_price_th=None):
    """Independently compute exact annual bill directly from hourly (e, g) arrays.

    Under §19 Abs. 2 S. 1 StromNEV (BK4-13-739, hlzf_mask set), the statutory 20%
    minimum fee applies to the combined regular grid fee:
        GridFee = max(LP * P_hlzf + AP * E, 0.20 * (LP * P_all + AP * E)).
    """
    e_sum = float(fsum(e))
    en_base = float(fsum(e * np.asarray(price_e, float)))
    gas_b = float(fsum(g * np.broadcast_to(np.asarray(gas_price_th, float), (len(e),)))) if gas_price_th is not None else 0.0
    p_all = float(np.max(e))
    if hlzf_mask is not None and lp_rate > 0.0:
        p_hlzf = float(np.max(e[hlzf_mask]))
        gfee = max(lp_rate * p_hlzf + ap_rate * e_sum, hlzf_floor * (lp_rate * p_all + ap_rate * e_sum))
        return en_base + gas_b + gfee
    en = en_base + ap_rate * e_sum
    if lp_rate <= 0.0:
        lp_b = 0.0
    elif lp_mask is not None:
        lp_b = lp_rate * float(np.max(e[lp_mask]))
    else:
        lp_b = lp_rate * p_all
    return en + gas_b + lp_b


def solve_dispatch_certified(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999,
                             lp_rate=0.0, ap_rate=0.0, flh_min=0.0, lp_mask=None,
                             hlzf_mask=None, hlzf_floor=0.20, gas_price_th=None,
                             forbid_waste_cycling=True):
    """Weak-duality-certified HiGHS LP for German all-electric or hybrid HP + TES.

    Handles standard Leistungspreis, §19 Abs. 2 S. 2 FLH tiers (exact linear constraint
    sum(e) >= flh_min * P_max), §19 Abs. 2 S. 1 HLZF atypical network use (with 20%
    statutory floor), and Negative-Price-Exempt Leistungspreis (lp_mask).
    Enforces zero simultaneous charge/discharge (max(min(c, d)) < 1e-6) and verifies
    independent direct tariff re-billing (< 1e-5 relative error).
    """
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    has_gas = gas_price_th is not None
    has_hlzf = hlzf_mask is not None and lp_rate > 0.0
    has_p = (lp_rate > 0.0) or (flh_min > 0.0)
    lin_p = np.asarray(price_e, float) + ap_rate

    if tes_cap <= 0.0 and not has_gas:
        e = 1.0 / cop_arr
        assert np.all(e <= cap_e + 1e-9), f"Infeasible no-store cap {cap_e} < {e.max()}"
        p_all = float(e.max())
        flh = float(e.sum() / p_all)
        if flh_min > 0.0 and flh + 1e-6 < flh_min:
            return None
        cost = direct_rebill(e, np.zeros(T), price_e, lp_rate, ap_rate, lp_mask, hlzf_mask, hlzf_floor, None)
        return dict(
            e=e, g=np.zeros(T), c=np.zeros(T), d=np.zeros(T), s=np.zeros(T),
            cost=cost, p_all=p_all, flh=flh, gap=0.0, max_sim=0.0, mu_flh=0.0, mode="no_store",
        )

    eta_c = np.sqrt(eta_rt)
    eta_d = np.sqrt(eta_rt)
    idx_g = 4 * T
    idx_pa = (5 * T) if has_gas else (4 * T)
    idx_ph = idx_pa + 1
    idx_gf = idx_pa + 2
    nvar = idx_pa + (3 if has_hlzf else (1 if has_p else 0))

    c_obj = np.zeros(nvar)
    c_obj[:T] = np.asarray(price_e, float) if has_hlzf else lin_p
    if has_gas:
        c_obj[idx_g:idx_g + T] = np.broadcast_to(np.asarray(gas_price_th, float), (T,))
    if has_hlzf:
        c_obj[idx_gf] = 1.0
    elif has_p:
        c_obj[idx_pa] = lp_rate

    lb = np.zeros(nvar)
    ub = np.full(nvar, np.inf)
    ub[:T] = cap_e
    chg_cap = 0.0 if tes_cap <= 0.0 else max(0.1, float(cap_e * np.max(cop_arr) - 1.0))
    ub[T:2 * T] = chg_cap
    ub[2 * T:3 * T] = 0.0 if tes_cap <= 0.0 else 1.0
    ub[3 * T:4 * T] = tes_cap
    if has_gas:
        ub[idx_g:idx_g + T] = 1.0

    # Equalities: heat balance & cyclic TES state
    t_idx = np.arange(T)
    ar = [t_idx, t_idx, t_idx]
    ac = [t_idx, T + t_idx, 2 * T + t_idx]
    av = [cop_arr, np.full(T, -1.0), np.ones(T)]
    if has_gas:
        ar.append(t_idx); ac.append(idx_g + t_idx); av.append(np.ones(T))
    ar += [T + t_idx, T + t_idx, T + t_idx, T + t_idx]
    ac += [3 * T + t_idx, 3 * T + ((t_idx - 1) % T), T + t_idx, 2 * T + t_idx]
    av += [np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d)]
    A_eq = csc_matrix((np.concatenate(av), (np.concatenate(ar), np.concatenate(ac))), shape=(2 * T, nvar))
    b_eq = np.ones(2 * T)
    b_eq[T:] = 0.0

    # Inequalities
    A_ub = b_ub = None
    if has_p:
        ur, uc, uv, bu = [], [], [], []
        row_c = 0
        if has_hlzf:
            # e[t] - P_all <= 0
            ur += [row_c + t_idx, row_c + t_idx]
            uc += [t_idx, np.full(T, idx_pa)]
            uv += [np.ones(T), np.full(T, -1.0)]
            bu.append(np.zeros(T))
            row_c += T
            # e[h] - P_hlzf <= 0 for h in hlzf_mask
            h_idx = np.where(hlzf_mask)[0]
            nh = len(h_idx)
            r_h = row_c + np.arange(nh)
            ur += [r_h, r_h]
            uc += [h_idx, np.full(nh, idx_ph)]
            uv += [np.ones(nh), np.full(nh, -1.0)]
            bu.append(np.zeros(nh))
            row_c += nh
            # Statutory BK4-13-739 combined grid-fee floor:
            # (1) LP * P_hlzf + AP * sum(e) - G_s1 <= 0
            ur += [np.full(T, row_c), np.array([row_c, row_c])]
            uc += [t_idx, np.array([idx_ph, idx_gf])]
            uv += [np.full(T, ap_rate), np.array([lp_rate, -1.0])]
            bu.append(np.array([0.0]))
            row_c += 1
            # (2) 0.20 * LP * P_all + 0.20 * AP * sum(e) - G_s1 <= 0
            ur += [np.full(T, row_c), np.array([row_c, row_c])]
            uc += [t_idx, np.array([idx_pa, idx_gf])]
            uv += [np.full(T, hlzf_floor * ap_rate), np.array([hlzf_floor * lp_rate, -1.0])]
            bu.append(np.array([0.0]))
            row_c += 1
        else:
            mask_p = np.ones(T, bool) if (lp_mask is None or flh_min > 0.0) else lp_mask
            p_hrs = np.where(mask_p)[0]
            r0 = np.arange(len(p_hrs))
            ur += [r0, r0]
            uc += [p_hrs, np.full(len(p_hrs), idx_pa)]
            uv += [np.ones(len(p_hrs)), np.full(len(p_hrs), -1.0)]
            bu.append(np.zeros(len(p_hrs)))
            row_c += len(p_hrs)
            if flh_min > 0.0:
                ur += [np.full(T, row_c), np.array([row_c])]
                uc += [t_idx, np.array([idx_pa])]
                uv += [np.full(T, -1.0), np.array([flh_min])]
                bu.append(np.array([0.0]))
                row_c += 1
        A_ub = csc_matrix((np.concatenate(uv), (np.concatenate(ur), np.concatenate(uc))), shape=(row_c, nvar))
        b_ub = np.concatenate(bu)

    ub_run = ub.copy()
    if forbid_waste_cycling and tes_cap > 0.0:
        neg_m = lin_p <= 0.0
        if has_hlzf:
            neg_m = neg_m & (~hlzf_mask)
        ub_run[2 * T:3 * T][neg_m] = 0.0

    def run_lp(ub_cur):
        return linprog(
            c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
            bounds=list(zip(lb, ub_cur)), method="highs",
            options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9},
        )

    res = run_lp(ub_run)
    if not res.success:
        return None
    x = res.x
    mu_flh = float(-res.ineqlin.marginals[-1]) if (has_p and flh_min > 0.0) else 0.0
    mode = "LP_cert"
    if forbid_waste_cycling and tes_cap > 0.0:
        for _ in range(5):
            sim = np.minimum(x[T:2 * T], x[2 * T:3 * T])
            if float(sim.max()) < 1e-6:
                break
            bad = (sim > 1e-6) | ((lin_p - mu_flh) <= 1e-6)
            ub_run[2 * T:3 * T][bad] = 0.0
            res = run_lp(ub_run)
            if not res.success:
                return None
            x = res.x
            mu_flh = float(-res.ineqlin.marginals[-1]) if (has_p and flh_min > 0.0) else 0.0
            mode = "LP_cert_flh_guard"

    # Weak-duality optimality certification
    eq_m = res.eqlin.marginals
    ub_m = res.ineqlin.marginals if A_ub is not None else np.zeros(0)
    rc = c_obj - A_eq.T @ eq_m - (A_ub.T @ ub_m if A_ub is not None else 0.0)
    lb_v = float(
        eq_m @ b_eq
        + (ub_m @ b_ub if A_ub is not None else 0.0)
        + np.sum(np.minimum(rc, 0.0) * np.where(np.isfinite(ub_run), ub_run, 0.0))
        + np.sum(np.maximum(rc, 0.0) * lb)
    )
    gap = abs(float(res.fun) - lb_v)
    assert gap < 1e-5, f"Weak-duality gap exceeded: {gap}"
    assert float(np.max(np.abs(A_eq @ x - b_eq))) < 1e-6, "Equality residual exceeded"

    e, c, dis, s = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T]
    g = x[idx_g:idx_g + T] if has_gas else np.zeros(T)
    max_sim = float(np.max(np.minimum(c, dis)))
    if forbid_waste_cycling:
        assert max_sim < 1e-6, f"Simultaneous cycling violation: {max_sim}"

    # Independent direct tariff re-billing verification
    rebill = direct_rebill(e, g, price_e, lp_rate, ap_rate, lp_mask, hlzf_mask, hlzf_floor, gas_price_th)
    rel_err = abs(rebill - float(res.fun)) / max(1.0, abs(rebill))
    assert rel_err < 1e-5, f"Direct re-billing mismatch: LP={res.fun:.2f} vs direct={rebill:.2f}"

    p_all = float(e.max())
    p_bill = float(e[lp_mask].max()) if lp_mask is not None else (float(e[hlzf_mask].max()) if has_hlzf else p_all)
    flh = float(e.sum() / p_all) if p_all > 1e-9 else 0.0
    flh_bill = float(e.sum() / p_bill) if p_bill > 1e-9 else 0.0
    if flh_min > 0.0:
        assert flh + 1e-3 >= flh_min, f"FLH constraint violated: {flh} < {flh_min}"

    return dict(
        e=e, g=g, c=c, d=dis, s=s, cost=rebill, p_all=p_all, p_bill=p_bill,
        flh=flh, flh_bill=flh_bill, gap=gap, max_sim=max_sim, mu_flh=mu_flh, mode=mode,
    )


def solve_milp_exclusivity(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999):
    """Exact lazy HiGHS MILP enforcing c_t * d_t = 0 via binaries only on active violating hours."""
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,))
    eta_c = eta_d = np.sqrt(eta_rt)
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))
    neg_all = np.where(price_e <= 0.0)[0]

    # Seed binary set from unguarded LP simultaneous-cycling hours
    r0 = solve_dispatch_certified(price_e, cop, cap_e, tes_cap, eta_rt, retention, forbid_waste_cycling=False)
    active = set(int(i) for i in np.where(np.minimum(r0["c"], r0["d"]) > 1e-6)[0])
    if not active:
        return dict(
            e=r0["e"], g=np.zeros(T), cost=r0["cost"],
            max_sim=r0["max_sim"], neg_dis=float(r0["d"][neg_all].sum()), n_bins=0,
        )

    t_idx = np.arange(T)
    for _ in range(5):
        bin_idx = sorted(active)
        nb = len(bin_idx)
        nvar = 4 * T + nb
        c_obj = np.zeros(nvar)
        c_obj[:T] = price_e
        lb = np.zeros(nvar)
        ub = np.full(nvar, np.inf)
        ub[:T] = cap_e
        ub[T:2 * T] = chg_cap
        ub[2 * T:3 * T] = 1.0
        ub[3 * T:4 * T] = tes_cap
        ub[4 * T:] = 1.0
        integrality = np.zeros(nvar, dtype=int)
        integrality[4 * T:] = 1
        ar = [t_idx, t_idx, t_idx, T + t_idx, T + t_idx, T + t_idx, T + t_idx]
        ac = [t_idx, T + t_idx, 2 * T + t_idx, 3 * T + t_idx, 3 * T + ((t_idx - 1) % T), T + t_idx, 2 * T + t_idx]
        av = [cop_arr, np.full(T, -1.0), np.ones(T), np.ones(T), np.full(T, -retention),
              np.full(T, -eta_c), np.full(T, 1.0 / eta_d)]
        A_eq = csc_matrix((np.concatenate(av), (np.concatenate(ar), np.concatenate(ac))), shape=(2 * T, nvar))
        b_eq = np.ones(2 * T)
        b_eq[T:] = 0.0
        ur, uc, uv, ub_u = [], [], [], []
        for k, h in enumerate(bin_idx):
            ur += [2 * k, 2 * k, 2 * k + 1, 2 * k + 1]
            uc += [T + h, 4 * T + k, 2 * T + h, 4 * T + k]
            uv += [1.0, -chg_cap, 1.0, 1.0]
            ub_u += [0.0, 1.0]
        A_ub = csc_matrix((uv, (ur, uc)), shape=(2 * nb, nvar))
        res = milp(
            c_obj, integrality=integrality, bounds=Bounds(lb, ub),
            constraints=[LinearConstraint(A_eq, b_eq, b_eq), LinearConstraint(A_ub, -np.inf, np.array(ub_u))],
            options={"mip_rel_gap": 1e-6},
        )
        assert res.success, f"MILP failed: {res.message}"
        x = res.x
        e, c, dis = x[:T], x[T:2 * T], x[2 * T:3 * T]
        new_bad = set(int(i) for i in np.where(np.minimum(c, dis) > 1e-6)[0])
        if not new_bad:
            return dict(
                e=e, g=np.zeros(T), cost=float(res.fun),
                max_sim=float(np.max(np.minimum(c, dis))),
                neg_dis=float(dis[neg_all].sum()), n_bins=nb,
            )
        active |= new_bad
    raise AssertionError("Lazy MILP did not converge within 5 iterations")


def co2_delta(r1, r0, mef_arr):
    c0 = float(fsum(r0["e"] * mef_arr) + fsum(r0["g"] * BOILER_CO2_TH))
    c1 = float(fsum(r1["e"] * mef_arr) + fsum(r1["g"] * BOILER_CO2_TH))
    return (c1 - c0) / c0 * 100.0, (c1 - c0) / 1000.0


def econ_metrics(annual_save, dkw_th, tes_kwh, dt_co2_t, hp_eur_kw, crf=CRF_7_15):
    capex = dkw_th * hp_eur_kw + tes_kwh * TES_CAP_EUR
    ann_cap = capex * crf
    pb = capex / annual_save if annual_save > 0 else float("inf")
    ab = (ann_cap - annual_save) / (-dt_co2_t) if dt_co2_t < -1e-6 else float("nan")
    return capex, pb, ab


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--de", required=True, help="Directory for cached SMARD DE-LU and ERA5 German files")
    ap.add_argument("--fetch", action="store_true", help="Download public SMARD & ERA5 inputs into --de")
    args = ap.parse_args()

    t0 = time.time()
    de_dir = Path(args.de)
    if args.fetch:
        fetch_inputs(de_dir)

    p_smard = de_dir / "smard_delu_2024_2025.json"
    smard = json.loads(p_smard.read_text())

    print("=== 1. Germany DE-LU (SMARD.de) 2024-2025 Data Integrity, DST Alignment & Empirical MEFs ===")
    for fn in ("smard_delu_2024_2025.json", *ERA5_DE_LOCS.keys()):
        fp = de_dir / fn
        print(f"  Input {fn:30s}: {fp.stat().st_size:9,d} B | SHA-256 {sha256_file(fp)[:16]}...")

    dts24_u, dts24_b, a24 = load_smard_berlin(smard, 2024)
    dts25_u, dts25_b, a25 = load_smard_berlin(smard, 2025)
    for yr, dts_b, a in ((2024, dts24_b, a24), (2025, dts25_b, a25)):
        p = a["price_delu"]
        tot_g = sum(a[k] for k in (
            "lignite", "hard_coal", "gas", "wind_on", "wind_off", "solar",
            "ps_gen", "hydro", "biomass", "other_conv", "other_ren",
        ))
        print(f"  {yr} DE-LU ({len(p)} Berlin hrs): DA mean=€{p.mean():.2f}/MWh (med €{np.median(p):.2f}, "
              f"€{p.min():.2f}..€{p.max():.2f}) | <0: {(p < 0).sum()} hrs ({(p < 0).mean() * 100:.2f}%) | "
              f"<=0: {(p <= 0).sum()} hrs ({(p <= 0).mean() * 100:.2f}%)")
        print(f"    TWh: Load={a['load_total'].sum()/1e6:.2f} | Gen={tot_g.sum()/1e6:.2f} | "
              f"NetExp={(tot_g - a['load_total']).sum()/1e6:+.2f} | Lignite={a['lignite'].sum()/1e6:.2f} | "
              f"HardCoal={a['hard_coal'].sum()/1e6:.2f} | Gas={a['gas'].sum()/1e6:.2f} | "
              f"Wind={(a['wind_on'] + a['wind_off']).sum()/1e6:.2f} | Solar={a['solar'].sum()/1e6:.2f}")

    # Verify 2025 CET/CEST DST transitions explicitly
    sf_hrs = [dt.strftime("%H:%M%Z") for dt in dts25_b if dt.strftime("%Y-%m-%d") == "2025-03-30"]
    fb_hrs = [dt.strftime("%H:%M%Z") for dt in dts25_b if dt.strftime("%Y-%m-%d") == "2025-10-26"]
    assert len(sf_hrs) == 23 and len(fb_hrs) == 25, "DST day length error"
    print(f"  2025 CET/CEST DST verified: 2025-03-30 ({len(sf_hrs)}h: {sf_hrs[:4]}), 2025-10-26 ({len(fb_hrs)}h: {fb_hrs[:5]})")

    mefs25 = build_mefs(dts25_b, a25)
    mefs24 = build_mefs(dts24_b, a24)
    print(f"  2025 Domestic Direct AvgCI = {mefs25['avg_ci_mean']:.1f} kg/MWh | 2025 Empirical MEF by Price Bin (OLS WITH intercept):")
    for st in mefs25["bin_stats"]:
        print(f"    {st['label']:15s} (n={st['n']:4d}): dCO2/dFos={st['ef']:5.0f} (3-fuel={st['ef3']:5.0f}; "
              f"lig={st['lig']:.2f}, hc={st['hc']:.2f}, gas={st['gas']:.2f}) | "
              f"dCO2/dNL={st['nl']:4.0f} (dFos/dNL={st['dfos_dnl']:.2f}, dNetExp/dNL={st['dnet_dnl']:+.2f})")

    # Load German ERA5 temperatures & air-source COPs
    tc_ruhr, cop_ruhr = load_era5_berlin(de_dir / "era5_de_ruhr_2024_2025.json", 2025, 95.0)
    _, cop_ruhr75 = load_era5_berlin(de_dir / "era5_de_ruhr_2024_2025.json", 2025, 80.0)
    tc_ham, cop_ham = load_era5_berlin(de_dir / "era5_de_hamburg_2024_2025.json", 2025, 95.0)
    tc_mun, cop_mun = load_era5_berlin(de_dir / "era5_de_munich_2024_2025.json", 2025, 95.0)
    print(f"  ERA5 2025 Air-Src COP (90 C): Ruhr mean={cop_ruhr.mean():.3f} (min={cop_ruhr.min():.3f}, T={tc_ruhr.min():.1f}..{tc_ruhr.max():.1f} C) | "
          f"Hamburg mean={cop_ham.mean():.3f} (min={cop_ham.min():.3f}) | Munich mean={cop_mun.mean():.3f} (min={cop_mun.min():.3f}) | "
          f"Ruhr 75 C mean={cop_ruhr75.mean():.3f}")

    # Verify Westnetz 2025 2,500 h kink continuity
    for lbl, (lp_hi, ap_hi), (lp_lo, ap_lo) in (
        ("Westnetz MS", WN_MS_HI, WN_MS_LO),
        ("Westnetz HS", WN_HS_HI, WN_HS_LO),
        ("4-TSO HöS", TSO_HOS_HI, TSO_HOS_LO),
    ):
        k_hi = lp_hi / 1000.0 + 2500.0 * ap_hi / 1000.0
        k_lo = lp_lo / 1000.0 + 2500.0 * ap_lo / 1000.0
        assert abs(k_hi - k_lo) < 0.25, f"2500h kink mismatch in {lbl}: {k_hi} vs {k_lo}"
    print(f"  2025 German industrial levies (>1 GWh mfg, §9b StromStG): €{IND_LEVIES_2025:.2f}/MWh | "
          f"Westnetz MS >=2500h: €{WN_MS_HI[0]/1e3:.2f}/kW + €{WN_MS_HI[1]:.2f}/MWh (2500h kink exact €{WN_MS_HI[0]/1e3 + 2.5*WN_MS_HI[1]:.2f}/kW)")

    p25 = a25["price_delu"]
    p25_lev = p25 + IND_LEVIES_2025

    # Section 2: Cycling Guard, Exact MILP Cross-Check, & Robustness Sensitivities
    print("\n=== 2. Physical Cycling Guard, HiGHS MILP Check, Clock/Bin Sensitivities & 2024 Replication ===")
    r0_c = solve_dispatch_certified(p25_lev, 2.5, 0.4, 0.0)
    r16_bug = solve_dispatch_certified(p25_lev, 2.5, 1.6, 8.0, forbid_waste_cycling=False)
    r16_ok = solve_dispatch_certified(p25_lev, 2.5, 1.6, 8.0, forbid_waste_cycling=True)
    r08_ok = solve_dispatch_certified(p25_lev, 2.5, 0.8, 8.0, forbid_waste_cycling=True)
    r7k_bug = solve_dispatch_certified(p25_lev, 2.5, 0.8, 8.0, lp_rate=0.20 * WN_MS_HI[0], ap_rate=0.20 * WN_MS_HI[1],
                                       flh_min=7000.0, forbid_waste_cycling=False)
    r7k_ok = solve_dispatch_certified(p25_lev, 2.5, 0.8, 8.0, lp_rate=0.20 * WN_MS_HI[0], ap_rate=0.20 * WN_MS_HI[1],
                                      flh_min=7000.0, forbid_waste_cycling=True)
    milp08 = solve_milp_exclusivity(p25_lev, 2.5, 0.8, 8.0)
    milp16 = solve_milp_exclusivity(p25_lev, 2.5, 1.6, 8.0)
    print(f"  Energy+Lev 1.6MW: Unguarded max_sim={r16_bug['max_sim']:.2f} (€{r16_bug['cost']:,.2f}) | "
          f"Cert Guard LP max_sim={r16_ok['max_sim']:.1e} (€{r16_ok['cost']:,.2f}) | "
          f"HiGHS MILP ({milp16['n_bins']} bins) €{milp16['cost']:,.2f} (max_sim={milp16['max_sim']:.1e}, neg_dis={milp16['neg_dis']:.1f})")
    print(f"  Energy+Lev 0.8MW: Cert Guard LP €{r08_ok['cost']:,.2f} vs HiGHS MILP ({milp08['n_bins']} bins) €{milp08['cost']:,.2f} "
          f"(diff €{abs(r08_ok['cost'] - milp08['cost']):.2f}, neg_dis={milp08['neg_dis']:.1f})")
    print(f"  §19 7000h 0.8MW:  Unguarded (positive-price FLH-pad!) max_sim={r7k_bug['max_sim']:.2f} (€{r7k_bug['cost']:,.2f}, mu_flh=€{r7k_bug['mu_flh']:.2f}) | "
          f"Cert FLH Guard LP max_sim={r7k_ok['max_sim']:.1e} (€{r7k_ok['cost']:,.2f}, mu_flh=€{r7k_ok['mu_flh']:.2f})")

    # Sensitivity matrix on 0.8 MW Energy+Levies AND AgNes Neg-Price-Exempt LP
    r0_std = solve_dispatch_certified(p25_lev, 2.5, 0.4, 0.0, lp_rate=WN_MS_HI[0], ap_rate=WN_MS_HI[1])
    r08_neg = solve_dispatch_certified(p25_lev, 2.5, 0.8, 8.0, lp_rate=WN_MS_HI[0], ap_rate=WN_MS_HI[1], lp_mask=(p25 > 0.0))
    print("  2025 MEF & Clock Sensitivities (Const COP=2.5, 0.8 MW / 8 MWh):")
    for lbl, r in (("Energy+Levies 0.8MW", r08_ok), ("AgNes Neg-Exempt LP 0.8MW", r08_neg)):
        parts = []
        for k, nm in (
            ("curt_ef_pb", "CurtPB"), ("curt_ef_pb3", "3FuelPB"), ("curt_ef_sh", "CurtSH"),
            ("curt_ef_mo", "Mo12"), ("clk_m1", "-1h"), ("clk_p1", "+1h"),
            ("curt_ef_strict", "P<0"), ("curt_ef_le10", "P<=10"), ("curt_nl_pb", "CurtNL"),
        ):
            pct, _ = co2_delta(r, r0_c, mefs25[k])
            parts.append(f"{nm}={pct:+.2f}%")
        print(f"    {lbl:26s}: " + " | ".join(parts))

    # 2024 leap-year replication
    p24_lev = a24["price_delu"] + IND_LEVIES_2025
    r0_24 = solve_dispatch_certified(p24_lev, 2.5, 0.4, 0.0)
    r0_24_std = solve_dispatch_certified(p24_lev, 2.5, 0.4, 0.0, lp_rate=WN_MS_HI[0], ap_rate=WN_MS_HI[1])
    print("  2024 Leap-Year DE-LU Replication (8,784 hrs, Const COP=2.5, 8 MWh):")
    for lbl, r, rb in [
        ("2024 Energy+Levies 0.8MW", solve_dispatch_certified(p24_lev, 2.5, 0.8, 8.0), r0_24),
        ("2024 Westnetz MS Std LP 0.8MW", solve_dispatch_certified(p24_lev, 2.5, 0.8, 8.0, lp_rate=WN_MS_HI[0], ap_rate=WN_MS_HI[1]), r0_24_std),
        ("2024 AgNes Neg-Exempt LP 0.8MW", solve_dispatch_certified(p24_lev, 2.5, 0.8, 8.0, lp_rate=WN_MS_HI[0], ap_rate=WN_MS_HI[1], lp_mask=(a24["price_delu"] > 0.0)), r0_24_std),
        ("2024 AgNes Neg-Exempt LP 1.6MW", solve_dispatch_certified(p24_lev, 2.5, 1.6, 8.0, lp_rate=WN_MS_HI[0], ap_rate=WN_MS_HI[1], lp_mask=(a24["price_delu"] > 0.0)), r0_24_std),
    ]:
        outs = [f"{k}={co2_delta(r, r0_24, mefs24[k])[0]:+.2f}%" for k in ("avg_ci", "curt_ef_pb", "curt_ef_sh", "curt_nl_pb", "post_coal")]
        print(f"    {lbl:32s}: sav=€{rb['cost'] - r['cost']:+7,.0f}, pk={r['p_all']:.2f} | " + " | ".join(outs))

    # Section 3: Question (A) — §19 Abs. 2 S. 2 StromNEV Flexibility Trap & BNetzA AgNes Reform
    print("\n=== 3. Question (A): §19 Abs. 2 S. 2 StromNEV Flexibility Trap vs BNetzA AgNes Reforms (All-Electric 1 MW_th, 8 MWh) ===")
    top200_rl = np.argsort(-a25["load_resid"])[:200]
    f200 = np.zeros(8760, bool)
    f200[top200_rl] = True

    # Westnetz 2025 HS Hochlastzeitfenster (weekdays Sep-Nov 10-15 & 17-18; Dec-Feb 09-17),
    # excluding 2025 NRW statutory public holidays (Jan 1, Oct 3) & Dec 24-31 Nebenlastzeit per BK4-13-739.
    nrw_off = {(2025, 1, 1), (2025, 10, 3)} | {(2025, 12, d) for d in range(24, 32)}
    hlzf_hs = np.zeros(8760, bool)
    for i, dt in enumerate(dts25_b):
        if dt.weekday() < 5 and (dt.year, dt.month, dt.day) not in nrw_off:
            if dt.month in (9, 10, 11) and (10 <= dt.hour <= 14 or dt.hour == 17):
                hlzf_hs[i] = True
            elif dt.month in (12, 1, 2) and (9 <= dt.hour <= 16):
                hlzf_hs[i] = True

    econ_ae = {}
    for cop_lbl, cop_v, cop_ref in (
        ("Const COP=2.5", 2.5, 2.5),
        ("Ruhr ERA5 90C", cop_ruhr, float(cop_ruhr.mean())),
        ("Hamburg ERA5 90C", cop_ham, float(cop_ham.mean())),
    ):
        cap0 = 1.0 / float(np.min(cop_v))
        e0_arr = 1.0 / np.broadcast_to(np.asarray(cop_v, float), (8760,))
        flh0 = float(e0_arr.sum() / cap0)
        disc0 = 0.10 if flh0 >= 8000.0 else (0.15 if flh0 >= 7500.0 else (0.20 if flh0 >= 7000.0 else 1.00))
        r0_e = solve_dispatch_certified(p25_lev, cop_v, cap0, 0.0)
        r0_ms = solve_dispatch_certified(p25_lev, cop_v, cap0, 0.0, lp_rate=WN_MS_HI[0], ap_rate=WN_MS_HI[1])
        r0_s19 = solve_dispatch_certified(p25_lev, cop_v, cap0, 0.0, lp_rate=disc0 * WN_MS_HI[0], ap_rate=disc0 * WN_MS_HI[1])
        gfee0_ms = WN_MS_HI[0] * cap0 + WN_MS_HI[1] * float(e0_arr.sum())
        add200 = (gfee0_ms / float(e0_arr[f200].sum())) * f200
        r0_200 = solve_dispatch_certified(p25_lev + add200, cop_v, cap0, 0.0)
        assert abs(r0_200["cost"] - r0_ms["cost"]) < 1e-3, "Top-200 RL not revenue-neutral"

        print(f"\n  [{cop_lbl} | cap0={cap0:.3f} MW_e, mean COP={cop_ref:.3f}, FLH0={flh0:.0f}h -> §19 base disc={int((1-disc0)*100)}% (€{disc0*gfee0_ms:,.0f} vs €{gfee0_ms:,.0f} std)]")
        rows = [
            ("Energy+Levies only", 0.8, p25_lev, 0.0, 0.0, 0.0, None, None, r0_e),
            ("Energy+Levies only", 1.6, p25_lev, 0.0, 0.0, 0.0, None, None, r0_e),
            ("Westnetz MS Std LP (€166/kW)", 0.8, p25_lev, WN_MS_HI[0], WN_MS_HI[1], 0.0, None, None, r0_ms),
            ("Westnetz MS Std LP (€166/kW)", 1.6, p25_lev, WN_MS_HI[0], WN_MS_HI[1], 0.0, None, None, r0_ms),
            ("§19 S.2 Tier 8000h (90% off)", 0.8, p25_lev, 0.10 * WN_MS_HI[0], 0.10 * WN_MS_HI[1], 8000.0, None, None, r0_s19),
            ("§19 S.2 Tier 7500h (85% off)", 0.8, p25_lev, 0.15 * WN_MS_HI[0], 0.15 * WN_MS_HI[1], 7500.0, None, None, r0_s19),
            ("§19 S.2 Tier 7000h (80% off)", 0.8, p25_lev, 0.20 * WN_MS_HI[0], 0.20 * WN_MS_HI[1], 7000.0, None, None, r0_s19),
            ("§19 S.2 Fall Off Cliff (<7000h)", 0.8, p25_lev, WN_MS_HI[0], WN_MS_HI[1], 0.0, None, None, r0_s19),
            ("AgNes Neg-Price-Exempt LP", 0.8, p25_lev, WN_MS_HI[0], WN_MS_HI[1], 0.0, (p25 > 0.0), None, r0_ms),
            ("AgNes Neg-Price-Exempt LP", 1.6, p25_lev, WN_MS_HI[0], WN_MS_HI[1], 0.0, (p25 > 0.0), None, r0_ms),
            ("AgNes Top-200 ResidualLoad", 0.8, p25_lev + add200, 0.0, 0.0, 0.0, None, None, r0_200),
            ("AgNes Top-200 ResidualLoad", 1.6, p25_lev + add200, 0.0, 0.0, 0.0, None, None, r0_200),
        ]
        if cop_lbl == "Const COP=2.5":
            r0_hs = solve_dispatch_certified(p25_lev, cop_v, cap0, 0.0, lp_rate=WN_HS_HI[0], ap_rate=WN_HS_HI[1])
            r0_tso = solve_dispatch_certified(p25_lev, cop_v, cap0, 0.0, lp_rate=TSO_HOS_HI[0], ap_rate=TSO_HOS_HI[1])
            rows += [
                ("Westnetz HS Std LP (€207/kW)", 0.8, p25_lev, WN_HS_HI[0], WN_HS_HI[1], 0.0, None, None, r0_hs),
                ("Westnetz HS §19 S.1 Atyp (HLZF)", 0.8, p25_lev, WN_HS_HI[0], WN_HS_HI[1], 0.0, None, hlzf_hs, r0_hs),
                ("Westnetz HS Neg-Exempt LP", 0.8, p25_lev, WN_HS_HI[0], WN_HS_HI[1], 0.0, (p25 > 0.0), None, r0_hs),
                ("4-TSO HöS Std LP (€128/kW)", 0.8, p25_lev, TSO_HOS_HI[0], TSO_HOS_HI[1], 0.0, None, None, r0_tso),
                ("4-TSO HöS Neg-Exempt LP", 0.8, p25_lev, TSO_HOS_HI[0], TSO_HOS_HI[1], 0.0, (p25 > 0.0), None, r0_tso),
            ]
        for tlbl, cap, pr_u, lpr, apr, fmin, lpm, hzm, rb in rows:
            if cop_lbl == "Hamburg ERA5 90C" and tlbl not in (
                "Energy+Levies only", "Westnetz MS Std LP (€166/kW)", "§19 S.2 Tier 7000h (80% off)",
                "AgNes Neg-Price-Exempt LP", "AgNes Top-200 ResidualLoad",
            ):
                continue
            r1 = solve_dispatch_certified(pr_u, cop_v, cap, 8.0, lp_rate=lpr, ap_rate=apr,
                                          flh_min=fmin, lp_mask=lpm, hlzf_mask=hzm)
            if r1 is None:
                print(f"    {tlbl:33s} {cap:.1f}MW | INFEASIBLE")
                continue
            sav = rb["cost"] - r1["cost"]
            de = (r1["e"].sum() / rb["e"].sum() - 1.0) * 100.0
            av_p, av_t = co2_delta(r1, rb, mefs25["avg_ci"])
            ef_p, _ = co2_delta(r1, rb, mefs25["ef_pb"])
            cp_p, cp_t = co2_delta(r1, rb, mefs25["curt_ef_pb"])
            cs_p, cs_t = co2_delta(r1, rb, mefs25["curt_ef_sh"])
            nl_p, nl_t = co2_delta(r1, rb, mefs25["curt_nl_pb"])
            pc_p, pc_t = co2_delta(r1, rb, mefs25["post_coal"])
            mu_s = f" mu=€{r1['mu_flh']:.0f}" if fmin > 0 else ""
            extra_s = ""
            if fmin == 7000.0 and cap == 0.8:
                str_pct = (0.8 - r1["p_all"]) / (0.8 - cap0) * 100.0
                extra_s = f" strand={str_pct:.1f}%"
            elif lpm is not None:
                extra_s = f" Pbill={r1['p_bill']:.3f} FLHbill={r1['flh_bill']:.0f}"
            elif hzm is not None:
                extra_s = f" Phlzf={r1['p_bill']:.4f}"
            print(f"    {tlbl:33s} {cap:.1f}MW | €{rb['cost']:7,.0f}->€{r1['cost']:7,.0f} (sav €{sav:+7,.0f}, {sav/rb['cost']*100:+5.1f}%) | "
                  f"pk={r1['p_all']:.2f} FLH={r1['flh']:4.0f}{mu_s}{extra_s} | dE={de:+4.2f}% | Avg={av_p:+6.2f}% | "
                  f"Foss={ef_p:+5.2f}% | CurtPB={cp_p:+6.2f}%({cp_t:+6.1f}t) | CurtSH={cs_p:+6.2f}% | CurtNL={nl_p:+6.2f}% | PostCoal={pc_p:+6.2f}%")
            econ_ae[(cop_lbl, tlbl, cap)] = dict(
                save=sav, cap0=cap0, cop_ref=cop_ref, dt_pb=cp_t, dt_sh=cs_t, dt_pc=pc_t, dt_avg=av_t,
            )

    # Behind-the-meter §19 factory spillover calculation (Westnetz MS, flat industrial host + 0.8 MW flexible HP)
    print("\n  Behind-the-Meter §19 Factory Spillover (existing flat Westnetz MS host adding 1 MW_th / 0.8 MW flexible HP):")
    e_flex_c = solve_dispatch_certified(p25_lev, 2.5, 0.8, 8.0)["e"]
    e_flex_r = solve_dispatch_certified(p25_lev, cop_ruhr, 0.8, 8.0)["e"]
    for host_gwh in (10.0, 10.5, 15.0):
        host_mw = host_gwh * 1000.0 / 8760.0
        g_host_reg = WN_MS_HI[0] * host_mw + WN_MS_HI[1] * (host_gwh * 1000.0)
        g_host_s19 = 0.10 * g_host_reg  # flat host has 8,760 h -> 90% discount
        for hp_lbl, e_hp in (("Const 2.5", e_flex_c), ("Ruhr ERA5", e_flex_r)):
            e_tot = host_gwh * 1000.0 + float(e_hp.sum())
            p_tot = host_mw + float(e_hp.max())
            flh_tot = e_tot / p_tot
            disc_new = 0.10 if flh_tot >= 8000.0 else (0.15 if flh_tot >= 7500.0 else (0.20 if flh_tot >= 7000.0 else 1.00))
            g_tot_new = disc_new * (WN_MS_HI[0] * p_tot + WN_MS_HI[1] * e_tot)
            # Compare against flat no-storage HP behind same meter
            e_flat = 3504.0 if hp_lbl == "Const 2.5" else float((1.0 / cop_ruhr).sum())
            p_flat = 0.400 if hp_lbl == "Const 2.5" else float(1.0 / cop_ruhr.min())
            flh_flat = (host_gwh * 1000.0 + e_flat) / (host_mw + p_flat)
            disc_flat = 0.10 if flh_flat >= 8000.0 else (0.15 if flh_flat >= 7500.0 else (0.20 if flh_flat >= 7000.0 else 1.00))
            g_tot_flat = disc_flat * (WN_MS_HI[0] * (host_mw + p_flat) + WN_MS_HI[1] * (host_gwh * 1000.0 + e_flat))
            print(f"    Host {host_gwh:4.1f} GWh ({host_mw:.2f} MW) + {hp_lbl}: flat HP FLH={flh_flat:.0f}h ({int((1-disc_flat)*100)}% off, fee €{g_tot_flat:,.0f}) "
                  f"-> flex 0.8MW HP FLH={flh_tot:.0f}h ({int((1-disc_new)*100)}% off, fee €{g_tot_new:,.0f}) => site grid-fee jump €{g_tot_new - g_tot_flat:+,.0f}/yr")
            if host_gwh == 10.0 and hp_lbl == "Const 2.5":
                e_cap = solve_dispatch_certified(p25_lev, 2.5, 0.7995, 8.0)["e"]
                e_c_tot = host_gwh * 1000.0 + float(e_cap.sum())
                p_c_tot = host_mw + float(e_cap.max())
                flh_c = e_c_tot / p_c_tot
                assert flh_c >= 7000.0, f"Coordinated cap missed 7000h: {flh_c}"
                g_c_new = 0.20 * (WN_MS_HI[0] * p_c_tot + WN_MS_HI[1] * e_c_tot)
                print(f"      -> Coordinated 0.7995 MW cap (-0.5 kW): FLH={flh_c:.1f}h (80% off, fee €{g_c_new:,.0f}) => tier-step spillover €{g_c_new - g_tot_flat:+,.0f}/yr")

    # Section 4: Question (B) — Hybrid Industrial Gas-Boiler Displacement (vs 100% Gas Boiler)
    print("\n=== 4. Question (B): Industrial Gas-Boiler Displacement (THE 2025 + BEHG €55/t + §54 EnergieStG €4.12 + €4 Grid) ===")
    mos = np.array([dt.month - 1 for dt in dts25_b])
    gas_hs_behg = np.array([THE_2025_MONTHLY_HS[m] for m in mos]) + GAS_BEHG_HS + GAS_ENERGIESTEUER_MFG_HS + GAS_GRID_IND_HS
    gas_th_behg = gas_hs_behg * GAS_HS_OVER_HI / BOILER_ETA_LHV
    gas_hs_ets = np.array([THE_2025_MONTHLY_HS[m] for m in mos]) + GAS_ETS_HS + GAS_ENERGIESTEUER_MFG_HS + GAS_GRID_IND_HS
    gas_th_ets = gas_hs_ets * GAS_HS_OVER_HI / BOILER_ETA_LHV
    r_gas_behg = dict(e=np.zeros(8760), g=np.ones(8760), cost=float(gas_th_behg.sum()), p_all=0.0, flh=0.0)
    r_gas_ets = dict(e=np.zeros(8760), g=np.ones(8760), cost=float(gas_th_ets.sum()), p_all=0.0, flh=0.0)
    print(f"  100% Gas Boiler (eta_LHV=90%, {BOILER_CO2_TH:.1f} kg/MWh_th): BEHG €55/t -> €{gas_th_behg.mean():.2f}/MWh_th (€{r_gas_behg['cost']:,.0f}/yr, {8760*BOILER_CO2_TH/1e3:.1f} t/yr) | "
          f"EU ETS €73.43/t -> €{gas_th_ets.mean():.2f}/MWh_th (€{r_gas_ets['cost']:,.0f}/yr)")
    ef_50_100 = mefs25["bin_stats"][2]["ef"]
    ef_0_50 = mefs25["bin_stats"][1]["ef"]
    print(f"  Break-even HP COP vs gas boiler ({BOILER_CO2_TH:.1f} kg/MWh_th): AvgCI={mefs25['avg_ci_mean']/BOILER_CO2_TH:.2f} | "
          f"Post-Coal CCGT={EF_CCGT_POST_COAL/BOILER_CO2_TH:.2f} | 2025 €0-100 Coal Margin={ef_50_100/BOILER_CO2_TH:.2f}-{ef_0_50/BOILER_CO2_TH:.2f}")

    # Primary hybrid sweep: Ruhr ERA5 90 C (mean COP=2.100) across tariffs
    cap0_r = 1.0 / float(cop_ruhr.min())
    e0_r = 1.0 / cop_ruhr
    gfee0_r = WN_MS_HI[0] * cap0_r + WN_MS_HI[1] * float(e0_r.sum())
    add200_r = (gfee0_r / float(e0_r[f200].sum())) * f200

    econ_hyb = {}
    print("\n  A) Ruhr ERA5 90 C (mean COP=2.100) Hybrid HP + TES vs 100% Gas Boiler (BEHG €55/t):")
    hyb_tariffs = [
        ("Energy+Levies (no grid fee)", p25_lev, 0.0, 0.0, 0.0, None),
        ("Westnetz MS Std >=2500h (€166/kW)", p25_lev, WN_MS_HI[0], WN_MS_HI[1], 0.0, None),
        ("Westnetz MS Low <2500h (€21/kW)", p25_lev, WN_MS_LO[0], WN_MS_LO[1], 0.0, None),
        ("§19 S.2 Tier 7000h (80% off)", p25_lev, 0.20 * WN_MS_HI[0], 0.20 * WN_MS_HI[1], 7000.0, None),
        ("AgNes Neg-Price-Exempt LP", p25_lev, WN_MS_HI[0], WN_MS_HI[1], 0.0, (p25 > 0.0)),
        ("AgNes Top-200 ResidualLoad", p25_lev + add200_r, 0.0, 0.0, 0.0, None),
    ]
    for tlbl, pr_u, lpr, apr, fmin, lpm in hyb_tariffs:
        for cap, tes in ((0.8, 0.0), (0.8, 8.0), (1.6, 8.0)):
            if tlbl == "§19 S.2 Tier 7000h (80% off)" and (tes == 0.0 or cap == 1.6):
                continue
            rh = solve_dispatch_certified(pr_u, cop_ruhr, cap, tes, lp_rate=lpr, ap_rate=apr,
                                          flh_min=fmin, lp_mask=lpm, gas_price_th=gas_th_behg)
            sav = r_gas_behg["cost"] - rh["cost"]
            av_p, av_t = co2_delta(rh, r_gas_behg, mefs25["avg_ci"])
            nl_p, nl_t = co2_delta(rh, r_gas_behg, mefs25["curt_nl_pb"])
            cp_p, cp_t = co2_delta(rh, r_gas_behg, mefs25["curt_ef_pb"])
            pc_p, pc_t = co2_delta(rh, r_gas_behg, mefs25["post_coal"])
            print(f"    {tlbl:34s} {cap:.1f}/{tes:.0f}MWh | sav €{sav:+7,.0f} ({sav/r_gas_behg['cost']*100:4.1f}%) | "
                  f"gas={rh['g'].mean()*100:4.1f}% pk={rh['p_all']:.2f} FLH={rh['flh']:4.0f} | "
                  f"Avg={av_p:+6.1f}%({av_t:+6.0f}t) | CurtNL={nl_p:+6.1f}%({nl_t:+6.0f}t) | "
                  f"CurtFoss={cp_p:+6.1f}%({cp_t:+6.0f}t) | PostCoal={pc_p:+6.1f}%")
            econ_hyb[(tlbl, cap, tes)] = dict(save=sav, dt_avg=av_t, dt_nl=nl_t, dt_pb=cp_t, dt_pc=pc_t)

    print("\n  B) Heat-Source / COP & Carbon-Price Sensitivity (Hybrid 0.8 MW / 8 MWh on AgNes Top-200 RL vs 100% Gas):")
    for lbl, cv, g_th, r_g in (
        ("Ruhr Air 90C (COP 2.10) BEHG €55", cop_ruhr, gas_th_behg, r_gas_behg),
        ("Ruhr Air 90C (COP 2.10) ETS €73", cop_ruhr, gas_th_ets, r_gas_ets),
        ("Ruhr Air 75C (COP 2.44) BEHG €55", cop_ruhr75, gas_th_behg, r_gas_behg),
        ("Waste-Heat 90C (COP 3.50) BEHG €55", 3.5, gas_th_behg, r_gas_behg),
    ):
        c0_v = 1.0 / float(np.min(cv))
        e0_v = 1.0 / np.broadcast_to(np.asarray(cv, float), (8760,))
        gf_v = WN_MS_HI[0] * c0_v + WN_MS_HI[1] * float(e0_v.sum())
        a200_v = (gf_v / float(e0_v[f200].sum())) * f200
        rh = solve_dispatch_certified(p25_lev + a200_v, cv, 0.8, 8.0, gas_price_th=g_th)
        sav = r_g["cost"] - rh["cost"]
        av_p, av_t = co2_delta(rh, r_g, mefs25["avg_ci"])
        nl_p, nl_t = co2_delta(rh, r_g, mefs25["curt_nl_pb"])
        cp_p, cp_t = co2_delta(rh, r_g, mefs25["curt_ef_pb"])
        pc_p, pc_t = co2_delta(rh, r_g, mefs25["post_coal"])
        print(f"    {lbl:36s} | sav €{sav:+7,.0f} ({sav/r_g['cost']*100:4.1f}%) | gas={rh['g'].mean()*100:4.1f}% pk={rh['p_all']:.2f} FLH={rh['flh']:4.0f} | "
              f"Avg={av_p:+6.1f}%({av_t:+6.0f}t) | CurtNL={nl_p:+6.1f}%({nl_t:+6.0f}t) | "
              f"CurtFoss={cp_p:+6.1f}%({cp_t:+6.0f}t) | PostCoal={pc_p:+6.1f}%")
        if lbl == "Waste-Heat 90C (COP 3.50) BEHG €55":
            econ_hyb[("Waste-Heat Top-200 RL", 0.8, 8.0)] = dict(save=sav, dt_avg=av_t, dt_nl=nl_t, dt_pb=cp_t, dt_pc=pc_t)

    # Section 5: CAPEX, Simple Payback & Abatement Cost (€/tCO2)
    print("\n=== 5. CAPEX, Simple Payback & Implied CO2 Abatement Cost (7% WACC / 15 yr CRF=0.1098; €350/550/1120/kW_th HP + €50/kWh TES) ===")
    print("  A) All-Electric Incremental HP + 8 MWh TES vs No-Storage All-Electric:")
    for cop_lbl, tlbl, cap in (
        ("Const COP=2.5", "§19 S.2 Tier 7000h (80% off)", 0.8),
        ("Const COP=2.5", "Westnetz MS Std LP (€166/kW)", 0.8),
        ("Const COP=2.5", "AgNes Neg-Price-Exempt LP", 0.8),
        ("Const COP=2.5", "AgNes Neg-Price-Exempt LP", 1.6),
        ("Const COP=2.5", "AgNes Top-200 ResidualLoad", 0.8),
        ("Ruhr ERA5 90C", "§19 S.2 Tier 7000h (80% off)", 0.8),
        ("Ruhr ERA5 90C", "Westnetz MS Std LP (€166/kW)", 0.8),
        ("Ruhr ERA5 90C", "AgNes Neg-Price-Exempt LP", 0.8),
        ("Ruhr ERA5 90C", "AgNes Neg-Price-Exempt LP", 1.6),
        ("Ruhr ERA5 90C", "AgNes Top-200 ResidualLoad", 0.8),
    ):
        r = econ_ae[(cop_lbl, tlbl, cap)]
        dkw_th = max(0.0, cap - r["cap0"]) * 1000.0 * r["cop_ref"]
        parts = []
        for hlbl, hc in HP_CAPS_EUR:
            cx, pb, ab_pb = econ_metrics(r["save"], dkw_th, 8000.0, r["dt_pb"], hc)
            _, _, ab_pc = econ_metrics(r["save"], dkw_th, 8000.0, r["dt_pc"], hc)
            ab_s = f"€{ab_pb:+5.0f}" if np.isfinite(ab_pb) else "raises"
            pc_s = f"€{ab_pc:+5.0f}" if np.isfinite(ab_pc) else "raises"
            parts.append(f"{hlbl}:€{cx/1e6:.2f}M pb={pb:4.1f}y curtPB={ab_s}/t postC={pc_s}/t")
        print(f"    {cop_lbl:13s} | {tlbl:28s} {cap:.1f}MW | sav €{r['save']:7,.0f}/yr | " + " | ".join(parts))

    print("\n  B) Hybrid Retrofit Full HP (0.8 MW_e) + 8 MWh TES CAPEX vs 100% Gas Boiler (Ruhr ERA5 90C & Waste-Heat 90C):")
    for tlbl, cop_r in (
        ("Westnetz MS Std >=2500h (€166/kW)", float(cop_ruhr.mean())),
        ("Westnetz MS Low <2500h (€21/kW)", float(cop_ruhr.mean())),
        ("AgNes Neg-Price-Exempt LP", float(cop_ruhr.mean())),
        ("AgNes Top-200 ResidualLoad", float(cop_ruhr.mean())),
        ("Waste-Heat Top-200 RL", 3.5),
    ):
        r = econ_hyb[(tlbl, 0.8, 8.0)]
        kw_th = 800.0 * cop_r
        parts = []
        for hlbl, hc in HP_CAPS_EUR:
            cx, pb, ab_avg = econ_metrics(r["save"], kw_th, 8000.0, r["dt_avg"], hc)
            _, _, ab_nl = econ_metrics(r["save"], kw_th, 8000.0, r["dt_nl"], hc)
            parts.append(f"{hlbl}:€{cx/1e6:.2f}M pb={pb:4.1f}y avg=€{ab_avg:+4.0f}/t nl=€{ab_nl:+4.0f}/t")
        print(f"    {tlbl:34s} | sav €{r['save']:7,.0f}/yr | " + " | ".join(parts))

    print(f"\nAll German DE-LU §19 StromNEV & hybrid checks certified and passed in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
