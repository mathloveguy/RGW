"""Minimal reproducer for NatLabRockies/floris FLORIS-04: rotor_effective_velocity TypeError.

Pinned commit: 8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0 (v4.7)

Root cause:
    In floris/core/rotor_velocity.py:219-227, `rotor_effective_velocity()`
    passes 7 positional arguments (starting with `turbine_type_map`) to
    `rotor_velocity_tilt_cosine_correction()`, which accepts 6 arguments.
    Note: `rotor_effective_velocity()` has no internal callers in v4.7.

Usage:
    python -B repro_floris_04_rotor_effective_velocity.py
    python -B repro_floris_04_rotor_effective_velocity.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

from floris.core.rotor_velocity import rotor_effective_velocity


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    vel = np.array([[[[4.0, 6.0, 8.0], [4.0, 6.0, 8.0], [4.0, 6.0, 8.0]]]])
    try:
        out = rotor_effective_velocity(
            1.225,
            1.225,
            vel,
            np.zeros((1, 1)),
            np.full((1, 1), 5.0),
            np.full((1, 1), 5.0),
            np.full((1, 1), 1.88),
            np.full((1, 1), 1.88),
            None,
            np.zeros((1, 1), dtype=bool),
            np.array([["nrel_5MW"]]),
        )
        err = None
    except TypeError as exc:
        out = None
        err = str(exc)

    print(f"out={out}, err={err!r}")
    if args.verify_fix:
        assert err is None and out is not None
        assert np.isclose(out[0, 0], np.cbrt(np.mean(vel**3)), rtol=1e-6)
        print("RESULT: FIX VERIFIED")
    else:
        assert err is not None and "takes 6 positional arguments but 7 were given" in err
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
