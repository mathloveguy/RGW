"""Reproducer for EGRET-07: calculate_ptdf_factorization checks mapping_bus_to_idx instead of mapping_branch_to_idx."""
import sys

from egret.model_library.transmission.tx_calc import calculate_ptdf_factorization


def main() -> int:
    buses = {"b1": {"vm": 1.0, "va": 0.0}, "b2": {"vm": 1.0, "va": 0.0}}
    branches = {
        "l1": {
            "branch_type": "line",
            "from_bus": "b1",
            "to_bus": "b2",
            "resistance": 0.01,
            "reactance": 0.1,
            "charging_susceptance": 0.0,
        }
    }
    interfaces = {"if1": {"lines": ["l1"], "line_orientation": [1]}}
    try:
        res = calculate_ptdf_factorization(
            branches,
            buses,
            ["l1"],
            ["b1", "b2"],
            "b1",
            interfaces=interfaces,
            index_set_interface=["if1"],
        )
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1
    print(f"PASS: returned {len(res)} items including interface matrix shape {res[-1].shape}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
