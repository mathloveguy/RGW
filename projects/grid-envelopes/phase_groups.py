"""Certify a phase-group counterexample and the independent import cap in GROUPS.md."""

from fractions import Fraction as F
from itertools import product

from verify import sqrt_bounds


# Per-unit. Put the four loaded ports first, then the two monitored idle ports.
PORTS = [(1, 0), (2, 0), (1, 1), (2, 2), (1, 2), (2, 1)]
CAP = tuple(map(F, ("0.4", "0.2", "0.15", "0.46")))
D, Q = F(".081"), F(".088")
M, FLOOR, CEILING = 1-D, F(".95"), F("1.05")
ROOT, EPS = F("1.732050807568877293"), F(1, 10**18)
SOURCE = ((F(1), F(0)), (-F(1, 2), -ROOT/2), (-F(1, 2), ROOT/2))


def common_path(port, load):
    i, a = port
    j, b = load
    # First segment Z = (10+5i)I + (10+15i)J, in thousandths of a unit.
    # Second segment Z = (10+5i)I + 70J. J has all entries one.
    length = min(i, j)
    r = 10 + (length-1)*70 + 10*length*(a == b)
    x = 15 + 5*length*(a == b)
    return F(r, 1000), F(x, 1000)


Z = [[common_path(i, j) for j in PORTS[:4]] for i in PORTS]
U = [SOURCE[a] for _, a in PORTS]


def magnitude(z):
    return sqrt_bounds(z[0]**2 + z[1]**2)


def projection(i, j):
    # Real part of Z_ij times the source of j divided by the source of i.
    a, b = PORTS[i][1], PORTS[j][1]
    r, x = Z[i][j]
    if a == b:
        return r
    return (-r + (1 if (b-a) % 3 == 1 else -1)*ROOT*x)/2


def prove():
    def require(ok):
        if not ok:
            raise ArithmeticError("Review the uniform bounds in GROUPS.md")

    require((ROOT-EPS)**2 < 3 < (ROOT+EPS)**2)
    require(all(abs(x) < 1 for row in Z for _, x in row))
    h = [[magnitude(z)[1] for z in row] for row in Z]
    loads = [sum(x*p for x, p in zip(row, CAP)) for row in h]
    require(max(loads)/M < D and max(loads)/M**2 < Q < 1 and M < FLOOR)
    for i, load in enumerate(loads):
        r = [projection(i, j) for j in range(4)]
        # Bound real part of the phase-normalized voltage, then magnitude.
        error = load*D/M + sum(CAP)*EPS
        lo = 1-sum(max(0, x)*p for x, p in zip(r, CAP))-error
        hi = 1-sum(min(0, x)*p for x, p in zip(r, CAP))+error
        require(2*hi-1+D**2 < CEILING**2 and (i == 3 or lo > FLOOR))
    for j, sign in enumerate((-1, 1, 1, -1)):
        bound = max(row[j] for row in h)/(M*(1-Q))
        error = 2*D*h[3][j]/M + (1+D)*Q*bound + EPS
        center = -projection(3, j)
        require(sign*center > error)
        print(f"{('near A', 'far A', 'near B', 'far C')[j]}: half squared-voltage derivative "
              f"{float(center):+.6f} with error < {float(error)+1e-6:.6f}")


def enclose(p):
    if len(p) != len(CAP) or not all(0 <= y <= t for y, t in zip(p, CAP)):
        raise ValueError("Demand outside the certified domain")
    # Numerical point only. Verify in unrotated coordinates with rational residuals.
    source = [complex(*v) for v in U]
    w = source
    for _ in range(14):
        current = [float(y)/v.conjugate() for y, v in zip(p, w)]
        w = [s-sum(complex(*z)*i for z, i in zip(row, current))
             for s, row in zip(source, Z)]
    v = [(F(t.real), F(t.imag)) for t in w]
    currents = [(a*y/(a*a+b*b), b*y/(a*a+b*b)) for (a, b), y in zip(v, p)]
    residual = 0
    for (a, b), (x, y), row in zip(v, U, Z):
        dx, dy = x-a, y-b
        if magnitude((dx, dy))[1] + EPS > D:
            raise ArithmeticError("Outside contraction ball")
        for (r, t), (c, d) in zip(row, currents):
            dx -= r*c-t*d
            dy -= t*c+r*d
        residual = max(residual, abs(dx)+abs(dy)+EPS)
    e = residual/(1-Q)
    return [(lo-e, hi+e) for lo, hi in map(magnitude, v)]


def check(label, powers, passed):
    intervals = enclose(powers)
    lo, hi = intervals[3]
    if any(b > CEILING for _, b in intervals) or hi-lo >= F(1, 10**12):
        raise ArithmeticError("Upper bound or precision failed")
    if (passed and min(a for a, _ in intervals) < FLOOR) or (not passed and hi >= FLOOR):
        raise ArithmeticError("Voltage verdict not established")
    scale = 10**12
    print(f"{label}: far C in [{lo*scale//1}, {-((-hi)*scale//1)}] x 10^-12 pu")


if __name__ == "__main__":
    prove()
    for a, b, c in product((0, 1), repeat=3):
        check(f"Grouped {a}{b}{c}", tuple(t*z for t, z in zip(CAP, (a, a, b, c))), True)
    # Bound all grouped fractions by relaxing A's common utilization on two slabs.
    check("A fraction 0 to 1/3, lower bound", (CAP[0]/3, F(0), F(0), CAP[3]), True)
    check("A fraction 1/3 to 1, lower bound", (CAP[0], CAP[1]/3, F(0), CAP[3]), True)
    for cap, passed in (("0.46", False), ("0.44472000", True), ("0.44472001", False)):
        check(f"Independent, C cap {cap}", (CAP[0], F(0), F(0), F(cap)), passed)
