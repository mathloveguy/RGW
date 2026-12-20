"""Standalone reproducer for SDT-01: ClearSkyDetection.find_optimal_path skips Viterbi backtracking.

Expected on unpatched NatLabRockies/solar-data-tools main @ e1cd896e6bd86f2fb12bd4c588af4f3a64103e92: exit 1.
Expected after applying patches/SDT-01.patch: exit 0.
"""

import sys
import numpy as np
from solardatatools.algorithms.clear_sky_detection import ClearSkyDetection


def path_cost(path, L, stickiness_high, stickiness_low):
    cost = sum(float(L[path[t], t]) for t in range(L.shape[1]))
    for t in range(L.shape[1] - 1):
        if path[t] == 1 and path[t + 1] == 0:
            cost += stickiness_high
        elif path[t] == 0 and path[t + 1] == 1:
            cost += stickiness_low
    return cost


def main() -> int:
    csd = ClearSkyDetection.__new__(ClearSkyDetection)
    csd.T = 3
    csd.stickiness_high = 5.0
    csd.stickiness_low = 5.0
    L = np.array([[0.0, 2.0, 10.0], [1.0, 2.1, 0.0]])
    actual = csd.find_optimal_path(L)
    best_cost, best_path = min(
        (path_cost(p, L, csd.stickiness_high, csd.stickiness_low), p)
        for p in [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    )
    actual_cost = path_cost(actual, L, csd.stickiness_high, csd.stickiness_low)
    print(f"actual path : {list(map(int, actual))}, cost={actual_cost:.2f}")
    print(f"optimal path: {list(best_path)}, cost={best_cost:.2f}")
    if not np.isclose(actual_cost, best_cost):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
