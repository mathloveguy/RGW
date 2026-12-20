"""Standalone reproducer for BVF-02: getFrontSurfaceIrradiances compares 0..100-scaled coords against rtr."""

import math
import sys

from bifacialvf import vf


def main() -> int:
    base = dict(
        rowType="single",
        maxShadow=0.5,
        PVfrontSurface="glass",
        beta=30.0,
        sazm=180.0,
        dni=800.0,
        dhi=100.0,
        C=0.5,
        D=2.0,
        albedo=0.25,
        zen=math.radians(40.0),
        azm=math.radians(180.0),
        cellRows=4,
        pvFrontSH=0.0,
    )
    ghi_h, *_ = vf.perezComp(800.0, 100.0, 0.25, math.radians(40.0), 0.0, math.radians(40.0))
    _, single_shaded, _ = vf.getFrontSurfaceIrradiances(**base, frontGroundGHI=[0.0] * 100)
    _, single_unshaded, _ = vf.getFrontSurfaceIrradiances(**base, frontGroundGHI=[ghi_h] * 100)
    _, interior_shaded, _ = vf.getFrontSurfaceIrradiances(
        **dict(base, rowType="interior"), frontGroundGHI=[0.0] * 100
    )

    delta_vs_unshaded = float(single_unshaded[0] - single_shaded[0])
    delta_vs_interior = float(single_shaded[0] - interior_shaded[0])
    print(f"single (ground=0)={single_shaded}")
    print(f"single (ground=GHI)={single_unshaded}")
    print(f"interior (ground=0)={interior_shaded}")
    print(f"single shade response (bottom cell)={delta_vs_unshaded:.4f} W/m2")
    print(f"single - interior (bottom cell)={delta_vs_interior:+.4f} W/m2")
    if delta_vs_unshaded < 1.0:
        print("FAIL: single row ignored shaded frontGroundGHI (line 658 compares 0..100-scaled coords to rtr instead of 99.0)")
        return 1
    print("PASS: single row reflects shaded frontGroundGHI within normalized pitch (|projectedX| <= 99.0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
