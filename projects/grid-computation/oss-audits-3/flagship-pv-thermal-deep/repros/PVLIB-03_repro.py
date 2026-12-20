"""Reproducer for PVLIB-03: _extract_sdm_params() calls 3-argument
np.logical_and(u, ee > 400, ~nans), passing ~nans as the out= buffer instead
of a third operand.

Exits 1 on unpatched HEAD (ebdc82bd1b5bf2d176cb3fc3b2b8e05030d01a5e), 0 when patched.
"""

import sys

import numpy as np
from scipy import constants

from pvlib.ivtools.sdm._fit_desoto_pvsyst_sandia import _extract_sdm_params


def main() -> int:
    failed = False
    ee = np.array([1000.0, 800.0, 600.0, 500.0, 900.0])
    tc = np.array([25.0, 25.0, 25.0, 25.0, 25.0])
    iph = np.array([9.0, 7.2, 5.4, 4.5, 8.1])
    io = np.array([1e-9] * 5)
    n = np.array([1.2] * 5)
    u = np.array([True, True, True, True, True])
    specs = {"alpha_sc": 0.004}
    const = {"E0": 1000.0, "T0": 25.0, "k": constants.k, "q": constants.e}

    # Case 1: NaN in rsh leaks into sm.RLM and crashes
    rs1 = np.array([0.3, 0.3, 0.3, 0.3, 0.3])
    rsh1 = np.array([300.0, np.nan, 350.0, 400.0, 320.0])
    try:
        res1 = _extract_sdm_params(ee, tc, iph, io, rs1, rsh1, n, u, specs, const, model="desoto")
        print(f"PVLIB-03 case 1 OK: R_sh_ref={res1['R_sh_ref']:.6f}, R_s={res1['R_s']:.6f}")
    except Exception as exc:
        print(f"PVLIB-03 case 1 FAIL (rsh NaN): {type(exc).__name__}: {exc}")
        failed = True

    # Case 2: NaN in rs silently yields R_s = nan
    rs2 = np.array([0.3, 0.3, np.nan, 0.3, 0.3])
    rsh2 = np.array([300.0, 320.0, 350.0, 400.0, 310.0])
    res2 = _extract_sdm_params(ee, tc, iph, io, rs2, rsh2, n, u, specs, const, model="desoto")
    print(f"PVLIB-03 case 2 (rs NaN): R_s={res2['R_s']}")
    if not np.isfinite(res2["R_s"]):
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
