"""Economics, ambient-temperature COP, and endogenous CAISO wholesale prices for industrial heat storage.

Addresses two open deployment questions for P5 (projects/GLOBAL.md, industrial-heat/marginal):
  1. Capital cost, payback, and implied CO2 abatement cost ($/tCO2) of sizing an industrial
     heat pump and thermal storage tank (0.4/0.53 -> 0.8 -> 1.2 -> 1.6 MW_e; 6 vs 12 MWh_th)
     on California retail tariffs (SCE TOU-8-RTP standard, midday-exempt 9-14 and 8-16,
     revenue-neutral top-200 net-load scarcity adder, energy-only; PG&E B-20 standard,
     Option S, and top-200 scarcity adder), comparing constant COP=2.5 against real 2025
     hourly ambient air-source COP(T_air) for 90 C process heat (ERA5 Los Angeles & Fresno).
  2. Endogenously changing wholesale prices under future CAISO solar/storage build-outs:
     (a) NREL Cambium 2023 Mid-case endogenous CAISO 2025 -> 2030 -> 2035 prices & emissions;
     (b) Empirical 2025 CAISO NP15/SP15 monotone supply curve + competitive water-filling
         battery arbitrage equilibrium (stopping at P_chg >= 0.85 * P_dis) coupled to
         caiso_race.py's five solar/storage build-out scenarios.

Published engineering CAPEX benchmarks used for sensitivity bounds:
  - Industrial heat pump (90 C delivery): $350/kW_th (low, Arpagaus et al. 2018 / NREL ReHeat),
    $550/kW_th (mid, Zuberi et al. 2023 LBNL ~1 MW_th scale), $1,120/kW_th (high, Arpagaus/NREL).
  - Hot-water TES tank (90 C sensible): $50/kWh_th mid (range $15-$100/kWh_th, DEA/IRENA/NREL).
  - Electric service upgrade sensitivity: $0/kW_e (spare site capacity) vs $150/kW_e.
  - Annualization: 7% WACC over 15 yr (CRF = 0.109795); sensitivity 10% WACC / 15 yr (CRF = 0.131474).

Every LP dispatch and min-max emission range is certified by weak duality (storage.py / fpl_tariff.py),
and every retail tariff schedule is independently re-billed directly from its tariff rules.

Run from the repository root:
    python3 projects/industrial-heat/marginal/caiso_economics.py --obs /tmp/obs --cache /tmp/cambium
"""
import argparse
import json
import sys
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caiso_curtail as cc  # noqa: E402
import caiso_race as cr  # noqa: E402
import cambium_test as ct  # noqa: E402
import fetch_cambium as fc  # noqa: E402
import fpl_tariff as ft  # noqa: E402
import pge_tariff as pg  # noqa: E402
import sce_rtp as sr  # noqa: E402
from cems_mef import read_campd  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from storage import dispatch, replace  # noqa: E402

CRF_7_15 = 0.07 * (1.07 ** 15) / (1.07 ** 15 - 1.0)     # 0.109795
CRF_10_15 = 0.10 * (1.10 ** 15) / (1.10 ** 15 - 1.0)    # 0.131474
HP_CAPS = (("low", 350.0), ("mid", 550.0), ("high", 1120.0))  # $/kW_th
TES_MID = 50.0                                                # $/kWh_th


def load_era5_cop(path):
    """Hourly 2025 PST air-source COP = 0.5 * Carnot(95 C sink, T_air - 5 K) for 90 C heat."""
    d = json.loads(Path(path).read_text())
    i0 = d["time"].index("2025-01-01T08:00")
    tc = np.array(d["t"][i0:i0 + 8760], float)
    if len(tc) != 8760 or np.isnan(tc).any():
        raise ValueError(f"incomplete ERA5 series in {path}")
    return tc, 0.5 * (95.0 + 273.15) / ((95.0 + 273.15) - (tc - 5.0 + 273.15))


def capex_hp_th(cap_e_mw, cop_ref):
    """Rated thermal capacity (kW_th) of a heat pump with electric rating cap_e_mw at reference COP."""
    return cap_e_mw * 1000.0 * cop_ref


def econ_metrics(delta_save, delta_kw_th, delta_kwh_th, delta_kw_e, delta_t_co2,
                 hp_usd_kw, tes_usd_kwh=TES_MID, svc_usd_kw=0.0, crf=CRF_7_15):
    capex = delta_kw_th * hp_usd_kw + delta_kwh_th * tes_usd_kwh + max(0.0, delta_kw_e) * svc_usd_kw
    ann_cap = capex * crf
    net_ann = ann_cap - delta_save
    payback = capex / delta_save if delta_save > 1e-6 else float("inf")
    abat = net_ann / (-delta_t_co2) if delta_t_co2 < -1e-6 else float("inf")
    return capex, ann_cap, net_ann, payback, abat


def fmt_range_pct(lo, hi, ref_val):
    return f"{(lo - ref_val) / ref_val * 100:+5.2f}..{(hi - ref_val) / ref_val * 100:+5.2f}%"


def mid_t(rng):
    return 0.5 * (rng[0] + rng[1]) / 1000.0


def run_sce_section(obs, cems, rates, nl25, cop_la, base):
    print("=== 1. SCE TOU-8-RTP & Top-200 Dynamic Scarcity: Sizing, CAPEX, Payback & Air-Source COP ===")
    cal = sr.calendar(sr.tmax(str(obs / "la_tmax.csv")))
    per = np.array([c["per"] for c in cal])
    month = np.array([c["month"] for c in cal])

    # Build top-200 CAISO net-load mask (revenue-neutral adder calibrated per COP model)
    _, base_price = sr.install(cal, 1.0, False)
    top200 = np.argsort(-np.nan_to_num(nl25, nan=-np.inf))[:200]
    flag200 = np.zeros(8760, bool)
    flag200[top200] = True

    summary_rows = {}
    for cop_lbl, cop_val, cop_ref in (("Const COP=2.5", 2.5, 2.5), ("Air-Src LA COP(T)", cop_la, float(np.mean(cop_la)))):
        c_min = float(np.min(cop_val))
        cap0 = 1.0 / c_min
        print(f"\n--- {cop_lbl} (no-store min cap={cap0:.3f} MW_e, ref COP={cop_ref:.3f}) ---")
        # Calibrate revenue-neutral top-200 adder so no-storage bill equals standard TOU-8-RTP bill
        sr.install(cal, 1.0, False)
        p_off0 = replace(base, cop=cop_val, import_cap=cap0, store=0.0, charge=0.0, discharge=0.0)
        off_std_ref = ft.run(p_off0, per, month, {}, True, True)
        off_en_ref = ft.run(p_off0, per, month, {}, True, False)
        dem_ref = off_std_ref["cost"] - off_en_ref["cost"]
        adder_200 = (dem_ref / float(off_std_ref["e"][flag200].sum())) * flag200
        modes = [
            ("std", "tariff", None),
            ("ex 9-14", "tariff", (9, 14)),
            ("ex 8-16", "tariff", (8, 16)),
            ("top200_nl", "scarcity", None),
            ("energy_only", "energy", None),
        ]
        for mlbl, mkind, win in modes:
            if mkind == "tariff":
                exempt = win is not None
                for c in cal:
                    c["midday"] = exempt and win[0] <= c["he"] - 1 < win[1]
                bill_fn, _ = sr.install(cal, 1.0, exempt)
                demand_flag = True
            elif mkind == "energy":
                bill_fn, _ = sr.install(cal, 1.0, False)
                demand_flag = False
            else:
                # Revenue-neutral top-200 scarcity adder scaled to keep no-store bill identical to std tariff
                p_sc = base_price + adder_200
                ft.build = lambda pl, per_, month_, energy, demand, p2=p_sc: (
                    lambda m: (m, m.cost_vector(p2), 0))(ft.Model(pl, len(per_)))
                ft.bill = lambda e, per_, month_, energy=True, demand=True, p2=p_sc: ft.fsum(e * p2)
                bill_fn = ft.bill
                demand_flag = False

            p_off = replace(base, cop=cop_val, import_cap=cap0, store=0.0, charge=0.0, discharge=0.0)
            off = ft.run(p_off, per, month, {"sys1": rates["sys1"]}, True, demand_flag)
            if mkind != "scarcity":
                assert abs(bill_fn(off["e"], per, month, True, demand_flag) - off["cost"]) < 1e-6 * off["cost"]
            c0 = off["cost"]
            e0 = off["e"].sum()
            r0 = {k: float((off["e"] * rates[k]).sum() / 1000.0) for k in rates}
            r0["sys1"] = mid_t(off["ranges"]["sys1"])
            print(f"  {mlbl:11s} NO-STORE ({cap0:.2f} MW) | bill=${c0:9,.0f} | E={e0:5.0f} MWh | "
                  f"CEMS={r0['cems']:6.1f} t | Sys={r0['sys1']:6.1f} t")

            configs = ((0.8, 12.0), (1.2, 12.0), (1.6, 12.0))
            if mlbl == "ex 9-14":
                configs = ((0.8, 6.0), (1.6, 6.0), (0.8, 12.0), (1.2, 12.0), (1.6, 12.0))
            for cap, sto in configs:
                chg = max(0.1, float(cap * np.max(cop_val) - 1.0))
                pl = replace(base, cop=cop_val, import_cap=cap, store=sto, charge=chg, discharge=1.0)
                on = ft.run(pl, per, month, {"sys1": rates["sys1"]}, True, demand_flag)
                if mkind != "scarcity":
                    assert abs(bill_fn(on["e"], per, month, True, demand_flag) - on["cost"]) < 1e-6 * on["cost"]
                save = c0 - on["cost"]
                de_pct = (on["e"].sum() / e0 - 1.0) * 100.0
                dt_cems = float((on["e"] * rates["cems"]).sum() / 1000.0) - r0["cems"]
                dt_sys1 = mid_t(on["ranges"]["sys1"]) - r0["sys1"]
                dt_sys100 = float((on["e"] * rates["sys100"]).sum() / 1000.0) - r0["sys100"]
                dt_sys1000 = float((on["e"] * rates["sys1000"]).sum() / 1000.0) - r0["sys1000"]
                summary_rows[(cop_lbl, mlbl, cap, sto)] = dict(
                    cost=on["cost"], save=save, peak=float(on["e"].max()), de_pct=de_pct,
                    dt_cems=dt_cems, dt_sys1=dt_sys1, dt_sys100=dt_sys100, dt_sys1000=dt_sys1000,
                    cap0=cap0, cop_ref=cop_ref, r_sys1=on["ranges"]["sys1"], r0_sys1=off["ranges"]["sys1"],
                )
                print(f"  {mlbl:11s} cap={cap:.1f} st={sto:4.1f} | bill=${on['cost']:9,.0f} (save ${save:8,.0f}/yr) | "
                      f"pk={on['e'].max():.2f} | dE={de_pct:+5.2f}% | CEMS={dt_cems/r0['cems']*100:+5.2f}% ({dt_cems:+6.1f}t) | "
                      f"Sys1={fmt_range_pct(*on['ranges']['sys1'], sum(off['ranges']['sys1'])/2)} ({dt_sys1:+6.1f}t) | "
                      f"Sys100={dt_sys100/r0['sys100']*100:+5.2f}% | Sys1k={dt_sys1000/r0['sys1000']*100:+5.2f}%")

    # Print explicit CAPEX, payback, and implied $/tCO2 comparisons!
    print("\n=== 1b. CAPEX, Simple Payback & Implied Abatement Cost ($/tCO2, 7% WACC / 15 yr CRF=0.1098) ===")
    print("  A) Total storage + HP oversizing vs No-Storage baseline (12 MWh TES @ $50/kWh = $600k + incremental HP CAPEX):")
    for cop_lbl in ("Const COP=2.5", "Air-Src LA COP(T)"):
        for mlbl, cap in (("std", 0.8), ("ex 9-14", 0.8), ("ex 9-14", 1.6), ("top200_nl", 0.8), ("top200_nl", 1.6), ("energy_only", 0.8)):
            r = summary_rows[(cop_lbl, mlbl, cap, 12.0)]
            dkw_e = max(0.0, cap - r["cap0"]) * 1000.0
            dkw_th = dkw_e * r["cop_ref"]
            parts = []
            for hlbl, hcost in HP_CAPS:
                capex, ann, net, pb, ab1 = econ_metrics(r["save"], dkw_th, 12000.0, dkw_e, r["dt_sys1"], hcost)
                ab_str = f"${ab1:+6.0f}/t" if np.isfinite(ab1) else "  raises"
                parts.append(f"{hlbl}: CAPEX=${capex/1e6:.2f}M pb={pb:4.1f}y ab1={ab_str}")
            print(f"    {cop_lbl:17s} | {mlbl:11s} {cap:.1f}MW | save=${r['save']:7,.0f}/yr dSys1={r['dt_sys1']:+6.1f}t | " + " | ".join(parts))

    print("\n  B) MARGINAL upgrade 0.8 -> 1.6 MW_e (12 MWh fixed; +2.0 MW_th const / +1.81 MW_th air-src):")
    for cop_lbl in ("Const COP=2.5", "Air-Src LA COP(T)"):
        for mlbl in ("ex 9-14", "ex 8-16", "top200_nl", "energy_only"):
            r08 = summary_rows[(cop_lbl, mlbl, 0.8, 12.0)]
            r16 = summary_rows[(cop_lbl, mlbl, 1.6, 12.0)]
            dsave = r16["save"] - r08["save"]
            dt1 = r16["dt_sys1"] - r08["dt_sys1"]
            dt100 = r16["dt_sys100"] - r08["dt_sys100"]
            dkw_th = 800.0 * r08["cop_ref"]
            parts = []
            for hlbl, hcost in HP_CAPS:
                capex, ann, net, pb, ab1 = econ_metrics(dsave, dkw_th, 0.0, 800.0, dt1, hcost, svc_usd_kw=0.0)
                _, _, _, _, ab1_svc = econ_metrics(dsave, dkw_th, 0.0, 800.0, dt1, hcost, svc_usd_kw=150.0)
                _, _, _, _, ab100 = econ_metrics(dsave, dkw_th, 0.0, 800.0, dt100, hcost, svc_usd_kw=0.0)
                ab100_s = f"${ab100:+5.0f}" if np.isfinite(ab100) else "  inf"
                parts.append(f"{hlbl}: pb={pb:4.1f}y ab1=${ab1:+5.0f}(+svc:${ab1_svc:+5.0f}) ab100={ab100_s}/t")
            print(f"    {cop_lbl:17s} | {mlbl:11s} | +save=${dsave:7,.0f}/yr dSys1={dt1:+5.1f}t dSys100={dt100:+5.1f}t | " + " | ".join(parts))


def run_pge_section(obs, rates, nl25, cop_fr, base):
    print("\n=== 2. PG&E B-20 (Standard, Option S) vs Top-200 Dynamic Scarcity: Const COP=2.5 vs Air-Source Fresno ===")
    per_p, mo_p, _, _ = pg.periods()
    top200 = np.argsort(-np.nan_to_num(nl25, nan=-np.inf))[:200]
    flag200 = np.zeros(8760, bool)
    flag200[top200] = True
    pge_e_std = np.array([pg.ENERGY["standard"][p] for p in per_p])

    for cop_lbl, cop_val in (("Const COP=2.5", 2.5), ("Air-Src Fresno COP(T)", cop_fr)):
        cap0 = 1.0 / float(np.min(cop_val))
        print(f"\n--- {cop_lbl} (no-store min cap={cap0:.3f} MW_e, mean COP={float(np.mean(cop_val)):.3f}) ---")
        pg.install("standard")
        p_off0 = replace(base, cop=cop_val, import_cap=cap0, store=0.0, charge=0.0, discharge=0.0)
        off_pge_std = ft.run(p_off0, per_p, mo_p, {}, True, True)
        off_pge_en = ft.run(p_off0, per_p, mo_p, {}, True, False)
        pge_dem_ref = off_pge_std["cost"] - off_pge_en["cost"]
        pge_sc_price = pge_e_std + (pge_dem_ref / float(off_pge_std["e"][flag200].sum())) * flag200
        for mlbl, opt in (("B-20 std", "standard"), ("B-20 Opt S", "S"), ("B-20 top200", "scarcity")):
            if opt != "scarcity":
                bill_fn = pg.install(opt)
                dem_flag = True
            else:
                ft.build = lambda pl, per_, month_, energy, demand, p2=pge_sc_price: (
                    lambda m: (m, m.cost_vector(p2), 0))(ft.Model(pl, len(per_)))
                ft.bill = lambda e, per_, month_, energy=True, demand=True, p2=pge_sc_price: ft.fsum(e * p2)
                bill_fn = ft.bill
                dem_flag = False
            p_off = replace(base, cop=cop_val, import_cap=cap0, store=0.0, charge=0.0, discharge=0.0)
            off = ft.run(p_off, per_p, mo_p, {"sys1": rates["sys1"]}, True, dem_flag)
            c0, e0 = off["cost"], off["e"].sum()
            r0 = {k: float((off["e"] * rates[k]).sum() / 1000.0) for k in rates}
            r0["sys1"] = mid_t(off["ranges"]["sys1"])
            for cap in (0.8, 1.6):
                chg = max(0.1, float(cap * np.max(cop_val) - 1.0))
                pl = replace(base, cop=cop_val, import_cap=cap, store=12.0, charge=chg, discharge=1.0)
                on = ft.run(pl, per_p, mo_p, {"sys1": rates["sys1"]}, True, dem_flag)
                if opt != "scarcity":
                    assert abs(bill_fn(on["e"], per_p, mo_p, True, dem_flag) - on["cost"]) < 1e-6 * on["cost"]
                save = c0 - on["cost"]
                de_pct = (on["e"].sum() / e0 - 1.0) * 100.0
                dt_cems = float((on["e"] * rates["cems"]).sum() / 1000.0) - r0["cems"]
                dt_sys1 = mid_t(on["ranges"]["sys1"]) - r0["sys1"]
                dt_sys100 = float((on["e"] * rates["sys100"]).sum() / 1000.0) - r0["sys100"]
                print(f"  {mlbl:11s} cap={cap:.1f} st=12.0 | bill=${on['cost']:9,.0f} (save ${save:8,.0f}/yr) | "
                      f"pk={on['e'].max():.2f} | dE={de_pct:+5.2f}% | CEMS={dt_cems/r0['cems']*100:+5.2f}% ({dt_cems:+6.1f}t) | "
                      f"Sys1={fmt_range_pct(*on['ranges']['sys1'], sum(off['ranges']['sys1'])/2)} ({dt_sys1:+6.1f}t) | "
                      f"Sys100={dt_sys100/r0['sys100']*100:+5.2f}%")


def fit_iso(res, price):
    qs = np.linspace(0, 100, 25)
    edges = np.percentile(res, qs)
    xs, ys = [], []
    for i in range(len(edges) - 1):
        m = (res >= edges[i]) & (res <= edges[i + 1] if i == len(edges) - 2 else res < edges[i + 1])
        if m.sum():
            xs.append(np.median(res[m]))
            ys.append(np.median(price[m]))
    blocks = [[y, 1] for y in ys]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] > blocks[i + 1][0]:
            w = blocks[i][1] + blocks[i + 1][1]
            v = (blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / w
            blocks[i:i + 2] = [[v, w]]
            i = max(0, i - 1)
        else:
            i += 1
    return np.array(xs), np.concatenate([[b[0]] * b[1] for b in blocks])


def sim_endo_competitive(d25, res25, d_sol_gw, d_ebat_gwh, xs, ys, p_base, curt_floor, f_sys=0.85, x_cap=2500.0):
    sim_sys = cr.simulate(d25, d_sol_gw, d_ebat_gwh, f_sys=f_sys, x_cap=x_cap)
    sim_nobat = cr.simulate(d25, d_sol_gw, 0.0, f_sys=f_sys, x_cap=x_cap)
    p99 = np.nanpercentile(d25["SolAvail"], 99) / 1e3
    sol_add = np.nan_to_num(d25["SolAvail"]) * (f_sys * d_sol_gw / p99)
    days = d25["days"]
    res_new = res25.copy().reshape(days, 24)
    sol_a2 = sol_add.reshape(days, 24)
    sys0 = d25["Sys"].reshape(days, 24)
    sys1 = sim_sys.reshape(days, 24)
    sys_nobat = sim_nobat.reshape(days, 24)
    bat_curt = np.maximum(0.0, sim_nobat - sim_sys).reshape(days, 24)
    p_obs2 = p_base.reshape(days, 24)
    p_hat0 = np.interp(res25, xs, ys).reshape(days, 24)
    p_cap = (d_ebat_gwh * 1000.0) / 4.0

    # Subtract net non-curtailed added solar BEFORE new-battery curtailment absorption (avoids double-counting bat_curt)
    res_new -= (sol_a2 - np.maximum(0.0, sys_nobat - sys0))
    if d_ebat_gwh > 0:
        for day in range(days):
            chg_h = bat_curt[day].copy()
            dis_h = np.zeros(24)

            def cur_p(r_vec):
                p = p_obs2[day] + (np.interp(r_vec, xs, ys) - p_hat0[day])
                return np.where(sys1[day] >= 100.0, np.minimum(p, curt_floor), p)

            rem = 0.85 * chg_h.sum()
            while rem > 1.0:
                pv = cur_p(res_new[day])
                avail = np.where((dis_h < p_cap - 1e-6) & (res_new[day] > 1000.0), pv, -1e9)
                h_hi = int(np.argmax(avail))
                if avail[h_hi] <= -1e8:
                    break
                step = min(rem, 250.0, p_cap - dis_h[h_hi], max(0.0, res_new[day, h_hi] - 1000.0))
                if step <= 0:
                    break
                dis_h[h_hi] += step
                res_new[day, h_hi] -= step
                rem -= step

            rem_e = max(0.0, d_ebat_gwh * 1000.0 - chg_h.sum())
            while rem_e > 1.0:
                pv = cur_p(res_new[day])
                c_mask = (chg_h < p_cap - 1e-6) & (sys1[day] < 100.0)
                d_mask = (dis_h < p_cap - 1e-6) & (res_new[day] > 1500.0)
                if not np.any(c_mask) or not np.any(d_mask):
                    break
                h_lo = int(np.argmin(np.where(c_mask, pv, 1e9)))
                h_hi = int(np.argmax(np.where(d_mask, pv, -1e9)))
                if h_lo == h_hi or pv[h_hi] <= 0.0 or pv[h_lo] >= 0.85 * pv[h_hi] - 0.5:
                    break
                step = min(rem_e, 250.0, p_cap - chg_h[h_lo], (p_cap - dis_h[h_hi]) / 0.85)
                if step <= 1.0:
                    break
                chg_h[h_lo] += step
                res_new[day, h_lo] += step
                dis_h[h_hi] += 0.85 * step
                res_new[day, h_hi] -= 0.85 * step
                rem_e -= step

    p_end = p_base + (np.interp(res_new.ravel(), xs, ys) - np.interp(res25, xs, ys))
    p_end = np.where(sim_sys >= 100.0, np.minimum(p_end, curt_floor), p_end)
    return sim_sys, p_end


def run_endogenous_section(obs, cache, d25, cems, base):
    print("\n=== 3a. Endogenous Wholesale Prices: Cambium 2023 Mid-Case CAISO 2025 -> 2030 -> 2035 ===")
    for yr in (2025, 2030, 2035):
        pr = np.array(fc.load(cache, "CAISO", yr, "energy_cost_enduse"))
        sr_ef = np.array(fc.load(cache, "CAISO", yr, "srmer_co2e"))
        lr_ef = np.array(fc.load(cache, "CAISO", yr, "lrmer_co2e"))
        p24 = pr.reshape(365, 24)
        spr = p24[:, 17:21].mean() - p24[:, 9:15].mean()
        off = dispatch(replace(base, store=0.0), pr, {"sr": sr_ef, "lr": lr_ef})
        c0 = off["cost"]
        sr0, lr0 = mid_t(off["ranges"]["sr"]), mid_t(off["ranges"]["lr"])
        print(f"  Cambium {yr} (mean=${pr.mean():.2f}, eve-mid=${spr:.2f}/MWh, $0_hrs={(pr<=0.01).sum()}):")
        for cap, sto in ((0.8, 12.0), (1.6, 12.0)):
            pl = replace(base, import_cap=cap, store=sto, charge=cap * base.cop - base.demand)
            on = dispatch(pl, pr, {"sr": sr_ef, "lr": lr_ef})
            save = c0 - on["cost"]
            dsr = mid_t(on["ranges"]["sr"]) - sr0
            dlr = mid_t(on["ranges"]["lr"]) - lr0
            print(f"    cap={cap:.1f} st={sto:4.1f} | cost=${on['cost']:8,.0f} (save ${save:7,.0f}/yr, {save/c0*100:4.1f}%) | "
                  f"SRMER {fmt_range_pct(*on['ranges']['sr'], sr0*1000)} ({dsr:+6.1f}t) | "
                  f"LRMER {fmt_range_pct(*on['ranges']['lr'], lr0*1000)} ({dlr:+6.1f}t)")

    print("\n=== 3b. Competitive Water-Filling Endogenous CAISO Prices on caiso_race.py Build-Outs ===")
    np15 = cc.hub_prices(str(obs / "caiso_hubs_2025.csv"), "TH_NP15_GEN-APND", 2025, 0)
    sp15 = cc.hub_prices(str(obs / "caiso_hubs_2025.csv"), "TH_SP15_GEN-APND", 2025, 0)
    res25 = np.nan_to_num(d25["Thermal"] + d25["Imports"], nan=np.nanmedian(d25["Thermal"] + d25["Imports"]))
    xs_np, ys_np = fit_iso(res25, np15)
    xs_sp, ys_sp = fit_iso(res25, sp15)
    for lbl, ds, db in (
        ("2025 baseline (0, 0)", 0.0, 0.0),
        ("1:1 (+10 GW, +40 GWh/d)", 10.0, 40.0),
        ("PSP-like (+15 GW, +50 GWh/d)", 15.0, 50.0),
        ("High solar (+20 GW, +60 GWh/d)", 20.0, 60.0),
        ("Battery-heavy (+10 GW, +80 GWh/d)", 10.0, 80.0),
    ):
        sim_sys, p_np = sim_endo_competitive(d25, res25, ds, db, xs_np, ys_np, np15, 0.0)
        _, p_sp = sim_endo_competitive(d25, res25, ds, db, xs_sp, ys_sp, sp15, -10.0)
        ef100 = cems * (1.0 - np.minimum(sim_sys, 100.0) / 100.0)
        ef1k = cems * (1.0 - np.minimum(sim_sys, 1000.0) / 1000.0)
        print(f"  {lbl:34s} (Sys={sim_sys.sum()/1e6:5.2f} TWh):")
        for plbl, pr in (("Fixed-2025 NP15", np15), ("Endog NP15", p_np), ("Endog SP15", p_sp)):
            off = dispatch(replace(base, store=0.0), pr, {"e100": ef100, "e1k": ef1k})
            on = dispatch(base, pr, {"e100": ef100, "e1k": ef1k})
            save = off["cost"] - on["cost"]
            spr = pr.reshape(365, 24)[:, 17:21].mean() - pr.reshape(365, 24)[:, 9:15].mean()
            r100 = sum(off["ranges"]["e100"]) / 2
            r1k = sum(off["ranges"]["e1k"]) / 2
            print(f"    {plbl:16s} | eve-mid=${spr:5.2f}/MWh | save=${save:7,.0f}/yr | "
                  f"100MW={fmt_range_pct(*on['ranges']['e100'], r100)} | 1000MW={fmt_range_pct(*on['ranges']['e1k'], r1k)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--obs", required=True, help="directory with CAISO, CAMPD, LA TMAX & ERA5 files")
    ap.add_argument("--cache", required=True, help="Cambium cache directory (with CAISO 2025, 2030, 2035)")
    args = ap.parse_args()
    obs, cache = Path(args.obs), Path(args.cache)

    # Load CAISO 2025 data (reusing npz cache if present, else loading from Excel workbooks via caiso_race)
    npz_path = obs / "caiso_hourly_2023_2025.npz"
    if npz_path.exists():
        z = np.load(npz_path)
        d25 = {k[5:]: z[k] for k in z.files if k.startswith("2025_")}
        d25["days"] = len(d25["Load"]) // 24
    else:
        d25 = cr.load_year(obs, 2025)
    nl25 = d25["Load"] - d25["Renewables"]

    tot, _, _ = read_campd([str(obs / "emissions-hourly-2025-ca.csv")], {})
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    cems = hourly(marginal_table(series, 0, 0))
    xlsx_25 = str(obs / "production-and-curtailments-data-june-december-2025.xlsx")
    share, _ = sr.shares(xlsx_25)
    sh_sys = share["System"]
    # Exact 5-minute volume-weighted 100 MW and 1,000 MW fleet zero-emission shares (avoids hourly Jensen bias)
    sh_100 = sr.shares(xlsx_25, scale=100.0)[0]["System"]
    sh_1000 = sr.shares(xlsx_25, scale=1000.0)[0]["System"]
    rates = {
        "cems": cems,
        "sys1": cems * (1.0 - sh_sys),
        "sys100": cems * (1.0 - sh_100),
        "sys1000": cems * (1.0 - sh_1000),
    }

    _, cop_la = load_era5_cop(obs / "temp2025_la.json")
    _, cop_fr = load_era5_cop(obs / "temp2025_fresno.json")
    base = ct.plants(2025, 5.0)["E"]

    run_sce_section(obs, cems, rates, nl25, cop_la, base)
    run_pge_section(obs, rates, nl25, cop_fr, base)
    run_endogenous_section(obs, cache, d25, cems, base)


if __name__ == "__main__":
    main()
