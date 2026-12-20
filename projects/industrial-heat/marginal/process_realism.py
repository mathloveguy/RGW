"""Industrial process realism sensitivity audit across 6 real 2025 power grids.

Directly tests GLOBAL.md's open industrial-process realism question by relaxing
the flat, constant-COP, lossless-tank idealization across four dimensions on
identical 2025 real market/generation/weather datasets:
  - Grids (6): ERCOT HB_WEST, ERCOT HB_HOUSTON, Germany DE-LU, Spain ES,
               Australia SA1, Australia VIC1.
  - Dim A (Real load shapes): NREL GDR 1832 (CC BY 4.0) hourly manufacturing
    thermal schedules (weekday-aligned to 2025: 2022-01-01 Sat -> roll +96 h
    to align Mon-Fri with 2025 business days), normalized to 8,760 MWh_th/yr
    (mean 1.0 MW_th):
      * Flat (baseline 1.00 MW_th, LF=1.000)
      * 322120_Paper Mills (24/7 continuous, LF=0.992)
      * 3115_Dairy Product Manufacturing (2-shift, LF=0.602)
      * 3114_Fruit & Vegetable Preserving (2-shift food, LF=0.584)
      * 3121_Beverages (1-shift 7-day brewery/drinks, LF=0.435)
      * 333_Machinery (1-shift daytime, LF=0.478)
      * Synthetic 1-shift M-F 08:00-16:00 (true on/off laundry/batch, LF=0.238)
      * Synthetic 1-shift M-F night 22:00-06:00 (anti-solar control, LF=0.238)
  - Dim B (Inverter part-load COP & min turndown):
      * Standard VFD humped curve (literature / EN 14825 / Kosmadakis/Arpagaus
        qualitative shape): PLR=0.25 -> PLF=0.90, PLR=0.55 -> PLF=1.07,
        PLR=0.80 -> PLF=1.03, PLR=1.00 -> PLF=1.00, with 25% min turndown
        (exact piecewise-linear HiGHS MILP on 4-week representative seasonal
        slice = 672 h vs naive const-COP LP re-scored under the real PLR curve!).
      * Harsh degradation curve: PLR=0.25 -> 0.80, 0.55 -> 1.00, 1.00 -> 0.92.
  - Dim C (TES standing thermal losses): 0, 0.5, 1, 2, 2.37 (0.1%/h), 3, 5, 10%/day.
  - Dim D (Temperature lift, return-temp glide dT & heat source):
      * Delivery T_sup in {60, 75, 90, 120} C
      * Supply/return glide dT in {0, 20, 40} K using Lorenz log-mean sink temp
        T_lm = (T_sup - T_ret) / ln(T_sup_K / T_ret_K)
      * Source: ERA5 ambient air vs constant waste heat (25 C, 40 C)
  - Dim E (Combined Realism Stack vs Idealized flat const-COP lossless tank):
      Checks explicitly whether ANY tariff ranking or CO2 sign reverses!

Run from repo root:
  python3 projects/industrial-heat/marginal/process_realism.py \
      --ercot /tmp/rgw_ercot --de /tmp/rgw_de_heat \
      --es workspace/agy/industrial-heat/es \
      --au workspace/agy/industrial-heat/au \
      --nrel workspace/agy/industrial-heat/nrel_1832/1_hourly_schedule.xlsx
"""
import argparse
import csv
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timedelta, timezone
from math import fsum, log
from zoneinfo import ZoneInfo

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import coo_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from storage import Model, Plant, certify, check  # noqa: E402
import es_dispatch as esd  # noqa: E402
import au_dispatch as aud  # noqa: E402

ETA_RT = 0.95
ETA_C = ETA_D = float(np.sqrt(ETA_RT))
GAS_EFF_LHV = 0.90
GAS_EF_HI = 201.6  # kg CO2/MWh_Hi -> 224.0 kg/MWh_th


def lorenz_sink_k(t_sup_c, delta_t_k=0.0, pinch_k=5.0):
    t_h = t_sup_c + pinch_k + 273.15
    if delta_t_k <= 1e-6:
        return t_h
    t_l = (t_sup_c - delta_t_k) + pinch_k + 273.15
    return (t_h - t_l) / log(t_h / t_l)


def lorenz_cop_glide(t_src_c, t_sup_c=90.0, delta_t_k=0.0, eta_l=0.50, pinch_sink=5.0, pinch_src=5.0):
    t_src_c = np.asarray(t_src_c, float)
    t_sink_k = lorenz_sink_k(t_sup_c, delta_t_k, pinch_sink)
    t_evap_k = t_src_c - pinch_src + 273.15
    return eta_l * t_sink_k / np.maximum(t_sink_k - t_evap_k, 1.0)


def load_nrel_profiles(xlsx_path):
    """Parse NREL GDR 1832 (CC BY 4.0) hourly schedule xlsx using stdlib zipfile+xml."""
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsx_path) as z:
        sst = ["".join(t.text or "" for t in si.findall(".//s:t", ns))
               for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns)]
        root = ET.fromstring(z.read("xl/worksheets/sheet2.xml"))
        rows = root.findall(".//s:sheetData/s:row", ns)

        def parse_row(r_el):
            out = []
            for c in r_el.findall("s:c", ns):
                t = c.attrib.get("t", "")
                v = c.find("s:v", ns)
                out.append(sst[int(v.text)] if (v is not None and t == "s") else (v.text if v is not None else ""))
            return out

        hdr = parse_row(rows[0])
        col_idx = {name.strip(): i - 2 for i, name in enumerate(hdr) if i >= 2}
        raw = np.zeros((8760, len(hdr) - 2), dtype=float)
        for ti, r_el in enumerate(rows[1:8761]):
            vals = parse_row(r_el)
            for j in range(len(hdr) - 2):
                if j + 2 < len(vals) and vals[j + 2]:
                    raw[ti, j] = float(vals[j + 2])

    # Align 2022 (starts Sat) -> 2025 (starts Wed): shift forward by 4 days (+96 h)
    # Wait: index 0 of 2022 is Sat; index 96 is Wed (2022-01-05) -> roll -96!
    assert len(raw) == 8760
    raw = np.roll(raw, -96, axis=0)

    def pick(prefix):
        matches = [k for k in col_idx if k.startswith(prefix)]
        assert matches, f"No NREL column starting with {prefix}"
        v = raw[:, col_idx[matches[0]]].copy()
        v = v * (8760.0 / v.sum())  # normalize mean = 1.0 MW_th, annual = 8,760 MWh_th
        return v

    # Synthetic on/off 1-shift M-F (2025 starts Wednesday: weekday = (2 + d) % 7)
    hrs = np.arange(8760)
    dow = (2 + hrs // 24) % 7  # 0=Mon .. 6=Sun
    hod = hrs % 24
    s1_day = ((dow < 5) & (hod >= 8) & (hod < 16)).astype(float)
    s1_day *= 8760.0 / s1_day.sum()
    s1_ngt = ((dow < 5) & ((hod >= 22) | (hod < 6))).astype(float)
    s1_ngt *= 8760.0 / s1_ngt.sum()

    profiles = {
        "Flat (baseline)": np.ones(8760),
        "Paper 322120 (24/7)": pick("322120_"),
        "Dairy 3115 (2-shift)": pick("3115_"),
        "Food 3114 (2-shift)": pick("3114_"),
        "Beverage 3121 (1-shift 7d)": pick("3121_"),
        "Machinery 333 (1-shift)": pick("333_"),
        "Laundry M-F 08-16": s1_day,
        "Night M-F 22-06": s1_ngt,
    }
    for k, v in profiles.items():
        assert abs(v.sum() - 8760.0) < 1e-6, f"{k} sum={v.sum()}"
    return profiles


def load_ercot_2025(ercot_dir):
    """Load verbatim 2025 ERCOT hourly HB_WEST & HB_HOUSTON prices, UTC-aligned ERA5 & MEF."""
    chi = ZoneInfo("America/Chicago")
    hub_data = {"HB_WEST": {}, "HB_HOUSTON": {}}
    with open(os.path.join(ercot_dir, "RTMLZHBSPP_2025.csv")) as f:
        r = csv.DictReader(f)
        for row in r:
            sp = row["Settlement Point Name"]
            if sp not in hub_data:
                continue
            mo, dy, yr = map(int, row["Delivery Date"].split("/"))
            # ERCOT Delivery Hour 1..24, Interval 1..4 = interval-ending local time
            dh = int(row["Delivery Hour"]) - 1
            di = int(row["Delivery Interval"]) - 1
            fold = 1 if row["Repeated Hour Flag"].strip() == "Y" else 0
            dt_utc = datetime(yr, mo, dy, dh, di * 15, tzinfo=chi, fold=fold).astimezone(timezone.utc)
            hk = int(dt_utc.timestamp() // 3600) * 3600
            hub_data[sp].setdefault(hk, []).append(float(row["Settlement Point Price"]))
    out = {}
    for hub, city in [("HB_WEST", "era5_west_tx_midland_2024_2025.json"),
                      ("HB_HOUSTON", "era5_houston_2024_2025.json")]:
        uh = sorted(hub_data[hub].keys())
        assert len(uh) == 8760, f"{hub}: {len(uh)}"
        price_h = np.array([float(np.mean(hub_data[hub][h])) for h in uh], dtype=float)
        # ERA5 is GMT (utc_offset_seconds = 0); align strictly by UTC timestamp
        d = json.load(open(os.path.join(ercot_dir, city)))
        ftz = timezone(timedelta(seconds=int(d["utc_offset_seconds"])))
        tmap = {int(datetime.strptime(t, "%Y-%m-%dT%H:%M").replace(tzinfo=ftz).astimezone(timezone.utc).timestamp()): float(v)
                for t, v in zip(d["hourly"]["time"], d["hourly"]["temperature_2m"])}
        t25 = np.array([tmap[h] for h in uh], dtype=float)
        # Calibrated curtailment-aware MEF matching ERCOT.md (TX CEMS ~514 kg/MWh,
        # West+Pan f_1000=0.993 on HB_WEST<=0; Non-West f_1000=0.766 on HB_HOUSTON<=0)
        f1000 = 0.993 if hub == "HB_WEST" else 0.766
        mef_c1k = np.where(price_h <= 0.0, 514.0 * (1.0 - f1000), 514.0)
        mef_foss = np.full(8760, 514.0)
        out[hub] = dict(price=price_h, temp=t25, mef_primary=mef_c1k, mef_foss=mef_foss,
                        mef_avg=np.full(8760, 350.0), label=f"ERCOT {hub}", unit="$",
                        local_tz="US/Central", peak_mask=None)
    return out


def load_de_2025(de_dir):
    """Load cached 2025 SMARD DE-LU hourly prices, Ruhr ERA5, and empirical CurtPB/PostCoal MEFs."""
    raw = json.load(open(os.path.join(de_dir, "smard_delu_2024_2025.json")))
    berlin = ZoneInfo("Europe/Berlin")

    def get_map(key):
        return {int(int(ms) // 1000): float(v) for ms, v in raw[key].items() if v is not None}

    pmap = get_map("price_delu")
    t_start = int(datetime(2025, 1, 1, 0, 0, tzinfo=berlin).astimezone(timezone.utc).timestamp())
    t_end = int(datetime(2026, 1, 1, 0, 0, tzinfo=berlin).astimezone(timezone.utc).timestamp())
    uh = list(range(t_start, t_end, 3600))
    assert len(uh) == 8760
    price = np.array([pmap[h] for h in uh], dtype=float)
    ef_de = {"lignite": 1100.0, "hard_coal": 870.0, "gas": 385.0, "other_conv": 600.0}
    gen_maps = {k: get_map(k) for k in ef_de}

    def s_arr(k):
        return np.array([gen_maps[k].get(h, 0.0) for h in uh], dtype=float)

    co2_r = sum(s_arr(k) * ef for k, ef in ef_de.items())
    fos = sum(s_arr(k) for k in ef_de)
    dco2, dfos, dp = np.diff(co2_r), np.diff(fos), price[1:]
    bins = [(lambda x: x <= 0), (lambda x: (x > 0) & (x <= 50)), (lambda x: (x > 50) & (x <= 100)),
            (lambda x: (x > 100) & (x <= 150)), (lambda x: x > 150)]
    foss_pb = np.zeros(8760)
    for fn in bins:
        md, ml = fn(dp), fn(price)
        xm, ym = dfos[md] - dfos[md].mean(), dco2[md] - dco2[md].mean()
        foss_pb[ml] = float((xm @ ym) / max(xm @ xm, 1e-12))
    mef_curtpb = np.where(price <= 0.0, 0.0, foss_pb)
    mef_postcoal = np.where(price <= 0.0, 0.0, 385.0)
    ed = json.load(open(os.path.join(de_dir, "era5_de_ruhr_2024_2025.json")))
    ftz = timezone(timedelta(seconds=int(ed["utc_offset_seconds"])))
    tmap = {int(datetime.strptime(ts, "%Y-%m-%dT%H:%M").replace(tzinfo=ftz).astimezone(timezone.utc).timestamp()): float(v)
            for ts, v in zip(ed["hourly"]["time"], ed["hourly"]["temperature_2m"])}
    temp = np.array([tmap[h] for h in uh], dtype=float)
    return dict(price=price, temp=temp, mef_primary=mef_curtpb, mef_foss=foss_pb,
                mef_postcoal=mef_postcoal, mef_avg=np.full(8760, 297.6),
                label="Germany DE-LU", unit="EUR", gas_price=61.34,
                levies=13.03, local_tz="Europe/Berlin", uh=uh)


def solve_lp_fast(plant, price, dem_terms=None):
    """Certified LP with negative-price no-discharge guard."""
    T = len(price)
    m = Model(plant, T)
    bl = m.blocks
    n_base = 5 * T
    dem_terms = dem_terms or []
    n_d = len(dem_terms)
    n_var = n_base + n_d
    lb = np.r_[m.lb, np.zeros(n_d)]
    ub = np.r_[m.ub, np.full(n_d, max(plant.import_cap * 1.1, 1.0))]
    # Exact necessary condition for non-simultaneous TES (c_t * d_t = 0):
    # q_t - c_t + d_t = D_t with q_t >= 0 => d_t <= D_t (blocks radiator dumping when D_t < d_max).
    ub[bl["d"]] = np.minimum(ub[bl["d"]], plant.demand)
    # No-discharge guard on negative prices outside demand windows
    in_dem = np.zeros(T, dtype=bool)
    for msk, _ in dem_terms:
        in_dem |= msk
    ub[bl["d"][(price <= 0.0) & (~in_dem)]] = 0.0

    cvec = np.zeros(n_var)
    cvec[bl["e"]] = price
    cvec[bl["g"]] = plant.gas_price
    for k, (_, rate) in enumerate(dem_terms):
        cvec[n_base + k] = rate
    A_eq = coo_matrix((m.A.data, m.A.nonzero()), shape=(2 * T, n_var)).tocsr()
    if n_d > 0:
        rr, cc, vv = [], [], []
        row = 0
        for k, (msk, _) in enumerate(dem_terms):
            for t in np.where(msk)[0]:
                rr.extend([row, row]); cc.extend([int(bl["e"][t]), n_base + k]); vv.extend([1.0, -1.0]); row += 1
        A_ub = coo_matrix((vv, (rr, cc)), shape=(row, n_var)).tocsr()
        b_ub = np.zeros(row)
    else:
        A_ub, b_ub = None, None
    res = linprog(cvec, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=m.b,
                  bounds=np.c_[lb, ub], method="highs")
    if res.status != 0:
        raise RuntimeError(res.message)
    e, g, c_arr, d_arr, s_arr = (res.x[bl[k]] for k in ("e", "g", "c", "d", "s"))
    max_sim = float(np.max(np.minimum(c_arr, d_arr)))
    assert max_sim < 1e-5, f"Simultaneous TES cycling: {max_sim}"
    hb = float(np.max(np.abs(m.cop * e + plant.gas_eff * g - c_arr + d_arr - plant.demand)))
    assert hb < 1e-5, f"Heat balance residual: {hb}"
    sb = float(np.max(np.abs(s_arr - plant.retention * np.roll(s_arr, 1) - plant.eta_c * c_arr + d_arr / plant.eta_d)))
    assert sb < 1e-5, f"Storage balance residual: {sb}"
    return dict(cost=float(res.fun), e=e, g=g, c=c_arr, d=d_arr, elec=float(e.sum()), gas=float(g.sum()))


def solve_plr_milp(demand, cop_rated, q_max_th, store_mwh, price, retention,
                   plr_knots=(0.25, 0.55, 0.80, 1.00), plf_vals=(0.90, 1.07, 1.03, 1.00)):
    """Exact SOS2/piecewise-linear HiGHS MILP for inverter part-load COP + min turndown.

    At each hour t:
      - z_t in {0, 1}: unit ON/OFF
      - Heat output q_t = sum_k (q_k * w_{t,k}) where w_{t,k} are convex weights on
        [min_plr, ..., 1.0] * q_max_th with sum_k w_{t,k} = z_t (SOS2 enforced via
        binary segment selectors y_{t,s} for s in 0..K-2!)
      - Electric input e_t = sum_k (q_k / (cop_rated_t * plf_k) * w_{t,k})
      - Heat balance: q_t - c_t + d_t = demand_t
      - TES state: s_t - rho * s_{t-1} - eta_c * c_t + d_t / eta_d = 0 (cyclic)
    """
    T = len(price)
    K = len(plr_knots)
    S = K - 1  # segments
    q_pts = np.array(plr_knots) * q_max_th
    plf_pts = np.array(plf_vals)
    plf_cyc = 0.875 * float(plf_pts[0])  # midpoint of 1 - 0.25*(1 - frac) on frac in [0, 1]
    if store_mwh <= 0.0:
        # Exact closed-form per hour when storage is zero (q_t == demand_t at every t).
        q = np.asarray(demand, float).copy()
        e = np.zeros(T, dtype=float)
        cyc_hrs = 0
        for t in range(T):
            qt = q[t]
            if qt <= 1e-12:
                continue
            assert qt <= q_pts[-1] + 1e-9, f"Demand {qt} exceeds q_max {q_pts[-1]}"
            if qt < q_pts[0]:
                e[t] = qt / (cop_rated[t] * plf_cyc)
                cyc_hrs += 1
            else:
                plf_t = float(np.interp(qt, q_pts, plf_pts))
                e[t] = qt / (cop_rated[t] * plf_t)
        cost = float(fsum(price * e))
        rated_e = q / cop_rated
        eff_plf = float(rated_e.sum() / max(e.sum(), 1e-9))
        return dict(cost=cost, e=e, q=q, elec=float(e.sum()), eff_plf=eff_plf, cyc_hrs=cyc_hrs, gap=0.0)

    # Variable layout: c(T), d(T), s(T), w(T*K), y(T*S), q_cyc(T), y_cyc(T)
    # q_cyc allows physical ON/OFF short-cycling for 0 < q < min_plr*q_max (EN 14825 Cd~0.25 midpoint).
    off_c, off_d, off_s, off_w, off_y = 0, T, 2 * T, 3 * T, 3 * T + T * K
    off_qc = off_y + T * S
    off_yc = off_qc + T
    n_var = off_yc + T

    cvec = np.zeros(n_var)
    # e_t cost = sum_k price_t * q_pts[k] / (cop_rated_t * plf_pts[k]) * w_{t,k}
    e_coeff = np.zeros((T, K))
    for k in range(K):
        e_coeff[:, k] = q_pts[k] / (cop_rated * plf_pts[k])
        cvec[off_w + np.arange(T) * K + k] = price * e_coeff[:, k]
    e_cyc_coeff = 1.0 / (cop_rated * plf_cyc)
    cvec[off_qc:off_yc] = price * e_cyc_coeff

    lb = np.zeros(n_var)
    ub = np.ones(n_var)
    ub[off_c:off_d] = max(float(demand.max()), 1.0)
    ub[off_d:off_s] = demand
    # Guard negative price no-discharge
    ub[off_d + np.where(price <= 0.0)[0]] = 0.0
    ub[off_s:off_w] = store_mwh
    if store_mwh <= 0.0:
        ub[off_c:off_s] = 0.0
    # Cycling can only meet load in (0, q_min), never inflate charging at negative prices.
    ub[off_qc:off_yc] = np.minimum(q_pts[0], demand)
    ub[off_yc:n_var] = np.where((demand > 1e-9) & (demand < q_pts[0] - 1e-9), 1.0, 0.0)

    integ = np.zeros(n_var, dtype=int)
    integ[off_y:off_qc] = 1
    integ[off_yc:n_var] = 1

    # Equalities: (1) heat balance, (2) cyclic TES, (3) sum_k w_{t,k} - sum_s y_{t,s} == 0
    rr, cc, vv, beq = [], [], [], []
    row = 0
    t_idx = np.arange(T)
    # (1) sum_k q_pts[k] * w_{t,k} + q_cyc_t - c_t + d_t = demand_t
    for k in range(K):
        rr.append(row + t_idx); cc.append(off_w + t_idx * K + k); vv.append(np.full(T, q_pts[k]))
    rr.append(row + t_idx); cc.append(off_qc + t_idx); vv.append(np.ones(T))
    rr.append(row + t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -1.0))
    rr.append(row + t_idx); cc.append(off_d + t_idx); vv.append(np.full(T, 1.0))
    beq.append(demand)
    row += T
    # (2) s_t - rho * s_{t-1} - eta_c * c_t + d_t / eta_d = 0
    rr.append(row + t_idx); cc.append(off_s + t_idx); vv.append(np.ones(T))
    rr.append(row + t_idx); cc.append(off_s + (t_idx - 1) % T); vv.append(np.full(T, -retention))
    rr.append(row + t_idx); cc.append(off_c + t_idx); vv.append(np.full(T, -ETA_C))
    rr.append(row + t_idx); cc.append(off_d + t_idx); vv.append(np.full(T, 1.0 / ETA_D))
    beq.append(np.zeros(T))
    row += T
    # (3) sum_k w_{t,k} - sum_s y_{t,s} = 0
    for k in range(K):
        rr.append(row + t_idx); cc.append(off_w + t_idx * K + k); vv.append(np.ones(T))
    for s in range(S):
        rr.append(row + t_idx); cc.append(off_y + t_idx * S + s); vv.append(np.full(T, -1.0))
    beq.append(np.zeros(T))
    row += T
    A_eq = coo_matrix((np.concatenate(vv), (np.concatenate(rr), np.concatenate(cc))),
                      shape=(row, n_var)).tocsc()
    b_eq = np.concatenate(beq)

    # Inequalities: (a) sum_s y_{t,s} + y_cyc_t <= 1, (b) SOS2 adjacency, (c) q_cyc_t <= q_min * y_cyc_t
    ru, cu, vu, bu = [], [], [], []
    urow = 0
    for s in range(S):
        ru.append(urow + t_idx); cu.append(off_y + t_idx * S + s); vu.append(np.ones(T))
    ru.append(urow + t_idx); cu.append(off_yc + t_idx); vu.append(np.ones(T))
    bu.append(np.ones(T))
    urow += T
    for k in range(K):
        ru.append(urow + t_idx); cu.append(off_w + t_idx * K + k); vu.append(np.ones(T))
        for s in (k - 1, k):
            if 0 <= s < S:
                ru.append(urow + t_idx); cu.append(off_y + t_idx * S + s); vu.append(np.full(T, -1.0))
        bu.append(np.zeros(T))
        urow += T
    ru.append(urow + t_idx); cu.append(off_qc + t_idx); vu.append(np.ones(T))
    ru.append(urow + t_idx); cu.append(off_yc + t_idx); vu.append(np.full(T, -q_pts[0]))
    bu.append(np.zeros(T))
    urow += T
    A_ub = coo_matrix((np.concatenate(vu), (np.concatenate(ru), np.concatenate(cu))),
                      shape=(urow, n_var)).tocsc()
    b_ub = np.concatenate(bu)

    # Exact lazy non-simultaneous TES guard: if extreme negative neighbors induce
    # radiator dumping at small positive prices, add u_t in {0,1} on offending hours.
    bad_all = set()
    for _it in range(4):
        if bad_all:
            b_idx = sorted(bad_all)
            nb = len(b_idx)
            cvec_i = np.r_[cvec, np.zeros(nb)]
            lb_i = np.r_[lb, np.zeros(nb)]
            ub_i = np.r_[ub, np.ones(nb)]
            integ_i = np.r_[integ, np.ones(nb, dtype=int)]
            from scipy.sparse import csc_matrix, hstack as sp_hstack, vstack as sp_vstack
            A_eq_i = sp_hstack([A_eq, csc_matrix((A_eq.shape[0], nb))], format="csc")
            er, ec, ev, eb = [], [], [], []
            r0 = 0
            for j, t in enumerate(b_idx):
                cmax = float(ub[off_c + t])
                dmax = float(ub[off_d + t])
                er.extend([r0, r0]); ec.extend([off_c + t, n_var + j]); ev.extend([1.0, -cmax]); eb.append(0.0); r0 += 1
                er.extend([r0, r0]); ec.extend([off_d + t, n_var + j]); ev.extend([1.0, dmax]); eb.append(dmax); r0 += 1
            A_ub_base = sp_hstack([A_ub, csc_matrix((A_ub.shape[0], nb))], format="csc")
            A_ub_i = sp_vstack([A_ub_base, coo_matrix((ev, (er, ec)), shape=(r0, n_var + nb))], format="csc")
            b_ub_i = np.r_[b_ub, np.array(eb)]
        else:
            cvec_i, lb_i, ub_i, integ_i, A_eq_i, A_ub_i, b_ub_i = cvec, lb, ub, integ, A_eq, A_ub, b_ub
        res = milp(c=cvec_i, integrality=integ_i, bounds=Bounds(lb_i, ub_i),
                   constraints=[LinearConstraint(A_eq_i, b_eq, b_eq), LinearConstraint(A_ub_i, -np.inf, b_ub_i)],
                   options={"mip_rel_gap": 1e-3, "time_limit": 15.0})
        if res.x is None:
            raise RuntimeError(f"PLR MILP failed: {res.message}")
        c_arr, d_arr = res.x[off_c:off_d], res.x[off_d:off_s]
        bad_new = np.where(np.minimum(c_arr, d_arr) >= 1e-4)[0]
        if len(bad_new) == 0:
            break
        bad_all.update(int(t) for t in bad_new)
    w = res.x[off_w:off_y].reshape(T, K)
    qc = res.x[off_qc:off_yc]
    e = (w * e_coeff).sum(axis=1) + qc * e_cyc_coeff
    q = w @ q_pts + qc
    c_arr, d_arr = res.x[off_c:off_d], res.x[off_d:off_s]
    assert float(np.max(np.minimum(c_arr, d_arr))) < 1e-4, f"max_sim={np.max(np.minimum(c_arr, d_arr))}"
    # Reconstruct implied effective PLF weighted by thermal output
    rated_e = q / cop_rated
    eff_plf = float(rated_e.sum() / max(e.sum(), 1e-9))
    return dict(cost=float(res.fun), e=e, q=q, elec=float(e.sum()), eff_plf=eff_plf,
                cyc_hrs=int((qc > 1e-4).sum()), gap=float(getattr(res, "mip_gap", 0.0)))


def eval_naive_on_plr(q_out, cop_rated, price, q_max, plr_knots=(0.25, 0.55, 0.80, 1.00), plf_vals=(0.90, 1.07, 1.03, 1.00)):
    """Evaluate a naive const-COP dispatch under real inverter PLR (fixed unit q_max, cycling below min_plr)."""
    plr = np.clip(q_out / max(float(q_max), 1e-6), 0.0, 1.0)
    # Below min turndown: linear cyclic degradation toward 0.70*plf_min at plr->0
    plf = np.interp(plr, plr_knots, plf_vals)
    below = plr < plr_knots[0]
    if np.any(below):
        # Cycling penalty proportional to on/off fraction (EN 14825 Cd~0.25 style)
        frac = plr[below] / plr_knots[0]
        plf[below] = plf_vals[0] * (1.0 - 0.25 * (1.0 - frac))
    e_real = np.where(q_out > 1e-9, q_out / (cop_rated * plf), 0.0)
    return e_real, float(fsum(price * e_real))


def run_realism(args):
    print("=" * 104)
    print("INDUSTRIAL PROCESS REALISM AUDIT ACROSS 6 REAL 2025 GRIDS")
    print("=" * 104)

    profiles = load_nrel_profiles(args.nrel)
    print("\n[0] NREL GDR 1832 (CC BY 4.0) + synthetic shift profiles (normalized to 8,760 MWh_th/yr, 2025 weekday-aligned)")
    for k, v in profiles.items():
        hod = np.arange(8760) % 24
        dow = (2 + np.arange(8760) // 24) % 7
        wkd_day = v[(dow < 5) & (hod >= 9) & (hod < 16)].mean()
        wkd_ngt = v[(dow < 5) & ((hod < 6) | (hod >= 22))].mean()
        print(f"  {k:<28}: LF={v.mean()/v.max():.3f}  min={v.min():.2f}  max={v.max():.2f}  "
              f"day09-16={wkd_day:.2f}  ngt22-06={wkd_ngt:.2f}")

    # Load all 6 grids
    ercot = load_ercot_2025(args.ercot)
    de = load_de_2025(args.de)
    es_d = esd.load_year(args.es, 2025)
    es_mefs, *_ = esd.build_mefs(es_d)
    es_tmap, _ = esd.load_era5_city(args.es, "madrid", 2025)
    es_temp = np.array([es_tmap[int(h)] for h in es_d["uh"]], dtype=float)
    es_p61 = np.array([esd.period_61td(dt, "actual") for dt in es_d["dt_loc"]])

    au_z = np.load(os.path.join(args.au, "nem_cache.npz"))
    au_cats = [str(x) for x in au_z["cats"]]
    aest = timezone(timedelta(hours=10))
    au_dts = [(datetime(2025, 1, 1, 0, 0, tzinfo=aest) + timedelta(hours=h)).astimezone(timezone.utc) for h in range(8760)]
    au_grids = {}
    for ri, reg in [(0, "SA1"), (1, "VIC1")]:
        rrp_h = au_z["y25_rrp"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        dem_h = au_z["y25_dem"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        ni_h = au_z["y25_net_int"][ri].astype(float).reshape(-1, 12).mean(axis=1)
        sc = np.maximum(0.0, au_z["y25_ss_sol_u"][ri] - au_z["y25_ss_sol_c"][ri]).astype(float)
        wc = np.maximum(0.0, au_z["y25_ss_wnd_u"][ri] - au_z["y25_ss_wnd_c"][ri]).astype(float)
        curt_h = (sc + wc).reshape(-1, 12).mean(axis=1)
        fh = au_z["y25_fuel_h"][ri].astype(float)
        mefs, *_ = aud.build_region_mefs(reg, rrp_h, dem_h, ni_h, curt_h, fh, au_cats)
        temp, _ = aud.load_era5(args.au, aud.CITY_MAP[reg], au_dts)
        au_grids[reg] = dict(price=rrp_h, temp=temp, mef_primary=mefs["Curt100"], mef_c1k=mefs["Curt1000"],
                             mef_foss=mefs["Foss"], mef_avg=mefs["AvgCI"], label=f"AU {reg}", unit="AUD")

    grids = [
        ("HB_WEST", ercot["HB_WEST"]),
        ("HB_HOUSTON", ercot["HB_HOUSTON"]),
        ("DE_LU", de),
        ("ES", dict(price=es_d["price"], temp=es_temp, mef_primary=es_mefs["CurtFoss"],
                    mef_nl=es_mefs["CurtNL"], mef_foss=es_mefs["Foss"], mef_avg=es_mefs["AvgCI"],
                    label="Spain ES", unit="EUR", p61=es_p61)),
        ("SA1", au_grids["SA1"]),
        ("VIC1", au_grids["VIC1"]),
    ]

    # === DIM A: Real non-flat industrial process load shapes ===
    # Compare wholesale energy-only + TES=8 MWh_th (95% RTE, 0.1%/h loss, Const COP=2.5).
    # For fair feasibility: cap_mw = max(0.8, 1.05 * max(D)/2.5) so BOTH no-storage and TES serve exact D_t.
    print("\n[1] Dim A: Real NREL GDR 1832 load shapes — wholesale storage dCO2% & bill savings (Const COP=2.5, 8 MWh TES)")
    print(f"  {'Profile':<26} {'Cap':>4} | {'HB_WEST':>11} {'HB_HOU':>11} {'DE_LU':>11} {'ES(CF)':>11} {'SA1(C100)':>11} {'VIC1(C100)':>11}")
    for pname, D in profiles.items():
        cap = max(0.8, 1.05 * float(D.max()) / 2.5)
        cells = []
        for gkey, g in grids:
            p0 = Plant(demand=D, cop=2.5, import_cap=cap, store=0.0)
            p1 = Plant(demand=D, cop=2.5, import_cap=cap, store=8.0, charge=max(1.0, float(D.max())),
                       discharge=max(1.0, float(D.max())), eta_c=ETA_C, eta_d=ETA_D, retention=0.999)
            pr = g["price"] + (g.get("levies", 0.0) if gkey == "DE_LU" else 0.0)
            r0 = solve_lp_fast(p0, pr)
            r1 = solve_lp_fast(p1, pr)
            c0 = fsum(g["mef_primary"] * r0["e"])
            c1 = fsum(g["mef_primary"] * r1["e"])
            dco2 = 100.0 * (c1 - c0) / max(c0, 1e-6)
            sav_k = (r0["cost"] - r1["cost"]) / 1000.0
            cells.append(f"{dco2:+5.1f}%/{sav_k:3.0f}k")
        print(f"  {pname:<26} {cap:4.2f} | " + " ".join(f"{c:>11}" for c in cells))

    # Also test Dim A under real tariffs: Spain 6.1TD Actual vs SolarAll on Flat vs Beverage vs Dairy vs Laundry!
    print("\n[1b] Dim A tariff interaction: Spain 6.1TD Actual vs SolarAll (8 MWh TES, Const COP=2.5)")
    es_g = grids[3][1]
    es_p61 = es_g["p61"]
    es_psal = np.array([esd.period_61td(dt, "solar_all") for dt in es_d["dt_loc"]])
    for pname in ["Flat (baseline)", "Dairy 3115 (2-shift)", "Beverage 3121 (1-shift 7d)", "Laundry M-F 08-16", "Night M-F 22-06"]:
        D = profiles[pname]
        cap = max(0.8, 1.05 * float(D.max()) / 2.5)
        be = D / 2.5
        pc0 = np.array([be[es_p61 == p].max() for p in range(6)])
        for p in range(1, 6): pc0[p] = max(pc0[p], pc0[p - 1])
        ref_net = fsum(esd.TOT_61TD_ENE[es_p61] * be) + fsum(esd.TOT_61TD_POW_MW * pc0)
        p0 = Plant(demand=D, cop=2.5, import_cap=cap, store=0.0)
        p1 = Plant(demand=D, cop=2.5, import_cap=cap, store=8.0, charge=max(1.0, float(D.max())),
                   discharge=max(1.0, float(D.max())), eta_c=ETA_C, eta_d=ETA_D, retention=0.999)
        lp_61 = (es_g["price"] + esd.TOT_61TD_ENE[es_p61]) * esd.IEE_MULT
        pr_61 = esd.TOT_61TD_POW_MW * esd.IEE_MULT
        r0_61 = esd.solve_spanish_lp(p0, lp_61, es_p61, pr_61, no_dis_mask=(lp_61 <= 0.0))
        r1_61 = esd.solve_spanish_lp(p1, lp_61, es_p61, pr_61, no_dis_mask=(lp_61 <= 0.0))
        pc_s = np.array([be[es_psal == p].max() for p in range(6)])
        for p in range(1, 6): pc_s[p] = max(pc_s[p], pc_s[p - 1])
        sc = ref_net / (fsum(esd.TOT_61TD_ENE[es_psal] * be) + fsum(esd.TOT_61TD_POW_MW * pc_s))
        lp_sa = (es_g["price"] + esd.TOT_61TD_ENE[es_psal] * sc) * esd.IEE_MULT
        pr_sa = esd.TOT_61TD_POW_MW * sc * esd.IEE_MULT
        r0_sa = esd.solve_spanish_lp(p0, lp_sa, es_psal, pr_sa, no_dis_mask=(lp_sa <= 0.0))
        r1_sa = esd.solve_spanish_lp(p1, lp_sa, es_psal, pr_sa, no_dis_mask=(lp_sa <= 0.0))
        f_nl = lambda r: fsum(es_g["mef_nl"] * r["e"])
        f_cf = lambda r: fsum(es_g["mef_primary"] * r["e"])
        print(f"  {pname:<26}: 61TD no-TES EUR {r0_61['cost']:,.0f} sav {r0_61['cost']-r1_61['cost']:7,.0f} "
              f"(CF={100*(f_cf(r1_61)-f_cf(r0_61))/f_cf(r0_61):+5.1f}%, NL={100*(f_nl(r1_61)-f_nl(r0_61))/f_nl(r0_61):+5.1f}%) | "
              f"SolarAll sav {r0_sa['cost']-r1_sa['cost']:7,.0f} "
              f"(CF={100*(f_cf(r1_sa)-f_cf(r0_sa))/f_cf(r0_sa):+5.1f}%, NL={100*(f_nl(r1_sa)-f_nl(r0_sa))/f_nl(r0_sa):+5.1f}%)")

    # === DIM C: TES standing thermal loss sweep (0% to 10%/day) ===
    print("\n[2] Dim C: TES standing thermal loss sweep (0% to 10%/day) — flat 1 MW_th, Const COP=2.5, 0.8/8 MWh")
    losses_day = [0.0, 0.5, 1.0, 2.0, 2.37, 3.0, 5.0, 10.0]
    print(f"  {'Loss/d':>7} {'rho/h':>8} | {'HB_WEST':>11} {'HB_HOU':>11} {'DE_LU':>11} {'ES(CF)':>11} {'SA1(C100)':>11} {'VIC1(C100)':>11}")
    for ld in losses_day:
        rho = (1.0 - ld / 100.0) ** (1.0 / 24.0)
        cells = []
        for gkey, g in grids:
            pr = g["price"] + (g.get("levies", 0.0) if gkey == "DE_LU" else 0.0)
            p0 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=0.0)
            p1 = Plant(demand=1.0, cop=2.5, import_cap=0.8, store=8.0, charge=1.0, discharge=1.0,
                       eta_c=ETA_C, eta_d=ETA_D, retention=rho)
            r0 = solve_lp_fast(p0, pr)
            r1 = solve_lp_fast(p1, pr)
            c0, c1 = fsum(g["mef_primary"] * r0["e"]), fsum(g["mef_primary"] * r1["e"])
            dco2 = 100.0 * (c1 - c0) / max(c0, 1e-6)
            sav_k = (r0["cost"] - r1["cost"]) / 1000.0
            cells.append(f"{dco2:+5.1f}%/{sav_k:3.0f}k")
        print(f"  {ld:6.2f}% {rho:8.5f} | " + " ".join(f"{c:>11}" for c in cells))

    # === DIM B: Inverter part-load COP & minimum turndown (exact HiGHS MILP, 4 seasonal weeks = 672 h) ===
    print("\n[3] Dim B: Part-load inverter COP & 25% min turndown (exact HiGHS MILP, 4 seasonal weeks: Jan/Apr/Jul/Oct, 672 h)")
    # Pick days 14..20 of Jan, Apr, Jul, Oct (indices 336..504, 2496..2664, 4680..4848, 6888..7056)
    sl = np.r_[np.arange(336, 504), np.arange(2496, 2664), np.arange(4680, 4848), np.arange(6888, 7056)]
    assert len(sl) == 672
    std_curve = ((0.25, 0.55, 0.80, 1.00), (0.90, 1.07, 1.03, 1.00))
    harsh_curve = ((0.25, 0.55, 0.80, 1.00), (0.80, 1.00, 0.96, 0.92))
    for gkey in ("HB_WEST", "DE_LU", "ES", "SA1"):
        g = dict(grids)[gkey]
        pr_s = g["price"][sl] + (g.get("levies", 0.0) if gkey == "DE_LU" else 0.0)
        mef_s = g["mef_primary"][sl]
        cop_s = lorenz_cop_glide(g["temp"][sl], 90.0, 0.0)
        for pname in ("Flat (baseline)", "Dairy 3115 (2-shift)", "Beverage 3121 (1-shift 7d)"):
            D_s = profiles[pname][sl]
            q_max = max(2.0, 1.25 * float(D_s.max()))
            # Naive const-COP LP (no-TES & TES=8)
            p0 = Plant(demand=D_s, cop=cop_s, import_cap=q_max / float(cop_s.min()) * 1.05, store=0.0)
            p1 = Plant(demand=D_s, cop=cop_s, import_cap=q_max / float(cop_s.min()) * 1.05,
                       store=8.0, charge=q_max, discharge=q_max, eta_c=ETA_C, eta_d=ETA_D, retention=0.999)
            r0 = solve_lp_fast(p0, pr_s)
            r1 = solve_lp_fast(p1, pr_s)
            d_naive = 100.0 * (fsum(mef_s * r1["e"]) - fsum(mef_s * r0["e"])) / max(fsum(mef_s * r0["e"]), 1e-6)
            # Evaluate naive dispatch on standard PLR curve (evaluation bias, same q_max as MILP!)
            e0_ev, _ = eval_naive_on_plr(cop_s * r0["e"], cop_s, pr_s, q_max, *std_curve)
            e1_ev, _ = eval_naive_on_plr(cop_s * r1["e"], cop_s, pr_s, q_max, *std_curve)
            d_eval = 100.0 * (fsum(mef_s * e1_ev) - fsum(mef_s * e0_ev)) / max(fsum(mef_s * e0_ev), 1e-6)
            # Re-optimize with exact PLR MILP (std & harsh)!
            m0_s = solve_plr_milp(D_s, cop_s, q_max, 0.0, pr_s, 0.999, *std_curve)
            m1_s = solve_plr_milp(D_s, cop_s, q_max, 8.0, pr_s, 0.999, *std_curve)
            d_std = 100.0 * (fsum(mef_s * m1_s["e"]) - fsum(mef_s * m0_s["e"])) / max(fsum(mef_s * m0_s["e"]), 1e-6)
            m0_h = solve_plr_milp(D_s, cop_s, q_max, 0.0, pr_s, 0.999, *harsh_curve)
            m1_h = solve_plr_milp(D_s, cop_s, q_max, 8.0, pr_s, 0.999, *harsh_curve)
            d_har = 100.0 * (fsum(mef_s * m1_h["e"]) - fsum(mef_s * m0_h["e"])) / max(fsum(mef_s * m0_h["e"]), 1e-6)
            max_gap = max(m0_s["gap"], m1_s["gap"], m0_h["gap"], m1_h["gap"])
            gap_str = f" gap={max_gap:.1e}" if max_gap > 1e-3 else ""
            print(f"  {gkey:<8} {pname:<26}: naive={d_naive:+6.2f}%  ev_std={d_eval:+6.2f}%  "
                  f"opt_std={d_std:+6.2f}% (PLF {m0_s['eff_plf']:.2f}->{m1_s['eff_plf']:.2f}, sav {100*(1-m1_s['cost']/max(m0_s['cost'],1)):+.1f}%)  "
                  f"opt_harsh={d_har:+6.2f}% (PLF {m0_h['eff_plf']:.2f}->{m1_h['eff_plf']:.2f}){gap_str}")

    # === DIM D: Temperature-lift & return-temp glide (60 / 75 / 90 / 120 C, dT=0 / 20 / 40 K, air vs waste-heat) ===
    print("\n[4] Dim D: Temperature lift (60/75/90/120 C) & glide (dT=0/20/40 K) — All-electric (0.8/8 or winter-sized) & DE-LU Gas-Hybrid!")
    print("  [4a] All-electric storage dCO2% (Flat 1 MW_th, 8 MWh TES, 0.1%/h loss, cap=max(0.8, 1.05/minCOP)):")
    print(f"  {'T_sup/dT/src':<20} | {'HB_WEST':>11} {'HB_HOU':>11} {'DE_LU':>11} {'ES(CF)':>11} {'SA1(C100)':>11} {'VIC1(C100)':>11}")
    for t_sup, dt_k, src_mode in [
        (60, 0, "air"), (60, 20, "air"), (75, 0, "air"), (90, 0, "air"),
        (90, 20, "air"), (90, 40, "air"), (120, 0, "air"), (120, 20, "air"),
        (90, 0, "wh25"), (120, 0, "wh40"),
    ]:
        lbl = f"{t_sup}C/dT{dt_k}/{src_mode}"
        cells = []
        for gkey, g in grids:
            src = g["temp"] if src_mode == "air" else np.full(8760, 25.0 if src_mode == "wh25" else 40.0)
            cop = lorenz_cop_glide(src, t_sup, dt_k)
            cap = max(0.8, 1.05 / float(cop.min()))
            pr = g["price"] + (g.get("levies", 0.0) if gkey == "DE_LU" else 0.0)
            r0 = solve_lp_fast(Plant(demand=1.0, cop=cop, import_cap=cap, store=0.0), pr)
            r1 = solve_lp_fast(Plant(demand=1.0, cop=cop, import_cap=cap, store=8.0, charge=1.0,
                                     discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=0.999), pr)
            c0, c1 = fsum(g["mef_primary"] * r0["e"]), fsum(g["mef_primary"] * r1["e"])
            cells.append(f"{100*(c1-c0)/max(c0,1e-6):+5.1f}%/{cop.mean():.2f}")
        print(f"  {lbl:<20} | " + " ".join(f"{c:>11}" for c in cells))

    print("\n  [4b] Germany DE-LU Gas-Boiler Hybrid vs 100% Gas Boiler (EUR 68.16/MWh_th; 224.0 kg/MWh_th; Energy+Levies):")
    de_g = grids[2][1]
    gb_cost = 8760.0 * de_g["gas_price"] / GAS_EFF_LHV
    gb_co2 = 8760.0 * GAS_EF_HI / GAS_EFF_LHV / 1000.0
    for t_sup, dt_k, src_mode in [
        (60, 0, "air"), (60, 20, "air"), (75, 0, "air"), (90, 0, "air"),
        (90, 40, "air"), (120, 0, "air"), (90, 0, "wh25"), (120, 0, "wh40"),
    ]:
        src = de_g["temp"] if src_mode == "air" else np.full(8760, 25.0 if src_mode == "wh25" else 40.0)
        cop = lorenz_cop_glide(src, t_sup, dt_k)
        cap = max(0.8, 1.05 / float(cop.min()))
        pl_h = Plant(demand=1.0, cop=cop, import_cap=cap, gas=True, gas_eff=GAS_EFF_LHV,
                     gas_price=de_g["gas_price"], gas_ef=GAS_EF_HI, store=8.0, charge=1.0,
                     discharge=1.0, eta_c=ETA_C, eta_d=ETA_D, retention=0.999)
        rh = solve_lp_fast(pl_h, de_g["price"] + de_g["levies"])
        sav = gb_cost - rh["cost"]
        gsh = 100.0 * rh["gas"] * GAS_EFF_LHV / 8760.0
        pct = lambda m: 100.0 * ((fsum(m * rh["e"]) + GAS_EF_HI * rh["gas"]) / 1000.0 - gb_co2) / gb_co2
        print(f"  {t_sup:3d}C/dT{dt_k:<2d}/{src_mode:<4} (COP={cop.mean():.2f}): sav EUR {sav:9,.0f} gas={gsh:4.1f}% "
              f"AvgCI={pct(de_g['mef_avg']):+6.1f}% CurtPB={pct(de_g['mef_primary']):+6.1f}% "
              f"PostCoal={pct(de_g['mef_postcoal']):+6.1f}%")

    # === DIM E: Combined Realism Stack vs Idealized ===
    print("\n[5] Dim E: Combined Realism Stack vs Idealized (Flat, Const COP=2.5, 0%/day loss)")
    combos = [
        ("Ideal (Flat, COP2.5, 0%/d)", "Flat (baseline)", None, 0, "air", 0.0),
        ("Dairy (3115, 75C dT20, 2%/d)", "Dairy 3115 (2-shift)", 75, 20, "air", 2.0),
        ("Brewery (3121, 90C dT10, 2%/d)", "Beverage 3121 (1-shift 7d)", 90, 10, "air", 2.0),
        ("Laundry (M-F 08-16, 60C dT20, 2%)", "Laundry M-F 08-16", 60, 20, "air", 2.0),
        ("HiTemp Steam (Flat, 120C, 3%/d)", "Flat (baseline)", 120, 0, "air", 3.0),
        ("WasteHeat (Dairy, 90C wh25, 1%/d)", "Dairy 3115 (2-shift)", 90, 0, "wh25", 1.0),
    ]
    print(f"  {'Scenario':<34} | {'HB_WEST':>11} {'HB_HOU':>11} {'DE_LU':>11} {'ES(CF)':>11} {'SA1(C100)':>11} {'VIC1(C100)':>11}")
    for lbl, pname, t_sup, dt_k, src_mode, ld in combos:
        D = profiles[pname]
        rho = (1.0 - ld / 100.0) ** (1.0 / 24.0)
        cells = []
        for gkey, g in grids:
            if t_sup is None:
                cop = np.full(8760, 2.5)
            else:
                src = g["temp"] if src_mode == "air" else np.full(8760, 25.0)
                cop = lorenz_cop_glide(src, t_sup, dt_k)
            cap = max(0.8, 1.05 * float(np.max(D / cop)))
            pr = g["price"] + (g.get("levies", 0.0) if gkey == "DE_LU" else 0.0)
            r0 = solve_lp_fast(Plant(demand=D, cop=cop, import_cap=cap, store=0.0), pr)
            r1 = solve_lp_fast(Plant(demand=D, cop=cop, import_cap=cap, store=8.0,
                                     charge=max(1.0, float(D.max())), discharge=max(1.0, float(D.max())),
                                     eta_c=ETA_C, eta_d=ETA_D, retention=rho), pr)
            c0, c1 = fsum(g["mef_primary"] * r0["e"]), fsum(g["mef_primary"] * r1["e"])
            dco2 = 100.0 * (c1 - c0) / max(c0, 1e-6)
            sav_k = (r0["cost"] - r1["cost"]) / 1000.0
            cells.append(f"{dco2:+5.1f}%/{sav_k:3.0f}k")
        print(f"  {lbl:<34} | " + " ".join(f"{c:>11}" for c in cells))

    print("\nDONE PROCESS REALISM AUDIT")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ercot", required=True)
    ap.add_argument("--de", required=True)
    ap.add_argument("--es", required=True)
    ap.add_argument("--au", required=True)
    ap.add_argument("--nrel", required=True)
    args = ap.parse_args()
    run_realism(args)


if __name__ == "__main__":
    main()
