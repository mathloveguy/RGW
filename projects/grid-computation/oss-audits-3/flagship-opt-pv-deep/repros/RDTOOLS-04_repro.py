"""Reproducer for RDTOOLS-04: aggregation_insol includes insolation from
timestamps where energy_normalized is NaN in the denominator.

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import numpy as np
import pandas as pd
from rdtools.aggregation import aggregation_insol


def main() -> int:
    idx = pd.date_range("2020-01-01", periods=4, freq="6h")
    energy_normalized = pd.Series([1.0, np.nan, 1.0, 1.0], index=idx)
    insolation = pd.Series([500.0, 500.0, 500.0, 500.0], index=idx)
    result = float(aggregation_insol(energy_normalized, insolation, frequency="D").iloc[0])
    print(f"aggregation_insol={result:.6f} (expected 1.000000)")
    return 0 if np.isclose(result, 1.0) else 1


if __name__ == "__main__":
    sys.exit(main())
