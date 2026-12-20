"""Out-of-sample evaluation & failure diagnosis of FROZEN Wave 3b Rule 2 on PaSTS v2.

Evaluates the UNCHANGED frozen rule from pasts_check.py (zero threshold tuning!) on
12 additional strictly size-ordered, non-duplicate relabelled test systems extracted
via HTTP Range from Zenodo PaSTS v2 (DOI 10.5281/zenodo.25322190, CC BY 4.0;
39.09 MB compressed downloaded <= 70 MB cap; duplicate-summary sys068 [=sys005] and
sys065 [=sys054] excluded). Raw CSVs were CRC-32 & SHA-256 verified, scored by
pasts_check.score_system(), recorded to compact JSON, and immediately deleted.

Also reports side-by-side comparisons against the Wave 3b 4 test systems (036, 027,
005, 037), pooled 16-system micro AND unweighted per-system macro averages, full
single-rule & leave-one-out ablations (with per-sub-rule unassessed counts), and a
post-hoc physical/controller-code taxonomy of fault days missed by frozen Rule 2
(strictly descriptive — sto/diag/fst/Stat/Merk are NEVER used for predictions).

Note: NOT the unchanged NIST exchanger-temperature rule. Single manufacturer
(Ritter Energie / Paradigma); controller base labels non-independent; reannotations.csv
revisited 0->1 only.

Run offline from repository root:
    python3 -B projects/building-energy/pasts_oos.py \\
        --oos-json workspace/agy/swarm_building_energy/pasts_oos12_data.json \\
        --orig-json workspace/agy/swarm_building_energy/pasts_orig5_data.json \\
        --reann workspace/agy/swarm_building_energy/pasts_sample/reannotations.csv
"""
import argparse
import json
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pasts_check as pc  # Reuse frozen loader, incident_delays, rate_str

SUBRULES = ("flow", "night", "neg_dt", "tw")


def combine_any(row, keys):
    vals = [row[k] for k in keys]
    if any(x is True for x in vals):
        return True
    if any(x is False for x in vals):
        return False
    return None


def load_and_verify_json(path, reann, splits):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    order = data["target_order"]
    systems = data["systems"]
    for sid in order:
        obj = systems[sid]
        if obj["split"] != splits[sid]:
            raise RuntimeError(f"sys{sid} split mismatch: {obj['split']} != {splits[sid]}")
        reann_days = sorted(d for (s, d) in reann if s == sid)
        got_days = [r["day"] for r in obj["days"]]
        if got_days != reann_days:
            raise RuntimeError(f"sys{sid} day mismatch: csv={len(got_days)} vs reann={len(reann_days)}")
        for r in obj["days"]:
            fo, fr = reann[(sid, r["day"])]
            if (r["fo"], r["fr"]) != (fo, fr):
                raise RuntimeError(f"sys{sid} {r['day']} label mismatch")
            if r["r1"] != r["flow"]:
                raise RuntimeError(f"sys{sid} {r['day']} r1 != flow")
            if r["r2"] != combine_any(r, SUBRULES):
                raise RuntimeError(f"sys{sid} {r['day']} r2 boolean mismatch")
            if r["r2b"] != combine_any(r, SUBRULES + ("zy",)):
                raise RuntimeError(f"sys{sid} {r['day']} r2b boolean mismatch")
            r["day_dt"] = date.fromisoformat(r["day"])
    return data


def as_delay_rows(rows):
    return [{"day": r["day_dt"], "fo": r["fo"], "fr": r["fr"], "r2": r["r2"]} for r in rows]


def rate_pair(rows, pred, fn):
    sub = [r for r in rows if pred(r)]
    if not sub:
        return (0, 0, 0)
    vals = [fn(r) for r in sub]
    ass = [v for v in vals if v is not None]
    hits = sum(v is True for v in ass)
    un = len(sub) - len(ass)
    return (hits, len(ass), un)


def fmt_triplet(t):
    h, a, u = t
    if a == 0 and u == 0:
        return "NA"
    if a == 0:
        return f"0/0 (NA, un={u})"
    return f"{h:4d}/{a:4d} ({h/a:5.1%}, un={u:3d})"


def print_pooled_block(title, rows, sys_map, sids):
    print("\n" + "-" * 108)
    print(title)
    print("-" * 108)
    n_ok = sum(r["fr"] == 0 for r in rows)
    n_orig = sum(r["fo"] == 1 for r in rows)
    n_miss = sum(r["fo"] == 0 and r["fr"] == 1 for r in rows)
    n_all = sum(r["fr"] == 1 for r in rows)
    print(f"Systems={len(sids)}, days={len(rows)} (ok={n_ok}, orig={n_orig}, miss={n_miss}, all_fault={n_all})")
    for lbl, fn in [
        ("Rule1(flow)", lambda r: r["r1"]),
        ("Rule2(adapt)", lambda r: r["r2"]),
        ("Rule2b(+zy)", lambda r: r["r2b"]),
    ]:
        fa = fmt_triplet(rate_pair(rows, lambda r: r["fr"] == 0, fn))
        og = fmt_triplet(rate_pair(rows, lambda r: r["fo"] == 1, fn))
        mi = fmt_triplet(rate_pair(rows, lambda r: r["fo"] == 0 and r["fr"] == 1, fn))
        af = fmt_triplet(rate_pair(rows, lambda r: r["fr"] == 1, fn))
        print(f"  {lbl:12s} | FA: {fa:24s} | orig: {og:24s} | miss: {mi:24s} | ALL: {af}")
    print(f"  {'Controller':12s} | FA:    0/{n_ok:4d} ( 0.0% by def.)   "
          f"| orig: {n_orig:4d}/{n_orig:4d} (100.0% by def.) "
          f"| miss:    0/{n_miss:4d} ( 0.0% by def.)   "
          f"| ALL: {n_orig:4d}/{n_all:4d} ({n_orig/n_all:5.1%})")

    # Unweighted per-system macro averages (avoids domination by 1-2 long systems)
    for lbl, fn in [("Rule1", lambda r: r["r1"]), ("Rule2", lambda r: r["r2"])]:
        fa_r, og_r, mi_r, af_r = [], [], [], []
        for sid in sids:
            sr = sys_map[sid]["days"]
            for lst, pr in [
                (fa_r, lambda r: r["fr"] == 0),
                (og_r, lambda r: r["fo"] == 1),
                (mi_r, lambda r: r["fo"] == 0 and r["fr"] == 1),
                (af_r, lambda r: r["fr"] == 1),
            ]:
                h, a, _ = rate_pair(sr, pr, fn)
                if a > 0:
                    lst.append(h / a)
        print(f"  {lbl:5s} macro  | FA: {np.mean(fa_r):5.1%} (n={len(fa_r):2d})              "
              f"| orig: {np.mean(og_r):5.1%} (n={len(og_r):2d})              "
              f"| miss: {np.mean(mi_r):5.1%} (n={len(mi_r):2d})              "
              f"| ALL: {np.mean(af_r):5.1%} (n={len(af_r):2d})")

    # Single-rule & leave-one-out ablation
    print("  Ablation (single sub-rules & Rule2 minus one):")
    specs = [(k, (k,)) for k in SUBRULES + ("zy",)]
    specs += [(f"R2-{k}", tuple(x for x in SUBRULES if x != k)) for k in SUBRULES]
    for lbl, keys in specs:
        fn = (lambda ks: lambda r: combine_any(r, ks))(keys)
        fa = fmt_triplet(rate_pair(rows, lambda r: r["fr"] == 0, fn))
        og = fmt_triplet(rate_pair(rows, lambda r: r["fo"] == 1, fn))
        mi = fmt_triplet(rate_pair(rows, lambda r: r["fo"] == 0 and r["fr"] == 1, fn))
        af = fmt_triplet(rate_pair(rows, lambda r: r["fr"] == 1, fn))
        print(f"    {lbl:8s} | FA: {fa:24s} | orig: {og:24s} | miss: {mi:24s} | ALL: {af}")


def print_failure_taxonomy(title, rows):
    print("\n" + "-" * 108)
    print(title)
    print("-" * 108)
    n = len(rows)
    if n == 0:
        print("  (none)")
        return
    flags = [
        ("low_day_pumped (dp < 30; neg_dt unassessed)", lambda g: g["day_pumped"] < 30),
        ("night_pwm 30..119 min (below 120m freeze)", lambda g: 30 <= g["night_pwm"] < 120),
        ("noflow 5%..24.9% (pwm_vf>=30, below 25%)", lambda g: g["pwm_vf_n"] >= 30 and 0.05 <= g["pwm_noflow"] / g["pwm_vf_n"] < 0.25),
        ("collector overheat (TSA1 > 120 C)", lambda g: g["tsa1_gt120"] > 0),
        ("transient neg dT spike (med>=0, min<-10 C)", lambda g: g["med_day_dt"] is not None and g["med_day_dt"] >= 0 and g["min_day_dt"] is not None and g["min_day_dt"] < -10),
        ("zero/neg yield (ge_delta <= 0)", lambda g: g["ge_delta"] is not None and g["ge_delta"] <= 0),
        ("stuck sensor (TSA1/TSV/TSE/TW flat>=360m)", lambda g: max(g["flat_tsa1"], g["flat_tsv"], g["flat_tse"], g["flat_tw"]) >= 360),
        ("thermosiphon/off-pump flow (vf>0.5,pwm=0 >=60m)", lambda g: g["vf_gt0_pwm0"] >= 60),
        ("diag code 10 present (unnamed in PaSTS)", lambda g: "10" in g["diag"]),
        ("diag code 13/14/15 present (unnamed)", lambda g: any(c in g["diag"] for c in ("13", "14", "15"))),
        ("diag code 7 present (unnamed)", lambda g: "7" in g["diag"]),
        ("diag code 2/4/6 present (unnamed)", lambda g: any(c in g["diag"] for c in ("2", "4", "6"))),
        ("no diag code at all (empty diag)", lambda g: len(g["diag"]) == 0),
    ]
    print(f"  Days missed by frozen Rule 2: n={n} (non-exclusive features; codes unnamed in PaSTS metadata)")
    for lbl, fn in flags:
        c = sum(fn(r["diag"]) for r in rows)
        print(f"    {lbl:48s}: {c:3d}/{n:3d} ({c/n:5.1%})")
    # Check how many are completely silent across the 6 physical checks above
    phys_only = [flags[i][1] for i in (0, 1, 2, 3, 4, 5)]
    none_phys = sum(not any(fn(r["diag"]) for fn in phys_only) for r in rows)
    dc = Counter()
    for r in rows:
        for k in r["diag"]["diag"]:
            dc[k] += 1
    print(f"    {'none of first 6 physical flags fired':48s}: {none_phys:3d}/{n:3d} ({none_phys/n:5.1%})")
    print(f"    Top diag codes (day-presence): {dc.most_common(10)}")


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--oos-json", required=True)
    ap.add_argument("--orig-json", required=True)
    ap.add_argument("--reann", required=True)
    args = ap.parse_args()

    reann, splits = pc.load_reannotations(Path(args.reann))
    oos = load_and_verify_json(args.oos_json, reann, splits)
    orig = load_and_verify_json(args.orig_json, reann, splits)

    oos_sids = list(oos["target_order"])
    orig_test_sids = [s for s in orig["target_order"] if splits[s] == "test"]
    all_sys = {}
    all_sys.update(oos["systems"])
    all_sys.update(orig["systems"])

    print("=" * 108)
    print("P6 OUT-OF-SAMPLE VALIDATION OF FROZEN RULE 2 ON 12 ADDITIONAL PaSTS v2 TEST SYSTEMS")
    print("=" * 108)
    print("Rule source : projects/building-energy/pasts_check.py (FROZEN, ZERO threshold tuning)")
    print("Scope note  : NOT the unchanged NIST exchanger rule. Single manufacturer (Ritter Energie / Paradigma).")
    print("              Controller labels (fault_original) non-independent; reannotations.csv revised 0->1 only.")
    print(f"OOS HTTP tx : {oos['total_tx_bytes']:,d} B ({oos['total_tx_bytes']/1e6:.2f} MB) <= cap {oos['cap_bytes']/1e6:.0f} MB")
    print(f"Selection   : {oos['selection_rule']}")
    print("Reann verify: MD5 OK; exact day & (fo,fr) label match & exact r1/r2/r2b boolean checks passed for all 17 systems.")

    print("\n--- PROVENANCE & PER-SYSTEM RESULTS (OOS-12, size-ordered) ---")
    print("  sys   compMB   crc32     sha256[:12]  days ( ok/orig/miss) TE>0  | "
          "R1 FA / orig / miss          | R2 FA / orig / miss          | R2b FA/orig/miss | runs all/miss")
    oos_rows = []
    oos11_rows = []
    for sid in oos_sids:
        obj = oos["systems"][sid]
        rows = obj["days"]
        oos_rows.extend(rows)
        if sid != "007":
            oos11_rows.extend(rows)
        n_ok = sum(r["fr"] == 0 for r in rows)
        n_og = sum(r["fo"] == 1 for r in rows)
        n_mi = sum(r["fo"] == 0 and r["fr"] == 1 for r in rows)
        r1 = [rate_pair(rows, pr, lambda r: r["r1"]) for pr in (lambda r: r["fr"] == 0, lambda r: r["fo"] == 1, lambda r: r["fo"] == 0 and r["fr"] == 1)]
        r2 = [rate_pair(rows, pr, lambda r: r["r2"]) for pr in (lambda r: r["fr"] == 0, lambda r: r["fo"] == 1, lambda r: r["fo"] == 0 and r["fr"] == 1)]
        r2b = [rate_pair(rows, pr, lambda r: r["r2b"]) for pr in (lambda r: r["fr"] == 0, lambda r: r["fo"] == 1, lambda r: r["fo"] == 0 and r["fr"] == 1)]
        dr = as_delay_rows(rows)
        nr_a, nd_a, _ = pc.incident_delays(dr, lambda r: r["fr"] == 1, "r2")
        nr_m, nd_m, _ = pc.incident_delays(dr, lambda r: r["fo"] == 0 and r["fr"] == 1, "r2")
        te_flag = "YES" if obj["meta"]["total_te_nonempty"] > 0 else "no "
        print(f"  {sid}  {obj['comp_bytes']/1e6:5.2f}MB  {obj['crc32']}  {obj['sha256'][:12]}  "
              f"{len(rows):4d} ({n_ok:3d}/{n_og:3d}/{n_mi:2d})  {te_flag}  | "
              f"{r1[0][0]:3d}/{r1[0][1]:3d} {r1[1][0]:3d}/{r1[1][1]:3d} {r1[2][0]:2d}/{r1[2][1]:2d} (u={r1[0][2]+r1[1][2]+r1[2][2]:2d}) | "
              f"{r2[0][0]:3d}/{r2[0][1]:3d} {r2[1][0]:3d}/{r2[1][1]:3d} {r2[2][0]:2d}/{r2[2][1]:2d} (u={r2[0][2]+r2[1][2]+r2[2][2]:2d}) | "
              f"{r2b[0][0]:3d} {r2b[1][0]:3d} {r2b[2][0]:2d}     | {nd_a:2d}/{nr_a:2d}  {nd_m:2d}/{nr_m:2d}")

    orig4_rows = [r for sid in orig_test_sids for r in orig["systems"][sid]["days"]]
    pooled16_rows = oos_rows + orig4_rows
    pooled16_sids = oos_sids + orig_test_sids
    oos11_sids = [s for s in oos_sids if s != "007"]

    print_pooled_block("POOLED OOS-12 (fresh out-of-sample relabelled test systems)", oos_rows, all_sys, oos_sids)
    print_pooled_block("SENSITIVITY: OOS-11 (excluding neg_dt outlier sys007)", oos11_rows, all_sys, oos11_sids)
    print_pooled_block("BASELINE: WAVE 3b ORIG-4 (sys036, sys027, sys005, sys037)", orig4_rows, all_sys, orig_test_sids)
    print_pooled_block("POOLED 16 TEST SYSTEMS (OOS-12 + ORIG-4; 640/2,170 = 29.5% of missed days)", pooled16_rows, all_sys, pooled16_sids)

    # Pooled incident-run delays (Rule 2)
    print("\n--- INCIDENT-RUN DETECTION & DELAY (Rule 2) ---")
    for lbl, sids in [("OOS-12", oos_sids), ("OOS-11 (no 007)", oos11_sids), ("ORIG-4", orig_test_sids), ("POOLED-16", pooled16_sids)]:
        for tlbl, tfn in [("all_fault", lambda r: r["fr"] == 1), ("miss(0,1)", lambda r: r["fo"] == 0 and r["fr"] == 1)]:
            tot_r, tot_d, all_del = 0, 0, []
            for sid in sids:
                nr, nd, ds = pc.incident_delays(as_delay_rows(all_sys[sid]["days"]), tfn, "r2")
                tot_r += nr
                tot_d += nd
                all_del.extend(ds)
            dstr = f"med={np.median(all_del):.0f}d, max={max(all_del)}d" if all_del else "none"
            print(f"  {lbl:16s} {tlbl:10s}: {tot_d:3d}/{tot_r:3d} runs ({tot_d/tot_r:5.1%}) | {dstr}")

    # sys007 neg_dt diagnostic summary
    s007 = oos["systems"]["007"]["days"]
    print("\n--- OUTLIER DIAGNOSIS: sys007 (139/148 = 93.9% of OOS-12 false alarms) ---")
    for grp, pr in [
        ("FA(0,0, R2=T)", lambda r: r["fr"] == 0 and r["r2"] is True),
        ("TN(0,0, R2=F)", lambda r: r["fr"] == 0 and r["r2"] is False),
        ("ORIG(1,1)", lambda r: r["fo"] == 1),
        ("MISS(0,1)", lambda r: r["fo"] == 0 and r["fr"] == 1),
    ]:
        sub = [r for r in s007 if pr(r)]
        dts = sorted(r["diag"]["med_day_dt"] for r in sub if r["diag"]["med_day_dt"] is not None)
        ge_pos = sum((r["diag"]["ge_delta"] or 0) > 0 for r in sub)
        dp_lt30 = sum(r["diag"]["day_pumped"] < 30 for r in sub)
        p10, med, p90 = (np.percentile(dts, [10, 50, 90]) if dts else (None, None, None))
        dt_s = f"[{p10:.2f}, {med:.2f}, {p90:.2f}]" if dts else "NA"
        print(f"  {grp:14s}: n={len(sub):3d} med_day_dt[p10,med,p90]={dt_s:22s} ge>0={ge_pos:3d}/{len(sub):3d} dp<30={dp_lt30:2d}/{len(sub):3d}")

    # TE availability across all 17 inspected systems
    te_sys = [sid for sid in sorted(all_sys) if all_sys[sid]["meta"]["total_te_nonempty"] > 0]
    print(f"\n--- TE SENSOR AVAILABILITY ACROSS ALL 17 INSPECTED SYSTEMS ---")
    print(f"  Populated TE (>0 non-empty rows): {te_sys} (sys045 has {all_sys['045']['meta']['total_te_nonempty']:,d} rows; other 16 have 0)")

    # Failure taxonomy on missed days
    oos_miss_01 = [r for r in oos_rows if r["fo"] == 0 and r["fr"] == 1 and r["r2"] is not True]
    oos_miss_11 = [r for r in oos_rows if r["fo"] == 1 and r["r2"] is not True]
    p16_miss_01 = [r for r in pooled16_rows if r["fo"] == 0 and r["fr"] == 1 and r["r2"] is not True]
    p16_miss_11 = [r for r in pooled16_rows if r["fo"] == 1 and r["r2"] is not True]
    print_failure_taxonomy("POST-HOC FAILURE TAXONOMY: OOS-12 MISSED (0,1) DAYS", oos_miss_01)
    print_failure_taxonomy("POST-HOC FAILURE TAXONOMY: OOS-12 MISSED ORIG (1,1) DAYS", oos_miss_11)
    print_failure_taxonomy("POST-HOC FAILURE TAXONOMY: POOLED-16 MISSED (0,1) DAYS", p16_miss_01)
    print_failure_taxonomy("POST-HOC FAILURE TAXONOMY: POOLED-16 MISSED ORIG (1,1) DAYS", p16_miss_11)

    print(f"\nCompleted in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
