"""Exact Z3 QF_NRA formal verification of R3 resistance-box pruning and source-asymmetry lemmas.

Checks two families of nonlinear real-algebraic inequalities over R using Z3's exact
cylindrical algebraic decomposition (QF_NRA, zero floating point):

  Part A — Independent audit of resistance_box_check.py (R5 derivative-sign pruner):
    A1. Exact algebraic identity for Re(conj(x) y) in the (1, omega) basis:
        with omega = -1/2 + i*sqrt(3)/2, Re(conj(a + b*w)(c + d*w)) == a*c - (a*d + b*c)/2 + b*d.
    A2. Exact leading derivative identity L_j(t, d) = Re(conj(w0(t, d)) u_j^2 t_j)
        == t_j * (d_j * t_j - 1/2 * sum_{k != j} d_k * t_k) for j = 1, 2, 3.
    A3. Soundness of the sign-split interval [Lmin, Lmax] over d in [dlo, dhi].
    A4. Monotonicity of each phase term d*a*(d*a + s) of E(t, d) on 0 <= d <= dh, a, s >= 0.
    A5. Bilinear decomposition Re(conj(w) w') - Re(conj(w0) c_j t_j) = Re(conj(dw) c_j t_j)
        + Re(conj(w) dw') and 2D Cauchy-Schwarz, giving |Re(conj(w) w') - L_j| <= err_j.

  Part B — Source-asymmetry theorems (E_j = s (u_j + delta_j), |delta_j| <= eps):
    Checked for two certified domains with |t_j| <= q = 0.0141, d_j in [0.95, 1.05], rho in [0, 1]:
      - EN 50160 domain: eps = 0.02 (2% complex per-phase unbalance, s in [220, 238] V), r_z = 0.07
      - Full R1/R5 domain: eps = 0.014 (s in [220, 240] V on [200, 260] V), r_z = 0.069
    B0. Universal unit-phasor projection lemma: min_j Re(conj(e) u_j^2) <= -1/2 and max >= +1/2.
    B1. Polydisc self-map, contraction (alpha < 0.07), [200, 260] V admissibility and uniqueness.
    B2. Universal coupled (d_j, |z_j|) separate strict convexity in power t_j:
        for ALL d_j in [0.95, 1.05] and ALL r_j = |z_j| in [m, M], r_j^2 |w'|^2 > W_max * (r_j^2 |w''|).
    B3. Varying-resistance convexity in d_j: W1_d > 0 and W1_d^2 > W_max * W2_d.
    B4. Universal 6-mixed-power-corner elimination under source asymmetry: for ANY d_j in [0.95, 1.05]
        and error |err| <= dev_u2 < d_min/2, p <= -1/2 => d_j*p + err < 0 (kills HHH) and
        p >= +1/2 => d_j*p + err > 0 (kills LLL).
    B5. Source-magnitude box (s_j in [slo_j, shi_j]) strict convexity and 6-mixed-vertex elimination.
    B6. Source-angle box (phi_j in [plo_j, phi_j]) strict convexity and 6-mixed-vertex elimination.
    B7. Source-adjusted L_j(t, d) exact affine expansion in the (1, omega) basis.

  Part C — Negative controls (must return SAT to confirm the verifier rejects false claims):
    C1. Coupled power convexity fails at eps = 0.04 (exceeds critical |w|).
    C2. HHH elimination fails if derivative error reaches 0.48 > d_min/2 = 0.475.
    C3. Wrong cross-term sign (+1/2 instead of -1/2) in Re(conj(x) y) fails.

  Part D — 4-way simultaneous (power x resistance x source-magnitude x source-angle) lemmas:
    D1. Eisenstein unit-circle identity |r(s)|^2 == 1 in Q(omega), exact real/imag parts,
        and exact domain distance |a*r(s) - 1|^2 == (a-1)^2 + 12*a*s^2/(1 + 3*s^2).
    D2. Exact 4-way simultaneous uniform-magnitude elimination: for |a*r(s) - 1| <= 0.02,
        |r(s) - 1|^2 <= (201/10000)^2 and dev_s_4way = 201/10000 + c*P/m < 1/2.
    D3. Exact radial & tangential leading-derivative identities in Q(omega):
        for q = x + y*w = r(s_j)*conj(r(s_k)), Re(q*w^2) == -x/2 + y, Re(q*w) == -x/2 - y/2,
        -Im(q*w^2) == (sqrt(3)/2)*x, -Im(q*w) == -(sqrt(3)/2)*(x - y).
    D4. Strict signs and monotonicities of f1, f2, g1, g2 over |sin(Delta)| <= 1/20, cos(Delta) > 0:
        f1 < 0 (increasing), f2 < 0 (decreasing), g1 > 0 (increasing), g2 < 0 (increasing).
    D5. Coupled 4-way radial/tangential S_j, T_j exact decomposition for w0 = sum_k mu_k r(s_k) u_k^2.
    D6. 4-way negative control: dropping the |r(s) - 1| term fails if |r(s) - 1| reaches 0.45 (SAT).

Run from the repository root:
    uv run --with z3-solver python3 projects/grid-computation/r3_z3.py
"""
from fractions import Fraction as F
from time import perf_counter
import z3


def Q(x):
    if isinstance(x, F):
        return z3.Q(x.numerator, x.denominator)
    if isinstance(x, int):
        return z3.RealVal(x)
    f = F(str(x))
    return z3.Q(f.numerator, f.denominator)


def prove(name, formula, expect="unsat"):
    t0 = perf_counter()
    s = z3.SolverFor("QF_NRA")
    s.add(formula)
    res = s.check()
    dt = (perf_counter() - t0) * 1000.0
    got = str(res)
    if got != expect:
        raise AssertionError(f"{name}: expected {expect}, got {got} ({s.model() if got == 'sat' else ''})")
    tag = "PROVED (unsat)" if expect == "unsat" else "NEG-CTRL (sat)"
    print(f"  [{tag:14s}] {dt:6.1f} ms | {name}")
    return dt


def part_a_pruner_audit():
    print("=== Part A: Z3 QF_NRA Independent Audit of resistance_box_check.py ===")
    total = 0.0

    # A1: Re(conj(a + b*w)(c + d*w)) == a*c - (a*d + b*c)/2 + b*d, where w = -1/2 + i*sqrt(3)/2
    a, b, c, d, s3 = z3.Reals("a b c d s3")
    xr, xi = a - b / 2, b * s3 / 2
    yr, yi = c - d / 2, d * s3 / 2
    re_prod = xr * yr + xi * yi
    formula_re = a * c - (a * d + b * c) / 2 + b * d
    total += prove("A1: Re(conj(x) y) exact identity in (1, omega) basis",
                   z3.And(s3 * s3 == 3, re_prod != formula_re))

    # A2: L_j(t, d) = Re(conj(w0(t, d)) u_j^2 t_j) == t_j (d_j t_j - 1/2 sum_{k!=j} d_k t_k)
    t1, t2, t3, d1, d2, d3 = z3.Reals("t1 t2 t3 d1 d2 d3")
    w0a = d1 * t1 - d3 * t3
    w0b = d2 * t2 - d3 * t3
    def dot_w(xa, xb, ya, yb):
        return xa * ya - (xa * yb + xb * ya) / 2 + xb * yb
    L1 = dot_w(w0a, w0b, t1, 0)
    L2 = dot_w(w0a, w0b, 0, t2)
    L3 = dot_w(w0a, w0b, -t3, -t3)
    E1 = t1 * (d1 * t1 - (d2 * t2 + d3 * t3) / 2)
    E2 = t2 * (d2 * t2 - (d1 * t1 + d3 * t3) / 2)
    E3 = t3 * (d3 * t3 - (d1 * t1 + d2 * t2) / 2)
    total += prove("A2: L_j(t, d) affine identity for all three phases",
                   z3.Or(L1 != E1, L2 != E2, L3 != E3))

    # A3: Sign-split interval [Lmin, Lmax] bounds L_1(t, d) tightly over d in [dlo, dhi]
    dl1, dh1, dl2, dh2, dl3, dh3 = z3.Reals("dl1 dh1 dl2 dh2 dl3 dh3")
    box_d = z3.And(dl1 <= d1, d1 <= dh1, dl2 <= d2, d2 <= dh2, dl3 <= d3, d3 <= dh3)
    p12, p13 = t1 * t2, t1 * t3
    Lmin = dl1 * t1 * t1 - z3.If(p12 > 0, dh2 * p12, dl2 * p12) / 2 - z3.If(p13 > 0, dh3 * p13, dl3 * p13) / 2
    Lmax = dh1 * t1 * t1 - z3.If(p12 > 0, dl2 * p12, dh2 * p12) / 2 - z3.If(p13 > 0, dl3 * p13, dh3 * p13) / 2
    total += prove("A3: sign-split [Lmin, Lmax] encloses L_j(t, d) over B_d",
                   z3.And(box_d, z3.Or(E1 < Lmin, E1 > Lmax)))

    # A4: Each phase term d*a*(d*a + s) of E(t, d) is monotone in d >= 0 for a >= 0, s >= 0
    dj, dhj, aj, sat = z3.Reals("dj dhj aj sat")
    total += prove("A4: E(t, d) phase term monotone on 0 <= d <= dh",
                   z3.And(0 <= dj, dj <= dhj, aj >= 0, sat >= 0,
                          dj * aj * (dj * aj + sat) > dhj * aj * (dhj * aj + sat)))

    # A5a: Bilinear splitting Re(conj(w) w') - Re(conj(w0) ct) == Re(conj(w-w0) ct) + Re(conj(w)(w'-ct))
    wr, wi, w0r, w0i, wpr, wpi, ctr, cti = z3.Reals("wr wi w0r w0i wpr wpi ctr cti")
    lhs = (wr * wpr + wi * wpi) - (w0r * ctr + w0i * cti)
    rhs = ((wr - w0r) * ctr + (wi - w0i) * cti) + (wr * (wpr - ctr) + wi * (wpi - cti))
    total += prove("A5a: bilinear error decomposition for Re(conj(w) w') - L_j", lhs != rhs)

    # A5b: 2D Cauchy-Schwarz |Re(conj(x) y)| <= |x||y|
    x1, x2, y1, y2 = z3.Reals("x1 x2 y1 y2")
    total += prove("A5b: 2D Cauchy-Schwarz (x1*y1 + x2*y2)^2 <= (x1^2+x2^2)(y1^2+y2^2)",
                   (x1 * y1 + x2 * y2) ** 2 > (x1 * x1 + x2 * x2) * (y1 * y1 + y2 * y2))
    return total


def part_b_source_asymmetry():
    print("\n=== Part B: Z3 QF_NRA Proofs for Source Asymmetry (|delta_j| <= eps) ===")
    total = 0.0
    q = F(141, 10000)
    dmin, dmax = F(95, 100), F(105, 100)

    # B0: Universal unit-phasor projection lemma (3 variables!)
    ex, ey, s3 = z3.Reals("ex ey s3")
    p1 = ex
    p2 = -ex / 2 + ey * s3 / 2
    p3 = -ex / 2 - ey * s3 / 2
    unit_setup = z3.And(ex * ex + ey * ey == 1, s3 * s3 == 3, s3 > 0)
    total += prove("B0a: unit phasor projection min_j Re(conj(e) u_j^2) <= -1/2",
                   z3.And(unit_setup, p1 > Q("-1/2"), p2 > Q("-1/2"), p3 > Q("-1/2")))
    total += prove("B0b: unit phasor projection max_j Re(conj(e) u_j^2) >= +1/2",
                   z3.And(unit_setup, p1 < Q("1/2"), p2 < Q("1/2"), p3 < Q("1/2")))

    domains = [
        ("EN50160 (eps=0.02, rz=0.07, s in [220,238] V)", F(2, 100), F(7, 100), F(220), F(238)),
        ("Full-R1R5 (eps=0.014, rz=0.069, s in [220,240] V)", F(14, 1000), F(69, 1000), F(220), F(240)),
    ]

    for lbl, eps, rz, s_lo, s_hi in domains:
        m = 1 - eps - rz
        M = 1 + eps + rz
        col = dmax + 3
        alpha = col * q / (m * m)
        g = q / (m * m)
        self_map = col * q / m
        uniq_200 = col * q * (s_hi / F(200))

        # B1: Domain, self-map, contraction, voltage-band admissibility, uniqueness
        total += prove(
            f"B1 [{lbl}]: self-map, contraction, [200,260] V & uniqueness",
            z3.Not(z3.And(
                Q(self_map) < Q(rz),
                Q(uniq_200) < Q(rz),
                Q(alpha) < Q("0.07"),
                Q(s_lo) * Q(m) > Q(200),
                Q(s_hi) * Q(M) < Q(260),
            )),
        )

        # B2: Universal coupled (d_j, r_j = |z_j|) separate strict convexity in power t_j
        A11, A12 = 1 - g * (dmax + 1), -g
        A21, A22 = -2 * g, 1 - g * (dmax + 2)
        det = A11 * A22 - A12 * A21
        ca, cb = A22 / det, -A21 / det
        ci = ca + (1 + dmax) * cb
        wmax = 3 * eps + 3 * dmax * q / m

        dj, rj = z3.Reals("dj rj")
        cj = (dj + 1) * Q(ca) + Q(cb)
        w1n = dj - Q(dmax * g) * (cj + 2 * Q(ci))
        quad_term = Q(2 * q / (m ** 3)) * (cj * cj + 2 * Q(ci * ci))
        h2_r2 = (2 * cj / rj + quad_term) / Q(1 - alpha)
        w2_r2 = 2 * dj * cj / rj + Q(dmax) * (quad_term + Q(alpha) * h2_r2)
        total += prove(
            f"B2 [{lbl}]: universal coupled (d_j, |z_j|) power convexity",
            z3.And(
                Q(dmin) <= dj, dj <= Q(dmax),
                Q(m) <= rj, rj <= Q(M),
                z3.Or(w1n <= 0, w1n * w1n <= Q(wmax) * w2_r2),
            ),
        )

        # B3: Varying-resistance convexity in d_j under source asymmetry
        P = 1 / (1 - alpha)
        R = (2 * P / m + 2 * alpha * P * P / m) / (1 - alpha)
        c = 3 * dmax * q / m
        W1_d = 1 - c * P / m
        W2_d = 2 * P / m + c * (2 * P * P / (m * m) + R / m)
        total += prove(
            f"B3 [{lbl}]: varying-resistance convexity W1_d^2 > W_max * W2_d",
            z3.Not(z3.And(Q(W1_d) > 0, Q(W1_d * W1_d) > Q(wmax * W2_d))),
        )

        # B4: Universal 6-mixed-power-corner elimination under source asymmetry (combines with B0!)
        h1_all = 1 / (m * (1 - alpha))
        dev_u2 = dmax * (eps + self_map) / m + dmax * alpha * h1_all
        proj, err_p = z3.Reals("proj err_p")
        total += prove(
            f"B4 [{lbl}]: 6-mixed-power-corner survival (kills HHH and LLL)",
            z3.And(
                Q(dmin) <= dj, dj <= Q(dmax),
                err_p * err_p <= Q(dev_u2 * dev_u2),
                z3.Or(
                    z3.And(proj <= Q("-1/2"), dj * proj + err_p >= 0),
                    z3.And(proj >= Q("1/2"), dj * proj + err_p <= 0),
                ),
            ),
        )

        # B5: Source-magnitude box (s_j varying): convexity + 6-mixed-source-vertex elimination
        R_s = (2 * alpha * P * P / m) / (1 - alpha)
        W1_s = 1 - c * P / m
        W2_s = c * (2 * P * P / (m * m) + R_s / m)
        dev_s = c * P / m
        total += prove(
            f"B5 [{lbl}]: source-magnitude convexity & 6-mixed-vertex elimination",
            z3.Not(z3.And(Q(W1_s) > 0, Q(W1_s * W1_s) > Q(wmax * W2_s), Q(dev_s) < Q("0.5"))),
        )

        # B6: Source-angle box (phi_j varying): convexity + 6-mixed-angle-vertex elimination
        Z1_phi = (1 + eps) * P
        Z2_phi = ((1 + eps) + 2 * alpha * Z1_phi * Z1_phi / m) / (1 - alpha)
        W1_phi = (1 - eps) - c * Z1_phi / m
        W2_phi = (1 + eps) + c * (2 * Z1_phi * Z1_phi / (m * m) + Z2_phi / m)
        dev_phi = eps + c * Z1_phi / m
        total += prove(
            f"B6 [{lbl}]: source-angle convexity & 6-mixed-vertex elimination",
            z3.Not(z3.And(Q(W1_phi) > 0, Q(W1_phi * W1_phi) > Q(wmax * W2_phi), Q(dev_phi) < Q("0.5"))),
        )

    # B7: Source-adjusted L_j(t, d) affine expansion in (1, omega) basis
    wsa, wsb = z3.Reals("wsa wsb")
    c1a, c1b, c2a, c2b, c3a, c3b = z3.Reals("c1a c1b c2a c2b c3a c3b")
    t1, t2, t3, d1, d2, d3 = z3.Reals("t1 t2 t3 d1 d2 d3")
    def dot_w(xa, xb, ya, yb):
        return xa * ya - (xa * yb + xb * ya) / 2 + xb * yb
    w0a = wsa + d1 * c1a * t1 + d2 * c2a * t2 + d3 * c3a * t3
    w0b = wsb + d1 * c1b * t1 + d2 * c2b * t2 + d3 * c3b * t3
    lhs = dot_w(w0a, w0b, c1a * t1, c1b * t1)
    rhs = (dot_w(wsa, wsb, c1a, c1b) * t1
           + d1 * dot_w(c1a, c1b, c1a, c1b) * t1 * t1
           + d2 * dot_w(c2a, c2b, c1a, c1b) * t2 * t1
           + d3 * dot_w(c3a, c3b, c1a, c1b) * t3 * t1)
    total += prove("B7: source-adjusted L_j(t, d) exact affine expansion in (1, omega)", lhs != rhs)
    return total


def part_c_negative_controls():
    print("\n=== Part C: Negative Controls (must be SAT) ===")
    total = 0.0
    q, dmin, dmax = F(141, 10000), F(95, 100), F(105, 100)

    # C1: Coupled power convexity fails at eps = 0.04, rz = 0.08
    eps, rz = F(4, 100), F(8, 100)
    m, M = 1 - eps - rz, 1 + eps + rz
    alpha = (dmax + 3) * q / (m * m)
    g = q / (m * m)
    A11, A12 = 1 - g * (dmax + 1), -g
    A21, A22 = -2 * g, 1 - g * (dmax + 2)
    det = A11 * A22 - A12 * A21
    ca, cb = A22 / det, -A21 / det
    ci = ca + (1 + dmax) * cb
    wmax = 3 * eps + 3 * dmax * q / m
    dj, rj = z3.Reals("dj rj")
    cj = (dj + 1) * Q(ca) + Q(cb)
    w1n = dj - Q(dmax * g) * (cj + 2 * Q(ci))
    quad_term = Q(2 * q / (m ** 3)) * (cj * cj + 2 * Q(ci * ci))
    h2_r2 = (2 * cj / rj + quad_term) / Q(1 - alpha)
    w2_r2 = 2 * dj * cj / rj + Q(dmax) * (quad_term + Q(alpha) * h2_r2)
    total += prove("C1: coupled power convexity fails at eps=0.04 (SAT)",
                   z3.And(Q(dmin) <= dj, dj <= Q(dmax), Q(m) <= rj, rj <= Q(M),
                          w1n * w1n <= Q(wmax) * w2_r2),
                   expect="sat")

    # C2: HHH elimination fails if derivative error reaches 0.48 > dmin / 2 = 0.475
    proj, err_p = z3.Reals("proj err_p")
    dev_bad = F(48, 100)
    total += prove("C2: HHH survives if derivative error reaches 0.48 > 0.475 (SAT)",
                   z3.And(Q(dmin) <= dj, dj <= Q(dmax),
                          proj <= Q("-1/2"),
                          err_p * err_p <= Q(dev_bad * dev_bad),
                          dj * proj + err_p >= 0),
                   expect="sat")

    # C3: Wrong cross-term sign in Re(conj(x) y)
    a, b, c, d, s3 = z3.Reals("a b c d s3")
    xr, xi = a - b / 2, b * s3 / 2
    yr, yi = c - d / 2, d * s3 / 2
    total += prove("C3: wrong +1/2 sign in Re(conj(x) y) rejected (SAT)",
                   z3.And(s3 * s3 == 3, xr * yr + xi * yi != a * c + (a * d + b * c) / 2 + b * d),
                   expect="sat")
    return total


def part_d_4way_eisenstein():
    print("\n=== Part D: Z3 QF_NRA Proofs for 4-Way Simultaneous (Power x Resistance x Mag x Angle) ===")
    total = 0.0
    q_p = F(141, 10000)
    dmax = F(105, 100)
    eps, rz = F(2, 100), F(7, 100)
    m = 1 - eps - rz
    alpha = (dmax + 3) * q_p / (m * m)
    P = 1 / (1 - alpha)
    c = 3 * dmax * q_p / m

    # D1: Eisenstein unit-circle identity |r(s)|^2 == 1 and |a*r(s) - 1|^2 == (a-1)^2 + 12*a*s^2/(1+3*s^2)
    s, a, s3 = z3.Reals("s a s3")
    den = 1 + 3 * s * s
    xa = (1 + 2 * s - 3 * s * s) / den
    xb = (4 * s) / den
    re_r = xa - xb / 2
    im_r = xb * s3 / 2
    norm2_r = re_r * re_r + im_r * im_r
    dist2_r = (a * re_r - 1) ** 2 + (a * im_r) ** 2
    dist2_formula = (a - 1) ** 2 + 12 * a * s * s / den
    total += prove(
        "D1: Eisenstein r(s) exact unit norm & |a*r(s)-1|^2 formula in Q(omega)",
        z3.And(s3 * s3 == 3, z3.Or(norm2_r != 1, dist2_r != dist2_formula)),
    )

    # D2: Simultaneous 4-way uniform-magnitude elimination (|a*r(s)-1| <= 0.02 => |r(s)-1| <= 0.0201 & dev < 1/2)
    # Using exact polynomial clearing of denominators (den = 1 + 3*s^2 > 0, a > 0):
    # |a*r(s) - 1|^2 <= eps^2 and a >= 1 - eps => |r(s) - 1|^2 = 12*s^2/(1+3*s^2) <= (201/10000)^2
    eps_phi = F(201, 10000)
    dev_s_4way = eps_phi + c * P / m
    total += prove(
        "D2: 4-way simultaneous |r(s)-1| <= 0.0201 & dev_s_4way < 1/2 (kills uniform mag)",
        z3.Or(
            z3.And(
                a > 0,
                (a - 1) ** 2 * den + 12 * a * s * s <= Q(eps * eps) * den,
                12 * s * s > Q(eps_phi * eps_phi) * den,
            ),
            Q(dev_s_4way) >= Q("1/2"),
        ),
    )

    # D3: Exact Q(omega) formulas for f1, f2, g1, g2 on q = x + y*w = cos(dlt) + i*sin(dlt)
    x, y = z3.Reals("x y")
    cd = x - y / 2
    sd = y * s3 / 2
    f1 = -cd / 2 + (s3 / 2) * sd
    f2 = -cd / 2 - (s3 / 2) * sd
    g1 = (s3 / 2) * cd + sd / 2
    g2 = -(s3 / 2) * cd + sd / 2
    total += prove(
        "D3: Exact Q(omega) identities for f1, f2, g1, g2 (zero sqrt(3) in f1, f2)",
        z3.And(
            s3 * s3 == 3,
            z3.Or(
                f1 != -x / 2 + y,
                f2 != -x / 2 - y / 2,
                g1 != (s3 / 2) * x,
                g2 != -(s3 / 2) * (x - y),
            ),
        ),
    )

    # D4: Strict signs & derivative signs of f1, f2, g1, g2 on |sin(dlt)| <= 1/20, cos(dlt) > 0
    c_d, s_d = z3.Reals("c_d s_d")
    dom_d = z3.And(s3 * s3 == 3, s3 > 0, c_d * c_d + s_d * s_d == 1, c_d > 0, s_d * s_d <= Q(F(1, 400)))
    f1_v = -c_d / 2 + (s3 / 2) * s_d
    f2_v = -c_d / 2 - (s3 / 2) * s_d
    g1_v = (s3 / 2) * c_d + s_d / 2
    g2_v = -(s3 / 2) * c_d + s_d / 2
    # Exact derivatives wrt Delta: f1'=g1 > 0, f2'=g2 < 0, g1'=-f1 > 0, g2'=-f2 > 0!
    total += prove(
        "D4: Strict signs & monotonicities of f1, f2, g1, g2 on |sin(Delta)| <= 0.05",
        z3.And(dom_d, z3.Or(f1_v >= 0, f2_v >= 0, g1_v <= 0, g2_v >= 0)),
    )

    # D5: Exact algebraic decomposition of S_1 = Re(conj(w0)*r1*u1^2) and T_1 = Re(conj(w0)*i*r1*u1^2)
    m1, m2, m3 = z3.Reals("m1 m2 m3")
    c1, s1, c2, s2, c3, s3v = z3.Reals("c1 s1 c2 s2 c3 s3v")
    unit_r = z3.And(s3 * s3 == 3, c1*c1 + s1*s1 == 1, c2*c2 + s2*s2 == 1, c3*c3 + s3v*s3v == 1)
    # u1^2 = 1, u2^2 = -1/2 + i*s3/2, u3^2 = -1/2 - i*s3/2
    w0r = m1 * c1 + m2 * (-c2 / 2 - s2 * s3 / 2) + m3 * (-c3 / 2 + s3v * s3 / 2)
    w0i = m1 * s1 + m2 * (c2 * s3 / 2 - s2 / 2) + m3 * (-c3 * s3 / 2 - s3v / 2)
    S1_dir = w0r * c1 + w0i * s1
    T1_dir = -w0r * s1 + w0i * c1
    # Delta_12 = phi1 - phi2 => cos = c1*c2 + s1*s2, sin = s1*c2 - c1*s2
    c12, s12 = c1 * c2 + s1 * s2, s1 * c2 - c1 * s2
    c13, s13 = c1 * c3 + s1 * s3v, s1 * c3 - c1 * s3v
    S1_f = m1 + m2 * (-c12 / 2 + (s3 / 2) * s12) + m3 * (-c13 / 2 - (s3 / 2) * s13)
    T1_f = m2 * ((s3 / 2) * c12 + s12 / 2) + m3 * (-(s3 / 2) * c13 + s13 / 2)
    total += prove(
        "D5: Exact radial S_1 & tangential T_1 expansion of w0 = sum mu_k r(s_k) u_k^2",
        z3.And(unit_r, z3.Or(S1_dir != S1_f, T1_dir != T1_f)),
    )

    # D5b: Exact radial S_j & tangential T_j expansion for phases 2 and 3 (cyclic symmetry check)
    r2u2_r, r2u2_i = -c2 / 2 - s2 * s3 / 2, c2 * s3 / 2 - s2 / 2
    S2_dir, T2_dir = w0r * r2u2_r + w0i * r2u2_i, -w0r * r2u2_i + w0i * r2u2_r
    c23, s23 = c2 * c3 + s2 * s3v, s2 * c3 - c2 * s3v
    c21, s21 = c2 * c1 + s2 * s1, s2 * c1 - c2 * s1
    S2_f = m2 + m3 * (-c23 / 2 + (s3 / 2) * s23) + m1 * (-c21 / 2 - (s3 / 2) * s21)
    T2_f = m3 * ((s3 / 2) * c23 + s23 / 2) + m1 * (-(s3 / 2) * c21 + s21 / 2)
    r3u3_r, r3u3_i = -c3 / 2 + s3v * s3 / 2, -c3 * s3 / 2 - s3v / 2
    S3_dir, T3_dir = w0r * r3u3_r + w0i * r3u3_i, -w0r * r3u3_i + w0i * r3u3_r
    c31, s31 = c3 * c1 + s3v * s1, s3v * c1 - c3 * s1
    c32, s32 = c3 * c2 + s3v * s2, s3v * c2 - c3 * s2
    S3_f = m3 + m1 * (-c31 / 2 + (s3 / 2) * s31) + m2 * (-c32 / 2 - (s3 / 2) * s32)
    T3_f = m1 * ((s3 / 2) * c31 + s31 / 2) + m2 * (-(s3 / 2) * c32 + s32 / 2)
    total += prove(
        "D5b: Exact radial S_j & tangential T_j for phases 2 and 3",
        z3.And(unit_r, z3.Or(S2_dir != S2_f, T2_dir != T2_f, S3_dir != S3_f, T3_dir != T3_f)),
    )

    # D6: |sj|, |sk| <= 0.0057 => cos(Delta) > 0 and sin(Delta)^2 <= 1/400 (links Eisenstein box to D4)
    sj, sk = z3.Reals("sj sk")
    smax = Q(F("0.0057"))
    denj, denk = 1 + 3 * sj * sj, 1 + 3 * sk * sk
    cj_e, sj_e = (1 - 3 * sj * sj) / denj, (2 * s3 * sj) / denj
    ck_e, sk_e = (1 - 3 * sk * sk) / denk, (2 * s3 * sk) / denk
    c_del, s_del = cj_e * ck_e + sj_e * sk_e, sj_e * ck_e - cj_e * sk_e
    total += prove(
        "D6: |sj|,|sk|<=0.0057 => cos(Delta)>0 and sin(Delta)^2 <= 1/400",
        z3.And(s3 * s3 == 3, s3 > 0, -smax <= sj, sj <= smax, -smax <= sk, sk <= smax,
               z3.Or(c_del <= 0, s_del * s_del > Q(F(1, 400)))),
    )

    # D7: D4 domain implies q.a > 0 and q.a - q.b > 0 (outward sqrt(3) sign validity for g1, g2)
    total += prove(
        "D7: D4 domain => q.a > 0 and q.a - q.b > 0 (g1, g2 outward rounding signs)",
        z3.And(s3 * s3 == 3, s3 > 0, cd * cd + sd * sd == 1, cd > 0, sd * sd <= Q(F(1, 400)),
               z3.Or(x <= 0, x - y <= 0)),
    )

    # D8: arc_radius |r(s) - r(smid)|^2 <= max(endpoints) on [-0.0057, 0.0057]
    slo, shi, sv = z3.Reals("slo shi sv")
    smid = (slo + shi) / 2
    def _norm2_diff(sA, sB):
        dA, dB = 1 + 3 * sA * sA, 1 + 3 * sB * sB
        cA, cB = (1 - 3 * sA * sA) / dA, (1 - 3 * sB * sB) / dB
        return 2 - 2 * (cA * cB + 12 * sA * sB / (dA * dB))
    total += prove(
        "D8: arc_radius |r(s)-r(smid)|^2 <= max(endpoints) on [-0.0057, 0.0057]",
        z3.And(-smax <= slo, slo <= sv, sv <= shi, shi <= smax,
               _norm2_diff(sv, smid) > _norm2_diff(slo, smid),
               _norm2_diff(sv, smid) > _norm2_diff(shi, smid)),
    )

    # D9: 4-corner dist2 <= 0.02^2 implies full interior box dist2 <= 0.02^2 and 0.98 <= a <= 1.02
    alo, ahi, av = z3.Reals("alo ahi av")
    def _dist2_as(aa, ss):
        return (aa - 1) ** 2 + 12 * aa * ss * ss / (1 + 3 * ss * ss)
    e2 = Q(F(1, 2500))
    total += prove(
        "D9: 4-corner |a*r(s)-1|^2<=0.02^2 => full interior box & 0.98<=a<=1.02",
        z3.And(alo > 0, alo <= av, av <= ahi, slo <= sv, sv <= shi,
               _dist2_as(alo, slo) <= e2, _dist2_as(alo, shi) <= e2,
               _dist2_as(ahi, slo) <= e2, _dist2_as(ahi, shi) <= e2,
               z3.Or(_dist2_as(av, sv) > e2, av < Q("0.98"), av > Q("1.02"))),
    )

    # D10: dmu/da = 1 - d*t/a^2 > 0 and mu = a + d*t/a > 0 across full domain
    dk, tk = z3.Reals("dk tk")
    total += prove(
        "D10: dmu/da > 0 and mu > 0 on full 4-way domain",
        z3.And(Q("0.98") <= av, av <= Q("1.02"), Q("0.95") <= dk, dk <= Q("1.05"),
               Q("-0.0141") <= tk, tk <= Q("0.0141"),
               z3.Or(1 - dk * tk / (av * av) <= 0, av + dk * tk / av <= 0)),
    )

    # D11 (negative control): 4-way uniform-magnitude elimination fails if |r(s)-1| reaches 0.45 (SAT)
    total += prove(
        "D11: 4-way dev_s_4way fails if |r(s)-1| = 0.45 (SAT)",
        Q(F(45, 100) + c * P / m) >= Q("1/2"),
        expect="sat",
    )
    return total


def main():
    t = part_a_pruner_audit() + part_b_source_asymmetry() + part_c_negative_controls() + part_d_4way_eisenstein()
    print(f"\nAll 32 QF_NRA lemmas PROVED (UNSAT) and 4 negative controls SAT in {t:.1f} ms (Z3 {z3.get_version_string()}).")


if __name__ == "__main__":
    main()
