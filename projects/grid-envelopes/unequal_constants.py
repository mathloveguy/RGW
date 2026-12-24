#!/usr/bin/env python3
"""Exact recheck of every numeric inequality in UNEQUAL.md (R5), and the
largest resistance spread for which the same written argument still closes.

Standard library only; all arithmetic is in exact rationals.

    python3 projects/grid-envelopes/unequal_constants.py
    python3 projects/grid-envelopes/unequal_constants.py --sample

The script re-derives each bound of the note as a function of
    eps : half-width of the relative phase-resistance range, d_i in [1-eps, 1+eps]
    q   : bound on the normalised power |t_i| = r0 |P_i| / s^2
    rad : radius of the polydisc around u (0.07 in the note), m = 1 - rad
with the neutral resistance equal to the resistance unit (A = D + 1 1^T),
then checks at eps = 0.05, q = 0.0141, rad = 0.07 that
  (1) every rounded constant printed in the note is a valid bound, and
  (2) every final inequality of the note holds with those rounded constants.
It then bisects for the largest eps at which the unrounded chain closes.

This checks the arithmetic of the written proof. It does not check the proof's
logic, which is argued in the note, and it is not an independent human review.
"""
from fractions import Fraction as F

Q = F(141, 10000)        # q = 0.0141
RAD = F(7, 100)          # polydisc radius 0.07
S_OVER_FLOOR = F(230, 200)


def chain(eps, q=Q, rad=RAD):
    """Return every intermediate bound of UNEQUAL.md for the given parameters."""
    m = 1 - rad
    c = 4 + eps            # largest row or column sum of A = D + 1 1^T
    amax = 2 + eps         # largest entry of A
    dmax, dmin = 1 + eps, 1 - eps
    b = {}

    # Branch: self-map, contraction, every floor-respecting root is inside.
    b["image_radius"] = c * q / m
    b["alpha"] = c * q / m**2
    b["floor_radius"] = c * q * S_OVER_FLOOR
    alpha = b["alpha"]
    if not (b["image_radius"] < rad and alpha < 1 and b["floor_radius"] < rad):
        return None

    # Power vertices (derivative in one t_j).
    b["P_h1"] = 1 / (m * (1 - alpha))                      # ||h'||_1
    b["P_z1"] = amax * b["P_h1"]                           # ||z'||_inf
    b["P_w1"] = dmin / (1 + rad) - dmax * alpha * b["P_h1"]  # |w'| from below
    b["P_h2"] = (2 * b["P_z1"] / m**2 + 6 * q * b["P_z1"] ** 2 / m**3) / (1 - alpha)
    b["P_w2"] = dmax * b["P_h2"]                           # |w''|
    b["P_w0"] = 3 * dmax * q / m                           # |w|
    b["P_margin"] = b["P_w1"] ** 2 - b["P_w0"] * b["P_w2"]

    # Resistance vertices (derivative in one d_i, or a transfer e_i - e_j);
    # bounds are per unit of p, p^2, p^3 and evaluated at p = q.
    b["R_z1"] = 1 / (m * (1 - alpha))                      # ||z'||_inf / p
    b["R_h1"] = b["R_z1"] / m**2                           # ||h'||_inf / p^2
    b["R_h2"] = (2 * b["R_z1"] ** 2 / m**3 + 2 * b["R_h1"] / m**2) / (1 - alpha)
    b["R_dH1"] = 2 * rad / m + 3 * dmax * b["R_h1"] * q    # |H' - H0'|
    b["R_H2"] = 4 * b["R_h1"] + 3 * dmax * b["R_h2"] * q   # |H''| / p
    b["R_Hmax"] = 3 * dmax / m                             # |H|
    b["R_H1"] = 1 - b["R_dH1"]                             # |H'| from below
    b["R_margin"] = b["R_H1"] ** 2 - b["R_Hmax"] * b["R_H2"] * q

    # Which phase carries the largest resistance (singleton ordering).
    b["S_e0"] = 3 * dmax * rad / m                         # |H - H0|
    b["S_Hmix"] = 2 + 3 * eps + b["S_e0"]                  # |H| at mixed signs
    b["S_err"] = b["S_e0"] + b["S_Hmix"] * b["R_dH1"]
    b["S_lead"] = 1 - 2 * eps                              # smallest leading value
    b["S_uniform"] = 3 * eps + b["S_e0"]                   # |H| at uniform signs
    b["S_mixlow"] = 2 - 3 * eps - b["S_e0"]                # |H| at mixed signs, from below
    b["S_margin"] = b["S_lead"] - b["S_err"]
    b["U_margin"] = b["S_mixlow"] - b["S_uniform"]         # mixed signs beat uniform signs

    # Why the single opposite sign is export.
    b["E_gsum"] = 2 * q * c * rad / m                      # ||g+ + g-||
    b["E_Jdev"] = b["E_gsum"] + rad**2                     # ||J - 1||
    b["E_Mdev"] = (b["E_gsum"] / 2 + rad**2) / m**2        # ||M - b||
    b["E_Ab"] = dmax + 2                                   # ||A b||
    b["E_Kdev"] = (c * b["E_Mdev"] + b["E_Ab"] * b["E_Jdev"]) / m**2
    b["E_E0dev"] = 3 * eps + 3 * dmax * b["E_Mdev"]        # |E0 - 2|
    b["E_E1dev"] = 3 * (2 * eps + eps**2) + 6 * eps + 3 * dmax * b["E_Kdev"]
    b["E_margin"] = 4 - 2 * b["E_E0dev"] - (2 + b["E_E0dev"]) * b["E_E1dev"]
    return b


# Rounded constants exactly as printed in UNEQUAL.md, with the direction in
# which each is used ("<" upper bound, ">" lower bound).
NOTE = {
    "image_radius": ("<", "0.07"), "alpha": ("<", "0.067"), "floor_radius": ("<", "0.07"),
    "P_h1": ("<", "1.16"), "P_z1": ("<", "2.38"), "P_w1": (">", "0.80"),
    "P_w2": ("<", "6.9"), "P_w0": ("<", "0.048"),
    "R_z1": ("<", "1.16"), "R_h1": ("<", "1.35"), "R_h2": ("<", "7"),
    "R_dH1": ("<", "0.211"), "R_H2": ("<", "5.72"), "R_Hmax": ("<", "3.39"),
    "R_H1": (">", "0.78"),
    "S_e0": ("<", "0.238"), "S_Hmix": ("<", "2.388"), "S_err": ("<", "0.743"),
    "S_uniform": ("<", "0.388"), "S_mixlow": (">", "1.612"),
    "E_gsum": ("<", "0.009"), "E_Jdev": ("<", "0.014"), "E_Mdev": ("<", "0.011"),
    "E_Kdev": ("<", "0.102"), "E_E0dev": ("<", "0.185"), "E_E1dev": ("<", "0.93"),
}


def note_final_inequalities():
    """The four closing inequalities, evaluated with the note's rounded constants."""
    q = Q
    return {
        "power vertices: 0.80^2 - 0.048(6.9) > 0":
            F("0.80") ** 2 - F("0.048") * F("6.9"),
        "resistance vertices: 0.78^2 - 3.39(5.72)q > 0":
            F("0.78") ** 2 - F("3.39") * F("5.72") * q,
        "singleton ordering: 0.90 - 0.743 > 0":
            F("0.90") - F("0.743"),
        "export singleton: 4 - 2(0.185) - 2.185(0.93) > 0":
            4 - 2 * F("0.185") - F("2.185") * F("0.93"),
    }


def closes(eps, q=Q, rad=RAD, steps=("P", "R", "U", "S", "E")):
    b = chain(eps, q, rad)
    return b is not None and all(b[f"{k}_margin"] > 0 for k in steps)


def largest(test, lo, hi, bits=40):
    """Largest value in [lo, hi] passing a monotone test, to 2^-bits of hi - lo."""
    assert test(lo)
    if test(hi):
        return hi
    for _ in range(bits):
        mid = (lo + hi) / 2
        if test(mid):
            lo = mid
        else:
            hi = mid
    return lo



# ---------------------------------------------------------------------------
# Vertex-specific comparison of the two mixed sign patterns.
#
# The note's last proof bounds E0 and E1 around the equal-resistance values
# (2 and 2).  At a resistance vertex the leading values are known exactly, so
# the same remainders give a sharper test.  With the single opposite sign on a
# phase of relative resistance x and the other two at y and z,
#   E0 = x - y w - z w^2,   E1 = -(x^2 + y^2 w + z^2 w^2) - 2 (x - y - z),
# where w = exp(2 pi i / 3), and
#   Re(conj(E0) E1) = [x + (y+z)/2] [-x^2 + (y^2+z^2)/2 - 2x + 2(y+z)]
#                     + (3/4) (z - y) (z^2 - y^2).
# One export and two imports beats its mirror image at that vertex whenever
#   Re(conj(E0) E1) - |E0| r1 - |E1| r0 - r0 r1 > 0,
# with r0 = 3 (1 + eps) ||M - b|| and r1 = 3 (1 + eps) ||K - K0||.
# Polynomials in eps are bounded on [lo, hi] term by term, so the test covers
# every spread in the interval, not only its endpoints.

class Poly:
    """Polynomial in eps with rational coefficients."""

    def __init__(self, coeffs):
        self.c = [F(x) for x in coeffs]
        while len(self.c) > 1 and self.c[-1] == 0:
            self.c.pop()

    def __add__(self, other):
        other = other if isinstance(other, Poly) else Poly([other])
        n = max(len(self.c), len(other.c))
        return Poly([(self.c[i] if i < len(self.c) else 0)
                     + (other.c[i] if i < len(other.c) else 0) for i in range(n)])

    __radd__ = __add__

    def __neg__(self):
        return Poly([-x for x in self.c])

    def __sub__(self, other):
        return self + (-(other if isinstance(other, Poly) else Poly([other])))

    def __rsub__(self, other):
        return Poly([other]) + (-self)

    def __mul__(self, other):
        other = other if isinstance(other, Poly) else Poly([other])
        out = [F(0)] * (len(self.c) + len(other.c) - 1)
        for i, a in enumerate(self.c):
            for j, b_ in enumerate(other.c):
                out[i + j] += a * b_
        return Poly(out)

    __rmul__ = __mul__

    def lower(self, lo, hi):
        return sum(c * (lo if c > 0 else hi) ** k for k, c in enumerate(self.c))

    def upper(self, lo, hi):
        return sum(c * (hi if c > 0 else lo) ** k for k, c in enumerate(self.c))

    def absmax(self, lo, hi):
        return max(abs(self.lower(lo, hi)), abs(self.upper(lo, hi)))


def sqrt_up(x):
    """Rational upper bound for sqrt(x), x >= 0."""
    from math import isqrt
    scale = 10**12
    return F(isqrt(int(x * scale * scale) + 1) + 1, scale)


EPS = Poly([0, 1])
VERTEX_LEVELS = {"+": 1 + EPS, "0": Poly([1]), "-": 1 - EPS}
MEAN_VERTICES = [("+", "0", "-"), ("0", "+", "-"), ("-", "+", "0")]   # (x, y, z) up to y <-> z
BOX_VERTICES = [(a, b_, c_) for a in "+-" for b_, c_ in (("+", "+"), ("+", "-"), ("-", "-"))]


def vertex_margin(labels, lo, hi, q=Q, rad=RAD):
    """Lower bound of the comparison margin over eps in [lo, hi] at one vertex."""
    x, y, z = (VERTEX_LEVELS[k] for k in labels)
    re0 = x + F(1, 2) * (y + z)
    im0 = z - y                                # times sqrt(3)/2
    re1 = -(x * x) + F(1, 2) * (y * y + z * z) - 2 * x + 2 * (y + z)
    im1 = z * z - y * y                        # times sqrt(3)/2
    lead = re0 * re1 + F(3, 4) * (im0 * im1)
    abs0 = sqrt_up(re0.absmax(lo, hi) ** 2 + F(3, 4) * im0.absmax(lo, hi) ** 2)
    abs1 = sqrt_up(re1.absmax(lo, hi) ** 2 + F(3, 4) * im1.absmax(lo, hi) ** 2)
    b = chain(hi, q, rad)                      # remainders grow with eps
    if b is None:
        return None
    r0 = 3 * (1 + hi) * b["E_Mdev"]
    r1 = 3 * (1 + hi) * b["E_Kdev"]
    return lead.lower(lo, hi) - abs0 * r1 - abs1 * r0 - r0 * r1


def vertex_range(vertices, step=F(1, 1000), limit=F(30, 100)):
    """Largest multiple of step up to which every vertex passes on every slice."""
    lo = F(0)
    while lo < limit:
        hi = lo + step
        margins = [vertex_margin(v, lo, hi) for v in vertices]
        if any(m is None or m <= 0 for m in margins):
            break
        lo = hi
    return lo


def vertex_report():
    # The closed form quoted in UNEQUAL.md for (1 + eps, 1 - eps, 1).
    x, y, z = (VERTEX_LEVELS[k] for k in ("+", "-", "0"))
    lead = (x + F(1, 2) * (y + z)) * (-(x * x) + F(1, 2) * (y * y + z * z) - 2 * x + 2 * (y + z)) \
        + F(3, 4) * ((z - y) * (z * z - y * y))
    assert lead.c == [4, -13, -3, -1], lead.c
    x = VERTEX_LEVELS["+"]
    lead_all = (x + x) * (-(x * x) + x * x - 2 * x + 4 * x)
    assert lead_all.c == [4, 8, 4]             # 4 (1 + eps)^2

    print("\nOne export and two imports against its mirror image, vertex by vertex")
    e_mean = vertex_range(MEAN_VERTICES)
    e_top = vertex_range([("+", "0", "-")])
    e_allmax = vertex_range([("+", "+", "+")])
    e_box = vertex_range(BOX_VERTICES)
    print(f"  fixed mean, all six permutations          eps <= {float(e_mean):.3f}")
    print(f"  fixed mean, single sign on the largest    eps <= {float(e_top):.3f}")
    print(f"  independent, all three at the maximum     eps <= {float(e_allmax):.3f} (search limit)")
    print(f"  independent, all eight vertices           eps <= {float(e_box):.3f}")
    return e_mean, e_top, e_allmax, e_box


def sample():
    """Floating-point illustration: which vertex is worst at wider spreads?

    Not a proof. Solves the fixed point by iteration at every power corner and
    resistance vertex and reports whether the maximum has the pattern the note
    proves at 5%: one export on the largest resistance, two imports.
    """
    import cmath
    import itertools
    om = cmath.exp(2j * cmath.pi / 3)
    u = (1, om**2, om)

    def imbalance(t, d):
        z = list(u)
        for _ in range(200):
            h = [t[i] / z[i].conjugate() for i in range(3)]
            tot = sum(h)
            z = [u[i] + d[i] * h[i] + tot for i in range(3)]
        h = [t[i] / z[i].conjugate() for i in range(3)]
        return abs(sum(u[i] * d[i] * h[i] for i in range(3)))

    print("\nFloating-point sample of the worst vertex (not a proof)")
    print("  eps    p/q   independent: worst signs, resistances      fixed mean: worst signs, resistances")
    for eps in (0.05, 0.09, 0.15, 0.20, 0.30):
        for frac in (0.2, 1.0):
            p = frac * float(Q)
            rows = []
            for name, dset in (
                ("ind", list(itertools.product((1 - eps, 1 + eps), repeat=3))),
                ("mean", list(itertools.permutations((1 - eps, 1.0, 1 + eps)))),
            ):
                best = max(
                    ((imbalance([s_ * p for s_ in sg], d), sg, d)
                     for sg in itertools.product((-1, 1), repeat=3) for d in dset),
                    key=lambda r: r[0],
                )
                _, sg, d = best
                single = [i for i in range(3) if sg.count(sg[i]) == 1]
                pattern = (len(single) == 1 and sg[single[0]] == 1
                           and d[single[0]] == max(d))
                if name == "ind":
                    pattern = pattern and all(x == 1 + eps for x in d)
                rows.append((sg, tuple(round(x, 2) for x in d), pattern))
            print(f"  {eps:.2f}  {frac:.1f}   {rows[0][0]} {rows[0][1]} {'as proved' if rows[0][2] else 'DIFFERENT'}"
                  f"   {rows[1][0]} {rows[1][1]} {'as proved' if rows[1][2] else 'DIFFERENT'}")

    # Where the fixed-mean pattern reverses. To first order in the power, with
    # resistances (1 + eps, 1 - eps, 1) and the single opposite sign on the
    # first, E0 = 2 + eps/2 + i sqrt(3) eps/2 and
    # E1 = 2 - 7 eps - eps^2/2 + i sqrt(3) (2 eps - eps^2)/2, so
    # Re(conj(E0) E1) = 4 - 13 eps - 3 eps^2 - eps^3.
    cubic = lambda e: 4 - 13 * e - 3 * e**2 - e**3
    assert cubic(F(2868, 10000)) > 0 > cubic(F(2869, 10000))

    def export_worst(eps, p):
        best = max(
            ((imbalance([s_ * p for s_ in sg], d), sg)
             for sg in itertools.product((-1, 1), repeat=3)
             for d in itertools.permutations((1 - eps, 1.0, 1 + eps))),
            key=lambda r: r[0],
        )
        return sum(best[1]) == -1

    volts = {}
    for d in itertools.permutations((0.7, 1.0, 1.3)):
        for sg in itertools.product((-1, 1), repeat=3):
            if abs(sum(sg)) == 1:
                key = "one export" if sum(sg) == -1 else "one import"
                volts[key] = max(volts.get(key, 0.0),
                                 imbalance([s_ * float(Q) for s_ in sg], d) * 230 / 3)
    print(f"\nFixed mean at eps = 0.30, p = q: one import {volts['one import']:.4f} V, "
          f"one export {volts['one export']:.4f} V")
    assert round(volts["one import"], 4) == 2.3488 and round(volts["one export"], 4) == 2.3451

    print("\nFixed mean: largest spread at which one export and two imports is still worst")
    for frac in (1.0, 0.2, 0.01):
        lo, hi = 0.2, 0.3
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if export_worst(mid, frac * float(Q)) else (lo, mid)
        print(f"  p = {frac:4.2f} q   eps = {lo:.4f}")
        assert 0.282 < lo < 0.288
    print("  small-power limit: root of eps^3 + 3 eps^2 + 13 eps = 4, eps = 0.2869")


def main():
    eps0 = F(5, 100)
    b = chain(eps0)
    assert b is not None
    print("Recheck at eps = 0.05, q = 0.0141, radius 0.07")
    print(f"{'bound':14s} {'exact (rounded)':>16s}   note")
    for key, (direction, text) in NOTE.items():
        printed = F(text)
        ok = b[key] < printed if direction == "<" else b[key] > printed
        assert ok, (key, float(b[key]), text)
        print(f"{key:14s} {float(b[key]):16.6f}   {direction} {text}")
    for label, value in note_final_inequalities().items():
        assert value > 0, label
        print(f"{label:52s} margin {float(value):.4f}")
    for k, name in (("P", "power vertices"), ("R", "resistance vertices"),
                    ("S", "singleton ordering"), ("E", "export singleton")):
        assert b[f"{k}_margin"] > 0
        print(f"unrounded margin, {name:20s} {float(b[f'{k}_margin']):.4f}")
    # Vertices of the fixed-mean set: one interior coordinate with sum 3 forces
    # a permutation of (1 - eps, 1, 1 + eps); two equal bounds are infeasible.
    for pair in ((1 - eps0, 1 - eps0), (1 + eps0, 1 + eps0), (1 - eps0, 1 + eps0)):
        third = 3 - sum(pair)
        feasible = 1 - eps0 <= third <= 1 + eps0
        assert feasible == (pair[0] != pair[1])

    print("\nLargest spread eps at which each step of the same argument closes")
    print("(q = 0.0141, radius 0.07; every bound is monotone in eps)")
    hi = F(3, 10)   # search limit; the branch conditions hold up to eps = 0.317
    results = {}
    for k, name in (("P", "power vertices"), ("R", "resistance vertices"),
                    ("U", "mixed beats uniform"),
                    ("S", "singleton ordering"), ("E", "export singleton")):
        e = largest(lambda x, k=k: closes(x, steps=(k,)), F(0), hi)
        results[k] = e
        print(f"  {name:20s} eps <= {float(e):.5f}")
    e_all = largest(closes, F(0), hi)
    print(f"  whole chain          eps <= {float(e_all):.5f}")
    assert closes(F(92, 1000)) and not closes(F(93, 1000))
    assert results["E"] == e_all, "the export-singleton step binds first"

    print("\nSame chain with the tightest admissible radius, rad = 1.15 (4 + eps) q")
    def tight(x):
        rad = S_OVER_FLOOR * (4 + x) * Q * F(1000001, 1000000)
        return rad < F(13, 100) and closes(x, rad=rad)
    e_tight = largest(tight, F(0), hi)
    print(f"  whole chain          eps <= {float(e_tight):.5f}")
    assert tight(F(94, 1000)) and not tight(F(95, 1000))

    print("\nLargest normalised power q at eps = 0.05, radius 0.07")
    q_all = largest(lambda x: closes(eps0, q=x), Q, F(3, 100))
    watts = float(q_all) * 230**2 / 0.4
    print(f"  whole chain          q <= {float(q_all):.6f}  "
          f"({watts:.0f} W per phase at 230 V and 0.4 ohm)")
    assert closes(eps0, q=F(1502, 100000)) and chain(eps0, q=F(1504, 100000)) is None
    print("  (stopped by the radius-0.07 branch condition, not by a convexity step)")
    e_mean, e_top, e_allmax, e_box = vertex_report()
    assert (e_mean, e_top, e_allmax, e_box) == (F(228, 1000), F(228, 1000), F(300, 1000), F(162, 1000))

    def claim(steps, vertex_limit):
        return min(largest(lambda x: closes(x, steps=steps), F(0), hi), vertex_limit)

    a = claim(("P", "R", "U"), e_mean)
    b_ = claim(("P", "R", "U", "S"), e_top)
    c_ = claim(("P", "R", "U", "S"), e_allmax)
    print("\nCombined ranges (reductions, then the vertex comparison)")
    print(f"  fixed mean: worst point has one export, two imports      eps <= {float(a):.4f}")
    print(f"  fixed mean: and the export is on the largest resistance  eps <= {float(b_):.4f}")
    print(f"  independent: all at the maximum, one export              eps <= {float(c_):.4f}")
    assert F(1855, 10000) < a < F(1856, 10000)
    assert F(1032, 10000) < b_ == c_ < F(1033, 10000)
    print("\nAll assertions passed.")


if __name__ == "__main__":
    import sys
    main()
    if "--sample" in sys.argv[1:]:
        sample()
