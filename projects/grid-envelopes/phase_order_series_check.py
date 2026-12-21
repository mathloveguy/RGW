#!/usr/bin/env python3
"""Independent recomputation of PHASE_ORDER's exact series and root location.

Part 1 recomputes the exact Taylor coefficients of PHASE_ORDER.md Theorem 1
and Lemma 2, and the weighted sums of REDUCED_NEUTRAL.md Theorem 1' and
Lemma 2'. It was written from the equations in PHASE_ORDER.md sections 1-3,
not from phase_order.py or reduced_neutral.py. Part 2 rechecks, in exact
rationals, the root-location bounds that let Theorem 1 identify the physical
root with the holomorphic fixed point. Part 3 recomputes SIGNED_NEUTRAL.md
section 2 (signed vertex t = tau (1, -1, -1), through tau^15): c_3, c_5, the
C_n table, and section 3's polydisc and epsilon_7(q). Standard library only,
about 2 s.

Complexified model, real hat power t:
    y_i  = 1 + c ubar_i + zeta e_i t / y*_i,   c  = zeta beta S,   S  = sum_j e_j t u_j / y*_j
    y*_i = 1 + c* u_i   + zeta^-1 e_i t / y_i,  c* = zeta^-1 beta* S*, S* = sum_j e_j t ubar_j / y_j
    w = sum_i u_i^2 y_i,  w* = sum_i ubar_i^2 y*_i,  |w|^2 = w w*
with u = (1, omega, omega^2), e = (1,0,0) (one phase) or (1,1,0) (two phases).
Coefficients are Laurent polynomials in zeta with polynomial dependence on
beta, beta*, over Z[omega]: no division occurs except by series with
constant term 1, so every coefficient is an algebraic integer.
"""
import sys
import time
from math import cos, pi
import cmath
import random

ORDER = 11

# Z[omega] arithmetic, omega^2 = -1 - omega. Element (p, q) = p + q*omega.
def zmul(x, y):
    p1, q1 = x
    p2, q2 = y
    return (p1 * p2 - q1 * q2, p1 * q2 + q1 * p2 - q1 * q2)

ONE = (1, 0)
OM = (0, 1)
OM2 = (-1, -1)
U = [ONE, OM, OM2]
UBAR = [ONE, OM2, OM]
U2 = [ONE, OM2, OM]      # u_i^2
UBAR2 = [ONE, OM, OM2]   # ubar_i^2

# A polynomial is a dict {(a, b, c): (p, q)} for zeta^a beta^b beta*^c.
def padd(P, Q, s=1):
    R = dict(P)
    for k, (p, q) in Q.items():
        p0, q0 = R.get(k, (0, 0))
        v = (p0 + s * p, q0 + s * q)
        if v == (0, 0):
            R.pop(k, None)
        else:
            R[k] = v
    return R

def pmul(P, Q):
    R = {}
    for (a1, b1, c1), x in P.items():
        for (a2, b2, c2), y in Q.items():
            k = (a1 + a2, b1 + b2, c1 + c2)
            p, q = zmul(x, y)
            p0, q0 = R.get(k, (0, 0))
            R[k] = (p0 + p, q0 + q)
    return {k: v for k, v in R.items() if v != (0, 0)}

def pscale(P, z, mono=(0, 0, 0)):
    a0, b0, c0 = mono
    return {(a + a0, b + b0, c + c0): zmul(z, v) for (a, b, c), v in P.items() if zmul(z, v) != (0, 0)}

CONST1 = {(0, 0, 0): ONE}

# A series is a list of ORDER+1 polynomials (coefficients of t^0..t^ORDER).
def szero():
    return [dict() for _ in range(ORDER + 1)]

def smul(A, B):
    R = szero()
    for i in range(ORDER + 1):
        if not A[i]:
            continue
        for j in range(ORDER + 1 - i):
            if B[j]:
                R[i + j] = padd(R[i + j], pmul(A[i], B[j]))
    return R

def sadd(A, B, s=1):
    return [padd(A[k], B[k], s) for k in range(ORDER + 1)]

def sinv_step(Y, V, k):
    """Given Y (constant term 1) and V = 1/Y known through order k-1, return V[k]."""
    acc = {}
    for j in range(1, k + 1):
        if Y[j] and V[k - j]:
            acc = padd(acc, pmul(Y[j], V[k - j]))
    return {m: (-p, -q) for m, (p, q) in acc.items()}

def sinv(Y):
    V = szero()
    V[0] = dict(CONST1)
    for k in range(1, ORDER + 1):
        V[k] = sinv_step(Y, V, k)
    return V

ZETA = (1, 0, 0)
ZINV = (-1, 0, 0)
BETA = (0, 1, 0)
BSTAR = (0, 0, 1)

def solve_vertex(e, czeta=True):
    n = 3
    y = [szero() for _ in range(n)]
    ys = [szero() for _ in range(n)]
    v = [szero() for _ in range(n)]    # 1/y*_i
    vs = [szero() for _ in range(n)]   # 1/y_i
    for i in range(n):
        y[i][0] = dict(CONST1)
        ys[i][0] = dict(CONST1)
        v[i][0] = dict(CONST1)
        vs[i][0] = dict(CONST1)
    for k in range(1, ORDER + 1):
        # S[k] = sum_j e_j u_j v_j[k-1];  c[k] = zeta beta S[k]
        Sk, Ssk = {}, {}
        for j in range(n):
            if e[j]:
                Sk = padd(Sk, pscale(v[j][k - 1], zmul((e[j], 0), U[j])))
                Ssk = padd(Ssk, pscale(vs[j][k - 1], zmul((e[j], 0), UBAR[j])))
        ck = pscale(Sk, ONE, (1, 1, 0) if czeta else (0, 1, 0))
        csk = pscale(Ssk, ONE, (-1, 0, 1) if czeta else (0, 0, 1))
        for i in range(n):
            yk = pscale(ck, UBAR[i])
            ysk = pscale(csk, U[i])
            if e[i]:
                yk = padd(yk, pscale(v[i][k - 1], (e[i], 0), ZETA))
                ysk = padd(ysk, pscale(vs[i][k - 1], (e[i], 0), ZINV))
            y[i][k] = yk
            ys[i][k] = ysk
        for i in range(n):
            if e[i]:
                v[i][k] = sinv_step(ys[i], v[i], k)
                vs[i][k] = sinv_step(y[i], vs[i], k)
    w = szero()
    ws = szero()
    for i in range(n):
        w = sadd(w, [pscale(y[i][k], U2[i]) for k in range(ORDER + 1)])
        ws = sadd(ws, [pscale(ys[i][k], UBAR2[i]) for k in range(ORDER + 1)])
    return smul(w, ws), w, ws

def lin_part():
    """L(t) = t^3 P^2 ((zeta beta + zeta^-1 beta*) + 2 t P (beta + beta*)) / (1 - t^2 P^2)."""
    y0, ys0, v0, vs0 = szero(), szero(), szero(), szero()
    for s in (y0, ys0, v0, vs0):
        s[0] = dict(CONST1)
    for k in range(1, ORDER + 1):
        y0[k] = pscale(v0[k - 1], ONE, ZETA)
        ys0[k] = pscale(vs0[k - 1], ONE, ZINV)
        v0[k] = sinv_step(ys0, v0, k)
        vs0[k] = sinv_step(y0, vs0, k)
    mod2 = smul(y0, ys0)
    P = sinv(mod2)
    P2 = smul(P, P)
    def shift(A, m):
        R = szero()
        for k in range(ORDER + 1 - m):
            R[k + m] = dict(A[k])
        return R
    gam = szero()
    gam[0] = {(1, 1, 0): ONE, (-1, 0, 1): ONE}
    bb = szero()
    bb[0] = {(0, 1, 0): (2, 0), (0, 0, 1): (2, 0)}
    inner = sadd(gam, shift(smul(P, bb), 1))
    denom = sadd([dict(CONST1)] + [dict() for _ in range(ORDER)], shift(P2, 2), -1)
    return smul(shift(smul(P2, inner), 3), sinv(denom)), mod2

def asum(Pk):
    """Sum of absolute values of coefficients; requires them to be rational integers."""
    tot = 0
    for (p, q) in Pk.values():
        assert q == 0, "irrational coefficient"
        tot += abs(p)
    return tot

def evaluate(Pk, zeta, beta):
    om = cmath.exp(2j * pi / 3)
    tot = 0
    for (a, b, c), (p, q) in Pk.items():
        tot += (p + q * om) * zeta ** a * beta ** b * beta.conjugate() ** c
    return tot

def main():
    global ORDER
    t0 = time.time()
    checks = []
    def check(name, ok, detail=""):
        checks.append(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))

    w1sq, w1, w1s = solve_vertex((1, 0, 0))
    w2sq, w2, w2s = solve_vertex((1, 1, 0))
    E = sadd(w1sq, w2sq, -1)
    L, _ = lin_part()
    N = sadd(E, L, -1)
    print(f"series through t^{ORDER} in {time.time() - t0:.1f} s")

    rational = all(q == 0 for s in (E, L, w2sq) for Pk in s for (p, q) in Pk.values())
    check("All coefficients of E, L and |w_two|^2 are rational integers", rational)

    check("E vanishes through t^2", all(not E[k] for k in range(3)))
    check("E_3 = 2 Re(gamma) = zeta beta + zeta^-1 beta*",
          E[3] == {(1, 1, 0): ONE, (-1, 0, 1): ONE}, str(E[3]))

    low = [(k, m) for k in range(ORDER + 1) for m in N[k] if m[1] + m[2] < 2]
    check("Lemma 1: E - L has no term of degree < 2 in (beta, beta*) through t^11", not low,
          f"{len(low)} offending monomials")

    check("N_4 = 3 beta beta*", N[4] == {(0, 1, 1): (3, 0)}, str(N[4]))

    # N_5 against K_5: N_5 = |beta|^2 K_5 for zeta = e^{i theta}, gamma = zeta beta = |beta| e^{i phi_b}
    rng = random.Random(5)
    err = 0.0
    for _ in range(200):
        th = rng.uniform(-pi, pi)
        phb = rng.uniform(-pi, pi)
        r = rng.uniform(0, 1)
        zeta = cmath.exp(1j * th)
        beta = r * cmath.exp(1j * (phb - th))
        K5 = -6 * cos(2 * phb - th) - 18 * cos(th) - 24 * r * cos(phb) - 4 * r * cos(3 * phb)
        val = evaluate(N[5], zeta, beta)
        err = max(err, abs(val - r * r * K5))
    check("N_5 = |beta|^2 K_5 (200 random points)", err < 1e-9, f"max error {err:.2e}")

    A = [asum(N[n]) for n in range(4, ORDER + 1)]
    A_doc = [3, 52, 438, 3240, 23319, 165760, 1171898, 8289688]
    check("A_4..A_11 equal PHASE_ORDER's stated values", A == A_doc, f"computed {A}")
    print("    ratios A_{n+1}/A_n:", [round(A[i + 1] / A[i], 3) for i in range(len(A) - 1)])

    check("|w_two|^2 = t^2 + O(t^3)", not w2sq[0] and not w2sq[1] and w2sq[2] == {(0, 0, 0): ONE},
          str(w2sq[2]))
    B = [asum(w2sq[n]) for n in range(3, ORDER + 1)]
    B_doc = [6, 21, 94, 418, 2012, 10507, 63618, 405882, 2595844]
    check("B_3..B_11 equal Lemma 2's stated values", B == B_doc, f"computed {B}")

    # REDUCED_NEUTRAL (|beta| <= 2): coefficient sums weighted by 2^(deg-2) and 2^deg,
    # deg = total degree in (beta, beta*).
    def wsum(Pk, shift):
        tot = 0
        for (a, b, c), (p, q) in Pk.items():
            assert q == 0
            tot += abs(p) * 2 ** (b + c + shift)
        return tot
    A2 = [wsum(N[n], -2) for n in range(4, ORDER + 1)]
    A2_doc = [3, 80, 819, 7512, 75276, 776924, 7970347, 82462232]
    check("REDUCED_NEUTRAL A_4..A_11 (weights 2^(deg-2))", A2 == A2_doc, f"computed {A2}")
    B2 = [wsum(w2sq[n], 0) for n in range(3, ORDER + 1)]
    B2_doc = [10, 41, 294, 1822, 13908, 108805, 964166, 8403186, 73360092]
    check("REDUCED_NEUTRAL B_3..B_11 (weights 2^deg)", B2 == B2_doc, f"computed {B2}")

    # Mutation control: drop zeta from c = zeta beta S. The comparison must notice.
    m1, _, _ = solve_vertex((1, 0, 0), czeta=False)
    m2, _, _ = solve_vertex((1, 1, 0), czeta=False)
    Nm = sadd(sadd(m1, m2, -1), L, -1)
    lowm = sum(1 for k in range(ORDER + 1) for m in Nm[k] if m[1] + m[2] < 2)
    Am = [sum(abs(p) + abs(q) for (p, q) in Nm[n].values()) for n in range(4, ORDER + 1)]
    check("Mutation control (c = beta S) breaks Lemma 1 and the A_n", lowm > 0 and Am != A_doc,
          f"{lowm} low-degree monomials; A_4..A_6 = {Am[:3]}")

    # Floating-point cross-check of the series against a direct fixed-point solve.
    worst = 0.0
    om = cmath.exp(2j * pi / 3)
    u = [1, om, om * om]
    def direct(e, t, zeta, beta):
        y = [1 + 0j] * 3
        for _ in range(400):
            S = sum(e[j] * t * u[j] / y[j].conjugate() for j in range(3))
            c = zeta * beta * S
            y = [1 + c * u[i].conjugate() + zeta * e[i] * t / y[i].conjugate() for i in range(3)]
        w = sum(u[i] ** 2 * y[i] for i in range(3))
        return abs(w) ** 2
    for _ in range(40):
        th = rng.uniform(-pi, pi)
        zeta = cmath.exp(1j * th)
        beta = rng.uniform(0.2, 1) * cmath.exp(1j * rng.uniform(-pi, pi))
        t = rng.choice([-1, 1]) * rng.uniform(0.005, 0.0141)
        e_direct = direct((1, 0, 0), t, zeta, beta) - direct((1, 1, 0), t, zeta, beta)
        e_series = sum((evaluate(E[k], zeta, beta) * t ** k).real for k in range(ORDER + 1))
        scale = max(abs(beta) ** 2 * t ** 4, 1e-30)
        worst = max(worst, abs(e_direct - e_series) / scale)
    check("Series E matches direct solves (40 random lines, |t| <= q)", worst < 1e-5,
          f"max |error| / (|beta|^2 t^4) = {worst:.2e}")

    # Part 2: root location (exact rationals). RETURN_PATH section 2 / PHASE_ORDER (a):
    # z = u + zeta A h, h_i = t_i / conj(z_i), A = I + beta 1 1^T, |beta| <= 1, |t_i| <= q.
    # Row sums of |A| are at most 1 + 3|beta|; voltage-acceptable roots have |z_i| >= 200/240.
    from fractions import Fraction as F
    q = F(141, 10000)
    rowsum = 1 + 3 * 1
    acc = F(240, 200) * rowsum * q
    check("Every voltage-acceptable root lies within 0.07 of u (|beta| <= 1)", acc <= F(7, 100),
          f"1.2 q (1 + 3|beta|) = {float(acc):.5f}")
    r = F(7, 100)
    phi_r = rowsum * q / (1 - r)
    lip = rowsum * q / (1 - r) ** 2
    check("The 0.07 ball maps into itself and contracts below 0.066",
          phi_r <= r and lip < F(66, 1000), f"image {float(phi_r):.5f}, Lipschitz {float(lip):.5f}")
    # Lemma A (real t): |sum t_i u_i|^2 = sum t_i^2 - sum_{i<l} t_i t_l, maximised at a vertex.
    from itertools import product
    vmax = max(sum(x * x for x in v) - (v[0] * v[1] + v[0] * v[2] + v[1] * v[2])
               for v in product((-q, 0, q), repeat=3))
    check("Lemma A: |sum t_i u_i| <= 2q on the box (vertex values)", vmax == 4 * q * q)
    def phi_A(r, qq, b):
        return qq / (1 - r) + b * (2 * qq + 3 * qq * r / (1 - r))
    r2 = F(4655, 100000)
    check("RETURN_PATH's sharper radius 0.04655 is self-mapped (Lemma A form, |beta| = 1)",
          phi_A(r2, q, 1) <= r2, f"phi = {float(phi_A(r2, q, 1)):.6f}")
    check("PHASE_ORDER polydisc: 0.07 < 0.3 and q < T = 0.069", F(7, 100) < F(3, 10) and q < F(69, 1000))
    # REDUCED_NEUTRAL Proposition 1: |beta| <= 2, q = 0.0145.
    qR = F(145, 10000)
    rR = F(816, 10000)
    p1 = phi_A(rR, qR, 2)
    l1 = 7 * qR / (1 - rR) ** 2
    accR = F(240, 200) * 7 * qR
    p2 = phi_A(accR, qR, 2)
    l2 = 7 * qR / (1 - accR) ** 2
    check("REDUCED_NEUTRAL Prop. 1: phi(0.0816) <= 0.0816, Lipschitz < 1",
          p1 <= rR and l1 < 1, f"phi {float(p1):.5f}, Lipschitz {float(l1):.4f}")
    check("REDUCED_NEUTRAL Prop. 1: acceptable roots within 0.1218; one root there",
          accR <= F(1218, 10000) and p2 <= accR and l2 < 1,
          f"radius {float(accR):.5f}, phi {float(p2):.5f}, Lipschitz {float(l2):.4f}")

    # Part 3: SIGNED_NEUTRAL section 2. D_2(tau) = Phi(tau) - Phi(-tau), Phi = w w*.
    ORDER = 15
    Phi, _, _ = solve_vertex((1, -1, -1))
    c = [padd(Phi[k], {m: ((-1) ** k * p, (-1) ** k * qq) for m, (p, qq) in Phi[k].items()}, -1)
         for k in range(ORDER + 1)]
    check("SN: c_n rational, zero for even n, degree >= 1 in (beta, beta~) through tau^15",
          all(qq == 0 for Pk in c for (p, qq) in Pk.values()) and all(not c[k] for k in range(0, 16, 2))
          and all(b + cc >= 1 for Pk in c for (a, b, cc) in Pk))
    G, Gb, Z, Zb, g2 = (1, 1, 0), (-1, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 1)
    def mono(*ks):
        return tuple(sum(k[i] for k in ks) for i in range(3))
    def poly(*terms):
        R = {}
        for coef, key in terms:
            R = padd(R, {key: (coef, 0)})
        return R
    check("SN: c_3 = 8 (gamma + conj gamma)", c[3] == poly((8, G), (8, Gb)))
    c5 = poly((8, G), (8, Gb), (-24, mono(Zb, G, G)), (-24, mono(Z, Gb, Gb)),
              (-16, mono(Zb, Zb, G)), (-16, mono(Z, Z, Gb)), (24, mono(Z, Z, G)), (24, mono(Zb, Zb, Gb)),
              (-48, mono(g2, Z)), (-48, mono(g2, Zb)), (-96, mono(g2, G)), (-96, mono(g2, Gb)),
              (-64, mono(G, G, G)), (-64, mono(Gb, Gb, Gb)))
    check("SN: c_5 equals the stated closed form (polynomial identity)", c[5] == c5)
    def Cn(Pk, rho):
        return sum((abs(p) + abs(qq)) * rho ** (b + cc - 1) for (a, b, cc), (p, qq) in Pk.items())
    table = {F(1): [16, 560, 35744, 2560016, 193144640, 15207519488, 1237820834432],
             F(3, 2): [16, 1032, 95312, 11448480, 1441232322, 192673390340, 26614397817469],
             F(2): [16, 1664, 205664, 38402912, 7209001376, 1470480830816, 307982551515680]}
    ok, worst = True, ""
    exact = {}
    for rho, row in table.items():
        vals = [Cn(c[n], rho) for n in (3, 5, 7, 9, 11, 13, 15)]
        exact[rho] = vals
        for n, v, stated in zip((3, 5, 7, 9, 11, 13, 15), vals, row):
            # stated values are exact or rounded up (rho = 3/2)
            if not (stated >= v and stated - v < 1):
                ok, worst = False, f"rho={rho} C_{n}: computed {v}, stated {stated}"
    check("SN: C_3..C_15 table (exact, or rounded up within 1)", ok, worst)
    R, qS = F(46, 100), F(145, 10000)
    Tv = {F(1): F(62, 1000), F(3, 2): F(45, 1000), F(2): F(353, 10000)}
    stated_eps = {F(1): F(1003, 10 ** 7), F(3, 2): F(2757, 10 ** 7), F(2): F(7635, 10 ** 7)}
    for rho in table:
        T = Tv[rho]
        img, lip = (1 + 3 * rho) * T / (1 - R), (1 + 3 * rho) * T / (1 - R) ** 2
        Mw = T * (2 + 3 * R / (1 - R))
        x = qS / T
        tail = (2 * Mw ** 2 / rho) * x ** 17 / (1 - x ** 2) / (16 * qS ** 3)
        eps = sum(cn * qS ** n for cn, n in zip(exact[rho][2:], (7, 9, 11, 13, 15))) / (16 * qS ** 3) + tail
        check(f"SN rho={rho}: polydisc image < R, Lipschitz < 0.86, epsilon_7(q) rounds to stated",
              img < R and lip < F(86, 100) and abs(eps - stated_eps[rho]) <= F(5, 10 ** 8),
              f"image {float(img):.5f}, Lipschitz {float(lip):.5f}, eps7 {float(eps):.6e}"
              f" (stated {float(stated_eps[rho]):.4e}, {'below' if stated_eps[rho] < eps else 'above'} exact),"
              f" tail {float(tail):.3e}")

    print(f"{sum(checks)}/{len(checks)} checks pass in {time.time() - t0:.1f} s")
    return 0 if all(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
