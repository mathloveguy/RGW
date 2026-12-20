#!/usr/bin/env python3
"""Standalone reproducer for PYPSAEUR-02.

Bug: PyPSA/pypsa-eur scripts/build_co2_sequestration_potentials.py:108,117,127
calls `.add(df["STORE_CAP_HCDAUGHTER"])` without `fill_value=0`, so any NaN in
`STORE_CAP_HCDAUGHTER` silently wipes valid aquifer storage capacities to 0 Mt
(or falls back to the lower tier).
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
import tempfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box


def load_module(repo: Path):
    script = repo / "scripts" / "build_co2_sequestration_potentials.py"
    spec = importlib.util.spec_from_file_location("co2_seq", script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("/tmp/rgw_oss_3/flagship-grid-deep/pypsa-eur"),
    )
    args = parser.parse_args()
    mod = load_module(args.repo)

    df = pd.DataFrame(
        {
            "STORAGE_UNIT_ID": ["U1", "U2", "U3", "U4"],
            "STORAGE_UNIT_NAME": ["est_only", "calc_only", "with_hc", "empty"],
            "ASSESS_UNIT_TYPE": ["aquifer"] * 4,
            "EST_STORECAP_MIN": [100.0, 0.0, 50.0, np.nan],
            "STORE_CAP_MIN": [0.0, 120.0, 0.0, np.nan],
            "EST_STORECAP_MEAN": [150.0, 0.0, 75.0, np.nan],
            "STORE_CAP_MEAN": [0.0, 160.0, 0.0, np.nan],
            "EST_STORECAP_MAX": [200.0, 0.0, 100.0, np.nan],
            "STORE_CAP_MAX": [0.0, 220.0, 0.0, np.nan],
            "STORE_CAP_HCDAUGHTER": [np.nan, np.nan, 10.0, np.nan],
        }
    )
    gdf = gpd.GeoDataFrame(
        {
            "COUNTRYCOD": ["DE", "DE", "DE", "DE"],
            "ID": ["U1", "U2", "U3", "U4"],
            "geometry": [box(i, 0, i + 1, 1) for i in range(4)],
        },
        crs="EPSG:4326",
    )

    with tempfile.TemporaryDirectory() as tmp:
        csv_path = Path(tmp) / "storage.csv"
        geojson_path = Path(tmp) / "storage.geojson"
        df.to_csv(csv_path, index=False)
        gdf.to_file(geojson_path, driver="GeoJSON")
        res = mod.create_capacity_map_storage(str(csv_path), str(geojson_path))

    res = res.sort_values("ID").reset_index(drop=True)
    expected = {
        "conservative estimate Mt": [100.0, 120.0, 60.0, 0.0],
        "neutral estimate Mt": [150.0, 160.0, 85.0, 0.0],
        "optimistic estimate Mt": [200.0, 220.0, 110.0, 0.0],
    }

    failures = []
    for col, exp in expected.items():
        got = res[col].tolist()
        print(f"{col}: got={got}, expected={exp}, sum_delta={sum(got) - sum(exp):+.1f} Mt")
        if not np.allclose(got, exp, atol=1e-9):
            failures.append(col)

    if failures:
        print(
            f"FAIL: {len(failures)}/3 capacity columns silently wiped valid rows "
            "when STORE_CAP_HCDAUGHTER is NaN."
        )
        return 1
    print("PASS: All capacity estimates preserve aquifer capacities with NaN HCDAUGHTER.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
