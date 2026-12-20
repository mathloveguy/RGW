"""Standalone reproducer for BLAST-03 (NatLabRockies/BLAST-Lite).

assemble_one_year_input() (blast/utils/functions.py:169) hardcodes 31104000 s
(360 days) instead of 365 * 24 * 3600 = 31536000 s, silently dropping 5 full
days (120 hours = 1.37%) of every annual input timeseries.
"""
import numpy as np
import pandas as pd
from blast.utils.functions import assemble_one_year_input


def main():
    t_yr = np.arange(0, 365 * 24, dtype=float) * 3600.0
    soc_df = pd.DataFrame({"Time_s": t_yr, "SOC": np.full(len(t_yr), 0.5)})
    clim_df = pd.DataFrame({"Time_s": t_yr, "Temperature_C": np.full(len(t_yr), 25.0)})
    out = assemble_one_year_input(soc_df, clim_df, time_interval=3600)
    print(f"rows={len(out)} (expected 8760), days={len(out)/24:.1f} (expected 365.0), max_Time_s={out['Time_s'].max()}")
    assert len(out) == 8760, f"Truncated annual input: got {len(out)} rows ({len(out)/24:.1f} days) instead of 8760"
    assert not out.isna().any().any()


if __name__ == "__main__":
    main()
