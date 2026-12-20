"""Standalone reproducer for TESPY-03: CombustionEngine.entropy_balance unit and sign errors.

In src/tespy/components/combustion/engine.py:
- line 1049: uses self.get_attr(f"pr{i + 1}").val instead of .val_SI.
- line 1074: P_irr_i = (1 / eta_mech - 1) * P (negative because P < 0; docstring lines 967, 1021
  specify (1 - 1 / eta_mech) * P > 0).
- lines 1083-1084: S_Q1irr = S_Q12 - S_Q11 and S_Q2irr = S_Q22 - S_Q21 (wrong sign because Q1, Q2 < 0
  so S_Q11, S_Q21 < 0; should be +), causing a large Second Law balance violation.
"""

import sys

from tespy.components import CombustionEngine, PowerSink, Sink, Source
from tespy.connections import Connection, PowerConnection
from tespy.networks import Network

AIR = {"N2": 0.7556, "O2": 0.2315, "Ar": 0.0129}


def solve_engine(ratio_unit: str):
    nw = Network(iterinfo=False)
    nw.units.set_defaults(temperature="degC", pressure="bar", ratio=ratio_unit)
    engine = CombustionEngine("engine")
    c1 = Connection(Source("air"), "out1", engine, "in3")
    c2 = Connection(Source("fuel"), "out1", engine, "in4")
    c3 = Connection(engine, "out3", Sink("flue"), "in1")
    c4 = Connection(Source("w1"), "out1", engine, "in1")
    c5 = Connection(Source("w2"), "out1", engine, "in2")
    c6 = Connection(engine, "out1", Sink("w3"), "in1")
    c7 = Connection(engine, "out2", Sink("w4"), "in1")
    e1 = PowerConnection(engine, "power", PowerSink("grid"), "power")
    nw.add_conns(c1, c2, c3, c4, c5, c6, c7, e1)
    pr_val = 0.90 if ratio_unit == "-" else 90.0
    lamb_val = 2.0 if ratio_unit == "-" else 200.0
    engine.set_attr(pr1=pr_val, pr2=pr_val, lamb=lamb_val, ti=1e6)
    c1.set_attr(p=5, T=25, fluid=AIR)
    c2.set_attr(T=25, fluid={"CH4": 1})
    c4.set_attr(p=3, T=60, m=50, fluid={"H2O": 1})
    c5.set_attr(p=3, T=80, m=50, fluid={"H2O": 1})
    nw.solve("design")
    nw.assert_convergence()
    engine.entropy_balance()
    total_s_gen = (
        engine.S_Qcomb
        - engine.S_Qloss
        + c4.m.val_SI * (c6.s.val_SI - c4.s.val_SI)
        + c5.m.val_SI * (c7.s.val_SI - c5.s.val_SI)
    )
    return engine, total_s_gen


def main() -> int:
    eng_si, s_gen_si = solve_engine("-")
    eng_pct, _ = solve_engine("%")
    balance_err = (eng_si.S_comb + eng_si.S_irr) - s_gen_si
    expected_p_irr = (1.0 - 1.0 / eng_si.eta_mech.val) * eng_si.P.val_SI
    print(f"P_irr_i={eng_si.P_irr_i:.2f} W (expected {expected_p_irr:.2f} W)")
    print(f"S_irr_i={eng_si.S_irr_i:.4f} W/K, S_Q1irr={eng_si.S_Q1irr:.4f} W/K, S_Q2irr={eng_si.S_Q2irr:.4f} W/K")
    print(f"Second Law balance: S_comb+S_irr={eng_si.S_comb+eng_si.S_irr:.4f} vs exact={s_gen_si:.4f} (err={balance_err:+.4f} W/K)")
    print(f"ratio='-' S_irr1={eng_si.S_irr1:.4f}, ratio='%' S_irr1={eng_pct.S_irr1:.4f}")
    if (
        abs(eng_si.P_irr_i - expected_p_irr) > 1e-6
        or abs(balance_err) > 1e-6
        or abs(eng_pct.S_irr1 - eng_si.S_irr1) > 1e-4
    ):
        print("FAIL: CombustionEngine.entropy_balance violates sign/unit consistency.")
        return 1
    print("PASS: CombustionEngine.entropy_balance satisfies Second Law and unit invariance.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
