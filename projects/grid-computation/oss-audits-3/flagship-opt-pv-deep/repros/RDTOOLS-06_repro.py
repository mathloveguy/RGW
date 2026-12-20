"""Reproducer for RDTOOLS-06: CODSAnalysis._set_control_input rebinds the
local variable `cleaning_events` instead of mutating it in place, failing to
remove neighboring duplicate cleaning events.

Fails (exit 1) on unpatched HEAD; exits 0 once fixed.
"""
import sys
import warnings
import numpy as np
from rdtools.soiling import CODSAnalysis


class _DummyKF:
    x = np.array([0.9, 0.0])
    H = np.array([[1.0, 0.0]])
    F = np.array([[1.0, 1.0], [0.0, 1.0]])
    R = 0.001


def main() -> int:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cods = CODSAnalysis.__new__(CODSAnalysis)
        rm_local = np.array(
            [0.90, 0.90, 0.90, 0.90, 0.90, 0.99, 0.99, 0.99, 0.99, 0.99, 0.99]
        )
        cleaning_events = [10, 11, 12]
        cods._set_control_input(_DummyKF(), rm_local, 10, cleaning_events)
    print(f"cleaning_events after _set_control_input: {cleaning_events} (expected [10])")
    return 0 if cleaning_events == [10] else 1


if __name__ == "__main__":
    sys.exit(main())
