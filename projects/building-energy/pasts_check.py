"""Evaluate an explicitly adapted P6 warning rule on 5 PaSTS v2 solar-thermal systems.

IMPORTANT — NOT the unchanged NIST NZERTF exchanger-temperature rule:
  PaSTS (Zenodo v2, DOI 10.5281/zenodo.25322190, CC BY 4.0, published 17 Dec 2026) has
  no irradiance sensor and no evident water-side exchanger pair, so the unchanged NIST
  rule from transfer.py cannot run. This script scores a FROZEN, explicitly adapted
  physical rule using PaSTS's own columns (pwm, VF, TSV, TSE, TW, GE, datetime) —
  calibrated on physics and healthy train system 035 (never tuned on test systems) —
  against BOTH the controller's original expert-system flag (fault_original) AND v2's
  engineer-relabelled ground truth (reannotations.csv: fault_reannotated, where two
  manufacturer engineers revised 2,170 previously fault-free days to faulty across 29
  test systems; missing and incorrect labels still remain).

Frozen rule definitions (never reading sto, diag, fst, Stat, Merk, or reannotations):
  Day eligibility: >= 1,200 valid 1-min rows out of 1,440.
  Sub-rules:
    flow      (Rule 1): P(VF <= 0.1 | pwm > 0) >= 0.25   [requires >= 30 pwm>0 mins w/ VF]
    night_pwm         : minutes(pwm > 0, hour in {22,23,0,1,2,3}) >= 120  [>= 300 valid night mins]
    neg_dT            : median(TSV - TSE | 08<=hr<=18, pwm>0, VF>0.1) < 0.0 C  [>= 30 such mins]
    tw_bound          : median(TW) <= 2.0 C or >= 110.0 C  [>= 1,200 valid TW mins]
    zero_yield        : (GE_last - GE_first) <= 0.0 on a day with >= 60 daytime pumped mins
  Combined rules:
    Rule 1  (flow_only)   : flow
    Rule 2  (adapted)     : flow OR night_pwm OR neg_dT OR tw_bound
    Rule 2b (+zero_yield) : Rule 2 OR zero_yield

Note on scope & caveats:
  - Single manufacturer (Ritter Energie / Paradigma); 5 rule-selected systems (25.2 MB
    compressed, HTTP-Range-extracted from 1.504 GB PaSTS.zip, CRC-32 verified).
  - Duplicate pair check: sys068 shares identical summary counts with sys005 and is excluded.
  - Only fault-free days were revisited in reannotations.csv; apparent non-incident warnings
    could include unrevisited true faults.

Run from the repository root:
    python3 -B projects/building-energy/pasts_check.py \\
        --data-dir workspace/agy/swarm_building_energy/pasts_sample
"""
import argparse
import csv
import hashlib
import math
import time
import zlib
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

REANN_MD5 = "a8648ac4031d864a5559e15c6a8b2d17"
EXPECTED_CRC = {
    "035": "cc2bc78c",  # train clean control (216 d, 0 orig, 0 miss)
    "036": "473de0d0",  # test (129 d, 2 orig, 10 miss)
    "027": "49027bad",  # test (270 d, 14 orig, 7 miss)
    "005": "85199e9a",  # test (366 d, 193 orig, 149 miss)
    "037": "9053c957",  # test (586 d, 181 orig, 405 miss)
}
SYSTEM_ORDER = ["035", "036", "027", "005", "037"]
NIGHT_HOURS = {22, 23, 0, 1, 2, 3}


def pf(s):
    if not s:
        return math.nan
    try:
        v = float(s)
        return v if math.isfinite(v) else math.nan
    except ValueError:
        return math.nan


def crc32_file(path):
    c = 0
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            c = zlib.crc32(chunk, c)
    return f"{c & 0xFFFFFFFF:08x}"


def load_reannotations(path):
    md5 = hashlib.md5(path.read_bytes()).hexdigest()
    if md5 != REANN_MD5:
        raise RuntimeError(f"reannotations.csv MD5 mismatch: {md5} != {REANN_MD5}")
    reann = {}
    splits = {}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            sid = r["system"].zfill(3)
            reann[(sid, r["date"])] = (int(r["fault_original"]), int(r["fault_reannotated"]))
            splits[sid] = r["dataset"]
    return reann, splits


def score_system(csv_path, sid, reann):
    days = defaultdict(lambda: {
        "n": 0, "n_night": 0, "n_tw": 0,
        "pwm_vf_n": 0, "pwm_noflow": 0,
        "night_pwm": 0, "day_pumped": 0,
        "day_dt": [], "tw": [], "ge": [],
    })
    with csv_path.open(newline="") as f:
        for r in csv.DictReader(f):
            day = r["day"]
            hr = int(r["datetime"][11:13])
            d = days[day]
            d["n"] += 1
            if hr in NIGHT_HOURS:
                d["n_night"] += 1
            pwm = pf(r["pwm"])
            vf = pf(r["VF"])
            tsv = pf(r["TSV"])
            tse = pf(r["TSE"])
            tw = pf(r["TW"])
            ge = pf(r["GE"])
            if math.isfinite(tw):
                d["n_tw"] += 1
                d["tw"].append(tw)
            if math.isfinite(ge):
                d["ge"].append(ge)
            if math.isfinite(pwm) and pwm > 0.0:
                if hr in NIGHT_HOURS:
                    d["night_pwm"] += 1
                if math.isfinite(vf):
                    d["pwm_vf_n"] += 1
                    if vf <= 0.1:
                        d["pwm_noflow"] += 1
                    elif 8 <= hr <= 18:
                        d["day_pumped"] += 1
                        if math.isfinite(tsv) and math.isfinite(tse):
                            d["day_dt"].append(tsv - tse)

    rows = []
    for day in sorted(days):
        d = days[day]
        fo, fr = reann[(sid, day)]
        elig = d["n"] >= 1200

        # Sub-rule assessability & triggers (None = unassessed)
        s_flow = (d["pwm_noflow"] / d["pwm_vf_n"] >= 0.25) if (elig and d["pwm_vf_n"] >= 30) else None
        s_night = (d["night_pwm"] >= 120) if (elig and d["n_night"] >= 300) else None
        s_dt = (float(np.median(d["day_dt"])) < 0.0) if (elig and len(d["day_dt"]) >= 30) else None
        if elig and d["n_tw"] >= 1200:
            mtw = float(np.median(d["tw"]))
            s_tw = (mtw <= 2.0 or mtw >= 110.0)
        else:
            s_tw = None
        if elig and d["day_pumped"] >= 60 and len(d["ge"]) >= 2:
            s_zy = (d["ge"][-1] - d["ge"][0]) <= 0.0
        else:
            s_zy = None

        r1 = s_flow
        # Rule 2 fires if ANY assessable component fires; unassessed only if ALL 4 are None
        r2_parts = [s_flow, s_night, s_dt, s_tw]
        r2 = True if any(x is True for x in r2_parts) else (False if any(x is False for x in r2_parts) else None)
        r2b_parts = r2_parts + [s_zy]
        r2b = True if any(x is True for x in r2b_parts) else (False if any(x is False for x in r2b_parts) else None)
        rows.append({
            "day": date.fromisoformat(day),
            "fo": fo, "fr": fr,
            "elig": elig,
            "flow": s_flow, "night": s_night, "neg_dt": s_dt, "tw": s_tw, "zy": s_zy,
            "r1": r1, "r2": r2, "r2b": r2b,
        })
    return rows


def incident_delays(rows, target_fn, rule_key):
    """Find contiguous calendar-day incident runs under target_fn; return (n_runs, n_det, delays)."""
    flagged_days = [r for r in rows if target_fn(r)]
    runs = []
    cur = []
    for r in flagged_days:
        if not cur or r["day"] == cur[-1]["day"] + timedelta(days=1):
            cur.append(r)
        else:
            runs.append(cur)
            cur = [r]
    if cur:
        runs.append(cur)
    delays = []
    n_det = 0
    for run in runs:
        hit = next((i for i, r in enumerate(run) if r[rule_key] is True), None)
        if hit is not None:
            n_det += 1
            delays.append(hit)
    return len(runs), n_det, delays


def rate_str(rows, pred, key):
    sub = [r for r in rows if pred(r)]
    if not sub:
        return "NA"
    ass = [r for r in sub if r[key] is not None]
    hits = sum(r[key] is True for r in ass)
    unass = len(sub) - len(ass)
    pct = f"{hits/len(ass):5.1%}" if ass else "  NA "
    return f"{hits:3d}/{len(ass):3d} ({pct}, un={unass})"


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True, help="Directory with reannotations.csv and system*.csv")
    args = ap.parse_args()
    d = Path(args.data_dir)
    reann, splits = load_reannotations(d / "reannotations.csv")

    print("=" * 96)
    print("P6 ADAPTED WARNING-RULE CHECK ON PaSTS v2 (5 RULE-SELECTED SYSTEMS, CRC-32 & MD5 VERIFIED)")
    print("=" * 96)
    print("Note: NOT the unchanged NIST exchanger-temperature rule (no irradiance, no water-side HX pair).")
    print("      Controller flags (fault_original) are non-independent; reannotations.csv revised 0->1 only.")

    all_rows_test = []
    all_rows_all = []
    for sid in SYSTEM_ORDER:
        p = d / f"system{sid}.csv"
        got_crc = crc32_file(p)
        if got_crc != EXPECTED_CRC[sid]:
            raise RuntimeError(f"system{sid}.csv CRC-32 mismatch: {got_crc} != {EXPECTED_CRC[sid]}")
        rows = score_system(p, sid, reann)
        all_rows_all.extend(rows)
        if splits[sid] == "test":
            all_rows_test.extend(rows)
        n_ok = sum(r["fr"] == 0 for r in rows)
        n_orig = sum(r["fo"] == 1 for r in rows)
        n_miss = sum(r["fo"] == 0 and r["fr"] == 1 for r in rows)
        print(f"\n--- sys{sid} [{splits[sid]}] crc={got_crc} days={len(rows)} "
              f"(ok={n_ok}, orig1={n_orig}, miss0->1={n_miss}) ---")
        for rk, rname in [("r1", "Rule1(flow)"), ("r2", "Rule2(adapt)"), ("r2b", "Rule2b(+zy)")]:
            print(f"  {rname:12s} | FA(0,0): {rate_str(rows, lambda r: r['fr']==0, rk):22s} "
                  f"| orig(1,1): {rate_str(rows, lambda r: r['fo']==1, rk):22s} "
                  f"| miss(0,1): {rate_str(rows, lambda r: r['fo']==0 and r['fr']==1, rk):22s}")
        # Sub-rule breakdown on miss(0,1) and FA(0,0)
        sub_s = []
        for sk in ("flow", "night", "neg_dt", "tw", "zy"):
            fa_h = sum(r["fr"] == 0 and r[sk] is True for r in rows)
            fa_a = sum(r["fr"] == 0 and r[sk] is not None for r in rows)
            mi_h = sum(r["fo"] == 0 and r["fr"] == 1 and r[sk] is True for r in rows)
            mi_a = sum(r["fo"] == 0 and r["fr"] == 1 and r[sk] is not None for r in rows)
            sub_s.append(f"{sk}[FA={fa_h}/{fa_a}, miss={mi_h}/{mi_a}]")
        print("  Sub-rules   : " + "  ".join(sub_s))
        # Incident-run detection delay for fault_reannotated==1 and missed(0,1)
        for tlbl, tfn in [("All faulty runs", lambda r: r["fr"] == 1), ("Missed(0->1) runs", lambda r: r["fo"] == 0 and r["fr"] == 1)]:
            nr, nd, dels = incident_delays(rows, tfn, "r2")
            if nr > 0:
                ds = f"med={np.median(dels):.0f}d, max={max(dels)}d" if dels else "none"
                print(f"  Rule2 delay ({tlbl:17s}): detected {nd}/{nr} runs ({ds})")

    print("\n" + "-" * 96)
    print("POOLED TEST SYSTEMS (sys036, sys027, sys005, sys037; excludes train control sys035)")
    print("-" * 96)
    for rk, rname in [("r1", "Rule1(flow)"), ("r2", "Rule2(adapt)"), ("r2b", "Rule2b(+zy)")]:
        print(f"  {rname:12s} | FA(0,0): {rate_str(all_rows_test, lambda r: r['fr']==0, rk):22s} "
              f"| orig(1,1): {rate_str(all_rows_test, lambda r: r['fo']==1, rk):22s} "
              f"| miss(0,1): {rate_str(all_rows_test, lambda r: r['fo']==0 and r['fr']==1, rk):22s} "
              f"| ALL_FAULT: {rate_str(all_rows_test, lambda r: r['fr']==1, rk)}")
    # Compare controller expert system explicitly against Rule 2 on ALL fault_reannotated==1
    n_tot_fault = sum(r["fr"] == 1 for r in all_rows_test)
    n_ctrl_hit = sum(r["fo"] == 1 for r in all_rows_test)
    print(f"  Controller   | FA(0,0):   0/390 ( 0.0% by def.)  "
          f"| orig(1,1): 390/390 (100.0% by def.)  "
          f"| miss(0,1):   0/571 ( 0.0% by def.)  "
          f"| ALL_FAULT: {n_ctrl_hit}/{n_tot_fault} ({n_ctrl_hit/n_tot_fault:5.1%})")
    # Also show clean train sys035 + test FA pooled
    print(f"  Rule2 FA incl. sys035 (train): {rate_str(all_rows_all, lambda r: r['fr']==0, 'r2')}")
    print(f"  Rule2b FA incl. sys035 (train): {rate_str(all_rows_all, lambda r: r['fr']==0, 'r2b')}")
    print(f"\nCompleted in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
