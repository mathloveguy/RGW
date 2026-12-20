#!/usr/bin/env python3
"""Full-year 8,760-h PV+storage SOC rainflow benchmark for CYDETS-01.

Constructs a realistic deterministic 1-year hourly battery SOC trace (starting
at overnight minimum SOC=0.15, diurnal solar charge/evening discharge cycles
plus multi-day cloudy/windy arbitrage swings) and compares unpatched vs patched
`detect_cycles()` on cycle count, equivalent full cycles (EFC), DoD distribution,
and a Wöhler-style relative fatigue proxy sum(DoD^2). Also checks time-reversal
invariance on the 8,760-h trace!
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np


def synth_soc(hours: int = 8760, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = np.arange(hours, dtype=float)
    # Diurnal PV+storage cycle starting at 01:00 overnight low (not a peak!).
    diurnal = -0.35 * np.cos(2 * np.pi * (t - 2.0) / 24.0)
    seasonal = 0.08 * np.sin(2 * np.pi * (t / 24.0 - 80.0) / 365.0)
    syn = np.zeros(hours)
    for i in range(1, hours):
        syn[i] = 0.94 * syn[i - 1] + 0.045 * rng.normal()
    soc = np.clip(0.50 + diurnal + seasonal + syn, 0.05, 0.98)
    # Ensure start point is strictly below next peak (typical overnight battery state).
    soc[0] = 0.15
    soc[1] = 0.25
    return soc


def summarize_cycles(df) -> dict:
    doc = df["doc"].to_numpy(dtype=float)
    return {
        "n_cycles": int(len(doc)),
        "efc_sum_doc": float(doc.sum()),
        "mean_doc": float(doc.mean()) if len(doc) else 0.0,
        "max_doc": float(doc.max()) if len(doc) else 0.0,
        "fatigue_sum_doc_sq": float((doc ** 2).sum()),
        "first_t_start": int(df.iloc[0]["t_start"]) if len(df) else -1,
        "first_doc": float(doc[0]) if len(doc) else 0.0,
    }


def run_benchmark(repo: Path) -> dict:
    sys.path.insert(0, str(repo / "src"))
    from cydets.algorithm import detect_cycles

    soc = synth_soc()
    fwd = summarize_cycles(detect_cycles(soc))
    rev = summarize_cycles(detect_cycles(soc[::-1]))
    # Also test a 1-day diurnal slice (common short-horizon check) and reversed-start evening SOC.
    day_fwd = summarize_cycles(detect_cycles(soc[:24]))
    day_rev = summarize_cycles(detect_cycles(soc[:24][::-1]))
    return {
        "year_8760h_fwd": fwd,
        "year_8760h_rev": rev,
        "year_efc_rev_diff": fwd["efc_sum_doc"] - rev["efc_sum_doc"],
        "day_24h_fwd": day_fwd,
        "day_24h_rev": day_rev,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(args.repo), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
