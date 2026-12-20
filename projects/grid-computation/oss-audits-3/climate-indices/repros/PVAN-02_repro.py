"""Standalone reproducer for PVAN-02: detect_data_shifts(..., filtering=False) raises UnboundLocalError."""

import sys
import types

import numpy as np
import pandas as pd
from pvanalytics.quality import data_shifts


def main() -> int:
    # Provide a minimal ruptures stub if the optional dependency is absent so execution reaches line 176.
    if "ruptures" not in sys.modules:
        try:
            import ruptures  # noqa: F401
        except ImportError:
            stub = types.ModuleType("ruptures")

            class _DummyAlgo:
                def __init__(self, *args, **kwargs):
                    self._n = 0

                def fit(self, arr):
                    self._n = len(arr)
                    return self

                def predict(self, **kwargs):
                    return [self._n]

            stub.Window = _DummyAlgo
            stub.BottomUp = _DummyAlgo
            sys.modules["ruptures"] = stub

    idx = pd.date_range("2020-01-01", periods=100, freq="D")
    series = pd.Series(np.linspace(100.0, 105.0, len(idx)), index=idx)

    try:
        res = data_shifts.detect_data_shifts(series, filtering=False)
    except UnboundLocalError as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1

    print(f"PASS: detect_data_shifts(filtering=False) returned len={len(res)}, flagged={int(res.sum())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
