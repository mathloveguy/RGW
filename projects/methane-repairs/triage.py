"""Flux-weighted persistence, cross-sector positive control, and multi-pass triage on Carbon Mapper Tanager passes.

Extends recurrence.py across the exact seven U.S. basin boxes in REFLIGHT.md (Permian,
San Joaquin Valley, Eagle Ford, Haynesville, Anadarko, Appalachia, Denver-Julesburg) using
the same Carbon Mapper public STAC scene and plume collections (Data by Carbon Mapper,
non-commercial terms). Prints aggregate statistics only; no coordinates or facility names.

Five tests answering open questions in REFLIGHT.md:
  1. Cross-sector positive control: compares Oil & Gas (1B2) against Coal Mining (1B1a),
     Landfills/Waste (6A) and Livestock (4B) on identical Tanager scenes, cloud rule and
     150 m grouping, testing whether low Oil & Gas recurrence is physical intermittency
     rather than satellite detection failure.
  2. Emission-rate and POD50-SNR stratification (1B2): tests whether >=1,000 kg/h
     super-emitters or plumes >=4x next-pass POD50 persist more often than smaller plumes.
  3. Multi-pass triage & flux share (1B2): measures next-pass recurrence and single-pass
     Bayes factor 1/(1-r) after 1st, 2nd, 3rd and 4th+ clear-pass detections, plus the
     share of initial and cumulative plume-day methane flux carried by single-pass vs
     intermittent vs persistent (>=50%) sources.
  4. Empirical multi-pass nondetection check: measures directly how often a source still
     emits on a later clear pass after 1, 2 or 3 consecutive quiet clear passes (testing
     the independence caveat in REFLIGHT.md without assuming geometric compounding).
  5. Two-component survival curve fit r(dt) = p_pers + p_trans * exp(-dt / tau) by
     exact binomial MLE across inter-pass gaps (1-3, 4-7, 8-14, 15-30, 31-60, >60 d),
     with LRT against a constant rate and radius/cloud/end-date sensitivities.

Run from the repository root with downloaded STAC JSONs (see REFLIGHT.md):
    python3 projects/methane-repairs/triage.py /tmp/obs/carbonmapper
"""
import argparse
import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.stats import fisher_exact

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recurrence as rec  # noqa: E402

BASINS = ("permian", "sjv", "eagle_ford", "haynesville", "anadarko", "appalachia", "dj")


def load_basin_sector(data_dir, basin, sector, radius=150.0, cloud_below=25.0,
                      last_first=date(2026, 8, 31), end=date(2026, 11, 11)):
    pf = rec.latest(json.loads((data_dir / f"{basin}_plumes.json").read_text())["features"])
    sf = rec.latest(json.loads((data_dir / f"{basin}_scenes.json").read_text())["features"])
    plumes = []
    for f in pf:
        p = f["properties"]
        if (str(p.get("platform", "")).startswith("tan")
                and p.get("cm:plume:sector") == sector
                and rec.day(p) <= end):
            plumes.append((
                rec.day(p),
                p["cm:plume_latitude"],
                p["cm:plume_longitude"],
                float(p.get("cm:emission") or 0.0),
            ))
    if not plumes:
        return []
    plumes.sort()
    sources = []
    for d, lat, lon, q in plumes:
        near = [(rec.metres((lat, lon), s[0]), i) for i, s in enumerate(sources)]
        near = [x for x in near if x[0] <= radius]
        if not near:
            sources.append([(lat, lon), set(), {}])
            near = [(0.0, len(sources) - 1)]
        s = sources[min(near)[1]]
        s[1].add(d)
        s[2][d] = max(q, s[2].get(d, 0.0))

    scenes = []
    for f in sf:
        p = f["properties"]
        if not str(p.get("platform", "")).startswith("tan") or rec.day(p) > end:
            continue
        rs = rec.rings(f["geometry"])
        if not rs:
            continue
        xs = [x for r in rs for x, _ in r]
        ys = [y for r in rs for _, y in r]
        cl = p.get("cm:scene:cloud_cover_pct")
        pod = (p.get("cm:pod") or {}).get("0.5")
        scenes.append((rec.day(p), 100.0 if cl is None else float(cl), pod, rs,
                       (min(xs), min(ys), max(xs), max(ys))))

    out = []
    for (lat, lon), det, em in sources:
        best, pod = {}, {}
        for d, cl, p50, rs, (x0, y0, x1, y1) in scenes:
            if x0 <= lon <= x1 and y0 <= lat <= y1 and any(rec.inside(lon, lat, r) for r in rs):
                if cl < best.get(d, 101.0):
                    best[d], pod[d] = cl, p50
        d0 = min(det)
        clear_days = sorted(d for d, c in best.items() if c < cloud_below)
        clear_set = set(clear_days)
        det_clear = sorted(d for d in det if d in clear_set)
        if d0 <= last_first:
            later = [d for d in clear_days if d > d0]
            out.append(dict(
                basin=basin, sector=sector, d0=d0,
                det=sorted(det), det_set=set(det),
                det_clear=det_clear, em=em,
                clear=clear_days, later=later, pod=pod,
            ))
    return out


def load_all(data_dir, sector, **kw):
    rows = []
    for b in BASINS:
        rows.extend(load_basin_sector(data_dir, b, sector, **kw))
    return rows


def fit_survival_mle(gaps, hits):
    """Exact binomial MLE comparing constrained (r(0)=1) vs free-intercept r(dt) = p_pers + A*exp(-dt/tau)."""
    gaps = np.asarray(gaps, float)
    hits = np.asarray(hits, float)
    p_const = float(np.mean(hits))
    ll_const = float(np.sum(hits * math.log(max(p_const, 1e-12)) + (1.0 - hits) * math.log(max(1.0 - p_const, 1e-12))))

    def nll2(params):
        p_pers, log_tau = params
        if not (0.0 <= p_pers <= 0.999) or not (-4.0 <= log_tau <= 6.5):
            return 1e12
        tau = math.exp(log_tau)
        prob = np.clip(p_pers + (1.0 - p_pers) * np.exp(-gaps / tau), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(hits * np.log(prob) + (1.0 - hits) * np.log(1.0 - prob)))

    b2 = None
    for p0 in (0.05, 0.12, 0.20):
        for t0 in (0.5, 2.0, 7.0, 20.0):
            res = minimize(nll2, [p0, math.log(t0)], method="Nelder-Mead")
            if b2 is None or res.fun < b2.fun:
                b2 = res
    p2, tau2, lrt2 = float(b2.x[0]), math.exp(float(b2.x[1])), 2.0 * (-b2.fun - ll_const)

    def nll3(params):
        p_pers, A, log_tau = params
        if not (0.0 <= p_pers <= 0.99 and 0.0 <= A <= 1.0 - p_pers and -2.0 <= log_tau <= 7.0):
            return 1e12
        tau = math.exp(log_tau)
        prob = np.clip(p_pers + A * np.exp(-gaps / tau), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(hits * np.log(prob) + (1.0 - hits) * np.log(1.0 - prob)))

    b3 = None
    for p0 in (0.0, 0.08, 0.14):
        for A0 in (0.10, 0.20, 0.40):
            for t0 in (3.0, 20.0, 150.0):
                res = minimize(nll3, [p0, A0, math.log(t0)], method="Nelder-Mead")
                if b3 is None or res.fun < b3.fun:
                    b3 = res
    p3, A3, tau3, lrt3 = float(b3.x[0]), float(b3.x[1]), math.exp(float(b3.x[2])), 2.0 * (-b3.fun - ll_const)
    return (p2, tau2, lrt2), (p3, A3, tau3, lrt3)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data_dir", help="directory with <basin>_scenes.json and <basin>_plumes.json")
    args = ap.parse_args()
    data_dir = Path(args.data_dir)

    print("=== 1. Cross-Sector Positive Control (Exact 7 U.S. Basins from REFLIGHT.md, <=2026-11-11) ===")
    og_all = load_all(data_dir, "1B2")
    og_wp = [s for s in og_all if s["later"]]
    # Verify exact basin counts match REFLIGHT.md (700 Permian, 42 SJV, 180 five other basins)
    n_perm = sum(s["basin"] == "permian" for s in og_wp)
    n_sjv = sum(s["basin"] == "sjv" for s in og_wp)
    n_oth = len(og_wp) - n_perm - n_sjv
    assert (n_perm, n_sjv, n_oth) == (700, 42, 180), (n_perm, n_sjv, n_oth)
    print(f"  [Reproduced REFLIGHT.md 1B2 counts: Permian={n_perm}, SJV={n_sjv}, Five-other={n_oth}, Total={len(og_wp)}]")

    og_nxt = sum(s["later"][0] in s["det_set"] for s in og_wp)
    og_n = len(og_wp)
    for code, lbl in (("1B2", "Oil & Gas (1B2)"), ("1B1a", "Coal Mining (1B1a)"),
                      ("6A", "Landfills/Waste (6A)"), ("4B", "Livestock (4B)")):
        rows = [s for s in load_all(data_dir, code) if s["later"]]
        n = len(rows)
        nxt = sum(s["later"][0] in s["det_set"] for s in rows)
        any_l = sum(any(d in s["det_set"] for d in s["later"]) for s in rows)
        hits = sum(sum(d in s["det_set"] for d in s["later"]) for s in rows)
        tot = sum(len(s["later"]) for s in rows)
        sub3 = [s for s in rows if len(s["later"]) >= 3]
        p50s = sum(sum(d in s["det_set"] for d in s["later"]) / len(s["later"]) >= 0.5 for s in sub3)
        med_q = float(np.median([s["em"][s["d0"]] for s in rows])) if rows else 0.0
        pods = [s["pod"][s["later"][0]] for s in rows if s["pod"].get(s["later"][0])]
        med_p = float(np.median(pods)) if pods else 0.0
        r = nxt / max(1, n)
        bf = 1.0 / (1.0 - r) if r < 1.0 else float("inf")
        pval = fisher_exact([[nxt, n - nxt], [og_nxt, og_n - og_nxt]])[1] if code != "1B2" else 1.0
        pstr = f"p={pval:.2e}" if code != "1B2" else "ref      "
        print(f"  {lbl:20s}: n={n:3d} | med q0={med_q:4.0f}, POD50={med_p:3.0f} | "
              f"next={nxt:3d}/{n:3d} ({100*r:4.1f}%, BF<={bf:4.2f}x, {pstr}) | "
              f"any={any_l:3d}/{n:3d} ({100*any_l/n:4.1f}%) | all={hits:3d}/{tot:4d} ({100*hits/tot:4.1f}%) | "
              f">=50%={p50s}/{len(sub3)}")

    print("\n=== 2. Oil & Gas (1B2, n=922): Emission-Rate & Next-Pass POD50 SNR Stratification ===")
    tot_q0_922 = sum(s["em"][s["d0"]] for s in og_wp)
    for lo, hi in ((0, 250), (250, 500), (500, 1000), (1000, 1e9)):
        sub = [s for s in og_wp if lo <= s["em"][s["d0"]] < hi]
        nxt = sum(s["later"][0] in s["det_set"] for s in sub)
        any_l = sum(any(d in s["det_set"] for d in s["later"]) for s in sub)
        q_sum = sum(s["em"][s["d0"]] for s in sub)
        print(f"  q0 [{lo:4.0f}, {hi if hi < 1e8 else 9999:4.0f}) kg/h: n={len(sub):3d} ({100*q_sum/tot_q0_922:4.1f}% of q0 flux) | "
              f"next={nxt:2d}/{len(sub):3d} ({100*nxt/len(sub):4.1f}%) | any later={any_l:2d}/{len(sub):3d} ({100*any_l/len(sub):4.1f}%)")
    # Fisher test >=1000 vs <1000 kg/h
    hi_s = [s for s in og_wp if s["em"][s["d0"]] >= 1000]
    lo_s = [s for s in og_wp if s["em"][s["d0"]] < 1000]
    hi_h = sum(s["later"][0] in s["det_set"] for s in hi_s)
    lo_h = sum(s["later"][0] in s["det_set"] for s in lo_s)
    print(f"  Fisher >=1,000 vs <1,000 kg/h: {hi_h}/{len(hi_s)} ({100*hi_h/len(hi_s):.1f}%) vs "
          f"{lo_h}/{len(lo_s)} ({100*lo_h/len(lo_s):.1f}%), two-sided p={fisher_exact([[hi_h, len(hi_s)-hi_h], [lo_h, len(lo_s)-lo_h]])[1]:.3f}")

    print("  By SNR = q0 / next-pass POD50:")
    for lo, hi in ((0, 1.0), (1.0, 2.0), (2.0, 4.0), (4.0, 1e9)):
        sub = [s for s in og_wp if (p50 := s["pod"].get(s["later"][0])) and p50 > 0 and lo <= s["em"][s["d0"]] / p50 < hi]
        nxt = sum(s["later"][0] in s["det_set"] for s in sub)
        any_l = sum(any(d in s["det_set"] for d in s["later"]) for s in sub)
        print(f"    q0/POD50 [{lo:3.1f}, {hi if hi < 1e8 else 99:4.1f}): n={len(sub):3d} | "
              f"next={nxt:2d}/{len(sub):3d} ({100*nxt/len(sub):4.1f}%) | any later={any_l:2d}/{len(sub):3d} ({100*any_l/len(sub):4.1f}%)")

    print("\n=== 3. Multi-Pass Triage & Flux Share (Oil & Gas 1B2, All 7 Basins) ===")
    # Strictly count detections that fall on clear passes (or all detections up to last_first)
    for k_lo, k_hi, lbl in ((1, 1, "1st detection"), (2, 2, "2nd detection"),
                            (3, 3, "3rd detection"), (4, 99, "4th+ detection")):
        hits = n = 0
        qs = []
        for s in og_all:
            # Order all detection days <= 2026-11-11; score those <= 2026-08-31 with a later clear pass
            for idx, d in enumerate(s["det"], 1):
                if k_lo <= idx <= k_hi and d <= date(2026, 8, 31):
                    nxt = [x for x in s["clear"] if x > d]
                    if nxt:
                        n += 1
                        hits += int(nxt[0] in s["det_set"])
                        qs.append(s["em"][d])
        r = hits / max(1, n)
        bf = 1.0 / (1.0 - r) if r < 1.0 else float("inf")
        print(f"  After {lbl:14s}: next clear pass={hits:3d}/{n:3d} ({100*r:4.1f}%) | "
              f"max 1-pass BF={bf:4.2f}x | med q={np.median(qs):.0f} kg/h")
    # Also check strictly clear-pass 2nd detections (excluding cloudy-pass 2nd detections)
    c2_hits = c2_n = 0
    for s in og_all:
        cdets = [d for d in s["det"] if d in set(s["clear"])]
        if len(cdets) >= 2 and cdets[1] <= date(2026, 8, 31):
            nxt = [x for x in s["clear"] if x > cdets[1]]
            if nxt:
                c2_n += 1
                c2_hits += int(nxt[0] in s["det_set"])
    print(f"  After 2nd CLEAR det   : next clear pass={c2_hits:3d}/{c2_n:3d} ({100*c2_hits/max(1,c2_n):4.1f}%)")

    # Consistent flux-weighted breakdown on sources with >=3 later clear passes (n=423)
    # Separate discovery-pass-included flux from unbiased post-d0 clear-pass flux!
    sub3 = [s for s in og_wp if len(s["later"]) >= 3]
    def clear_flux(s):
        return s["em"][s["d0"]] + sum(s["em"][d] for d in s["later"] if d in s["det_set"])
    def post_d0_flux(s):
        return sum(s["em"][d] for d in s["later"] if d in s["det_set"])
    tot_q0_3 = sum(s["em"][s["d0"]] for s in sub3)
    tot_cf_3 = sum(clear_flux(s) for s in sub3)
    tot_pf_3 = sum(post_d0_flux(s) for s in sub3)
    print(f"  Flux breakdown across n={len(sub3)} Oil & Gas sources with >=3 later clear passes (clear-pass basis):")
    for lbl, pred in (
        ("0 later clear plumes (0%)", lambda s: sum(d in s["det_set"] for d in s["later"]) == 0),
        ("Intermittent (0 < r < 50%)", lambda s: 0 < sum(d in s["det_set"] for d in s["later"]) / len(s["later"]) < 0.5),
        ("Persistent (r >= 50%)", lambda s: sum(d in s["det_set"] for d in s["later"]) / len(s["later"]) >= 0.5),
        ("Any later clear plume (r>0)", lambda s: any(d in s["det_set"] for d in s["later"])),
    ):
        g = [s for s in sub3 if pred(s)]
        q0_sh = 100.0 * sum(s["em"][s["d0"]] for s in g) / tot_q0_3
        cf_sh = 100.0 * sum(clear_flux(s) for s in g) / tot_cf_3
        pf_sh = 100.0 * sum(post_d0_flux(s) for s in g) / tot_pf_3
        print(f"    {lbl:28s}: {len(g):3d}/{len(sub3)} ({100*len(g)/len(sub3):4.1f}%) | "
              f"q0={q0_sh:4.1f}% | d0+later={cf_sh:4.1f}% | post-d0 only={pf_sh:5.1f}%")

    print("\n=== 4. Empirical Multi-Pass Nondetection Check (Testing Independence After k Quiet Clear Passes) ===")
    # For sources with >= k+1 later clear passes: conditioned on seeing NO plume on the first k consecutive
    # clear passes after a detection (either 1st detection OR 2nd+ repeat detection), how often does a plume
    # STILL appear on the (k+1)-th pass OR on ANY remaining later clear pass?
    for cohort, min_det_idx in (("After 1st detection (all 1B2)", 1), ("After 2nd+ detection (repeat 1B2)", 2)):
        print(f"  {cohort}:")
        for k_quiet in (0, 1, 2, 3):
            elig = hit_next = hit_any = 0
            for s in og_all:
                for idx, d in enumerate(s["det"], 1):
                    if (min_det_idx == 1 and idx != 1) or (min_det_idx == 2 and idx < 2):
                        continue
                    if d > date(2026, 8, 31):
                        continue
                    lp = [x for x in s["clear"] if x > d]
                    if len(lp) <= k_quiet:
                        continue
                    if all(x not in s["det_set"] for x in lp[:k_quiet]):
                        elig += 1
                        hit_next += int(lp[k_quiet] in s["det_set"])
                        hit_any += int(any(x in s["det_set"] for x in lp[k_quiet:]))
            print(f"    After {k_quiet} consecutive quiet clear passes: n={elig:3d} | "
                  f"plume on pass {k_quiet+1}: {hit_next:3d}/{elig:3d} ({100*hit_next/max(1,elig):4.1f}%) | "
                  f"plume on ANY later pass: {hit_any:3d}/{elig:3d} ({100*hit_any/max(1,elig):4.1f}%)")
    # Compute empirical multi-pass Bayes factors on BOTH:
    # (a) Unbiased still-active repeat cohort (post-d2 sources with >=4 later clear passes that emit on pass 4+,
    #     so passes 1-3 are completely unconditioned and stopped 2-pass events are excluded), and
    # (b) Fixed uncensored all-repeat cohort (>=3 later clear passes post-d2, incl. sources that stopped after d2).
    rep_srcs = [s for s in og_all if len(s["det"]) >= 2 and s["det"][1] <= date(2026, 8, 31)]
    active_4p = [s for s in rep_srcs
                 if len([x for x in s["clear"] if x > s["det"][1]]) >= 4
                 and any(x in s["det_set"] for x in [x for x in s["clear"] if x > s["det"][1]][3:])]
    print(f"  Unbiased still-active repeat cohort (emit again on pass 4+ post-d2, n={len(active_4p)}):")
    for k_q in (1, 2, 3):
        n_q = sum(all(x not in s["det_set"] for x in [x for x in s["clear"] if x > s["det"][1]][:k_q]) for s in active_4p)
        pq = n_q / max(1, len(active_4p))
        print(f"    {k_q} consecutive quiet clear passes: {n_q:3d}/{len(active_4p):3d} ({100*pq:4.1f}%) -> empirical max BF = {1.0/max(pq,1e-9):4.2f}x")
    uncens_3 = [s for s in rep_srcs if len([x for x in s["clear"] if x > s["det"][1]]) >= 3]
    q3_4th = [s for s in uncens_3 if all(x not in s["det_set"] for x in [x for x in s["clear"] if x > s["det"][1]][:3])
              and len([x for x in s["clear"] if x > s["det"][1]]) >= 4]
    reemit_u = sum(any(x in s["det_set"] for x in [x for x in s["clear"] if x > s["det"][1]][3:]) for s in q3_4th)
    print(f"  All 2+-det sources fixed uncensored cohort (>=3 clear passes post-d2, incl. stopped events, n={len(uncens_3)}):")
    for k_q in (1, 2, 3):
        n_q = sum(all(x not in s["det_set"] for x in [x for x in s["clear"] if x > s["det"][1]][:k_q]) for s in uncens_3)
        pq = n_q / max(1, len(uncens_3))
        print(f"    {k_q} consecutive quiet clear passes: {n_q:3d}/{len(uncens_3):3d} ({100*pq:4.1f}%) -> upper-bound quiet rate (BF <= {1.0/max(pq,1e-9):4.2f}x)")
    print(f"    Unique post-d2 sources quiet x3 that re-emit on pass 4+: {reemit_u}/{len(q3_4th)} ({100*reemit_u/max(1,len(q3_4th)):.1f}%)")

    print("\n=== 5. Inter-Pass Survival Curve & Two-Component Binomial MLE (All 7 Basins 1B2) ===")
    bins = ((1, 3), (4, 7), (8, 14), (15, 30), (31, 60), (61, 9999))
    for mode, first_only in (("First detection only (n=922)", True), ("All detection days", False)):
        gaps, hits = [], []
        tally = {b: [0, 0] for b in bins}
        for s in og_all:
            for idx, d in enumerate(s["det"], 1):
                if first_only and idx != 1:
                    continue
                if d > date(2026, 8, 31):
                    continue
                nxt = [x for x in s["clear"] if x > d]
                if not nxt:
                    continue
                g = (nxt[0] - d).days
                h = int(nxt[0] in s["det_set"])
                gaps.append(g)
                hits.append(h)
                b = next(b for b in bins if b[0] <= g <= b[1])
                tally[b][0] += h
                tally[b][1] += 1
        (p2, tau2, lrt2), (p3, A3, tau3, lrt3) = fit_survival_mle(gaps, hits)
        h_wk = sum(h for g, h in zip(gaps, hits) if g <= 7)
        n_wk = sum(1 for g in gaps if g <= 7)
        h_lt = sum(h for g, h in zip(gaps, hits) if g > 7)
        n_lt = sum(1 for g in gaps if g > 7)
        p_wk = fisher_exact([[h_wk, n_wk - h_wk], [h_lt, n_lt - h_lt]])[1]
        print(f"  {mode}:")
        print("    Gap bins: " + ", ".join(
            f"{lo}-{hi if hi < 9999 else '+'}d: {h}/{n} ({100*h/max(1,n):.1f}%)" for (lo, hi), (h, n) in tally.items()
        ))
        print(f"    1-7 d vs >=8 d: {h_wk}/{n_wk} ({100*h_wk/max(1,n_wk):.1f}%) vs "
              f"{h_lt}/{n_lt} ({100*h_lt/max(1,n_lt):.1f}%), two-sided Fisher p={p_wk:.4f}")
        print(f"    Constrained MLE (r(0)=1): p_pers={100*p2:.1f}%, tau={tau2:.2f} d, LRT vs flat={lrt2:.2f}")
        print(f"    Free-intercept MLE (sub-day drop): r(0+)={100*(p3+A3):.1f}% (p_pers={100*p3:.1f}%, A={100*A3:.1f}%), "
              f"tau={tau3:.0f} d, LRT vs flat={lrt3:.2f} (beats r(0)=1 by dLRT={lrt3-lrt2:+.2f})")

    print("\n=== 6. Sensitivity Checks (50 m / 300 m radius, cloud < 26%, end = 2026-12-15) ===")
    for lbl, kw in (
        ("Base (150 m, cloud<25%, end 2026-11-11)", dict(radius=150.0, cloud_below=25.0, end=date(2026, 11, 11))),
        ("Tight radius (50 m)", dict(radius=50.0, cloud_below=25.0, end=date(2026, 11, 11))),
        ("Wide radius (300 m)", dict(radius=300.0, cloud_below=25.0, end=date(2026, 11, 11))),
        ("Cloud < 26%", dict(radius=150.0, cloud_below=26.0, end=date(2026, 11, 11))),
        ("Extended end 2026-12-15 (last_first 2026-09-30)", dict(radius=150.0, cloud_below=25.0, last_first=date(2026, 9, 30), end=date(2026, 12, 15))),
    ):
        og = [s for s in load_all(data_dir, "1B2", **kw) if s["later"]]
        coal = [s for s in load_all(data_dir, "1B1a", **kw) if s["later"]]
        lf = [s for s in load_all(data_dir, "6A", **kw) if s["later"]]
        r_og = sum(s["later"][0] in s["det_set"] for s in og) / max(1, len(og))
        r_co = sum(s["later"][0] in s["det_set"] for s in coal) / max(1, len(coal))
        r_lf = sum(s["later"][0] in s["det_set"] for s in lf) / max(1, len(lf))
        print(f"  {lbl:48s}: 1B2={100*r_og:4.1f}% (n={len(og):3d}) | 1B1a={100*r_co:4.1f}% (n={len(coal):2d}) | 6A={100*r_lf:4.1f}% (n={len(lf):2d})")


if __name__ == "__main__":
    main()
