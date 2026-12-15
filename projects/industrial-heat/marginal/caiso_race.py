"""Model CAISO's solar-vs-storage System curtailment race (2023-2025 backtest & 2025+ scenarios).

Two questions left open by caiso_curtail_years.py and caiso_batteries.py:
  1. Why did CAISO System curtailment drop from 0.589 TWh (2023) to 0.271 TWh (2024)
     and then more than double to 0.622 TWh (2025) while battery daily charging grew
     by ~10-16 GWh/day each year?
  2. Holding 2025 weather and hourly shapes fixed, what ratio of new daily battery
     charging energy (GWh/day) to new utility-scale solar capacity (GW) keeps CAISO
     System curtailment flat vs growing vs shrinking, and does room for industrial
     heat-pump storage at scale (10, 100, 1,000 MW) widen or close?

Physical accounting reconciled across CAISO Production (5-min), EIA-930 CISO (hourly),
and California EPA CAMPD (hourly):
  * Both CAISO Production "Load" and EIA-930 "Demand" include battery charging; EIA-930
    "Demand Forecast" reflects customer load without battery charging. Midday (8-15 PST)
    Demand minus Forecast grew +1.12 -> +2.58 -> +3.99 GW over 2023-2025 (4.6% -> 10.0%
    -> 15.1% of load), matching -EIA "Other Fuel Sources" (+1.03 -> +2.60 -> +4.00 GW).
  * CAISO Production "Thermal" = Generation - Renewables - Nuclear - Large Hydro. At
    midday it falls below actual California fossil output (even slightly negative on
    59 hours in 2025) when net-metered/hybrid batteries charge, and exceeds fossil
    output in the evening when batteries discharge.
  * On 2025 days with >=1 GWh of System curtailment, available solar produces a median
    8.46 GWh/day per GW of peak (p99) solar (7.69 GWh/day/GW net of Local curtailment),
    while remaining evening+night (16:00-06:00 PST) Gas + Net Imports total a median
    140.6 GWh/day (109.9 GWh/day at the 10th percentile), bounding daily battery cycling.

Model for counterfactual perturbations from a baseline year y0:
  * Scale hourly available solar by f_sys * (d_sol_gw / p99_sol_gw), where f_sys is the
    share of new solar reaching system balance (not absorbed by local congestion).
  * Apply optional flat daytime load growth (d_load_gw) or export shift (d_exp_gw).
  * Before System curtailment rises on an hour with baseline Sys < 100 MW, extra push
    must first exhaust remaining thermal headroom max(0, Thermal - t_floor) and optional
    export headroom max(0, x_cap - (-Imports)). On hours already in bulk System
    curtailment (>= 100 MW), non-battery headroom is exhausted.
  * Unused existing battery daily headroom (up to monthly p95 daily charge and max hourly
    rate) can absorb incremental surplus on non-saturated days; new batteries then absorb
    up to d_ebat_gwh GWh/day at power cap d_ebat_gwh / bat_dur GW (with optional evening
    residual-load discharge ceiling). Proportional and peak-shaving dispatch give
    identical annual curtailed TWh and nearly identical absorbable hours.

Run from the repository root with inputs in observed_inputs.csv:
    python3 projects/industrial-heat/marginal/caiso_race.py --obs /tmp/obs --cache /tmp/cambium
"""
import argparse
import csv
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cambium_test import plants  # noqa: E402
from caiso_curtail import PST, curtailment, pst_hour, rows  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402
from fetch_cambium import load  # noqa: E402
from observed_dispatch import prices as hub_prices  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from storage import dispatch, replace  # noqa: E402


FILES = {
    2023: (
        "productionandcurtailmentsdata_2023.xlsx",
        "productionandcurtailmentsdata_2023.xlsx",
        ("EIA930_BALANCE_2023_Jan_Jun.csv", "EIA930_BALANCE_2023_Jul_Dec.csv"),
    ),
    2024: (
        "production-and-curtailments-data-2024.xlsx",
        "production-and-curtailments-data-2024.xlsx",
        ("EIA930_BALANCE_2024_Jan_Jun.csv", "EIA930_BALANCE_2024_Jul_Dec.csv"),
    ),
    2025: (
        "production-and-curtailments-data-2025.xlsx",
        "production-and-curtailments-data-june-december-2025.xlsx",
        ("EIA930_BALANCE_2025_Jan_Jun.csv", "EIA930_BALANCE_2025_Jul_Dec.csv"),
    ),
}


def load_year(obs_dir, yr):
    prod_name, curt_name, eia_names = FILES[yr]
    start = datetime(yr, 1, 1, tzinfo=PST)
    days = (datetime(yr + 1, 1, 1, tzinfo=PST) - start).days
    H = 24 * days

    keys = ["Load", "Solar", "Wind", "Renewables", "Nuclear", "Large Hydro", "Imports", "Thermal"]
    acc = {k: np.zeros(H) for k in keys}
    cnt = np.zeros(H)
    for r in rows(obs_dir / prod_name, "Production"):
        d = date(1899, 12, 30) + timedelta(days=int(float(r["Date"])))
        _, t = pst_hour(d, int(float(r["Hour"])), int(float(r["Interval"])))
        i = int((t - start).total_seconds() // 3600)
        if 0 <= i < H:
            cnt[i] += 1
            for k in keys:
                acc[k][i] += float(r.get(k) or 0)
    d = {k: np.where(cnt > 0, acc[k] / np.maximum(cnt, 1), np.nan) for k in keys}

    sol_sys, wnd_sys = np.zeros(H), np.zeros(H)
    sol_loc, wnd_loc = np.zeros(H), np.zeros(H)
    for dt, he, k, w, s, reason in curtailment(obs_dir / curt_name):
        _, t = pst_hour(dt, he, k)
        i = int((t - start).total_seconds() // 3600)
        if 0 <= i < H:
            if reason == "System":
                sol_sys[i] += s / 12.0
                wnd_sys[i] += w / 12.0
            elif reason == "Local":
                sol_loc[i] += s / 12.0
                wnd_loc[i] += w / 12.0
    d["SolSys"], d["WndSys"] = sol_sys, wnd_sys
    d["SolLoc"], d["WndLoc"] = sol_loc, wnd_loc
    d["Sys"] = sol_sys + wnd_sys
    d["Loc"] = sol_loc + wnd_loc
    d["SolAvail"] = d["Solar"] + sol_sys + sol_loc

    dem_fcst = np.full(H, np.nan)
    bat_oth = np.full(H, np.nan)
    eia_dem = np.full(H, np.nan)
    for fn in eia_names:
        with open(obs_dir / fn, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Balancing Authority"] != "CISO":
                    continue
                end = datetime.strptime(
                    r["UTC Time at End of Hour"], "%m/%d/%Y %I:%M:%S %p"
                ).replace(tzinfo=timezone.utc)
                # Raw EIA-930 CISO timestamps lag CAISO Production by +1h through 2025-12-01, then snap to lag=0 on 2025-12-03
                shift_h = 2 if end <= datetime(2025, 12, 2, 8, 0, tzinfo=timezone.utc) else 1
                i = int((end - timedelta(hours=shift_h) - start).total_seconds() // 3600)
                if 0 <= i < H:
                    for arr, col in (
                        (dem_fcst, "Demand Forecast (MW)"),
                        (eia_dem, "Demand (MW)"),
                        (bat_oth, "Net Generation (MW) from Other Fuel Sources"),
                    ):
                        v = (r.get(col) or "").replace(",", "").strip()
                        if v:
                            arr[i] = float(v)
    d["DemFcst"] = dem_fcst
    d["EiaDem"] = eia_dem
    d["BatNetOth"] = -bat_oth  # positive = net charging
    d["BatChgOth"] = np.clip(-bat_oth, 0, None)
    d["month"] = np.array([(start + timedelta(hours=i)).month for i in range(H)])
    d["hod"] = np.arange(H) % 24
    d["days"] = days
    return d


def simulate(
    base,
    d_sol_gw,
    d_ebat_gwh,
    d_load_gw=0.0,
    d_exp_gw=0.0,
    t_floor=1000.0,
    f_sys=0.85,
    x_cap=2500.0,
    bat_dur=4.0,
    dispatch_mode="prop",
    evening_cap=False,
    use_exist_bat=True,
):
    """Simulate hourly CAISO System curtailment (MW) under perturbed solar, storage, load & exports."""
    sol = np.nan_to_num(base["SolAvail"])
    sysc = base["Sys"].copy()
    thrm = np.nan_to_num(base["Thermal"])
    imp = np.nan_to_num(base["Imports"])
    bat = np.nan_to_num(base["BatChgOth"])
    bat_net = np.nan_to_num(base["BatNetOth"])
    month = base["month"]
    days = base["days"]
    p99 = np.nanpercentile(sol, 99) / 1000.0  # GW

    d_sol_mw = f_sys * (d_sol_gw / p99) * sol
    day_mask = (sol > 500.0) | (sysc > 0.0)
    push = np.where(day_mask, d_sol_mw - d_load_gw * 1000.0 - d_exp_gw * 1000.0, 0.0)

    h_thrm = np.where(sysc >= 100.0, 0.0, np.maximum(0.0, thrm - t_floor))
    h_exp = (
        np.where(sysc >= 100.0, 0.0, np.maximum(0.0, x_cap - (-imp)))
        if x_cap is not None
        else np.zeros_like(h_thrm)
    )
    raw = np.where(push >= 0.0, sysc + np.maximum(0.0, push - (h_thrm + h_exp)), np.maximum(0.0, sysc + push))

    d_bat = bat.reshape(days, 24)
    d_raw = raw.reshape(days, 24)
    d_sysc = sysc.reshape(days, 24)
    d_m = month[::24]
    sim = d_raw.copy()
    m_ecap = {m: np.percentile(d_bat[d_m == m].sum(1), 95) for m in range(1, 13)}
    m_pcap = {m: d_bat[d_m == m].max() for m in range(1, 13)}

    nsol = list(range(0, 7)) + list(range(16, 24))
    d_thrm = thrm.reshape(days, 24)
    d_imp = imp.reshape(days, 24)
    d_bnet = bat_net.reshape(days, 24)
    # Remaining evening+night Gas+Imports above 15 GWh/d floor, divided by 0.85 round-trip efficiency
    rem_eve_chg = (
        np.maximum(
            0.0,
            (d_thrm[:, nsol] - np.maximum(0.0, -d_bnet[:, nsol]) + np.maximum(0.0, d_imp[:, nsol])).sum(1)
            - 15000.0,
        )
        / 0.85
    )

    for day in range(days):
        if use_exist_bat:
            inc = np.maximum(0.0, sim[day] - d_sysc[day])
            if inc.sum() > 0.0:
                rem_e = max(0.0, m_ecap[d_m[day]] - d_bat[day].sum())
                rem_p = np.maximum(0.0, m_pcap[d_m[day]] - d_bat[day])
                avail_ex = np.minimum(inc, rem_p)
                tot_ex = avail_ex.sum()
                if tot_ex > 0.0 and rem_e > 0.0:
                    sim[day] -= avail_ex if tot_ex <= rem_e else avail_ex * (rem_e / tot_ex)

        if d_ebat_gwh > 0.0 and sim[day].sum() > 0.0:
            e_cap = d_ebat_gwh * 1000.0
            if evening_cap:
                e_cap = min(e_cap, rem_eve_chg[day])
            p_cap = (d_ebat_gwh * 1000.0) / bat_dur
            avail = np.minimum(sim[day], p_cap)
            tot = avail.sum()
            if tot <= e_cap:
                sim[day] -= avail
            elif dispatch_mode == "prop":
                sim[day] -= avail * (e_cap / tot)
            elif dispatch_mode == "peak":
                lo_t, hi_t = 0.0, sim[day].max()
                for _ in range(40):
                    mid = 0.5 * (lo_t + hi_t)
                    if np.minimum(np.maximum(0.0, sim[day] - mid), p_cap).sum() > e_cap:
                        lo_t = mid
                    else:
                        hi_t = mid
                sim[day] -= np.minimum(np.maximum(0.0, sim[day] - hi_t), p_cap)
            else:
                raise ValueError(f"unknown dispatch_mode: {dispatch_mode}")
    return sim.ravel()


def absorbable_hours(mw, scales=(10.0, 100.0, 1000.0)):
    return [float(np.minimum(mw, s).sum() / s) for s in scales]


def breakeven_storage(base, d_sol_gw, target_twh, **kw):
    if simulate(base, d_sol_gw, 0.0, **kw).sum() / 1e6 <= target_twh:
        return 0.0
    lo, hi = 0.0, 300.0
    for _ in range(36):
        mid = 0.5 * (lo + hi)
        if simulate(base, d_sol_gw, mid, **kw).sum() / 1e6 > target_twh:
            lo = mid
        else:
            hi = mid
    return hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--obs", required=True, help="directory with CAISO workbooks, EIA-930, CA CEMS & caiso_hubs_2025.csv")
    ap.add_argument("--cache", help="Cambium cache directory (for P5 Plant E CO2 scoring)")
    args = ap.parse_args()
    obs = Path(args.obs)

    data = {yr: load_year(obs, yr) for yr in (2023, 2024, 2025)}

    print("=== 1. CAISO 2023-2025 Empirical Energy Balance & Battery Accounting ===")
    for yr in (2023, 2024, 2025):
        d = data[yr]
        days = d["days"]
        spr = np.isin(d["month"], [3, 4, 5]) & (d["hod"] >= 8) & (d["hod"] <= 15)
        mid = (d["hod"] >= 8) & (d["hod"] <= 15) & np.isfinite(d["DemFcst"]) & np.isfinite(d["BatNetOth"])
        p99 = np.nanpercentile(d["SolAvail"], 99) / 1e3
        d_sys = d["Sys"].reshape(days, 24).sum(1)
        d_sola = np.nan_to_num(d["SolAvail"]).reshape(days, 24).sum(1)
        d_loc = d["Loc"].reshape(days, 24).sum(1)
        d_bat = np.nan_to_num(d["BatChgOth"]).reshape(days, 24).sum(1)
        big = d_sys >= 1000.0
        nsol = list(range(0, 7)) + list(range(16, 24))
        rem_eve = (
            d["Thermal"].reshape(days, 24)[:, nsol]
            - np.maximum(0.0, -np.nan_to_num(d["BatNetOth"]).reshape(days, 24)[:, nsol])
            + np.maximum(0.0, d["Imports"].reshape(days, 24)[:, nsol])
        ).sum(1) / 1e3
        a10, a100, a1000 = absorbable_hours(d["Sys"])
        print(
            f"  {yr}: SolAvail={np.nansum(d['SolAvail'])/1e6:.2f} TWh (p99={p99:.2f} GW) | "
            f"Sys={d['Sys'].sum()/1e6:.3f} TWh (abs 10/100/1000={a10:.0f}/{a100:.0f}/{a1000:.0f} h) | "
            f"Loc={d['Loc'].sum()/1e6:.3f} TWh"
        )
        print(
            f"        Annual midday (8-15 PST): EiaDem-Fcst={np.nanmean(d['EiaDem'][mid]-d['DemFcst'][mid]):+.0f} MW "
            f"({100*np.nanmean(d['EiaDem'][mid]-d['DemFcst'][mid])/np.nanmean(d['EiaDem'][mid]):.1f}%), "
            f"-Oth={np.nanmean(d['BatNetOth'][mid]):+.0f} MW"
        )
        print(
            f"        Spring midday (Mar-May 8-15 PST): SolAvail={np.nanmean(d['SolAvail'][spr]):.0f} "
            f"(Loc={np.nanmean(d['SolLoc'][spr]):.0f}, Sys={np.nanmean(d['SolSys'][spr]):.0f}) | "
            f"DemFcst={np.nanmean(d['DemFcst'][spr]):.0f} | BatOth={np.nanmean(d['BatNetOth'][spr]):+.0f} | "
            f"Thrm={np.nanmean(d['Thermal'][spr]):.0f} | Exp={np.nanmean(-d['Imports'][spr]):+.0f} | "
            f"Hyd+Nuc={np.nanmean(d['Large Hydro'][spr]+d['Nuclear'][spr]):.0f} MW"
        )
        print(
            f"        On Sys>=1GWh days ({big.sum()} d): BatOth med={np.median(d_bat[big])/1e3:.1f} GWh/d | "
            f"SolAvail/p99={np.median(d_sola[big]/(p99*1e3)):.2f} GWh/d/GW (net Loc: "
            f"{np.median((d_sola[big]-d_loc[big])/(p99*1e3)):.2f}) | "
            f"Eve+Night rem Gas+Imp med={np.median(rem_eve[big]):.1f} (p10={np.percentile(rem_eve[big],10):.1f}) GWh/d"
        )

    print("\n=== 2. Historical Sensitivity Decomposition (2023->2024 and 2024->2025) ===")
    obs24 = data[2024]["Sys"].sum() / 1e6
    obs25 = data[2025]["Sys"].sum() / 1e6
    for lbl, yr, kw in [
        ("2023->2024 uniform base (d_load=0, f_sys=0.85, x_cap=2.5GW: no halving)",
         2023, dict(d_sol_gw=3.75, d_ebat_gwh=16.4, d_load_gw=0.0, t_floor=1000.0, f_sys=0.85, x_cap=2500.0)),
        ("2023->2024 ex-post shift sensitivity (+1.28GW, f_sys=0.75, x_cap=3.5GW)",
         2023, dict(d_sol_gw=3.75, d_ebat_gwh=16.4, d_load_gw=1.28, t_floor=1500.0, f_sys=0.75, x_cap=3500.0)),
        ("2024->2025 fixed exports & load (d_exp=0, d_load=0)",
         2024, dict(d_sol_gw=2.44, d_ebat_gwh=10.4, d_exp_gw=0.0, t_floor=1000.0, f_sys=0.85, x_cap=2500.0)),
        ("2024->2025 export drop (-0.70GW), fixed load (d_load=0)",
         2024, dict(d_sol_gw=2.44, d_ebat_gwh=10.4, d_exp_gw=-0.70, t_floor=1000.0, f_sys=0.85, x_cap=2500.0)),
        ("2024->2025 export drop (-0.70GW) + spring customer load growth (+0.57GW)",
         2024, dict(d_sol_gw=2.44, d_ebat_gwh=10.4, d_exp_gw=-0.70, d_load_gw=0.57, t_floor=1000.0, f_sys=0.85, x_cap=2500.0)),
    ]:
        sim = simulate(data[yr], **kw)
        print(f"  {lbl:84s} -> {sim.sum()/1e6:.3f} TWh")
    print(f"  Observed targets: 2024 = {obs24:.3f} TWh, 2025 = {obs25:.3f} TWh (swings reflect weather/load-covariance & congestion shifts)")

    print("\n=== 3. 2025+ Break-Even Daily Storage (GWh/day) to Hold System Curtailment Flat (0.622 TWh) ===")
    for name, kw in [
        ("Base (f_sys=0.85, x_cap=2.5 GW, d_load=0, d_exp=0)", dict(f_sys=0.85, x_cap=2500.0)),
        ("No local bottleneck (f_sys=1.00, x_cap=2.5 GW)", dict(f_sys=1.00, x_cap=2500.0)),
        ("Fixed exports (f_sys=0.85, x_cap=None)", dict(f_sys=0.85, x_cap=None)),
        ("Shrinking exports -1 GW (f_sys=0.85, x_cap=2.5 GW)", dict(f_sys=0.85, x_cap=2500.0, d_exp_gw=-1.0)),
        ("Midday load +2 GW (f_sys=0.85, x_cap=2.5 GW)", dict(f_sys=0.85, x_cap=2500.0, d_load_gw=2.0)),
        ("Midday load +4 GW (f_sys=0.85, x_cap=2.5 GW)", dict(f_sys=0.85, x_cap=2500.0, d_load_gw=4.0)),
        ("8-hour LDES (f_sys=0.85, x_cap=2.5 GW, dur=8h)", dict(f_sys=0.85, x_cap=2500.0, bat_dur=8.0)),
    ]:
        pts = []
        for ds in (5.0, 10.0, 20.0):
            eb = breakeven_storage(data[2025], ds, obs25, **kw)
            pts.append(f"+{ds:2.0f}GW: {eb:5.1f} GWh/d ({eb/ds:.2f} GWh/GW)")
        print(f"  {name:52s} | " + " | ".join(pts))

    print("\n=== 4. 2025+ Frontier Grid (Base: f_sys=0.85, x_cap=2.5 GW): TWh (abs 100 / 1000 MW hrs) ===")
    ebats = (0, 20, 40, 60, 80, 100)
    print("  dSolar\\dEbat | " + " | ".join(f"{e:3d} GWh/d ({e/4:4.1f}GW)" for e in ebats))
    for ds in (0, 5, 10, 15, 20, 25):
        cells = []
        for eb in ebats:
            s = simulate(data[2025], ds, eb)
            _, a100, a1000 = absorbable_hours(s)
            cells.append(f"{s.sum()/1e6:5.2f} ({a100:4.0f}/{a1000:4.0f})")
        print(f"    +{ds:2d} GW     | " + " | ".join(cells))

    print("\n=== 5. Dispatch Mode (prop vs peak) & Evening Discharge Ceiling Check ===")
    for ds, eb in ((10, 40), (15, 50), (20, 60), (20, 140), (25, 160)):
        sp = simulate(data[2025], ds, eb, dispatch_mode="prop", evening_cap=False)
        sk = simulate(data[2025], ds, eb, dispatch_mode="peak", evening_cap=False)
        se = simulate(data[2025], ds, eb, dispatch_mode="prop", evening_cap=True)
        assert abs(sp.sum() - sk.sum()) < 1e-3, "prop vs peak TWh mismatch"
        _, p100, p1000 = absorbable_hours(sp)
        _, k100, k1000 = absorbable_hours(sk)
        print(
            f"  +{ds:2d}GW sol, +{eb:3d}GWh/d bat | prop {sp.sum()/1e6:5.2f} TWh ({p100:4.0f}/{p1000:4.0f} h) | "
            f"peak {sk.sum()/1e6:5.2f} TWh ({k100:4.0f}/{k1000:4.0f} h) | eve-cap {se.sum()/1e6:5.2f} TWh"
        )

    if not args.cache:
        return

    print("\n=== 6. P5 Plant E CO2 Change Across Race Scenarios (2025 CA CEMS, fixed 2025 prices) ===")
    tot_ca, n_ca, _ = read_campd([obs / "emissions-hourly-2025-ca.csv"], {})
    series_ca = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot_ca.items()}
    cems_ca = hourly(marginal_table(series_ca, 0, 0))
    lvls_ca = hourly(level_table(tot_ca))
    p_camb = np.array(load(args.cache, "CAISO", 2025, "energy_cost_enduse"))
    p_sp15 = hub_prices(obs / "caiso_hubs_2025.csv", "TH_SP15_GEN-APND", 2025, 0)
    p_np15 = hub_prices(obs / "caiso_hubs_2025.csv", "TH_NP15_GEN-APND", 2025, 0)

    month, hod = data[2025]["month"], data[2025]["hod"]
    warm = (month >= 5) & (month <= 9)

    def binned(x):
        out = np.zeros(8760)
        for kv in (False, True):
            for h in range(24):
                m = (warm == kv) & (hod == h)
                out[m] = x[m].mean()
        return out

    scenarios = [
        ("2025 observed baseline (hourly)", data[2025]["Sys"]),
        ("Static 2025 + 10 GWh/d bat (+0 GW sol)", simulate(data[2025], 0, 10)),
        ("Static 2025 + 30 GWh/d bat (+0 GW sol)", simulate(data[2025], 0, 30)),
        ("Storage-heavy 1:2 (+10 GW sol, +80 GWh/d)", simulate(data[2025], 10, 80)),
        ("Balanced 1:1 (+10 GW sol, +40 GWh/d)", simulate(data[2025], 10, 40)),
        ("PSP-like (+15 GW sol, +50 GWh/d)", simulate(data[2025], 15, 50)),
        ("PSP-like + 2 GW midday load (+15 GW, +50 GWh/d)", simulate(data[2025], 15, 50, d_load_gw=2.0)),
        ("PSP 2030 (+20 GW sol, +60 GWh/d)", simulate(data[2025], 20, 60)),
        ("PSP 2030 + 4 GW midday load (+20 GW, +60 GWh/d)", simulate(data[2025], 20, 60, d_load_gw=4.0)),
    ]

    plant_e = plants(2025, 5.0)["E"]
    base_p = replace(plant_e, store=0.0)
    rates_camb, rates_da = {}, {}
    for name, sim in scenarios:
        for sc in (10.0, 100.0, 1000.0):
            w = np.minimum(1.0, sim / sc)
            for tag, mef in (("chg", cems_ca), ("lvl", lvls_ca)):
                rates_camb[f"{name}|{int(sc)}|{tag}"] = mef * (1.0 - binned(w))
                rates_da[f"{name}|{int(sc)}|{tag}"] = mef * (1.0 - w)

    res = {
        "Cambium": (dispatch(base_p, p_camb, rates_camb), dispatch(plant_e, p_camb, rates_camb)),
        "NP15": (dispatch(base_p, p_np15, rates_da), dispatch(plant_e, p_np15, rates_da)),
        "SP15": (dispatch(base_p, p_sp15, rates_da), dispatch(plant_e, p_sp15, rates_da)),
    }
    print(f"  ({n_ca} CA units; ranges span CEMS changes & levels; hourly min(1, MW/scale) weighting)")
    print(f"  {'Scenario':48s} | {'TWh':5s} | {'abs 100/1000':12s} | {'100 MW (Camb / NP15 / SP15)':30s} | {'1000 MW (Camb / NP15 / SP15)':30s}")
    for name, sim in scenarios:
        _, a100, a1000 = absorbable_hours(sim)
        cols = {}
        for sc in (100, 1000):
            parts = []
            for mkt in ("Cambium", "NP15", "SP15"):
                r0, r1 = res[mkt]
                vals = []
                for tag in ("chg", "lvl"):
                    k = f"{name}|{sc}|{tag}"
                    ref = sum(r0["ranges"][k]) / 2.0
                    lo, hi = r1["ranges"][k]
                    vals.extend([(lo - ref) / ref * 100.0, (hi - ref) / ref * 100.0])
                parts.append(f"{min(vals):+5.1f}..{max(vals):+5.1f}%")
            cols[sc] = " / ".join(parts)
        print(f"  {name:48s} | {sim.sum()/1e6:5.2f} | {a100:5.0f}/{a1000:5.0f}h | {cols[100]:30s} | {cols[1000]:30s}")


if __name__ == "__main__":
    main()
