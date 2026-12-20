"""Reproducer for EGRET-08: _calculate_Bd references undefined buses for BasePointType.SOLUTION."""
import sys

from egret.model_library.defn import BasePointType
from egret.model_library.transmission.tx_calc import _calculate_Bd


def main() -> int:
    buses = {"b1": {"vm": 1.02, "va": 5.0}, "b2": {"vm": 0.98, "va": 0.0}}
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
    try:
        Bd = _calculate_Bd(branches, ["l1"], base_point=BasePointType.SOLUTION, buses=buses)
    except TypeError:
        try:
            Bd = _calculate_Bd(branches, ["l1"], base_point=BasePointType.SOLUTION)
        except Exception as exc:
            print(f"FAIL: {type(exc).__name__}: {exc}")
            return 1
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1
    print(f"PASS: Bd[0,0]={Bd[0, 0]:.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
