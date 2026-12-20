"""Standalone reproducer for HPLIB-01:
hplib.get_parameters() checks the COP <= 1.0 guard using hardcoded t_amb_fix = -7
even for air/water heat pumps (group_id in (1, 4)) where t_amb == t_in. Because
collinear least-squares fitting produces p1_COP ~ +66.8 / p4_COP ~ -66.7 (and
-40.9 / +41.0 for Generic_bottom group 4), valid setpoints falsely raise
ValueError('COP too low!') while impossible ones (t_out=500 C) pass silently.

Target: FZJ-IEK3-VSA/hplib @ 125c2ef6c3fc38043368daac1352557fd2a90106
File: hplib/hplib.py:64
Exits 1 on unpatched HEAD, 0 when patched.
"""
import sys
import hplib.hplib as hpl


def main() -> int:
    # 1. Valid air/water setpoint (-8, 35) has COP ~ 2.90, must NOT raise
    valid_1_ok = False
    try:
        pr = hpl.get_parameters("Generic_average", group_id=1, t_in=-8, t_out=35, p_th=10000)
        sim = hpl.simulate(-8, 30, pr, -8)
        print(f"Generic_average g=1 (-8, 35): OK, COP={float(sim.COP.iloc[0]):.3f}")
        valid_1_ok = True
    except ValueError as exc:
        print(f"Generic_average g=1 (-8, 35): FALSELY RAISED ValueError: {exc}")

    # 2. Valid Generic_bottom g=4 (2, 35) has COP ~ 3.55, must NOT raise
    valid_4_ok = False
    try:
        pr4 = hpl.get_parameters("Generic_bottom", group_id=4, t_in=2, t_out=35, p_th=10000)
        sim4 = hpl.simulate(2, 30, pr4, 2)
        print(f"Generic_bottom g=4 (2, 35): OK, COP={float(sim4.COP.iloc[0]):.3f}")
        valid_4_ok = True
    except ValueError as exc:
        print(f"Generic_bottom g=4 (2, 35): FALSELY RAISED ValueError: {exc}")

    # 3. Impossible setpoint (2, 500) must raise ValueError('COP too low!')
    invalid_caught = False
    try:
        hpl.get_parameters("Generic_average", group_id=1, t_in=2, t_out=500, p_th=10000)
        print("Generic_average g=1 (2, 500): SILENTLY ACCEPTED (should raise ValueError!)")
    except ValueError as exc:
        print(f"Generic_average g=1 (2, 500): properly raised ValueError: {exc}")
        invalid_caught = True

    ok = valid_1_ok and valid_4_ok and invalid_caught
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
