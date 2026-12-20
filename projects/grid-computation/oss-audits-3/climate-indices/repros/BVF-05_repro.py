"""Standalone reproducer for BVF-05: rowSpacing hardcodes tst = 8.877 (leftover DLL debug override)."""

import math
import sys

from bifacialvf import sun, vf


def main() -> int:
    beta_deg, sazm_deg, lat, lng, tz, minute = 30.0, 180.0, 40.0, -105.0, -7, 0.0
    mismatches = []
    for hour in (8, 9, 10, 11):
        azm, zen, elv, dec, sr, ss, eo, tst_true = sun.solarPos(2014, 12, 21, hour, minute, lat, lng, tz)
        minute_corr = minute - 60.0 * (tst_true - hour)
        azm2, _, elv2, *_ = sun.solarPos(2014, 12, 21, hour, minute_corr, lat, lng, tz)
        d_expected = math.cos(math.radians(sazm_deg) - azm2) * math.sin(math.radians(beta_deg)) / math.tan(elv2)
        d_got = vf.rowSpacing(beta_deg, sazm_deg, lat, lng, tz, hour, minute)
        pct = 100.0 * (d_got - d_expected) / d_expected
        print(f"hour={hour}: D_got={d_got:.4f}, D_expected={d_expected:.4f} ({pct:+.2f}%)")
        if abs(d_got - d_expected) > 1e-6:
            mismatches.append(hour)

    if mismatches:
        print(f"FAIL: rowSpacing deviated from true solar time at hours {mismatches} due to hardcoded tst = 8.877")
        return 1
    print("PASS: rowSpacing matches true solar time across all tested hours")
    return 0


if __name__ == "__main__":
    sys.exit(main())
