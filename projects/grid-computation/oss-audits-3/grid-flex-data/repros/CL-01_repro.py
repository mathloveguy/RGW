"""Standalone reproducer for CL-01: CityLearnKPIService._ramping_final disagrees with CostFunction.ramping when net_export=False.

Repo: citylearn-project/CityLearn @ 8bd905f30acb10f71b4b345a154f2707c58af430
File: citylearn/internal/kpi.py:1460-1480 (_ramping_final)
Reference: citylearn/cost_function.py:48-61 (CostFunction.ramping)
"""

from __future__ import annotations

import math
import sys

from citylearn.cost_function import CostFunction
from citylearn.internal.kpi import CityLearnKPIService


def main() -> int:
    cases = [
        ("neg_to_pos_up", [-10.0, 5.0, 8.0], False),
        ("pos_neg_pos_up", [5.0, -10.0, 5.0], False),
        ("pos_neg_pos_down", [5.0, -10.0, 5.0], True),
        ("neg_to_pos_down", [-10.0, 5.0, 8.0], True),
    ]

    mismatches = 0
    for name, values, down_ramp in cases:
        ref = CostFunction.ramping(values, down_ramp=down_ramp, net_export=False)[-1]
        got = CityLearnKPIService._ramping_final(values, down_ramp=down_ramp, net_export=False)
        status = "OK" if math.isclose(ref, got, rel_tol=0.0, abs_tol=1e-12) else "MISMATCH"
        print(f"{name:18s} down_ramp={str(down_ramp):5s} CostFunction={ref:6.2f} _ramping_final={got:6.2f} [{status}]")
        if status == "MISMATCH":
            mismatches += 1

    if mismatches == 0:
        print("PASS: _ramping_final matches CostFunction.ramping for all net_export=False cases.")
        return 0

    print(f"FAIL: {mismatches}/{len(cases)} cases disagree (export clipped after differencing instead of before).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
