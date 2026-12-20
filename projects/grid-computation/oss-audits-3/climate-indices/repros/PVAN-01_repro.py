"""Standalone reproducer for PVAN-01: daytime.power_or_irradiance crashes when clipping is a pd.Series."""

import sys

import numpy as np
import pandas as pd
from pvanalytics.features import daytime


def main() -> int:
    # Isolate line 224 (`clipping or False`) from upstream pandas 3.1 RollingGroupby issue #240 / PR #241.
    if not hasattr(pd.core.window, "RollingGroupby"):
        import pandas.api.typing

        pd.core.window.RollingGroupby = pandas.api.typing.RollingGroupBy

    idx = pd.date_range("2020-01-01", periods=7 * 24, freq="h", tz="UTC")
    power = pd.Series(np.maximum(0.0, np.sin(np.linspace(0, 14 * np.pi, len(idx)))), index=idx)
    clipping = pd.Series(False, index=idx)
    clipping.iloc[12] = True

    try:
        mask = daytime.power_or_irradiance(power, clipping=clipping)
    except ValueError as exc:
        print(f"pandas={pd.__version__}, FAIL: {type(exc).__name__}: {exc}")
        return 1

    print(f"pandas={pd.__version__}, PASS: returned boolean mask with {int(mask.sum())} daytime hours, clipping[12]={bool(mask.iloc[12])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
