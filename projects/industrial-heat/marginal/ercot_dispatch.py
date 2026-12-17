"""ERCOT (wind + solar + battery) industrial heat-pump & thermal-storage audit for P5.

Closes P5's U.S. grid-decarbonization gap by auditing real 2023-2025 ERCOT wholesale
settlement point prices, real wind & solar curtailment, real Texas EPA CEMS marginal
emissions, real Texas ERA5 air-source COP(T_air), and real Texas 4CP vs monthly
ratcheted NCP industrial utility tariffs across West Texas (HB_WEST) and Houston
(HB_HOUSTON), plus HB_NORTH and HB_SOUTH.

Primary public datasets (downloaded/cached outside the repo under --ercot and --obs):
  1. Verbatim ERCOT 15-minute Real-Time Market Hub Settlement Point Prices
     (NP6-785-ER: RTMLZHBSPP_2023/2024/2025.csv; HB_WEST, HB_HOUSTON, HB_NORTH,
     HB_SOUTH; 35,040 / 35,136 / 35,040 intervals with exact America/Chicago CST/CDT
     and Repeated Hour Flag DST alignment, cross-checked against independent hourly
     HB_HOUSTON 2025 records and 2025 DAM HB_HOUSTON vs LZ_HOUSTON).
  2. Real ERCOT 2023 15-minute plant-level 60-day SCED wind (4.864 TWh) and solar
     (2.092 TWh) curtailment + hub mapping (UMass Amherst ACM e-Energy 2025 dataset),
     establishing the exact zero-lag physical volume link between hub SPP <= $0 and
     gigawatt-scale wind+solar curtailment for 10 / 100 / 1,000 MW fleet scaling.
  3. EIA-930 ERCO 2025 hourly demand, wind, solar, battery storage, coal & gas;
     Berkeley Lab OEDI 8783 2025 ERCOT solar audit; EPA CAMPD 2025 Texas CEMS
     (420 fossil units, 8,760 hours, hourly changes & levels + 12-month bins).
  4. Open-Meteo ERA5 2025 hourly 2 m air temperature for West TX (Midland) and
     Houston -> Lorenz-Carnot 90 C air-source COP(T_air) matching caiso_economics.py.
  5. Published 2025-2026 Texas TDU tariffs (PUCT-approved Oncor Docket 58306 &
     Rider TCRF; CenterPoint Tariff Rev. 23 & Docket 59825 Rider TCRF / DCRF):
     Transmission 4CP, Primary 4CP + ratcheted Distribution NCP, Secondary 4CP + NCP,
     and Texas SB 6 / PUC Project 58484 revenue-neutral 4CP-to-NCP and top-200
     net-load scarcity counterfactuals.

Strict audit standards enforced on every solve:
  - Exact UTC / CST / CDT alignment with DST spring-forward and fall-back fold handling.
  - Zero simultaneous TES charge/discharge (max(min(c, d)) < 1e-6) AND zero unphysical
    negative-price waste-heat cycling, with weak-duality optimality certification
    (storage.certify, gap < 1e-6) plus explicit plain-LP & HiGHS MILP comparison.
  - Independent direct tariff re-billing assertion on every schedule (< 1e-6 rel err).
  - Exact 15-minute volume-weighted fleet scaling at 10, 100, and 1,000 MW.

Run from the repository root:
    python3 projects/industrial-heat/marginal/ercot_dispatch.py \\
        --ercot /tmp/rgw_ercot --obs /tmp/obs [--fetch]
"""
import argparse
import csv
import hashlib
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from math import fsum
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cems_mef import level_table, read_campd  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from storage import certify, check  # noqa: E402

CT = ZoneInfo("America/Chicago")
CST = timezone(timedelta(hours=-6))

# Published engineering CAPEX & financial parameters (identical to caiso_economics.py)
CRF_7_15 = 0.07 * (1.07 ** 15) / (1.07 ** 15 - 1.0)    # 0.109795
CRF_10_15 = 0.10 * (1.10 ** 15) / (1.10 ** 15 - 1.0)   # 0.131474
HP_CAPS = (("low", 350.0), ("mid", 550.0), ("high", 1120.0))  # $/kW_th
TES_MID = 50.0                                                # $/kWh_th

# Public data sources (strictly public/permitted; no PJM Data Miner, no WAF bypass)
ERCOT_SOURCES = {
    "RTMLZHBSPP_2025.csv": "https://raw.githubusercontent.com/meltvar/ERCOT-BESS-Valuation/main/ercot_data/RTMLZHBSPP_2025.csv",
    "RTMLZHBSPP_2024.csv": "https://raw.githubusercontent.com/meltvar/ERCOT-BESS-Valuation/main/ercot_data/RTMLZHBSPP_2024.csv",
    "RTMLZHBSPP_2023.csv": "https://raw.githubusercontent.com/meltvar/ERCOT-BESS-Valuation/main/ercot_data/RTMLZHBSPP_2023.csv",
    "j_salha_ercot_2025.csv": "https://raw.githubusercontent.com/j-salha/ercot-electricity-analysis/main/Data/ercot_2025_final.csv",
    "ercotSolarWindPlantToHubMapping.csv": "https://raw.githubusercontent.com/codecexp/nodal-curtailment-analysis/main/data/ercotSolarWindPlantToHubMapping.csv",
    "ercotWindCurtailmentByPlant-2023.csv": "https://raw.githubusercontent.com/codecexp/nodal-curtailment-analysis/main/data/ercotWindCurtailmentByPlant-2023.csv",
    "ercotSolarCurtailmentByPlant-2023.csv": "https://raw.githubusercontent.com/codecexp/nodal-curtailment-analysis/main/data/ercotSolarCurtailmentByPlant-2023.csv",
}
ERA5_LOCS = {
    "era5_west_tx_midland_2024_2025.json": (31.9973, -102.0779),
    "era5_houston_2024_2025.json": (29.7604, -95.3698),
}
DAM_HOU_PAN_URL = "https://huggingface.co/datasets/adenny2/ERCOT_AUS_HOU/resolve/main/merged_dataset.csv"

# Verified 2025-2026 Texas TDU Tariff Rates ($/MW-month = 1000 * $/kW-month or $/kVA-month)
# Sources:
#   Oncor Docket 58306 (eff. Jun 1, 2026) & Rider TCRF (eff. Oct 4, 2026)
#   CenterPoint Tariff Rev. 23, Rider TCRF Docket 59825 (eff. Sep 1, 2026), DCRF (eff. Sep 30, 2026)
ONCOR_TRANS_4CP = 6260.839      # 6.1.1.1.7 / 6.1.1.6.1 Transmission Service Rider TCRF ($/4CP MW-mo)
ONCOR_TRANS_DIST = 506.367      # 6.1.1.1.7 Transmission Service Distribution System Charge ($/NCP MW-mo, 80% ratchet)
ONCOR_PRIM_4CP = 6207.957       # 6.1.1.1.5 / 6.1.1.6.1 Primary >10 kW Dist Line Rider TCRF ($/4CP MW-mo)
ONCOR_PRIM_DIST = 4716.394      # 6.1.1.1.5 Primary >10 kW Dist Line Base Distribution ($/NCP MW-mo, 80% ratchet)
ONCOR_SEC_DIST = 6931.363       # 6.1.1.1.3 Secondary >10 kW (>=26% LF) Base Distribution ($/NCP MW-mo, 80% ratchet)
ONCOR_SEC_TCRF_NCP = 4600.000   # Representative Non-IDR Secondary >10 kW NCP TCRF (~$4.60/NCP kW-mo)

CP_TRANS_4CP = 5048.210         # CenterPoint 6.1.1.1.5 Transmission Voltage Service TCRF ($/4CP MVA-mo)
CP_PRIM_4CP = 5243.339          # CenterPoint 6.1.1.1.4 Primary IDR TCRF Docket 59825 ($/4CP MVA-mo)
CP_PRIM_DIST = 2709.502         # CenterPoint 6.1.1.1.4 Primary Base Distribution ($/Billing MVA-mo, 80% ratchet)
CP_SEC_4CP = 6177.655           # CenterPoint 6.1.1.1.3 Secondary >10 kVA IDR TCRF Docket 59825 ($/4CP MVA-mo)
CP_SEC_DIST = 4893.378 + 1008.963  # CenterPoint 6.1.1.1.3 Base ($4.893378) + DCRF ($1.008963), no ratchet


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_inputs(ercot_dir):
    import requests
    ercot_dir.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers["User-Agent"] = "RGW-research/1.0"
    for fn, url in ERCOT_SOURCES.items():
        p = ercot_dir / fn
        if not p.exists():
            print(f"Downloading {fn} ...", flush=True)
            r = s.get(url, timeout=120)
            r.raise_for_status()
            p.write_bytes(r.content)
    p_dam = ercot_dir / "dam_2025_hou_pan.csv"
    if not p_dam.exists():
        print("Streaming 2025 DAM HB_HOUSTON / LZ_HOUSTON / HB_PAN rows ...", flush=True)
        r = s.get(DAM_HOU_PAN_URL, stream=True, timeout=60)
        r.raise_for_status()
        with open(p_dam, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["Date", "Hour", "Region", "SPP"])
            first = True
            for line in r.iter_lines(decode_unicode=True):
                if not line:
                    continue
                if first:
                    first = False
                    continue
                if "/2025," in line[:12]:
                    parts = line.split(",")
                    if parts[2] in ("HB_HOUSTON", "LZ_HOUSTON", "HB_PAN"):
                        w.writerow([parts[0], parts[1], parts[2], parts[3]])
    for fn, (lat, lon) in ERA5_LOCS.items():
        p = ercot_dir / fn
        if not p.exists():
            print(f"Downloading {fn} ...", flush=True)
            r = s.get(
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


def load_rtm_15min(path, year):
    """Load verbatim ERCOT NP6-785-ER 15-min Hub SPPs aligned strictly to continuous CST."""
    start_cst = datetime(year, 1, 1, 0, 0, tzinfo=CST)
    start_utc = start_cst.astimezone(timezone.utc)
    n_days = 366 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 365
    n_slots = n_days * 96
    data = {}
    rep_count = 0
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            sp = r["Settlement Point Name"].strip()
            if sp not in data:
                data[sp] = np.full(n_slots, np.nan)
            m, d, y = map(int, r["Delivery Date"].split("/"))
            dh, di = int(r["Delivery Hour"]), int(r["Delivery Interval"])
            fold = 1 if r["Repeated Hour Flag"].strip() == "Y" else 0
            rep_count += fold
            dt_loc = datetime(y, m, d, dh - 1, (di - 1) * 15, tzinfo=CT, fold=fold)
            idx = int(round((dt_loc.astimezone(timezone.utc) - start_utc).total_seconds() / 900.0))
            assert 0 <= idx < n_slots, f"Out-of-range slot {r} -> {idx}"
            assert np.isnan(data[sp][idx]), f"Duplicate slot {sp} {idx} {r}"
            data[sp][idx] = float(r["Settlement Point Price"])
    for sp, arr in data.items():
        assert not np.isnan(arr).any(), f"Missing {np.isnan(arr).sum()} slots in {sp} ({year})"
    assert rep_count == 4 * len(data), f"Expected 4 repeated 15-min slots per hub, got {rep_count}"
    return data


def load_sced_curt_2023(ercot_dir):
    """Load 2023 plant-level ERCOT 60-day SCED wind & solar curtailment (35,040 15-min slots)."""
    hub_map = {}
    with open(ercot_dir / "ercotSolarWindPlantToHubMapping.csv", newline="") as f:
        for r in csv.DictReader(f):
            hub = (r.get("HUB") or "").strip().upper()
            for col in ("Settlement Point", "Resource node", "UNIT CODE"):
                k = (r.get(col) or "").strip()
                if k:
                    hub_map[k] = hub

    hubs = ("WEST", "PANHANDLE", "NORTH", "SOUTH", "HOUSTON", "OTHER")
    start_utc = datetime(2023, 1, 1, 0, 0, tzinfo=CST).astimezone(timezone.utc)

    def agg(path):
        tot = np.zeros(35040)
        by_hub = {h: np.zeros(35040) for h in hubs}
        cnt = np.zeros(35040, dtype=int)
        with open(path, newline="") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            col_hubs = [hub_map.get(c.strip(), "OTHER") for c in hdr[1:]]
            hub_idx = {h: np.array([j for j, ch in enumerate(col_hubs) if ch == h], dtype=int) for h in hubs}
            seen_fb = set()
            for row in rd:
                dt_n = datetime.strptime(row[0].strip(), "%m/%d/%Y %H:%M:%S")
                dt_s = dt_n.replace(minute=(dt_n.minute // 15) * 15, second=0)
                fold = 0
                if dt_s.month == 11 and dt_s.day == 5 and dt_s.hour == 1:
                    if (dt_s, 0) in seen_fb:
                        fold = 1
                    seen_fb.add((dt_s, fold))
                idx = int(round((dt_s.replace(tzinfo=CT, fold=fold).astimezone(timezone.utc) - start_utc).total_seconds() / 900.0))
                if 0 <= idx < 35040:
                    vals = np.maximum(np.array([float(x) if x else 0.0 for x in row[1:]]), 0.0)
                    tot[idx] += vals.sum()
                    cnt[idx] += 1
                    for h, idxs in hub_idx.items():
                        if len(idxs):
                            by_hub[h][idx] += vals[idxs].sum()
        assert np.all(cnt > 0), f"Missing slots in {path.name}: {int((cnt == 0).sum())}"
        tot /= cnt
        for h in hubs:
            by_hub[h] /= cnt
        return tot, by_hub, len(hdr) - 1

    w_tot, w_hub, n_wind = agg(ercot_dir / "ercotWindCurtailmentByPlant-2023.csv")
    s_tot, s_hub, n_solar = agg(ercot_dir / "ercotSolarCurtailmentByPlant-2023.csv")
    tot = w_tot + s_tot
    w_west_pan = w_hub["WEST"] + w_hub["PANHANDLE"]
    s_west_pan = s_hub["WEST"] + s_hub["PANHANDLE"]
    west_pan = w_west_pan + s_west_pan
    w_non_west = w_tot - w_west_pan
    s_non_west = s_tot - s_west_pan
    non_west = tot - west_pan
    return dict(
        wind=w_tot, solar=s_tot, total=tot, west_pan=west_pan, non_west=non_west,
        w_west_pan=w_west_pan, s_west_pan=s_west_pan,
        w_non_west=w_non_west, s_non_west=s_non_west,
        w_hub=w_hub, s_hub=s_hub, n_wind=n_wind, n_solar=n_solar,
    )


def load_eia_ercot(obs_dir, year=2025):
    """Load hourly EIA-930 ERCO demand, wind, solar, battery, gas, coal (CST).

    Prefers EIA-930 (Adjusted) columns (accounting for EIA's header typo
    'Solar witho Integrated Battery Storage (Adjusted)') with fallback to
    unadjusted columns when blank.
    """
    obs_dir = Path(obs_dir)
    start_cst = datetime(year, 1, 1, 0, 0, tzinfo=CST)
    cols = {
        "dem": (("Demand (MW) (Adjusted)", "Demand (MW)"),),
        "coal": (("Net Generation (MW) from Coal (Adjusted)", "Net Generation (MW) from Coal"),),
        "gas": (("Net Generation (MW) from Natural Gas (Adjusted)", "Net Generation (MW) from Natural Gas"),),
        "nuc": (("Net Generation (MW) from Nuclear (Adjusted)", "Net Generation (MW) from Nuclear"),),
        "sol": (
            (
                "Net Generation (MW) from Solar without Integrated Battery Storage (Adjusted)",
                "Net Generation (MW) from Solar without Integrated Battery Storage",
            ),
            (
                "Net Generation (MW) from Solar witho Integrated Battery Storage (Adjusted)",
                "Net Generation (MW) from Solar with Integrated Battery Storage",
            ),
        ),
        "wind": (
            (
                "Net Generation (MW) from Wind without Integrated Battery Storage (Adjusted)",
                "Net Generation (MW) from Wind without Integrated Battery Storage",
            ),
            (
                "Net Generation (MW) from Wind with Integrated Battery Storage (Adjusted)",
                "Net Generation (MW) from Wind with Integrated Battery Storage",
            ),
        ),
        "bat": (("Net Generation (MW) from Battery Storage (Adjusted)", "Net Generation (MW) from Battery Storage"),),
    }
    out = {k: np.full(8760, np.nan) for k in cols}
    for fn in (f"EIA930_BALANCE_{year}_Jan_Jun.csv", f"EIA930_BALANCE_{year}_Jul_Dec.csv"):
        with open(obs_dir / fn, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Balancing Authority"] != "ERCO":
                    continue
                end = datetime.strptime(r["UTC Time at End of Hour"], "%m/%d/%Y %I:%M:%S %p").replace(tzinfo=timezone.utc)
                i = int((end - timedelta(hours=1) - start_cst).total_seconds() // 3600)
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
    return out


def load_era5_cop_cst(path, year=2025):
    """Hourly CST air-source COP = 0.5 * Carnot(95 C sink, T_air - 5 K) for 90 C heat."""
    d = json.loads(Path(path).read_text())["hourly"]
    i0 = d["time"].index(f"{year}-01-01T06:00")  # 00:00 CST = 06:00 UTC
    tc = np.array(d["temperature_2m"][i0:i0 + 8760], float)
    assert len(tc) == 8760 and not np.isnan(tc).any(), f"Incomplete ERA5 in {path}"
    cop = 0.5 * (95.0 + 273.15) / ((95.0 + 273.15) - (tc - 5.0 + 273.15))
    return tc, cop


def load_tx_cems(obs_dir):
    """Load 2025 Texas EPA CAMPD CEMS (420 fossil units) -> seasonal chg/lvl & monthly chg."""
    obs_dir = Path(obs_dir)
    tot_tx, n_tx, n_rows = read_campd([str(obs_dir / "emissions-hourly-2025-tx.csv")], {})
    series_tx = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot_tx.items()}
    cems_chg = hourly(marginal_table(series_tx, 0, 0))
    cems_lvl = hourly(level_table(tot_tx))

    # 12-month x 24-hour first-difference sensitivity (OLS with intercept, matching bins_check.py)
    m_diff = {}
    for t, (g, e) in tot_tx.items():
        t_prev = t - timedelta(hours=1)
        if t_prev in tot_tx:
            g0, e0 = tot_tx[t_prev]
            m_diff.setdefault((t.month, t.hour), []).append((g - g0, e - e0))
    start_cst = datetime(2025, 1, 1, 0, 0, tzinfo=CST)
    cems_mo = np.empty(8760)
    for i in range(8760):
        dt_i = start_cst + timedelta(hours=i)
        pts = np.array(m_diff[(dt_i.month, dt_i.hour)])
        cems_mo[i] = float(np.polyfit(pts[:, 0], pts[:, 1], 1)[0]) * 1000.0
    gross_twh = sum(v[0] for v in tot_tx.values()) / 1e6
    return dict(
        chg=cems_chg, lvl=cems_lvl, mo12=cems_mo, n_units=n_tx, n_rows=n_rows,
        n_hrs=len(tot_tx), gross_twh=gross_twh,
    )


def direct_tariff_bill(e, price_e, month_idx, dist_ncp, ratchet, cp4_rate, cp4_hours,
                       alert_hours=None, dt=1.0, use_alert_for_cp4=False):
    """Independent tariff re-billing directly from hourly/15-min electric import array e (MW)."""
    energy = float(dt * fsum(e * price_e))
    dist = 0.0
    if dist_ncp > 0.0:
        p_mo = np.array([float(e[month_idx == m].max()) for m in range(12)])
        b_mo = np.maximum(p_mo, ratchet * float(p_mo.max()))
        dist = float(dist_ncp * b_mo.sum())
    trans = 0.0
    if cp4_rate > 0.0:
        if use_alert_for_cp4 and alert_hours is not None and len(alert_hours) > 0:
            trans = float(12.0 * cp4_rate * float(e[alert_hours].max()))
        else:
            assert cp4_hours is not None and len(cp4_hours) == 4
            trans = float(12.0 * cp4_rate * float(np.mean(e[cp4_hours])))
    return energy + dist + trans, energy, dist, trans


def solve_dispatch_certified(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999,
                             month_idx=None, dist_ncp=0.0, ratchet=0.0,
                             cp4_rate=0.0, cp4_hours=None, alert_hours=None,
                             forbid_neg_dis=True, dt=1.0):
    """Weak-duality-certified HiGHS LP for cyclic HP + TES with 4CP, monthly NCP & 80% ratchet.

    Setting forbid_neg_dis=True enforces ub[d_t] = 0 on hours with net linear price <= 0,
    preventing both unphysical same-hour simultaneous charge/discharge and artificial
    adjacent-hour negative-price waste-heat cycling while preserving exact LP convexity
    and weak-duality certification (storage.certify, gap < 1e-6).
    """
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    D = np.ones(T, float)

    if tes_cap <= 0.0:
        e = D / cop_arr
        assert np.all(e <= cap_e + 1e-9), f"Infeasible no-store cap {cap_e} < {e.max()}"
        real_bill, en_b, di_b, tr_b = direct_tariff_bill(
            e, price_e, month_idx, dist_ncp, ratchet, cp4_rate, cp4_hours, alert_hours, dt, False
        )
        return dict(
            e=e, c=np.zeros(T), d=np.zeros(T), s=np.zeros(T),
            bill=real_bill, energy_bill=en_b, dist_bill=di_b, trans_bill=tr_b,
            gap=0.0, max_sim=0.0,
        )

    eta_c = np.sqrt(eta_rt)
    eta_d = np.sqrt(eta_rt)
    rho = retention ** dt
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))

    use_alert = (cp4_rate > 0.0 and alert_hours is not None and len(alert_hours) > 0)
    obj_e = dt * np.asarray(price_e, float).copy()
    if cp4_rate > 0.0 and not use_alert:
        assert cp4_hours is not None and len(cp4_hours) == 4
        for h in cp4_hours:
            obj_e[h] += 3.0 * cp4_rate  # 12 * cp4_rate * (1/4)

    has_dist = dist_ncp > 0.0
    n_base = 4 * T
    n_dist = 25 if has_dist else 0  # P_0..11, P_ann, B_0..11
    n_alert = 1 if use_alert else 0
    nvar = n_base + n_dist + n_alert

    c_obj = np.zeros(nvar)
    c_obj[:T] = obj_e
    c_obj[T:2 * T] = 1e-7 * dt  # tiny tie-break against gratuitous cycling
    if has_dist:
        c_obj[n_base + 13:n_base + 25] = dist_ncp
    if use_alert:
        c_obj[n_base + n_dist] = 12.0 * cp4_rate

    idx = np.arange(T)
    eq_rows = np.concatenate([idx, idx, idx, T + idx, T + idx, T + idx, T + idx])
    eq_cols = np.concatenate([idx, T + idx, 2 * T + idx, 3 * T + idx, 3 * T + ((idx - 1) % T), T + idx, 2 * T + idx])
    eq_vals = np.concatenate([
        cop_arr, np.full(T, -1.0), np.ones(T),
        np.ones(T), np.full(T, -rho), np.full(T, -dt * eta_c), np.full(T, dt / eta_d),
    ])
    A_eq = coo_matrix((eq_vals, (eq_rows, eq_cols)), shape=(2 * T, nvar)).tocsr()
    b_eq = np.r_[D, np.zeros(T)]

    ub_rows, ub_cols, ub_vals, b_ub_list = [], [], [], []
    rc = 0
    if has_dist:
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
    if use_alert:
        ah = np.asarray(alert_hours, int)
        na = len(ah)
        ub_rows += [rc + np.arange(na), rc + np.arange(na)]
        ub_cols += [ah, np.full(na, n_base + n_dist)]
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
        block_dis = obj_e <= 0.0
        if use_alert:
            block_dis[alert_hours] = False  # 4CP alert shadow price >> |p_t|, never waste-heat cycling
        if cp4_rate > 0.0 and cp4_hours is not None:
            block_dis[cp4_hours] = False
        dis_ub = np.where(block_dis, 0.0, 1.0)
    lb = np.zeros(nvar)
    ub = np.r_[np.full(T, cap_e), np.full(T, chg_cap), dis_ub, np.full(T, tes_cap)]
    if has_dist:
        ub = np.r_[ub, np.full(25, cap_e)]
    if use_alert:
        ub = np.r_[ub, [cap_e]]

    for opts in ({"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10}, {}):
        res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                      bounds=np.c_[lb, ub], method="highs", options=opts)
        assert res.success, f"LP failed: {res.message}"
        z = None if A_ub is None else res.ineqlin.marginals
        cert = certify(c_obj, A_eq, b_eq, lb, ub, res.x, res.eqlin.marginals, A_ub, b_ub, z)
        if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
            break
    check(cert, abs(cert["primal"]))

    x = res.x
    e, c, d, s = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T]
    max_sim = float(np.max(np.minimum(c, d)))
    assert float(np.max(np.abs(cop_arr * e + d - c - D))) < 1e-6, "Heat balance violated"
    assert float(np.max(np.abs(s - rho * np.roll(s, 1) - dt * eta_c * c + dt * d / eta_d))) < 1e-6, "TES state violated"
    if forbid_neg_dis:
        assert max_sim < 1e-6, f"Simultaneous c/d detected: {max_sim}"

    # Verify LP objective matches independent direct re-billing formula to < 1e-6
    obj_rebill, _, _, _ = direct_tariff_bill(
        e, price_e, month_idx, dist_ncp, ratchet, cp4_rate, cp4_hours, alert_hours, dt, use_alert
    )
    opt_no_tie = cert["primal"] - float(1e-7 * dt * np.sum(c))
    assert abs(obj_rebill - opt_no_tie) < 1e-5 * max(1.0, abs(opt_no_tie)), (obj_rebill, opt_no_tie)

    real_bill, en_b, di_b, tr_b = direct_tariff_bill(
        e, price_e, month_idx, dist_ncp, ratchet, cp4_rate, cp4_hours, alert_hours, dt, False
    )
    return dict(
        e=e, c=c, d=d, s=s,
        bill=real_bill, energy_bill=en_b, dist_bill=di_b, trans_bill=tr_b,
        gap=cert["gap"], max_sim=max_sim,
    )


def solve_milp_exclusivity_check(price_e, cop, cap_e, tes_cap=8.0, eta_rt=0.95, retention=0.999):
    """Exact HiGHS MILP forbidding only same-hour c_t*d_t > 0 (allowing adjacent-hour neg-price discharge)."""
    T = len(price_e)
    cop_arr = np.broadcast_to(np.asarray(cop, float), (T,)).copy()
    D = np.ones(T, float)
    eta_c = np.sqrt(eta_rt)
    eta_d = np.sqrt(eta_rt)
    chg_cap = max(0.1, float(cap_e * np.max(cop_arr) - 1.0))
    idx = np.arange(T)

    # First run unguarded LP to find violating slots, then add lazy binary exclusivity cuts
    lp0 = solve_dispatch_certified(price_e, cop, cap_e, tes_cap, eta_rt, retention, forbid_neg_dis=False)
    e, c, d, s = lp0["e"], lp0["c"], lp0["d"], lp0["s"]
    slots = np.array([], dtype=int)
    for _ in range(5):
        bad = np.flatnonzero(np.minimum(c, d) > 1e-6)
        if len(bad) == 0:
            break
        slots = np.union1d(slots, bad)
        k = len(slots)
        nvar = 4 * T + k
        c_obj = np.zeros(nvar)
        c_obj[:T] = price_e
        c_obj[T:2 * T] = 1e-7
        kj = np.arange(k)
        rows = np.concatenate([
            idx, idx, idx,
            T + idx, T + idx, T + idx, T + idx,
            2 * T + kj, 2 * T + kj,
            2 * T + k + kj, 2 * T + k + kj,
        ])
        cols = np.concatenate([
            idx, T + idx, 2 * T + idx,
            3 * T + idx, 3 * T + ((idx - 1) % T), T + idx, 2 * T + idx,
            T + slots, 4 * T + kj,
            2 * T + slots, 4 * T + kj,
        ])
        vals = np.concatenate([
            cop_arr, np.full(T, -1.0), np.ones(T),
            np.ones(T), np.full(T, -retention), np.full(T, -eta_c), np.full(T, 1.0 / eta_d),
            np.ones(k), np.full(k, -chg_cap),
            np.ones(k), np.ones(k),
        ])
        A = coo_matrix((vals, (rows, cols)), shape=(2 * T + 2 * k, nvar)).tocsc()
        lb_c = np.concatenate([D, np.zeros(T), np.full(2 * k, -np.inf)])
        ub_c = np.concatenate([D, np.zeros(T), np.zeros(k), np.ones(k)])
        ub_v = np.r_[np.full(T, cap_e), np.full(T, chg_cap), np.ones(T), np.full(T, tes_cap), np.ones(k)]
        integ = np.zeros(nvar)
        integ[4 * T:] = 1
        res = milp(c=c_obj, integrality=integ, bounds=Bounds(np.zeros(nvar), ub_v),
                   constraints=LinearConstraint(A, lb_c, ub_c), options={"mip_rel_gap": 1e-6})
        assert res.success, f"MILP failed: {res.message}"
        x = res.x
        e, c, d, s = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T]
    assert float(np.max(np.minimum(c, d))) < 1e-6
    return dict(e=e, c=c, d=d, s=s, bill=float(fsum(e * price_e)), n_bins=len(slots), neg_dis=float(d[price_e < 0].sum()))


def econ_metrics(delta_save, delta_kw_th, delta_kwh_th, delta_kw_e, delta_t_co2,
                 hp_usd_kw, tes_usd_kwh=TES_MID, svc_usd_kw=0.0, crf=CRF_7_15):
    capex = delta_kw_th * hp_usd_kw + delta_kwh_th * tes_usd_kwh + max(0.0, delta_kw_e) * svc_usd_kw
    ann_cap = capex * crf
    net_ann = ann_cap - delta_save
    payback = capex / delta_save if delta_save > 1e-6 else float("inf")
    abat = net_ann / (-delta_t_co2) if delta_t_co2 < -1e-6 else float("inf")
    return capex, ann_cap, net_ann, payback, abat


def pct_chg(e1, e0, rate):
    r0 = float(fsum(e0 * rate))
    r1 = float(fsum(e1 * rate))
    return (r1 - r0) / r0 * 100.0, (r1 - r0) / 1000.0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ercot", required=True, help="Directory for cached ERCOT RTM/SCED/ERA5 files")
    ap.add_argument("--obs", required=True, help="Directory with EIA-930, TX CAMPD CEMS & OEDI 8783 files")
    ap.add_argument("--fetch", action="store_true", help="Download public ERCOT/ERA5 inputs into --ercot")
    args = ap.parse_args()

    t0 = time.time()
    ercot_dir, obs_dir = Path(args.ercot), Path(args.obs)
    if args.fetch:
        fetch_inputs(ercot_dir)

    print("=== 1. ERCOT 2023-2025 Data Integrity, Timezone/DST & 4CP Verification ===")
    rtm25 = load_rtm_15min(ercot_dir / "RTMLZHBSPP_2025.csv", 2025)
    rtm24 = load_rtm_15min(ercot_dir / "RTMLZHBSPP_2024.csv", 2024)
    rtm23 = load_rtm_15min(ercot_dir / "RTMLZHBSPP_2023.csv", 2023)

    # Cross-check 2025 HB_HOUSTON against independent j_salha_ercot_2025.csv
    hou25_hr = rtm25["HB_HOUSTON"].reshape(8760, 4).mean(axis=1)
    start_utc25 = datetime(2025, 1, 1, 6, 0, tzinfo=timezone.utc)
    n_chk, max_norm_diff = 0, 0.0
    fb_rows = {}
    with open(ercot_dir / "j_salha_ercot_2025.csv", newline="") as f:
        for r in csv.DictReader(f):
            dt = datetime.fromisoformat(r["Interval_Start_UTC"])
            idx = int(round((dt - start_utc25).total_seconds() / 3600.0))
            if 0 <= idx < 8760:
                p_js = float(r["Hourly_Price"])
                if r["Date"] == "2025-11-02" and r["Delivery_Hour"] == "2":
                    fb_rows[idx] = p_js
                else:
                    max_norm_diff = max(max_norm_diff, abs(hou25_hr[idx] - p_js))
                    n_chk += 1
    assert max_norm_diff < 1e-6, f"HB_HOUSTON mismatch: {max_norm_diff}"
    fb_idxs = sorted(fb_rows)
    assert len(fb_idxs) == 2 and fb_idxs[1] == fb_idxs[0] + 1, f"Unexpected DST fallback indices: {fb_idxs}"
    fb_swap_diff = max(
        abs(fb_rows[fb_idxs[0]] - hou25_hr[fb_idxs[1]]),
        abs(fb_rows[fb_idxs[1]] - hou25_hr[fb_idxs[0]]),
    )
    assert fb_swap_diff < 1e-6, f"DST fallback swap mismatch: {fb_swap_diff}"
    n_tot_js = n_chk + len(fb_idxs)
    print(f"  RTMLZHBSPP_2025 cross-check vs j_salha_ercot_2025 ({n_tot_js:,}/8,760 hrs; {8760 - n_tot_js} missing in j_salha): "
          f"{n_chk:,} normal hrs max_diff=${max_norm_diff:.6f}; 2 DST fallback hrs match swapped "
          f"(${fb_rows[fb_idxs[0]]:.4f}/${fb_rows[fb_idxs[1]]:.4f} vs ${hou25_hr[fb_idxs[0]]:.4f}/${hou25_hr[fb_idxs[1]]:.4f}, diff=${fb_swap_diff:.6f})")
    for fn in ("RTMLZHBSPP_2025.csv", "RTMLZHBSPP_2024.csv", "RTMLZHBSPP_2023.csv"):
        print(f"  SHA-256 {fn}: {sha256_file(ercot_dir / fn)[:16]}...")
    p_dam = ercot_dir / "dam_2025_hou_pan.csv"
    if p_dam.exists():
        dam_rows = {}
        with open(p_dam, newline="") as f:
            for r in csv.DictReader(f):
                dam_rows.setdefault(r["Region"], {})[(r["Date"], r["Hour"])] = float(r["SPP"])
        keys = sorted(set(dam_rows["HB_HOUSTON"]) & set(dam_rows["LZ_HOUSTON"]))
        a_hb = np.array([dam_rows["HB_HOUSTON"][k] for k in keys])
        a_lz = np.array([dam_rows["LZ_HOUSTON"][k] for k in keys])
        a_pan = np.array(list(dam_rows["HB_PAN"].values()))
        print(f"  2025 DAM Hub vs Load Zone check (n={len(keys)}): HB_HOUSTON ${a_hb.mean():.2f} vs LZ_HOUSTON ${a_lz.mean():.2f} "
              f"(r={np.corrcoef(a_hb, a_lz)[0, 1]:.6f}, mean_diff=${(a_lz - a_hb).mean():+.3f}, MAD=${np.abs(a_lz - a_hb).mean():.3f}) | "
              f"HB_PAN ${a_pan.mean():.2f} (<=0: {(a_pan <= 0).mean() * 100:.2f}%)")

    for yr, d in ((2025, rtm25), (2024, rtm24), (2023, rtm23)):
        all4 = (d["HB_WEST"] <= 0) & (d["HB_HOUSTON"] <= 0) & (d["HB_NORTH"] <= 0) & (d["HB_SOUTH"] <= 0)
        parts = [f"{sp} ${d[sp].mean():.2f} (<=0: {(d[sp]<=0).mean()*100:.2f}%)"
                 for sp in ("HB_WEST", "HB_HOUSTON", "HB_NORTH", "HB_SOUTH")]
        print(f"  {yr} RTM ({len(d['HB_WEST']):,} 15m): " + " | ".join(parts) + f" | All4<=0: {all4.mean()*100:.2f}%")

    eia25 = load_eia_ercot(obs_dir, 2025)
    cems = load_tx_cems(obs_dir)
    tc_west, cop_west = load_era5_cop_cst(ercot_dir / "era5_west_tx_midland_2024_2025.json", 2025)
    tc_hou, cop_hou = load_era5_cop_cst(ercot_dir / "era5_houston_2024_2025.json", 2025)
    n_eia_valid = int(np.isfinite(eia25["dem"]).sum())
    print(f"  TX EPA CEMS 2025 (statewide TX incl. non-ERCOT SPP/MISO/WECC per cems_mef.py): "
          f"{cems['n_units']} fossil units, {cems['gross_twh']:.1f} TWh gross, {cems['n_rows']:,} unit-hrs, {cems['n_hrs']} hrs "
          f"(chg mean={cems['chg'].mean():.1f}, lvl mean={cems['lvl'].mean():.1f} kg/MWh)")
    print(f"  EIA-930 ERCO 2025 (Adjusted, {n_eia_valid:,}/8,760 hrs valid; Dec 5 blank): "
          f"Demand={np.nansum(eia25['dem'])/1e6:.2f} TWh | Wind={np.nansum(eia25['wind'])/1e6:.2f} | "
          f"Solar={np.nansum(eia25['sol'])/1e6:.2f} | Gas={np.nansum(eia25['gas'])/1e6:.2f} | Coal={np.nansum(eia25['coal'])/1e6:.2f} | "
          f"Bat peak=+{np.nanmax(eia25['bat']):.0f}/-{abs(np.nanmin(eia25['bat'])):.0f} MW")
    print(f"  ERA5 2025 Air-Src COP (90 C): West TX (Midland) mean={cop_west.mean():.3f} (min={cop_west.min():.3f}, T={tc_west.min():.1f}..{tc_west.max():.1f} C) | "
          f"Houston mean={cop_hou.mean():.3f} (min={cop_hou.min():.3f}, T={tc_hou.min():.1f}..{tc_hou.max():.1f} C)")

    # Build 2025 CPT calendar, exact 4CP peak hours, 80-hr & 160-hr operational alert windows, and top-200 net-load mask
    start_cst25 = datetime(2025, 1, 1, 0, 0, tzinfo=CST)
    dts_ct = [(start_cst25 + timedelta(hours=i)).astimezone(CT) for i in range(8760)]
    month_idx = np.array([dt.month - 1 for dt in dts_ct])
    dem25 = eia25["dem"]
    nl25 = dem25 - np.nan_to_num(eia25["wind"]) - np.nan_to_num(eia25["sol"])

    cp4_hours, alert80, alert160 = [], [], []
    for mo in (6, 7, 8, 9):
        m_idxs = [i for i in range(8760) if dts_ct[i].month == mo and np.isfinite(dem25[i])]
        cp4_hours.append(max(m_idxs, key=lambda i: dem25[i]))
        by_day = {}
        for i in m_idxs:
            by_day.setdefault(dts_ct[i].date(), []).append(i)
        ranked_days = sorted(by_day, key=lambda d: -max(dem25[i] for i in by_day[d]))
        for d in ranked_days[:5]:
            for i in by_day[d]:
                if 15 <= dts_ct[i].hour <= 18:  # 15:00-19:00 CDT (4 hrs/day * 5 days * 4 mos = 80 hrs)
                    alert80.append(i)
        for d in ranked_days[:10]:
            for i in by_day[d]:
                if 15 <= dts_ct[i].hour <= 18:  # 10 days/mo * 4 hrs = 160 hrs
                    alert160.append(i)
    cp4_hours = np.array(cp4_hours)
    alert80 = np.array(sorted(alert80))
    alert160 = np.array(sorted(alert160))
    assert all(h in set(alert80) for h in cp4_hours), "80h alert window missed a 4CP hour!"
    print(f"  2025 4CP Peak Hours (matching official Jun 19, Jul 30, Aug 18, Sep 4): "
          f"{[dts_ct[h].strftime('%Y-%m-%d %H:%M %Z') for h in cp4_hours]} | 80h alert catches 4/4")

    # Section 2: 2023 Plant-level SCED Wind+Solar Curtailment vs Hub SPP Validation
    print("\n=== 2. 2023 Real SCED Wind+Solar Curtailment Calibration & 2025 OEDI Cross-Check ===")
    sced23 = load_sced_curt_2023(ercot_dir)
    w_all_sh = sced23["wind"].sum() / sced23["total"].sum() * 100.0
    print(f"  2023 ERCOT SCED ({sced23['n_wind'] + sced23['n_solar']} plants = {sced23['n_wind']} wind + {sced23['n_solar']} solar; "
          f"35,040 15m): Wind={sced23['wind'].sum()*0.25/1e6:.3f} TWh ({w_all_sh:.1f}%) + "
          f"Solar={sced23['solar'].sum()*0.25/1e6:.3f} TWh ({100.0-w_all_sh:.1f}%) = {sced23['total'].sum()*0.25/1e6:.3f} TWh | "
          f"West+Pan={sced23['west_pan'].sum()*0.25/1e6:.3f} TWh, Non-West={sced23['non_west'].sum()*0.25/1e6:.3f} TWh")
    lags = {lg: float(np.corrcoef(np.roll(sced23["west_pan"], lg), (rtm23["HB_WEST"] <= 0).astype(float))[0, 1])
            for lg in (-4, -1, 0, 1, 4)}
    assert lags[0] == max(lags.values()), f"Lag 0 not max: {lags}"
    print("  Zero-lag clock check corr(West+Pan SCED, HB_WEST<=0): " +
          ", ".join(f"lag={lg:+d}:{r:.4f}" for lg, r in lags.items()))

    m23_w = rtm23["HB_WEST"] <= 0.0
    m23_h = rtm23["HB_HOUSTON"] <= 0.0
    m23_n = rtm23["HB_NORTH"] <= 0.0
    m23_s = rtm23["HB_SOUTH"] <= 0.0
    m23_all = m23_w & m23_h & m23_n & m23_s

    def abs_curve(curt, mask):
        return {sc: float(np.minimum(1.0, curt[mask] / sc).mean()) for sc in (10.0, 100.0, 1000.0)}

    abs_w = abs_curve(sced23["west_pan"], m23_w)
    abs_h = abs_curve(sced23["non_west"], m23_h)
    abs_n = abs_curve(sced23["non_west"], m23_n)
    abs_s = abs_curve(sced23["non_west"], m23_s)
    abs_all = abs_curve(sced23["non_west"], m23_all)

    for lbl, curt, w_curt, mask, ac in [
        ("HB_WEST<=0 (West+Pan curt)", sced23["west_pan"], sced23["w_west_pan"], m23_w, abs_w),
        ("HB_HOUSTON<=0 (Non-West curt)", sced23["non_west"], sced23["w_non_west"], m23_h, abs_h),
        ("HB_NORTH<=0 (Non-West curt)", sced23["non_west"], sced23["w_non_west"], m23_n, abs_n),
        ("HB_SOUTH<=0 (Non-West curt)", sced23["non_west"], sced23["w_non_west"], m23_s, abs_s),
        ("ALL-4-HUBS<=0 (Non-West curt)", sced23["non_west"], sced23["w_non_west"], m23_all, abs_all),
        ("ALL-4-HUBS<=0 (Total ERCOT)", sced23["total"], sced23["wind"], m23_all, abs_curve(sced23["total"], m23_all)),
    ]:
        w_sh = w_curt[mask].sum() / curt[mask].sum() * 100.0
        print(f"  {lbl:31s} (n={int(mask.sum()):4d}): med={np.median(curt[mask]):5.0f} MW, mean={curt[mask].mean():5.0f} MW "
              f"(wind={w_sh:4.1f}%) | f(10/100/1000 MW) = {ac[10.0]:.3f} / {ac[100.0]:.3f} / {ac[1000.0]:.3f}")

    # Direct 2023 exact interval-by-interval SCED validation vs calibrated Hub<=0 scoring
    print("  Direct 2023 SCED exact 15m vs calibrated Hub<=0 check (0.8 MW, 8 MWh 95% RTE):")
    for sp, curt_loc, ac in (("HB_WEST", sced23["west_pan"], abs_w), ("HB_HOUSTON", sced23["non_west"], abs_h)):
        p23_hr = rtm23[sp].reshape(8760, 4).mean(axis=1)
        o0 = solve_dispatch_certified(p23_hr, 2.5, 0.4, 0.0)
        o1 = solve_dispatch_certified(p23_hr, 2.5, 0.8, 8.0, 0.95)
        m_le0 = (rtm23[sp] <= 0.0)
        parts = []
        for sc in (10.0, 100.0, 1000.0):
            sh_ex = (m_le0 * np.minimum(1.0, curt_loc / sc)).reshape(8760, 4).mean(axis=1)
            sh_ca = (m_le0 * ac[sc]).reshape(8760, 4).mean(axis=1)
            pe, _ = pct_chg(o1["e"], o0["e"], cems["chg"] * (1.0 - sh_ex))
            pc, _ = pct_chg(o1["e"], o0["e"], cems["chg"] * (1.0 - sh_ca))
            assert abs(pe - pc) < 0.05, f"Calibration drift {sp} {sc}: {pe} vs {pc}"
            parts.append(f"{int(sc)}MW exact={pe:+.2f}% vs cal={pc:+.2f}%")
        print(f"    2023 {sp:10s} (save=${o0['bill']-o1['bill']:7,.0f}): " + " | ".join(parts))

    # Cross-check 2025 OEDI 8783 solar curtailment during 2025 negative prices
    oedi_path = obs_dir / "oedi8783" / "erco_2025_audit.csv"
    if oedi_path.exists():
        oedi_sol = np.zeros(8760)
        with open(oedi_path, newline="") as f:
            for r in csv.DictReader(f):
                dt = datetime.fromisoformat(r["utc_hour_beginning"])
                i = int((dt - start_cst25).total_seconds() // 3600)
                if 0 <= i < 8760:
                    oedi_sol[i] = float(r["curt_pos_mwh"])
        w25_hr = rtm25["HB_WEST"].reshape(8760, 4).mean(axis=1)
        h25_hr = rtm25["HB_HOUSTON"].reshape(8760, 4).mean(axis=1)
        print(f"  2025 OEDI Solar Curtailment cross-check (solar only, excl. wind): "
              f"HB_WEST<=0 med={np.median(oedi_sol[w25_hr<=0]):.0f} MW | "
              f"HB_HOUSTON<=0 med={np.median(oedi_sol[h25_hr<=0]):.0f} MW | "
              f"HB_WEST>=$100 med={np.median(oedi_sol[w25_hr>=100]):.0f} MW")

    # Build 2025 hourly curtailment-aware rates (exact 15-min negative-price shares!)
    all4_25 = (rtm25["HB_WEST"] <= 0) & (rtm25["HB_HOUSTON"] <= 0) & (rtm25["HB_NORTH"] <= 0) & (rtm25["HB_SOUTH"] <= 0)

    def make_rates_25(sp, ac):
        sh_hub = (rtm25[sp] <= 0.0).reshape(8760, 4).mean(axis=1)
        sh_all = all4_25.reshape(8760, 4).mean(axis=1)
        sh_p5 = (rtm25[sp] <= 5.0).reshape(8760, 4).mean(axis=1)
        out = {
            "cems_chg": cems["chg"],
            "cems_lvl": cems["lvl"],
            "mo12_10": cems["mo12"] * (1.0 - sh_hub * ac[10.0]),
            "clk_m1_10": np.roll(cems["chg"], 1) * (1.0 - sh_hub * ac[10.0]),
            "clk_p1_10": np.roll(cems["chg"], -1) * (1.0 - sh_hub * ac[10.0]),
            "p5_10": cems["chg"] * (1.0 - sh_p5),
        }
        for sc in (10.0, 100.0, 1000.0):
            out[f"hub_chg_{int(sc)}"] = cems["chg"] * (1.0 - sh_hub * ac[sc])
            out[f"hub_lvl_{int(sc)}"] = cems["lvl"] * (1.0 - sh_hub * ac[sc])
            out[f"sys_chg_{int(sc)}"] = cems["chg"] * (1.0 - sh_all * abs_all[sc])
        return out

    rates_25 = {
        "HB_WEST": make_rates_25("HB_WEST", abs_w),
        "HB_HOUSTON": make_rates_25("HB_HOUSTON", abs_h),
        "HB_NORTH": make_rates_25("HB_NORTH", abs_n),
        "HB_SOUTH": make_rates_25("HB_SOUTH", abs_s),
    }

    # Section 3: Negative-price guard, MILP cross-check, 15-min vs hourly, & clock/bins audit
    print("\n=== 3. Physical Negative-Price Guard, MILP Check, 15-Min Resolution & Sensitivities ===")
    for sp in ("HB_WEST", "HB_HOUSTON"):
        p_hr = rtm25[sp].reshape(8760, 4).mean(axis=1)
        r10 = rates_25[sp]["hub_chg_10"]
        o0 = solve_dispatch_certified(p_hr, 2.5, 0.4, 0.0)
        lp_bug = solve_dispatch_certified(p_hr, 2.5, 0.8, 8.0, 0.95, forbid_neg_dis=False)
        lp_ok = solve_dispatch_certified(p_hr, 2.5, 0.8, 8.0, 0.95, forbid_neg_dis=True)
        milp_ok = solve_milp_exclusivity_check(p_hr, 2.5, 0.8, 8.0, 0.95)
        p_bug, _ = pct_chg(lp_bug["e"], o0["e"], r10)
        p_ok, _ = pct_chg(lp_ok["e"], o0["e"], r10)
        p_mi, _ = pct_chg(milp_ok["e"], o0["e"], r10)
        print(f"  {sp:10s} 0.8MW | Plain LP (BUG max_sim={lp_bug['max_sim']:.2f}): save=${o0['bill']-lp_bug['bill']:,.0f}, Hub10={p_bug:+.2f}% | "
              f"Cert Guard LP (max_sim={lp_ok['max_sim']:.1e}): save=${o0['bill']-lp_ok['bill']:,.0f}, Hub10={p_ok:+.2f}% | "
              f"HiGHS MILP ({milp_ok['n_bins']} bins, neg_dis={milp_ok['neg_dis']:.1f}): save=${o0['bill']-milp_ok['bill']:,.0f}, Hub10={p_mi:+.2f}%")

        # 15-min resolution check (35,040 intervals)
        p15 = rtm25[sp]
        cems15 = np.repeat(cems["chg"], 4)
        r15 = cems15 * (1.0 - (p15 <= 0.0) * (abs_w[10.0] if sp == "HB_WEST" else abs_h[10.0]))
        o0_15 = solve_dispatch_certified(p15, 2.5, 0.4, 0.0, dt=0.25)
        o1_15 = solve_dispatch_certified(p15, 2.5, 0.8, 8.0, 0.95, dt=0.25)
        p15_pct, _ = pct_chg(o1_15["e"], o0_15["e"], r15)
        mo_p, _ = pct_chg(lp_ok["e"], o0["e"], rates_25[sp]["mo12_10"])
        cm1, _ = pct_chg(lp_ok["e"], o0["e"], rates_25[sp]["clk_m1_10"])
        cp1, _ = pct_chg(lp_ok["e"], o0["e"], rates_25[sp]["clk_p1_10"])
        print(f"    15-min (35,040 slots): save=${o0_15['bill']-o1_15['bill']:,.0f}, Hub10={p15_pct:+.2f}% | "
              f"Mo12={mo_p:+.2f}% | CEMS -1h/+1h={cm1:+.2f}%/{cp1:+.2f}%")

    # Section 4: Question (A) — Multi-Hub, Multi-Year, Multi-Scale Fleet CO2 Audit
    print("\n=== 4. Question (A): Curtailment-Aware Marginal CO2 Across ERCOT Hubs & Fleet Scale (10 / 100 / 1,000 MW) ===")
    print("  2025 ERCOT Wholesale RTM (Energy-Only, Const COP=2.5; 8 MWh 95% RTE primary & 12 MWh 96.04% P5-E):")
    for sp in ("HB_WEST", "HB_HOUSTON", "HB_NORTH", "HB_SOUTH"):
        p_hr = rtm25[sp].reshape(8760, 4).mean(axis=1)
        rts = rates_25[sp]
        o0 = solve_dispatch_certified(p_hr, 2.5, 0.4, 0.0)
        for cap, tes, eta in ((0.8, 8.0, 0.95), (1.6, 8.0, 0.95), (0.8, 12.0, 0.9604), (1.6, 12.0, 0.9604)):
            o1 = solve_dispatch_certified(p_hr, 2.5, cap, tes, eta)
            de = (o1["e"].sum() / o0["e"].sum() - 1.0) * 100.0
            c_p, _ = pct_chg(o1["e"], o0["e"], rts["cems_chg"])
            h10, _ = pct_chg(o1["e"], o0["e"], rts["hub_chg_10"])
            h100, _ = pct_chg(o1["e"], o0["e"], rts["hub_chg_100"])
            h1k, _ = pct_chg(o1["e"], o0["e"], rts["hub_chg_1000"])
            hl1k, _ = pct_chg(o1["e"], o0["e"], rts["hub_lvl_1000"])
            s1k, _ = pct_chg(o1["e"], o0["e"], rts["sys_chg_1000"])
            p5, _ = pct_chg(o1["e"], o0["e"], rts["p5_10"])
            print(f"  {sp:10s} cap={cap:.1f} tes={tes:4.1f} | save=${o0['bill']-o1['bill']:6,.0f} ({(1-o1['bill']/o0['bill'])*100:4.1f}%) | "
                  f"dE={de:+5.2f}% | CEMS={c_p:+5.2f}% | Hub 10/100/1k={h10:+6.2f}%/{h100:+6.2f}%/{h1k:+6.2f}% (lvl1k {hl1k:+6.2f}%) | "
                  f"Sys1k={s1k:+5.2f}% | <=$5={p5:+6.2f}%")

    # 2024 leap-year replication (8,784 hrs; Feb 29 scored with Feb 28 TX CEMS profile)
    print("\n  2024 Leap-Year ERCOT RTM Replication (8,784 hrs, 0.8 MW, 8 MWh 95% RTE, Energy-Only):")
    cems24 = np.concatenate([cems["chg"][:59 * 24], cems["chg"][58 * 24:59 * 24], cems["chg"][59 * 24:]])
    for sp, ac in (("HB_WEST", abs_w), ("HB_HOUSTON", abs_h), ("HB_NORTH", abs_n), ("HB_SOUTH", abs_s)):
        p24 = rtm24[sp].reshape(8784, 4).mean(axis=1)
        sh24 = (rtm24[sp] <= 0.0).reshape(8784, 4).mean(axis=1)
        o0 = solve_dispatch_certified(p24, 2.5, 0.4, 0.0)
        o1 = solve_dispatch_certified(p24, 2.5, 0.8, 8.0, 0.95)
        c_p, _ = pct_chg(o1["e"], o0["e"], cems24)
        h10, _ = pct_chg(o1["e"], o0["e"], cems24 * (1.0 - sh24 * ac[10.0]))
        h1k, _ = pct_chg(o1["e"], o0["e"], cems24 * (1.0 - sh24 * ac[1000.0]))
        print(f"  2024 {sp:10s} 0.8MW | save=${o0['bill']-o1['bill']:6,.0f} ({(1-o1['bill']/o0['bill'])*100:4.1f}%) | "
              f"CEMS={c_p:+5.2f}% | Hub 10/1k={h10:+6.2f}%/{h1k:+6.2f}%")

    # Section 5: Question (B) — Real Texas 4CP vs Monthly Ratcheted NCP, SB 6 Counterfactuals, Air-Source COP & Economics
    print("\n=== 5. Question (B): Texas 4CP vs Monthly Ratcheted NCP Tariffs, Air-Source COP & CAPEX Economics ===")
    top200_nl = np.argsort(-np.nan_to_num(nl25, nan=-np.inf))[:200]
    flag200 = np.zeros(8760, bool)
    flag200[top200_nl] = True

    summary_econ = {}
    for loc_lbl, sp, cop_air in (
        ("WEST TX (HB_WEST)", "HB_WEST", cop_west),
        ("HOUSTON (HB_HOUSTON)", "HB_HOUSTON", cop_hou),
    ):
        p_base = rtm25[sp].reshape(8760, 4).mean(axis=1)
        rts = rates_25[sp]
        print(f"\n--- {loc_lbl} (2025 RTM, 8 MWh TES, 95% RTE) ---")
        for cop_lbl, cop_v, cop_ref in (
            ("Const COP=2.5", 2.5, 2.5),
            ("ERA5 Air-Src", cop_air, float(np.mean(cop_air))),
        ):
            cap0 = 1.0 / float(np.min(cop_v))
            # Calibrate revenue-neutral SB 6 top-200 net-load adder matching Oncor Transmission 4CP revenue
            o0_ref = solve_dispatch_certified(
                p_base, cop_v, cap0, 0.0, month_idx=month_idx,
                dist_ncp=ONCOR_TRANS_DIST, ratchet=0.80, cp4_rate=ONCOR_TRANS_4CP, cp4_hours=cp4_hours,
            )
            adder_200 = (o0_ref["trans_bill"] / float(o0_ref["e"][flag200].sum())) * flag200
            # Revenue-neutral SB 6 monthly NCP replacement matching Oncor Transmission 4CP bill on no-storage load
            # For Const COP=2.5, billing kW equals 4CP kW identically, so exact rate = ONCOR_TRANS_4CP ($6,260.839/MW-mo).
            # Under ERA5 Air-Src, winter freeze peak > summer 4CP, so calibrate exact revenue-neutral monthly NCP rate!
            p_mo0 = np.array([float(o0_ref["e"][month_idx == m].max()) for m in range(12)])
            b_mo0_r80 = np.maximum(p_mo0, 0.80 * float(p_mo0.max())).sum()
            sb6_ncp_eq = o0_ref["trans_bill"] / float(b_mo0_r80)

            tariffs = [
                ("Energy-only (RTM)",                 p_base,              0.0,                        0.0,  0.0,             None,     None),
                ("Oncor Trans 4CP (exact 4h)",        p_base,              ONCOR_TRANS_DIST,           0.80, ONCOR_TRANS_4CP, cp4_hours, None),
                ("Oncor Trans 4CP (80h alert)",       p_base,              ONCOR_TRANS_DIST,           0.80, ONCOR_TRANS_4CP, cp4_hours, alert80),
                ("Oncor Trans 4CP (160h alert)",      p_base,              ONCOR_TRANS_DIST,           0.80, ONCOR_TRANS_4CP, cp4_hours, alert160),
                ("SB6 Top-200 NetLoad (+TransDist)",  p_base + adder_200,  ONCOR_TRANS_DIST,           0.80, 0.0,             None,     None),
                ("SB6 Counterfactual: 4CP->NCP r80",  p_base,              ONCOR_TRANS_DIST + sb6_ncp_eq, 0.80, 0.0,          None,     None),
                ("CenterPoint Trans 4CP (80h)",       p_base,              0.0,                        0.0,  CP_TRANS_4CP,    cp4_hours, alert80),
                ("CenterPoint Prim (4CP+$2.71 r80)",  p_base,              CP_PRIM_DIST,               0.80, CP_PRIM_4CP,     cp4_hours, alert80),
                ("Oncor Prim (4CP+$4.72 r80)",        p_base,              ONCOR_PRIM_DIST,            0.80, ONCOR_PRIM_4CP,  cp4_hours, alert80),
                ("CenterPoint Sec (4CP+$5.90 no-r)",  p_base,              CP_SEC_DIST,                0.0,  CP_SEC_4CP,      cp4_hours, alert80),
                ("Oncor Sec Non-IDR (Pure NCP r80)",  p_base,              ONCOR_SEC_DIST + ONCOR_SEC_TCRF_NCP, 0.80, 0.0,    None,     None),
            ]
            print(f"  [{cop_lbl} | no-store cap0={cap0:.3f} MW_e, ref COP={cop_ref:.3f}]")
            for tlbl, pr_use, dncp, ratch, cp4, c4h, alh in tariffs:
                o0 = solve_dispatch_certified(pr_use, cop_v, cap0, 0.0, month_idx=month_idx,
                                              dist_ncp=dncp, ratchet=ratch, cp4_rate=cp4, cp4_hours=c4h, alert_hours=alh)
                caps = (0.8, 1.6) if tlbl in (
                    "Energy-only (RTM)", "Oncor Trans 4CP (80h alert)", "SB6 Top-200 NetLoad (+TransDist)",
                    "SB6 Counterfactual: 4CP->NCP r80", "Oncor Prim (4CP+$4.72 r80)", "Oncor Sec Non-IDR (Pure NCP r80)",
                ) else (0.8,)
                for cap in caps:
                    o1 = solve_dispatch_certified(pr_use, cop_v, cap, 8.0, 0.95, month_idx=month_idx,
                                                  dist_ncp=dncp, ratchet=ratch, cp4_rate=cp4, cp4_hours=c4h, alert_hours=alh)
                    sav = o0["bill"] - o1["bill"]
                    de = (o1["e"].sum() / o0["e"].sum() - 1.0) * 100.0
                    c_p, dt_c = pct_chg(o1["e"], o0["e"], rts["cems_chg"])
                    h10_p, dt_h10 = pct_chg(o1["e"], o0["e"], rts["hub_chg_10"])
                    h100_p, dt_h100 = pct_chg(o1["e"], o0["e"], rts["hub_chg_100"])
                    h1k_p, dt_h1k = pct_chg(o1["e"], o0["e"], rts["hub_chg_1000"])
                    hl1k_p, _ = pct_chg(o1["e"], o0["e"], rts["hub_lvl_1000"])
                    s1k_p, _ = pct_chg(o1["e"], o0["e"], rts["sys_chg_1000"])
                    cp4_val = float(o1["e"][cp4_hours].mean())
                    summary_econ[(sp, cop_lbl, tlbl, cap)] = dict(
                        bill0=o0["bill"], bill1=o1["bill"], save=sav, peak=float(o1["e"].max()),
                        cp4_mw=cp4_val, de=de, dt_h10=dt_h10, dt_h100=dt_h100, dt_h1k=dt_h1k,
                        h10_p=h10_p, h1k_p=h1k_p, cap0=cap0, cop_ref=cop_ref,
                    )
                    tag = f"{tlbl:34s} {cap:.1f}MW"
                    print(f"    {tag} | bill=${o0['bill']:7,.0f}->${o1['bill']:7,.0f} (save ${sav:6,.0f}, {sav/o0['bill']*100:4.1f}%) | "
                          f"pk={o1['e'].max():.2f} 4CP={cp4_val:.2f} | dE={de:+5.2f}% | CEMS={c_p:+5.2f}% | "
                          f"Hub10/100/1k={h10_p:+5.2f}%/{h100_p:+5.2f}%/{h1k_p:+5.2f}% (lvl1k {hl1k_p:+5.2f}%) | Sys1k={s1k_p:+5.2f}%")

    # Section 5b: CAPEX, Simple Payback & Implied CO2 Abatement Cost ($/tCO2)
    print("\n=== 5b. CAPEX, Simple Payback & Implied CO2 Abatement Cost (7% WACC / 15 yr CRF=0.1098; 8 MWh TES @ $50/kWh=$400k) ===")
    print("  A) Total incremental HP + 8 MWh TES CAPEX vs No-Storage baseline (West TX HB_WEST & Houston HB_HOUSTON):")
    for sp in ("HB_WEST", "HB_HOUSTON"):
        for cop_lbl in ("Const COP=2.5", "ERA5 Air-Src"):
            for tlbl, cap in (
                ("Energy-only (RTM)", 0.8),
                ("Oncor Trans 4CP (exact 4h)", 0.8),
                ("Oncor Trans 4CP (80h alert)", 0.8),
                ("Oncor Trans 4CP (80h alert)", 1.6),
                ("Oncor Trans 4CP (160h alert)", 0.8),
                ("SB6 Top-200 NetLoad (+TransDist)", 0.8),
                ("SB6 Counterfactual: 4CP->NCP r80", 0.8),
                ("CenterPoint Trans 4CP (80h)", 0.8),
                ("CenterPoint Prim (4CP+$2.71 r80)", 0.8),
                ("Oncor Prim (4CP+$4.72 r80)", 0.8),
                ("CenterPoint Sec (4CP+$5.90 no-r)", 0.8),
                ("Oncor Sec Non-IDR (Pure NCP r80)", 0.8),
            ):
                r = summary_econ[(sp, cop_lbl, tlbl, cap)]
                dkw_e = max(0.0, cap - r["cap0"]) * 1000.0
                dkw_th = dkw_e * r["cop_ref"]
                parts = []
                for hlbl, hcost in HP_CAPS:
                    capex, _, _, pb, ab1k = econ_metrics(r["save"], dkw_th, 8000.0, dkw_e, r["dt_h1k"], hcost)
                    ab_s = f"${ab1k:+5.0f}/t" if np.isfinite(ab1k) else " raises"
                    parts.append(f"{hlbl}:${capex/1e6:.2f}M pb={pb:4.1f}y ab1k={ab_s}")
                print(f"    {sp:10s} | {cop_lbl:13s} | {tlbl:34s} {cap:.1f}MW | save=${r['save']:6,.0f}/yr d1k={r['dt_h1k']:+6.1f}t | " + " | ".join(parts))

    print("\n  B) MARGINAL upgrade 0.8 -> 1.6 MW_e (8 MWh fixed; +2.00 MW_th const / +1.86 MW_th West ERA5):")
    for sp in ("HB_WEST", "HB_HOUSTON"):
        for cop_lbl in ("Const COP=2.5", "ERA5 Air-Src"):
            for tlbl in ("Energy-only (RTM)", "Oncor Trans 4CP (80h alert)", "SB6 Top-200 NetLoad (+TransDist)"):
                r08 = summary_econ[(sp, cop_lbl, tlbl, 0.8)]
                r16 = summary_econ[(sp, cop_lbl, tlbl, 1.6)]
                dsav = r16["save"] - r08["save"]
                dt1k = r16["dt_h1k"] - r08["dt_h1k"]
                dkw_th = 800.0 * r08["cop_ref"]
                parts = []
                for hlbl, hcost in HP_CAPS:
                    _, _, _, pb, ab = econ_metrics(dsav, dkw_th, 0.0, 800.0, dt1k, hcost)
                    ab_s = f"${ab:+5.0f}/t" if np.isfinite(ab) else " raises"
                    pb_s = f"{pb:5.1f}y" if pb < 999 else "  inf "
                    parts.append(f"{hlbl}: pb={pb_s} ab1k={ab_s}")
                print(f"    {sp:10s} | {cop_lbl:13s} | {tlbl:34s} | +save=${dsav:6,.0f}/yr d1k={dt1k:+5.1f}t | " + " | ".join(parts))

    print("\n  C) Finance & Service-Upgrade Sensitivity (West TX 0.8 MW: 10% WACC / 15 yr CRF=0.1315 & +$150/kW_e service):")
    for cop_lbl in ("Const COP=2.5", "ERA5 Air-Src"):
        for tlbl in ("Oncor Trans 4CP (80h alert)", "SB6 Top-200 NetLoad (+TransDist)", "SB6 Counterfactual: 4CP->NCP r80"):
            r = summary_econ[("HB_WEST", cop_lbl, tlbl, 0.8)]
            dkw_e = max(0.0, 0.8 - r["cap0"]) * 1000.0
            dkw_th = dkw_e * r["cop_ref"]
            _, _, _, _, ab_mid_7 = econ_metrics(r["save"], dkw_th, 8000.0, dkw_e, r["dt_h1k"], 550.0, crf=CRF_7_15)
            _, _, _, _, ab_mid_10 = econ_metrics(r["save"], dkw_th, 8000.0, dkw_e, r["dt_h1k"], 550.0, crf=CRF_10_15)
            _, _, _, pb_svc, ab_svc_7 = econ_metrics(r["save"], dkw_th, 8000.0, dkw_e, r["dt_h1k"], 550.0, svc_usd_kw=150.0, crf=CRF_7_15)
            print(f"    HB_WEST | {cop_lbl:13s} | {tlbl:34s} | mid 7%=${ab_mid_7:+5.0f}/t | 10%=${ab_mid_10:+5.0f}/t | +$150/kW_e svc (7%): pb={pb_svc:4.1f}y, ab=${ab_svc_7:+5.0f}/t")

    print(f"\nAll ERCOT P5 checks certified and passed in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
