"""Certify independent power intervals in one synthetic circuit (THEOREM.md).

Python 3.10+, standard library. Rational arithmetic in Q(omega).
Use the default invocation to reproduce cases.csv, or try --help.
"""
import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path

Q = F("0.0141")
D = F("0.07")
ALPHA = 4 * Q / (1 - D)**2
SCALE = 10**18


@dataclass(frozen=True)
class Phasor:
    """a + b*omega, omega^2 = -1 - omega."""
    a: F
    b: F

    def __add__(self, w):
        return Phasor(self.a+w.a, self.b+w.b)

    def __sub__(self, w):
        return Phasor(self.a-w.a, self.b-w.b)

    def __mul__(self, w):
        if isinstance(w, Phasor):
            return Phasor(self.a*w.a - self.b*w.b,
                          self.a*w.b + self.b*w.a - self.b*w.b)
        return Phasor(self.a*w, self.b*w)

    def norm2(self):
        return self.a**2 - self.a*self.b + self.b**2

    def rounded(self):
        return Phasor(F(round(self.a*SCALE), SCALE), F(round(self.b*SCALE), SCALE))


ZERO = Phasor(F(0), F(0))
U = (Phasor(F(1), F(0)), Phasor(F(-1), F(-1)), Phasor(F(0), F(1)))


def sqrt_bounds(x):
    """Outward rational enclosure. The integer square root always rounds down."""
    k = isqrt(x.numerator * SCALE**2 // x.denominator)
    lo = F(k, SCALE)
    return lo, lo if lo*lo == x else F(k+1, SCALE)


def proof_constants():
    """Necessary scalar checks. These inequalities alone do not prove the theorem."""
    a = F("0.066")
    m = F("1.16")
    w = F("0.046")
    j = F("0.85")
    n = F("6.4")
    checks = (
        4*Q/(1-D) < D, 4*Q*F(240, 200) < D, ALPHA < a < 1,
        220*(1-D) > 200, 240*(1+D) < 260,
        1/((1-D)*(1-a)) < m, 1/(1+D) - a*m > j,
        3*Q/(1-D) < w, Q/(1-D) < F("0.016"),
        (4*m/(1-D)**2 + 6*Q*(2*m)**2/(1-D)**3)/(1-a) < n,
        j*j > w*n,
        F(3, 220)*(1+F(6, 220)) < Q,
    )
    if not all(checks):
        raise ArithmeticError("Recheck the derivative and existence bounds.")


def image(z, t, rho):
    # t/conjugate(z) = t*z/|z|^2 for real t.
    h = tuple(v*(p/v.norm2()) for p, v in zip(t, z))
    common = sum(h, ZERO)*rho
    return tuple(a+i+common for a, i in zip(U, h))


def enclosure(t, s, rho):
    """Enclose Vneg at one corner. Rounding affects precision, never acceptance."""
    z = U
    for _ in range(14):
        z = tuple(v.rounded() for v in image(z, t, rho))
    return bound_candidate(z, t, s, rho)


def bound_candidate(z, t, s, rho):
    """Verify a rational trial point for an in-domain three-phase case."""
    if len(z) != 3 or any((v-u).norm2() > D**2 for v, u in zip(z, U)):
        raise ArithmeticError("Candidate outside the certified region")
    residual2 = max((v-c).norm2() for v, c in zip(image(z, t, rho), z))
    error = sqrt_bounds(residual2)[1] / (1-ALPHA)
    seq = sum((a*v for a, v in zip(U, z)), ZERO)
    lo, hi = sqrt_bounds(seq.norm2())
    return max(F(0), s*lo/3 - s*error), s*hi/3 + s*error


def check_inputs(low, high, s, r, rho, limit):
    proof_constants()
    low, high, s, r, rho, limit = map(F, (low, high, s, r, rho, limit))
    if not (220 <= s <= 240 and r > 0 and 0 <= rho <= 1 and 0 < limit <= 1):
        raise ValueError("Require 220 <= s <= 240, r > 0, 0 <= rho <= 1, 0 < limit <= 1.")
    if low > high or max(abs(low), abs(high))*r > Q*s*s:
        raise ValueError("Outside proof domain. Check ordering and normalized powers.")
    return low, high, s, r, rho, limit


def certify(low, high, s=F(230), r=F("0.4"), rho=F(1), limit=F(1)):
    """Uniform bounds per phase in W, source in V, r in ohms, rho neutral/phase."""
    low, high, s, r, rho, limit = check_inputs(low, high, s, r, rho, limit)
    rows = []
    for point in product(sorted({low, high}), repeat=3):
        lo, hi = enclosure(tuple(p*r/s**2 for p in point), s, rho)
        rows.append((point, lo, hi))
    maximum = (max(x[1] for x in rows), max(x[2] for x in rows))
    if maximum[0] > limit:
        status = "VIOLATION"
    elif maximum[1] <= limit:
        status = "CERTIFIED"
    else:
        status = "UNRESOLVED"
    # At exact equality a finite enclosure can straddle the limit.
    # No closed-form capacity answer is used in this independent calculation.
    return status, maximum, max(rows, key=lambda x: x[1])[0]


def decimal(x, up=False, digits=10):
    """Decimal for nonnegative rational voltage bounds, rounded outward."""
    unit = 10**digits
    n = -((-x*unit)//1) if up else (x*unit)//1
    return f"{n//unit}.{n%unit:0{digits}d}"


def watts(x):
    """Show terminating witness coordinates exactly, or keep the fraction."""
    if (x*10**6).denominator != 1:
        return str(x)
    suffix = decimal(abs(x), digits=6).rstrip("0").rstrip(".")
    return ("-" if x < 0 else "") + suffix


def report(label, args, expected=None):
    status, (lo, hi), point = certify(*args)
    print(f"{label:21} {status:11} [{decimal(lo)}, {decimal(hi, up=True)}] V"
          + (f"  witness W {', '.join(map(watts, point))}" if status == "VIOLATION" else ""))
    if expected and expected != status:
        raise ArithmeticError(f"{label} expected {expected} but got {status}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--box", nargs=2, type=F, metavar=("LOW_W", "HIGH_W"),
                        help="Common independent range per phase. Import is negative.")
    parser.add_argument("--source", type=F, help="Source voltage, default 230")
    parser.add_argument("--phase", type=F, help="Phase resistance, default 0.4")
    parser.add_argument("--rho", type=F, help="Neutral to phase resistance ratio, default 1")
    parser.add_argument("--limit", type=F, help="Imbalance limit in V, default 1")
    a = parser.parse_args()
    params = (a.source, a.phase, a.rho, a.limit)
    if not a.box and any(p is not None for p in params):
        parser.error("Use --box when changing circuit parameters.")
    print("Maximum negative-sequence voltage over the independent three-phase box")
    if a.box:
        settings = [d if p is None else p for p,d in zip(params, (230, F("0.4"), 1, 1))]
        try:
            report("specified", [*a.box, *settings])
        except ValueError as exc:
            parser.error(str(exc))
        return
    with Path(__file__).with_name("cases.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            fields = ("low_W", "high_W", "source_V", "phase_ohm", "rho", "limit_V")
            report(row["case"], [row[k] for k in fields], row["expected"])


if __name__ == "__main__":
    main()
