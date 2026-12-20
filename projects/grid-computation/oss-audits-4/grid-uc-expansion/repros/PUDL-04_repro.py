"""Reproducer for PUDL-04: _core_eia923__energy_storage passes 'fuel_unit' instead of 'fuel_units' to simplify_strings."""
from __future__ import annotations

import logging
import sys
import types
import typing
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/pudl")


def _install_minimal_stubs() -> None:
    """Stub optional heavy dependencies not installed in a lean repro environment."""

    class _Dummy:
        def __init__(self, *a, **kw):
            pass

        def __getattr__(self, name):
            return _Dummy()

        def __call__(self, *a, **kw):
            return _Dummy()

        def __class_getitem__(cls, item):
            return typing.Any

    def _make_mod(name: str) -> types.ModuleType:
        class _Mod(types.ModuleType):
            def __getattr__(self, attr):
                sub = f"{name}.{attr}"
                if sub in sys.modules:
                    return sys.modules[sub]
                if attr in ("asset", "asset_check", "multi_asset", "op", "graph", "job"):
                    def _dec(*a, **kw):
                        if len(a) == 1 and callable(a[0]) and not kw:
                            return a[0]
                        return lambda fn: fn

                    return _dec
                if attr.endswith("Warning"):
                    return type(attr, (UserWarning,), {})
                if attr in ("getLogger", "get_dagster_logger"):
                    return logging.getLogger
                return _Dummy

        m = _Mod(name)
        m.__path__ = []
        return m

    for name in [
        "dagster",
        "geopandas",
        "geopandas.array",
        "polars",
        "polars.datatypes",
        "geoarrow",
        "geoarrow.pyarrow",
        "requests",
        "requests.adapters",
        "urllib3",
        "urllib3.util",
        "urllib3.util.retry",
        "boto3",
        "botocore",
        "botocore.exceptions",
        "gcsfs",
        "gcsfs.retry",
        "google",
        "google.auth",
        "google.auth.exceptions",
        "usaddress",
        "upath",
        "coloredlogs",
        "colorama",
        "dotenv",
        "tqdm",
        "frictionless",
        "timezonefinder",
        "shapely",
        "shapely.geometry",
        "fsspec",
        "xlsxwriter",
        "calamine",
        "pandera",
        "pandera.pandas",
        "pandera.polars",
        "pandera.constants",
        "pandera.errors",
        "pint",
    ]:
        sys.modules.setdefault(name, _make_mod(name))

    for pkg, sub in [("pudl.transform", "transform"), ("pudl.output", "output")]:
        m = types.ModuleType(pkg)
        m.__path__ = [str(REPO / "src" / "pudl" / sub)]
        sys.modules[pkg] = m

    meta_cls = types.ModuleType("pudl.metadata.classes")
    meta_cls.PUDL_PACKAGE = types.SimpleNamespace(encode=lambda df: df)
    meta_cls.Resource = _Dummy
    sys.modules["pudl.metadata.classes"] = meta_cls

    dtypes_mod = types.ModuleType("pudl.metadata.dtypes")
    dtypes_mod.apply_pudl_dtypes = lambda df, **kw: df
    dtypes_mod.get_pudl_dtypes = lambda **kw: {}
    sys.modules["pudl.metadata.dtypes"] = dtypes_mod


_install_minimal_stubs()
sys.path.insert(0, str(REPO / "src"))

from pudl.transform.eia923 import _core_eia923__energy_storage  # noqa: E402

raw = pd.DataFrame(
    {
        "plant_id_eia": [1, 2, 3, 4],
        "report_year": [2023, 2023, 2023, 2023],
        "associated_combined_heat_power": ["N", "N", "N", "N"],
        "energy_source_code": ["MWH", "NG", "DFO", "SUB"],
        "fuel_units": ["Megawatthours", "  MCF ", "Barrels", "Short Tons"],
        "net_generation_mwh_january": [10.0, 20.0, 30.0, 40.0],
    }
)

out = _core_eia923__energy_storage(raw).sort_values("plant_id_eia")
got = out["fuel_units"].tolist()
expected = ["mwh", "mcf", "barrels", "short_tons"]
print(f"fuel_units: got={got}, expected={expected}")

if got != expected:
    print("FAIL: _core_eia923__energy_storage skipped simplify_strings on 'fuel_units' (passed 'fuel_unit')")
    sys.exit(1)
print("PASS: fuel_units simplified and mapped cleanly")
