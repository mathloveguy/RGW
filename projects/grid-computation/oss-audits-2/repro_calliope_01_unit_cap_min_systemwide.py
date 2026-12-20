"""Minimal reproducer for calliope-project/calliope CALLIOPE-01.

Pinned commit: d871ceeeed7a724ee26b9b1fd45cac3a7e91c3e2 (0.7.0)

Root cause:
    In src/calliope/math/milp.yaml:307, `unit_capacity_min_systemwide_milp`
    has `where: "purchased_units AND purchased_units_max_systemwide"` instead
    of `purchased_units_min_systemwide`. Whenever a user sets
    `purchased_units_min_systemwide` without also setting
    `purchased_units_max_systemwide`, the constraint is silently omitted.

Usage:
    python -B repro_calliope_01_unit_cap_min_systemwide.py
    python -B repro_calliope_01_unit_cap_min_systemwide.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import calliope


def run_case(with_max: bool) -> tuple[float, int]:
    gen_a = {
        "base_tech": "supply",
        "carrier_out": "power",
        "cap_method": "integer",
        "flow_cap_per_unit": 10,
        "purchased_units_min_systemwide": 3,
        "cost_purchase": {"data": 1000, "index": ["monetary"], "dims": ["costs"]},
        "cost_source_use": {"data": 1, "index": ["monetary"], "dims": ["costs"]},
        "lifetime": 25,
    }
    if with_max:
        gen_a["purchased_units_max_systemwide"] = 10
    data = {
        "config": {
            "init": {
                "name": "test_milp",
                "extra_math": ["milp"],
                "subset": {"timesteps": ["2005-01-01", "2005-01-01"]},
            },
            "build": {"backend": "highs"},
            "solve": {"solver": "highs"},
        },
        "data_definitions": {
            "objective_cost_weights": {"data": 1, "index": ["monetary"], "dims": ["costs"]},
        },
        "techs": {
            "demand_elec": {
                "base_tech": "demand",
                "carrier_in": "power",
                "sink_use_equals": {
                    "data": [10, 10],
                    "index": ["2005-01-01 00:00", "2005-01-01 01:00"],
                    "dims": ["timesteps"],
                },
            },
            "gen_a": gen_a,
        },
        "nodes": {
            "n1": {"techs": {"demand_elec": {}, "gen_a": {}}},
            "n2": {"techs": {"gen_a": {}}},
        },
    }
    m = calliope.read_dict(data)
    m.build()
    m.solve()
    units = float(m.results.purchased_units.sel(techs="gen_a").sum())
    n_rows = int(m.backend.constraints["unit_capacity_min_systemwide_milp"].notnull().sum())
    return units, n_rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    units_no_max, rows_no_max = run_case(False)
    units_with_max, rows_with_max = run_case(True)
    print(f"without max_systemwide: units={units_no_max}, constraint_rows={rows_no_max}")
    print(f"with    max_systemwide: units={units_with_max}, constraint_rows={rows_with_max}")

    if args.verify_fix:
        assert np.isclose(units_no_max, 3.0) and rows_no_max == 1
        assert np.isclose(units_with_max, 3.0) and rows_with_max == 1
        print("RESULT: FIX VERIFIED")
    else:
        assert np.isclose(units_no_max, 1.0) and rows_no_max == 0
        assert np.isclose(units_with_max, 3.0) and rows_with_max == 1
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
