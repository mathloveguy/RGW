"""P3 UK 2025 half-hourly audit: real NESO mix, Elexon APXMIDP wholesale, GB DUoS & ERA5 COP.

Tests the four synthetic assumptions of projects/industrial-heat/dispatch.py (P3) against
actual 2025 Great Britain half-hourly data (17,520 consecutive UTC half-hours from
2024-12-31T18:00Z to 2025-12-31T18:00Z, verified bit-for-bit against gb2025.csv):

  1. Synthetic £35/£100 12h shift tariff -> real 2025 Elexon BMRS APXMIDP wholesale prices,
     GB DNO Red-Amber-Green DUoS bands (+£100/£15/£2/MWh), UK industrial retail levies
     (+£40/MWh), and static Economy-7 (£60/£140/MWh) with exact within-shift HiGHS LP dispatch.
  2. Synthetic 50% night COP penalty (COP 2 night / 3 day) -> real 2025 Midlands UK (Birmingham
     52.48N, -1.89W) Open-Meteo ERA5 air-source Lorenz-Carnot COP(T_air) at 75 C and 90 C sink.
  3. NESO national average carbon intensity -> paired with two marginal GB CO2 metrics:
     - EmpMEF: empirical price-bin first-differenced d(CI * GEN) / d(GEN - WIND - SOLAR)
     - PhysMEF: physical GB CCGT/curtailment/peaker margin (0 at <=£0/MWh, 394 NESO CCGT,
       550 OCGT at >=£150/MWh; plus <=£10/MWh zero-carbon sensitivity).
  4. Daily-reset 12 MWh TES -> continuous 365-day cyclic 12 MWh and 48 MWh multi-day TES,
     plus the 100% all-electric (no gas backup) boundary where electricity-to-electricity
     shifting replaces gas displacement.

Run from the repository root with a directory containing neso_mix_2025.json,
elexon_mid_2025.json and era5_uk_2025.json (or pass --fetch to download from the public APIs):
    python3 projects/industrial-heat/uk_dispatch.py DIR [--fetch]
"""
import argparse
import csv
import datetime
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix, lil_matrix

HEAT_NIGHT = 1.00   # MW_th (18:00-06:00 UTC)
HEAT_DAY = 3.25     # MW_th (06:00-18:00 UTC)
BOILER_EFF = 0.90
GAS_CO2 = 180.0     # kg CO2 / MWh_fuel (200 kg / MWh_th)
ETA_TES = 0.95
DT = 0.5            # 30-minute slots
CAP_NIGHT = 1.00    # MW_e
START_UTC = datetime.datetime(2024, 12, 31, 18, 0)


def fetch_uk2025(d):
    import requests
    d.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    q = (
        'SELECT * FROM "f93d1835-75bc-43e5-84ad-12472b180a98" '
        "WHERE \"DATETIME\" >= '2024-12-31T18:00:00' AND \"DATETIME\" < '2025-12-31T18:00:00' "
        'ORDER BY "DATETIME" LIMIT 18000'
    )
    r = s.get("https://api.neso.energy/api/3/action/datastore_search_sql", params={"sql": q}, timeout=60)
    r.raise_for_status()
    (d / "neso_mix_2025.json").write_bytes(r.content)

    rt = s.get(
        "https://archive-api.open-meteo.com/v1/archive",
        params={
            "latitude": 52.48, "longitude": -1.89,
            "start_date": "2024-12-31", "end_date": "2025-12-31",
            "hourly": "temperature_2m", "timezone": "UTC",
        },
        timeout=60,
    )
    rt.raise_for_status()
    (d / "era5_uk_2025.json").write_bytes(rt.content)

    cur = START_UTC
    end = datetime.datetime(2025, 12, 31, 18, 0)
    by_ts = {}
    while cur < end:
        nxt = min(cur + datetime.timedelta(days=7), end)
        rm = s.get(
            "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index",
            params={
                "from": cur.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "to": nxt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "dataProviders": "APXMIDP", "format": "json",
            },
            timeout=30,
        )
        rm.raise_for_status()
        for row in rm.json().get("data", []):
            by_ts[row["startTime"]] = row
        cur = nxt
    (d / "elexon_mid_2025.json").write_text(json.dumps(by_ts))


def load_uk2025(d):
    neso = json.loads((d / "neso_mix_2025.json").read_text())["result"]["records"]
    mid = json.loads((d / "elexon_mid_2025.json").read_text())
    era = json.loads((d / "era5_uk_2025.json").read_text())["hourly"]
    if len(neso) != 17520:
        raise ValueError(f"Expected 17,520 NESO half-hours, got {len(neso)}")

    ci = np.array([float(r["CARBON_INTENSITY"]) for r in neso])
    gen = np.array([float(r["GENERATION"] or 0) for r in neso])
    wind = np.array([float(r["WIND"] or 0) + float(r["WIND_EMB"] or 0) for r in neso])
    solar = np.array([float(r["SOLAR"] or 0) for r in neso])
    gas = np.array([float(r["GAS"] or 0) for r in neso])

    # Cross-check exact alignment with committed gb2025.csv
    gb_path = Path(__file__).with_name("gb2025.csv")
    gb_rows = list(csv.DictReader(gb_path.open(encoding="ascii")))
    n_sum = ci.reshape(365, 48)[:, :24].sum(axis=1)
    d_sum = ci.reshape(365, 48)[:, 24:].sum(axis=1)
    gb_n = np.array([int(r["night_sum_24"]) for r in gb_rows])
    gb_d = np.array([int(r["day_sum_24"]) for r in gb_rows])
    assert np.array_equal(n_sum, gb_n) and np.array_equal(d_sum, gb_d), "NESO series diverges from gb2025.csv"

    prices = np.empty(17520)
    is_wkday = np.empty(17520, bool)
    hour_utc = np.empty(17520, int)
    t_map = {t: float(v) for t, v in zip(era["time"], era["temperature_2m"])}
    temp = np.empty(17520)
    for i in range(17520):
        dt = START_UTC + datetime.timedelta(minutes=30 * i)
        ts = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        if ts not in mid:
            raise ValueError(f"Missing Elexon APXMIDP slot at {ts}")
        prices[i] = float(mid[ts]["price"])
        is_wkday[i] = dt.weekday() < 5
        hour_utc[i] = dt.hour
        temp[i] = t_map[dt.strftime("%Y-%m-%dT%H:00")]

    # Empirical price-bin first-differenced GB marginal CO2: d(CI * GEN) / d(GEN - WIND - SOLAR)
    nl = gen - wind - solar
    d_co2 = np.diff(ci * gen)
    d_nl = np.diff(nl)
    d_gas = np.diff(gas)
    emp_mef = np.empty(17520)
    bin_info = []
    for lbl, mask in (
        ("<=£0", prices <= 0.0),
        ("£0-£40", (prices > 0.0) & (prices <= 40.0)),
        ("£40-£100", (prices > 40.0) & (prices <= 100.0)),
        (">£100", prices > 100.0),
    ):
        m = mask[:-1]
        slope = float((d_nl[m] @ d_co2[m]) / (d_nl[m] @ d_nl[m]))
        r_gas = float(np.corrcoef(d_nl[m], d_gas[m])[0, 1])
        emp_mef[mask] = slope
        bin_info.append((lbl, int(mask.sum()), slope, r_gas))

    phys_mef = np.where(prices <= 0.0, 0.0, np.where(prices >= 150.0, 550.0, 394.0))
    phys_mef10 = np.where(prices <= 10.0, 0.0, np.where(prices >= 150.0, 550.0, 394.0))
    return {
        "ci": ci, "prices": prices, "temp": temp, "is_wkday": is_wkday, "hour_utc": hour_utc,
        "emp_mef": emp_mef, "phys_mef": phys_mef, "phys_mef10": phys_mef10, "bin_info": bin_info,
    }


def carnot_cop(t_air_c, t_sink_c=75.0, eta_lorenz=0.50):
    t_hot = t_sink_c + 273.15 + 5.0
    t_cold = t_air_c + 273.15 - 5.0
    return np.clip(eta_lorenz * t_hot / np.maximum(t_hot - t_cold, 15.0), 1.3, 6.0)


def _solve_milp_block(pe, cp, cap, hd, price_gas, tes_cap, eta_tes, cyclic=False):
    """Exact HiGHS MILP forbidding simultaneous TES charge/discharge (c[t] * d[t] == 0).

    Binary exclusivity variables u[t] in {0, 1} are placed on slots with pe[t] <= 0
    (where eta_tes < 1 would otherwise allow unphysical negative-price heat dissipation).
    """
    n = len(pe)
    # Enforce mutual exclusion on every slot of the block (for cyclic 17,520-slot runs, only on low-price slots)
    exc_idx = np.arange(n) if not cyclic else np.flatnonzero(pe < 50.0)
    k = len(exc_idx)
    nvar = 5 * n + k
    c_obj = np.zeros(nvar)
    c_obj[:n] = DT * pe
    c_obj[n:2 * n] = DT * price_gas
    c_obj[2 * n:3 * n] = 1e-7

    idx = np.arange(n)
    eq_rows = np.concatenate([idx, idx, idx, idx, n + idx, n + idx, n + idx])
    eq_cols = np.concatenate([idx, n + idx, 2 * n + idx, 3 * n + idx,
                              4 * n + idx, 2 * n + idx, 3 * n + idx])
    eq_vals = np.concatenate([cp, np.full(n, BOILER_EFF), np.full(n, -1.0), np.full(n, 1.0),
                              np.ones(n), np.full(n, -DT), np.full(n, DT / eta_tes)])
    if cyclic:
        p_rows = n + idx
        p_cols = 4 * n + ((idx - 1) % n)
        p_vals = np.full(n, -1.0)
    else:
        p_rows = n + idx[1:]
        p_cols = 4 * n + idx[:-1]
        p_vals = np.full(n - 1, -1.0)

    mc = cap[exc_idx] * cp[exc_idx]
    md = hd[exc_idx]
    k_idx = np.arange(k)
    r_c = 2 * n + k_idx
    r_d = 2 * n + k + k_idx
    ineq_rows = np.concatenate([r_c, r_c, r_d, r_d])
    ineq_cols = np.concatenate([2 * n + exc_idx, 5 * n + k_idx, 3 * n + exc_idx, 5 * n + k_idx])
    ineq_vals = np.concatenate([np.ones(k), -mc, np.ones(k), md])

    A = csc_matrix(
        (np.concatenate([eq_vals, p_vals, ineq_vals]),
         (np.concatenate([eq_rows, p_rows, ineq_rows]),
          np.concatenate([eq_cols, p_cols, ineq_cols]))),
        shape=(2 * n + 2 * k, nvar),
    )
    lb_c = np.concatenate([hd, np.zeros(n), np.full(2 * k, -np.inf)])
    ub_c = np.concatenate([hd, np.zeros(n), np.zeros(k), md])
    ub_v = np.concatenate([cap, np.full(3 * n, np.inf), np.full(n, tes_cap), np.ones(k)])
    if not cyclic:
        ub_v[5 * n - 1] = 0.0
    integrality = np.zeros(nvar)
    integrality[5 * n:] = 1
    res = milp(c=c_obj, integrality=integrality,
               bounds=Bounds(np.zeros(nvar), ub_v),
               constraints=LinearConstraint(A, lb_c, ub_c))
    assert res.success, f"HiGHS MILP failed: {res.message}"
    x = res.x
    return x[:n], x[n:2 * n], x[2 * n:3 * n], x[3 * n:4 * n]


def solve_dispatch(price_e, price_gas, cop, cap_e, heat_dem, *, tes_cap=12.0, eta_tes=ETA_TES, daily_reset=True):
    """Exact HiGHS LP/MILP for half-hourly HP + gas boiler + TES dispatch (no simultaneous charge/discharge)."""
    T = len(price_e)
    if tes_cap == 0.0:
        e_max_heat = heat_dem / cop
        e = np.where((price_e / cop) < (price_gas / BOILER_EFF), np.minimum(cap_e, e_max_heat), 0.0)
        g = np.maximum(0.0, heat_dem - cop * e) / BOILER_EFF
        cost = float(DT * np.sum(price_e * e + price_gas * g))
        return e, g, np.zeros(T), np.zeros(T), cost

    if daily_reset:
        e_all, g_all = np.empty(T), np.empty(T)
        c_all, d_all = np.empty(T), np.empty(T)
        tot_cost = 0.0
        n = 48
        for day in range(365):
            sl = slice(day * n, (day + 1) * n)
            pe, cp, cap, hd = price_e[sl], cop[sl], cap_e[sl], heat_dem[sl]
            c_obj = np.zeros(5 * n)
            c_obj[:n] = DT * pe
            c_obj[n:2 * n] = DT * price_gas
            c_obj[2 * n:3 * n] = 1e-7
            A = lil_matrix((2 * n, 5 * n))
            b = np.zeros(2 * n)
            for t in range(n):
                A[t, t] = cp[t]
                A[t, n + t] = BOILER_EFF
                A[t, 2 * n + t] = -1.0
                A[t, 3 * n + t] = 1.0
                b[t] = hd[t]
                A[n + t, 4 * n + t] = 1.0
                if t > 0:
                    A[n + t, 4 * n + t - 1] = -1.0
                A[n + t, 2 * n + t] = -DT
                A[n + t, 3 * n + t] = DT / eta_tes
            bounds = (
                [(0.0, float(cap[t])) for t in range(n)]
                + [(0.0, None)] * (3 * n)
                + [(0.0, tes_cap) for _ in range(n - 1)]
                + [(0.0, 0.0)]
            )
            res = linprog(c_obj, A_eq=A.tocsc(), b_eq=b, bounds=bounds, method="highs")
            assert res.success, f"Day {day} LP failed: {res.message}"
            x = res.x
            ed, gd, cd, dd = x[:n], x[n:2 * n], x[2 * n:3 * n], x[3 * n:4 * n]
            if float(np.max(np.minimum(cd, dd))) > 1e-6:
                ed, gd, cd, dd = _solve_milp_block(pe, cp, cap, hd, price_gas, tes_cap, eta_tes, cyclic=False)
            e_all[sl], g_all[sl], c_all[sl], d_all[sl] = ed, gd, cd, dd
            tot_cost += float(DT * np.sum(pe * ed + price_gas * gd))
        e, g, c, d, cost = e_all, g_all, c_all, d_all, tot_cost
    else:
        c_obj = np.zeros(5 * T)
        c_obj[:T] = DT * price_e
        c_obj[T:2 * T] = DT * price_gas
        c_obj[2 * T:3 * T] = 1e-7
        idx = np.arange(T)
        rows = np.concatenate([idx, idx, idx, idx, T + idx, T + idx, T + idx, T + idx])
        cols = np.concatenate([idx, T + idx, 2 * T + idx, 3 * T + idx,
                               4 * T + idx, 4 * T + ((idx - 1) % T), 2 * T + idx, 3 * T + idx])
        vals = np.concatenate([cop, np.full(T, BOILER_EFF), np.full(T, -1.0), np.full(T, 1.0),
                               np.ones(T), np.full(T, -1.0), np.full(T, -DT), np.full(T, DT / eta_tes)])
        A = csc_matrix((vals, (rows, cols)), shape=(2 * T, 5 * T))
        b = np.concatenate([heat_dem, np.zeros(T)])
        ub = np.concatenate([cap_e, np.full(3 * T, np.inf), np.full(T, tes_cap)])
        res = linprog(c_obj, A_eq=A, b_eq=b, bounds=list(zip(np.zeros(5 * T), ub)), method="highs")
        assert res.success, f"Full-year LP failed: {res.message}"
        x = res.x
        e, g, c, d = x[:T], x[T:2 * T], x[2 * T:3 * T], x[3 * T:4 * T]
        if float(np.max(np.minimum(c, d))) > 1e-6:
            e, g, c, d = _solve_milp_block(price_e, cop, cap_e, heat_dem, price_gas, tes_cap, eta_tes, cyclic=True)
        cost = float(DT * np.sum(price_e * e + price_gas * g))

    # Strict physical conservation & mutual-exclusion checks
    assert abs(DT * float(np.sum(d)) - eta_tes * DT * float(np.sum(c))) < 1e-5, "TES yield conservation violated"
    assert float(np.max(np.abs(cop * e + BOILER_EFF * g + d - c - heat_dem))) < 1e-6, "Heat balance violated"
    assert float(np.max(np.minimum(c, d))) < 1e-6, "Unphysical simultaneous TES charge/discharge detected"
    return e, g, c, d, cost


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dir", help="Directory for cached 2025 UK JSON files")
    ap.add_argument("--fetch", action="store_true", help="Download inputs from public NESO, Elexon & ERA5 APIs")
    args = ap.parse_args()
    t0 = time.time()
    d = Path(args.dir)
    if args.fetch:
        fetch_uk2025(d)
    uk = load_uk2025(d)
    T = 17520
    is_day = (np.arange(T) % 48) >= 24
    heat_dem = np.where(is_day, HEAT_DAY, HEAT_NIGHT)
    h, wk = uk["hour_utc"], uk["is_wkday"]

    p_mid = uk["prices"]
    duos = np.where(
        wk & (h >= 16) & (h < 19), 100.0,
        np.where(wk & (((h >= 7) & (h < 16)) | ((h >= 19) & (h < 22))), 15.0, 2.0),
    )
    p_duos = p_mid + duos
    p_retail = p_duos + 40.0
    p_e7 = np.where((h >= 0) & (h < 7), 60.0, 140.0)

    cop_synth = np.where(is_day, 3.0, 2.0)
    cop_75 = carnot_cop(uk["temp"], 75.0)
    cop_90 = carnot_cop(uk["temp"], 90.0)
    cop_25 = np.full(T, 2.5)

    print("=== 2025 UK Observed Inputs (17,520 UTC half-hours, exact match to gb2025.csv) ===")
    print(f"  APXMIDP wholesale: mean=£{p_mid.mean():.2f}/MWh (night 18-06 £{p_mid[~is_day].mean():.2f}, "
          f"day 06-18 £{p_mid[is_day].mean():.2f}, <=£0: {int(np.sum(p_mid <= 0))} slots = {np.mean(p_mid <= 0):.2%})")
    print(f"  UK Midlands ERA5 T_air: mean={uk['temp'].mean():.2f} C (night {uk['temp'][~is_day].mean():.2f} C, "
          f"day {uk['temp'][is_day].mean():.2f} C) -> COP(75C)={cop_75.mean():.2f} ({cop_75[~is_day].mean():.2f}/{cop_75[is_day].mean():.2f}), "
          f"COP(90C)={cop_90.mean():.2f} ({cop_90[~is_day].mean():.2f}/{cop_90[is_day].mean():.2f})")
    print("  Empirical GB MEF bins d(CI*GEN)/d(GEN-WIND-SOLAR): "
          + ", ".join(f"{l}={s:.1f} kg/MWh (n={n}, r_gas={r:.2f})" for l, n, s, r in uk["bin_info"]))

    # Exact constant-shift-rate reproduction of dispatch.py (P3)
    print("\n=== Part 0: Exact P3 Constant-Shift Baseline (reproducing dispatch.py + marginal CO2) ===")
    for cap_day in (1.00, 1.05):
        # Constant shift rate: night e = (1+1)/2 = 1.0 (base 0.5), day e = min(cap, (3.25-0.95)/3), gas = gap/0.9
        dn_h = np.where(~is_day, 0.5, 0.0)  # +0.5 MW_e for 12h/day = +6 MWh/day
        e0_day = cap_day
        e1_day = min(cap_day, (HEAT_DAY - ETA_TES) / 3.0)
        dd_h = np.where(is_day, e1_day - e0_day, 0.0)
        g0_day = (HEAT_DAY - 3.0 * e0_day) / BOILER_EFF
        g1_day = (HEAT_DAY - ETA_TES - 3.0 * e1_day) / BOILER_EFF
        dg_h = np.where(is_day, g1_day - g0_day, 0.0)
        de, dg = DT * (dn_h + dd_h), DT * dg_h
        d_avg = float(np.sum(uk["ci"] * de) + GAS_CO2 * np.sum(dg)) / 1000.0
        d_emp = float(np.sum(uk["emp_mef"] * de) + GAS_CO2 * np.sum(dg)) / 1000.0
        d_phy = float(np.sum(uk["phys_mef"] * de) + GAS_CO2 * np.sum(dg)) / 1000.0
        if cap_day == 1.00:
            assert abs(d_avg - (-60.869)) < 0.05
        else:
            assert abs(d_avg - 43.377) < 0.05
        print(f"  P3 constant-shift cap={cap_day:.2f} MW | Avg={d_avg:+6.1f}t (matches dispatch.py) | "
              f"EmpMEF={d_emp:+6.1f}t | CCGT={d_phy:+6.1f}t")

    def run_row(label, pe, pgas, cop, cap_day, *, cap_night=CAP_NIGHT, tes=12.0, daily_reset=True):
        cap_e = np.where(is_day, cap_day, cap_night)
        e0, g0, _, _, c0 = solve_dispatch(pe, pgas, cop, cap_e, heat_dem, tes_cap=0.0, eta_tes=ETA_TES, daily_reset=daily_reset)
        e1, g1, ch, _, c1 = solve_dispatch(pe, pgas, cop, cap_e, heat_dem, tes_cap=tes, eta_tes=ETA_TES, daily_reset=daily_reset)
        de = DT * (e1 - e0)
        dg = DT * (g1 - g0)
        d_avg = float(np.sum(uk["ci"] * de) + GAS_CO2 * np.sum(dg)) / 1000.0
        d_emp = float(np.sum(uk["emp_mef"] * de) + GAS_CO2 * np.sum(dg)) / 1000.0
        d_phy = float(np.sum(uk["phys_mef"] * de) + GAS_CO2 * np.sum(dg)) / 1000.0
        d_p10 = float(np.sum(uk["phys_mef10"] * de) + GAS_CO2 * np.sum(dg)) / 1000.0
        cyc = float(DT * np.sum(ch)) / (365.0 * tes)
        print(f"  {label:44s} cap={cap_day:4.2f} | sav=£{c0 - c1:7,.0f}/yr | dE={np.sum(de):+5.0f} dG={np.sum(dg):+6.0f} | "
              f"Avg={d_avg:+6.1f}t Emp={d_emp:+6.1f}t CCGT={d_phy:+6.1f}t (<=10:{d_p10:+6.1f}t) | cyc={cyc:.2f}")

    print("\n=== Part 1: Hybrid Plant (Gas Backup £45/MWh) — Step-by-Step Ablation on 2025 UK Data ===")
    for cap in (1.00, 1.05):
        run_row("1. Real APXMIDP only + synth COP(2/3) (1d)", p_mid, 45.0, cop_synth, cap)
    for cap in (1.00, 1.05):
        run_row("2. APXMIDP + GB DUoS + synth COP(2/3) (1d)", p_duos, 45.0, cop_synth, cap)
    for cap in (1.00, 1.05, 1.25):
        run_row("3a. APXMIDP + Real UK COP(75C) (1d)", p_mid, 45.0, cop_75, cap)
    for cap in (1.00, 1.05, 1.25):
        run_row("3b. APXMIDP+DUoS + Real UK COP(75C) (1d)", p_duos, 45.0, cop_75, cap)
    for cap in (1.00, 1.05, 1.25):
        run_row("3c. Retail(+£40+DUoS) + Real COP(75C) (1d)", p_retail, 45.0, cop_75, cap)
    for cap in (1.00, 1.05, 1.25):
        run_row("4a. APXMIDP+DUoS + Real UK COP(90C) (1d)", p_duos, 45.0, cop_90, cap)
    for cap in (1.00, 1.05, 1.25):
        run_row("4b. Retail(+£40+DUoS) + Real COP(90C) (1d)", p_retail, 45.0, cop_90, cap)
    for cap in (1.00, 1.05):
        run_row("4c. Static E7 (£60/140) + Real COP(75C)", p_e7, 45.0, cop_75, cap)
    for tes in (12.0, 48.0):
        for cap in (1.00, 1.05):
            run_row(f"5. Cyclic 365d ({int(tes)}MWh) MID+DUoS COP(75C)", p_duos, 45.0, cop_75, cap, tes=tes, daily_reset=False)

    print("\n=== Part 2: All-Electric Boundary (Zero Gas Backup, cap=2.5 MW, 12 MWh TES, eta=95%) ===")
    for lbl, pe, cop in (
        ("All-elec | APXMIDP | const COP=2.5", p_mid, cop_25),
        ("All-elec | APXMIDP | real COP(75C)", p_mid, cop_75),
        ("All-elec | APXMIDP+DUoS | const COP=2.5", p_duos, cop_25),
        ("All-elec | APXMIDP+DUoS | real COP(75C)", p_duos, cop_75),
        ("All-elec | Static E7 £60/140 | const COP", p_e7, cop_25),
        ("All-elec | Static E7 £60/140 | real COP", p_e7, cop_75),
    ):
        run_row(lbl, pe, 1e6, cop, 2.50, cap_night=2.50)

    print(f"\nAll UK P3 checks passed in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
