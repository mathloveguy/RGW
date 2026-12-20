"""Standalone reproducer for THERM-01 (oemof/oemof-thermal @ e0c3c6dc).

concentrating_solar_power.calc_irradiance(..., irradiance_method="horizontal")
divides cos_poa_zen / cos_solar_zenith and only clamps negative ratios to 0.
When the sun is below the horizon (apparent_zenith > 90 deg, so
cos_solar_zenith < 0) and cos_poa_zen < 0, negative / negative produces a
large spurious positive amplification factor.
"""
import numpy as np
import pandas as pd
from oemof.thermal import concentrating_solar_power as csp


def main():
    idx = pd.date_range("2023-06-21 20:00", periods=5, freq="h", tz="UTC")
    zenith = pd.Series([85.0, 89.5, 90.5, 95.0, 120.0], index=idx)
    irrad = pd.Series([100.0, 10.0, 5.0, 1.0, 0.0], index=idx)
    out = csp.calc_irradiance(
        surface_tilt=pd.Series(45.0, index=idx),
        surface_azimuth=pd.Series(180.0, index=idx),
        apparent_zenith=zenith,
        azimuth=pd.Series([280.0, 285.0, 290.0, 300.0, 350.0], index=idx),
        irradiance=irrad,
        irradiance_method="horizontal",
    )
    print("Input apparent_zenith [deg]:", zenith.tolist())
    print("Input E_dir_hor [W/m2]:     ", irrad.tolist())
    print("Output irradiance [W/m2]:   ", [round(float(x), 6) for x in out.tolist()])
    below_horizon = out.loc[zenith >= 90.0]
    assert np.all(below_horizon == 0.0), (
        f"Non-zero beam irradiance when sun is below horizon: {below_horizon.to_dict()}"
    )


if __name__ == "__main__":
    main()
