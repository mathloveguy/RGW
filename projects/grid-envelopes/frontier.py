"""One-corner bounds and an asymmetric import/export frontier for R1."""
from fractions import Fraction as F
from itertools import product

from verify import Q, certify, check_inputs, enclosure


def constants():
    z, x = F(".02"), F(".05")
    den = 1-2*z
    shift = F(".125")
    gap = (F(".94")*F(".72") - 3*F(".065")*F("1.06"))/(1+shift)**2
    checks = [
        3*Q/F(".93") < x, Q/F(".93")/(1-x) < z,
        z/den < F(".021"), z*(1+z)/den < F(".022"),
        (1+z)/den**2 < F("1.2"), 1+z*F("1.2") < F("1.2"),
        F(".021")+z+(1+x)*F(".022") < F(".065"),
        3*z+F(".065") <= shift, 1/(1-shift) < F("1.15"),
        (1+x)*F(".022") < F(".024"),
        F("1.2")*F(".021") + F("2.2")*F(".024") + F(".022") <= F(".1"),
        1-2*z*(1+z)/den**2 > F(".95"),
        1+2*F(".024")*F("1.15") < F("1.06"),
        gap/(1+2*z)**2 > F(1, 3),
        F(3, 220)/F(".94") < F(".015"), F(9, 220)/F(".94")**2 < F(".047"),
        F(".985")*den-F(".047")*z*(1+z) > 0,
        F(".985")*z*(1-z) > Q, den-3*z*(1+z)/F(".94") > 0,
        F(3, 220) + F("1.015")*z < F(".034"),
    ]
    if not all(checks):
        raise ArithmeticError("Recheck FRONTIER.md constants")


def frontier(low_w, s=230, r="0.4", rho=1, limit=1, steps=54):
    """Enclose the largest high endpoint in the R1 domain, in watts."""
    low, _, s, r, rho, limit = check_inputs(low_w, low_w, s, r, rho, limit)
    scale = s*s/r
    low /= scale
    k = 3*limit/s

    def values(b):
        x = rho*k/(1-3*rho*b)
        a = k+(1+x)*b
        return (1-x+x*x)*b*(1+b), a*(1+x+a)

    left, right = F("-.02"), F(".02")
    if not values(left)[0] < low < values(right)[0]:
        raise ArithmeticError("Missing bracket")
    for _ in range(steps):
        mid = (left+right)/2
        if values(mid)[0] < low:
            left = mid
        else:
            right = mid
    return tuple(scale*min(Q, values(b)[1]) for b in (left, right))


def test_boxes():
    # Endpoint pairs include offset import, offset export and asymmetric mixed boxes.
    pairs = [(-1750, -800), (-1450, 230), (-600, 1190), (770, 1500), (1, 2)]
    for s, rho, (lo, hi) in product((220, 240), (F(0), F(1, 4), F(1)), pairs):
        lo, hi, s, r, rho, _ = check_inputs(lo, hi, s, ".38", rho, 1)
        a, b = lo*r/s**2, hi*r/s**2
        u = enclosure((b, a, a), s, rho)
        v = enclosure((a, b, b), s, rho)
        if rho and u[0]-v[1] <= s*rho*(b-a)**2/9:
            raise ArithmeticError("Gap not established")
        if not rho and max(u[0], v[0]) > min(u[1], v[1]):
            raise ArithmeticError("Disjoint tie intervals")
    print("30 endpoint comparisons passed")


if __name__ == "__main__":
    constants()
    test_boxes()
    for low in (-1800, -1600, -1300, -1000, -500, 0, 500):
        a, b = frontier(low)
        lower = F(a*10**6//1, 10**6)
        upper = F(-((-b)*10**6//1), 10**6)
        print(f"{low:+} W -> [{float(lower):.6f}, {float(upper):.6f}] W")
        if low == 0:
            if not a <= 1770 <= b:
                raise ArithmeticError("Export equality missing")
        elif a == b == Q*230**2/F(".4"):
            if certify(low, a)[0] != "CERTIFIED":
                raise ArithmeticError("Check domain edge")
        elif certify(low, lower)[0] != "CERTIFIED" or certify(low, upper)[0] != "VIOLATION":
            raise ArithmeticError("Check full corner enclosures")
