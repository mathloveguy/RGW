"""Standalone reproducer for TESPY-02: HeatExchanger.entropy_balance uses pr.val instead of pr.val_SI.

In src/tespy/components/heat_exchangers/base.py:1240, p_star uses
self.get_attr(f"pr{i + 1}").val instead of .val_SI. When nw.units.set_defaults(ratio="%"),
pr=90% gives pr.val=90.0 (instead of 0.90), inflating p_star by 10x and flipping S_irr2 negative.
"""

import sys

from tespy.components import HeatExchanger, Sink, Source
from tespy.connections import Connection
from tespy.networks import Network


def solve_hx(ratio_unit: str):
    nw = Network(iterinfo=False)
    nw.units.set_defaults(temperature="degC", pressure="bar", ratio=ratio_unit)
    hx = HeatExchanger("hx")
    c1 = Connection(Source("h_in"), "out1", hx, "in1")
    c2 = Connection(hx, "out1", Sink("h_out"), "in1")
    c3 = Connection(Source("c_in"), "out1", hx, "in2")
    c4 = Connection(hx, "out2", Sink("c_out"), "in1")
    nw.add_conns(c1, c2, c3, c4)
    c1.set_attr(m=1, p=5, T=120, fluid={"water": 1})
    c2.set_attr(T=80)
    c3.set_attr(m=1.2, p=3, T=20, fluid={"water": 1})
    pr_val = 0.90 if ratio_unit == "-" else 90.0
    hx.set_attr(pr1=pr_val, pr2=pr_val)
    nw.solve("design")
    nw.assert_convergence()
    hx.entropy_balance()
    return hx


def main() -> int:
    hx_si = solve_hx("-")
    hx_pct = solve_hx("%")
    print(f"ratio='-': S_irr1={hx_si.S_irr1:.4f}, S_irr2={hx_si.S_irr2:.4f}, T_mQ1={hx_si.T_mQ1:.4f}, T_mQ2={hx_si.T_mQ2:.4f}")
    print(f"ratio='%': S_irr1={hx_pct.S_irr1:.4f}, S_irr2={hx_pct.S_irr2:.4f}, T_mQ1={hx_pct.T_mQ1:.4f}, T_mQ2={hx_pct.T_mQ2:.4f}")
    if abs(hx_pct.S_irr1 - hx_si.S_irr1) > 1e-6 or abs(hx_pct.S_irr2 - hx_si.S_irr2) > 1e-6:
        print(f"FAIL: S_irr1 ratio={hx_pct.S_irr1/hx_si.S_irr1:.2f}x; S_irr2 flipped to {hx_pct.S_irr2:.4f} W/K")
        return 1
    print("PASS: HeatExchanger.entropy_balance is invariant to ratio display unit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
