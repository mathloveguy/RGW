"""Standalone reproducer for BRAD-02: MetObj._getTrackingAngles(useMeasuredTrackerAngle=True) passes signed tilt and axis azimuth into aoi().

Expected on unpatched NatLabRockies/bifacial_radiance main @ aac0f884484c64d7454471b63d33c9b2d2ce5bbb: exit 1.
Expected after applying patches/BRAD-02.patch: exit 0.
"""

import os
import sys
import tempfile
import numpy as np
import pvlib
import bifacial_radiance as br


def main() -> int:
    os.environ.setdefault("RAYPATH", "/tmp")
    met_file = "/tmp/rgw_oss_3/pv-wind-oa/bifacial_radiance/tests/724666TYA.CSV"
    if not os.path.exists(met_file):
        print(f"Missing weather fixture: {met_file}")
        return 2

    failed = False
    with tempfile.TemporaryDirectory() as tmpdir:
        rad = br.RadianceObj("repro_brad02", path=tmpdir)
        met = rad.readWeatherFile(
            met_file, starttime="2001-06-16", endtime="2001-06-16", coerce_year=2001
        )
        # Morning (sun in East, azm < 120): tracker rotated -45 deg faces East (surface_azimuth=90)
        met.meastracker_angle = np.full(len(met.solpos), -45.0)
        td_m = met._getTrackingAngles(azimuth=180, useMeasuredTrackerAngle=True)
        aoi_m_exp = pvlib.irradiance.aoi(45.0, 90.0, met.solpos["zenith"], met.solpos["azimuth"])
        pos_m = int(np.where(((met.solpos["zenith"] < 70) & (met.solpos["azimuth"] < 120)).to_numpy())[0][0])
        err_m = float(td_m.iloc[pos_m]["aoi"] - aoi_m_exp.iloc[pos_m])
        print(
            f"morning theta=-45: aoi={td_m.iloc[pos_m]['aoi']:.4f} deg "
            f"(expected {float(aoi_m_exp.iloc[pos_m]):.4f} deg, err={err_m:+.4f} deg), "
            f"surface_azimuth={td_m.iloc[pos_m]['surface_azimuth']} (expected 90.0)"
        )
        if not np.isclose(err_m, 0.0, atol=1e-9) or not np.isclose(td_m.iloc[pos_m]["surface_azimuth"], 90.0):
            failed = True

        # Afternoon (sun in West, azm > 240): tracker rotated +45 deg faces West (surface_azimuth=270)
        met.meastracker_angle = np.full(len(met.solpos), 45.0)
        td_a = met._getTrackingAngles(azimuth=180, useMeasuredTrackerAngle=True)
        aoi_a_exp = pvlib.irradiance.aoi(45.0, 270.0, met.solpos["zenith"], met.solpos["azimuth"])
        pos_a = int(np.where(((met.solpos["zenith"] < 70) & (met.solpos["azimuth"] > 240)).to_numpy())[0][0])
        err_a = float(td_a.iloc[pos_a]["aoi"] - aoi_a_exp.iloc[pos_a])
        print(
            f"afternoon theta=+45: aoi={td_a.iloc[pos_a]['aoi']:.4f} deg "
            f"(expected {float(aoi_a_exp.iloc[pos_a]):.4f} deg, err={err_a:+.4f} deg), "
            f"surface_azimuth={td_a.iloc[pos_a]['surface_azimuth']} (expected 270.0)"
        )
        if not np.isclose(err_a, 0.0, atol=1e-9) or not np.isclose(td_a.iloc[pos_a]["surface_azimuth"], 270.0):
            failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
