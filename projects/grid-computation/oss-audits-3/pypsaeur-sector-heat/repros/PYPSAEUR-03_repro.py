#!/usr/bin/env python3
"""Standalone reproducer for PYPSAEUR-03: population weight cancellation.

Target: scripts/build_solar_thermal_profiles.py:58
Unpatched: exits 1 (equal weights [0.5, 0.5] regardless of population).
Patched:   exits 0 (population-weighted [0.999999, 0.000001]).
"""

from __future__ import annotations

import os
import runpy
import sys
import types
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import xarray as xr

REPO = Path(
    os.environ.get(
        "PYPSAEUR_REPO", "/tmp/rgw_oss_3/pypsaeur-sector-heat/pypsa-eur"
    )
)


def _install_stubs(captured: dict) -> tuple[dict, object]:
    """Stub Snakemake/I/O dependencies so the real script runs without cutouts."""
    saved = {}

    def _put(name: str, mod: types.ModuleType) -> None:
        saved[name] = sys.modules.get(name)
        sys.modules[name] = mod

    helpers = types.ModuleType("scripts._helpers")
    helpers.configure_logging = lambda *_a, **_kw: None
    helpers.get_snapshots = lambda *_a, **_kw: []
    helpers.set_scenario_config = lambda *_a, **_kw: None
    helpers.setup_dask = lambda *_a, **_kw: {}

    class _FakeCutout:
        def indicatormatrix(self, _regions):
            # 2 regions, 2 grid cells:
            # region A covers cells 0 and 1; region B covers cell 1 only.
            return sp.csr_matrix([[1.0, 1.0], [0.0, 1.0]])

        def solar_thermal(self, **kwargs):
            captured["matrix"] = np.asarray(kwargs["matrix"], dtype=float)
            return xr.DataArray(np.zeros((1, 2)), dims=("time", "name"))

    helpers.load_cutout = lambda *_a, **_kw: _FakeCutout()
    _put("scripts._helpers", helpers)

    import geopandas as gpd

    orig_read_file = gpd.read_file

    class _FakeRegions:
        def set_index(self, _col):
            return self

        def buffer(self, _dist):
            return types.SimpleNamespace(index=["A", "B"])

    gpd.read_file = lambda *_a, **_kw: _FakeRegions()

    orig_open_da = xr.open_dataarray
    pop = xr.DataArray(
        [[1_000_000.0, 1.0]],
        dims=("y", "x"),
        coords={"y": [0], "x": [0, 1]},
    )
    xr.open_dataarray = lambda *_a, **_kw: pop

    xr_to_netcdf = xr.DataArray.to_netcdf
    xr.DataArray.to_netcdf = lambda self, path, *a, **kw: None

    snakemake = types.SimpleNamespace(
        threads=1,
        params=types.SimpleNamespace(
            solar_thermal={}, snapshots=None, drop_leap_day=False
        ),
        input=types.SimpleNamespace(
            cutout="dummy.nc",
            onshore_regions="dummy.geojson",
            pop_layout="dummy_pop.nc",
        ),
        output=types.SimpleNamespace(solar_thermal="out.nc"),
    )

    def _restore() -> None:
        gpd.read_file = orig_read_file
        xr.open_dataarray = orig_open_da
        xr.DataArray.to_netcdf = xr_to_netcdf
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v

    return {"snakemake": snakemake}, _restore


def main() -> int:
    captured: dict = {}
    init_globals, restore = _install_stubs(captured)
    sys.path.insert(0, str(REPO))
    script = REPO / "scripts" / "build_solar_thermal_profiles.py"
    try:
        runpy.run_path(str(script), init_globals=init_globals, run_name="__main__")
    finally:
        restore()

    mat = captured["matrix"]  # shape (n_regions, n_cells)
    got_a = mat[0]
    expected_a = np.array([1_000_000.0 / 1_000_001.0, 1.0 / 1_000_001.0])
    got_b = mat[1]
    expected_b = np.array([0.0, 1.0])

    print(f"region A weights: got={got_a.tolist()} expected={expected_a.tolist()}")
    print(f"region B weights: got={got_b.tolist()} expected={expected_b.tolist()}")

    # Also quantify profile distortion on cell irradiance/yield [100, 200] W/m^2
    cell_yield = np.array([100.0, 200.0])
    y_got = float(got_a @ cell_yield)
    y_exp = float(expected_a @ cell_yield)
    print(
        f"region A weighted yield (cells=[100, 200]): "
        f"got={y_got:.6f} expected={y_exp:.6f} (diff={y_got - y_exp:+.6f}, {(y_got / y_exp - 1) * 100:+.2f}%)"
    )

    if not (np.allclose(got_a, expected_a, rtol=1e-6, atol=1e-9) and np.allclose(got_b, expected_b)):
        print("FAIL: population weights were canceled or wrong (PYPSAEUR-03)")
        return 1
    print("PASS: population weighting matches cell populations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
