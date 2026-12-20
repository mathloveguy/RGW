"""Standalone reproducer for FLASC-02 (NatLabRockies/flasc).

df_resample_by_interpolation(..., circular_cols=[]) (time_operations.py:390-396)
indexes circular_cols[0] without checking if the list is empty, raising
IndexError when no circular columns are present.
"""
import numpy as np
import pandas as pd
from flasc.data_processing.time_operations import df_resample_by_interpolation


def main():
    t = pd.date_range("2024-01-01 00:00", periods=5, freq="1min")
    df = pd.DataFrame({"time": t, "ws": [5.0, 6.0, 7.0, 8.0, 9.0]})
    out = df_resample_by_interpolation(df, t, circular_cols=[], verbose=False)
    print("PASS:", out["ws"].to_list())
    assert np.allclose(out["ws"].to_numpy(), [5.0, 6.0, 7.0, 8.0, 9.0])


if __name__ == "__main__":
    main()
