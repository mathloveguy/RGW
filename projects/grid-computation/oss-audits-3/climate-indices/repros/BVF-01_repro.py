"""Standalone reproducer for BVF-01: TMY3 sunset minutedelta sign error puts sun below horizon."""

import sys

import pandas as pd
from bifacialvf import sun


def main() -> int:
    idx = pd.date_range("2025-06-21 00:00", periods=24, freq="h", tz="Etc/GMT+7")
    tmy = pd.DataFrame({"GHI": 0.0}, index=idx)
    meta = {"latitude": 40.0, "longitude": -105.0, "TZ": -7, "altitude": 1600.0}

    solpos, sunup = sun.sunrisecorrectedsunposition(tmy, meta, deltastyle="TMY3")
    ts = "2025-06-21 20:00"
    sunset = sunup.loc[ts, "sunset"]
    minutedelta = float(sunup.loc[ts, "minutedelta"])
    corrected = sunup.loc[ts, "corrected_timestamp"]
    elev = float(solpos.loc[ts, "apparent_elevation"])

    print(f"sunset={sunset}, minutedelta={minutedelta}, corrected_timestamp={corrected}, apparent_elevation={elev:.4f} deg")
    if minutedelta < 0 or elev <= 0.0:
        print("FAIL: TMY3 sunset correction subtracted a negative delta, placing sun after sunset / below horizon")
        return 1
    print("PASS: TMY3 sunset correction lands before sunset with positive elevation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
