"""Minimal reproducer for oemof/tespy TESPY-01: CombustionEngine.energy_balance_deriv().

Pinned commit: 5411c38c43880a6ab826a0c60e50477b64d1d28a (v0.12.3.dev0)

Root cause:
    In src/tespy/components/combustion/engine.py:588-596,
    CombustionEngine.energy_balance_deriv() gates both cooling-water mass-flow
    Jacobian entries on `if i0.m.is_var:`, unconditionally reads `i1.m.J_col`,
    and omits `i0.m._factor` / `i1.m._factor` when both inlets share a reference:
      - Case A (i0.m free, i1.m fixed): raises ValueError reading i1.m.J_col.
      - Case B (i0.m fixed, i1.m free): leaves J[k, i1.m.J_col] = 0.0 instead of
        -(o1.h - i1.h) (~ -83.9 kJ/kg).
      - Case C (i1.m = Ref(i0.m, 2.0, 0.0)): omits the factor 2.0, yielding
        ~ -85.8 kJ/kg instead of ~ -87.7 kJ/kg.

Usage:
    python -B repro_tespy_01_combustion_engine_deriv.py              # confirms bugs on unpatched
    python -B repro_tespy_01_combustion_engine_deriv.py --verify-fix # confirms fix on patched
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

from tespy.components import CombustionEngine, Sink, Source
from tespy.connections import Connection, Ref
from tespy.networks import Network


def build_engine(case: str) -> tuple[Network, CombustionEngine]:
    nw = Network(iterinfo=False)
    nw.units.set_defaults(pressure="bar", temperature="degC", heat="kW", power="kW")
    amb = Source("ambient")
    fuel = Source("fuel")
    fg = Sink("flue gas")
    cw1_in = Source("cw1 in")
    cw1_out = Sink("cw1 out")
    cw2_in = Source("cw2 in")
    cw2_out = Sink("cw2 out")
    chp = CombustionEngine("engine")

    c_air = Connection(amb, "out1", chp, "in3")
    c_fuel = Connection(fuel, "out1", chp, "in4")
    c_fg = Connection(chp, "out3", fg, "in1")
    c1_in = Connection(cw1_in, "out1", chp, "in1")
    c1_out = Connection(chp, "out1", cw1_out, "in1")
    c2_in = Connection(cw2_in, "out1", chp, "in2")
    c2_out = Connection(chp, "out2", cw2_out, "in1")
    nw.add_conns(c_air, c_fuel, c_fg, c1_in, c1_out, c2_in, c2_out)

    chp.set_attr(pr1=0.98, pr2=0.98, P=-500, lamb=1.5)
    c_air.set_attr(
        fluid={"N2": 0.76, "O2": 0.23, "CO2": 0.0004, "H2O": 0.0096}, T=25, p=1
    )
    c_fuel.set_attr(fluid={"CH4": 1}, T=25)
    c1_in.set_attr(fluid={"water": 1}, T=60, p=2)
    c2_in.set_attr(fluid={"water": 1}, T=70, p=2)

    if case == "A_i0_var_i1_fixed":
        c1_out.set_attr(T=80)
        c2_in.set_attr(m=10)
    elif case == "B_i0_fixed_i1_var":
        c1_in.set_attr(m=10)
        c2_out.set_attr(T=90)
    elif case == "C_ref_factor_2":
        c1_out.set_attr(T=80)
        c2_in.set_attr(m=Ref(c1_in, 2.0, 0.0))
    else:
        raise ValueError(case)
    return nw, chp


def run_with_jacobian_spy(case: str) -> dict[str, object]:
    orig_deriv = CombustionEngine.energy_balance_deriv
    captured: list[dict[str, tuple[float, float]]] = []

    def spy_deriv(self, increment_filter, k, dependents=None):
        orig_deriv(self, increment_filter, k, dependents)
        i0, i1 = self.inl[0], self.inl[1]
        entry: dict[str, tuple[float, float]] = {}
        seen: set[int] = set()
        for label, var in (("i0.m", i0.m), ("i1.m", i1.m)):
            if var.is_var and var.J_col not in seen:
                seen.add(var.J_col)
                j_ana = float(self.jacobian.get((k, var.J_col), 0.0))
                ref = (
                    var._reference_container
                    if var._reference_container is not None
                    else var
                )
                eps = 1e-4
                old = ref.val_SI
                ref.val_SI = old + eps
                fp = self.energy_balance_func()
                ref.val_SI = old - eps
                fm = self.energy_balance_func()
                ref.val_SI = old
                j_fd = (fp - fm) / (2.0 * eps)
                entry[label] = (j_ana, j_fd)
        if entry:
            captured.append(entry)

    CombustionEngine.energy_balance_deriv = spy_deriv
    try:
        nw, _ = build_engine(case)
        nw.solve("design", max_iter=30)
        nw.assert_convergence()
        return {"ok": True, "last": captured[-1] if captured else {}}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        CombustionEngine.energy_balance_deriv = orig_deriv


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-fix", action="store_true")
    args = parser.parse_args()

    res_a = run_with_jacobian_spy("A_i0_var_i1_fixed")
    res_b = run_with_jacobian_spy("B_i0_fixed_i1_var")
    res_c = run_with_jacobian_spy("C_ref_factor_2")

    print(f"Case A (i0.m free, i1.m fixed): {res_a}")
    print(f"Case B (i0.m fixed, i1.m free): {res_b}")
    print(f"Case C (i1.m = Ref(i0.m, 2, 0)): {res_c}")

    if args.verify_fix:
        for name, res in (("A", res_a), ("B", res_b), ("C", res_c)):
            assert res["ok"], f"Case {name} failed: {res}"
            last = res["last"]
            assert last, f"Case {name} captured no cooling mass-flow derivative"
            for label, (j_ana, j_fd) in last.items():
                assert np.isclose(j_ana, j_fd, rtol=1e-5, atol=1e-2), (
                    f"Case {name} {label}: J_ana={j_ana}, J_fd={j_fd}"
                )
        print("RESULT: FIX VERIFIED")
    else:
        assert not res_a["ok"], "Expected Case A to fail on unpatched"
        assert res_b["ok"]
        j_ana_b, j_fd_b = res_b["last"]["i1.m"]
        assert j_ana_b == 0.0 and abs(j_fd_b) > 5e4
        assert res_c["ok"]
        j_ana_c, j_fd_c = res_c["last"]["i0.m"]
        assert abs(j_ana_c - j_fd_c) > 1e3
        print("RESULT: BUG CONFIRMED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
