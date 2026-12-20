"""Standalone reproducer for FINE-04: checkAndCorrectDiscretizedPartloads overwrites index [0] instead of [-1].

Pinned repo: FZJ-IEK3-VSA/FINE @ develop a383de9c9229f20b4643fcec9320c8f6a18e9a09
Location: fine/subclasses/conversionPartLoad.py:221-224

When the last element of `xSegments` exceeds 1.0, the linear interpolation fix
writes the corrected endpoint `(1.0, y(1.0))` to index `[0]` instead of `[-1]`,
corrupting the start point and leaving the endpoint `> 1.0`.
"""
import sys
import numpy as np
from fine.subclasses.conversionPartLoad import checkAndCorrectDiscretizedPartloads


def main() -> int:
    data = {
        "gas": {
            "xSegments": np.array([0.0, 0.5, 1.05]),
            "ySegments": np.array([0.5, 0.55, 0.61]),
        }
    }
    orig_x0 = float(data["gas"]["xSegments"][0])
    orig_y0 = float(data["gas"]["ySegments"][0])
    out = checkAndCorrectDiscretizedPartloads(data)
    x = out["gas"]["xSegments"]
    y = out["gas"]["ySegments"]
    print(f"xSegments: {x} (expected [0.0, 0.5, 1.0])")
    print(f"ySegments: {y} (expected [0.5, 0.55, 0.60454545])")
    if not np.isclose(x[0], orig_x0) or not np.isclose(x[-1], 1.0) or not np.isclose(y[0], orig_y0):
        print("FAIL: endpoint correction overwrote index [0] instead of [-1], leaving x[-1] > 1.0.")
        return 1
    print("PASS: endpoint correction updated index [-1] and preserved index [0].")
    return 0


if __name__ == "__main__":
    sys.exit(main())
