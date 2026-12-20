"""Standalone reproducer for HT-01:
ht.conv_jacket.Stein_Schmidt uses signed GrJ instead of |GrJ| (contradicting its
own VDI Heat Atlas docstring formula `[Re_J^2 +/- (|Gr_J|*H/d_ch/50)]^0.5` and
Lehrer). For cooling jackets (rhow > rho, GrJ < 0), buoyancy-assisting ('top')
and opposing ('bottom') results are reversed, and low-flow opposing buoyancy
crashes with TypeError comparing complex < int.

Target: CalebBell/ht @ 85e0ee686ec91b35919925fd31d73d140a9de135
File: ht/conv_jacket.py:333-343
Exits 1 on unpatched HEAD, 0 when patched.
"""
import math
import sys
from ht.conv_jacket import Stein_Schmidt


def main() -> int:
    # Cooling jacket (rhow > rho): top inlet assists buoyancy, bottom opposes
    h_top = Stein_Schmidt(2.5, 0.6, 0.65, 0.6, 0.025, 971.8, 4178.1, 0.615, 355e-6, 798e-6, 995.7, inletlocation="top")
    h_bot = Stein_Schmidt(2.5, 0.6, 0.65, 0.6, 0.025, 971.8, 4178.1, 0.615, 355e-6, 798e-6, 995.7, inletlocation="bottom")
    h_auto = Stein_Schmidt(2.5, 0.6, 0.65, 0.6, 0.025, 971.8, 4178.1, 0.615, 355e-6, 798e-6, 995.7, inletlocation="auto")
    print(f"Cooling (m=2.5): h_top={h_top:.4f}, h_auto={h_auto:.4f}, h_bot={h_bot:.4f} (require h_top == h_auto > h_bot)")

    low_ok = False
    try:
        h_low = Stein_Schmidt(0.05, 0.6, 0.65, 1.5, 0.025, 971.8, 4178.1, 0.615, 355e-6, 798e-6, 995.7, inletlocation="top")
        print(f"Cooling low-flow assisting (m=0.05, H=1.5, top): h={h_low:.4f}")
        h_low_opp = Stein_Schmidt(0.05, 0.6, 0.65, 1.5, 0.025, 971.8, 4178.1, 0.615, 355e-6, 798e-6, 995.7, inletlocation="bottom")
        print(f"Cooling low-flow opposing  (m=0.05, H=1.5, bot): h={h_low_opp:.4f}")
        low_ok = isinstance(h_low, float) and isinstance(h_low_opp, float) and h_low > h_low_opp
    except TypeError as exc:
        print(f"CRASHED on low-flow cooling jacket: TypeError: {exc}")

    ok = (h_top > h_bot) and math.isclose(h_top, h_auto, rel_tol=1e-12) and low_ok
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
