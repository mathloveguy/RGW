#!/usr/bin/env python3
"""Reproduction & impact quantification for atlite Bug 1:
`DiffuseHorizontalIrrad(..., clearsky_model="enhanced")` in `atlite/pv/irradiation.py`
feeds `ds["temperature"]` directly in Kelvin (~293 K) into the Reindl et al. (1990)
Eq. (2) diffuse-fraction correlation, which is parameterized in degrees Celsius,
and omits an upper bound of 1.0 on the clear-sky (k >= 0.78) branch.

Because `clearsky_model=None` (the default in `Cutout.pv` and `Cutout.irradiation`)
automatically selects `"enhanced"` whenever a GHI-based (`influx`) dataset contains
both `temperature` and `humidity`, this bug fires by default:
  1. On clear-sky hours (k = 0.80, alt = 35 deg, T = 20 C = 293.15 K, rh = 0.50),
     `+0.00349 * 293.15` pushes diffuse fraction above 1.0 (`1.254` vs true `0.300`),
     creating >100% diffuse radiation (`1003.0 W/m^2` > `800 W/m^2` GHI) and NEGATIVE
     direct sunlight (`-203.0 W/m^2` vs true `+559.6 W/m^2`), slashing tilted POA
     irradiance by `-47.1%` (`603.7` vs `1141.5 W/m^2`) and CSi PV capacity factor
     by `-41.9%` (`0.5015` vs `0.8626`).
  2. On partly-cloudy hours (k = 0.50), `-0.00357 * 293.15` slams diffuse fraction onto
     the `0.100` floor (`10.0%` vs true `60.6%`), overstating direct beam by `+128.3%`
     (`450.0` vs `197.1 W/m^2`), tilted POA by `+29.4%`, and PV CF by `+26.0%`.

Pinned upstream target: PyPSA/atlite @ def60c45627642836add7736c2592efb211c4e67
File: atlite/pv/irradiation.py (`DiffuseHorizontalIrrad`, lines 84-105)

Usage:
  python repro_atlite_01_reindl_enhanced_kelvin.py              # confirms bug on unpatched HEAD (exits 0)
  python repro_atlite_01_reindl_enhanced_kelvin.py --verify-fix # verifies fix after patching (exits 0)
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd
import xarray as xr

from atlite.convert import convert_irradiation, convert_pv
from atlite.pv.irradiation import DiffuseHorizontalIrrad
from atlite.pv.orientation import get_orientation
from atlite.resource import get_solarpanelconfig


def exact_reindl_enhanced_fraction(k: float, alt_rad: float, temp_c: float, rh: float) -> float:
    sin_a = float(np.sin(alt_rad))
    if 0.0 < k <= 0.3:
        return min(1.0, 1.000 - 0.232 * k + 0.0239 * sin_a - 0.000682 * temp_c + 0.0195 * rh)
    if 0.3 < k < 0.78:
        return min(0.97, max(0.1, 1.329 - 1.716 * k + 0.267 * sin_a - 0.00357 * temp_c + 0.106 * rh))
    if k >= 0.78:
        return min(1.0, max(0.1, 0.426 * k - 0.256 * sin_a + 0.00349 * temp_c + 0.0734 * rh))
    return 0.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true", help="Exit 0 only if bug is fixed.")
    args = parser.parse_args()

    # Mid-latitude (40 N) winter/equinox tilted PV array (slope=33.5 deg south, alt=35 deg, az=180 deg)
    # where tilted direct beam gain R_b = cos(theta)/sin(alt) > 1.5 amplifies direct/diffuse errors.
    time = pd.date_range("2023-03-21 10:00", periods=3, freq="h")
    coords = {"time": time, "y": [40.0], "x": [0.0]}
    k_vals = np.array([0.20, 0.50, 0.80])  # overcast, partly cloudy, clear sky
    toa = np.full((3, 1, 1), 1000.0)
    ghi = k_vals[:, None, None] * toa
    temp_c = 20.0
    rh = 0.50
    alt_deg = 35.0
    alt_rad = np.radians(alt_deg)

    ds_ghi = xr.Dataset(
        {
            "influx_toa": (("time", "y", "x"), toa),
            "influx": (("time", "y", "x"), ghi),
            "temperature": (("time", "y", "x"), np.full((3, 1, 1), temp_c + 273.15)),
            "humidity": (("time", "y", "x"), np.full((3, 1, 1), rh)),
            "albedo": (("time", "y", "x"), np.full((3, 1, 1), 0.20)),
            "solar_altitude": (("time", "y", "x"), np.full((3, 1, 1), alt_rad)),
            "solar_azimuth": (("time", "y", "x"), np.full((3, 1, 1), np.radians(180.0))),
        },
        coords=coords,
    ).assign_coords(lon=("x", [0.0]), lat=("y", [40.0]))

    sp = xr.Dataset(
        {
            "altitude": ds_ghi["solar_altitude"],
            "azimuth": ds_ghi["solar_azimuth"],
        },
        coords=coords,
    )

    # 1. Decomposition check (clearsky_model=None auto-selects "enhanced" because temperature & humidity exist)
    diff_actual = DiffuseHorizontalIrrad(ds_ghi, sp, None, ds_ghi["influx"]).values[:, 0, 0]
    dir_actual = ghi[:, 0, 0] - diff_actual
    frac_actual = diff_actual / ghi[:, 0, 0]

    frac_true = np.array([exact_reindl_enhanced_fraction(float(k), alt_rad, temp_c, rh) for k in k_vals])
    diff_true = frac_true * ghi[:, 0, 0]
    dir_true = ghi[:, 0, 0] - diff_true

    # 2. Downstream tilted irradiation & PV capacity factor (latitude_optimal at 40 N: slope=33.5 deg, az=180 deg)
    orientation = get_orientation("latitude_optimal")
    panel = dict(get_solarpanelconfig("CSi"))

    ds_true = ds_ghi.drop_vars("influx").assign(
        influx_direct=(("time", "y", "x"), dir_true[:, None, None]),
        influx_diffuse=(("time", "y", "x"), diff_true[:, None, None]),
    )

    poa_actual = (
        convert_irradiation(ds_ghi, orientation, clearsky_model=None)
        .transpose("time", "y", "x")
        .values[:, 0, 0]
    )
    poa_true = (
        convert_irradiation(ds_true, orientation)
        .transpose("time", "y", "x")
        .values[:, 0, 0]
    )

    cf_actual = (
        convert_pv(ds_ghi, panel, orientation, tracking=None, clearsky_model=None)
        .transpose("time", "y", "x")
        .values[:, 0, 0]
    )
    cf_true = (
        convert_pv(ds_true, panel, orientation, tracking=None)
        .transpose("time", "y", "x")
        .values[:, 0, 0]
    )

    labels = ["Overcast (k=0.20)", "Partly cloudy (k=0.50)", "Clear sky (k=0.80)"]
    print("=== atlite Bug 1: Reindl (1990) enhanced clearsky model feeds Kelvin instead of degC ===")
    print(f"Setup: 40 N, alt={alt_deg:.0f} deg, T={temp_c:.1f} C ({temp_c+273.15:.2f} K), rh={rh:.2f}, CSi latitude_optimal (33.5 deg)")
    for i, label in enumerate(labels):
        poa_rel = (poa_actual[i] - poa_true[i]) / poa_true[i] * 100.0
        cf_rel = (cf_actual[i] - cf_true[i]) / cf_true[i] * 100.0
        print(
            f"  {label:22s}: diff_frac={frac_actual[i]:.3f} (true {frac_true[i]:.3f}) | "
            f"direct={dir_actual[i]:+6.1f} vs {dir_true[i]:+5.1f} W/m2 | "
            f"POA={poa_actual[i]:6.1f} vs {poa_true[i]:6.1f} W/m2 ({poa_rel:+6.1f}%) | "
            f"PV CF={cf_actual[i]:.4f} vs {cf_true[i]:.4f} ({cf_rel:+6.1f}%)"
        )

    if args.verify_fix:
        assert np.allclose(frac_actual, frac_true, rtol=1e-12), f"frac mismatch: {frac_actual} vs {frac_true}"
        assert np.all(dir_actual >= 0.0), f"negative direct irradiance: {dir_actual}"
        assert np.allclose(poa_actual, poa_true, rtol=1e-12), f"POA mismatch: {poa_actual} vs {poa_true}"
        assert np.allclose(cf_actual, cf_true, rtol=1e-12), f"PV CF mismatch: {cf_actual} vs {cf_true}"
        print("[PASS] Fix verified: enhanced Reindl model converts Kelvin to degC and matches exact physical decomposition.")
        return 0

    bug_present = (
        frac_actual[2] > 1.15  # >115% diffuse on clear sky!
        and dir_actual[2] < -150.0  # strongly negative direct sunlight!
        and frac_actual[1] <= 0.1001  # slammed into 0.10 floor on partly cloudy!
        and (cf_actual[2] - cf_true[2]) / cf_true[2] < -0.35
        and (cf_actual[1] - cf_true[1]) / cf_true[1] > 0.20
    )
    if not bug_present:
        print("[FAIL] Expected unpatched bug signatures were NOT observed!")
        return 1
    print("[CONFIRMED] Bug reproduced on unpatched HEAD.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
