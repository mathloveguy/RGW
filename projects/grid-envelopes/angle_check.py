"""Enclose N at (+L, -L, -L) for three source angles. See COMPARISON.md."""
from fractions import Fraction as F
from math import factorial


S, R, L = 230, F("0.4"), F("856.60045")
ROOT3, EPS = F("1.732050807568877293"), F(1, 10**18)
PRINTED = F("2.0943951024")
DSS = 120/F("57.29577951")


def trig(start, theta):
    # Taylor polynomial through degree 32. Use start=0 for cos and 1 for sin.
    return sum((-1)**(n//2) * theta**n / factorial(n)
               for n in range(start, 33, 2))


def check(label, cosine, sine, candidate, expected_sign):
    # Phase-to-neutral voltages (a, x-iy, x+iy) in V, inexact trial point.
    a, x, y = map(F, candidate)
    d = F("0.07") * S
    alpha = 4*R*L / (S-d)**2
    source_error = 2*S*EPS  # sum of bounds on real and imaginary errors
    distance = max(abs(a-S), abs(x-S*cosine) + abs(y-S*sine) + source_error)
    if not (distance <= d and 4*R*L/(S-d) < d and 4*R*L/200 < d and alpha < 1):
        raise ArithmeticError("Recheck domain and contraction")

    # Currents (ia, ix-i*iy, ix+i*iy), with a common resistive return.
    ia = L/a
    ix, iy = -L*x/(x*x+y*y), -L*y/(x*x+y*y)
    common = ia + 2*ix
    da = S + R*(ia+common) - a
    dx = S*cosine + R*(ix+common) - x
    dy = S*sine + R*iy - y
    residual = max(abs(da), abs(dx) + abs(dy) + source_error)
    error = residual/(1-alpha) + abs(y)*EPS/3
    shift = abs(a - x - ROOT3*y)/3 - 1
    lo, hi = shift - error, shift + error
    print(f"{label}: N - 1 V in [{lo*10**12//1}, {-((-hi)*10**12//1)}] pV")
    if expected_sign*shift <= error:
        raise ArithmeticError("Expected sign not established")


if __name__ == "__main__":
    if not ((ROOT3-EPS)**2 < 3 < (ROOT3+EPS)**2
            and 0 < PRINTED < DSS < 3 and F(3**33, factorial(33)) < EPS):
        raise ArithmeticError("Recheck source approximations")
    check("Exact 120 degrees", -F(1, 2), ROOT3/2,
          ("234.40347625336682", "-111.31829328695754", "197.87050590174027"), -1)
    check("Printed radians", trig(0, PRINTED), trig(1, PRINTED),
          ("234.4034762533846", "-111.31829328828606", "197.8705059009626"), 1)
    check("DSS degree conversion", trig(0, DSS), trig(1, DSS),
          ("234.4034762536613", "-111.31829330895475", "197.87050588886356"), 1)
