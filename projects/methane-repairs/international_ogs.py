#!/usr/bin/env python3
"""International non-U.S. O&G vs U.S. Permian persistence parity test.

Applies duration_catalog.py's exact 50-2,000 m per-radius shifted-control test,
q0 >= k * POD50_next restriction, flux-weighted Lemma 1 (Sigma q_next / Sigma q0),
and gap x POD50 stratification side-by-side across:
  - U.S. Permian (baseline reference, loaded via the exact same cm_tan_global_plumes.csv
    emission_auto schema so there is zero STAC-vs-CSV retrieval mismatch)
  - Turkmenistan west (tkm_west)
  - Non-U.S. O&G ex-Turkmenistan (dza_hassi, kaz_mangystau, ind_assam, ind_gujarat)

Tests whether the 2.2-2.3x higher raw non-U.S. O&G next-clear-pass recurrence (26-27%
vs 11-12% U.S.) reflects genuine single-source longevity or dense-pad merging, longer
inter-pass gaps (168-182 d), and higher POD50 thresholds (519-674 kg/h).

Outputs aggregate statistics only (zero coordinates, operator names, or facility names).
Data by Carbon Mapper (non-commercial terms).
"""

import argparse
import csv
import math
import random
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from scipy.stats import fisher_exact

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import duration as dur  # noqa: E402
import duration_catalog as dc  # noqa: E402
import international as intl  # noqa: E402
import recurrence as rec  # noqa: E402

OG_BOXES = ("tkm_west", "dza_hassi", "kaz_mangystau", "ind_assam", "ind_gujarat")
PERM_BOX = [-104.6, 31.0, -101.5, 33.2]
END_DATE = date(2026, 11, 11)
LAST_FIRST = date(2026, 8, 31)
RADII = (50, 100, 150, 300, 500, 1000, 2000)
ANNULI = [(0, 50), (50, 150), (150, 300), (300, 500), (500, 1000), (1000, 2000), (2000, 5000)]


def load_csv_box_og(all_rows: list[dict], bbox: list[float], end: date = END_DATE):
    """Load Tanager 1B2 plumes from cm_tan_global_plumes.csv inside bbox (<= end)."""
    w, s, e, n = bbox
    out = []
    for r in all_rows:
        if r["ipcc_sector"] != "Oil & Gas (1B2)":
            continue
        ds = r["datetime"][:10]
        dt = date.fromisoformat(ds)
        if dt > end:
            continue
        lat = float(r["plume_latitude"])
        lon = float(r["plume_longitude"])
        if w <= lon <= e and s <= lat <= n:
            qv = float(r["emission_auto"]) if r["emission_auto"] else 0.0
            out.append((dt, lat, lon, qv))
    out.sort()
    return out


def median_val(vals: list[float]) -> float:
    if not vals:
        return 0.0
    s = sorted(vals)
    m = len(s) // 2
    return s[m] if len(s) % 2 == 1 else 0.5 * (s[m - 1] + s[m])


def shifted_ctrl(sc_rows, plumes_by_day, rad_m: float, shift_m: float,
                 trials: int = 20, seed: int = 20261220):
    rng = random.Random(seed + int(rad_m) + int(shift_m))
    tot_all = hit_all = tot_g7 = hit_g7 = 0
    for s in sc_rows:
        lat0, lon0 = s["anchor"]
        pts = plumes_by_day.get(s["next_d"], [])
        is_g7 = s["gap"] > 7
        for _ in range(trials):
            ang = rng.uniform(0.0, 2.0 * math.pi)
            slat = lat0 + (shift_m * math.sin(ang)) / 111320.0
            slon = lon0 + (shift_m * math.cos(ang)) / (111320.0 * math.cos(math.radians(lat0)))
            hit = any(rec.metres((slat, slon), (pla, plo)) <= rad_m for pla, plo, _ in pts)
            tot_all += 1
            if hit:
                hit_all += 1
            if is_g7:
                tot_g7 += 1
                if hit:
                    hit_g7 += 1
    return hit_all / max(1, tot_all), hit_g7 / max(1, tot_g7)


def run_pod_flux_block(label: str, rows: list[dict], impute_val: float):
    print(f"  -- {label} (n={len(rows)}) --")
    for cond_lbl, cond in [
        ("all scored (all q0)", lambda s: True),
        ("all scored (q0>0)", lambda s: s["q0"] > 0),
        ("q0 >= 1x POD50_next", lambda s: s["q0"] > 0 and s["pod_next"] and s["q0"] >= s["pod_next"]),
        ("q0 >= 2x POD50_next", lambda s: s["q0"] > 0 and s["pod_next"] and s["q0"] >= 2.0 * s["pod_next"]),
        ("q0 >= 4x POD50_next", lambda s: s["q0"] > 0 and s["pod_next"] and s["q0"] >= 4.0 * s["pod_next"]),
    ]:
        sub = [s for s in rows if cond(s)]
        if not sub:
            print(f"    {cond_lbl:20s}: 0 scored")
            continue
        k = sum(s["hit_next"] for s in sub)
        n = len(sub)
        lo, hi = dur.cp_lower(k, n), dur.cp_upper(k, n)
        if cond_lbl == "all scored (all q0)":
            n_miss0 = sum(1 for s in sub if s["q0"] <= 0)
            n_miss_nxt = sum(1 for s in sub if s["hit_next"] and s["q_next"] <= 0)
            print(
                f"    {cond_lbl:20s}: uw={k:3d}/{n:<3d} ({100*k/n:5.1f}%, [{100*lo:4.1f},{100*hi:4.1f}]) "
                f"| blank q0={n_miss0}/{n} ({100*n_miss0/n:.1f}%), blank hit q_next={n_miss_nxt}/{k}"
            )
            continue
        ws = [s["q0"] for s in sub]
        hs = [1.0 if s["hit_next"] else 0.0 for s in sub]
        rs_z = [s["q_next"] / s["q0"] for s in sub]
        rs_i = [((s["q_next"] if s["q_next"] > 0 else impute_val) if s["hit_next"] else 0.0) / s["q0"] for s in sub]
        sw = sum(ws)
        fw_h = sum(w * h for w, h in zip(ws, hs)) / sw
        fw_h_lo, fw_h_hi = dc.boot_ratio_ci(ws, hs, seed=42)
        fw_z = sum(w * r for w, r in zip(ws, rs_z)) / sw
        fw_z_lo, fw_z_hi = dc.boot_ratio_ci(ws, rs_z, seed=43)
        fw_i = sum(w * r for w, r in zip(ws, rs_i)) / sw
        print(
            f"    {cond_lbl:20s}: uw={k:3d}/{n:<3d} ({100*k/n:5.1f}%, [{100*lo:4.1f},{100*hi:4.1f}]) | "
            f"fw_hit={100*fw_h:5.1f}% [{100*fw_h_lo:4.1f},{100*fw_h_hi:4.1f}] | "
            f"sum(q_nxt)/sum(q0)={100*fw_z:5.1f}% [{100*fw_z_lo:4.1f},{100*fw_z_hi:4.1f}] (imp {100*fw_i:5.1f}%)"
        )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", required=True, help="cache dir with cm_tan_global_plumes.csv and intl_stac/")
    ap.add_argument("--us-stac-dir", required=True, help="dir with permian_scenes.json")
    args = ap.parse_args()
    data_dir = Path(args.data_dir)
    us_dir = Path(args.us_stac_dir)

    with open(data_dir / "cm_tan_global_plumes.csv", encoding="utf-8") as f:
        all_rows = list(csv.DictReader(f))
    og_med_global = median_val([
        float(r["emission_auto"]) for r in all_rows
        if r["ipcc_sector"] == "Oil & Gas (1B2)" and r["emission_auto"] and float(r["emission_auto"]) > 0
    ])
    print(f"=== 0. Unified CSV-Schema Parity Load (end<={END_DATE}, d0<={LAST_FIRST}, cloud<25%, global 1B2 pos med={og_med_global:.1f} kg/h) ===")

    boxes = {}
    scored150 = {}
    perm_pl = load_csv_box_og(all_rows, PERM_BOX)
    perm_sn = intl.load_scenes(us_dir / "permian_scenes.json", end=END_DATE)
    boxes["permian"] = (perm_pl, perm_sn)
    scored150["permian"] = dc.cluster_and_score(perm_pl, perm_sn, radius_m=150.0)

    for name in OG_BOXES:
        bbox = intl.INTL_BOXES[name][0]
        pl = load_csv_box_og(all_rows, bbox)
        sn = intl.load_scenes(data_dir / "intl_stac" / f"{name}_scenes.json", end=END_DATE)
        boxes[name] = (pl, sn)
        scored150[name] = dc.cluster_and_score(pl, sn, radius_m=150.0)

    # Check exact parity with international.py counts
    k_perm, n_perm = sum(s["hit_next"] for s in scored150["permian"]), len(scored150["permian"])
    print("\n=== 1. Box-Level 150 m Overview (All Gaps & >7 d, vs U.S. Permian CSV-Basis) ===")
    for name in ("permian",) + OG_BOXES:
        rows = scored150[name]
        k, n = sum(s["hit_next"] for s in rows), len(rows)
        lo, hi = dur.cp_lower(k, n), dur.cp_upper(k, n)
        mg = median_val([s["gap"] for s in rows])
        mp = median_val([s["pod_next"] for s in rows if s["pod_next"] is not None])
        mq = median_val([s["q0"] for s in rows if s["q0"] > 0])
        mrat = median_val([s["q0"] / s["pod_next"] for s in rows if s["q0"] > 0 and s["pod_next"]])
        n_miss = sum(1 for s in rows if s["q0"] <= 0)
        p_vs = fisher_exact([[k, n - k], [k_perm, n_perm - k_perm]])[1] if name != "permian" else 1.0
        gt7 = [s for s in rows if s["gap"] > 7]
        kg, ng = sum(s["hit_next"] for s in gt7), len(gt7)
        print(
            f"  {name:14s}: {k:3d}/{n:<3d} ({100*k/n:5.1f}%, [{100*lo:4.1f},{100*hi:4.1f}]) p_perm={p_vs:.2e} | "
            f">7d={kg:2d}/{ng:<3d} ({100*kg/ng:5.1f}%) | gap={mg:3.0f}d POD={mp:3.0f} q0={mq:3.0f} q0/POD={mrat:.2f} miss={100*n_miss/n:4.1f}%"
        )

    ext_rows = [s for nm in OG_BOXES if nm != "tkm_west" for s in scored150[nm]]
    k_ex, n_ex = sum(s["hit_next"] for s in ext_rows), len(ext_rows)
    p_ex = fisher_exact([[k_ex, n_ex - k_ex], [k_perm, n_perm - k_perm]])[1]
    print(
        f"  {'non-US ex-TKM':14s}: {k_ex:3d}/{n_ex:<3d} ({100*k_ex/n_ex:5.1f}%, "
        f"[{100*dur.cp_lower(k_ex,n_ex):4.1f},{100*dur.cp_upper(k_ex,n_ex):4.1f}]) p_perm={p_ex:.2e} | "
        f"gap={median_val([s['gap'] for s in ext_rows]):3.0f}d "
        f"POD={median_val([s['pod_next'] for s in ext_rows if s['pod_next'] is not None]):3.0f}"
    )

    print("\n=== 2. POD50-Restricted (q0 >= k*POD50_next) & Flux-Weighted Lemma 1 (150 m, All Gaps) ===")
    run_pod_flux_block("U.S. Permian (CSV-basis)", scored150["permian"], og_med_global)
    run_pod_flux_block("Turkmenistan west (tkm_west)", scored150["tkm_west"], og_med_global)
    run_pod_flux_block("Non-U.S. O&G ex-TKM (DZA+KAZ+IND)", ext_rows, og_med_global)
    # Also check >60 d subset to hold gap regime comparable across Permian vs TKM vs ex-TKM
    print("\n=== 3. Gap-Stratified & POD50-Matched Comparison (150 m Next Clear Pass) ===")
    groups = [
        ("Permian (US)", scored150["permian"]),
        ("TKM west", scored150["tkm_west"]),
        ("Non-US ex-TKM", ext_rows),
    ]
    print("  -- By inter-pass gap bin --")
    for glbl, g_lo, g_hi in [("<=14 d", 0, 14), ("15-60 d", 15, 60), ("61-180 d", 61, 180), (">180 d", 181, 100000)]:
        parts = []
        for nm, rs in groups:
            sub = [s for s in rs if g_lo <= s["gap"] <= g_hi]
            if sub:
                k, n = sum(s["hit_next"] for s in sub), len(sub)
                parts.append(f"{nm}: {k:2d}/{n:<3d} ({100*k/n:4.1f}%)")
            else:
                parts.append(f"{nm}: 0/0")
        print(f"    {glbl:9s} | " + " | ".join(parts))

    print("  -- Simultaneous gap + POD50 + sensitivity controls (all 150 m) --")
    for clbl, cond in [
        ("POD50 <= 400 kg/h", lambda s: s["pod_next"] is not None and s["pod_next"] <= 400),
        ("POD50 > 400 kg/h", lambda s: s["pod_next"] is not None and s["pod_next"] > 400),
        ("gap>60 d & q0>=POD50", lambda s: s["gap"] > 60 and s["q0"] > 0 and s["pod_next"] and s["q0"] >= s["pod_next"]),
        ("gap>60 d & POD50<=400", lambda s: s["gap"] > 60 and s["pod_next"] is not None and s["pod_next"] <= 400),
        ("gap>60 d & POD50>400", lambda s: s["gap"] > 60 and s["pod_next"] is not None and s["pod_next"] > 400),
        ("gap 15-180d & q0>=POD50", lambda s: 15 <= s["gap"] <= 180 and s["q0"] > 0 and s["pod_next"] and s["q0"] >= s["pod_next"]),
    ]:
        parts = []
        kn_map = {}
        for nm, rs in groups:
            sub = [s for s in rs if cond(s)]
            k, n = sum(s["hit_next"] for s in sub), len(sub)
            kn_map[nm] = (k, n)
            parts.append(f"{nm}: {k:2d}/{n:<3d} ({100*k/n:4.1f}%)" if n else f"{nm}: 0/0")
        kp, np_ = kn_map["Permian (US)"]
        p_tkm = fisher_exact([[kn_map["TKM west"][0], kn_map["TKM west"][1] - kn_map["TKM west"][0]], [kp, np_ - kp]])[1] if np_ and kn_map["TKM west"][1] else 1.0
        p_ex_c = fisher_exact([[kn_map["Non-US ex-TKM"][0], kn_map["Non-US ex-TKM"][1] - kn_map["Non-US ex-TKM"][0]], [kp, np_ - kp]])[1] if np_ and kn_map["Non-US ex-TKM"][1] else 1.0
        print(f"    {clbl:24s} | " + " | ".join(parts) + f" | p(TKM/ex)={p_tkm:.2e}/{p_ex_c:.2e}")

    print("\n  -- Controlled flux ratio Sigma(q_next)/Sigma(q0) for gap>60 d & q0>=POD50_next --")
    for nm, rs in groups:
        sub = [s for s in rs if s["gap"] > 60 and s["q0"] > 0 and s["pod_next"] and s["q0"] >= s["pod_next"]]
        ws = [s["q0"] for s in sub]
        rats = [s["q_next"] / s["q0"] for s in sub]
        sw = sum(ws)
        fr = sum(w * r for w, r in zip(ws, rats)) / sw if sw else 0.0
        lo, hi = dc.boot_ratio_ci(ws, rats, seed=47)
        k, n = sum(s["hit_next"] for s in sub), len(sub)
        print(f"    {nm:15s}: n={n:3d}, uw={100*k/n:5.1f}%, fw_rat={100*fr:5.1f}% [{100*lo:4.1f},{100*hi:4.1f}]")

    print("\n=== 4. 50-2,000 m Re-Clustered Drift Curves vs Per-Radius Shifted Controls (20 trials) ===")
    for glbl, bnames in [
        ("U.S. Permian", ("permian",)),
        ("Turkmenistan west (tkm_west)", ("tkm_west",)),
        ("Non-U.S. O&G ex-TKM (pooled 4 boxes)", ("dza_hassi", "kaz_mangystau", "ind_assam", "ind_gujarat")),
    ]:
        print(f"  -- {glbl} --")
        for rad in RADII:
            sc_all = []
            c5_num = c5_den = 0.0
            c2_num = c2_den = 0.0
            ann_pairs = 0
            for bn in bnames:
                pl, sn = boxes[bn]
                sc_b = dc.cluster_and_score(pl, sn, radius_m=float(rad))
                pbd = defaultdict(list)
                for d, lat, lon, q in pl:
                    pbd[d].append((lat, lon, q))
                c5, _ = shifted_ctrl(sc_b, pbd, float(rad), 5000.0)
                c5_num += c5 * len(sc_b)
                c5_den += len(sc_b)
                if rad <= 1000:
                    c2, _ = shifted_ctrl(sc_b, pbd, float(rad), 2000.0)
                    c2_num += c2 * len(sc_b)
                    c2_den += len(sc_b)
                sc_all.extend(sc_b)
            n = len(sc_all)
            k = sum(s["hit_next"] for s in sc_all)
            al_k = sum(s["hits_all"] for s in sc_all)
            al_n = sum(s["n_later"] for s in sc_all)
            c5_avg = c5_num / max(1.0, c5_den)
            c2_str = f"c2k={100*c2_num/c2_den:4.1f}% " if rad <= 1000 and c2_den else "          "
            exc = max(0.0, (k / n) - c5_avg)
            lo_e = max(0.0, dur.cp_lower(k, n) - c5_avg)
            hi_e = max(0.0, dur.cp_upper(k, n) - c5_avg)
            q_sub = [s for s in sc_all if s["q0"] > 0]
            fw_r = sum(s["q_next"] for s in q_sub) / sum(s["q0"] for s in q_sub) if q_sub else 0.0
            print(
                f"    r={rad:4d} m | {k:3d}/{n:<3d} ({100*k/n:5.1f}%) | c5k={100*c5_avg:4.1f}% {c2_str}| "
                f"exc={100*exc:5.1f}% [{100*lo_e:4.1f},{100*hi_e:4.1f}] | fw_rat={100*fw_r:4.1f}% | all-lat={100*al_k/al_n:4.1f}%"
            )

    print("\n=== 5. Annular Plume-Hit Density Comparison (150 m Anchors, All Later Clear Passes) ===")
    for glbl, bnames in [
        ("U.S. Permian", ("permian",)),
        ("TKM west", ("tkm_west",)),
        ("Non-US ex-TKM", ("dza_hassi", "kaz_mangystau", "ind_assam", "ind_gujarat")),
    ]:
        ann_hits = [0] * len(ANNULI)
        n_pairs = 0
        for bn in bnames:
            pl, _ = boxes[bn]
            pbd = defaultdict(list)
            for d, lat, lon, q in pl:
                pbd[d].append((lat, lon, q))
            for s in scored150[bn]:
                lat0, lon0 = s["anchor"]
                for nd in s["later"]:
                    n_pairs += 1
                    for pla, plo, _ in pbd.get(nd, []):
                        dm = rec.metres((lat0, lon0), (pla, plo))
                        if dm < 5000.0:
                            for idx, (r0, r1) in enumerate(ANNULI):
                                if r0 <= dm < r1:
                                    ann_hits[idx] += 1
                                    break
        bg_area = math.pi * (5.0 ** 2 - 2.0 ** 2)
        bg_dens = ann_hits[-1] / (n_pairs * bg_area)
        print(f"  -- {glbl} (n_pairs={n_pairs}, bg 2-5 km={bg_dens:.5f} plumes/pass·km²) --")
        for idx, (r0, r1) in enumerate(ANNULI):
            area = math.pi * ((r1 / 1000.0) ** 2 - (r0 / 1000.0) ** 2)
            dens = ann_hits[idx] / (n_pairs * area)
            ratio = dens / bg_dens if bg_dens > 0 else float("inf")
            print(f"    {r0:4d}-{r1:4d} m: hits={ann_hits[idx]:4d}, dens={dens:7.4f} ({ratio:6.1f}x bg)")


if __name__ == "__main__":
    main()
