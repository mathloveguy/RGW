"""Mechanism tests for NYC LL87 Implemented vs Planned-only divergence (P4 Phase 2).

Uses the verified 5-borough x 6-year stratified NYC LL87/LL84 + NOAA cache produced by
retrofits.py (zero external fetches; zero BBLs, BINs, names, addresses, or property IDs
printed). Reuses retrofits.py's exact parser, deduplication, weather OLS, and conformal
helpers so every cohort is strictly comparable with RETROFITS.md.

Tests:
  1. Timing & baseline-attenuation test:
       - Compare sub_yr vs Level-2 audit completion year (l2_dt) across groups.
       - Year-by-year trajectory (2018->2021, 2021->2023, 2023->2024, 2024->2025,
         2018->2024, 2018->2025, 2021->2025) for Sub 2022-2024 strict Implemented vs
         Planned-only: if Implemented ECMs were already built before end-2021, savings
         should appear in 2018->2021 (and strengthen in 2018->2025 vs 2021->2025),
         whereas Planned-only should sit near 0% in 2018->2021 and drop after 2021.
       - Split 2021->2025 and 2023->2025 by submission year (2022, 2023, 2024) and by
         Level-2 audit year (<=2021 vs 2022-2024).
  2. ECM category & building-attribute comparison:
       - Mutually exclusive ECM buckets: Electric/Controls-only vs Thermal/Envelope-only
         vs Mixed (both), plus non-exclusive category flags.
       - Compare property type, borough, GFA, year_built, and occupancy between
         strict Implemented, Planned-only, and pure Recommended-only controls.
  3. Claimed-savings calibration & direct Implemented-vs-Planned test:
       - Spearman rho (with 95% bootstrap CI), Pearson r, OLS slope, and claim bins
         for fuel-matched claims (elec for elec; elec+gas for eg).
       - Direct two-sample MWU test and median-difference 95% CI between Planned-only
         and strict Implemented.
  4. 2023->2025 dual-fuel, pure-package sensitivity, and covariate matching:
       - 2023->2025 Elec+Gas (unscreened & screened) for Sub 2024 vs Sub 2022-2023.
       - Pure-package check (excluding mixed-status prorated packages).
       - Exact (ptype, boro) + standardized (log GFA, year_built, log pre_use) 1:1
         nearest-neighbor matching with pre/post SMDs and Wilcoxon signed-rank tests.
       - Real-cohort portfolio estimator audit: raw ratio mean vs QA(3x) mean vs
         5% trimmed mean vs robust median (exposing unit-flip contamination).

Run from the repository root:
    python3 -B projects/building-energy/retrofit_mechanisms.py \\
        --data-dir workspace/agy/swarm_building_energy/nyc_cache_v2
"""
import argparse
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retrofits

ELEC_CAT_KEYS = ("lighting", "control", "ventilat", "hvac", "motor", "plug", "refrigerat", "cooling", "chiller", "pump")
THERM_CAT_KEYS = ("boiler", "distribution", "service hot water", "hot water", "steam", "envelope", "window", "insulation", "heating", "burner", "radiator", "pipe")


def classify_cats(cats):
    """Classify ECM category list into exclusive ('elec_only', 'therm_only', 'both', 'other')."""
    has_e = has_t = False
    for c in cats:
        cl = c.lower()
        # Note: 'Heating; Ventilating and Air Conditioning' covers both cooling/fans and heating
        if "lighting" in cl or "control" in cl or "plug" in cl or "motor" in cl or "refrigerat" in cl or "ventilation" in cl or "air conditioning" in cl:
            has_e = True
        if "boiler" in cl or "service hot water" in cl or "envelope" in cl or "steam" in cl or "insulation" in cl or "window" in cl or "distribution" in cl:
            has_t = True
    if has_e and has_t:
        return "both"
    if has_e:
        return "elec_only"
    if has_t:
        return "therm_only"
    return "other"


def enrich_pid_info(ll87_recs, bbl_meta, pid_info):
    """Attach l2_yr, GFA, year_built, occupancy, mixed_pkg flag, and exclusive ECM bucket."""
    by_bbl = defaultdict(list)
    for r in ll87_recs:
        by_bbl[str(r["bbl"])].append(r)

    meta_by_pid = {}
    bbl_by_pid = {}
    for bbl, m in bbl_meta.items():
        pid = str(m["property_id"])
        meta_by_pid[pid] = m
        bbl_by_pid[pid] = str(bbl)

    for pid, info in pid_info.items():
        m = meta_by_pid[pid]
        fils = by_bbl.get(bbl_by_pid[pid], [])
        gfa = retrofits.safe_pos_float(m.get("property_gfa_calculated"))
        if gfa <= 0 and fils:
            gfa = max((float(f.get("gfa") or 0.0) for f in fils), default=0.0)
        yb_raw = str(m.get("year_built") or "").strip()
        yb = int(float(yb_raw)) if yb_raw.replace(".", "", 1).isdigit() and 1800 <= float(yb_raw) <= 2026 else None
        occ_raw = str(m.get("occupancy") or "").strip()
        occ = float(occ_raw) if occ_raw.replace(".", "", 1).isdigit() else None
        info["gfa"] = gfa if gfa > 0 else None
        info["year_built"] = yb
        info["occupancy"] = occ

        key = "n_impl" if info["group"] == "impl" else ("n_plan" if info["group"] == "plan" else None)
        if key:
            gf = [f for f in fils if f[key] > 0]
            sy = info["sub_yr"]
            cur = [f for f in gf if f.get("sub_dt") and str(f["sub_dt"])[:4] == str(sy)]
            l2_yrs = sorted({
                int(str(f["l2_dt"])[:4])
                for f in cur
                if f.get("l2_dt") and str(f["l2_dt"])[:4].isdigit()
            })
            info["l2_yr"] = max(l2_yrs) if l2_yrs else None
            info["l2_lag"] = (sy - max(l2_yrs)) if (sy and l2_yrs) else None
            info["sub_yrs_all"] = sorted({
                int(str(f["sub_dt"])[:4])
                for f in gf
                if f.get("sub_dt") and str(f["sub_dt"])[:4].isdigit()
            })
            info["n_ecm"] = sum(f[key] for f in cur)
            info["n_rec_same"] = sum(f["n_rec"] for f in cur)
            info["has_other_fuel_only"] = (info["elec_kbtu"] == 0 and info["gas_kbtu"] == 0 and info["other_kbtu"] > 0)
            info["bucket"] = classify_cats(info["cats"])
            # Approximate pure-filing flag: whether record has zero non-matching ECMs in any package
            # Exact package check is done separately from raw xlsx when needed; here check n_impl vs n_plan
            info["mixed_impl_plan"] = any(f["n_impl"] > 0 and f["n_plan"] > 0 for f in cur)
        else:
            info["l2_yr"] = None
            info["l2_lag"] = None
            info["sub_yrs_all"] = []
            info["n_ecm"] = 0
            info["n_rec_same"] = 0
            info["has_other_fuel_only"] = False
            info["bucket"] = "ctrl"
            info["mixed_impl_plan"] = False


def get_adj_pair(pid_info, panel, wx_cache, hygiene, y0, y1, mode="elec", scr=False, boro_peer=False):
    """Compute peer-adjusted savings dict {pid: (adj, raw_sav, lbo, pre_sum, clm)} for all groups."""
    rows = []
    for pid, info in pid_info.items():
        s0 = retrofits.get_nyc_series(panel, pid, y0, mode, hygiene)
        s1 = retrofits.get_nyc_series(panel, pid, y1, mode, hygiene)
        if s0 is None or s1 is None:
            continue
        sav, cv, l2, lbo, yh1, y1s, pre_sum, _, _, _ = retrofits.fit_nyc_monthly(s0, y0, s1, y1, wx_cache)
        if scr and not (cv <= 0.15 and l2 <= 0.10):
            continue
        clm_k = info["elec_kbtu"] if mode == "elec" else (info["elec_kbtu"] + info["gas_kbtu"])
        clm = clm_k / pre_sum if (info["group"] != "ctrl" and pre_sum > 0) else 0.0
        rows.append((pid, info["group"], info["boro"], info["ptype"], sav, max(lbo, 0.01), pre_sum, y1s / yh1, clm))

    ctrls = [r for r in rows if r[1] == "ctrl"]
    c_by_pk = defaultdict(list)
    c_by_pt = defaultdict(list)
    c_all = [r[4] for r in ctrls]
    for r in ctrls:
        pk = (r[2], r[3]) if boro_peer else r[3]
        c_by_pk[pk].append(r[4])
        c_by_pt[r[3]].append(r[4])
    c_med_all = float(np.median(c_all)) if c_all else 0.0

    # Strict LOO for controls, control-pool median for impl/plan
    ctrl_adj = {}
    for i, r in enumerate(ctrls):
        pk = (r[2], r[3]) if boro_peer else r[3]
        peers = [ctrls[j][4] for j in range(len(ctrls)) if j != i and ((ctrls[j][2], ctrls[j][3]) if boro_peer else ctrls[j][3]) == pk]
        if boro_peer and len(peers) < 5:
            peers = [ctrls[j][4] for j in range(len(ctrls)) if j != i and ctrls[j][3] == r[3]]
        if len(peers) < 5:
            peers = [ctrls[j][4] for j in range(len(ctrls)) if j != i]
        ctrl_adj[r[0]] = r[4] - float(np.median(peers))

    out = {}
    for r in rows:
        pid, grp, boro, pt, sav, lbo, pre_sum, ratio, clm = r
        if grp == "ctrl":
            adj = ctrl_adj[pid]
        else:
            pk = (boro, pt) if boro_peer else pt
            if len(c_by_pk[pk]) >= 5:
                med = float(np.median(c_by_pk[pk]))
            elif boro_peer and len(c_by_pt[pt]) >= 5:
                med = float(np.median(c_by_pt[pt]))
            else:
                med = c_med_all
            adj = sav - med
        out[pid] = {
            "group": grp, "boro": boro, "ptype": pt, "adj": adj, "sav": sav,
            "lbo": lbo, "pre_sum": pre_sum, "ratio": ratio, "clm": clm,
        }
    return out


def summarize(vals, ctrl_vals, rng, b_boot=4000):
    v = np.asarray(vals, dtype=float)
    c = np.asarray(ctrl_vals, dtype=float)
    if len(v) < 3 or len(c) < 5:
        return f"n={len(v):3d} (too small)"
    mb = np.median(rng.choice(v, (b_boot, len(v)), replace=True), axis=1)
    lo, hi = np.quantile(mb, [0.025, 0.975])
    p_gt = float(stats.mannwhitneyu(v, c, alternative="greater").pvalue)
    p_2s = float(stats.mannwhitneyu(v, c, alternative="two-sided").pvalue)
    return f"n={len(v):3d}  med={np.median(v):+5.1%} [{lo:+5.1%},{hi:+5.1%}]  p(>0)={p_gt:7.3g}  p(2s)={p_2s:7.3g}"


def spearman_boot(x, y, rng, b_boot=4000):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 5:
        return None
    rho, pv = stats.spearmanr(x, y)
    r_p, p_p = stats.pearsonr(x, y)
    slope, intercept = np.polyfit(x, y, 1)
    boots = []
    n = len(x)
    for _ in range(b_boot):
        idx = rng.integers(0, n, size=n)
        if np.ptp(x[idx]) > 0 and np.ptp(y[idx]) > 0:
            boots.append(stats.spearmanr(x[idx], y[idx]).statistic)
    lo, hi = np.quantile(boots, [0.025, 0.975]) if boots else (float("nan"), float("nan"))
    return float(rho), float(pv), float(lo), float(hi), float(r_p), float(p_p), float(slope), float(intercept)


def smd(a, b):
    a = np.asarray([x for x in a if x is not None and math.isfinite(x)], dtype=float)
    b = np.asarray([x for x in b if x is not None and math.isfinite(x)], dtype=float)
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    pooled = math.sqrt(0.5 * (np.var(a, ddof=1) + np.var(b, ddof=1)))
    return float((np.mean(a) - np.mean(b)) / pooled) if pooled > 0 else 0.0


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True, help="Directory with nyc_cache_v2 files")
    args = ap.parse_args()

    rng = np.random.default_rng(20261220)
    parsed, bbl_meta, monthly_rows, wx_rows = retrofits.ensure_nyc_data(args.data_dir, force_fetch=False)
    ll87_recs = parsed["records"]
    wx_cache, panel, pid_info, _, hygiene = retrofits.build_nyc_panel(ll87_recs, bbl_meta, monthly_rows, wx_rows)
    enrich_pid_info(ll87_recs, bbl_meta, pid_info)

    # Check exact pure-package status counts from LL87 xlsx directly for impl & plan (for sensitivity)
    xlsx_p = Path(args.data_dir) / "LL87_2019-2024.xlsx"
    # Map BBL -> whether latest filing for group has mixed packages (using pkg_mix logic already parsed)
    pure_impl_pids, pure_plan_pids = set(), set()
    # We check mixed_impl_plan + also inspect exact pure ECM packages via quick pass over xlsx
    import re, xml.etree.ElementTree as ET, zipfile
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    def col_idx(ref):
        i = 0
        for ch in ref:
            if ch.isalpha():
                i = i * 26 + (ord(ch.upper()) - 64)
            else:
                break
        return i - 1
    bbl_has_mixed_impl = defaultdict(bool)
    bbl_has_mixed_plan = defaultdict(bool)
    with zipfile.ZipFile(xlsx_p) as z:
        ss = ["".join(t.text or "" for t in si.iter(f"{{{ns}}}t"))
              for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(f"{{{ns}}}si")]
        sp = [n for n in z.namelist() if n.startswith("xl/worksheets/sheet")][0]
        hdr = None
        pkg_status = defaultdict(list)
        bbl_col = None
        with z.open(sp) as f:
            for _, elem in ET.iterparse(f, events=("end",)):
                if elem.tag.endswith("}row"):
                    row = {}
                    for c in elem:
                        ci = col_idx(c.attrib.get("r", "A1"))
                        t = c.attrib.get("t")
                        v = c.find(f"{{{ns}}}v")
                        val = v.text if v is not None else ""
                        if t == "s" and val.isdigit():
                            val = ss[int(val)]
                        elif t == "inlineStr":
                            val = "".join(x.text or "" for x in c.iter(f"{{{ns}}}t"))
                        row[ci] = val
                    if row:
                        if hdr is None:
                            hdr = [row.get(i, "").strip() for i in range(max(row) + 1)]
                            for i, h in enumerate(hdr):
                                if h == "Borough/Block/Lot (BBL)":
                                    bbl_col = i
                                m = re.search(r"Measure Status\s*:\s*Package (\d+)-ECM (\d+)", h)
                                if m:
                                    pkg_status[int(m.group(1))].append(i)
                        else:
                            bbl = "".join(ch for ch in row.get(bbl_col, "") if ch.isdigit())
                            if len(bbl) != 10:
                                elem.clear()
                                continue
                            for st_cols in pkg_status.values():
                                sts = [row.get(ci, "").strip().lower() for ci in st_cols if row.get(ci, "").strip()]
                                if not sts:
                                    continue
                                n_i = sum(s == "implemented" for s in sts)
                                n_p = sum(s == "planned to be implemented" for s in sts)
                                if 0 < n_i < len(sts):
                                    bbl_has_mixed_impl[bbl] = True
                                if 0 < n_p < len(sts):
                                    bbl_has_mixed_plan[bbl] = True
                    elem.clear()
    for bbl, m in bbl_meta.items():
        pid = str(m["property_id"])
        if pid not in pid_info:
            continue
        if pid_info[pid]["group"] == "impl" and not bbl_has_mixed_impl[str(bbl)]:
            pure_impl_pids.add(pid)
        if pid_info[pid]["group"] == "plan" and not bbl_has_mixed_plan[str(bbl)]:
            pure_plan_pids.add(pid)

    print("=" * 94)
    print("P4 PHASE 2: NYC LL87 IMPLEMENTED vs PLANNED-ONLY MECHANISM TESTS (5-BOROUGH CACHE)")
    print("=" * 94)
    print(f"Pure-package properties (no mixed-status packages in any filing): "
          f"Implemented {len(pure_impl_pids)}/{sum(v['group']=='impl' for v in pid_info.values())}, "
          f"Planned-only {len(pure_plan_pids)}/{sum(v['group']=='plan' for v in pid_info.values())}.")

    # -------------------------------------------------------------------------
    # SECTION 1: Timing & Pre-2021 Baseline-Attenuation Test
    # -------------------------------------------------------------------------
    print("\n" + "-" * 94)
    print("[1] TIMING & PRE-2021 BASELINE-ATTENUATION TEST (SUBMISSION YEAR & L2 AUDIT YEAR)")
    print("-" * 94)
    for grp, gname in [("impl", "Strict Implemented"), ("plan", "Planned-only")]:
        gs = [v for v in pid_info.values() if v["group"] == grp]
        sy_c = dict(sorted(Counter(v["sub_yr"] for v in gs).items()))
        l2_c = dict(sorted(Counter(v["l2_yr"] for v in gs if v["l2_yr"]).items()))
        lags = [v["l2_lag"] for v in gs if v["l2_lag"] is not None]
        print(f"  {gname:18s} (n={len(gs):3d}): sub_yr={sy_c}")
        print(f"    l2_yr={l2_c}  (sub-l2 lag yrs: med={np.median(lags):.1f}, p90={np.quantile(lags, 0.9):.1f}, >=2yr={np.mean(np.array(lags)>=2):.1%})")

    print("\n  [1A] Multi-window trajectory for Sub 2022-2024 cohorts (tests pre-2021 timing attenuation):")
    print("       If Implemented ECMs were built in 2019-2021, savings show up in 2018->2021 and grow in 2018->2025 vs 2021->2025.")
    sub2224 = {2022, 2023, 2024}
    windows = [
        ("Elec 2018->2021 (pre-sub)", 2018, 2021, "elec"),
        ("Elec 2021->2023 (post-21)", 2021, 2023, "elec"),
        ("Elec 2023->2024 (LL97 run)", 2023, 2024, "elec"),
        ("Elec 2024->2025 (LL97 yr1)", 2024, 2025, "elec"),
        ("Elec 2021->2024 (main)", 2021, 2024, "elec"),
        ("Elec 2021->2025 (main)", 2021, 2025, "elec"),
        ("Elec 2018->2024 (full span)", 2018, 2024, "elec"),
        ("Elec 2018->2025 (full span)", 2018, 2025, "elec"),
        ("Elec 2023->2025 (2-yr)", 2023, 2025, "elec"),
        ("E+G  2018->2021 (pre-sub)", 2018, 2021, "eg"),
        ("E+G  2021->2023 (post-21)", 2021, 2023, "eg"),
        ("E+G  2023->2024 (LL97 run)", 2023, 2024, "eg"),
        ("E+G  2024->2025 (LL97 yr1)", 2024, 2025, "eg"),
        ("E+G  2021->2025 (main)", 2021, 2025, "eg"),
        ("E+G  2018->2025 (full span)", 2018, 2025, "eg"),
        ("E+G  2023->2025 (2-yr)", 2023, 2025, "eg"),
    ]
    pair_cache = {}
    for wlbl, y0, y1, mode in windows:
        d = get_adj_pair(pid_info, panel, wx_cache, hygiene, y0, y1, mode=mode, scr=False)
        pair_cache[(y0, y1, mode)] = d
        c_v = [x["adj"] for x in d.values() if x["group"] == "ctrl"]
        i_v = [x["adj"] for pid, x in d.items() if x["group"] == "impl" and pid_info[pid]["sub_yr"] in sub2224]
        p_v = [x["adj"] for pid, x in d.items() if x["group"] == "plan" and pid_info[pid]["sub_yr"] in sub2224]
        print(f"  {wlbl:27s} (n_c={len(c_v):4d})")
        print(f"    Impl: {summarize(i_v, c_v, rng)}")
        print(f"    Plan: {summarize(p_v, c_v, rng)}")

    print("\n  [1B] Paired within-building comparison: 2018->2025 minus 2021->2025 (same properties present in 2018, 2021, 2025):")
    for mode, mname in [("elec", "Electricity"), ("eg", "Elec+Gas")]:
        d18 = pair_cache[(2018, 2025, mode)]
        d21 = pair_cache[(2021, 2025, mode)]
        common = set(d18) & set(d21)
        for grp, gn in [("impl", "Impl"), ("plan", "Plan"), ("ctrl", "Ctrl")]:
            pids = [p for p in common if pid_info[p]["group"] == grp and (grp == "ctrl" or pid_info[p]["sub_yr"] in sub2224)]
            v18 = np.array([d18[p]["adj"] for p in pids])
            v21 = np.array([d21[p]["adj"] for p in pids])
            diffs = v18 - v21
            if len(diffs) >= 5:
                pw = float(stats.wilcoxon(diffs, alternative="two-sided").pvalue)
                print(f"    {mname:11s} {gn:4s} (n={len(diffs):3d}): 18->25 med={np.median(v18):+5.1%}, 21->25 med={np.median(v21):+5.1%}, paired diff={np.median(diffs):+5.1%} (Wilcoxon 2s p={pw:.3g})")

    # Check clm > 10.0 count (explains n=114 in retrofits.py vs n=115 without claim cap)
    d_eg21 = pair_cache[(2021, 2025, "eg")]
    n_clm_gt10 = sum(1 for pid, x in d_eg21.items() if x["group"] == "impl" and pid_info[pid]["sub_yr"] in sub2224 and x["clm"] > 10.0)
    print(f"    (Note: E+G 2021->2025 Impl with clm > 1000% [excluded in retrofits.py]: {n_clm_gt10})")

    print("\n  [1C] Submission-year & Level-2 audit-year splits (2021->2025 and 2023->2025):")
    for y0, y1, mode, tag in [(2021, 2025, "elec", "Elec 21->25"), (2021, 2025, "eg", "E+G 21->25"), (2023, 2025, "elec", "Elec 23->25"), (2023, 2025, "eg", "E+G 23->25")]:
        d = pair_cache[(y0, y1, mode)]
        c_v = [x["adj"] for x in d.values() if x["group"] == "ctrl"]
        print(f"  --- {tag} (n_c={len(c_v)}) ---")
        for sy in (2022, 2023, 2024):
            iv = [x["adj"] for pid, x in d.items() if x["group"] == "impl" and pid_info[pid]["sub_yr"] == sy]
            pv = [x["adj"] for pid, x in d.items() if x["group"] == "plan" and pid_info[pid]["sub_yr"] == sy]
            print(f"    Impl Sub={sy}: {summarize(iv, c_v, rng)}")
            print(f"    Plan Sub={sy}: {summarize(pv, c_v, rng)}")
        if y0 == 2021:
            l2_old = [x["adj"] for pid, x in d.items() if x["group"] == "impl" and pid_info[pid]["sub_yr"] in sub2224 and (pid_info[pid]["l2_yr"] or 9999) <= 2021]
            l2_new = [x["adj"] for pid, x in d.items() if x["group"] == "impl" and pid_info[pid]["sub_yr"] in sub2224 and 2022 <= (pid_info[pid]["l2_yr"] or 0) <= 2024]
            print(f"    Impl l2_yr<=2021: {summarize(l2_old, c_v, rng)}")
            print(f"    Impl l2_yr 22-24 : {summarize(l2_new, c_v, rng)}")

    # -------------------------------------------------------------------------
    # SECTION 2: ECM Category Decomposition & Building-Attribute Comparison
    # -------------------------------------------------------------------------
    print("\n" + "-" * 94)
    print("[2] ECM CATEGORY DECOMPOSITION & BUILDING-ATTRIBUTE COMPARISON (SUB 2022-2024)")
    print("-" * 94)
    print("  [2A] Property attributes (all LL84-linked, Sub 2022-2024 for Impl/Plan vs all Ctrl):")
    for grp, gname in [("impl", "Impl Sub22-24"), ("plan", "Plan Sub22-24"), ("ctrl", "Ctrl (all)")]:
        gs = [v for v in pid_info.values() if v["group"] == grp and (grp == "ctrl" or v["sub_yr"] in sub2224)]
        gfas = [v["gfa"] for v in gs if v["gfa"]]
        ybs = [v["year_built"] for v in gs if v["year_built"]]
        occs = [v["occupancy"] for v in gs if v["occupancy"] is not None]
        pts = Counter(v["ptype"] for v in gs)
        n = len(gs)
        mn_pct = sum(v["boro"] == "1" for v in gs) / max(n, 1)
        print(f"    {gname:14s} (n={n:4d}): MN={mn_pct:4.1%}  MF={pts['Multifamily Housing']/n:4.1%}  K12={pts['K-12 School']/n:4.1%}  Off={pts['Office']/n:4.1%}  "
              f"medGFA={np.median(gfas):,.0f}  medYrBuilt={np.median(ybs):.0f}  medOcc={np.median(occs):.0f}%")

    print("\n  [2B] Exclusive ECM category buckets (2021->2025, Sub 2022-2024):")
    for mode, mname in [("elec", "Elec 21->25"), ("eg", "E+G 21->25")]:
        d = pair_cache[(2021, 2025, mode)]
        c_v = [x["adj"] for x in d.values() if x["group"] == "ctrl"]
        print(f"  --- {mname} ---")
        for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
            for bk in ("elec_only", "therm_only", "both", "other"):
                vals = [x["adj"] for pid, x in d.items() if x["group"] == grp and pid_info[pid]["sub_yr"] in sub2224 and pid_info[pid]["bucket"] == bk]
                clms = [x["clm"] for pid, x in d.items() if x["group"] == grp and pid_info[pid]["sub_yr"] in sub2224 and pid_info[pid]["bucket"] == bk]
                if vals:
                    print(f"    {gn:4s} {bk:10s} (clm={np.median(clms):4.1%}): {summarize(vals, c_v, rng)}")
        # Also non-exclusive Lighting+Controls check on Elec
        if mode == "elec":
            for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
                lcv = [x["adj"] for pid, x in d.items() if x["group"] == grp and pid_info[pid]["sub_yr"] in sub2224
                       and any(("lighting" in c.lower() or "control" in c.lower()) for c in pid_info[pid]["cats"])]
                print(f"    {gn:4s} Light/Ctrl*          : {summarize(lcv, c_v, rng)}")

    # -------------------------------------------------------------------------
    # SECTION 3: Claimed-vs-Observed Calibration & Direct Impl vs Plan Test
    # -------------------------------------------------------------------------
    print("\n" + "-" * 94)
    print("[3] CLAIMED-SAVINGS CALIBRATION & DIRECT IMPLEMENTED vs PLANNED-ONLY COMPARISON")
    print("-" * 94)
    print("  [3A] Fuel-matched engineering claim vs peer-adjusted observed change (claim > 0, <= 50%):")
    for y0, y1, mode, tag in [(2021, 2025, "elec", "Elec 21->25"), (2018, 2025, "elec", "Elec 18->25"),
                              (2021, 2025, "eg", "E+G 21->25"), (2018, 2025, "eg", "E+G 18->25")]:
        d = pair_cache[(y0, y1, mode)]
        for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
            pts = [(x["clm"], x["adj"], x["ratio"]) for pid, x in d.items()
                   if x["group"] == grp and pid_info[pid]["sub_yr"] in sub2224 and 0.0 < x["clm"] <= 0.50]
            if len(pts) >= 5:
                xs, ys, rs = zip(*pts)
                sb = spearman_boot(xs, ys, rng)
                print(f"    {tag:11s} {gn:4s} (n={len(pts):2d}, medClm={np.median(xs):4.1%}, medObs={np.median(ys):+5.1%}): "
                      f"Spearman={sb[0]:+.3f} [{sb[2]:+.3f},{sb[3]:+.3f}] (p={sb[1]:.3g})  Pearson={sb[4]:+.3f} (p={sb[5]:.3g})  slope={sb[6]:+.2f}")
                pts_qa = [(c, y) for c, y, r in pts if (1.0 / 3.0) <= r <= 3.0]
                if len(pts_qa) < len(pts) and len(pts_qa) >= 5:
                    xq, yq = zip(*pts_qa)
                    rq, pq = stats.pearsonr(xq, yq)
                    slq, _ = np.polyfit(xq, yq, 1)
                    print(f"      (QA 3x excl {len(pts)-len(pts_qa)} outlier(s), n={len(pts_qa)}: Pearson={rq:+.3f} p={pq:.3g}, slope={slq:+.2f})")
            else:
                print(f"    {tag:11s} {gn:4s} (n={len(pts):2d}): too few")

    print("\n  [3B] Realization by claim bin (Strict Implemented, Sub 2022-2024, fuel-matched):")
    for mode, mname in [("elec", "Elec 21->25"), ("eg", "E+G 21->25")]:
        d = pair_cache[(2021, 2025, mode)]
        c_v = [x["adj"] for x in d.values() if x["group"] == "ctrl"]
        print(f"  --- {mname} ---")
        for blbl, lo, hi in [("clm = 0%", -1e-9, 1e-9), ("0% < clm < 5%", 1e-9, 0.05), ("5% <= clm <= 50%", 0.05, 0.50), ("clm > 50% (excl?)", 0.50, 100.0)]:
            bv = [x["adj"] for pid, x in d.items() if x["group"] == "impl" and pid_info[pid]["sub_yr"] in sub2224 and lo <= x["clm"] < (hi + (1e-9 if hi == 0.50 else 0.0))]
            if bv:
                print(f"    {blbl:18s}: {summarize(bv, c_v, rng)}")

    print("\n  [3C] Direct two-sample comparison: Planned-only minus Strict Implemented (Sub 2022-2024):")
    for y0, y1, mode, tag in [(2021, 2024, "elec", "Elec 21->24"), (2021, 2025, "elec", "Elec 21->25"),
                              (2021, 2025, "eg", "E+G 21->25"), (2018, 2025, "elec", "Elec 18->25"),
                              (2018, 2025, "eg", "E+G 18->25"), (2018, 2021, "elec", "Elec 18->21")]:
        d = pair_cache[(y0, y1, mode)]
        iv = np.array([x["adj"] for pid, x in d.items() if x["group"] == "impl" and pid_info[pid]["sub_yr"] in sub2224])
        pv = np.array([x["adj"] for pid, x in d.items() if x["group"] == "plan" and pid_info[pid]["sub_yr"] in sub2224])
        db = np.median(rng.choice(pv, (4000, len(pv)), replace=True), axis=1) - np.median(rng.choice(iv, (4000, len(iv)), replace=True), axis=1)
        lo, hi = np.quantile(db, [0.025, 0.975])
        mp = float(stats.mannwhitneyu(pv, iv, alternative="two-sided").pvalue)
        print(f"    {tag:11s}: Plan(n={len(pv):2d})={np.median(pv):+5.1%} - Impl(n={len(iv):3d})={np.median(iv):+5.1%} "
              f"= {np.median(pv)-np.median(iv):+5.1%} [{lo:+5.1%},{hi:+5.1%}]  (MWU 2s p={mp:.3g})")

    # -------------------------------------------------------------------------
    # SECTION 4: Pure Packages, 2023->2025 E+G Screened, Covariate Matching & Estimator Fragility
    # -------------------------------------------------------------------------
    print("\n" + "-" * 94)
    print("[4] SENSITIVITY: 2023->2025 E+G SCREENED, PURE PACKAGES, 1:1 MATCHING & ESTIMATOR AUDIT")
    print("-" * 94)
    print("  [4A] 2023->2025 Dual-Fuel (Elec+Gas) Screened (DOF-adj CV<=15%, |Nov-Dec|<=10%):")
    d_eg2325_s = get_adj_pair(pid_info, panel, wx_cache, hygiene, 2023, 2025, mode="eg", scr=True)
    c_eg2325_s = [x["adj"] for x in d_eg2325_s.values() if x["group"] == "ctrl"]
    print(f"    n_c={len(c_eg2325_s)}")
    for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
        for slbl, syrs in [("Sub 2024", {2024}), ("Sub 2022-23", {2022, 2023})]:
            vv = [x["adj"] for pid, x in d_eg2325_s.items() if x["group"] == grp and pid_info[pid]["sub_yr"] in syrs]
            print(f"    {gn:4s} {slbl:11s}: {summarize(vv, c_eg2325_s, rng)}")

    print("\n  [4B] Pure-package sensitivity (excluding any property with a mixed-status package):")
    for y0, y1, mode, tag in [(2021, 2025, "elec", "Elec 21->25"), (2021, 2025, "eg", "E+G 21->25")]:
        d = pair_cache[(y0, y1, mode)]
        c_v = [x["adj"] for x in d.values() if x["group"] == "ctrl"]
        ip = [x["adj"] for pid, x in d.items() if pid in pure_impl_pids and pid_info[pid]["sub_yr"] in sub2224]
        pp = [x["adj"] for pid, x in d.items() if pid in pure_plan_pids and pid_info[pid]["sub_yr"] in sub2224]
        print(f"    {tag:11s} Pure Impl: {summarize(ip, c_v, rng)}")
        print(f"    {tag:11s} Pure Plan: {summarize(pp, c_v, rng)}")
    # MF E+G pure impl
    d_eg = pair_cache[(2021, 2025, "eg")]
    c_mf = [x["adj"] for x in d_eg.values() if x["group"] == "ctrl" and x["ptype"] == "Multifamily Housing"]
    i_mf_pure = [x["adj"] for pid, x in d_eg.items() if pid in pure_impl_pids and pid_info[pid]["sub_yr"] in sub2224 and x["ptype"] == "Multifamily Housing"]
    print(f"    MF E+G 21->25 Pure: {summarize(i_mf_pure, c_mf, rng)}")

    print("\n  [4C] 1:1 Nearest-Neighbor Matching (exact ptype + boro [fallback ptype], std log-GFA, year_built, log-pre_use):")
    for y0, y1, mode, pt_filt, tag in [
        (2021, 2025, "elec", None, "ALL Elec 21->25"),
        (2021, 2025, "eg", None, "ALL E+G  21->25"),
        (2021, 2025, "eg", "Multifamily Housing", "MF  E+G  21->25"),
    ]:
        d = pair_cache[(y0, y1, mode)]
        ctrls_m = [p for p, x in d.items() if x["group"] == "ctrl" and (not pt_filt or x["ptype"] == pt_filt) and pid_info[p]["gfa"] and pid_info[p]["year_built"]]
        def feat(p):
            return np.array([math.log(pid_info[p]["gfa"]), float(pid_info[p]["year_built"]), math.log(d[p]["pre_sum"])])
        Fc = np.array([feat(p) for p in ctrls_m])
        mu, sd = Fc.mean(0), Fc.std(0) + 1e-12
        for grp, gn in [("impl", "Impl"), ("plan", "Plan")]:
            trts_m = [p for p, x in d.items() if x["group"] == grp and pid_info[p]["sub_yr"] in sub2224
                      and (not pt_filt or x["ptype"] == pt_filt) and pid_info[p]["gfa"] and pid_info[p]["year_built"]]
            used = set()
            pairs = []
            exact_boro_hits = 0
            for tp in trts_m:
                ft = (feat(tp) - mu) / sd
                # Candidate pool: exact ptype + exact boro first, fallback exact ptype, fallback any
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
                    exact_boro_hits += 1
            if len(pairs) < 5:
                continue
            p_diff = np.array([d[tp]["sav"] - d[cp]["sav"] for tp, cp in pairs])
            mb = np.median(rng.choice(p_diff, (4000, len(p_diff)), replace=True), axis=1)
            lo, hi = np.quantile(mb, [0.025, 0.975])
            w_gt = float(stats.wilcoxon(p_diff, alternative="greater").pvalue)
            w_2s = float(stats.wilcoxon(p_diff, alternative="two-sided").pvalue)
            # Pre vs post SMDs
            t_all = [x[0] for x in pairs]
            c_m = [x[1] for x in pairs]
            smd_pre = [smd([math.log(pid_info[p]["gfa"]) for p in t_all], [math.log(pid_info[p]["gfa"]) for p in ctrls_m]),
                       smd([pid_info[p]["year_built"] for p in t_all], [pid_info[p]["year_built"] for p in ctrls_m]),
                       smd([math.log(d[p]["pre_sum"]) for p in t_all], [math.log(d[p]["pre_sum"]) for p in ctrls_m])]
            smd_post = [smd([math.log(pid_info[p]["gfa"]) for p in t_all], [math.log(pid_info[p]["gfa"]) for p in c_m]),
                        smd([pid_info[p]["year_built"] for p in t_all], [pid_info[p]["year_built"] for p in c_m]),
                        smd([math.log(d[p]["pre_sum"]) for p in t_all], [math.log(d[p]["pre_sum"]) for p in c_m])]
            print(f"    {tag:15s} {gn:4s} (pairs={len(pairs):3d}, exactBoro={exact_boro_hits}/{len(pairs)}): "
                  f"paired med={np.median(p_diff):+5.1%} [{lo:+5.1%},{hi:+5.1%}]  W p(>0)={w_gt:.3g} p(2s)={w_2s:.3g}")
            print(f"      SMD (logGFA, yrBuilt, logPre) pre={[round(x,2) for x in smd_pre]} -> post={[round(x,2) for x in smd_post]}")

    print("\n  [4D] Real-cohort portfolio estimator fragility (raw ratio mean vs QA(3x) mean vs 5% trimmed mean vs median):")
    for y0, y1, mode, tag in [(2021, 2025, "elec", "ALL Elec 21->25"), (2021, 2025, "eg", "ALL E+G 21->25")]:
        d = pair_cache[(y0, y1, mode)]
        for grp, gn in [("impl", "Impl"), ("plan", "Plan"), ("ctrl", "Ctrl")]:
            rs = np.array([x["ratio"] for pid, x in d.items() if x["group"] == grp and (grp == "ctrl" or pid_info[pid]["sub_yr"] in sub2224)])
            sv = 1.0 - rs
            qa = (rs <= 3.0) & (rs >= 1.0 / 3.0)
            n_ext = int((~qa).sum())
            raw_m = float(1.0 - rs.mean())
            qa_m = float(1.0 - rs[qa].mean())
            tr_m = float(stats.trim_mean(sv, 0.05))
            med = float(np.median(sv))
            print(f"    {tag:15s} {gn:4s} (n={len(rs):3d}, min={rs.min():.2f}x, max={rs.max():.1f}x, ext={n_ext}): "
                  f"rawMean={raw_m:+6.1%}  QA3xMean={qa_m:+5.1%}  trim5%={tr_m:+5.1%}  median={med:+5.1%}")

    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
