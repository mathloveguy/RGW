"""Standalone reproducer for FLASC-01 (NatLabRockies/flasc).

df_downsample(..., min_periods=k) (time_operations.py:196-198) builds N_counts
with column names ending in '_N' (e.g. 'ws_N', 'wd_sin_N') and executes
df_mean[N_counts < min_periods] = None against df_mean ('ws', 'wd'). Because
column labels do not match, min_periods > 1 silently masks nothing.
"""
from datetime import timedelta as td
import numpy as np
import pandas as pd
from flasc.data_processing.time_operations import df_downsample


def main():
    idx = pd.date_range("2024-01-01 00:00", periods=10, freq="1min")
    df = pd.DataFrame({
        "time": idx,
        "ws": [5.0, np.nan, np.nan, np.nan, np.nan, 6.0, 6.0, 6.0, 6.0, 6.0],
        "wd": [30.0, np.nan, np.nan, np.nan, np.nan, 40.0, 40.0, 40.0, 40.0, 40.0],
    })
    ds = df_downsample(df, cols_angular=["wd"], window_width=td(minutes=5), min_periods=4)
    print(ds)
    assert pd.isna(ds.loc[0, "ws"]), f"Expected bin 0 ws=NaN with 1/5 valid < min_periods=4, got {ds.loc[0, 'ws']}"
    assert pd.isna(ds.loc[0, "wd"]), f"Expected bin 0 wd=NaN with 1/5 valid < min_periods=4, got {ds.loc[0, 'wd']}"
    assert np.isclose(ds.loc[1, "ws"], 6.0)
    assert np.isclose(ds.loc[1, "wd"], 40.0)


if __name__ == "__main__":
    main()
