"""Standalone reproducer for SDT-03: dataset_quality_score crashes (solver=None) and averages ratios instead of boolean flags.

Expected on unpatched NatLabRockies/solar-data-tools main @ e1cd896e6bd86f2fb12bd4c588af4f3a64103e92: exit 1.
Expected after applying patches/SDT-03.patch: exit 0.
"""

import sys
import numpy as np
from solardatatools import data_quality


def main() -> int:
    t = np.linspace(0, 1, 96)[:, None]
    base = np.maximum(0.0, np.sin(np.pi * (t - 0.25) / 0.5))
    mat = np.tile(base, (1, 365))
    mat[15:24, ::2] = 0.2
    mat[72:81, ::2] = 0.2

    failed = False
    try:
        score = data_quality.dataset_quality_score(mat, use_advanced=True)
        print(f"dataset_quality_score(use_advanced=True)={score} (expected 1.0)")
        if not np.isclose(score, 1.0):
            failed = True
    except Exception as exc:
        print(f"dataset_quality_score(use_advanced=True) RAISED {type(exc).__name__}: {exc}")
        failed = True

    # Also verify direct make_density_scores default solver + ratio-vs-flag distinction
    try:
        scores = data_quality.make_density_scores(mat, threshold=0.2)
        ratio_avg = float(np.sum(scores) / mat.shape[1])
        print(f"make_density_scores() default solver OK; mean ratio={ratio_avg:.6f}")
    except Exception as exc:
        print(f"make_density_scores() default solver RAISED {type(exc).__name__}: {exc}")
        failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
