"""Standalone reproducer for WPL-01 (wind-python/windpowerlib @ 191d8ca8).

WindTurbine.__init__() calls sort_values(by="wind_speed") on user-supplied
power_curve and power_coefficient_curve DataFrames without assigning the
result or resetting the index, so unsorted curves remain unsorted and
np.interp() silently returns wrong (e.g. zero) power output.
"""
import numpy as np
import pandas as pd
from windpowerlib import WindTurbine
from windpowerlib.power_output import power_coefficient_curve, power_curve


def main():
    pc_unsorted = pd.DataFrame(
        {
            "wind_speed": [25.0, 10.0, 3.0, 0.0, 14.0, 25.1],
            "value": [3.0e6, 1.5e6, 0.0, 0.0, 3.0e6, 0.0],
        }
    )
    pc_sorted = pc_unsorted.sort_values("wind_speed").reset_index(drop=True)
    ws = np.array([5.0, 8.0, 10.0, 12.0, 20.0])

    wt_unsorted = WindTurbine(
        hub_height=100,
        nominal_power=3.0e6,
        power_curve=pc_unsorted.copy(),
        path=None,
    )
    wt_sorted = WindTurbine(
        hub_height=100,
        nominal_power=3.0e6,
        power_curve=pc_sorted.copy(),
        path=None,
    )

    p_actual = power_curve(
        ws, wt_unsorted.power_curve["wind_speed"], wt_unsorted.power_curve["value"]
    )
    p_expected = power_curve(
        ws, wt_sorted.power_curve["wind_speed"], wt_sorted.power_curve["value"]
    )
    print("power_curve sorted?:", wt_unsorted.power_curve["wind_speed"].is_monotonic_increasing)
    print("P actual   [W]:", p_actual.tolist())
    print("P expected [W]:", p_expected.tolist())

    cp_unsorted = pd.DataFrame(
        {
            "wind_speed": [15.0, 8.0, 3.0, 0.0],
            "value": [0.2, 0.45, 0.0, 0.0],
        }
    )
    cp_sorted = cp_unsorted.sort_values("wind_speed").reset_index(drop=True)
    wt_cp_unsorted = WindTurbine(
        hub_height=100,
        rotor_diameter=100,
        power_coefficient_curve=cp_unsorted.copy(),
        path=None,
    )
    cp_p_actual = power_coefficient_curve(
        np.array([6.0, 8.0, 10.0]),
        wt_cp_unsorted.power_coefficient_curve["wind_speed"],
        wt_cp_unsorted.power_coefficient_curve["value"],
        rotor_diameter=100,
        density=1.225,
    )
    cp_p_expected = power_coefficient_curve(
        np.array([6.0, 8.0, 10.0]),
        cp_sorted["wind_speed"],
        cp_sorted["value"],
        rotor_diameter=100,
        density=1.225,
    )
    print("cp_curve sorted?:", wt_cp_unsorted.power_coefficient_curve["wind_speed"].is_monotonic_increasing)
    print("Cp P actual   [W]:", cp_p_actual.tolist())
    print("Cp P expected [W]:", cp_p_expected.tolist())

    assert wt_unsorted.power_curve["wind_speed"].is_monotonic_increasing
    assert wt_cp_unsorted.power_coefficient_curve["wind_speed"].is_monotonic_increasing
    assert np.allclose(p_actual, p_expected)
    assert np.allclose(cp_p_actual, cp_p_expected)


if __name__ == "__main__":
    main()
