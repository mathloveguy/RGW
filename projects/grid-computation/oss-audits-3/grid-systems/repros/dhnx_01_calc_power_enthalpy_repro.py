"""Standalone reproducer for DHNX-01: calc_power uses cp(T) * T_K instead of specific enthalpy h(T, p).

Pinned repo: oemof/dhnx @ dev 7cd69cb7d0b2a10cfd636c75d35e2204f113dae1
Location: src/dhnx/optimization/precalc_hydraulic.py:907-911

`calc_power(T_vl, T_rl, mf, p)` computes `mf * (cp_vl * (T_vl + 273.15) - cp_rl * (T_rl + 273.15))`
instead of `mf * (h_vl - h_rl)`, creating +2.5% to +10.3% (and -3.9%) thermal power errors
for liquid water under typical district-heating temperatures and pressures.
"""
import sys
import CoolProp.CoolProp as CoolProp
from dhnx.optimization.precalc_hydraulic import calc_power


def main() -> int:
    cases = [
        (80.0, 50.0, 3.0, 101325.0),
        (90.0, 50.0, 3.0, 500000.0),
        (60.0, 50.0, 3.0, 101325.0),
        (40.0, 10.0, 3.0, 101325.0),
        (120.0, 70.0, 3.0, 500000.0),
    ]
    failed = False
    for t_vl, t_rl, mf, p in cases:
        got = calc_power(t_vl, t_rl, mf, p=p)
        h_vl = CoolProp.PropsSI("H", "T", t_vl + 273.15, "P", p, "IF97::Water")
        h_rl = CoolProp.PropsSI("H", "T", t_rl + 273.15, "P", p, "IF97::Water")
        ref = mf * (h_vl - h_rl)
        rel_err = (got - ref) / ref * 100.0
        print(f"T={t_vl:.0f}/{t_rl:.0f} C, p={p:.0f} Pa: got={got:.1f} W, ref={ref:.1f} W, err={rel_err:+.3f}%")
        if abs(rel_err) > 0.01:
            failed = True
    if failed:
        print("FAIL: calc_power deviates from IF97 enthalpy difference by > 0.01%.")
        return 1
    print("PASS: calc_power matches IF97 enthalpy difference.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
