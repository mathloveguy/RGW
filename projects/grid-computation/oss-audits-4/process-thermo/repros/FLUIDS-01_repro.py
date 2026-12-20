"""Reproducer for FLUIDS-01: dimensional and operator errors in
fluids.open_flow.Q_weir_rectangular_full_SIA (lines 375-376).

Unpatched code uses `h1` instead of `h1**1.5` in the first term (dimensionally
m^2.5/s instead of m^3/s) and adds `+ 0.5*(h1/(h1+h2))**2 * ...` instead of
multiplying by the approach-velocity factor `(1 + 0.5*(h1/(h1+h2))**2)`.

Fails (exit 1) on unpatched CalebBell/fluids HEAD 7737f705.
"""
import math
import sys
from fluids.open_flow import (
    Q_weir_rectangular_full_Ackers,
    Q_weir_rectangular_full_Rehbock,
    Q_weir_rectangular_full_SIA,
)

def main() -> int:
    g = 9.80665
    cases = [
        (0.3, 0.4, 2.0),
        (0.2, 1.0, 2.0),
        (0.1, 0.5, 1.0),
    ]
    failed = False
    for h1, h2, b in cases:
        got = Q_weir_rectangular_full_SIA(h1=h1, h2=h2, b=b)
        exp = (
            (2.0 / 3.0)
            * math.sqrt(2.0)
            * (0.615 + 0.000615 / (h1 + 0.0016))
            * (1.0 + 0.5 * (h1 / (h1 + h2)) ** 2)
            * b
            * math.sqrt(g)
            * h1 ** 1.5
        )
        rehbock = Q_weir_rectangular_full_Rehbock(h1=h1, h2=h2, b=b)
        ackers = Q_weir_rectangular_full_Ackers(h1=h1, h2=h2, b=b)
        err_pct = 100.0 * (got - exp) / exp
        bad = abs(got - exp) / exp > 1e-9
        if bad:
            failed = True
        print(
            f"{'FAIL' if bad else 'PASS'} (h1={h1}, h2={h2}, b={b}): "
            f"got={got:.6f} exp={exp:.6f} ({err_pct:+.2f}%) "
            f"[Rehbock={rehbock:.6f}, Ackers={ackers:.6f}]"
        )
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
