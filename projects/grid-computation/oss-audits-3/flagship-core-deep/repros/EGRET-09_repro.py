"""Reproducer for EGRET-09: _calculate_pf_constant and _calculate_pfl_constant use +shift instead of -shift."""
import math
import sys

from egret.model_library.defn import BasePointType
from egret.model_library.transmission import tx_calc


def main() -> int:
    r, x, tau, shift_deg = 0.02, 0.1, 1.05, 10.0
    shift = math.radians(shift_deg)
    vf, vt = 1.02, 0.98
    va_f, va_t = 5.0, 0.0
    tn, tm = math.radians(va_f), math.radians(va_t)
    d0 = tn - tm

    branch = {
        "branch_type": "transformer",
        "from_bus": "b1",
        "to_bus": "b2",
        "resistance": r,
        "reactance": x,
        "charging_susceptance": 0.0,
        "transformer_tap_ratio": tau,
        "transformer_phase_shift": shift_deg,
    }
    buses = {"b1": {"vm": vf, "va": va_f}, "b2": {"vm": vt, "va": va_t}}

    g = tx_calc.calculate_conductance(branch)
    b = tx_calc.calculate_susceptance(branch) / tau
    expected_pf_c = 0.5 * g * ((vf / tau) ** 2 - vt ** 2) - b * vf * vt * (
        math.sin(d0 - shift) - math.cos(d0 - shift) * d0
    )
    expected_pfl_c = (g / tau ** 2) * vf ** 2 + g * vt ** 2 - 2 * (g / tau) * vf * vt * (
        math.sin(d0 - shift) * d0 + math.cos(d0 - shift)
    )

    got_pf_c = tx_calc._calculate_pf_constant({"t1": branch}, buses, ["t1"], BasePointType.SOLUTION)[0]
    got_pfl_c = tx_calc._calculate_pfl_constant({"t1": branch}, buses, ["t1"], BasePointType.SOLUTION)[0]

    # Also flatstart lossless phase shifter
    b_ll = dict(branch, resistance=0.0, transformer_tap_ratio=1.0)
    expected_flat = -tx_calc.calculate_susceptance(b_ll) * math.sin(-shift)
    got_flat = tx_calc._calculate_pf_constant({"t1": b_ll}, buses, ["t1"], BasePointType.FLATSTART)[0]

    print(f"FLATSTART pf_c: got={got_flat:.6f}, expected={expected_flat:.6f}")
    print(f"SOLUTION  pf_c: got={got_pf_c:.6f}, expected={expected_pf_c:.6f}")
    print(f"SOLUTION pfl_c: got={got_pfl_c:.6f}, expected={expected_pfl_c:.6f}")

    if (
        abs(got_flat - expected_flat) > 1e-9
        or abs(got_pf_c - expected_pf_c) > 1e-9
        or abs(got_pfl_c - expected_pfl_c) > 1e-9
    ):
        print("FAIL: phase-shift sign contradicts docstring and AC branch equations (branch.py:436-450).")
        return 1
    print("PASS: pf_constant and pfl_constant match AC branch equations.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
