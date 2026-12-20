"""Reproducer for FLUIDS-02: cooling_degree_days and heating_degree_days are
swapped in fluids.design_climate.

- cooling_degree_days must be max(T - T_base, 0), not max(T_base - T, 0).
- heating_degree_days must be max(T_base - T, 0), not max(T - T_base, 0).

Fails (exit 1) on unpatched CalebBell/fluids HEAD 7737f705.
"""
import sys
from fluids.design_climate import cooling_degree_days, heating_degree_days

def main() -> int:
    # Cold winter day (263.15 K = -10 C) vs hot summer day (308.15 K = +35 C), T_base = 291.15 K (18 C)
    T_cold, T_hot, T_base = 263.15, 308.15, 291.15
    cdd_cold = cooling_degree_days(T_cold, T_base=T_base)
    cdd_hot = cooling_degree_days(T_hot, T_base=T_base)
    hdd_cold = heating_degree_days(T_cold, T_base=T_base)
    hdd_hot = heating_degree_days(T_hot, T_base=T_base)

    # Expected: CDD(cold)=0, CDD(hot)=17; HDD(cold)=28, HDD(hot)=0
    checks = [
        ("CDD(-10C, base=18C)", cdd_cold, 0.0),
        ("CDD(+35C, base=18C)", cdd_hot, 17.0),
        ("HDD(-10C, base=18C)", hdd_cold, 28.0),
        ("HDD(+35C, base=18C)", hdd_hot, 0.0),
    ]
    failed = False
    for label, got, exp in checks:
        bad = abs(got - exp) > 1e-9
        if bad:
            failed = True
        print(f"{'FAIL' if bad else 'PASS'} {label}: got={got:.4f} expected={exp:.4f}")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
