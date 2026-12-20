#!/usr/bin/env python3
"""Standalone reproducer for PYPSAEUR-07: sea water set_crs crash.

Target: scripts/build_surface_water_heat_potentials/build_sea_water_heat_potential.py:214
Unpatched: exits 1 (ValueError when onshore_regions has a projected CRS like EPSG:3035).
Patched:   exits 0 (reprojects onshore_regions cleanly to EPSG:4326).
"""

from __future__ import annotations

import os
import runpy
import sys
import types
from pathlib import Path

import geopandas as gpd
import pandas as pd
import xarray as xr
from shapely.geometry import box

REPO = Path(
    os.environ.get(
        "PYPSAEUR_REPO", "/tmp/rgw_oss_3/pypsaeur-sector-heat/pypsa-eur"
    )
)


def main() -> int:
    saved: dict = {}

    def _put(name: str, mod: types.ModuleType) -> None:
        saved[name] = sys.modules.get(name)
        sys.modules[name] = mod

    helpers = types.ModuleType("_helpers")
    helpers.configure_logging = lambda *_a, **_kw: None
    helpers.get_snapshots = lambda *_a, **_kw: pd.date_range(
        "2020-01-01", periods=2, freq="h"
    )
    helpers.set_scenario_config = lambda *_a, **_kw: None
    _put("_helpers", helpers)

    approx_mod = types.ModuleType("approximators.sea_water_heat_approximator")
    approx_mod.SeaWaterHeatApproximator = object
    _put("approximators.sea_water_heat_approximator", approx_mod)

    # Stop right after onshore_regions CRS conversion by returning empty dh_areas check
    # via a sentinel raised inside dh_areas gpd.read_file once line 214 succeeds.
    orig_read_file = gpd.read_file
    regions_3035 = gpd.GeoDataFrame(
        {"name": ["DE0 0"]},
        geometry=[box(4_000_000, 3_000_000, 4_100_000, 3_100_000)],
        crs="EPSG:3035",
    )
    state = {"regions_crs_after": None, "calls": 0}

    def _fake_read_file(path, *args, **kwargs):
        state["calls"] += 1
        if state["calls"] == 1:
            return regions_3035.copy()
        raise _Done("reached dh_areas load after onshore_regions CRS handling")

    class _Done(RuntimeError):
        pass

    orig_to_crs = gpd.GeoDataFrame.to_crs

    def _spy_to_crs(self, crs=None, epsg=None, inplace=False):
        out = orig_to_crs(self, crs=crs, epsg=epsg, inplace=inplace)
        if state["calls"] == 1:
            state["regions_crs_after"] = str((self if inplace else out).crs)
        return out

    gpd.read_file = _fake_read_file
    gpd.GeoDataFrame.to_crs = _spy_to_crs

    # Short-circuit regional calculation once line 214–222 succeed.
    snakemake = types.SimpleNamespace(
        params=types.SimpleNamespace(
            snapshots=None, drop_leap_day=False, dh_area_buffer=1000
        ),
        input={
            "onshore_regions": "regions_3035.geojson",
            "dh_areas": "dh.geojson",
        },
        output={
            "sea_water_heat_temperatures": "out.nc",
            "sea_water_heat_temporal_aggregate": "agg.nc",
        },
    )

    orig_open_mf = xr.open_mfdataset
    xr.open_mfdataset = lambda *_a, **_kw: (_ for _ in ()).throw(_Done("reached"))

    script = (
        REPO
        / "scripts"
        / "build_surface_water_heat_potentials"
        / "build_sea_water_heat_potential.py"
    )
    try:
        try:
            runpy.run_path(
                str(script), init_globals={"snakemake": snakemake}, run_name="__main__"
            )
        except _Done:
            pass
        except ValueError as exc:
            print(f"FAIL: raised ValueError: {exc} (PYPSAEUR-07)")
            return 1
    finally:
        gpd.read_file = orig_read_file
        gpd.GeoDataFrame.to_crs = orig_to_crs
        xr.open_mfdataset = orig_open_mf
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v

    print(f"onshore_regions CRS after line 214: {state['regions_crs_after']}")
    if state["regions_crs_after"] != "EPSG:4326":
        print("FAIL: onshore_regions was not reprojected to EPSG:4326")
        return 1
    print("PASS: onshore_regions reprojected cleanly from EPSG:3035 to EPSG:4326")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
