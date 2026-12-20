"""Reproducer for PUDL-01: _core_eia923__monthly_cooling_system_information multiplies annual CFS rates by cfs_in_gpm twice."""
from __future__ import annotations

import logging
import sys
import types
import typing
from pathlib import Path

import numpy as np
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

    # Avoid importing sibling transform/output modules and full frictionless package schema.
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

from pudl.transform.eia923 import _core_eia923__monthly_cooling_system_information  # noqa: E402

CFS_IN_GPM = 448.8311688
raw = pd.DataFrame(
    {
        "plant_id_eia": [1],
        "report_year": [2008],
        "report_month": [1],
        "cooling_id_eia": ["C1"],
        "cooling_type": ["rc"],
        "monthly_average_consumption_rate_gallons_per_minute": [10.0],
        "monthly_average_discharge_rate_gallons_per_minute": [20.0],
        "monthly_average_diversion_rate_gallons_per_minute": [30.0],
        "monthly_average_withdrawal_rate_gallons_per_minute": [40.0],
        "annual_average_consumption_rate_cubic_feet_per_second": [1.0],
        "annual_average_discharge_rate_cubic_feet_per_second": [2.0],
        "annual_average_withdrawal_rate_cubic_feet_per_second": [3.0],
    }
)

out = _core_eia923__monthly_cooling_system_information(raw)
expected = {
    "monthly_average_consumption_rate_gallons_per_minute": 10.0 * CFS_IN_GPM,
    "annual_average_consumption_rate_gallons_per_minute": 1.0 * CFS_IN_GPM,
    "annual_average_discharge_rate_gallons_per_minute": 2.0 * CFS_IN_GPM,
    "annual_average_withdrawal_rate_gallons_per_minute": 3.0 * CFS_IN_GPM,
}

bad = []
for col, exp in expected.items():
    got = float(out[col].iloc[0])
    ratio = got / exp
    print(f"{col}: got={got:.6f}, expected={exp:.6f}, ratio={ratio:.6f}x")
    if not np.isclose(got, exp, rtol=1e-9):
        bad.append(col)

if bad:
    print(f"FAIL: annual CFS rate column(s) multiplied by cfs_in_gpm twice: {bad}")
    sys.exit(1)
print("PASS: all CFS-to-GPM rate columns converted exactly once")
