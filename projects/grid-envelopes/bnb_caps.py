"""Continuous branch-and-bound check of the R1 and R5 caps (THEOREM.md, UNEQUAL.md).

A competing method to the corner proofs: it does not use separate convexity or
the resistance-vertex argument. Over a box of normalized powers t (and phase
resistances for R5) it encloses the unique high-voltage fixed point
z = u + A h, h_i = t_i / conj(z_i), with A = D + 11^T, by interval iteration from
the radius-0.07 rectangle about u, after checking over the whole box that the
map sends that rectangle into itself, contracts there, and that every solution
above 200 V lies in it. The imbalance is w = u^T D h (u^T 1 = 0), with
N = s|w|/3 <= 1 V, i.e. |w|^2 <= k^2 = 9/230^2. Each box is accepted if the
interval bound on |w|^2 is at most k^2; otherwise any coordinate whose interval
partial derivative has one sign is moved to the endpoint that increases |w|^2,
and if none does the box is bisected. A thin box above k^2 is a violation.

Arithmetic is IEEE double with each result widened by one ulp in each direction.
Inputs are exact decimals enclosed outward. Resistances with mean 0.40 ohm form
a regular hexagon in the plane sum(d) = 3, covered exactly by three rhombi
c + a (v_i - c) + b (v_{i+2} - c) with (a, b) in [0, 1]^2.

Run from the repository root (about 50 seconds):
    python3 projects/grid-envelopes/bnb_caps.py
"""
import itertools
import math
import time
from fractions import Fraction as F
from math import nextafter, inf

DN, UP = -inf, inf


class I:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi
        assert self.lo <= self.hi, (self.lo, self.hi)

    def __add__(a, b):
        b = b if isinstance(b, I) else I(b)
        return I(nextafter(a.lo + b.lo, DN), nextafter(a.hi + b.hi, UP))
    __radd__ = __add__

    def __neg__(a):
        return I(-a.hi, -a.lo)

    def __sub__(a, b):
        b = b if isinstance(b, I) else I(b)
        return I(nextafter(a.lo - b.hi, DN), nextafter(a.hi - b.lo, UP))

    def __rsub__(a, b):
        return I(b) - a

    def __mul__(a, b):
        b = b if isinstance(b, I) else I(b)
        p = (a.lo*b.lo, a.lo*b.hi, a.hi*b.lo, a.hi*b.hi)
        return I(nextafter(min(p), DN), nextafter(max(p), UP))
    __rmul__ = __mul__

    def recip(a):
        assert a.lo > 0 or a.hi < 0, "division by interval containing zero"
        return I(nextafter(1/a.hi, DN), nextafter(1/a.lo, UP))

    def sq(a):
        if a.lo >= 0:
            return I(nextafter(a.lo*a.lo, DN), nextafter(a.hi*a.hi, UP))
        if a.hi <= 0:
            return I(nextafter(a.hi*a.hi, DN), nextafter(a.lo*a.lo, UP))
        return I(0.0, nextafter(max(a.lo*a.lo, a.hi*a.hi), UP))

    def meet(a, b):
        lo, hi = max(a.lo, b.lo), min(a.hi, b.hi)
        assert lo <= hi, "empty intersection: enclosure lost the fixed point"
        return I(lo, hi)

    def width(a):
        return a.hi - a.lo

    def __repr__(a):
        return f"[{a.lo!r}, {a.hi!r}]"


class C:
    """Complex rectangle."""
    __slots__ = ("re", "im")

    def __init__(self, re, im):
        self.re, self.im = re, im

    def __add__(a, b):
        return C(a.re + b.re, a.im + b.im)

    def __sub__(a, b):
        return C(a.re - b.re, a.im - b.im)

    def __mul__(a, b):
        if isinstance(b, C):
            return C(a.re*b.re - a.im*b.im, a.re*b.im + a.im*b.re)
        return C(a.re*b, a.im*b)

    def conj(a):
        return C(a.re, -a.im)

    def abs2(a):
        return a.re.sq() + a.im.sq()

    def inv_conj(a):
        """1 / conj(a) = a / |a|^2."""
        n = a.abs2().recip()
        return C(a.re*n, a.im*n)

    def meet(a, b):
        return C(a.re.meet(b.re), a.im.meet(b.im))


S3 = math.sqrt(3) / 2
H3 = I(nextafter(S3, DN), nextafter(S3, UP))
HALF = I(-0.5)
U = (C(I(1.0), I(0.0)), C(HALF, -H3), C(HALF, H3))     # 1, omega^2, omega
ZERO = I(0.0)


def matvec(A, h):
    return [sum((h[j] * A[i][j] for j in range(3)), C(ZERO, ZERO)) for i in range(3)]


def state(A, t, rounds=40):
    """Enclosure of the fixed point in the polydisc of radius 0.07 (THEOREM.md 2)."""
    z = [C(u.re + I(-0.07, 0.07), u.im + I(-0.07, 0.07)) for u in U]
    for _ in range(rounds):
        h = [z[i].inv_conj() * t[i] for i in range(3)]
        az = matvec(A, h)
        new = [U[i] + az[i] for i in range(3)]
        z = [new[i].meet(z[i]) for i in range(3)]
    h = [z[i].inv_conj() * t[i] for i in range(3)]
    return z, h


def derivative(A, dA, t, dt, z, h, rounds=40, bound=3.0):
    """Enclosure of z' for the variation (dA, dt): z' = dA h + A (dt/conj(z) - T conj(z'))."""
    T = [z[i].inv_conj() * z[i].inv_conj() * t[i] for i in range(3)]
    base = matvec(dA, h) if dA is not None else [C(ZERO, ZERO)] * 3
    zp = [C(I(-bound, bound), I(-bound, bound)) for _ in range(3)]
    for _ in range(rounds):
        hp = [z[i].inv_conj() * dt[i] - T[i] * zp[i].conj() for i in range(3)]
        new = [base[i] + v for i, v in enumerate(matvec(A, hp))]
        zp = [new[i].meet(zp[i]) for i in range(3)]
    hp = [z[i].inv_conj() * dt[i] - T[i] * zp[i].conj() for i in range(3)]
    return zp, hp


def modulus_hi(c):
    return math.sqrt(nextafter(c.abs2().hi, UP)) * (1 + 2**-50)


def derivative_bound(A, dA, t, dt, z, h):
    """Upper bound on max |z'_i| from the contraction z' = b + L z'."""
    T = [z[i].inv_conj() * z[i].inv_conj() * t[i] for i in range(3)]
    base = matvec(dA, h) if dA is not None else [C(ZERO, ZERO)] * 3
    b = [base[i] + v for i, v in enumerate(matvec(A, [z[j].inv_conj() * dt[j] for j in range(3)]))]
    bmax = max(modulus_hi(x) for x in b)
    lip = max(sum(max(abs(A[i][j].lo), abs(A[i][j].hi)) * modulus_hi(T[j]) for j in range(3))
              for i in range(3)) * (1 + 2**-40)
    assert lip < 1
    return bmax / (1 - lip) * (1 + 2**-40)


class Problem:
    """Coordinates: t1..t3 (normalized powers) and optional resistance parameters.

    dmap(params) -> (d, partial derivatives of d per parameter); d is a tuple of I.
    """

    def __init__(self, rho, k2, dmap=None, nparams=0):
        self.rho, self.k2, self.dmap, self.np = rho, k2, dmap, nparams

    def d_of(self, x):
        if self.dmap is None:
            return (I(1.0),) * 3, []
        return self.dmap(x[3:])

    def matrix(self, d):
        return [[(d[i] if i == j else ZERO) + self.rho for j in range(3)] for i in range(3)]

    def evaluate(self, x, grads=True):
        d, dd = self.d_of(x)
        A = self.matrix(d)
        t = x[:3]
        z, h = state(A, t)
        w = C(ZERO, ZERO)
        for i in range(3):
            w = w + U[i] * (h[i] * d[i])
        obj = w.abs2()
        if not grads:
            return obj, None
        g = []
        for j in range(3 + self.np):
            if j < 3:
                dt = [I(1.0) if i == j else ZERO for i in range(3)]
                dA, ddj = None, (ZERO,) * 3
            else:
                dt = [ZERO] * 3
                ddj = dd[j - 3]
                dA = [[ddj[i] if i == m else ZERO for m in range(3)] for i in range(3)]
            bnd = derivative_bound(A, dA, t, dt, z, h)
            zp, hp = derivative(A, dA, t, dt, z, h, bound=bnd)
            wp = C(ZERO, ZERO)
            for i in range(3):
                wp = wp + U[i] * (hp[i] * d[i] + h[i] * ddj[i])
            g.append((w.conj() * wp).re * 2.0)
        return obj, g


def bnb(prob, box, limit_boxes=10**6):
    """Certify max |w|^2 <= k^2 over box (list of I). Returns (status, stats)."""
    width0 = [b.width() or 1.0 for b in box]
    stack = [list(box)]
    n = reduced = 0
    t0 = time.time()
    worst = -inf
    while stack:
        x = stack.pop()
        n += 1
        if n > limit_boxes:
            return "too many boxes", dict(boxes=n)
        thin = all(c.width() == 0 for c in x)
        obj, g = prob.evaluate(x, grads=not thin)
        if obj.hi <= prob.k2:
            worst = max(worst, obj.hi)
            continue
        if thin:
            if obj.lo > prob.k2:
                return "violation", dict(boxes=n, point=x, obj=obj)
            return "unresolved point", dict(boxes=n, point=x, obj=obj)
        changed = False
        for j, gj in enumerate(g):
            if x[j].width() == 0:
                continue
            if gj.lo > 0:
                x[j] = I(x[j].hi); changed = True
            elif gj.hi < 0:
                x[j] = I(x[j].lo); changed = True
        if changed:
            reduced += 1
            stack.append(x)
            continue
        j = max(range(len(x)), key=lambda m: x[m].width() / width0[m])
        mid = 0.5 * (x[j].lo + x[j].hi)
        a, b = list(x), list(x)
        a[j], b[j] = I(x[j].lo, mid), I(mid, x[j].hi)
        stack += [a, b]
    return "certified", dict(boxes=n, reductions=reduced, seconds=time.time() - t0, worst=worst)


def domain(prob, box, s_volts, floor=200.0):
    """Checks of THEOREM.md 2 over the whole box: F maps the radius-0.07 rectangle into
    itself, is a contraction there, and every solution above the voltage floor lies in it."""
    d, _ = prob.d_of(box)
    A = prob.matrix(d)
    norm = max(sum(max(abs(A[i][j].lo), abs(A[i][j].hi)) for j in range(3)) for i in range(3))
    tmax = max(max(abs(c.lo), abs(c.hi)) for c in box[:3])
    rect = [C(u.re + I(-0.07, 0.07), u.im + I(-0.07, 0.07)) for u in U]
    h = [rect[i].inv_conj() * box[i] for i in range(3)]
    img = [U[i] + v for i, v in enumerate(matvec(A, h))]
    inside = all(rect[i].re.lo < img[i].re.lo and img[i].re.hi < rect[i].re.hi and
                 rect[i].im.lo < img[i].im.lo and img[i].im.hi < rect[i].im.hi for i in range(3))
    zmin = min(math.sqrt(max(c.abs2().lo, 0)) for c in rect) * (1 - 2**-40)
    lip = norm * tmax / zmin**2 * (1 + 2**-40)
    reach = norm * tmax / (floor / s_volts) * (1 + 2**-40)
    assert inside and lip < 1 and reach < 0.07, (inside, lip, reach)
    return lip, reach


class Physical:
    """R1 in physical units over continuous parameters (SIGNED.md, Parameter dependence).

    Coordinates P1, P2, P3 (W), s (V), r (ohm) and rho. Then t = r P / s^2,
    A = Id + rho 11^T, and the objective is N^2 = s^2 |u^T h|^2 / 9 in V^2.
    """

    def __init__(self, k2):
        self.k2 = k2

    @staticmethod
    def parts(x):
        P, s, r, rho = x[:3], x[3], x[4], x[5]
        inv_s2 = s.sq().recip()
        A = [[(I(1.0) if i == j else ZERO) + rho for j in range(3)] for i in range(3)]
        return P, s, r, inv_s2, [r * p * inv_s2 for p in P], A

    def evaluate(self, x, grads=True):
        P, s, r, inv_s2, t, A = self.parts(x)
        z, h = state(A, t)
        w = C(ZERO, ZERO)
        for i in range(3):
            w = w + U[i] * h[i]
        w2, s2 = w.abs2(), s.sq() * (1.0 / 9.0)
        if not grads:
            return s2 * w2, None
        g = []
        for j in range(6):
            dA = None
            if j < 3:                                   # d/dP_j
                dt = [r * inv_s2 if i == j else ZERO for i in range(3)]
            elif j == 3:                                # d/ds through t
                dt = [r * P[i] * inv_s2 * s.recip() * (-2.0) for i in range(3)]
            elif j == 4:                                # d/dr
                dt = [P[i] * inv_s2 for i in range(3)]
            else:                                       # d/drho
                dt, dA = [ZERO] * 3, [[I(1.0)] * 3 for _ in range(3)]
            zp, hp = derivative(A, dA, t, dt, z, h, bound=derivative_bound(A, dA, t, dt, z, h))
            wp = C(ZERO, ZERO)
            for i in range(3):
                wp = wp + U[i] * hp[i]
            gj = s2 * (w.conj() * wp).re * 2.0
            g.append(gj + s * w2 * (2.0 / 9.0) if j == 3 else gj)
        return s2 * w2, g


def physical_domain(box, floor=200.0):
    """domain() for Physical: t and A are enclosed over the whole parameter box."""
    _, s, _, _, t, A = Physical.parts(box)
    norm = max(sum(max(abs(A[i][j].lo), abs(A[i][j].hi)) for j in range(3)) for i in range(3))
    tmax = max(max(abs(c.lo), abs(c.hi)) for c in t)
    rect = [C(u.re + I(-0.07, 0.07), u.im + I(-0.07, 0.07)) for u in U]
    h = [rect[i].inv_conj() * t[i] for i in range(3)]
    img = [U[i] + v for i, v in enumerate(matvec(A, h))]
    inside = all(rect[i].re.lo < img[i].re.lo and img[i].re.hi < rect[i].re.hi and
                 rect[i].im.lo < img[i].im.lo and img[i].im.hi < rect[i].im.hi for i in range(3))
    zmin = min(math.sqrt(max(c.abs2().lo, 0)) for c in rect) * (1 - 2**-40)
    lip = norm * tmax / zmin**2 * (1 + 2**-40)
    reach = norm * tmax / (floor / s.hi) * (1 + 2**-40)
    assert inside and lip < 1 and reach < 0.07, (inside, lip, reach)
    return lip, reach


S_V, R0 = 230, F(2, 5)                   # volts, ohms (unit resistance and the neutral)
K2 = F(9, S_V**2)                         # k^2 with k = 3B/s and B = 1 V


def lo(x):
    f = float(x)
    return f if F(f) <= x else nextafter(f, -inf)


def hi(x):
    f = float(x)
    return f if F(f) >= x else nextafter(f, inf)


def enc(x):
    return I(lo(x), hi(x))


def hexagon():
    pts = [tuple(F(v) for v in p) for p in set(itertools.permutations(("0.95", "1.00", "1.05")))]
    return sorted(pts, key=lambda p: math.atan2(float(p[1] - p[2]) * math.sqrt(3),
                                                float(2*p[0] - p[1] - p[2])))


def rhombus(v0, v2):
    e1 = [enc(v0[i] - 1) for i in range(3)]
    e2 = [enc(v2[i] - 1) for i in range(3)]

    def dmap(ab):
        a, b = ab
        return tuple(I(1.0) + e1[i]*a + e2[i]*b for i in range(3)), [tuple(e1), tuple(e2)]
    return dmap


def independent(d):
    return tuple(d), [tuple(I(1.0) if i == j else ZERO for i in range(3)) for j in range(3)]


def certify(label, L, pieces, nparams, pbox, low=None):
    p = R0 * F(L) / S_V**2
    m = p if low is None else R0 * F(low) / S_V**2
    t = I(-hi(m), hi(p))
    boxes, t0 = 0, time.time()
    for dmap in pieces:
        prob = Problem(1.0, lo(K2), dmap, nparams)
        box = [t, t, t] + list(pbox)
        lip, reach = domain(prob, box, S_V)
        status, st = bnb(prob, box)
        require(status == "certified", f"{label} at {L}: {status}")
        boxes += st["boxes"]
    print(f"{label}: every point of [-{low or L}, {L}] W passes ({boxes} boxes, {time.time() - t0:.1f} s; "
          f"contraction <= {lip:.4f}, any 200 V solution within {reach:.4f} of u)")


def witness(label, L, pieces, nparams, corners, low=None):
    p = R0 * F(L) / S_V**2
    m = p if low is None else R0 * F(low) / S_V**2
    best = None
    for dmap in pieces:
        prob = Problem(1.0, hi(K2), dmap, nparams)
        for signs in itertools.product((-1, 1), repeat=3):
            for c in corners:
                x = [enc(p if sg > 0 else -m) for sg in signs] + list(c)
                obj, _ = prob.evaluate(x, grads=False)
                if obj.lo > prob.k2 and (best is None or obj.lo > best[0]):
                    d = prob.d_of(x)[0] if dmap is not None else ()
                    best = (obj.lo, signs, [(v.lo + v.hi) / 2 for v in d])
        # The certifying search over the slightly larger box must also fail here.
        box = [I(-hi(m), hi(p))] * 3 + ([I(min(v.lo for v in col), max(v.hi for v in col))
                                         for col in zip(*corners)] if corners[0] else [])
        domain(prob, box, S_V)
        require(bnb(prob, box)[0] != "certified", "negative control certified")
    require(best is not None, f"no violating vertex at {L}")
    tag = " ".join("export" if s > 0 else "import" for s in best[1])
    res = "" if not best[2] else ", resistances " + " ".join(f"{0.4*v:.3f}" for v in best[2]) + " ohm"
    print(f"{label}: {L} W fails at ({tag}){res}; N^2 >= {best[0]*S_V**2/9:.12f} V^2")


def parameters(ok, bad):
    """The signed cap over s in [220, 240] V, r in [0.38, 0.42] ohm and rho in [0, 1]."""
    label = "R1, source 220-240 V, phases 0.38-0.42 ohm, neutral ratio 0-1"
    pars = [I(lo(F(220)), hi(F(240))), I(lo(F("0.38")), hi(F("0.42"))), I(0.0, 1.0)]
    t0 = time.time()
    box = [I(-hi(F(ok)), hi(F(ok)))] * 3 + pars
    lip, reach = physical_domain(box)
    status, st = bnb(Physical(1.0), box)
    require(status == "certified", f"{label} at {ok}: {status}")
    print(f"{label}: every point of [-{ok}, {ok}] W passes for every source, resistance and ratio "
          f"({st['boxes']} boxes, {time.time() - t0:.1f} s; contraction <= {lip:.4f}, "
          f"any 200 V solution within {reach:.4f} of u)")
    box = [I(-hi(F(bad)), hi(F(bad)))] * 3 + pars
    physical_domain(box)
    require(bnb(Physical(1.0), box)[0] != "certified", "negative control certified")
    x = [enc(F(bad)), enc(-F(bad)), enc(-F(bad)), enc(F(220)), enc(F("0.42")), I(1.0)]
    obj, _ = Physical(1.0).evaluate(x, grads=False)
    require(obj.lo > 1.0, f"no violation at {bad}")
    print(f"{label}: {bad} W fails at (export import import), 220 V, 0.42 ohm, ratio 1; "
          f"N^2 >= {obj.lo:.12f} V^2")


def require(ok, message):
    if not ok:
        raise SystemExit(message)


if __name__ == "__main__":
    require(__debug__, "run without -O: the enclosures rely on assert statements")
    hexv = hexagon()
    mean = [rhombus(hexv[2*i], hexv[(2*i + 2) % 6]) for i in range(3)]
    unit = [(I(0.0), I(0.0)), (I(0.0), I(1.0)), (I(1.0), I(0.0)), (I(1.0), I(1.0))]
    ends = (enc(F("0.95")), enc(F("1.05")))
    cube = list(itertools.product(ends, repeat=3))
    span = [I(ends[0].lo, ends[1].hi)] * 3
    for label, pieces, npar, pbox, corners, ok, bad in (
            ("R1, all phases 0.40 ohm", [None], 0, [], [()], "856.60045", "856.60046"),
            ("R5, phases 0.38-0.42 ohm with mean 0.40", mean, 2, [I(0.0, 1.0)] * 2, unit,
             "846.88886", "846.88887"),
            ("R5, phases 0.38-0.42 ohm independently", [independent], 3, span, cube,
             "816.07323", "816.07324")):
        certify(label, ok, pieces, npar, pbox)
        witness(label, bad, pieces, npar, corners)
    # R10: imports up to 1,300 W on every phase, exports up to the stated high endpoint.
    certify("R10, imports to 1,300 W, all phases 0.40 ohm", "384.205611", [None], 0, [], low="1300")
    witness("R10, imports to 1,300 W, all phases 0.40 ohm", "384.205612", [None], 0, [()], low="1300")
    # SIGNED.md's parameter range; double precision resolves the cap to 1e-4 W here.
    parameters("780.0846", "780.0847")
