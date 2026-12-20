"""Reproducer for CYDETS-01: oemof/cydets soc_find_start emits non-peak t_start=0.

Target: oemof/cydets @ 60241a29dc709d3194dae419cb44f8579192f1e0
File:   src/cydets/algorithm.py:332-334 (soc_find_start)

Run with:
  /tmp/rgw_oss_3/risk-iam-storage/venv-cydets/bin/python CYDETS-01_repro.py [repo_path]
Exits 1 on unpatched code, 0 on patched code.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_3/risk-iam-storage/cydets")
    sys.path.insert(0, str(repo / "src"))

    from cydets.algorithm import detect_cycles

    # Realistic battery SOC trace: starts at low endpoint 0.2 (not a peak),
    # rises to peak 0.8, discharges to 0.0, charges to 1.0, dips to 0.5, returns to 1.0.
    soc = [0.2, 0.8, 0.0, 1.0, 0.5, 1.0]
    cycles = detect_cycles(soc)

    # Time-reversal symmetry pair where doc changes from 0.833333 to 0.166667 (5x underestimate)
    fwd = [3, 2, 0, 0, 3, -3, 2, -2]
    rev = fwd[::-1]
    c_fwd = detect_cycles(fwd)
    c_rev = detect_cycles(rev)

    # Expected: cycle 0 starts at peak t=1 (SOC=0.8) with doc=0.8, not non-peak t=0 (SOC=0.2, doc=0.2)
    got_start = int(cycles.loc[0, "t_start"])
    got_doc = float(cycles.loc[0, "doc"])
    fwd_docs = sorted(np.round(c_fwd["doc"].to_numpy(), 8).tolist())
    rev_docs = sorted(np.round(c_rev["doc"].to_numpy(), 8).tolist())

    # Check VALUES with drop_zero_docs=False has no bogus [0, 6, 0, doc=0.0] row
    values = [0, 2, 1, 0.5, 2, 1.5, 3, 1, 0.8, 2.5, 0]
    c_val_all = detect_cycles(values, drop_zero_docs=False)
    has_bogus_zero = bool(((c_val_all["t_start"] == 0) & (c_val_all["doc"] == 0.0)).any())

    failed = False
    if got_start != 1 or not np.isclose(got_doc, 0.8):
        print(
            f"FAIL (SOC): t_start={got_start} (expected 1), doc={got_doc:.6f} "
            f"(expected 0.800000, distortion={got_doc - 0.8:+.6f} / {(got_doc / 0.8 - 1) * 100:+.1f}%)"
        )
        failed = True
    if fwd_docs != rev_docs:
        print(f"FAIL (reversal symmetry): fwd docs={fwd_docs} != rev docs={rev_docs}")
        failed = True
    if has_bogus_zero:
        print(f"FAIL (drop_zero_docs=False): bogus t_start=0, doc=0.0 row emitted:\n{c_val_all}")
        failed = True

    if failed:
        return 1

    print(f"PASS: SOC cycle 0 t_start={got_start}, doc={got_doc:.6f}; fwd==rev docs={fwd_docs}; no bogus t_start=0 row.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
