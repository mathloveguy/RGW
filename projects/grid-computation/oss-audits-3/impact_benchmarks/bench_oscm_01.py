#!/usr/bin/env python3
"""Exhaustive IPCC GWP/GTP multi-gas registry benchmark for OSCM-01.

Audits the entire built-in `globalwarmingpotentials` table in
`openscm/openscm-units` across every metric column, reporting exact counts and
percentages of species silently returning `NaN` (and therefore contaminating
total CO2e inventory sums with `NaN` instead of raising `DimensionalityError`).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pint


def run_benchmark() -> dict:
    from openscm_units import ScmUnitRegistry
    from openscm_units._unit_registry import _load_globalwarmingpotentials_frame

    df = _load_globalwarmingpotentials_frame()
    ureg = ScmUnitRegistry()
    ureg.add_standards()

    per_metric = {}
    total_nan_cells = 0
    total_silent_nan = 0
    total_species = int(len(df.index))
    for metric in df.columns:
        nan_species = df[metric][df[metric].isna()].index.tolist()
        silent = 0
        raised = 0
        with ureg.context(metric):
            for sp in nan_species:
                try:
                    q = (1.0 * ureg(f"Mt {sp} / yr")).to("Mt CO2 / yr")
                    if math.isnan(float(q.magnitude)):
                        silent += 1
                except (pint.DimensionalityError, pint.UndefinedUnitError):
                    raised += 1
        total_nan_cells += len(nan_species)
        total_silent_nan += silent
        per_metric[str(metric)] = {
            "total_species": total_species,
            "nan_cells": len(nan_species),
            "silent_nan_conversions": silent,
            "raised_errors": raised,
            "pct_of_table_silent_nan": 100.0 * silent / total_species,
        }

    # Inventory sum contamination check: CO2 + CH4 + CFC13 under SARGWP100
    with ureg.context("SARGWP100"):
        try:
            total = (
                (100.0 * ureg("Mt CO2 / yr")).to("Mt CO2 / yr").magnitude
                + (1.0 * ureg("Mt CH4 / yr")).to("Mt CO2 / yr").magnitude
                + (0.01 * ureg("Mt CFC13 / yr")).to("Mt CO2 / yr").magnitude
            )
            inv_result = "nan" if math.isnan(float(total)) else float(total)
        except (pint.DimensionalityError, pint.UndefinedUnitError) as exc:
            inv_result = f"raised:{type(exc).__name__}"

    return {
        "n_metrics": int(len(df.columns)),
        "n_species": total_species,
        "total_table_cells": int(df.size),
        "total_nan_cells": total_nan_cells,
        "total_silent_nan_conversions": total_silent_nan,
        "pct_of_all_cells_silent_nan": 100.0 * total_silent_nan / int(df.size),
        "pct_of_nan_cells_silent": 100.0 * total_silent_nan / total_nan_cells if total_nan_cells else 0.0,
        "sample_inventory_sum_sargwp100": inv_result,
        "per_metric": per_metric,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = json.dumps(run_benchmark(), indent=2)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
