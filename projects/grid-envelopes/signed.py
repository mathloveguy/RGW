"""Bisection of the signed-cap quartic in SIGNED.md. All bounds are rational."""
from fractions import Fraction as F


def bounds(s, r, rho, limit=1, steps=60):
    s, r, rho, limit = map(F, (s, r, rho, limit))
    if not (220 <= s <= 240 and r > 0 and 0 <= rho <= 1 and 0 < limit <= 1):
        raise ValueError("Outside R1 domain")
    k = 3*limit/s
    y = rho*k

    def quartic(v):
        d = 1+3*rho*v
        return (k*((1-2*v)*d*(d+y)+k*d*d)
                - v*(1-v)*(2*d*d+y*d+2*y*y))

    def cap(v):
        x = y/(1+3*rho*v)
        return s*s/r * v*(1-v)*(1-x+x*x)

    low, high = F(0), k
    if not (quartic(low) > 0 > quartic(high)):
        raise ArithmeticError("Missing bracket")
    for _ in range(steps):
        v = (low+high)/2
        if quartic(v) > 0:
            low = v
        else:
            high = v
    return cap(low), cap(high)


def show(s, r, rho, digits=12):
    a, b = bounds(s, r, rho)
    n = 10**digits

    def decimal(i):
        return f"{i//n}.{i%n:0{digits}d}"

    down, up = decimal(a*n//1), decimal(-((-b*n)//1))
    print(f"{s} V, {r} ohm, rho={rho}: [{down}, {up}] W")
    # Independently check the displayed endpoints with the contraction method.
    from verify import certify
    for text, expected in ((down, "CERTIFIED"), (up, "VIOLATION")):
        status, _, _ = certify(-F(text), F(text), s, r, rho)
        if status != expected:
            raise ArithmeticError(f"{text}: contraction check returned {status}")
    return a, b


if __name__ == "__main__":
    a, b = show(230, "0.4", 1)
    assert F("856.60045") < a <= b < F("856.60046")
    a, b = show(230, "0.4", 0)
    # For a fixed neutral L = 3B sqrt(s^2 - 9B^2)/(2r).
    assert a*a <= F(9*(230**2-9), 4*F("0.4")**2) <= b*b
    show(220, "0.42", 1)
