#!/usr/bin/env python3
"""Reproduction & impact quantification for atlite Bug 2:
Three solar-tracking geometry bugs in `SurfaceOrientation` (`atlite/pv/orientation.py`):
  1. `tracking="horizontal"` (line 281): `arcsin(sin(rotation) / sin(surface_slope))`
     divides `0.0 / 0.0` -> `NaN` whenever `rotation == 0` (solar noon for N-S horizontal
     trackers and parabolic-trough CSP in Southern Hemisphere noon), propagating `NaN` into
     `cosincidence` and collapsing peak-noon tilted direct irradiance by -88.9% and
     parabolic-trough CSP output by -100.0% (to 0.000 kWh/kW_ref).
  2. `tracking="tilted_horizontal"` (line 298 vs 307-316): `surface_slope` is computed
     from `arccos(cos(rotation) * cos(axis_tilt))` BEFORE the Marion & Dobos (2013) +/-pi
     quadrant shift of `rotation`, causing up to 120 deg panel-slope error (e.g. 30 deg vs
     true 150 deg) and distorting tilted diffuse / ground-reflected irradiation when the
     sun is behind the tilted axis plane (early summer mornings / late evenings at high lat).
  3. `tracking="dual"` (line 328): sets bare scalar `cosincidence = np.float64(1.0)` and
     never updates `surface_slope` (pi/2 - sun_altitude) or `surface_azimuth` (sun_azimuth),
     dropping ground-reflected albedo to 0.0 W/m^2 (-100%) and corrupting Hay-Davies
     (`trigon_model != "simple"`) diffuse transposition.

Pinned upstream target: PyPSA/atlite @ def60c45627642836add7736c2592efb211c4e67
File: atlite/pv/orientation.py (`SurfaceOrientation`, lines 273-330)

Usage:
  python repro_atlite_02_tracking_orientation.py              # confirms bug on unpatched HEAD (exits 0)
  python repro_atlite_02_tracking_orientation.py --verify-fix # verifies fix after patching (exits 0)
"""

from __future__ import annotations

import argparse
import sys

import numpy as np
import pandas as pd
import xarray as xr

from atlite.convert import convert_csp, convert_irradiation, convert_pv
from atlite.pv.orientation import SurfaceOrientation, get_orientation
from atlite.resource import get_cspinstallationconfig, get_solarpanelconfig


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true", help="Exit 0 only if bug is fixed.")
    args = parser.parse_args()

    # ------------------------------------------------------------------
    # Case A: Horizontal 1-axis tracking & parabolic-trough CSP at solar noon (rotation == 0)
    # ------------------------------------------------------------------
    time3 = pd.date_range("2023-06-21 11:00", periods=3, freq="h")
    coords_nh = {"time": time3, "y": [40.0], "x": [0.0]}
    alt_noon = np.radians(60.0)
    az_nh = np.radians([179.0, 180.0, 181.0])
    ds_nh = xr.Dataset(
        {
            "influx_toa": (("time", "y", "x"), np.full((3, 1, 1), 1100.0)),
            "influx_direct": (("time", "y", "x"), np.full((3, 1, 1), 800.0)),
            "influx_diffuse": (("time", "y", "x"), np.full((3, 1, 1), 100.0)),
            "albedo": (("time", "y", "x"), np.full((3, 1, 1), 0.20)),
            "temperature": (("time", "y", "x"), np.full((3, 1, 1), 298.15)),
            "solar_altitude": (("time", "y", "x"), np.full((3, 1, 1), alt_noon)),
            "solar_azimuth": (("time", "y", "x"), az_nh[:, None, None]),
        },
        coords=coords_nh,
    ).assign_coords(lon=("x", [0.0]), lat=("y", [40.0]))
    sp_nh = xr.Dataset({"altitude": ds_nh["solar_altitude"], "azimuth": ds_nh["solar_azimuth"]})

    so_h = SurfaceOrientation(ds_nh, sp_nh, {"slope": 0.0, "azimuth": 180.0}, tracking="horizontal")
    irr_h = convert_irradiation(ds_nh, get_orientation({"slope": 0.0, "azimuth": 180.0}), tracking="horizontal").values[:, 0, 0]
    panel = dict(get_solarpanelconfig("CSi"))
    pv_h = convert_pv(ds_nh, panel, get_orientation({"slope": 0.0, "azimuth": 180.0}), tracking="horizontal").values[:, 0, 0]

    # True solar-noon horizontal tracker (flat, slope=0): direct_t = 800, diffuse_t = 100, ground = 0 -> POA = 900.0 W/m2
    poa_noon_true = 900.0
    poa_noon_actual = float(irr_h[1])
    cos_noon = float(so_h["cosincidence"].values[1, 0, 0])

    # Parabolic trough CSP (convert_csp uses orientation={"slope": 0.0, "azimuth": 0.0}, tracking="horizontal")
    # At Southern Hemisphere solar noon (sun_azimuth = 0.0 deg), rotation = 0.0 -> 0/0 NaN -> fillna(0.0)!
    coords_sh = {"time": time3, "y": [-30.0], "x": [0.0]}
    az_sh = np.radians([359.0, 0.0, 1.0])
    ds_sh = ds_nh.assign_coords(y=[-30.0], lat=("y", [-30.0])).assign(
        solar_azimuth=(("time", "y", "x"), az_sh[:, None, None])
    )
    trough = get_cspinstallationconfig("SAM_parabolic_trough")
    csp_sh = convert_csp(ds_sh, trough).values[:, 0, 0]
    csp_neighbor = 0.5 * (csp_sh[0] + csp_sh[2])
    csp_noon = float(csp_sh[1])

    print("=== atlite Bug 2: SurfaceOrientation tracking geometry bugs ===")
    print("[Case A: tracking='horizontal' at exact solar noon (rotation == 0)]")
    print(f"  N-S PV tracker (az=179/180/181 deg): cosincidence_noon={cos_noon} (true {np.sin(alt_noon):.4f})")
    print(f"    POA={irr_h[0]:.2f} / {poa_noon_actual:.2f} / {irr_h[2]:.2f} W/m2 (true noon={poa_noon_true:.2f}; error={(poa_noon_actual-poa_noon_true)/poa_noon_true*100:+.1f}%)")
    print(f"    CSi PV CF={pv_h[0]:.4f} / {pv_h[1]:.4f} / {pv_h[2]:.4f} (noon error={(pv_h[1]-pv_h[0])/pv_h[0]*100:+.1f}%)")
    print(f"  Parabolic-trough CSP (SH noon az=359/0/1 deg): CF={csp_sh[0]:.4f} / {csp_noon:.4f} / {csp_sh[2]:.4f} kWh/kW_ref (noon error={(csp_noon-csp_neighbor)/csp_neighbor*100:+.1f}%)")

    # ------------------------------------------------------------------
    # Case B: Tilted 1-axis tracking slope computed before +/-pi rotation shift
    # ------------------------------------------------------------------
    coords_th = {"time": time3[:2], "y": [60.0], "x": [0.0]}
    alt_th = np.radians([5.0, 10.0])
    az_th = np.radians([0.0, 60.0])  # due north & NE behind a 30-deg south-tilted axis
    beta_a = np.radians(30.0)
    az_a = np.radians(180.0)
    ds_th = xr.Dataset(
        {
            "influx_toa": (("time", "y", "x"), np.full((2, 1, 1), 300.0)),
            "influx_direct": (("time", "y", "x"), np.full((2, 1, 1), 20.0)),
            "influx_diffuse": (("time", "y", "x"), np.full((2, 1, 1), 80.0)),
            "albedo": (("time", "y", "x"), np.full((2, 1, 1), 0.20)),
            "solar_altitude": (("time", "y", "x"), alt_th[:, None, None]),
            "solar_azimuth": (("time", "y", "x"), az_th[:, None, None]),
        },
        coords=coords_th,
    ).assign_coords(lon=("x", [0.0]), lat=("y", [60.0]))
    sp_th = xr.Dataset({"altitude": ds_th["solar_altitude"], "azimuth": ds_th["solar_azimuth"]})
    so_th = SurfaceOrientation(ds_th, sp_th, {"slope": 30.0, "azimuth": 180.0}, tracking="tilted_horizontal")

    s_n0 = np.sin(beta_a) * np.cos(alt_th) * np.cos(az_th - az_a) + np.cos(beta_a) * np.sin(alt_th)
    s_ep = np.cos(alt_th) * np.sin(az_th - az_a)
    rot_exact = np.arctan2(s_ep, s_n0)
    slope_exact_deg = np.degrees(np.arccos(np.clip(np.cos(rot_exact) * np.cos(beta_a), -1.0, 1.0)))
    slope_actual_deg = np.degrees(so_th["slope"].values[:, 0, 0])

    vf_sky_actual = (1.0 + np.cos(np.radians(slope_actual_deg[0]))) / 2.0
    vf_sky_exact = (1.0 + np.cos(np.radians(slope_exact_deg[0]))) / 2.0
    diff_th_actual = convert_irradiation(
        ds_th, get_orientation({"slope": 30.0, "azimuth": 180.0}), tracking="tilted_horizontal", irradiation="diffuse"
    ).values[0, 0, 0]
    diff_th_true = vf_sky_exact * 80.0

    print("\n[Case B: tracking='tilted_horizontal' slope computed before +/-pi quadrant adjustment]")
    print(f"  (alt=5 deg, az=0 deg, axis_tilt=30 deg):  slope={slope_actual_deg[0]:.2f} deg vs exact {slope_exact_deg[0]:.2f} deg (err={slope_actual_deg[0]-slope_exact_deg[0]:+.2f} deg)")
    print(f"    sky view factor=(1+cos(slope))/2: {vf_sky_actual:.4f} vs exact {vf_sky_exact:.4f} ({vf_sky_actual/vf_sky_exact:.2f}x); tilted diffuse={diff_th_actual:.2f} vs {diff_th_true:.2f} W/m2")
    print(f"  (alt=10 deg, az=60 deg, axis_tilt=30 deg): slope={slope_actual_deg[1]:.2f} deg vs exact {slope_exact_deg[1]:.2f} deg (err={slope_actual_deg[1]-slope_exact_deg[1]:+.2f} deg)")

    # ------------------------------------------------------------------
    # Case C: Dual-axis tracking leaves slope at 0 deg, breaking Hay-Davies diffuse & ground albedo
    # ------------------------------------------------------------------
    coords_d = {"time": time3[:1], "y": [40.0], "x": [0.0]}
    alt_d = np.radians(20.0)
    ds_d = xr.Dataset(
        {
            "influx_toa": (("time", "y", "x"), np.array([[[500.0]]])),
            "influx_direct": (("time", "y", "x"), np.array([[[200.0]]])),
            "influx_diffuse": (("time", "y", "x"), np.array([[[150.0]]])),
            "albedo": (("time", "y", "x"), np.array([[[0.30]]])),
            "solar_altitude": (("time", "y", "x"), np.array([[[alt_d]]])),
            "solar_azimuth": (("time", "y", "x"), np.array([[[np.radians(120.0)]]])),
        },
        coords=coords_d,
    ).assign_coords(lon=("x", [0.0]), lat=("y", [40.0]))
    sp_d = xr.Dataset({"altitude": ds_d["solar_altitude"], "azimuth": ds_d["solar_azimuth"]})
    so_d = SurfaceOrientation(ds_d, sp_d, {"slope": 0.0, "azimuth": 180.0}, tracking="dual")
    dual_slope_deg = float(np.degrees(so_d["slope"].values).ravel()[0])
    ground_hd = float(
        convert_irradiation(
            ds_d, get_orientation({"slope": 0.0, "azimuth": 180.0}),
            tracking="dual", trigon_model="other", irradiation="ground",
        ).values[0, 0, 0]
    )
    ground_true = 350.0 * 0.30 * (1.0 - np.sin(alt_d)) / 2.0

    print("\n[Case C: tracking='dual' leaves slope=0 deg instead of 90-alt (70 deg)]")
    print(f"  at alt=20 deg: reported slope={dual_slope_deg:.1f} deg (true 70.0 deg)")
    print(f"    Hay-Davies ground-reflected irrad={ground_hd:.2f} vs true {ground_true:.2f} W/m2 ({(ground_hd-ground_true)/ground_true*100:+.1f}%)")

    if args.verify_fix:
        assert np.isclose(cos_noon, np.sin(alt_noon), rtol=1e-12)
        assert np.isclose(poa_noon_actual, poa_noon_true, rtol=1e-12)
        assert np.isclose(csp_noon, csp_neighbor, rtol=1e-3) and csp_noon > 0.5
        assert np.allclose(slope_actual_deg, slope_exact_deg, rtol=1e-10)
        assert np.isclose(diff_th_actual, diff_th_true, rtol=1e-10)
        assert np.isclose(dual_slope_deg, 70.0, rtol=1e-12)
        assert np.isclose(ground_hd, ground_true, rtol=1e-12)
        print("\n[PASS] Fix verified: all three tracking modes match exact 3D solar geometry with zero NaNs.")
        return 0

    bug_present = (
        np.isnan(cos_noon)
        and abs((poa_noon_actual - poa_noon_true) / poa_noon_true) > 0.80
        and csp_noon == 0.0
        and abs(slope_actual_deg[0] - slope_exact_deg[0]) > 100.0
        and ground_hd == 0.0
    )
    if not bug_present:
        print("\n[FAIL] Expected unpatched bug signatures were NOT observed!")
        return 1
    print("\n[CONFIRMED] Bug reproduced on unpatched HEAD.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
