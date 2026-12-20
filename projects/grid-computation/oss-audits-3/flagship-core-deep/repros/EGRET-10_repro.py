"""Reproducer for EGRET-10: calculate_va_degrees_from_vj_vr uses atan(vj/vr) instead of atan2(vj, vr)."""
import sys

from egret.model_library.transmission.tx_calc import calculate_va_degrees_from_vj_vr


def main() -> int:
    try:
        ang90 = calculate_va_degrees_from_vj_vr(1.0, 0.0)
    except Exception as exc:
        print(f"FAIL (vj=1.0, vr=0.0): {type(exc).__name__}: {exc}")
        return 1
    ang135 = calculate_va_degrees_from_vj_vr(1.0, -1.0)
    ang_m135 = calculate_va_degrees_from_vj_vr(-1.0, -1.0)
    print(f"90 deg: got={ang90}, 135 deg: got={ang135}, -135 deg: got={ang_m135}")
    if abs(ang90 - 90.0) > 1e-9 or abs(ang135 - 135.0) > 1e-9 or abs(ang_m135 + 135.0) > 1e-9:
        print("FAIL: wrong quadrant in calculate_va_degrees_from_vj_vr.")
        return 1
    print("PASS: calculate_va_degrees_from_vj_vr handles all quadrants and vr=0.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
