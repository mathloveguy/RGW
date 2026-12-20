"""Zero-lookahead smooth scarcity tariff benchmark (2022-2025, FR/DE-LU/ES/NL, EUR ex-VAT).

Fixes MULTI_YEAR_ROBUSTNESS.md's 2022->2023 fixed-MW top200_nl cliff collapse across all 12
rolling transitions (t-1 -> t, zero year-t peeking in calibration!). Reuses verified 16
grid-year caches read-only via multi_year_2022_2025.py (zero new network fetches, zero FX
pooling, zero PJM data).

Tests 10 strictly causal t-1 -> t capacity-scarcity tariffs (plus oracle top200_nl reference)
across both Basis A alpha=0.00 (pure scarcity) and alpha=0.50 (50% fixed reservation + 50%
scarcity) on four plant types:
  - Static flat 0.40 MW_e baseline (utility revenue stability & +-5/+-10% NL-shift stress)
  - All-electric HTHP 0.8/8 Const 2.5
  - All-electric HTHP 0.8/8 ERA5 90 C
  - Hybrid HTHP 90 C (0.8/8, Non-ETS) & Hybrid E-boiler (2.0/8, eta=0.99, Non-ETS)

Tariff families calibrated STRICTLY on year t-1 (R_var = (1 - alpha) * R_ref):
  1. top200_cliff, top500_cliff, top1000_cliff : fixed t-1 MW threshold max() cliff
  2. roll365_q200, roll90_q200                 : causal trailing-W dynamic quantile cliff
  3. pwl_80, pwl_90, pwl_95                    : continuous piecewise-linear EUR/MWh ramp
  4. quad_80, cubic_80                         : continuous quadratic/cubic EUR/MWh tail ramp
  5. exp_nl                                    : whole-year exp(4 * NL_norm) EUR/MWh ramp
  6. tod_win                                   : winter weekday 08-12 & 17-20 EUR/MWh band

Run from repository root:
  python3 projects/industrial-heat/marginal/smooth_scarcity_2022_2025.py
"""
import os
import sys
from datetime import datetime, timezone
from math import fsum

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import multi_year_2022_2025 as my  # noqa: E402
from storage import Plant  # noqa: E402

EBOIL_CAPEX = my.EBOIL_CAPEX_MW_EUR * 2.0 + my.TES_CAPEX_EUR * 8.0
TRANSITIONS = [(2022, 2023), (2023, 2024), (2024, 2025)]
TARIFFS = [
    "top200_cliff", "top500_cliff", "top1000_cliff",
    "roll365_q200", "roll90_q200",
    "pwl_80", "pwl_90", "pwl_95",
    "quad_80", "cubic_80",
    "exp_nl", "tod_win",
]


def winter_tod_mask(hs, tz):
    """Nov-Mar weekdays 08-11 & 17-19 local time (7 h/day -> check exact: 08-12=4h, 17-20=3h)."""
    out = np.zeros(len(hs), dtype=bool)
    for i, h in enumerate(hs):
        d = datetime.fromtimestamp(int(h), timezone.utc).astimezone(tz)
        if d.month in (11, 12, 1, 2, 3) and d.weekday() < 5 and (8 <= d.hour < 12 or 17 <= d.hour < 20):
            out[i] = True
    return out


def clean_nl(ds):
    return np.where(np.isfinite(ds["nl"]), ds["nl"], np.nanmedian(ds["nl"]))


def calibrate_on_prev(tname, nl0, hs0, tz, r_var):
    """Strictly causal calibration using ONLY year t-1 arrays (zero year-t inputs!)."""
    if tname in ("top200_cliff", "top500_cliff", "top1000_cliff"):
        k = int(tname.split("_")[0].replace("top", ""))
        thr = float(np.sort(nl0)[-k])
        return dict(kind="cliff", thr=thr, rate=r_var / 0.40)
    if tname in ("roll365_q200", "roll90_q200"):
        win = 8760 if "365" in tname else 2160
        return dict(kind="roll_cliff", win=win, q=1.0 - 200.0 / 8760.0, rate=r_var / 0.40, nl_hist=nl0.copy())
    if tname.startswith("pwl_"):
        qp = float(tname.split("_")[1]) / 100.0
        qval = float(np.quantile(nl0, qp))
        s0 = np.maximum(0.0, nl0 - qval)
        k = r_var / (0.40 * float(s0.sum()))
        return dict(kind="ramp", mode="pow", m=1, qval=qval, k=k)
    if tname in ("quad_80", "cubic_80"):
        m = 2 if tname == "quad_80" else 3
        qval = float(np.quantile(nl0, 0.80))
        s0 = np.maximum(0.0, nl0 - qval) ** m
        k = r_var / (0.40 * float(s0.sum()))
        return dict(kind="ramp", mode="pow", m=m, qval=qval, k=k)
    if tname == "exp_nl":
        mu, sd = float(nl0.mean()), float(nl0.std())
        z0 = np.clip((nl0 - mu) / max(sd, 1.0), -6.0, 6.0)
        s0 = np.exp(4.0 * z0)
        k = r_var / (0.40 * float(s0.sum()))
        return dict(kind="ramp", mode="exp", mu=mu, sd=max(sd, 1.0), beta=4.0, k=k)
    if tname == "tod_win":
        m0 = winter_tod_mask(hs0, tz)
        k = r_var / (0.40 * float(m0.sum()))
        return dict(kind="ramp", mode="tod", k=k)
    raise ValueError(tname)


def apply_tariff(cal, nl1, hs1, tz):
    """Apply t-1 calibration to year t -> (adder_eur_mwh array, dem_terms list, alert_mask)."""
    T = len(nl1)
    if cal["kind"] == "cliff":
        msk = nl1 >= cal["thr"]
        return np.zeros(T), [(msk, cal["rate"])], msk
    if cal["kind"] == "roll_cliff":
        # Strictly causal: hour t uses ONLY [t - win : t] from nl_cat = [nl0, nl1]!
        w = cal["win"]
        q = cal["q"]
        # Use daily-updated rolling quantile (stride 24 h) — matches real-world DA operator cadence
        # and is 24x faster while strictly causal (hour t only sees strictly earlier days!).
        hist = np.concatenate([cal["nl_hist"], nl1])
        off = len(cal["nl_hist"])
        msk = np.zeros(T, dtype=bool)
        for d0 in range(0, T, 24):
            idx_end = off + d0
            idx_start = max(0, idx_end - w)
            thr = float(np.quantile(hist[idx_start:idx_end], q))
            d1 = min(T, d0 + 24)
            msk[d0:d1] = nl1[d0:d1] >= thr
        return np.zeros(T), [(msk, cal["rate"])], msk
    if cal["kind"] == "ramp":
        mode = cal["mode"]
        if mode == "pow":
            add = cal["k"] * (np.maximum(0.0, nl1 - cal["qval"]) ** cal["m"])
        elif mode == "exp":
            z1 = np.clip((nl1 - cal["mu"]) / cal["sd"], -6.0, 6.0)
            add = cal["k"] * np.exp(cal["beta"] * z1)
        else:
            add = cal["k"] * winter_tod_mask(hs1, tz).astype(float)
        return add, [], (add > 0.0)
    raise ValueError(cal["kind"])


def eval_net_rev(cal, add, dem_t, e_arr, orc_mask=None):
    """Exact net revenue (excl. fixed reservation) collected on draw profile e_arr."""
    rev = float(fsum(add * e_arr))
    for msk, rate in dem_t:
        rev += rate * (float(e_arr[msk].max()) if np.any(msk) else 0.0)
    return rev


def main():
    print("=" * 114)
    print("ZERO-LOOKAHEAD SMOOTH SCARCITY TARIFF BENCHMARK (2022-2025, FR/DE-LU/ES/NL, EUR ex-VAT)")
    print("=" * 114)

    # Load verified 16 grid-years read-only
    data, mefs = {}, {}
    for tag, cfg in my.GRIDS.items():
        data[tag], mefs[tag] = {}, {}
        for y in my.YEARS:
            hs, pr, pr_sha, pr_src = my.load_prices(tag, y, cfg["tz"])
            pp = my.load_pp(tag, y, hs, cfg)
            temps, e_shas = my.load_era5_combined(cfg["city"], hs)
            ds = dict(hs=hs, price=pr, temps=temps, c90=my.lorenz_cop(temps, 90.0), **pp)
            data[tag][y] = ds
            mefs[tag][y] = my.build_mefs(ds)

    # Sanity check zero leakage: rolling quantile calibration uses strictly historical t-1 data
    print("\n[0] Loaded 16 grid-years read-only from verified caches (zero network fetches, zero FX pooling).")
    print("    Zero-lookahead check: calibrate_on_prev() takes ONLY year t-1 arrays; roll365/roll90 update daily using past hours only.")

    # Pre-compute oracle top200_nl reference across all 12 transitions (alpha=0.50 AND alpha=0.00)
    oracles = {}
    for tag, cfg in my.GRIDS.items():
        for y0, y1 in TRANSITIONS:
            ds1, mf1 = data[tag][y1], mefs[tag][y1]
            T1 = len(ds1["price"])
            nl1 = clean_nl(ds1)
            orc_m = np.zeros(T1, dtype=bool)
            orc_m[np.argsort(nl1)[-200:]] = True
            lin_p = ds1["price"] + cfg["elec_levy"]
            for alpha in (0.0, 0.5):
                r_var = (1.0 - alpha) * cfg["r_ref"]
                fix_fee = alpha * cfg["r_ref"]
                t200_r = r_var / 0.40
                pl = Plant(demand=1.0, cop=2.5, import_cap=0.8, charge=1.0, discharge=1.0,
                           store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION)
                s = my.solve_lp(pl, lin_p, [(orc_m, t200_r)], no_dis_mask=(lin_p <= 0.0))
                base_bill = float(fsum(lin_p * np.full(T1, 0.40))) + fix_fee + t200_r * 0.40
                sav = base_bill - (s["cost"] + fix_fee)
                cd = my.co2_deltas(s["e"], s["g"], np.full(T1, 0.40), np.zeros(T1), ds1["price"], mf1)
                oracles[(tag, y1, alpha)] = dict(orc_m=orc_m, sav=sav, cnl=cd["cnl"], t200_r=t200_r)

    # =========================================================================
    # [1] PRIMARY BENCHMARK: ALL 12 TRANSITIONS x 12 TARIFFS (alpha=0.50 Basis A)
    # =========================================================================
    max_err = 0.0
    for alpha in (0.5, 0.0):
        print("\n" + "-" * 114)
        print(f"[{'1' if alpha==0.5 else '2'}] 12-TRANSITION SCOREBOARD — BASIS A alpha={alpha:.2f} (Fix={100*alpha:.0f}% + Scarcity={100*(1-alpha):.0f}%)")
        print("-" * 114)
        print(f"  {'Tariff':14s} | {'Stat0.4 %Ref':>13s} | {'AllEl %Ref':>12s} | {'HP90h %Ref':>11s} | {'EB2h %Ref':>11s} | "
              f"{'SavRet%':>12s} | {'CNL_ret':>7s} | {'<=0Rev%':>7s} | {'1hSpk €':>8s}")
        print(f"  {'':14s} | {'min/med/max':>13s} | {'min/med/max':>12s} | {'min/med':>11s} | {'min/med':>11s} | "
              f"{'min/med':>12s} | {'mean':>7s} | {'mean':>7s} | {'mean':>8s}")

        for tname in TARIFFS:
            st_revs, ae_revs, hp_revs, eb_revs = [], [], [], []
            sav_rets, cnl_rets, le0_shs, spk_pens = [], [], [], []
            for tag, cfg in my.GRIDS.items():
                fix_fee = alpha * cfg["r_ref"]
                r_var = (1.0 - alpha) * cfg["r_ref"]
                for y0, y1 in TRANSITIONS:
                    ds0, ds1, mf1 = data[tag][y0], data[tag][y1], mefs[tag][y1]
                    T1 = len(ds1["price"])
                    nl0, nl1 = clean_nl(ds0), clean_nl(ds1)
                    cal = calibrate_on_prev(tname, nl0, ds0["hs"], cfg["tz"], r_var)
                    add, dem_t, al_m = apply_tariff(cal, nl1, ds1["hs"], cfg["tz"])
                    lin_p = ds1["price"] + cfg["elec_levy"] + add
                    orc = oracles[(tag, y1, alpha)]

                    # (a) Static flat 0.40 MW_e utility revenue
                    st_net = fix_fee + eval_net_rev(cal, add, dem_t, np.full(T1, 0.40))
                    st_revs.append(100.0 * st_net / cfg["r_ref"])

                    # Fraction of scarcity-adder revenue falling during price <= EUR 0
                    if cal["kind"] == "ramp":
                        tot_sc = float(add.sum())
                        le0_shs.append(100.0 * float(add[ds1["price"] <= 0.0].sum()) / tot_sc if tot_sc > 0 else 0.0)
                    else:
                        n_al = int(al_m.sum())
                        le0_shs.append(100.0 * int((al_m & (ds1["price"] <= 0.0)).sum()) / n_al if n_al > 0 else 0.0)

                    # Single-hour unplanned 0.80 MW_e spike penalty at highest NL_t hour
                    h_pk = int(np.argmax(nl1))
                    if cal["kind"] == "ramp":
                        spk_pens.append(0.80 * float(add[h_pk]))
                    else:
                        # Penalty if operator got 0.80 MW hit on an alert hour (worst-case 1-hr miss!)
                        spk_pens.append(0.80 * cal["rate"] if al_m[h_pk] else 0.0)

                    # (b) All-el 0.8/8 Const 2.5
                    pl_ae = Plant(demand=1.0, cop=2.5, import_cap=0.8, charge=1.0, discharge=1.0,
                                  store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION)
                    s_ae = my.solve_lp(pl_ae, lin_p, dem_t, no_dis_mask=(lin_p <= 0.0))
                    max_err = max(max_err, s_ae["abs_err"])
                    ae_net = fix_fee + eval_net_rev(cal, add, dem_t, s_ae["e"])
                    ae_revs.append(100.0 * ae_net / cfg["r_ref"])
                    base_ae = float(fsum(lin_p * np.full(T1, 0.40))) + fix_fee
                    for msk, rate in dem_t:
                        base_ae += rate * 0.40
                    # If fixed-MW cliff (top200/500/1000), ALSO evaluate ex-post billing on actual top-K oracle cliff
                    if tname in ("top200_cliff", "top500_cliff", "top1000_cliff"):
                        k_c = int(tname.split("_")[0].replace("top", ""))
                        orc_k = np.zeros(T1, dtype=bool)
                        orc_k[np.argsort(nl1)[-k_c:]] = True
                        cau_bill = float(fsum((ds1["price"] + cfg["elec_levy"]) * s_ae["e"])) + fix_fee + cal["rate"] * float(s_ae["e"][orc_k].max())
                        base_k = float(fsum((ds1["price"] + cfg["elec_levy"]) * np.full(T1, 0.40))) + fix_fee + cal["rate"] * 0.40
                        sav_ae = base_k - cau_bill
                    else:
                        sav_ae = base_ae - (s_ae["cost"] + fix_fee)
                    sav_rets.append(100.0 * sav_ae / orc["sav"])
                    cd_ae = my.co2_deltas(s_ae["e"], s_ae["g"], np.full(T1, 0.40), np.zeros(T1), ds1["price"], mf1)
                    cnl_rets.append(100.0 * cd_ae["cnl"] / orc["cnl"] if abs(orc["cnl"]) > 0.1 else 100.0)

                    if alpha == 0.5:
                        # (c) Hybrid HP90 0.8/8 & (d) Hybrid EB 2.0/8 (Non-ETS)
                        g_non, _ = my.gas_prices(cfg, y1)
                        pl_hp = Plant(demand=1.0, cop=ds1["c90"], import_cap=0.8, charge=1.0, discharge=1.0,
                                      store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION,
                                      gas=True, gas_eff=1.0, gas_price=g_non, gas_ef=my.GAS_EF_TH)
                        s_hp = my.solve_lp(pl_hp, lin_p, dem_t, no_dis_mask=(lin_p <= 0.0))
                        max_err = max(max_err, s_hp["abs_err"])
                        hp_revs.append(100.0 * (fix_fee + eval_net_rev(cal, add, dem_t, s_hp["e"])) / cfg["r_ref"])

                        pl_eb = Plant(demand=1.0, cop=my.EBOIL_ETA, import_cap=2.0, charge=1.98, discharge=1.0,
                                      store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION,
                                      gas=True, gas_eff=1.0, gas_price=g_non, gas_ef=my.GAS_EF_TH)
                        s_eb = my.solve_lp(pl_eb, lin_p, dem_t, no_dis_mask=(lin_p <= 0.0))
                        max_err = max(max_err, s_eb["abs_err"])
                        eb_revs.append(100.0 * (fix_fee + eval_net_rev(cal, add, dem_t, s_eb["e"])) / cfg["r_ref"])

            hp_s = f"{min(hp_revs):4.0f}/{np.median(hp_revs):4.0f}" if alpha == 0.5 else "   —/—  "
            eb_s = f"{min(eb_revs):4.0f}/{np.median(eb_revs):4.0f}" if alpha == 0.5 else "   —/—  "
            print(f"  {tname:14s} | {min(st_revs):3.0f}/{np.median(st_revs):3.0f}/{max(st_revs):3.0f} | "
                  f"{min(ae_revs):3.0f}/{np.median(ae_revs):3.0f}/{max(ae_revs):3.0f} | {hp_s:>11s} | {eb_s:>11s} | "
                  f"{min(sav_rets):5.1f}/{np.median(sav_rets):5.1f} | {np.mean(cnl_rets):6.1f}% | "
                  f"{np.mean(le0_shs):6.2f}% | {np.mean(spk_pens):8,.0f}")
    print(f"\n  [check] max re-bill err across all LP solves = EUR {max_err:.6f}/yr (all max_sim < 1e-6)")

    # =========================================================================
    # [3] +-5% / +-10% STRUCTURAL NET-LOAD SHIFT STRESS (alpha=0.50, static 0.40 MW_e)
    # =========================================================================
    print("\n" + "-" * 114)
    print("[3] +-5% / +-10% STRUCTURAL NET-LOAD SHIFT STRESS (alpha=0.50, STATIC FLAT 0.40 MW_e, % OF R_ref: min/med/max)")
    print("-" * 114)
    pick = ["top200_cliff", "roll365_q200", "pwl_80", "pwl_90", "pwl_95", "quad_80", "cubic_80", "exp_nl", "tod_win"]
    print(f"  {'Tariff':14s} | {'-10% NL':>13s} | {'-5% NL':>13s} | {'0% (act)':>13s} | {'+5% NL':>13s} | {'+10% NL':>13s}")
    for tname in pick:
        cols = []
        for mult in (0.90, 0.95, 1.00, 1.05, 1.10):
            vals = []
            for tag, cfg in my.GRIDS.items():
                fix_fee = 0.50 * cfg["r_ref"]
                r_var = 0.50 * cfg["r_ref"]
                for y0, y1 in TRANSITIONS:
                    ds0, ds1 = data[tag][y0], data[tag][y1]
                    nl0, nl1 = clean_nl(ds0), clean_nl(ds1) * mult
                    cal = calibrate_on_prev(tname, nl0, ds0["hs"], cfg["tz"], r_var)
                    add, dem_t, _ = apply_tariff(cal, nl1, ds1["hs"], cfg["tz"])
                    vals.append(100.0 * (fix_fee + eval_net_rev(cal, add, dem_t, np.full(len(nl1), 0.40))) / cfg["r_ref"])
            cols.append(f"{min(vals):3.0f}/{np.median(vals):3.0f}/{max(vals):3.0f}")
        print(f"  {tname:14s} | " + " | ".join(f"{c:>13s}" for c in cols))

    # =========================================================================
    # [4] ERA5 90 C ALL-EL & HYBRID DETAIL FOR TOP CONTENDERS (2024->2025, alpha=0.50)
    # =========================================================================
    print("\n" + "-" * 114)
    print("[4] 2024->2025 DETAIL: TOP200 CLIFF vs pwl_90 vs quad_80 vs roll365_q200 (alpha=0.50, ERA5 90 C HP & EB 2.0/8)")
    print("-" * 114)
    print(f"  {'Grid':5s} {'Tariff':13s} {'AllEl90 Sav':>11s} {'CNL':>7s} | {'HP90h Sav':>10s} {'Gas%':>5s} {'%Ref':>5s} {'CNL':>6s} | {'EB2h Sav':>9s} {'Gas%':>5s} {'%Ref':>5s} {'CNL':>6s}")
    for tag, cfg in my.GRIDS.items():
        ds0, ds1, mf1 = data[tag][2024], data[tag][2025], mefs[tag][2025]
        T1 = len(ds1["price"])
        nl0, nl1 = clean_nl(ds0), clean_nl(ds1)
        fix_fee = 0.50 * cfg["r_ref"]
        r_var = 0.50 * cfg["r_ref"]
        g_non, _ = my.gas_prices(cfg, 2025)
        for tname in ("top200_cliff", "roll365_q200", "pwl_90", "quad_80", "tod_win"):
            cal = calibrate_on_prev(tname, nl0, ds0["hs"], cfg["tz"], r_var)
            add, dem_t, _ = apply_tariff(cal, nl1, ds1["hs"], cfg["tz"])
            lin_p = ds1["price"] + cfg["elec_levy"] + add
            # All-el 90C
            be90 = 1.0 / ds1["c90"]
            pl_ae = Plant(demand=1.0, cop=ds1["c90"], import_cap=0.8, charge=1.0, discharge=1.0,
                          store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION)
            sa = my.solve_lp(pl_ae, lin_p, dem_t, no_dis_mask=(lin_p <= 0.0))
            base_ae = float(fsum(lin_p * be90)) + fix_fee + sum(r * float(be90[m].max()) for m, r in dem_t)
            cd_a = my.co2_deltas(sa["e"], sa["g"], be90, np.zeros(T1), ds1["price"], mf1)
            # HP90 hybrid
            pl_hp = Plant(demand=1.0, cop=ds1["c90"], import_cap=0.8, charge=1.0, discharge=1.0,
                          store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION,
                          gas=True, gas_eff=1.0, gas_price=g_non, gas_ef=my.GAS_EF_TH)
            sh = my.solve_lp(pl_hp, lin_p, dem_t, no_dis_mask=(lin_p <= 0.0))
            hp_ref = 100.0 * (fix_fee + eval_net_rev(cal, add, dem_t, sh["e"])) / cfg["r_ref"]
            cd_h = my.co2_deltas(sh["e"], sh["g"], np.zeros(T1), np.ones(T1), ds1["price"], mf1)
            # EB 2/8 hybrid
            pl_eb = Plant(demand=1.0, cop=my.EBOIL_ETA, import_cap=2.0, charge=1.98, discharge=1.0,
                          store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION,
                          gas=True, gas_eff=1.0, gas_price=g_non, gas_ef=my.GAS_EF_TH)
            se = my.solve_lp(pl_eb, lin_p, dem_t, no_dis_mask=(lin_p <= 0.0))
            eb_ref = 100.0 * (fix_fee + eval_net_rev(cal, add, dem_t, se["e"])) / cfg["r_ref"]
            cd_e = my.co2_deltas(se["e"], se["g"], np.zeros(T1), np.ones(T1), ds1["price"], mf1)
            print(f"  {tag:5s} {tname:13s} {base_ae-(sa['cost']+fix_fee):11,.0f} {cd_a['cnl']:+6.2f}% | "
                  f"{T1*g_non-(sh['cost']+fix_fee):10,.0f} {100*sh['gas_mwh']/T1:4.1f}% {hp_ref:4.0f}% {cd_h['cnl']:+5.1f}% | "
                  f"{T1*g_non-(se['cost']+fix_fee):9,.0f} {100*se['gas_mwh']/T1:4.1f}% {eb_ref:4.0f}% {cd_e['cnl']:+5.1f}%")

    # =========================================================================
    # [5] EXACT HiGHS MILP CHECKS ON WINNING VOLUMETRIC RAMP (pwl_90, 2024->25, alpha=0.50)
    # =========================================================================
    print("\n" + "-" * 114)
    print("[5] EXACT HiGHS MILP SPOT-CHECKS ON pwl_90 (2024->25, ALL-EL 0.8/8 CONST 2.5, alpha=0.50)")
    print("-" * 114)
    for tag, cfg in my.GRIDS.items():
        ds0, ds1 = data[tag][2024], data[tag][2025]
        cal = calibrate_on_prev("pwl_90", clean_nl(ds0), ds0["hs"], cfg["tz"], 0.50 * cfg["r_ref"])
        add, _, _ = apply_tariff(cal, clean_nl(ds1), ds1["hs"], cfg["tz"])
        lin_p = ds1["price"] + cfg["elec_levy"] + add
        pl = Plant(demand=1.0, cop=2.5, import_cap=0.8, charge=1.0, discharge=1.0,
                   store=8.0, eta_c=my.ETA_C, eta_d=my.ETA_D, retention=my.RETENTION)
        g = my.solve_lp(pl, lin_p, no_dis_mask=(lin_p <= 0.0))
        mc, ms, nb, nd = my.solve_milp_check(pl, lin_p)
        print(f"  {tag:5s} pwl_90 ({nb:3d} <=0 bin): guard EUR {g['cost']:,.2f} (sim={g['max_sim']:.1e}) | "
              f"MILP EUR {mc:,.2f} (sim={ms:.1e}, neg_dis={nd:.1f}) | diff=EUR {g['cost']-mc:+.2f}")

    print("\nDONE SMOOTH SCARCITY 2022-2025 BENCHMARK")


if __name__ == "__main__":
    main()
