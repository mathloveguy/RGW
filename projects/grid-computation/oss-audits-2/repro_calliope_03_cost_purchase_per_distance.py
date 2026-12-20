"""Minimal reproducer for calliope-project/calliope CALLIOPE-03.

Pinned commit: d871ceeeed7a724ee26b9b1fd45cac3a7e91c3e2 (0.7.0)

Root cause:
    In src/calliope/math/milp.yaml:445, `cost_investment_purchase` uses
    `where: cost_purchase AND purchased_units`. Unlike `cost_investment_flow_cap`
    in base.yaml:1210 (`cost_flow_cap OR cost_flow_cap_per_distance`), it omits
    `cost_purchase_per_distance`, silently dropping distance-based transmission
    purchase costs whenever `cost_purchase` is not explicitly specified.

Usage:
    python -B repro_calliope_03_cost_purchase_per_distance.py
    python -B repro_calliope_03_cost_purchase_per_distance.py --verify-fix
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

import calliope


def run_case(include_cost_purchase_zero: bool) -> tuple[float, float]:
    line_ab = {
        "base_tech": "transmission",
        "link_from": "n1",
        "link_to": "n2",
        "carrier_in": "power",
        "carrier_out": "power",
        "cap_method": "integer",
        "flow_cap_per_unit": 20,
        "distance": 100.0,
        "cost_purchase_per_distance": {"data": 50.0, "index": ["monetary"], "dims": ["costs"]},
        "lifetime": 25,
    }
    if include_cost_purchase_zero:
        line_ab["cost_purchase"] = {"data": 0.0, "index": ["monetary"], "dims": ["costs"]}
    data = {
        "config": {
            "init": {
                "name": "test_tx",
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
            "gen_a": {
                "base_tech": "supply",
                "carrier_out": "power",
                "cost_source_use": {"data": 1, "index": ["monetary"], "dims": ["costs"]},
            },
            "line_ab": line_ab,
        },
        "nodes": {
            "n1": {"techs": {"gen_a": {}}},
            "n2": {"techs": {"demand_elec": {}}},
        },
    }
    m = calliope.read_dict(data)
    m.build()
    m.solve()
    inv_purchase = (
        float(m.results.cost_investment_purchase.sum())
        if "cost_investment_purchase" in m.results
        else 0.0
    )
    total_cost = float(m.results.cost.sum())
    return inv_purchase, total_cost


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    inv_omit, tot_omit = run_case(False)
    inv_zero, tot_zero = run_case(True)
    print(f"cost_purchase omitted: inv_purchase={inv_omit:.4f}, total_cost={tot_omit:.6f}")
    print(f"cost_purchase=0.0:     inv_purchase={inv_zero:.4f}, total_cost={tot_zero:.6f}")

    if args.verify_fix:
        assert np.isclose(inv_omit, 5000.0, atol=1e-6)
        assert np.isclose(inv_zero, 5000.0, atol=1e-6)
        assert np.isclose(tot_omit, tot_zero, atol=1e-6)
        print("RESULT: FIX VERIFIED")
    else:
        assert np.isclose(inv_omit, 0.0, atol=1e-9)
        assert np.isclose(inv_zero, 5000.0, atol=1e-6)
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
