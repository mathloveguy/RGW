"""When is a fallback required for a verdict versus displayed voltage precision?"""

from collections import Counter
from fractions import Fraction as F
from itertools import product

from benchmark import proposal, ref  # also locates the sibling grid-envelopes folder
from signed import bounds


def classify(lo, hi):
    return "pass" if hi <= 1 else "fail" if lo > 1 else "retry"


def compare(source, rho, load, expected, count):
    r = F(2, 5)
    ref.check_inputs(-load, load, source, r, rho, 1)
    representatives = [(-load,)*(3-j)+(load,)*j for j in range(4)]
    for powers in representatives:
        t = tuple(p*r/source**2 for p in powers)
        precise = ref.enclosure(t, source, rho)
        for steps in (6, 10):
            trial = proposal(t, rho, steps)
            lo, hi = ref.bound_candidate(trial, t, source, rho)
            if max(lo, precise[0]) > min(hi, precise[1]):
                raise ArithmeticError("Disjoint enclosures")
            kind = classify(lo, hi)
            if kind != "retry" and kind != classify(*precise):
                raise ArithmeticError("Different corner verdict")
            wide = -((-hi * 10**10) // 1) - (lo * 10**10) // 1 > 1
            count[steps, "all"] += 1
            count[steps, "verdict"] += kind == "retry"
            count[steps, "precision only"] += wide and kind != "retry"
        if powers == (-load, -load, load) and classify(*precise) != expected:
            raise ArithmeticError("Check against signed-cap quartic failed")


def main():
    groups = {"10%": Counter(), "1 nW": Counter()}
    for source, rho in product(range(220, 241, 5), (F(0), F(1, 3), F(2, 3), F(1))):
        a, b = bounds(source, F(2, 5), rho)
        # Round away from the boundary at 10^-12 W before offsetting.
        a = F(a*10**12 // 1, 10**12)
        b = F(-((-b*10**12) // 1), 10**12)
        for margin, low, high in (("10%", a*9/10, b*11/10),
                                  ("1 nW", a-F(1, 10**9), b+F(1, 10**9))):
            compare(source, rho, low, "pass", groups[margin])
            compare(source, rho, high, "fail", groups[margin])
    print("margin,steps,corners,undecided,extra_for_precision")
    for margin, count in groups.items():
        for n in (6, 10):
            print(margin, n, count[n, "all"], count[n, "verdict"],
                  count[n, "precision only"], sep=",")


if __name__ == "__main__":
    main()
