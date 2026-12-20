"""Minimal reproducer for NatLabRockies/rdtools RDTOOLS-01.

Pinned commit: b5eb6e2d76f18b07fbb61bc3901c2a3b06612073

Root cause:
    In rdtools/filtering.py:1035, `_tukey_fence(series, k=1.5)` computes
    `upper_fence = k * iqr + p75` but hardcodes `lower_fence = p25 - 1.5 * iqr`,
    ignoring caller-supplied `k`. In `directional_tukey_filter(series, k=4.0)`,
    symmetric negative vs positive deviations are filtered asymmetrically.

Usage:
    DYLD_LIBRARY_PATH=<venv-rdtools>/lib/python3.12/site-packages/sklearn/.dylibs \
      python -B repro_rdtools_01_tukey_lower_fence.py [--verify-fix]
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd

from rdtools.filtering import _tukey_fence, directional_tukey_filter


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    s = pd.Series([0.0, 0.0, 1.0, 1.0, 1.0, 2.0, 2.0, -3.0, 5.0])
    lo, hi = _tukey_fence(s, k=3.0)

    s_low = pd.Series(
        np.full(60, 1.0), index=pd.date_range("2020-01-01", periods=60, freq="D")
    )
    s_low.iloc[::2] = 0.99
    s_low.iloc[1::2] = 1.01
    s_high = s_low.copy()
    s_low.iloc[30] = 0.94
    s_high.iloc[30] = 1.06

    keep_low = bool(directional_tukey_filter(s_low, k=4.0).iloc[30])
    keep_high = bool(directional_tukey_filter(s_high, k=4.0).iloc[30])
    print(f"_tukey_fence(k=3.0) = ({lo:.1f}, {hi:.1f}) (expected (-6.0, 8.0))")
    print(f"directional_tukey_filter(k=4.0): keep(-0.06)={keep_low}, keep(+0.06)={keep_high}")

    if args.verify_fix:
        assert np.isclose(lo, -6.0) and np.isclose(hi, 8.0)
        assert keep_low is True and keep_high is True
        print("RESULT: FIX VERIFIED")
    else:
        assert np.isclose(lo, -3.0) and np.isclose(hi, 8.0)
        assert keep_low is False and keep_high is True
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
