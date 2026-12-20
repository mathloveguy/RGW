"""Standalone reproducer for ATLITE-03: horizontal influx_direct used as DNI in IEEE Std 738.

atlite/convert.py:1878-1890 feeds horizontal ds["influx_direct"] (fdir, W/m^2) into
IEEE Std 738 Eq. (8) `qs = alpha * Q * A * sin(Phi_s)` instead of direct normal
irradiance `influx_direct / sin(solar_altitude)`, understating solar heat gain by
1/sin(altitude) (2.00x at 30 deg, 3.86x at 15 deg) and overstating line ampacity.
"""

import sys

import numpy as np

from atlite.convert import convert_line_rating


def main() -> int:
    D = 0.02814
    Ts = 273 + 100
    epsilon = 0.8
    alpha = 0.8
    R = 9.39e-5
    psi = 90.0  # E-W conductor
    dni = 1027.0  # IEEE Std 738 sample case normal irradiance (W/m^2)

    base = {
        "temperature": 313.0,
        "wnd100m": 0.61,
        "height": 0.0,
        "wnd_azimuth": 0.0,
        "solar_azimuth": np.pi,
    }
    i_ref = float(convert_line_rating({**base, "influx_direct": dni, "solar_altitude": np.pi / 2}, psi, R, D, Ts, epsilon, alpha))
    failed = False
    for alt_deg in [90, 60, 45, 30, 15]:
        alt = np.deg2rad(alt_deg)
        fdir = dni * np.sin(alt)
        i_got = float(convert_line_rating({**base, "influx_direct": fdir, "solar_altitude": alt}, psi, R, D, Ts, epsilon, alpha))
        diff = i_got - i_ref
        print(f"alt={alt_deg:2d} deg, fdir={fdir:6.1f} W/m2: I_got={i_got:.2f} A, I_ref={i_ref:.2f} A, diff={diff:+.2f} A ({(i_got/i_ref-1)*100:+.2f}%)")
        if abs(diff) > 1e-6:
            failed = True

    if failed:
        print("FAIL: convert_line_rating treats horizontal influx_direct as normal irradiance (DNI).")
        return 1
    print("PASS: convert_line_rating converts horizontal influx_direct to DNI via 1/sin(altitude).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
