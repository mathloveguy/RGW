"""Reproducer for RDTOOLS-05: CODSAnalysis.run_bootstrap stores soiling_loss
upper bound as a fraction [0, 1] instead of percent [0, 100] in the
small_soiling_signal branch.

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import warnings
import numpy as np
import pandas as pd
from rdtools import soiling


def main() -> int:
    rng = np.random.default_rng(42)
    dates = pd.date_range("2018-01-01", periods=365 * 3, freq="D")
    pm = pd.Series(1.0 + rng.normal(0, 0.02, len(dates)), index=dates)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cods = soiling.CODSAnalysis(pm)
        df_out, _deg, sl_out = cods.run_bootstrap(
            reps=16, cleaning_sensitivity_alternatives=(0.5, 0.6)
        )
    expected_upper_pct = float((1 - df_out["soiling_ratio"]).mean() * 100.0)
    actual_upper = float(sl_out[2])
    print(
        f"small_soiling_signal={cods.small_soiling_signal} "
        f"soiling_loss[2]={actual_upper:.6f} "
        f"(expected {expected_upper_pct:.6f}%)"
    )
    if not cods.small_soiling_signal:
        print("Test precondition failed: small_soiling_signal was False")
        return 1
    return 0 if np.isclose(actual_upper, expected_upper_pct, rtol=1e-9) else 1


if __name__ == "__main__":
    sys.exit(main())
