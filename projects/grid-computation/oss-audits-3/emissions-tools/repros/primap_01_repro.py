"""Standalone reproducer for PRIMAP-01.

GlobalLSStrategy.fill ignores self.allow_negative in both branches:
1. allow_shift=True, allow_negative=True unconditionally raises
   StrategyUnableToProcess on negative harmonized series (e.g. CO2 sinks).
2. allow_shift=False, allow_negative=False never checks for negative
   harmonized values and silently fills negative emissions.

Exits 1 on unpatched HEAD, 0 when fixed.
"""

from __future__ import annotations

import sys

import numpy as np
import xarray as xr

import primap2.csg
from primap2.csg._strategies.exceptions import StrategyUnableToProcess


def make_ts(value: float) -> xr.DataArray:
    years = np.array(["1850", "1851", "1852", "1853", "1854"], dtype="datetime64[ns]")
    return xr.DataArray(
        np.full(len(years), value, dtype=float),
        dims=["time"],
        coords={"time": years},
    )


def main() -> int:
    failures: list[str] = []

    # Case A: allow_shift=True, allow_negative=True with negative sink series.
    ts_neg = make_ts(-10.0)
    ts_neg[0] = np.nan
    ts_neg[1:5] = -5.0
    fill_neg = make_ts(-2.0)
    fill_neg[0:5] = -1.0
    try:
        res_ts, _ = primap2.csg.GlobalLSStrategy(
            allow_shift=True, allow_negative=True
        ).fill(ts=ts_neg, fill_ts=fill_neg, fill_ts_repr="B")
        val = float(res_ts[0].data)
        print(f"Case A (shift=True, allow_negative=True): OK, filled ts[0]={val}")
    except StrategyUnableToProcess as exc:
        msg = (
            "Case A (shift=True, allow_negative=True) rejected valid negative "
            f"data with StrategyUnableToProcess: {exc.reason}"
        )
        print(msg)
        failures.append(msg)

    # Case B: allow_shift=False, allow_negative=False with negative fill value.
    ts_pos = make_ts(10.0)
    ts_pos[0] = np.nan
    fill_mixed = make_ts(2.0)
    fill_mixed[0] = -5.0
    try:
        res_ts, _ = primap2.csg.GlobalLSStrategy(
            allow_shift=False, allow_negative=False
        ).fill(ts=ts_pos, fill_ts=fill_mixed, fill_ts_repr="B")
        val = float(res_ts[0].data)
        msg = (
            "Case B (shift=False, allow_negative=False) silently filled "
            f"negative value ts[0]={val} instead of raising StrategyUnableToProcess"
        )
        print(msg)
        failures.append(msg)
    except StrategyUnableToProcess as exc:
        print(
            "Case B (shift=False, allow_negative=False): OK, raised "
            f"StrategyUnableToProcess: {exc.reason}"
        )

    if failures:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
