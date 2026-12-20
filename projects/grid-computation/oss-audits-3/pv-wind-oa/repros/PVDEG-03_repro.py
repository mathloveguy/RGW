"""Standalone reproducer for PVDEG-03: letid.carrier_factor / carrier_factor_wafer ignore meas_jsc for wafer studies.

Expected on unpatched NatLabRockies/PVDegradationTools main @ 3e77ab77ba804e592112380d713673b1f3880054: exit 1.
Expected after applying patches/PVDEG-03.patch: exit 0.
"""

import sys
import numpy as np
import pvdeg


def main() -> int:
    mp_ab = pvdeg.utilities.get_kinetics("D040")  # structure_ab == "wafer"
    mp_bc = pvdeg.utilities.get_kinetics("D041")  # structure_ab == "wafer", structure_bc == "wafer"

    cf_ab_40 = pvdeg.letid.carrier_factor(350, "ab", 20, 0.5, 40.0, 180, 90, mp_ab)
    cf_ab_20 = pvdeg.letid.carrier_factor(350, "ab", 20, 0.5, 20.0, 180, 90, mp_ab)
    cf_bc_40 = pvdeg.letid.carrier_factor(350, "bc", 20, 0.5, 40.0, 180, 90, mp_bc)
    cf_bc_20 = pvdeg.letid.carrier_factor(350, "bc", 20, 0.5, 20.0, 180, 90, mp_bc)
    w_ab_40 = pvdeg.letid.carrier_factor_wafer(350, "ab", 0.5, 40.0, 180, mp_ab)
    w_ab_20 = pvdeg.letid.carrier_factor_wafer(350, "ab", 0.5, 20.0, 180, mp_ab)
    w_bc_40 = pvdeg.letid.carrier_factor_wafer(350, "bc", 0.5, 40.0, 180, mp_bc)
    w_bc_20 = pvdeg.letid.carrier_factor_wafer(350, "bc", 0.5, 20.0, 180, mp_bc)

    print(f"carrier_factor(D040 ab): jsc=40 -> {cf_ab_40:.6f}, jsc=20 -> {cf_ab_20:.6f}, ratio={cf_ab_20 / cf_ab_40:.6f}")
    print(f"carrier_factor(D041 bc): jsc=40 -> {cf_bc_40:.6f}, jsc=20 -> {cf_bc_20:.6f}, ratio={cf_bc_20 / cf_bc_40:.6f}")
    print(f"carrier_factor_wafer(D040 ab): jsc=40 -> {w_ab_40:.6f}, jsc=20 -> {w_ab_20:.6f}, ratio={w_ab_20 / w_ab_40:.6f} (expected 0.500000)")
    print(f"carrier_factor_wafer(D041 bc): jsc=40 -> {w_bc_40:.6f}, jsc=20 -> {w_bc_20:.6f}, ratio={w_bc_20 / w_bc_40:.6f} (expected {0.5 ** mp_bc['x_bc']:.6f})")

    if (
        np.isclose(cf_ab_20 / cf_ab_40, 1.0)
        or np.isclose(cf_bc_20 / cf_bc_40, 1.0)
        or not np.isclose(w_ab_20 / w_ab_40, 0.5 ** mp_ab["x_ab"], rtol=1e-9)
        or not np.isclose(w_bc_20 / w_bc_40, 0.5 ** mp_bc["x_bc"], rtol=1e-9)
    ):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
