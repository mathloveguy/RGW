"""P4 Wave 3: Planned-only RTM check & out-of-sample Sub 2019-2021 replication (NYC LL87/LL84).

Runs completely offline on the verified 5-borough x 6-year stratified cache produced by
retrofits.py (zero external fetches; zero BBLs, BINs, names, addresses, or property IDs
printed). Reuses retrofits.py and retrofit_mechanisms.py helpers directly.

Tests:
  1. Elevated-2021 baseline / regression-to-mean (RTM) test on Sub 2022-2024 cohorts:
       - Year-by-year trajectory (2018->2019, 2019->2020, 2020->2021, 2019->2021,
         2018->2021, 2021->2023, 2023->2024, 2024->2025, 2021->2025, 2018->2025,
         2019->2025) for Sub 2022-2024 Planned-only, Strict Implemented, and Controls.
       - Direct pre-vs-post RTM correlation: sav(18->21) vs sav(21->25) and
         sav(20->21) vs sav(21->25) for Ctrl (null RTM slope), Impl, and Plan.
       - Residualized post saving after subtracting the OLS RTM prediction fitted
         strictly on Controls (QA 3x-cleaned AND raw Spearman check).
       - 1:1 exact (ptype, boro) + (log GFA, year_built, log pre_use) matching on
         2018->2025 and 2019->2025 (checking whether Plan Elec +11.2% survives when
         the 2021 baseline is replaced by pre-COVID 2018 or 2019!).
       - Pre-2021 normalized median electricity index (2018 = 100%) across all years
         for the balanced cohort present in {2018, 2019, 2020, 2021, 2023, 2024, 2025}.
  2. Out-of-sample replication on disjoint LL87 Sub 2019-2021 cohorts:
       - Evaluates Strict Implemented (n=242 linked) and Planned-only (n=33 linked)
         filed in 2019-2021 on post-submission 2021->2025 (plus 2018->2021, 2018->2025,
         2021->2023, 2021->2024, 2023->2025) for Elec, E+G, and MF E+G.
       - Per-submission-year splits (2019, 2020, 2021) for 2021->2025 & 2018->2025.
       - 1:1 exact (ptype, boro) + (log GFA, year_built, log pre_use) matching for
         Sub 2019-2021 AND pooled Sub 2019-2024.
       - Fuel-matched claim calibration (Spearman rho) and direct Plan - Impl test on
         Sub 2019-2021 (independent out-of-sample replication of Sub 2022-2024).

Run from the repository root:
    python3 -B projects/building-energy/retrofit_replication.py \\
        --data-dir workspace/agy/swarm_building_energy/nyc_cache_v2
"""
import argparse
import math
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retrofits
import retrofit_mechanisms as rm


def matched_1to1(d, pid_info, syrs, grp, rng, pt_filt=None):
    """Exact (ptype, boro) [fallback ptype] + std (log GFA, year_built, log pre_use) 1:1 NN matching."""
    ctrls_m = [
        p for p, x in d.items()
        if x["group"] == "ctrl" and (not pt_filt or x["ptype"] == pt_filt)
        and pid_info[p]["gfa"] and pid_info[p]["year_built"]
    ]
    trts_m = [
        p for p, x in d.items()
        if x["group"] == grp and pid_info[p]["sub_yr"] in syrs
        and (not pt_filt or x["ptype"] == pt_filt)
        and pid_info[p]["gfa"] and pid_info[p]["year_built"]
    ]
    if len(trts_m) < 5 or len(ctrls_m) < len(trts_m):
        return None

    def feat(p):
        return np.array([math.log(pid_info[p]["gfa"]), float(pid_info[p]["year_built"]), math.log(d[p]["pre_sum"])])

    Fc = np.array([feat(p) for p in ctrls_m])
    mu, sd = Fc.mean(0), Fc.std(0) + 1e-12
    used = set()
    pairs = []
    exact_boro = 0
    for tp in sorted(trts_m):  # deterministic order independent of dict insertion
        ft = (feat(tp) - mu) / sd
        cands = [cp for cp in ctrls_m if cp not in used and pid_info[cp]["ptype"] == pid_info[tp]["ptype"] and pid_info[cp]["boro"] == pid_info[tp]["boro"]]
        eb = bool(cands)
        if not cands:
            cands = [cp for cp in ctrls_m if cp not in used and pid_info[cp]["ptype"] == pid_info[tp]["ptype"]]
        if not cands:
            cands = [cp for cp in ctrls_m if cp not in used]
        if not cands:
            continue
        dists = [float(np.linalg.norm(ft - (feat(cp) - mu) / sd)) for cp in cands]
        best = cands[int(np.argmin(dists))]
        used.add(best)
        pairs.append((tp, best))
        if eb:
            exact_boro += 1
    if len(pairs) < 5:
        return None
    p_diff = np.array([d[tp]["sav"] - d[cp]["sav"] for tp, cp in pairs])
    mb = np.median(rng.choice(p_diff, (4000, len(p_diff)), replace=True), axis=1)
    lo, hi = np.quantile(mb, [0.025, 0.975])
    w_gt = float(stats.wilcoxon(p_diff, alternative="greater").pvalue)
    w_2s = float(stats.wilcoxon(p_diff, alternative="two-sided").pvalue)
    t_all = [x[0] for x in pairs]
    c_m = [x[1] for x in pairs]
    smd_post = [
        rm.smd([math.log(pid_info[p]["gfa"]) for p in t_all], [math.log(pid_info[p]["gfa"]) for p in c_m]),
        rm.smd([pid_info[p]["year_built"] for p in t_all], [pid_info[p]["year_built"] for p in c_m]),
        rm.smd([math.log(d[p]["pre_sum"]) for p in t_all], [math.log(d[p]["pre_sum"]) for p in c_m]),
    ]
    return len(pairs), exact_boro, float(np.median(p_diff)), float(lo), float(hi), w_gt, w_2s, smd_post


def direct_diff_line(tag, pv, iv, rng):
    pv = np.asarray(pv, dtype=float)
    iv = np.asarray(iv, dtype=float)
    if len(pv) < 5 or len(iv) < 5:
        return f"    {tag:16s}: too few (Plan n={len(pv)}, Impl n={len(iv)})"
    db = (
        np.median(rng.choice(pv, (4000, len(pv)), replace=True), axis=1)
        - np.median(rng.choice(iv, (4000, len(iv)), replace=True), axis=1)
    )
    lo, hi = np.quantile(db, [0.025, 0.975])
    mp = float(stats.mannwhitneyu(pv, iv, alternative="two-sided").pvalue)
    return (
        f"    {tag:16s}: Plan(n={len(pv):2d})={np.median(pv):+5.1%} - Impl(n={len(iv):3d})={np.median(iv):+5.1%} "
        f"= {np.median(pv)-np.median(iv):+5.1%} [{lo:+5.1%},{hi:+5.1%}]  (MWU 2s p={mp:.3g})"
    )


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True, help="Directory with nyc_cache_v2 files")
    args = ap.parse_args()

    rng = np.random.default_rng(20261220)
    parsed, bbl_meta, monthly_rows, wx_rows = retrofits.ensure_nyc_data(args.data_dir, force_fetch=False)
    ll87_recs = parsed["records"]
    wx_cache, panel, pid_info, _, hygiene = retrofits.build_nyc_panel(ll87_recs, bbl_meta, monthly_rows, wx_rows)
    rm.enrich_pid_info(ll87_recs, bbl_meta, pid_info)

    sub1921 = {2019, 2020, 2021}
    sub2224 = {2022, 2023, 2024}
    sub_all = sub1921 | sub2224

    windows = [
        (2018, 2019, "elec"), (2019, 2020, "elec"), (2020, 2021, "elec"),
        (2019, 2021, "elec"), (2018, 2021, "elec"), (2021, 2023, "elec"),
        (2023, 2024, "elec"), (2024, 2025, "elec"), (2021, 2024, "elec"),
        (2021, 2025, "elec"), (2018, 2025, "elec"), (2019, 2025, "elec"),
        (2023, 2025, "elec"),
        (2018, 2021, "eg"), (2021, 2023, "eg"), (2021, 2024, "eg"),
        (2021, 2025, "eg"), (2018, 2025, "eg"), (2019, 2025, "eg"),
        (2023, 2025, "eg"),
    ]
    pc = {}
    for y0, y1, mode in windows:
        pc[(y0, y1, mode)] = rm.get_adj_pair(pid_info, panel, wx_cache, hygiene, y0, y1, mode=mode, scr=False)

    print("=" * 96)
    print("P4 WAVE 3: PLANNED-ONLY RTM CHECK & OUT-OF-SAMPLE SUB 2019-2021 REPLICATION (5-BOROUGH CACHE)")
    print("=" * 96)

    # =========================================================================
    # SECTION 1: Elevated-2021 Baseline / Regression-to-Mean (Sub 2022-2024)
    # =========================================================================
    print("\n" + "-" * 96)
    print("[1] REGRESSION-TO-MEAN / ELEVATED-2021 BASELINE CHECK (SUB 2022-2024)")
    print("-" * 96)
    print("  [1A] Pre-2021 and full-span peer-adjusted drops (Sub 2022-2024; negative = use ROSE):")
    for y0, y1, mode in [
        (2018, 2019, "elec"), (2019, 2020, "elec"), (2020, 2021, "elec"),
        (2019, 2021, "elec"), (2018, 2021, "elec"), (2021, 2025, "elec"),
        (2019, 2025, "elec"), (2018, 2025, "elec"),
        (2018, 2021, "eg"), (2021, 2025, "eg"), (2019, 2025, "eg"), (2018, 2025, "eg"),
    ]:
        d = pc[(y0, y1, mode)]
        cv = [x["adj"] for x in d.values() if x["group"] == "ctrl"]
        iv = [x["adj"] for p, x in d.items() if x["group"] == "impl" and pid_info[p]["sub_yr"] in sub2224]
        pv = [x["adj"] for p, x in d.items() if x["group"] == "plan" and pid_info[p]["sub_yr"] in sub2224]
        ml = "Elec" if mode == "elec" else "E+G "
        print(f"    {ml} {y0}->{y1} (n_c={len(cv):4d}) | Impl: {rm.summarize(iv, cv, rng)}")
        print(f"    {' ':15s}            | Plan: {rm.summarize(pv, cv, rng)}")

    print("\n  [1B] Balanced electricity index (2018 = 100%, raw annual kBtu median-normalized to each building's 2018):")
    yrs_bal = [2018, 2019, 2020, 2021, 2023, 2024, 2025]
    for grp, gn in [("ctrl", "Ctrl"), ("impl", "Impl Sub22-24"), ("plan", "Plan Sub22-24")]:
        bal_pids = []
        for pid, info in pid_info.items():
            if info["group"] != grp:
                continue
            if grp != "ctrl" and info["sub_yr"] not in sub2224:
                continue
            if all(retrofits.get_nyc_series(panel, pid, y, "elec", hygiene) is not None for y in yrs_bal):
                bal_pids.append(pid)
        idxs = []
        for y in yrs_bal:
            vals = [
                float(retrofits.get_nyc_series(panel, p, y, "elec", hygiene).sum()
                      / retrofits.get_nyc_series(panel, p, 2018, "elec", hygiene).sum())
                for p in bal_pids
            ]
            idxs.append(f"{y}:{np.median(vals)*100:5.1f}")
        # Also show 2021-normalized median for 2018, 2020, 2021, 2025
        v21 = [
            (
                float(retrofits.get_nyc_series(panel, p, 2018, "elec", hygiene).sum()
                      / retrofits.get_nyc_series(panel, p, 2021, "elec", hygiene).sum()),
                float(retrofits.get_nyc_series(panel, p, 2025, "elec", hygiene).sum()
                      / retrofits.get_nyc_series(panel, p, 2021, "elec", hygiene).sum()),
            )
            for p in bal_pids
        ]
        m18_21 = np.median([x[0] for x in v21]) * 100
        m25_21 = np.median([x[1] for x in v21]) * 100
        print(f"    {gn:13s} (n={len(bal_pids):3d}): " + "  ".join(idxs) + f"  | [2021=100: 18={m18_21:5.1f}, 25={m25_21:5.1f}]")

    print("\n  [1C] RTM check: pre-period drop sav(pre) vs post-period drop sav(21->25), residualized on Control OLS slope:")
    for pre_y0, pre_y1, mode in [(2018, 2021, "elec"), (2020, 2021, "elec"), (2019, 2021, "elec"), (2018, 2021, "eg")]:
        d_pre = pc[(pre_y0, pre_y1, mode)]
        d_post = pc[(2021, 2025, mode)]
        common = sorted(set(d_pre) & set(d_post))
        # Fit OLS RTM model strictly on QA(3x)-clean Controls to avoid outlier-leverage distortion
        ctrl_pts = [
            (d_pre[p]["adj"], d_post[p]["adj"])
            for p in common
            if d_pre[p]["group"] == "ctrl"
            and (1.0 / 3.0) <= d_pre[p]["ratio"] <= 3.0
            and (1.0 / 3.0) <= d_post[p]["ratio"] <= 3.0
        ]
        cx, cy = zip(*ctrl_pts)
        slope, intercept = np.polyfit(cx, cy, 1)
        crho, cp = stats.spearmanr(cx, cy)
        ml = "Elec" if mode == "elec" else "E+G "
        print(f"    {ml} pre={pre_y0}->{pre_y1} vs post=21->25 | Ctrl QA3x(n={len(ctrl_pts):3d}): Spearman={crho:+.3f} (p={cp:.3g}), OLS post={intercept:+.3f}{slope:+.3f}*pre")
        c_res_all = [d_post[p]["adj"] - (intercept + slope * d_pre[p]["adj"]) for p in common if d_pre[p]["group"] == "ctrl"]
        for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
            pts = [
                (d_pre[p]["adj"], d_post[p]["adj"])
                for p in common
                if d_pre[p]["group"] == grp and pid_info[p]["sub_yr"] in sub2224
            ]
            if len(pts) < 5:
                continue
            gx, gy = zip(*pts)
            res = np.array(gy) - (intercept + slope * np.array(gx))
            grho, gp = stats.spearmanr(gx, gy)
            print(f"      {gn:4s} (n={len(pts):3d}): pre_med={np.median(gx):+5.1%}, post_med={np.median(gy):+5.1%}, "
                  f"rho={grho:+.3f}(p={gp:.3g}) | RTM-resid: {rm.summarize(res, c_res_all, rng)}")

    print("\n  [1D] 1:1 matching with pre-COVID baselines (2018->2025 and 2019->2025, Sub 2022-2024):")
    for y0, y1, mode, pt_filt, tag in [
        (2018, 2025, "elec", None, "ALL Elec 18->25"),
        (2019, 2025, "elec", None, "ALL Elec 19->25"),
        (2018, 2025, "eg", None, "ALL E+G  18->25"),
        (2019, 2025, "eg", None, "ALL E+G  19->25"),
    ]:
        d = pc[(y0, y1, mode)]
        for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
            m = matched_1to1(d, pid_info, sub2224, grp, rng, pt_filt=pt_filt)
            if m:
                np_, eb, med, lo, hi, wg, w2, sp = m
                print(f"    {tag:15s} {gn:4s} (pairs={np_:3d}, exactBoro={eb}/{np_}): "
                      f"med={med:+5.1%} [{lo:+5.1%},{hi:+5.1%}]  W p(>0)={wg:.3g} p(2s)={w2:.3g}  postSMD={[round(x,2) for x in sp]}")

    # =========================================================================
    # SECTION 2: Out-of-Sample Replication on Disjoint Sub 2019-2021 Cohorts
    # =========================================================================
    print("\n" + "-" * 96)
    print("[2] OUT-OF-SAMPLE REPLICATION: DISJOINT LL87 SUB 2019-2021 COHORTS")
    print("-" * 96)
    for grp, gn in [("impl", "Strict Impl"), ("plan", "Planned-only")]:
        gs = [v for v in pid_info.values() if v["group"] == grp and v["sub_yr"] in sub1921]
        sy = dict(sorted(Counter(v["sub_yr"] for v in gs).items()))
        bd = dict(sorted(Counter(v["boro"] for v in gs).items()))
        pts = Counter(v["ptype"] for v in gs)
        print(f"  {gn:12s} Sub19-21 (n={len(gs):3d}): sub_yr={sy}  boro={bd}  MF={pts['Multifamily Housing']} K12={pts['K-12 School']} Off={pts['Office']}")

    print("\n  [2A] Pool-adjusted cohorts on disjoint Sub 2019-2021 (and pooled 2019-2024 check):")
    for wlbl, y0, y1, mode, pt_filt, min_c, max_c in [
        ("ALL Elec 18->21 (audit)", 2018, 2021, "elec", None, 0.0, 10.0),
        ("ALL Elec 21->23 (post1)", 2021, 2023, "elec", None, 0.0, 10.0),
        ("ALL Elec 21->24 (post2)", 2021, 2024, "elec", None, 0.0, 10.0),
        ("ALL Elec 21->25 (post3)", 2021, 2025, "elec", None, 0.0, 10.0),
        ("ALL Elec 21->25 clm5-50", 2021, 2025, "elec", None, 0.05, 0.50),
        ("ALL Elec 18->25 (full)", 2018, 2025, "elec", None, 0.0, 10.0),
        ("ALL E+G  18->21 (audit)", 2018, 2021, "eg", None, 0.0, 10.0),
        ("ALL E+G  21->25 (post3)", 2021, 2025, "eg", None, 0.0, 10.0),
        ("ALL E+G  21->25 clm5-50", 2021, 2025, "eg", None, 0.05, 0.50),
        ("ALL E+G  18->25 (full)", 2018, 2025, "eg", None, 0.0, 10.0),
        ("MF  E+G  21->25 (post3)", 2021, 2025, "eg", "Multifamily Housing", 0.0, 10.0),
    ]:
        d = pc[(y0, y1, mode)]
        cv = [x["adj"] for x in d.values() if x["group"] == "ctrl" and (not pt_filt or x["ptype"] == pt_filt)]
        iv = [x["adj"] for p, x in d.items() if x["group"] == "impl" and pid_info[p]["sub_yr"] in sub1921
              and (not pt_filt or x["ptype"] == pt_filt) and min_c <= x["clm"] <= max_c]
        pv = [x["adj"] for p, x in d.items() if x["group"] == "plan" and pid_info[p]["sub_yr"] in sub1921
              and (not pt_filt or x["ptype"] == pt_filt) and min_c <= x["clm"] <= max_c]
        print(f"    {wlbl:24s} (n_c={len(cv):3d}) | Impl: {rm.summarize(iv, cv, rng)}")
        if pv:
            print(f"    {' ':24s}           | Plan: {rm.summarize(pv, cv, rng)}")

    print("\n  [2B] Per-submission-year splits within Sub 2019-2021 (2021->2025 and 2018->2025):")
    for y0, y1, mode, tag in [(2021, 2025, "elec", "Elec 21->25"), (2021, 2025, "eg", "E+G 21->25"), (2018, 2025, "elec", "Elec 18->25")]:
        d = pc[(y0, y1, mode)]
        cv = [x["adj"] for x in d.values() if x["group"] == "ctrl"]
        print(f"  --- {tag} (n_c={len(cv)}) ---")
        for sy in (2019, 2020, 2021):
            iv = [x["adj"] for p, x in d.items() if x["group"] == "impl" and pid_info[p]["sub_yr"] == sy]
            pv = [x["adj"] for p, x in d.items() if x["group"] == "plan" and pid_info[p]["sub_yr"] == sy]
            print(f"    Impl Sub={sy}: {rm.summarize(iv, cv, rng)}")
            print(f"    Plan Sub={sy}: {rm.summarize(pv, cv, rng)}")

    n_plan_gt10 = sum(
        1 for p, x in pc[(2021, 2025, "elec")].items()
        if x["group"] == "plan" and pid_info[p]["sub_yr"] in sub1921 and x["clm"] > 10.0
    )
    print(f"\n  [2C] Direct Plan - Impl comparison on disjoint Sub 2019-2021 & pooled Sub 2019-2024 (Plan clm>1000% in 21->25 elec: {n_plan_gt10}):")
    for sy_lbl, syrs in [("Sub19-21", sub1921), ("Sub19-24", sub_all)]:
        for y0, y1, mode, ml in [(2021, 2025, "elec", "Elec 21->25"), (2021, 2025, "eg", "E+G 21->25"), (2018, 2025, "elec", "Elec 18->25"), (2018, 2021, "elec", "Elec 18->21")]:
            d = pc[(y0, y1, mode)]
            iv = [x["adj"] for p, x in d.items() if x["group"] == "impl" and pid_info[p]["sub_yr"] in syrs]
            pv = [x["adj"] for p, x in d.items() if x["group"] == "plan" and pid_info[p]["sub_yr"] in syrs]
            print(direct_diff_line(f"{sy_lbl} {ml}", pv, iv, rng))

    print("\n  [2D] 1:1 matching on disjoint Sub 2019-2021 & pooled Sub 2019-2024 (2021->2025 & 2018->2025):")
    for sy_lbl, syrs in [("Sub19-21", sub1921), ("Sub19-24", sub_all)]:
        for y0, y1, mode, pt_filt, tag in [
            (2021, 2025, "elec", None, "ALL Elec 21->25"),
            (2021, 2025, "eg", None, "ALL E+G  21->25"),
            (2021, 2025, "eg", "Multifamily Housing", "MF  E+G  21->25"),
            (2018, 2025, "elec", None, "ALL Elec 18->25"),
        ]:
            d = pc[(y0, y1, mode)]
            for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
                m = matched_1to1(d, pid_info, syrs, grp, rng, pt_filt=pt_filt)
                if m:
                    np_, eb, med, lo, hi, wg, w2, sp = m
                    print(f"    {sy_lbl} {tag:15s} {gn:4s} (pairs={np_:3d}, eb={eb}/{np_}): "
                          f"med={med:+5.1%} [{lo:+5.1%},{hi:+5.1%}]  W p(>0)={wg:.3g} p(2s)={w2:.3g}  postSMD={[round(x,2) for x in sp]}")

    print("\n  [2E] Claim-vs-observed rank correlation on disjoint Sub 2019-2021 (0 < clm <= 50%):")
    for y0, y1, mode, tag in [(2018, 2021, "elec", "Elec 18->21"), (2021, 2025, "elec", "Elec 21->25"), (2018, 2025, "elec", "Elec 18->25"),
                              (2021, 2025, "eg", "E+G 21->25"), (2018, 2025, "eg", "E+G 18->25")]:
        d = pc[(y0, y1, mode)]
        for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
            pts = [(x["clm"], x["adj"], x["ratio"]) for p, x in d.items()
                   if x["group"] == grp and pid_info[p]["sub_yr"] in sub1921 and 0.0 < x["clm"] <= 0.50]
            if len(pts) >= 5:
                xs, ys, _ = zip(*pts)
                sb = rm.spearman_boot(xs, ys, rng)
                print(f"    {tag:11s} {gn:4s} (n={len(pts):2d}, medClm={np.median(xs):4.1%}, medObs={np.median(ys):+5.1%}): "
                      f"Spearman={sb[0]:+.3f} [{sb[2]:+.3f},{sb[3]:+.3f}] (p={sb[1]:.3g})")
                pts_qa = [(c, y) for c, y, r in pts if (1.0 / 3.0) <= r <= 3.0]
                if len(pts_qa) < len(pts) and len(pts_qa) >= 5:
                    xq, yq = zip(*pts_qa)
                    rq, pq = stats.pearsonr(xq, yq)
                    slq, _ = np.polyfit(xq, yq, 1)
                    print(f"      (QA 3x excl {len(pts)-len(pts_qa)}, n={len(pts_qa)}: Pearson={rq:+.3f} p={pq:.3g}, slope={slq:+.2f})")
            else:
                print(f"    {tag:11s} {gn:4s} (n={len(pts):2d}): too few")

    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
