#!/usr/bin/env python3
"""Standalone reproducer for PYPSAEUR-01.

Bug: PyPSA/pypsa-eur scripts/time_aggregation.py:87 overwrites March 1
snapshot weightings with leap-day weightings (`=`) instead of accumulating
(`+=`) when averaging with `drop_leap_day=True`.
"""

from __future__ import annotations

import argparse
import ast
import sys
import tempfile
import types
from pathlib import Path

import pandas as pd


def run_averaging_block(repo: Path, offset: str, year: int = 2020) -> pd.DataFrame:
    src_path = repo / "scripts" / "time_aggregation.py"
    tree = ast.parse(src_path.read_text(encoding="utf-8"), filename=str(src_path))

    # Locate the `elif resolution[0] == "averaging":` branch inside __main__.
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

    snapshots = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
    sws = pd.DataFrame(
        {"objective": 1.0, "stores": 1.0, "generators": 1.0}, index=snapshots
    )
    n = types.SimpleNamespace(snapshots=snapshots, snapshot_weightings=sws)

    with tempfile.TemporaryDirectory() as tmp:
        out_csv = Path(tmp) / "snapshot_weightings.csv"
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("/tmp/rgw_oss_3/flagship-grid-deep/pypsa-eur"),
    )
    args = parser.parse_args()

    expected_hours = 8784.0  # 2020 is a leap year (366 * 24)
    failures = []
    for offset in ("1h", "3h", "6h", "24h"):
        df = run_averaging_block(args.repo, offset, year=2020)
        total = float(df["objective"].sum())
        march_1 = float(df.loc[pd.Timestamp("2020-03-01 00:00:00"), "objective"])
        step_hours = float(offset[:-1])
        expected_march_1 = step_hours + 24.0
        delta = total - expected_hours
        print(
            f"offset={offset:>3s}: total_hours={total:7.1f} "
            f"(expected {expected_hours:.1f}, delta={delta:+5.1f} h), "
            f"march_1={march_1:4.1f} (expected {expected_march_1:4.1f})"
        )
        if abs(delta) > 1e-9 or abs(march_1 - expected_march_1) > 1e-9:
            failures.append((offset, total, march_1))

    if failures:
        print(f"FAIL: {len(failures)}/4 averaging offsets lost March 1 weightings.")
        return 1
    print("PASS: All averaging offsets preserve 8784.0 leap-year hours.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
