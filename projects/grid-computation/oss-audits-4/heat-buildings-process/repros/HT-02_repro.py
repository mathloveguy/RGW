"""Standalone reproducer for HT-02:
Two order-of-magnitude/unit-system thermal conductivity typos in ht.insulation:
1. building_materials["Floor covering, tiles, cork"] = (400.0, 65.0, 1500.0)
   -> 1,000x too high; EN 12524 value is 0.065 W/(m*K).
2. ASHRAE_board_siding["Particleboard, high density"] = [1000.0, 1300.0, 1.18, None, None]
   -> 6.94x too high; 1.18 Btu*in/(h*ft^2*F) pasted into SI W/(m*K) (0.170 W/(m*K)).

Target: CalebBell/ht @ 85e0ee686ec91b35919925fd31d73d140a9de135
File: ht/insulation.py:63,206
Exits 1 on unpatched HEAD, 0 when patched.
"""
import math
import sys
from ht.insulation import k_material


def main() -> int:
    k_cork = k_material("Floor covering, tiles, cork")
    k_pb_hd = k_material("Particleboard, high density")
    print(f"Floor covering, tiles, cork: k={k_cork} W/(m*K) (EN 12524: 0.065, ratio={k_cork/0.065:.2f}x)")
    print(f"Particleboard, high density: k={k_pb_hd} W/(m*K) (ASHRAE SI: 0.170, ratio={k_pb_hd/0.170:.2f}x)")

    ok = math.isclose(k_cork, 0.065, rel_tol=1e-6) and math.isclose(k_pb_hd, 0.170, rel_tol=1e-3)
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
