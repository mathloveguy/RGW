"""Reproducer for CLIMADA-05: CostBenefit._time_dependency_array returns [nan] when present_year == future_year.

Target: CLIMADA-project/climada_python @ cc0b21516a156384f718e328c59b60138dc1775c
File:   climada/engine/cost_benefit.py:1208-1215

Uses minimal stubs only for optional/heavy GIS packages absent in lean venvs.
Run with:
  /tmp/rgw_oss_3/risk-iam-storage/venv-climada/bin/python CLIMADA-05_repro.py [repo_path]
Exits 1 on unpatched code, 0 on patched code.
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd


def _install_lean_stubs() -> None:
    skip = frozenset([
        "rasterio", "geopandas", "shapely", "cartopy", "pyproj", "h5py", "netCDF4",
        "xarray", "dask", "tqdm", "requests", "urllib3", "openpyxl", "xlrd", "tables",
        "numba", "sklearn", "geopy", "pycountry", "iso3166", "tabulate", "seaborn",
        "yaml", "jsonschema", "contextily", "dill", "pathos", "pebble", "statsmodels",
        "SALib", "overpy", "pypdf", "PIL", "fiona", "pyogrio", "cfgrib", "s3fs", "boto3",
        "zarr", "matplotlib", "mpl_toolkits", "pint", "xlsxwriter", "pyxlsb",
        "xmltodict", "pytesseract", "pyshp", "shapefile", "osgeo", "gdal", "pygmt",
        "deprecation", "peewee", "tenacity", "platformdirs", "pyarrow", "sparse",
        "cftime", "pooch", "rioxarray", "eccodes", "pyhdf", "affine",
    ])
    missing = {name for name in skip if importlib.util.find_spec(name) is None}
    if not missing:
        return

    class _FakeMeta(type):
        def __getattr__(cls, n):
            if n.startswith("__") and n.endswith("__"):
                raise AttributeError(n)
            return _FakeObj()

        def __or__(cls, o):
            return object

        def __ror__(cls, o):
            return object

    class _FakeObj(metaclass=_FakeMeta):
        def __init__(self, *a, **k):
            pass

        def __call__(self, *a, **k):
            return self

        def __getattr__(self, n):
            if n.startswith("__") and n.endswith("__"):
                raise AttributeError(n)
            return _FakeObj()

        def __neg__(self):
            return self

        def __mul__(self, o):
            return self

        def __rmul__(self, o):
            return self

        def __truediv__(self, o):
            return self

        def __rtruediv__(self, o):
            return 1.0

        def __round__(self, n=None):
            return 1

        def __float__(self):
            return 1.0

        def __int__(self):
            return 1

        def __or__(self, o):
            return object

        def __ror__(self, o):
            return object

        @classmethod
        def from_list(cls, *a, **k):
            return cls()

    class _FakeModule(types.ModuleType):
        def __getattr__(self, name):
            if (name.startswith("__") and name.endswith("__")) or name == "__path__":
                raise AttributeError(name)
            sub = _FakeModule(f"{self.__name__}.{name}")
            sub.__path__ = []
            sys.modules[sub.__name__] = sub
            setattr(self, name, sub)
            return sub

        def __call__(self, *a, **k):
            return _FakeObj()

        def __or__(self, o):
            return object

        def __ror__(self, o):
            return object

    class _FallbackFinder:
        def find_spec(self, fullname, path, target=None):
            if fullname.split(".")[0] in missing:
                return importlib.machinery.ModuleSpec(fullname, self, is_package=True)
            return None

        def create_module(self, spec):
            m = _FakeModule(spec.name)
            m.__path__ = []
            return m

        def exec_module(self, module):
            pass

    sys.meta_path.append(_FallbackFinder())
    presets = [
        ("pint", dict(UnitRegistry=_FakeObj, Quantity=_FakeObj)),
        ("xarray", dict(Dataset=_FakeObj, DataArray=_FakeObj)),
        ("matplotlib", dict(use=lambda *a, **k: None, rcParams={})),
        ("matplotlib.patches", dict(FancyArrowPatch=_FakeObj, Rectangle=_FakeObj)),
        ("matplotlib.colors", dict(Normalize=_FakeObj, LogNorm=_FakeObj, ListedColormap=_FakeObj, LinearSegmentedColormap=_FakeObj, to_rgba=lambda *a, **k: (0, 0, 0, 1))),
        ("matplotlib.cm", dict(get_cmap=lambda *a, **k: _FakeObj(), rainbow=lambda xs: np.zeros((len(xs), 4)))),
        ("matplotlib.lines", dict(Line2D=_FakeObj)),
        ("cartopy", dict()),
        ("cartopy.crs", dict(PlateCarree=_FakeObj)),
        ("pyproj", dict(CRS=_FakeObj, Transformer=_FakeObj)),
        ("pyproj.crs", dict(CRS=_FakeObj)),
        ("pyproj.crs.crs", dict(CRS=_FakeObj)),
        ("rasterio", dict()),
        ("rasterio.crs", dict(CRS=_FakeObj)),
        ("geopandas", dict(GeoDataFrame=pd.DataFrame, GeoSeries=pd.Series)),
        ("shapely", dict()),
        ("shapely.geometry", dict(Point=_FakeObj, Polygon=_FakeObj, MultiPolygon=_FakeObj, box=_FakeObj)),
        ("shapely.geometry.point", dict(Point=_FakeObj)),
        ("tqdm", dict(tqdm=_FakeObj)),
        ("tabulate", dict(tabulate=lambda *a, **k: "")),
        ("numba", dict(jit=lambda *a, **k: (lambda f: f), njit=lambda *a, **k: (lambda f: f))),
        ("deprecation", dict(deprecated=lambda *a, **k: (lambda f: f))),
    ]
    for name, attrs in presets:
        if name.split(".")[0] not in missing:
            continue
        m = _FakeModule(name)
        m.__path__ = []
        for k, v in attrs.items():
            setattr(m, k, v)
        sys.modules[name] = m
        if "." in name:
            p, c = name.rsplit(".", 1)
            setattr(sys.modules[p], c, m)


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_3/risk-iam-storage/climada_python")
    _install_lean_stubs()
    sys.path.insert(0, str(repo))

    from climada.engine.cost_benefit import CostBenefit

    cb = CostBenefit()
    cb.present_year = 2020
    cb.future_year = 2020

    failures = []
    for depen in (1, 2):
        arr = cb._time_dependency_array(imp_time_depen=depen)
        if not np.allclose(arr, np.array([1.0])):
            failures.append(f"imp_time_depen={depen} returned {arr} (expected [1.0])")

    if failures:
        for f in failures:
            print("FAIL:", f)
        return 1

    print("PASS: present_year == future_year returns [1.0] for imp_time_depen=1 and 2.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
