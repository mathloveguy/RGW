#!/usr/bin/env python3
"""Realistic leap-year (2020) energy-system impact benchmark for PYPSAEUR-01.

Measures how much `scripts/time_aggregation.py:87` (`=` instead of `+=` when
dropping Feb 29 in averaging mode) distorts total annual weighted demand,
system cost, and CO2 emissions at 3h, 6h, and 24h resolutions.
"""

from __future__ import annotations

import argparse
import ast
import json
import tempfile
import types
from pathlib import Path

import numpy as np
import pandas as pd


def run_averaging(repo: Path, offset: str, year: int = 2020) -> pd.DataFrame:
    src_path = repo / "scripts" / "time_aggregation.py"
    tree = ast.parse(src_path.read_text(encoding="utf-8"), filename=str(src_path))
    avg_body = None
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            test = ast.unparse(node.test)
            if "resolution[0] == 'averaging'" in test or 'resolution[0] == "averaging"' in test:
                avg_body = node.body
                break
    if avg_body is None:
        raise RuntimeError(f"Could not find averaging block in {src_path}")
    mod = ast.Module(body=avg_body, type_ignores=[])
    ast.fix_missing_locations(mod)
    code = compile(mod, str(src_path), "exec")

    sns = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
    sws = pd.DataFrame({"objective": 1.0, "stores": 1.0, "generators": 1.0}, index=sns)
    n = types.SimpleNamespace(snapshots=sns, snapshot_weightings=sws)
    with tempfile.TemporaryDirectory() as tmp:
        out_csv = Path(tmp) / "sw.csv"
        snakemake = types.SimpleNamespace(
            params=types.SimpleNamespace(drop_leap_day=True),
            output=types.SimpleNamespace(snapshot_weightings=str(out_csv)),
        )
        ns = {
            "pd": pd,
            "n": n,
            "resolution": ("averaging", offset),
            "logger": types.SimpleNamespace(info=lambda *a, **k: None),
            "snakemake": snakemake,
        }
        exec(code, ns)
        return pd.read_csv(out_csv, index_col=0, parse_dates=True)


def run_benchmark(repo: Path) -> dict:
    # Synthetic EU-scale hourly load (mean 50 GW, winter-peaking) + gas/VRE dispatch proxy.
    sns = pd.date_range("2020-01-01", "2020-12-31 23:00", freq="h")
    doy = sns.dayofyear.values
    hr = sns.hour.values
    load_gw = 50.0 * (1.0 + 0.18 * np.cos(2 * np.pi * (doy - 15) / 366.0) + 0.12 * np.sin(2 * np.pi * (hr - 8) / 24.0))
    wind_cf = np.clip(0.32 + 0.14 * np.cos(2 * np.pi * (doy - 10) / 366.0), 0.05, 0.85)
    # 70 GW wind + remaining served by CCGT at 70 EUR/MWh and 0.37 tCO2/MWh.
    gas_gw = np.maximum(0.0, load_gw - 70.0 * wind_cf)
    hourly = pd.DataFrame({"load_gw": load_gw, "gas_gw": gas_gw}, index=sns)

    out = {}
    for offset in ("1h", "3h", "6h", "24h"):
        sws = run_averaging(repo, offset, year=2020)
        resampled = hourly.resample(offset).mean().reindex(sws.index)
        w = sws["objective"].values
        load_twh = float((resampled["load_gw"].values * w).sum() / 1000.0)
        gas_twh = float((resampled["gas_gw"].values * w).sum() / 1000.0)
        cost_meur = gas_twh * 70.0
        co2_mt = gas_twh * 0.37
        out[offset] = {
            "total_hours": float(w.sum()),
            "missing_hours": float(8784.0 - w.sum()),
            "load_twh": load_twh,
            "gas_twh": gas_twh,
            "opex_meur": cost_meur,
            "co2_mt": co2_mt,
            "march_1_weight_h": float(sws.loc[pd.Timestamp("2020-03-01 00:00:00"), "objective"]),
        }
    return out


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
