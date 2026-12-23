#!/usr/bin/env python3
"""Direct catalog re-derivation of DURATION.md §6, Lemma 1 extensions, and pre-2027 baselines.

Extends duration.py and recurrence.py on the 7 U.S. Tanager STAC basin caches
(<basin>_scenes.json and <basin>_plumes.json, l2b/l4a-ch4-mfa-v3..v3g, cloud < 25%,
d0 <= 2026-08-31, end <= 2026-11-11 — matching REFLIGHT.md and triage.py).

Sections:
  0. Reproduce REFLIGHT.md / triage.py 1B2 counts & Permian next-clear-pass rates.
  1. First-detection & all-detection gap bins (<=7, 8-21, 22-60, >60 d) with exact 95%
     Clopper-Pearson intervals and 45-day caps under an assumed public match floor and a coal scenario.
  2. POD50-restricted (q0 >= POD50_next, >= 2x, >= 4x) & flux-weighted Lemma 1 (including
     q_next / q0 persistence and bootstrap 95% CIs) vs CARB's 20-yr (11.7-14.7 d) and
     100-yr (33.1-42.3 d) implied durations.
  3. Plume-drift / grouping-radius curve (50, 100, 150, 300, 500, 1000, 2000 m) with
     5 km shifted negative controls AND annular hit-density excess (0-50 .. 2000-5000 m)
     as diagnostics. See SHIFTED_CONTROL.md for matched footprints and overlap.
  4. Pre-2027 notice-program baseline table (CO Denver-Julesburg, NM Permian vs TX Permian,
     CA SJV, Eagle Ford, Haynesville, Anadarko, Appalachia) plus 80%-power sample-size
     requirements for detecting a 50% relative drop in recurrence in 2027.

Standard library only; outputs aggregate statistics only (zero coordinates or IDs).
Data by Carbon Mapper (non-commercial terms).
"""

import argparse
import json
import math
import random
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import duration as dur  # noqa: E402
import recurrence as rec  # noqa: E402

BASINS = ("permian", "sjv", "eagle_ford", "haynesville", "anadarko", "appalachia", "dj")
NM_BOX = (-104.6, 32.0, -103.064, 33.2)  # REFLIGHT.md#reproduce exact NM split
GAP_BINS = [("<=7 d", 0, 7), ("8-21 d", 8, 21), ("22-60 d", 22, 60), (">60 d", 61, 100000)]
RADII = (50, 100, 150, 300, 500, 1000, 2000)
ANNULI = [(0, 50), (50, 150), (150, 300), (300, 500), (500, 1000), (1000, 2000), (2000, 5000)]


def in_box(lat: float, lon: float, box) -> bool:
    w, s, e, n = box
    return w <= lon <= e and s <= lat <= n


def load_basin(data_dir: Path, basin: str, sector: str = "1B2", end: date = date(2026, 11, 11)):
    pf = rec.latest(json.loads((data_dir / f"{basin}_plumes.json").read_text())["features"])
    sf = rec.latest(json.loads((data_dir / f"{basin}_scenes.json").read_text())["features"])
    plumes = []
    for f in pf:
        p = f["properties"]
        if (str(p.get("platform", "")).startswith("tan")
                and p.get("cm:plume:sector") == sector
                and rec.day(p) <= end):
            q = p.get("cm:emission")
            plumes.append((
                rec.day(p),
                float(p["cm:plume_latitude"]),
                float(p["cm:plume_longitude"]),
                float(q) if q is not None else 0.0,
            ))
    plumes.sort()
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
        scenes.append((
            rec.day(p),
            100.0 if cl is None else float(cl),
            float(pod) if pod is not None else None,
            rs,
            (min(xs), min(ys), max(xs), max(ys)),
        ))
    return plumes, scenes


def cluster_and_score(plumes, scenes, radius_m: float = 150.0, cloud_below: float = 25.0,
                      last_first: date = date(2026, 8, 31)):
    """Exact recurrence.py greedy clustering (distance to source's first plume)."""
    sources = []
    for d, lat, lon, q in plumes:
        best_i, best_dm = None, radius_m + 1.0
        for i, s in enumerate(sources):
            dm = rec.metres((lat, lon), s["anchor"])
            if dm <= radius_m and dm < best_dm:
                best_dm = dm
                best_i = i
        if best_i is None:
            sources.append({"anchor": (lat, lon), "det": set(), "em": {}})
            best_i = len(sources) - 1
        s = sources[best_i]
        s["det"].add(d)
        s["em"][d] = max(q, s["em"].get(d, 0.0))

    # Build day -> plumes map for shifted/annular diagnostics if needed
    scored = []
    for s in sources:
        d0 = min(s["det"])
        if d0 > last_first:
            continue
        lat, lon = s["anchor"]
        best, pod = {}, {}
        for sd, cl, p50, rs, (x0, y0, x1, y1) in scenes:
            if x0 <= lon <= x1 and y0 <= lat <= y1 and any(rec.inside(lon, lat, r) for r in rs):
                if cl < best.get(sd, 101.0):
                    best[sd] = cl
                    pod[sd] = p50
        clear = sorted(sd for sd, cl in best.items() if cl < cloud_below)
        later = [sd for sd in clear if sd > d0]
        if not later:
            continue
        det_days = sorted(s["det"])
        det_set = s["det"]
        nxt = later[0]
        # Build all-detection-day transitions on clear days
        all_det_next = []
        for dd in det_days:
            if dd > last_first:
                continue
            lat_dd = [sd for sd in clear if sd > dd]
            if lat_dd:
                nd = lat_dd[0]
                all_det_next.append({
                    "gap": (nd - dd).days,
                    "hit": nd in det_set,
                    "q_cur": s["em"].get(dd, 0.0),
                    "q_next": s["em"].get(nd, 0.0) if nd in det_set else 0.0,
                    "pod_next": pod.get(nd),
                })
        scored.append({
            "anchor": (lat, lon),
            "d0": d0,
            "next_d": nxt,
            "gap": (nxt - d0).days,
            "hit_next": nxt in det_set,
            "hit_any": any(sd in det_set for sd in later),
            "hits_all": sum(sd in det_set for sd in later),
            "n_later": len(later),
            "later": later,
            "det_set": det_set,
            "q0": s["em"].get(d0, 0.0),
            "q_next": s["em"].get(nxt, 0.0) if nxt in det_set else 0.0,
            "pod_next": pod.get(nxt),
            "all_det_next": all_det_next,
        })
    return scored


def boot_ratio_ci(weights: list[float], vals: list[float], n_boot: int = 2000, seed: int = 42):
    rng = random.Random(seed)
    n = len(weights)
    if n == 0:
        return (0.0, 0.0)
    stats = []
    for _ in range(n_boot):
        sw = sv = 0.0
        for _ in range(n):
            idx = rng.randrange(n)
            w = weights[idx]
            sw += w
            sv += w * vals[idx]
        stats.append(sv / sw if sw > 0 else 0.0)
    stats.sort()
    return (stats[int(0.025 * n_boot)], stats[int(0.975 * n_boot)])


def fmt_cp(k: int, n: int) -> str:
    if n == 0:
        return "0/0 (n/a)"
    lo, hi = dur.cp_lower(k, n), dur.cp_upper(k, n)
    return f"{k:3d}/{n:<3d} ({100*k/n:5.1f}%, 95% CP [{100*lo:4.1f}, {100*hi:4.1f}]%)"


def two_prop_power_n(p1: float, p2: float, alpha: float = 0.05, power: float = 0.80) -> int:
    """Two-sided normal-approx per-arm sample size (with continuity note) for p1 vs p2."""
    za = 1.959963984540054  # two-sided alpha=0.05
    zb = 0.8416212335729143  # power=0.80
    pb = 0.5 * (p1 + p2)
    num = (za * math.sqrt(2 * pb * (1 - pb)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return int(math.ceil(num / (p1 - p2) ** 2))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", required=True, help="directory with <basin>_scenes.json and <basin>_plumes.json")
    args = ap.parse_args()
    data_dir = Path(args.data_dir)

    print("=== 0. Load 7 U.S. Basins & Verify REFLIGHT.md / triage.py 1B2 Reproduction ===")
    raw = {}
    sc150 = {}
    for b in BASINS:
        pl, sn = load_basin(data_dir, b, sector="1B2")
        raw[b] = (pl, sn)
        sc150[b] = cluster_and_score(pl, sn, radius_m=150.0)
    n_perm = len(sc150["permian"])
    n_sjv = len(sc150["sjv"])
    n_oth = sum(len(sc150[b]) for b in BASINS if b not in ("permian", "sjv"))
    print(f"  Scored 1B2 (150 m): Permian={n_perm}, SJV={n_sjv}, Five-other={n_oth}, Total={n_perm+n_sjv+n_oth}")
    perm = sc150["permian"]
    k_perm = sum(s["hit_next"] for s in perm)
    print(f"  Permian all-gaps first-det next clear pass: {fmt_cp(k_perm, n_perm)}")
    p_le7 = [s for s in perm if s["gap"] <= 7]
    p_gt7 = [s for s in perm if s["gap"] > 7]
    print(f"  Permian <=7 d first-det: {fmt_cp(sum(s['hit_next'] for s in p_le7), len(p_le7))} (REFLIGHT ref: 13/56)")
    print(f"  Permian  >7 d first-det: {fmt_cp(sum(s['hit_next'] for s in p_gt7), len(p_gt7))} (REFLIGHT ref: 68/644)")

    # Coal positive control for d = 15/19 check
    coal_all = []
    for b in BASINS:
        pl_c, sn_c = load_basin(data_dir, b, sector="1B1a")
        if pl_c:
            coal_all.extend(cluster_and_score(pl_c, sn_c, radius_m=150.0))
    kc, nc = sum(s["hit_next"] for s in coal_all), len(coal_all)
    d_coal = kc / nc if nc else 15 / 19
    print(f"  Coal 1B1a control (same 7 basins): {fmt_cp(kc, nc)} (REFLIGHT ref: 15/19)")

    # CARB 10-event 20-year implied days (matching duration.py)
    carb_20 = [dur.implied_days(18000, 3266, c, g) for c in dur.CAR_T_CO2E for g in dur.GWP["20-year"]]
    carb_100 = [dur.implied_days(18000, 3266, c, g) for c in dur.CAR_T_CO2E for g in dur.GWP["100-year"]]
    dlo, dhi = min(carb_20), max(carb_20)
    print(f"  CARB 10-event need: 20-yr {dlo:.2f}-{dhi:.2f} d | 100-yr {min(carb_100):.1f}-{max(carb_100):.1f} d")

    # Section 1: Gap bins (exact re-derivation replacing rounded percentages in REFLIGHT.md)
    print("\n=== 1. Exact Permian Gap Bins (150 m): First-Det vs All-Det Days & 45-d Caps ===")
    all_det_perm = [t for s in perm for t in s["all_det_next"]]
    all_7b = [s for b in BASINS for s in sc150[b]]
    all_det_7b = [t for s in all_7b for t in s["all_det_next"]]
    for lbl, f_rows, a_rows in [
        ("Permian", perm, all_det_perm),
        ("All 7 U.S. basins", all_7b, all_det_7b),
    ]:
        print(f"  -- {lbl} --")
        for gname, lo_d, hi_d in GAP_BINS:
            fs = [s for s in f_rows if lo_d <= s["gap"] <= hi_d]
            kf, nf = sum(s["hit_next"] for s in fs), len(fs)
            cap_f = (kf / nf) * 45 / 0.5 if nf else 0.0
            cap_f_hi = dur.cp_upper(kf, nf) * 45 / 0.5 if nf else 0.0
            cap_f_c = (kf / nf) * 45 / d_coal if nf else 0.0
            as_ = [t for t in a_rows if lo_d <= t["gap"] <= hi_d]
            ka, na = sum(t["hit"] for t in as_), len(as_)
            cap_a = (ka / na) * 45 / 0.5 if na else 0.0
            cap_a_hi = dur.cp_upper(ka, na) * 45 / 0.5 if na else 0.0
            print(
                f"    {gname:6s} | First-det: {fmt_cp(kf, nf)} | cap(0.5)={cap_f:4.1f} [hi {cap_f_hi:4.1f}], cap(coal)={cap_f_c:4.1f} d"
                f" || All-det: {fmt_cp(ka, na)} | cap(0.5)={cap_a:4.1f} [hi {cap_a_hi:4.1f}] d"
            )
        # Pooled >7 d check
        fs = [s for s in f_rows if s["gap"] > 7]
        kf, nf = sum(s["hit_next"] for s in fs), len(fs)
        as_ = [t for t in a_rows if t["gap"] > 7]
        ka, na = sum(t["hit"] for t in as_), len(as_)
        print(
            f"    {'>7 d':6s} | First-det: {fmt_cp(kf, nf)} | cap(0.5)={(kf/nf)*90:4.1f} [hi {dur.cp_upper(kf,nf)*90:4.1f}] d"
            f" || All-det: {fmt_cp(ka, na)} | cap(0.5)={(ka/na)*90:4.1f} [hi {dur.cp_upper(ka,na)*90:4.1f}] d"
        )

    # Check gap-weighted 45-day integral cap (piecewise over 8-21, 22-60, >60 d vs uniform 1..45 d)
    # Using exact first-det bin rates over days 1..45 (day 1-7 weighted 7/45, 8-21 weighted 14/45, 22-45 weighted 24/45)
    for lbl, rows, is_first in [
        ("Permian first-det", perm, True),
        ("Permian all-det", all_det_perm, False),
        ("7-basin first-det", all_7b, True),
        ("7-basin all-det", all_det_7b, False),
    ]:
        def rate_in(lo_d, hi_d):
            if is_first:
                sub = [s for s in rows if lo_d <= s["gap"] <= hi_d]
                return sum(s["hit_next"] for s in sub), len(sub)
            sub = [t for t in rows if lo_d <= t["gap"] <= hi_d]
            return sum(t["hit"] for t in sub), len(sub)
        r1 = rate_in(0, 7)
        r2 = rate_in(8, 21)
        r3 = rate_in(22, 60)
        integ = (7 * r1[0]/r1[1] + 14 * r2[0]/r2[1] + 24 * r3[0]/r3[1]) / 0.5
        integ_hi = (7 * dur.cp_upper(*r1) + 14 * dur.cp_upper(*r2) + 24 * dur.cp_upper(*r3)) / 0.5
        integ_post7 = (14 * r2[0]/r2[1] + 31 * r3[0]/r3[1]) / 0.5
        integ_post7_hi = (14 * dur.cp_upper(*r2) + 31 * dur.cp_upper(*r3)) / 0.5
        print(f"  45-d piecewise integral ({lbl:17s}): d1..45 = {integ:4.1f} d [95% hi {integ_hi:4.1f} d] | >7d bin rates = {integ_post7:4.1f} d [hi {integ_post7_hi:4.1f} d]")

    print("Duration scenarios require a public match floor. Rate ratios and subtractions are diagnostics.")
    # Section 2: POD50-restricted and Flux-Weighted Lemma 1
    print("\n=== 2. POD50-Restricted (q0 >= k * POD50_next) & Flux-Weighted Lemma 1 (150 m) ===")
    for lbl, rows in [("Permian (all gaps)", perm), ("Permian (>7 d)", p_gt7), ("7 basins (all gaps)", all_7b), ("7 basins (>7 d)", [s for s in all_7b if s["gap"] > 7])]:
        print(f"  -- {lbl} --")
        for mult_lbl, cond in [
            ("all scored (q0>0)", lambda s: s["q0"] > 0),
            ("q0 >= 1x POD50_next", lambda s: s["pod_next"] and s["q0"] >= s["pod_next"]),
            ("q0 >= 2x POD50_next", lambda s: s["pod_next"] and s["q0"] >= 2.0 * s["pod_next"]),
            ("q0 >= 4x POD50_next", lambda s: s["pod_next"] and s["q0"] >= 4.0 * s["pod_next"]),
        ]:
            sub = [s for s in rows if cond(s)]
            k = sum(s["hit_next"] for s in sub)
            n = len(sub)
            ws = [s["q0"] for s in sub]
            hits = [1.0 if s["hit_next"] else 0.0 for s in sub]
            ratios = [s["q_next"] / s["q0"] for s in sub]  # 0 if quiet
            fw_hit = sum(w * h for w, h in zip(ws, hits)) / sum(ws) if sum(ws) else 0.0
            fw_lo, fw_hi = boot_ratio_ci(ws, hits, seed=42)
            fw_rat = sum(w * r for w, r in zip(ws, ratios)) / sum(ws) if sum(ws) else 0.0
            r_lo, r_hi = boot_ratio_ci(ws, ratios, seed=43)
            # Also cap at d=0.5 for 45-d window
            cap_u = (k / n) * 90 if n else 0.0
            cap_fw = fw_hit * 90
            scaled_ratio = fw_rat * 90
            print(
                f"    {mult_lbl:20s}: uw={fmt_cp(k, n)} (cap {cap_u:4.1f}d) | "
                f"fw_hit={100*fw_hit:5.1f}% [{100*fw_lo:4.1f},{100*fw_hi:4.1f}] (cap {cap_fw:4.1f}d) | "
                f"sum(q_nxt)/sum(q0)={100*fw_rat:5.1f}% [{100*r_lo:4.1f},{100*r_hi:4.1f}] (x90 {scaled_ratio:4.1f})"
            )
    # Also check all-detection-day flux-weighted in Permian >7 d for apples-to-apples comparison
    ad_gt7 = [t for t in all_det_perm if t["gap"] > 7 and t["q_cur"] > 0]
    ws = [t["q_cur"] for t in ad_gt7]
    hs = [1.0 if t["hit"] else 0.0 for t in ad_gt7]
    rs = [t["q_next"] / t["q_cur"] for t in ad_gt7]
    fw_h = sum(w * h for w, h in zip(ws, hs)) / sum(ws)
    fw_h_lo, fw_h_hi = boot_ratio_ci(ws, hs, seed=44)
    fw_r = sum(w * r for w, r in zip(ws, rs)) / sum(ws)
    fw_r_lo, fw_r_hi = boot_ratio_ci(ws, rs, seed=45)
    print(
        f"  Permian all-det >7 d (q_cur>0, n={len(ad_gt7)}): "
        f"fw_hit={100*fw_h:.1f}% [{100*fw_h_lo:.1f},{100*fw_h_hi:.1f}] (cap {fw_h*90:.1f}d) | "
        f"sum(q_nxt)/sum(q_cur)={100*fw_r:.1f}% [{100*fw_r_lo:.1f},{100*fw_r_hi:.1f}] (cap {fw_r*90:.1f}d)"
    )

    # Check CARB 20-yr vs all-gaps & >7d flux-weighted when q0 >= POD50_next
    p_gt7_pod = [s for s in p_gt7 if s["pod_next"] and s["q0"] >= s["pod_next"]]
    p_gt7_pod_k = sum(s["hit_next"] for s in p_gt7_pod)
    p_gt7_pod_hi = dur.cp_upper(p_gt7_pod_k, len(p_gt7_pod)) * 90
    print(f"  Check POD50-restricted Permian >7 d: uw cap = {p_gt7_pod_k/len(p_gt7_pod)*90:.1f} d (95% upper {p_gt7_pod_hi:.1f} d) vs CARB 20-yr {dlo:.1f}-{dhi:.1f} d")

    # Section 3: Plume-drift / grouping-radius curve (50..2,000 m) + per-radius 5 km & 2 km shifted controls + annuli
    print("\n=== 3A. Permian 1B2 Grouping-Radius Curve (50-2,000 m) vs Per-Radius Shifted Controls (20 trials) ===")
    pl_p, sn_p = raw["permian"]
    plumes_by_day = defaultdict(list)
    for d, lat, lon, q in pl_p:
        plumes_by_day[d].append((lat, lon, q))

    def radius_shifted_ctrl(sc_rows, rad_m: float, shift_m: float, trials: int = 20, seed: int = 20261220):
        rng_c = random.Random(seed + int(rad_m) + int(shift_m))
        tot_all = hit_all = tot_g7 = hit_g7 = 0
        for s in sc_rows:
            lat0, lon0 = s["anchor"]
            pts_nxt = plumes_by_day.get(s["next_d"], [])
            is_g7 = s["gap"] > 7
            for _ in range(trials):
                ang = rng_c.uniform(0.0, 2.0 * math.pi)
                slat = lat0 + (shift_m * math.sin(ang)) / 111320.0
                slon = lon0 + (shift_m * math.cos(ang)) / (111320.0 * math.cos(math.radians(lat0)))
                hit = any(rec.metres((slat, slon), (pla, plo)) <= rad_m for pla, plo, _ in pts_nxt)
                tot_all += 1
                if hit:
                    hit_all += 1
                if is_g7:
                    tot_g7 += 1
                    if hit:
                        hit_g7 += 1
        return hit_all / max(1, tot_all), hit_g7 / max(1, tot_g7)

    # Fixed 150 m anchors for Section 3B shifted control comparison
    rng = random.Random(20261220)
    shift_trials = 20
    shifted_cases = []
    for s in perm:
        lat0, lon0 = s["anchor"]
        pts_nxt = plumes_by_day.get(s["next_d"], [])
        for _ in range(shift_trials):
            ang = rng.uniform(0.0, 2.0 * math.pi)
            slat = lat0 + (5000.0 * math.sin(ang)) / 111320.0
            slon = lon0 + (5000.0 * math.cos(ang)) / (111320.0 * math.cos(math.radians(lat0)))
            dists = [rec.metres((slat, slon), (pla, plo)) for pla, plo, _ in pts_nxt]
            shifted_cases.append((s["gap"], min(dists) if dists else float("inf")))

    # Raw unshifted distances from each 150 m source's anchor to ALL 1B2 plumes on all later clear passes
    ann_hits = [0] * len(ANNULI)
    ann_pass_pairs = 0
    for s in perm:
        lat0, lon0 = s["anchor"]
        for nd in s["later"]:
            ann_pass_pairs += 1
            for pla, plo, _ in plumes_by_day.get(nd, []):
                dm = rec.metres((lat0, lon0), (pla, plo))
                if dm < 5000.0:
                    for idx, (r0, r1) in enumerate(ANNULI):
                        if r0 <= dm < r1:
                            ann_hits[idx] += 1
                            break

    for rad in RADII:
        sc = cluster_and_score(pl_p, sn_p, radius_m=float(rad))
        k_all, n_all = sum(x["hit_next"] for x in sc), len(sc)
        gt7 = [x for x in sc if x["gap"] > 7]
        k_g7, n_g7 = sum(x["hit_next"] for x in gt7), len(gt7)
        al_k, al_n = sum(x["hits_all"] for x in sc), sum(x["n_later"] for x in sc)
        ctrl_all, ctrl_g7 = radius_shifted_ctrl(sc, float(rad), 5000.0)
        ctrl2_all, ctrl2_g7 = radius_shifted_ctrl(sc, float(rad), 2000.0) if rad <= 1000 else (float("nan"), float("nan"))
        exc_all = max(0.0, (k_all / n_all) - ctrl_all)
        exc_g7 = max(0.0, (k_g7 / n_g7) - ctrl_g7)
        hi_g7 = max(0.0, dur.cp_upper(k_g7, n_g7) - ctrl_g7)
        # Flux-weighted >7 d at radius rad
        g7_q = [x for x in gt7 if x["q0"] > 0]
        sum_q0 = sum(x["q0"] for x in g7_q)
        fw_hit_g7 = sum(x["q0"] for x in g7_q if x["hit_next"]) / sum_q0 if sum_q0 else 0.0
        fw_rat_g7 = sum(x["q_next"] for x in g7_q) / sum_q0 if sum_q0 else 0.0
        c2_str = f", c2k {100*ctrl2_all:4.1f}%" if not math.isnan(ctrl2_all) else ""
        print(
            f"  r={rad:4d} m | n={n_all:3d} | all: {k_all:3d}/{n_all:3d}={100*k_all/n_all:5.1f}% (c5k {100*ctrl_all:4.1f}%{c2_str}, exc {100*exc_all:4.1f}%, raw cap / scaled excess {90*k_all/n_all:4.1f}/{90*exc_all:4.1f}d) | "
            f">7d: {k_g7:2d}/{n_g7:3d}={100*k_g7/n_g7:5.1f}% (c5k {100*ctrl_g7:4.1f}%, exc {100*exc_g7:4.1f}%, raw cap / scaled excess {90*k_g7/n_g7:4.1f}/{90*exc_g7:4.1f}d [hi {90*hi_g7:4.1f}d]) | "
            f"fw_rat(>7d)={100*fw_rat_g7:4.1f}% | all-later={100*al_k/al_n:5.1f}%"
        )

    print("\n=== 3B. Permian 1B2 Annular Plume-Hit Density (150 m Anchors, All Later Clear Passes, n_pairs=" + str(ann_pass_pairs) + ") ===")
    # Also compute background density in 2000-5000 m annulus to derive expected background hits inside each annulus
    bg_area = math.pi * (5.0 ** 2 - 2.0 ** 2)  # km^2
    bg_dens = ann_hits[-1] / (ann_pass_pairs * bg_area)
    print(f"  Background density (2,000-5,000 m annulus): {ann_hits[-1]} hits / ({ann_pass_pairs} passes * {bg_area:.2f} km2) = {bg_dens:.5f} plumes/(pass*km2)")
    cum_excess = 0.0
    cum_hits = 0
    for idx, (r0, r1) in enumerate(ANNULI):
        area = math.pi * ((r1 / 1000.0) ** 2 - (r0 / 1000.0) ** 2)
        dens = ann_hits[idx] / (ann_pass_pairs * area)
        exp_bg = bg_dens * ann_pass_pairs * area
        exc = ann_hits[idx] - exp_bg
        ratio = dens / bg_dens if bg_dens > 0 else float("inf")
        if r1 <= 2000:
            cum_excess += exc
            cum_hits += ann_hits[idx]
        # Note: ann_hits sums ALL plumes on pass nd inside annulus (for >=1 plume, <= ann_hits)
        print(
            f"  {r0:4d}-{r1:4d} m | area={area:6.4f} km2 | hits={ann_hits[idx]:4d} | "
            f"dens={dens:8.4f}/(pass*km2) ({ratio:6.1f}x bg) | exp_bg={exp_bg:6.1f} | excess={exc:6.1f} ({100*exc/ann_pass_pairs:+5.2f} pp/pass)"
        )
    print(f"  Cumulative 0-2,000 m: raw {cum_hits} plume-hits ({100*cum_hits/ann_pass_pairs:.1f}%/pass), excess over 2-5 km bg = {cum_excess:.1f} ({100*cum_excess/ann_pass_pairs:.1f} pp/pass)")
    # Share of 150-2000 m hits that are excess vs background
    exc_150_2k = sum(ann_hits[i] - bg_dens * ann_pass_pairs * math.pi * ((ANNULI[i][1]/1000)**2 - (ANNULI[i][0]/1000)**2) for i in range(2, 6))
    raw_150_2k = sum(ann_hits[i] for i in range(2, 6))
    print(f"  150-2,000 m ring only: raw={raw_150_2k}, excess={exc_150_2k:.1f} ({100*exc_150_2k/max(1,raw_150_2k):.1f}% above 2-5 km bg -> {100*exc_150_2k/ann_pass_pairs:.2f} pp/pass)")
    # Verify exact single-annulus >=1 plume hit rate on next clear pass vs >7d
    nxt_le = {r: 0 for r in RADII}
    nxt_gt7_le = {r: 0 for r in RADII}
    for s in perm:
        lat0, lon0 = s["anchor"]
        pts_nd = plumes_by_day.get(s["next_d"], [])
        md = min((rec.metres((lat0, lon0), (pla, plo)) for pla, plo, _ in pts_nd), default=float("inf"))
        for r in RADII:
            if md <= r:
                nxt_le[r] += 1
                if s["gap"] > 7:
                    nxt_gt7_le[r] += 1
    print("  Fixed 150 m anchors, >=1 plume within r on NEXT clear pass (all-gaps / >7 d) vs 5 km ctrl:")
    for r in RADII:
        ca = sum(1 for _, md in shifted_cases if md <= r) / len(shifted_cases)
        cg_l = [md for gp, md in shifted_cases if gp > 7]
        cg = sum(1 for md in cg_l if md <= r) / len(cg_l)
        ra, rg = nxt_le[r] / len(perm), nxt_gt7_le[r] / len(p_gt7)
        print(f"    r={r:4d} m: all={100*ra:5.1f}% (ctrl {100*ca:4.1f}%, exc {100*(ra-ca):4.1f}%, scaled excess {90*(ra-ca):4.1f}d) | >7d={100*rg:5.1f}% (ctrl {100*cg:4.1f}%, exc {100*(rg-cg):4.1f}%, scaled excess {90*(rg-cg):4.1f}d)")

    # Section 4: Pre-2027 notice-program baseline table (CO DJ, NM Permian vs TX Permian, CA SJV, etc.)
    print("\n=== 4. Pre-2027 Notice-Program Baselines (1B2 Oil & Gas, cloud<25%, d0<=2026-08-31, end<=2026-11-11) ===")
    perm_nm = [s for s in perm if in_box(s["anchor"][0], s["anchor"][1], NM_BOX)]
    perm_tx = [s for s in perm if not in_box(s["anchor"][0], s["anchor"][1], NM_BOX)]
    perm_500 = cluster_and_score(pl_p, sn_p, radius_m=500.0)
    perm_nm_500 = [s for s in perm_500 if in_box(s["anchor"][0], s["anchor"][1], NM_BOX)]
    perm_tx_500 = [s for s in perm_500 if not in_box(s["anchor"][0], s["anchor"][1], NM_BOX)]

    entries = [
        ("Permian NM (proposed rule)", perm_nm, perm_nm_500),
        ("Permian TX (comparison)", perm_tx, perm_tx_500),
        ("Permian total", perm, perm_500),
        ("Denver-Julesburg CO (notice 2026-12)", sc150["dj"], cluster_and_score(*raw["dj"], radius_m=500.0)),
        ("San Joaquin CA (active CARB)", sc150["sjv"], cluster_and_score(*raw["sjv"], radius_m=500.0)),
        ("Eagle Ford TX", sc150["eagle_ford"], cluster_and_score(*raw["eagle_ford"], radius_m=500.0)),
        ("Haynesville LA/TX", sc150["haynesville"], cluster_and_score(*raw["haynesville"], radius_m=500.0)),
        ("Anadarko OK/TX", sc150["anadarko"], cluster_and_score(*raw["anadarko"], radius_m=500.0)),
        ("Appalachia PA/WV/OH", sc150["appalachia"], cluster_and_score(*raw["appalachia"], radius_m=500.0)),
    ]
    for lbl, r150, r500 in entries:
        n = len(r150)
        k = sum(s["hit_next"] for s in r150)
        al_k = sum(s["hits_all"] for s in r150)
        al_n = sum(s["n_later"] for s in r150)
        n5, k5 = len(r500), sum(s["hit_next"] for s in r500)
        gaps = sorted(s["gap"] for s in r150)
        pods = sorted(s["pod_next"] for s in r150 if s["pod_next"] is not None)
        eq_nxt = sum(s["q_next"] for s in r150) / n if n else 0.0
        lo, hi = dur.cp_lower(k, n), dur.cp_upper(k, n)
        mg = gaps[len(gaps) // 2] if gaps else 0
        mp = pods[len(pods) // 2] if pods else 0.0
        p1 = k / n if n else 0.0
        n_pwr = two_prop_power_n(p1, p1 * 0.5) if p1 > 0 else 0
        print(
            f"  {lbl:36s} | 150m: {k:3d}/{n:<3d} ({100*p1:5.1f}%, [{100*lo:4.1f},{100*hi:4.1f}]) "
            f"| all={al_k:3d}/{al_n:<4d} ({100*al_k/max(1,al_n):4.1f}%) "
            f"| 500m: {k5:2d}/{n5:<3d} ({100*k5/max(1,n5):4.1f}%) "
            f"| gap={mg:2d}d POD={mp:3.0f} E[q]={eq_nxt:5.1f} | n/arm(-50%)={n_pwr}"
        )


if __name__ == "__main__":
    main()
