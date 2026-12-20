"""Minimal reproducer for NatLabRockies/floris FLORIS-01: TurbOPark np.min bug.

Pinned commit: 8bcbbb1fbb11d0ae82c2ab4dd36fe0324e90b5b0 (v4.7)

Root cause:
    In floris/core/wake_velocity/turbopark.py:106-108, the initial wake width
    saturation uses `np.min(..., 3, keepdims=True)` (reducing over axis 3)
    instead of `np.minimum(..., 3.0)` (clamping to 3.0, matching
    turboparkgauss.py:116 and the reference MATLAB implementation). For high
    thrust coefficients (e.g. Ct = 0.99), epsilon jumps from 0.4330 to 0.5863
    (+35.4%), distorting downstream wake deficits.

Usage:
    python -B repro_floris_01_turbopark_clamp.py
    python -B repro_floris_01_turbopark_clamp.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

from floris.core.wake_velocity.turbopark import TurbOParkVelocityDeficit


def run_case() -> float:
    tp = TurbOParkVelocityDeficit()
    cts = np.array([[[[0.99]], [[0.00001]]]])
    x = np.array([[[[0.0]], [[500.0]]]])
    y = np.zeros_like(x)
    z = np.full_like(x, 90.0)
    u_init = np.full_like(x, 8.0)
    ti = np.full_like(x, 0.06)
    diam = np.full_like(x, 100.0)
    defl = np.zeros_like(x)

    delta = tp.function(
        x_i=x[:, 1:2],
        y_i=y[:, 1:2],
        z_i=z[:, 1:2],
        ambient_turbulence_intensities=ti,
        Cts=cts.copy(),
        rotor_diameter_i=diam[:, 1:2],
        rotor_diameters=diam,
        i=1,
        deflection_field=defl,
        x=x,
        y=y,
        z=z,
        u_initial=u_init,
    )
    return float(delta[0, 1, 0, 0])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    delta = run_case()
    # Reference delta computed independently with clamped epsilon=0.25*sqrt(3.0)
    # vs unclamped epsilon=0.25*sqrt(5.5).
    print(f"TurbOPark delta at T1 (Ct=0.99, x=5D) = {delta:.6f}")
    if args.verify_fix:
        assert delta > 0.16, f"Expected larger deficit with clamped eps=0.433, got {delta}"
        print("RESULT: FIX VERIFIED")
    else:
        assert np.isclose(delta, 0.136868, atol=1e-4), f"Unexpected unpatched delta={delta}"
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
