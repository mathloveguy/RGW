"""R5. Enclose the continuous power and resistance maximum in UNEQUAL.md."""
from fractions import Fraction as F
from itertools import permutations, product

from verify import D, Q, U, ZERO, decimal, sqrt_bounds

S = 230
R = F("0.4")
MIN, MAX = F("0.95"), F("1.05")
ALPHA = F("0.067")
CASES = {
    "equal": [(F(1),)*3],
    "fixed mean": list(permutations((MIN, F(1), MAX))),
    "independent": list(product((MIN, MAX), repeat=3)),
}


def constants():
    m = 1-D
    col = MAX + 3
    z1, h1 = F("2.38"), F("1.16")
    b, c = F("1.35"), F(7)
    checks = [
        col*Q/m < D, col*Q/m**2 < ALPHA, col*Q*S/200 < D,
        S*m > 200, S*(1+D) < 260,
        1/(m*(1-ALPHA)) < h1, (1+MAX)*h1 < z1,
        MIN/(1+D)-MAX*ALPHA*h1 > F(".8"),
        MAX*(2*z1/m**2 + 6*Q*z1**2/m**3)/(1-ALPHA) < F("6.9"),
        3*MAX/m < F("3.39"), F("3.39")*Q < F(".048"),
        F(".8")**2 > F(".048")*F("6.9"),
        h1/m**2 < b, (2*h1**2/m**3 + 2*b/m**2)/(1-ALPHA) < c,
        2*D/m+3*MAX*b*Q < F(".211"),
        4*b+3*MAX*c*Q < F("5.72"),
        F(".78")**2 > F("3.39")*F("5.72")*Q,
        3*MAX*D/m < F(".238"), F(".238")+F("2.388")*F(".211") < F(".743"),
        2*Q*col*D/m < F(".009"), F(".009")+D**2 < F(".014"),
        (F(".009")/2+D**2)/m**2 < F(".011"),
        (col*F(".011")+(MAX+2)*F(".014"))/m**2 < F(".102"),
        F(".15")+3*MAX*F(".011") < F(".185"),
        3*(MAX**2-1)+6*(MAX-1)+3*MAX*F(".102") < F(".93"),
        4-2*F(".185")-F("2.185")*F(".93") > 0,
    ]
    if not all(checks):
        raise ArithmeticError("Recheck R5 derivative estimates")


def enclose(d, t):
    def image(z):
        h = tuple(v*(p/v.norm2()) for p, v in zip(t, z))
        shared = sum(h, ZERO)
        return tuple(u+i*k+shared for u, i, k in zip(U, h, d))

    z = U
    for _ in range(14):
        z = tuple(v.rounded() for v in image(z))
    if max((v-u).norm2() for v, u in zip(z, U)) > D**2:
        raise ArithmeticError("Outside contraction region")
    residual2 = max((v-c).norm2() for v, c in zip(image(z), z))
    radius = sqrt_bounds(residual2)[1]/(1-ALPHA)
    lower, upper = sqrt_bounds(sum((u*v for u, v in zip(U, z)), ZERO).norm2())
    return max(F(0), S*(lower/3-radius)), S*(upper/3+radius)


def check(case, watts, expected):
    p = R*F(watts)/S**2
    if not 0 < p <= Q:
        raise ValueError("Outside the R5 domain")
    rows = [(enclose(d, t), d, t) for d in CASES[case] for t in product((-p, p), repeat=3)]
    (lo, _), d, t = max(rows, key=lambda row: row[0][0])
    hi = max(row[0][1] for row in rows)
    # The stronger ordering prediction is unnecessary for the enclosure.
    # Test it separately against all vertices, allowing equivalent permutations.
    for (_, other_hi), resistances, powers in rows:
        matches = (powers.count(p) == 1 and resistances[powers.index(p)] == max(resistances)
                   and (case != "independent" or min(resistances) == MAX))
        if not matches and other_hi >= lo:
            raise ArithmeticError("Expected separation between corner classes")
    result = "PASS" if hi <= 1 else "FAIL" if lo > 1 else "UNRESOLVED"
    text = f"{case:12} {watts:>11} W  [{decimal(lo)}, {decimal(hi, up=True)}] V  {result}"
    if result == "FAIL":
        text += "  R (ohm): " + ", ".join(f"{float(R*k):.2f}" for k in d)
        text += "  P signs: " + "".join("+" if v > 0 else "-" for v in t)
    print(text)
    if result != expected:
        raise ArithmeticError(f"Expected {expected}, got {result}")


if __name__ == "__main__":
    constants()
    check("equal", "850", "PASS")
    for case, lower, upper in [("fixed mean", "846.88886", "846.88887"),
                               ("independent", "816.07323", "816.07324")]:
        check(case, "850", "FAIL")
        check(case, lower, "PASS")
        check(case, upper, "FAIL")
