#!/usr/bin/env python3
"""CO2Stop-schema NaN-rate sensitivity benchmark for PYPSAEUR-02.

NOTE: Real CO2Stop database files are NOT bundled in this repo. This script
constructs a deterministic 200-unit synthetic aquifer table matching CO2Stop's
exact column schema (~500 Gt total neutral potential, log-normal unit sizes)
and sweeps `STORE_CAP_HCDAUGHTER` missingness from 10% to 90% to quantify how
`.add(..., fill_value=0)` omission scales continent-scale capacity loss.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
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


def run_benchmark(repo: Path, n_units: int = 200, seed: int = 42) -> dict:
    mod = load_module(repo)
    rng = np.random.default_rng(seed)

    # Log-normal aquifer capacities scaled so neutral sum ~= 500 Gt (500,000 Mt) order of magnitude.
    raw = rng.lognormal(mean=0.0, sigma=1.1, size=n_units)
    neutral = raw / raw.sum() * 500_000.0
    conservative = neutral * 0.45
    optimistic = neutral * 1.80
    use_est = rng.random(n_units) < 0.55

    gdf = gpd.GeoDataFrame(
        {
            "COUNTRYCOD": ["EU"] * n_units,
            "ID": [f"U{i:03d}" for i in range(n_units)],
            "geometry": [box(i * 0.1, 0, i * 0.1 + 0.05, 0.05) for i in range(n_units)],
        },
        crs="EPSG:4326",
    )

    sweep = {}
    with tempfile.TemporaryDirectory() as tmp:
        geojson_path = Path(tmp) / "storage.geojson"
        gdf.to_file(geojson_path, driver="GeoJSON")
        for nan_frac in (0.10, 0.25, 0.50, 0.75, 0.90):
            hc = rng.uniform(0.0, 200.0, size=n_units)
            hc[rng.random(n_units) < nan_frac] = np.nan
            df = pd.DataFrame(
                {
                    "STORAGE_UNIT_ID": [f"U{i:03d}" for i in range(n_units)],
                    "STORAGE_UNIT_NAME": [f"unit_{i}" for i in range(n_units)],
                    "ASSESS_UNIT_TYPE": ["aquifer"] * n_units,
                    "EST_STORECAP_MIN": np.where(use_est, conservative, 0.0),
                    "STORE_CAP_MIN": np.where(use_est, 0.0, conservative),
                    "EST_STORECAP_MEAN": np.where(use_est, neutral, 0.0),
                    "STORE_CAP_MEAN": np.where(use_est, 0.0, neutral),
                    "EST_STORECAP_MAX": np.where(use_est, optimistic, 0.0),
                    "STORE_CAP_MAX": np.where(use_est, 0.0, optimistic),
                    "STORE_CAP_HCDAUGHTER": hc,
                }
            )
            csv_path = Path(tmp) / f"s_{int(nan_frac*100)}.csv"
            df.to_csv(csv_path, index=False)
            res = mod.create_capacity_map_storage(str(csv_path), str(geojson_path))
            sweep[f"nan_{int(nan_frac*100)}pct"] = {
                "actual_nan_units": int(np.isnan(hc).sum()),
                "conservative_gt": float(res["conservative estimate Mt"].sum() / 1000.0),
                "neutral_gt": float(res["neutral estimate Mt"].sum() / 1000.0),
                "optimistic_gt": float(res["optimistic estimate Mt"].sum() / 1000.0),
            }
    return {"n_units": n_units, "synthetic_seed": seed, "sweep": sweep}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(args.repo), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
