"""Minimal reproducer for NatLabRockies/floris FLORIS-03: AWCTurbine raise UserWarning.

Pinned commit: 8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0 (v4.7)

Root cause:
    In floris/core/turbine/operation_models.py:545 and :555,
    `AWCTurbine.power()` executes `raise UserWarning(...)` instead of
    `warnings.warn(..., UserWarning)`, crashing execution on above-rated wind
    speeds or unsupported AWC modes rather than warning (line 547 literally
    states "Returning baseline power.").

Usage:
    python -B repro_floris_03_awc_raise_warning.py
    python -B repro_floris_03_awc_raise_warning.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys
import warnings

import numpy as np

from floris.core.turbine.operation_models import AWCTurbine


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    ptt = {
        "wind_speed": np.array([0.0, 3.0, 10.0, 25.0]),
        "power": np.array([0.0, 0.0, 2000.0, 2000.0]),
        "thrust_coefficient": np.array([0.0, 0.8, 0.8, 0.2]),
        "ref_air_density": 1.225,
        "helix_a": 1.0,
        "helix_power_b": 0.01,
        "helix_power_c": 0.0,
    }
    vel = np.full((1, 1, 3, 3), 12.0)

    if args.verify_fix:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            p_other = AWCTurbine.power(ptt, vel, 1.225, np.array([["other"]]), np.array([[2.0]]))
            p_rated = AWCTurbine.power(ptt, vel, 1.225, np.array([["helix"]]), np.array([[2.0]]))
        assert len(w) == 2 and all(issubclass(x.category, UserWarning) for x in w)
        assert np.isclose(p_other[0, 0], 2000e3)
        print(f"warnings emitted={len(w)}, p_other={p_other[0, 0]:.1f}, p_rated={p_rated[0, 0]:.1f}")
        print("RESULT: FIX VERIFIED")
    else:
        for mode in ("other", "helix"):
            try:
                AWCTurbine.power(ptt, vel, 1.225, np.array([[mode]]), np.array([[2.0]]))
                raise AssertionError(f"Expected UserWarning exception for mode={mode}")
            except UserWarning as exc:
                print(f"mode={mode} raised UserWarning: {exc}")
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
