"""Reproducer for THERMO-01: catastrophic float64 cancellation in stable_polynomial
calculate_integral_over_T (HEOS_FIT default HeatCapacityLiquid method).

Fails (exit 1) on unpatched CalebBell/thermo HEAD 2bb466e9.
"""
import sys
from scipy.integrate import quad
from thermo import Chemical
from thermo.heat_capacity import HeatCapacityLiquid

def main() -> int:
    cases = [
        ("argon", "7440-37-1", 89.0, 109.7),
        ("argon_90_105", "7440-37-1", 90.0, 105.0),
        ("CO", "630-08-0", 73.3, 93.9),
        ("benzene_300_380", "71-43-2", 300.0, 380.0),
        ("benzene_300_301", "71-43-2", 300.0, 301.0),
        ("methane", "74-82-8", 98.8, 131.1),
        ("nitrogen", "7727-37-9", 68.2, 88.4),
        ("ammonia", "7664-41-7", 212.4, 280.2),
        ("water", "7732-18-5", 300.0, 550.0),
    ]
    failed = False
    for name, cas, t1, t2 in cases:
        obj = HeatCapacityLiquid(CASRN=cas)
        obj.method = "HEOS_FIT"
        got = obj.calculate_integral_over_T(t1, t2, "HEOS_FIT")
        ref = quad(lambda t: obj.calculate(t, "HEOS_FIT") / t, t1, t2, epsabs=1e-12, epsrel=1e-12)[0]
        rel = abs(got - ref) / abs(ref)
        status = "FAIL" if rel > 1e-7 else "PASS"
        if rel > 1e-7:
            failed = True
        print(f"{status} {name:16s} [{t1:5.1f}, {t2:5.1f}] K: got={got:.10g} ref={ref:.10g} rel={rel:.3e}")

    c300 = Chemical("benzene", T=300.0, P=1e5)
    c301 = Chemical("benzene", T=301.0, P=1e5)
    print(f"INFO Chemical('benzene').Sm: T=300K -> {c300.Sm:.6f}, T=301K -> {c301.Sm:.6f}, dS={c301.Sm - c300.Sm:.6f}")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
