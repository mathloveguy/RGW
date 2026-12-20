"""Standalone reproducer for BLAST-02 (NatLabRockies/BLAST-Lite).

make_inputs_periodic() (blast/utils/functions.py:123-126) passes t_secs[idx:]
(length N) as xp and [soc[idx], soc[0]] (length 2) as fp to numpy.interp(),
raising ValueError whenever len(t_secs[idx:]) != 2.
"""
import numpy as np
from blast.utils.functions import make_inputs_periodic


def main():
    t_hr = np.arange(0, 48 * 3600, 3600.0)
    soc = np.linspace(0.2, 0.8, 48)
    temp = np.linspace(15.0, 30.0, 48)
    out = make_inputs_periodic(
        {"Time_s": t_hr, "SOC": soc.copy(), "Temperature_C": temp.copy()},
        interp_time_window_hours=6.0,
    )
    print("End SOC:", out["SOC"][-1], "Start SOC:", out["SOC"][0])
    assert np.isclose(out["SOC"][-1], out["SOC"][0])
    assert np.isclose(out["Temperature_C"][-1], out["Temperature_C"][0])


if __name__ == "__main__":
    main()
