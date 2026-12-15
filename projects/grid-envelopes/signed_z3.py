"""Formal Z3 (QF_NRA) verification of the R1, SIGNED, FRONTIER, and UNEQUAL algebraic reductions.

Uses Z3's exact nonlinear real arithmetic solver (NLSAT over real closed fields) to prove UNSAT
for the negation of every real-algebraic lemma in:
  * THEOREM.md §§2-4 (existence/contraction polydisc, voltage bounds, §3 separate strict
    convexity |w'|^2 - |w||w''| > 0 for the corner reduction, §4 one-direction key identity);
  * SIGNED.md (existence/range/signs of (a, v, x, w), strict monotonicity (1/t) dw/dx > 0 over
    the entire continuous box [-0.05, 0.05] x [-0.02, 0.02]^2, exact rho=0 tie w(0,+p)=-w(0,-p)>2p,
    quartic endpoint signs & converse physical-branch reconstruction, parameter monotonicity);
  * FRONTIER.md (R10 separated-shift bounds, fraction comparison |w+|-|w-| > rho(h-l)^2/3,
    and upper-endpoint monotonicity dl/db > 0, dh*/db > 0, h* > l);
  * UNEQUAL.md (R5 power-vertex and resistance-vertex convexity inequalities).

Also runs negative controls (relaxed hypotheses that Z3 must refute as SAT) to guard against
vacuous constraints. Standard analysis theorems (Banach contraction, real implicit function
theorem, and complex-to-real norm inequalities) remain the stated bridge in THEOREM.md.

Run from the repository root (requires z3-solver; takes < 2 seconds):
    python3 projects/grid-envelopes/signed_z3.py
  or:
    uv run --with z3-solver python3 projects/grid-envelopes/signed_z3.py
"""
import time
import z3


def prove_unsat(name, constraints, timeout_ms=10000):
    s = z3.SolverFor("QF_NRA")
    s.set("timeout", timeout_ms)
    for c in constraints:
        s.add(c)
    t0 = time.perf_counter()
    res = s.check()
    dt = (time.perf_counter() - t0) * 1000
    print(f"  [PROVED unsat] ({dt:6.1f} ms) {name}")
    if res != z3.unsat:
        raise AssertionError(f"Expected unsat for '{name}', got {res}")
    return dt


def expect_sat(name, constraints, timeout_ms=10000):
    s = z3.SolverFor("QF_NRA")
    s.set("timeout", timeout_ms)
    for c in constraints:
        s.add(c)
    t0 = time.perf_counter()
    res = s.check()
    dt = (time.perf_counter() - t0) * 1000
    print(f"  [CONTROL sat ] ({dt:6.1f} ms) {name}")
    if res != z3.sat:
        raise AssertionError(f"Negative control '{name}' failed: expected sat, got {res}")
    return dt


def main():
    print(f"Z3 version: {z3.get_version_string()}")
    Q = z3.Q(141, 10000)
    D = z3.Q(7, 100)
    M = z3.Q(93, 100)
    ZMAX = z3.Q(107, 100)
    ALPHA = 4 * Q / (M * M)
    total_ms = 0.0
    proved = 0

    def check(name, constraints):
        nonlocal total_ms, proved
        total_ms += prove_unsat(name, constraints)
        proved += 1

    print("\n1. THEOREM.md §§2-4 (polydisc, corner reduction, one-direction identity)")
    s_v, z1, rho = z3.Reals("s_v z1 rho")
    check("§2 self-map image radius 4q/0.93 < 0.07", [4 * Q / M >= D])
    check("§2 contraction factor alpha = 4q/0.93^2 < 0.066", [ALPHA >= z3.Q(66, 1000)])
    check("§2 voltage band 200 < s|z| < 260 on [220,240] x [0.93,1.07]",
          [s_v >= 220, s_v <= 240, z1 >= M, z1 <= ZMAX, z3.Or(s_v * z1 <= 200, s_v * z1 >= 260)])
    check("§2 uniqueness: any root with s|z|>=200 maps into |F(z)-u|<0.07",
          [s_v >= 220, s_v <= 240, 4 * Q * (s_v / 200) >= D])

    h1, z1p, wp, h2, w2, wabs = z3.Reals("h1 z1p wp h2 w2 wabs")
    sec3 = [
        z1 >= M, z1 <= ZMAX,
        h1 >= 0, h1 <= 1 / z1 + ALPHA * h1,
        z1p >= 0, z1p <= 2 * h1,
        wp >= 1 / z1 - ALPHA * h1,
        h2 >= 0, h2 <= (2 * z1p / (M ** 2) + 6 * Q * (z1p ** 2) / (M ** 3)) + ALPHA * h2,
        w2 >= 0, w2 <= h2,
        wabs >= 0, wabs <= 3 * Q / M,
    ]
    check("§3 derivative lower bound |w'| > 0.85", sec3 + [wp <= z3.Q(85, 100)])
    check("§3 second derivative upper bound |w''| < 6.4", sec3 + [w2 >= z3.Q(64, 10)])
    check("§3 separate strict convexity |w'|^2 - |w||w''| > 0 (corner reduction)",
          sec3 + [wp ** 2 - wabs * w2 <= 0])

    x4 = z3.Real("x4")
    # §4: 1 + 14 rho x + 6 x + 4 rho^2 x^2 > 0 and f'(x) > 0 for |x| <= 0.016, rho in [0, 1]
    check("§4 one-direction key identity numerator > 0 and f'(x) > 0",
          [x4 >= z3.Q(-16, 1000), x4 <= z3.Q(16, 1000), rho >= 0, rho <= 1,
           z3.Or(1 + 4 * rho * x4 <= 0,
                 1 + 14 * rho * x4 + 6 * x4 + 4 * rho ** 2 * x4 ** 2 <= 0,
                 1 - 4 * rho * x4 - 8 * rho ** 2 * x4 ** 2 <= 0)])

    print("\n2. SIGNED.md (corner comparison, quartic threshold, parameter monotonicity)")
    p, x, a, v, w = z3.Reals("p x a v w")
    d = 1 - x + x ** 2
    box_x = [x >= z3.Q(-5, 100), x <= z3.Q(5, 100)]
    box_xav = box_x + [a >= z3.Q(-2, 100), a <= z3.Q(2, 100), v >= z3.Q(-2, 100), v <= z3.Q(2, 100)]
    check("SIGNED: d/da [a(1+x+a)] > 0 and d/dv [d*v*(1-v)] > 0 on box",
          box_xav + [z3.Or(1 + x + 2 * a <= 0, d * (1 - 2 * v) <= 0)])
    check("SIGNED: a(1+x+a) and d*v*(1-v) span [-q, q] on [-0.02, 0.02]",
          box_x + [z3.Or(z3.Q(2, 100) * (1 + x + z3.Q(2, 100)) <= Q,
                         z3.Q(-2, 100) * (1 + x - z3.Q(2, 100)) >= -Q,
                         d * z3.Q(2, 100) * (1 - z3.Q(2, 100)) <= Q,
                         d * z3.Q(-2, 100) * (1 + z3.Q(2, 100)) >= -Q)])

    sys_pos = box_xav + [
        p > 0, p <= Q, rho > 0, rho <= 1,
        a * (1 + x + a) == p, d * v * (1 - v) == p,
        w == a + (1 + x) * v, x == rho * (w - 3 * x * v),
    ]
    check("SIGNED (+p, rho>0): a > 0, v > 0, w > 0", sys_pos + [z3.Or(a <= 0, v <= 0, w <= 0)])
    check("SIGNED (+p, rho>0): x > 0", sys_pos + [x <= 0])

    sys_neg = box_xav + [
        p > 0, p <= Q, rho > 0, rho <= 1,
        a * (1 + x + a) == -p, d * v * (1 - v) == -p,
        w == a + (1 + x) * v, x == rho * (w - 3 * x * v),
    ]
    check("SIGNED (-p, rho>0): a < 0, v < 0, w < 0", sys_neg + [z3.Or(a >= 0, v >= 0, w >= 0)])
    check("SIGNED (-p, rho>0): x < 0", sys_neg + [x >= 0])

    den1 = (1 + x + a) * (1 + x + 2 * a)
    den2 = d * (1 - v)
    den3 = d ** 2 * (1 - 2 * v)
    check("SIGNED: (1/t) dw/dx > 0 everywhere on [-0.05,0.05] x [-0.02,0.02]^2",
          box_xav + [z3.Or(den1 <= 0, den2 <= 0, den3 <= 0,
                           -den2 * den3 + den1 * den3 + den1 * den2 * (1 + x) * (1 - 2 * x) <= 0)])

    ap, vp, wp0, am, vm, wm0 = z3.Reals("ap vp wp0 am vm wm0")
    sys_x0 = [
        p > 0, p <= Q,
        ap >= z3.Q(-2, 100), ap <= z3.Q(2, 100), vp >= z3.Q(-2, 100), vp <= z3.Q(2, 100),
        am >= z3.Q(-2, 100), am <= z3.Q(2, 100), vm >= z3.Q(-2, 100), vm <= z3.Q(2, 100),
        ap * (1 + ap) == p, vp * (1 - vp) == p, wp0 == ap + vp,
        am * (1 + am) == -p, vm * (1 - vm) == -p, wm0 == am + vm,
    ]
    check("SIGNED (x=0): exact tie w(0,+p) == -w(0,-p) and w(0,+p) > 2p",
          sys_x0 + [z3.Or(wp0 + wm0 != 0, wp0 <= 2 * p)])

    k = z3.Real("k")
    y = rho * k
    D_q = 1 + 3 * rho * v
    Qv = k * ((1 - 2 * v) * D_q * (D_q + y) + k * D_q ** 2) - v * (1 - v) * (2 * D_q ** 2 + y * D_q + 2 * y ** 2)
    check("SIGNED quartic: Q(0) > 0 and Q(k) < 0 for k in (0, 3/220], rho in [0, 1]",
          [k > 0, k <= z3.Q(3, 220), rho >= 0, rho <= 1,
           z3.Or(z3.substitute(Qv, (v, z3.RealVal(0))) <= 0,
                 z3.substitute(Qv, (v, k)) >= 0)])
    x_q = y / D_q
    a_q = k - (1 + x_q) * v
    p_q = (1 - x_q + x_q ** 2) * v * (1 - v)
    check("SIGNED converse: root v in (0,k) reconstructs physical branch inside polydisc",
          [k > 0, k <= z3.Q(3, 220), rho >= 0, rho <= 1, v > 0, v < k, Qv == 0,
           z3.Or(x_q < 0, x_q > k, a_q < -k, a_q > k, p_q <= 0, p_q >= k, 2 * k >= D)])

    print("\n3. FRONTIER.md (R10 separated-shift gap and upper-endpoint monotonicity)")
    c, e, z = z3.Reals("c e z")
    box_ce = [c >= z3.Q(-2, 100), c <= z3.Q(2, 100), e >= z3.Q(-2, 100), e <= z3.Q(2, 100),
              z >= z3.Q(-2, 100), z <= z3.Q(2, 100)]
    Fc = z / (1 + z + c)
    Ge = z * (1 + z) / (1 + z + e)
    Fcp = (1 + c) / (1 + z + c) ** 2
    Gep = 1 - e * (1 + e) / (1 + z + e) ** 2
    check("FRONTIER: |F_c(z)| < 0.021 and |G_e(z)| < 0.022",
          box_ce + [z3.Or(Fc >= z3.Q(21, 1000), Fc <= z3.Q(-21, 1000),
                          Ge >= z3.Q(22, 1000), Ge <= z3.Q(-22, 1000))])
    check("FRONTIER: |F'_c(z)| < 1.2 and |G'_e(z)| < 1.2",
          box_ce + [z3.Or(Fcp >= z3.Q(12, 10), Fcp <= z3.Q(-12, 10),
                          Gep >= z3.Q(12, 10), Gep <= z3.Q(-12, 10))])
    check("FRONTIER: H'(z) > 0.95 on [-0.02, 0.02]",
          [z >= z3.Q(-2, 100), z <= z3.Q(2, 100),
           (1 + 2 * z) ** 2 + 2 * z * (1 + z) <= z3.Q(95, 100) * (1 + 2 * z) ** 2])

    delta, Dp, Dm, bp, bm = z3.Reals("delta Dp Dm bp bm")
    fr_hyp = [
        delta > 0, rho > 0, rho <= 1,
        bm >= z3.Q(-2, 100), bm <= z3.Q(2, 100),
        Dm > z3.Q(-65, 1000), Dm < z3.Q(65, 1000),
        Dp - Dm > z3.Q(72, 100) * delta,
        bp - bm > z3.Q(-106, 100) * delta, bp - bm < z3.Q(106, 100) * delta,
        1 - rho * (3 * bp + Dp) > 0, 1 - rho * (3 * bp + Dp) < z3.Q(1125, 1000),
        1 - rho * (3 * bm + Dm) > 0, 1 - rho * (3 * bm + Dm) < z3.Q(1125, 1000),
    ]
    num_fr = (Dp - Dm) * (1 - 3 * rho * bm) + 3 * rho * Dm * (bp - bm)
    den_fr = (1 - rho * (3 * bp + Dp)) * (1 - rho * (3 * bm + Dm))
    check("FRONTIER: |w+| - |w-| > rho*(h - l)^2 / 3",
          fr_hyp + [rho * delta * num_fr / den_fr <= rho * (z3.Q(104, 100) * delta) ** 2 / 3])

    b_v = z3.Real("b_v")
    x_f = rho * k / (1 - 3 * rho * b_v)
    xp_f = 3 * rho ** 2 * k / (1 - 3 * rho * b_v) ** 2
    dl_db = (1 - x_f + x_f ** 2) * (1 + 2 * b_v) + b_v * (1 + b_v) * (-1 + 2 * x_f) * xp_f
    a_f = k + (1 + x_f) * b_v
    ap_f = (1 + x_f) + b_v * xp_f
    dh_db = ap_f * (1 + x_f + 2 * a_f) + a_f * xp_f
    check("FRONTIER upper endpoint: dl/db > 0, dh*/db > 0, and h* > l",
          [k > 0, k <= z3.Q(3, 220), rho >= 0, rho <= 1, b_v >= z3.Q(-2, 100), b_v <= z3.Q(2, 100),
           z3.Or(dl_db <= 0, dh_db <= 0, a_f * (1 + x_f + a_f) <= (1 - x_f + x_f ** 2) * b_v * (1 + b_v))])

    print("\n4. UNEQUAL.md (R5 power-vertex & resistance-vertex convexity)")
    ALPHA5 = z3.Q(405, 100) * Q / (M * M)
    d1, d2, d3 = z3.Reals("d1 d2 d3")
    dbox = [d1 >= z3.Q(95, 100), d1 <= z3.Q(105, 100),
            d2 >= z3.Q(95, 100), d2 <= z3.Q(105, 100),
            d3 >= z3.Q(95, 100), d3 <= z3.Q(105, 100)]
    # R5 singleton ordering leading values >= 0.90 (UNEQUAL.md line 70)
    check("R5 singleton ordering: d_i + (d_j+d_k)/2 >= 0.90 and d_j + (d_i-d_k)/2 >= 0.90",
          dbox + [z3.Or(d1 + (d2 + d3) / 2 < z3.Q(9, 10), d2 + (d1 - d3) / 2 < z3.Q(9, 10))])
    # R5 varying-resistance-box convexity in each d_j (resistance_boxes.py)
    P_r5 = 1 / (1 - ALPHA5)
    R_r5 = (2 * P_r5 / M + 2 * ALPHA5 * P_r5 ** 2 / M) / (1 - ALPHA5)
    c_r5 = z3.Q(315, 100) * Q / M
    W1_r5 = 1 - c_r5 * P_r5 / M
    W2_r5 = 2 * P_r5 / M + c_r5 * (2 * P_r5 ** 2 / M ** 2 + R_r5 / M)
    check("R5 resistance-box convexity: W1^2 - |w|_max * W2 > 0.77",
          [W1_r5 ** 2 - c_r5 * W2_r5 <= z3.Q(77, 100)])

    print("\n5. Negative controls (deliberately weakened hypotheses must return SAT)")
    expect_sat("Relaxed SIGNED: allowing rho = 0 breaks strict x > 0",
               box_xav + [p > 0, p <= Q, rho >= 0, rho <= 1,
                          a * (1 + x + a) == p, d * v * (1 - v) == p,
                          w == a + (1 + x) * v, x == rho * (w - 3 * x * v), x <= 0])
    expect_sat("Relaxed SIGNED: allowing x = 0.9 breaks (1/t) dw/dx > 0",
               [x == z3.Q(9, 10), a == 0, v == 0,
                -den2 * den3 + den1 * den3 + den1 * den2 * (1 + x) * (1 - 2 * x) <= 0])
    expect_sat("Relaxed §3: tightening |w'| > 0.95 is false",
               sec3 + [wp <= z3.Q(95, 100)])

    print(f"\nSUMMARY: {proved} formal QF_NRA lemmas proved UNSAT in {total_ms:.1f} ms (+ 3 negative controls SAT).")


if __name__ == "__main__":
    main()
