"""Reproducer for PUDL-03: generation_fuel_combined_agg_eia923 discards gfn.assign(fuel_mmbtu_per_unit=...)."""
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

    m = types.ModuleType("pudl.output")
    m.__path__ = [str(REPO / "src" / "pudl" / "output")]
    sys.modules["pudl.output"] = m

    dtypes_mod = types.ModuleType("pudl.metadata.dtypes")
    dtypes_mod.apply_pudl_dtypes = lambda df, **kw: df
    dtypes_mod.get_pudl_dtypes = lambda **kw: {}
    sys.modules["pudl.metadata.dtypes"] = dtypes_mod


_install_minimal_stubs()
sys.path.insert(0, str(REPO / "src"))

from pudl.output.eia923 import time_aggregated_eia923_asset_factory  # noqa: E402

assets = time_aggregated_eia923_asset_factory(freq="YS")
gf_combined_agg = next(a for a in assets if a.__name__ == "generation_fuel_combined_agg_eia923")

gf_combined = pd.DataFrame(
    {
        "report_date": pd.to_datetime(["2023-01-01", "2023-01-01", "2023-01-01"]),
        "plant_id_eia": [1, 2, 3],
        "fuel_type_code_pudl": ["gas", "nuclear", "nuclear"],
        "energy_source_code": ["NG", "NUC", "NUC"],
        "prime_mover_code": ["CT", "ST", "ST"],
        "fuel_consumed_units": [100.0, 10.0, 0.0],
        "fuel_consumed_for_electricity_units": [100.0, 10.0, 0.0],
        "fuel_consumed_mmbtu": [1030.0, 250.0, 5000.0],
        "fuel_consumed_for_electricity_mmbtu": [1030.0, 250.0, 5000.0],
        "net_generation_mwh": [120.0, 20.0, 500.0],
        "data_maturity": ["final", "final", "final"],
        "reporting_frequency_code_prime_mover_energy_source": ["M", "M", "M"],
    }
)
pu = pd.DataFrame(
    {
        "report_date": pd.to_datetime(["2023-01-01", "2023-01-01", "2023-01-01"]),
        "plant_id_eia": [1, 2, 3],
        "plant_id_pudl": [1, 2, 3],
        "plant_name_eia": ["P1", "P2", "P3"],
        "utility_id_eia": [10, 20, 30],
        "utility_id_pudl": [10, 20, 30],
        "utility_name_eia": ["U1", "U2", "U3"],
        "data_maturity": ["final", "final", "final"],
    }
)

out = gf_combined_agg(gf_combined, pu).set_index("plant_id_eia")
got_ng = float(out.loc[1, "fuel_mmbtu_per_unit"])
got_nuc_nonzero = float(out.loc[2, "fuel_mmbtu_per_unit"])
got_nuc_zero = out.loc[3, "fuel_mmbtu_per_unit"]
print(f"NG (plant 1): fuel_mmbtu_per_unit={got_ng} (expected 10.3)")
print(f"NUC nonzero units (plant 2): fuel_mmbtu_per_unit={got_nuc_nonzero} (expected 25.0)")
print(f"NUC zero units (plant 3): fuel_mmbtu_per_unit={got_nuc_zero!r} (expected NaN)")

if not np.isclose(got_ng, 10.3) or not np.isclose(got_nuc_nonzero, 25.0) or not pd.isna(got_nuc_zero):
    print("FAIL: generation_fuel_combined_agg_eia923 dropped gfn.assign(fuel_mmbtu_per_unit=...)")
    sys.exit(1)
print("PASS: nuclear fuel_mmbtu_per_unit populated when units != 0 and NaN when units == 0")
