"""Standalone reproducer for PVDEG-02: dew_yield squares elevation on linear Beysens (2016) Eq. (5) term.

Expected on unpatched NatLabRockies/PVDegradationTools main @ 3e77ab77ba804e592112380d713673b1f3880054: exit 1.
Expected after applying patches/PVDEG-02.patch: exit 0.
"""

import sys
import numpy as np
import pvdeg


def beysens_2016_eq5(elevation: float, dew_point: float, dry_bulb: float, wind_speed: float, n: float) -> float:
    return (1 / 12) * (
        0.37
        * (
            1
            + 0.204323 * elevation
            - 0.0238893 * elevation**2
            - (18.0132 - 1.04963 * elevation + 0.21891 * elevation**2) * (1e-3 * dew_point)
        )
        * (((dew_point + 273.15) / 285) ** 4)
        * (1 - n / 8)
        + 0.06 * (dew_point - dry_bulb) * (1 + 100 * (1 - np.exp(-((wind_speed / 4.4) ** 20))))
    )


def main() -> int:
    failed = False
    for elev in (0.0, 1.0, 2.0, 3.0):
        actual = pvdeg.humidity.dew_yield(
            elevation=elev, dew_point=10.0, dry_bulb=12.0, wind_speed=2.0, n=0.0
        )
        expected = beysens_2016_eq5(elev, 10.0, 12.0, 2.0, 0.0)
        pct = (actual - expected) / expected * 100.0
        print(f"elev={elev:.1f} km: actual={actual:.8f}, expected={expected:.8f}, diff={pct:+.2f}%")
        if not np.isclose(actual, expected, rtol=1e-12, atol=1e-12):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
