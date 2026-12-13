"""One changed power factor separates three ways to check a customer allocation."""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import sys

import numpy as np

from eu_box import MIXED_CAP, S, build, derivatives, enclosure, global_bounds, label, outer, up
from eu_case import loads, network, require, source

FLOOR, CEILING = 950000000, 1100000000
J = 28  # zero-based LOAD29


def check(k, a, ports, ph, caps):
    (lo, hi), ((real_lo, real_hi), (imag_lo, imag_hi)) = global_bounds(k, a, ports)
    require(np.all((real_lo > 0) & (real_hi < 13*S//10) & (imag_lo > -3*S//10)
                   & (imag_hi < 3*S//10)), "review rectangle before squaring")
    mag2 = real_hi**2 + np.maximum(-imag_lo, imag_hi)**2
    require((isqrt(int(max(mag2)))+1)*21 <= CEILING*20, "upper limit unresolved")
    print("maximum over the box <=", up((isqrt(int(max(mag2)))+1)*21, 20)/S)
    risk = np.flatnonzero(real_lo*21 < FLOOR*20)
    require(len(risk) and np.all(risk%3 == 1), "expected only phase B at risk")
    sign = np.where(ph == 1, -hi, lo)[risk]
    require(list(np.flatnonzero(np.min(sign, axis=0) <= 0)) == [J], "review signs")
    print(len(risk), "phase B rows, only LOAD29 still unresolved")

    def evaluate(m, masks):
        lower = np.zeros(55, dtype=np.int64)
        upper = lower.copy()
        for active, fraction in masks:
            r = F(m)*fraction/MIXED_CAP
            require(0 <= r <= 1, "outside mixed domain")
            lower[active], upper[active] = outer(S*r)
        return enclosure(a, ports, (lower, upper))

    # Fix the other 54 coordinates in the directions proved above.
    # This face also encloses the minimizing face for every cap in [1.5048, 1.527].
    b = ph == 1
    extra = b.copy()
    extra[J] = True
    low = outer(F("1.5048")*S/MIXED_CAP)[0] * b
    high = S * extra
    (_, final), _ = derivatives(k, a, ports, (low, high), risk)
    require(np.max(final[:, J]) < 0, "LOAD29 need not be fully active")
    print("LOAD29 half derivative upper bound on restricted face", final[:, J].max()/S)
    for m in ("1.5048", "1.5050", "1.515"):
        l, h = evaluate(m, [(extra, 1)])
        require(min(l) >= FLOOR if m == "1.5048" else min(h) < FLOOR, "check adverse corner")
        print(m, "B plus LOAD29", label(h.argmin()), "min", min(l)/S, min(h)/S)

    # Allow all A customers the same fraction f. Even B and C may vary separately.
    # Start at the left endpoint of each eighth. Increases by all A customers
    # except LOAD29 can only help. Integrate the possible loss from LOAD29.
    worst = 2*S
    for j in range(8):
        l, _ = evaluate("1.515", [(b, 1), (ph == 0, F(j, 8))])
        for i in risk:
            penalty = up(441 * int(max(0, -lo[i, J])) * int(caps[J]), 200*8)
            worst = min(worst, isqrt(int(l[i])**2 - penalty))
    print("1.515 common A, lower bound on critical rows", worst/S)
    require(worst > FLOOR, "common-fraction coverage unresolved")

    # A different cap separates the on/off phase patterns from common partial use.
    corners = []
    for mask in range(8):
        l, _ = evaluate("1.5265", [((mask & (1 << ph)) != 0, 1)])
        corners.append(min(l))
    l, h = evaluate("1.5265", [(b, 1), (ph == 0, F(1, 5))])
    print("1.5265 grouped corners lower bound", min(corners)/S,
          "20% A, 100% B, 0% C", label(h.argmin()), min(l)/S, min(h)/S)
    require(min(corners) > FLOOR and min(h) < FLOOR, "partial-use reversal unresolved")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 eu_mixed.py European_LV_Test_Feeder_v2.zip")
    with source(Path(sys.argv[1])) as z:
        _, k, a, ports, ph, caps = next(build(network(z), loads(z), mixed=True))
    check(k, a, ports, ph, caps)
