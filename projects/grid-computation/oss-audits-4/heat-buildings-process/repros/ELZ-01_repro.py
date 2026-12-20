"""Standalone reproducer for ELZ-01:
AlkalineCell.calculate_bubble_rate_coverage() assigns
`T_amb = T_k = convert_temperature([25], "C", "K")[0]`, overwriting the
operating temperature T_k with 25 C (298.15 K). Bubble coverage theta,
bulk void fraction epsilon, and water vapor pressure Pv_H2O are frozen at 25 C
regardless of cell operating temperature (e.g., 80 C).

Target: NatLabRockies/electrolyzer @ e91e9198215ac3ee75cd9997159491d55073a17d
File: electrolyzer/simulation/cell_models/alkaline.py:140
Exits 1 on unpatched HEAD, 0 when patched.
"""
import math
import sys
from electrolyzer.simulation.cell_models.alkaline import AlkalineCell


def main() -> int:
    alk = AlkalineCell(
        model="test",
        electrode={"A_electrode": 300.0, "e_e": 0.2, "d_em": 0.05, "d_ac": 0.1},
        electrolyte={"w_koh": 30.0},
        membrane={"e_m": 0.05},
        pressure_operating=1.0,
        turndown_ratio=0.2,
        max_current_density=0.5,
        f_1=250.0,
        f_2=0.96,
    )
    th_25, ep_25 = alk.calculate_bubble_rate_coverage(25.0, 60.0)
    th_80, ep_80 = alk.calculate_bubble_rate_coverage(80.0, 60.0)

    print(f"T=25 C: theta={th_25:.6f}, epsilon={ep_25:.6f}")
    print(f"T=80 C: theta={th_80:.6f}, epsilon={ep_80:.6f}")
    print(f"delta theta = {th_80 - th_25:+.6f} (must be non-zero; vapor pressure rises ~15x from 25 C to 80 C at 1 bar)")

    # At T=80 C and P=1 bar, Pv_H2O rises ~15x vs 25 C (0.474 vs 0.0317 bar), so theta != th_25
    ok = not math.isclose(th_80, th_25, rel_tol=1e-4) and not math.isclose(ep_80, ep_25, rel_tol=1e-4)
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
