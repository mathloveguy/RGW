#!/usr/bin/env python3
"""Realistic multi-cell European-like cutout benchmark for PYPSAEUR-03.

Executes PyPSA/pypsa-eur's actual scripts/build_solar_thermal_profiles.py via runpy
on a deterministic 40x40 (1,600-cell) synthetic cutout (seed=42) across 4 regions
with realistic urban-vs-rural population skew and coastal/latitudinal irradiance gradient
over 8,760 h.
"""

from __future__ import annotations

import argparse
import json
import runpy
import sys
import types
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import xarray as xr


def _make_synthetic_grid():
    rng = np.random.default_rng(42)
    ny, nx = 40, 40  # 1,600 cells (~0.25 deg ERA5-like patch per region)
    yy, xx = np.mgrid[0:ny, 0:nx]

    # 4 regions (quadrants), each 400 cells:
    # R0: dense metro in sunny south of quadrant + rural cloudy north (strong within-region gradient)
    # R1: coastal metro in cloudy north + sunny rural interior
    # R2: polycentric 2-city region with moderate gradient
    # R3: near-uniform rural baseline (negative control)
    region_id = (yy >= 20).astype(int) * 2 + (xx >= 20).astype(int)
    rows, cols, vals = [], [], []
    for r in range(4):
        mask = (region_id == r).ravel()
        idx = np.flatnonzero(mask)
        rows.extend([r] * len(idx))
        cols.extend(idx.tolist())
        vals.extend([1.0] * len(idx))
    indicator = sp.csr_matrix((vals, (rows, cols)), shape=(4, ny * nx))

    pop = np.zeros((ny, nx), dtype=float)
    # Background rural population: ~100-500 people/cell
    pop[:] = rng.uniform(50.0, 300.0, size=(ny, nx))
    # R0 (y: 0..19, x: 0..19): metro centered at (y=4, x=4) — high solar south
    d0 = (yy - 4) ** 2 + (xx - 4) ** 2
    pop[:20, :20] += 180_000.0 * np.exp(-d0[:20, :20] / 3.5)
    # R1 (y: 0..19, x: 20..39): metro centered at (y=17, x=35) — lower solar north
    d1 = (yy - 17) ** 2 + (xx - 35) ** 2
    pop[:20, 20:] += 180_000.0 * np.exp(-d1[:20, 20:] / 3.5)
    # R2 (y: 20..39, x: 0..19): two metros near south-west & mid-east
    d2a = (yy - 23) ** 2 + (xx - 4) ** 2
    d2b = (yy - 30) ** 2 + (xx - 15) ** 2
    pop[20:, :20] += 90_000.0 * np.exp(-d2a[20:, :20] / 4.0) + 60_000.0 * np.exp(-d2b[20:, :20] / 4.0)
    # R3 (y: 20..39, x: 20..39): uniform rural control
    pop[20:, 20:] = 1_000.0

    # Annual collector specific yield (kWh_th / m^2 / yr): latitudinal gradient 420 -> 780 kWh/m^2/yr
    # plus mild local cloud/elevation variation (realistic Central/Southern EU flat-plate range)
    lat_factor = 1.0 - (yy % 20) / 19.0  # 1.0 sunny south edge -> 0.0 cloudier north edge
    annual_yield_kwh_m2 = 420.0 + 360.0 * lat_factor + rng.normal(0.0, 25.0, size=(ny, nx))
    annual_yield_kwh_m2 = np.clip(annual_yield_kwh_m2, 320.0, 900.0)

    # Disaggregate to 8,760 h seasonal+diurnal heat yield profile (sum over time == annual_yield_kwh_m2)
    h = np.arange(8760)
    doy = h / 24.0
    hr = h % 24
    diurnal = np.maximum(0.0, np.sin(np.pi * (hr - 6) / 12.0))
    seasonal = 0.25 + 0.75 * np.maximum(0.0, np.sin(np.pi * (doy - 10) / 365.0))
    shape = diurnal * seasonal
    shape = shape / shape.sum()  # unit sum

    pop_da = xr.DataArray(pop, dims=("y", "x"), coords={"y": np.arange(ny), "x": np.arange(nx)})
    return indicator, pop_da, annual_yield_kwh_m2.ravel(), shape


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()

    indicator, pop_da, cell_annual_kwh_m2, hourly_shape = _make_synthetic_grid()
    captured = {}

    helpers = types.ModuleType("scripts._helpers")
    helpers.configure_logging = lambda *_a, **_kw: None
    helpers.get_snapshots = lambda *_a, **_kw: []
    helpers.set_scenario_config = lambda *_a, **_kw: None
    helpers.setup_dask = lambda *_a, **_kw: {}

    class _FakeCutout:
        def indicatormatrix(self, _regions):
            return indicator

        def solar_thermal(self, **kwargs):
            captured["matrix"] = np.asarray(kwargs["matrix"], dtype=float)
            return xr.DataArray(np.zeros((1, 4)), dims=("time", "name"))

    helpers.load_cutout = lambda *_a, **_kw: _FakeCutout()
    sys.modules["scripts._helpers"] = helpers

    # Stub minimal geopandas interface for script execution
    gpd_stub = types.ModuleType("geopandas")

    class _FakeRegions:
        def set_index(self, _col):
            return self

        def buffer(self, _d):
            return types.SimpleNamespace(index=["R0_south_metro", "R1_north_metro", "R2_polycentric", "R3_uniform_ctrl"])

    gpd_stub.read_file = lambda *_a, **_kw: _FakeRegions()
    sys.modules["geopandas"] = gpd_stub

    orig_open_da = xr.open_dataarray
    orig_to_nc = xr.DataArray.to_netcdf
    xr.open_dataarray = lambda *_a, **_kw: pop_da
    xr.DataArray.to_netcdf = lambda self, path, *a, **kw: None

    snakemake = types.SimpleNamespace(
        threads=1,
        params=types.SimpleNamespace(solar_thermal={}, snapshots=None, drop_leap_day=False),
        input=types.SimpleNamespace(cutout="c.nc", onshore_regions="r.geojson", pop_layout="p.nc"),
        output=types.SimpleNamespace(solar_thermal="o.nc"),
    )
    sys.path.insert(0, str(Path(args.repo)))
    script = Path(args.repo) / "scripts" / "build_solar_thermal_profiles.py"
    try:
        runpy.run_path(str(script), init_globals={"snakemake": snakemake}, run_name="__main__")
    finally:
        xr.open_dataarray = orig_open_da
        xr.DataArray.to_netcdf = orig_to_nc

    mat = captured["matrix"]  # (4, 1600)
    names = ["R0_south_metro", "R1_north_metro", "R2_polycentric", "R3_uniform_ctrl"]
    region_yields = mat @ cell_annual_kwh_m2  # kWh_th / m^2 / yr
    # 1,000 m^2 collector field == MWh_th / yr numerically equal to kWh_th / m^2 / yr
    # 100,000 m^2 city DH solar-thermal field (realistic medium city field, ~50-70 GWh_th/yr)
    out = {"label": args.label, "n_cells": 1600, "n_regions": 4, "regions": {}}
    for i, nm in enumerate(names):
        w = mat[i]
        out["regions"][nm] = {
            "weight_sum": float(w.sum()),
            "max_cell_weight": float(w.max()),
            "annual_kwh_per_m2": float(region_yields[i]),
            "annual_MWh_per_1000m2": float(region_yields[i]),
            "annual_GWh_per_100000m2": float(region_yields[i] * 0.1),
            "peak_hourly_W_per_m2": float(region_yields[i] * 1000.0 * hourly_shape.max()),
        }
    Path(args.out).write_text(json.dumps(out, indent=2))
    print(f"Wrote {args.out}: " + ", ".join(f"{k}={v['annual_kwh_per_m2']:.2f}" for k, v in out["regions"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
