"""Reproducer for PUDL-02: groupby_agg_label_unique_source_or_mixed labels identical repeated sources as 'mixed'."""
from __future__ import annotations

import logging
import sys
import types
import typing
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/rgw_oss_4/grid-uc-expansion/pudl")


def _install_external_stubs() -> None:
    """Stub optional heavy external dependencies not installed in a lean repro environment."""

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
        "gcsfs",
        "xlsxwriter",
        "calamine",
    ]:
        sys.modules.setdefault(name, _make_mod(name))


_install_external_stubs()
sys.path.insert(0, str(REPO / "src"))

from pudl.helpers import groupby_agg_label_unique_source_or_mixed  # noqa: E402

cases = [
    ("repeated_original", pd.Series(["original", "original"]), "original"),
    ("repeated_with_na", pd.Series(["eiaapi", pd.NA, "eiaapi"]), "eiaapi"),
    ("distinct_sources", pd.Series(["original", "rolling_avg"]), "mixed"),
    ("single_source", pd.Series(["original"]), "original"),
    ("all_na", pd.Series([pd.NA, None]), pd.NA),
]

bad = []
for name, series, expected in cases:
    got = groupby_agg_label_unique_source_or_mixed(series)
    print(f"{name}: input={series.tolist()} -> got={got!r}, expected={expected!r}")
    if pd.isna(expected):
        if not pd.isna(got):
            bad.append(name)
    elif got != expected:
        bad.append(name)

if bad:
    print(f"FAIL: groupby_agg_label_unique_source_or_mixed failed cases: {bad}")
    sys.exit(1)
print("PASS: unique repeated sources preserved; only distinct sources labeled 'mixed'")
