"""Standalone reproducer for SCMDATA-02: RunGroupBy crashes on xarray 2026+ (ops.inject_reduce_methods removed)."""

import sys

import xarray as xr
from scmdata import ScmRun


def main() -> int:
    run = ScmRun(
        [[1.0, 2.0], [3.0, 4.0]],
        index=[2000, 2001],
        columns={
            "model": ["m", "m"],
            "scenario": ["s1", "s2"],
            "region": ["World", "World"],
            "variable": ["Temperature", "Temperature"],
            "unit": ["K", "K"],
        },
    )
    try:
        grouped = run.groupby("scenario").sum(axis=0)
        scaled = run * 2.0
    except AttributeError as exc:
        print(f"xarray={xr.__version__}, FAIL: {type(exc).__name__}: {exc}")
        return 1
    print(f"xarray={xr.__version__}, PASS: groupby().sum(axis=0) shape={grouped.shape}, scaled[0,0]={scaled.values[0, 0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
