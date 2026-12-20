"""Minimal reproducer for NatLabRockies/floris FLORIS-02.

Pinned commit: 8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0 (v4.7)

Root cause:
    In floris/core/turbine/operation_models.py:353-360,
    `SimpleDeratingTurbine.thrust_coefficient()`:
      1. Calls `SimpleTurbine.power(...)` without forwarding `average_method`
         or `cubature_weights`, corrupting `Ct` under non-default averaging.
      2. Computes `power_setpoints / base_powers` without guarding
         `base_powers == 0`, yielding `NaN` when wind speed is below cut-in
         (or above cut-out) and `power_setpoints == 0`.

Usage:
    python -B repro_floris_02_simple_derating_ct.py
    python -B repro_floris_02_simple_derating_ct.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

from floris.core.turbine.operation_models import SimpleDeratingTurbine


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    ptt = {
        "wind_speed": np.array([0.0, 3.0, 10.0, 25.0]),
        "power": np.array([0.0, 0.0, 2000.0, 2000.0]),
        "thrust_coefficient": np.array([0.0, 0.8, 0.8, 0.2]),
        "ref_air_density": 1.225,
    }
    vel_low = np.full((1, 1, 3, 3), 2.0)
    ct_zero_wind = float(
        SimpleDeratingTurbine.thrust_coefficient(ptt, vel_low, 1.225, np.array([[0.0]]))[0, 0]
    )

    vel_shear = np.array([[[[4.0, 6.0, 8.0], [4.0, 6.0, 8.0], [4.0, 6.0, 8.0]]]])
    ct_simple = float(
        SimpleDeratingTurbine.thrust_coefficient(
            ptt, vel_shear, 1.225, np.array([[500e3]]), average_method="simple-mean"
        )[0, 0]
    )
    # At simple-mean 6.0 m/s: base_power = (3/7)*2000e3 = 857142.857 W, base_Ct = 0.8
    # Expected Ct = (500000 / 857142.857) * 0.8 = 0.466667.
    expected_ct_simple = (500e3 / ((3.0 / 7.0) * 2000e3)) * 0.8
    print(f"below cut-in (setpoint=0): Ct={ct_zero_wind}")
    print(f"simple-mean shear (500 kW): Ct={ct_simple:.6f} (expected={expected_ct_simple:.6f})")

    if args.verify_fix:
        assert np.isclose(ct_zero_wind, 0.0, atol=1e-9)
        assert np.isclose(ct_simple, expected_ct_simple, rtol=1e-5)
        print("RESULT: FIX VERIFIED")
    else:
        assert np.isnan(ct_zero_wind)
        assert abs(ct_simple - expected_ct_simple) / expected_ct_simple > 0.10
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
