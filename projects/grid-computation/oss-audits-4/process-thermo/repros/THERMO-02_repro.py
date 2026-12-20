"""Reproducer for THERMO-02: duplicate `max_bound is not None` guard in
thermo.flash.flash_utils.TPV_solve_HSGUA_1P (line 2812).

When `min_bound=None` and `max_bound` is provided without bracketing the
phase transition (leaving the lower side unbounded), unpatched code evaluates
`if max_bound is not None and max_bound is not None and not bracketed_low and not bracketed_high:`
and falsely raises `NotBoundedError("Between phases")`.

Fails (exit 1) on unpatched CalebBell/thermo HEAD 2bb466e9.
"""
import sys
from thermo.flash.flash_utils import NotBoundedError, TPV_solve_HSGUA_1P

class _DummyPhase:
    def __init__(self, T=300.0, P=1e5, V=1e-3):
        self.T = T
        self.P = P
        self._V = V

    def to(self, T=None, P=None, V=None, zs=None):
        if V is not None:
            p_val = 1.0 / V
            return _DummyPhase(T=T if T is not None else self.T, P=p_val, V=V)
        p_val = P if P is not None else self.P
        v_val = 1.0 / p_val
        return _DummyPhase(T=T if T is not None else self.T, P=p_val, V=v_val)

    def P_transitions(self):
        return [1.0]

    def V(self):
        return self._V

    def S(self):
        # Monotonically decreasing with V -> root at V=0.25 (< under_trans ~ 1.0)
        return -self._V

def main() -> int:
    phase = _DummyPhase(T=300.0, P=1.0, V=1.0)
    # spec_val = -0.25 -> root is at V = 0.25 (below under_trans = 1.0)
    # min_bound=None (unbounded below), max_bound=2.0 (> above_trans = 1.0, same sign as f_max_trans).
    # Also note transitions[0]=1.0 <= max_bound=2.0, so line 2825 does not trigger.
    try:
        sol_v, _, _, _ = TPV_solve_HSGUA_1P(
            zs=[1.0],
            phase=phase,
            guess=0.5,
            fixed_var_val=300.0,
            spec_val=-0.25,
            iter_var="V",
            fixed_var="T",
            spec="S",
            bounded=True,
            min_bound=None,
            max_bound=2.0,
        )
    except NotBoundedError as exc:
        print(f"FAIL raised spurious {type(exc).__name__}: {exc}")
        return 1
    if abs(sol_v - 0.25) > 1e-6:
        print(f"FAIL unexpected solution V={sol_v} (expected 0.25)")
        return 1
    print(f"PASS solved V={sol_v:.8f} (expected 0.25) with min_bound=None, max_bound=2.0")
    return 0

if __name__ == "__main__":
    sys.exit(main())
