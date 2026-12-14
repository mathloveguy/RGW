"""Check SIGNED.md's algebraic threshold with a computer algebra system (SymPy).

For the corner (t, -t, -t) SIGNED.md writes h_1 = a and h_j = -v(u_j + x) for j = 2, 3,
with real a, v and x = rho * sum(h). This script asks SymPy to

1. confirm that this form satisfies the full complex corner equations
   h_j conj(z_j) = (t, -t, -t)_j, z = u + h + rho * sum(h), and w = u^T h = k
   exactly, modulo the four real equations below;
2. eliminate a and x from those equations with a lexicographic Groebner basis and
   compare the result in v with SIGNED.md's quartic Q(v);
3. eliminate down to the normalized power t, count the real roots in (0, q] with Sturm
   sequences and isolate the one root to 1e-30 with exact rational arithmetic;
4. rebuild a, x and v at that root, check they lie in SIGNED.md's ranges, and compare the
   resulting cap in watts with signed.py's rational bisection.

It checks the algebra and the digits, not the corner comparison or R1 §3's convexity.
Run from the repository root: python3 projects/grid-envelopes/signed_cas.py
"""
from fractions import Fraction as F
from pathlib import Path
import sys

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import signed  # noqa: E402

a, v, x, t = sp.symbols("a v x t", real=True)
Q = sp.Rational(141, 10000)
I = sp.I
U = (sp.Integer(1), sp.Rational(-1, 2) - I * sp.sqrt(3) / 2, sp.Rational(-1, 2) + I * sp.sqrt(3) / 2)
CASES = ((230, sp.Rational(2, 5), sp.Integer(1), "856.60045"),
         (230, sp.Rational(2, 5), sp.Integer(0), None),
         (220, sp.Rational(21, 50), sp.Integer(1), "780.08460"))


def reduced(k, rho):
    return [a * (1 + x + a) - t,
            (1 - x + x ** 2) * v * (1 - v) - t,
            a + (1 + x) * v - k,
            x - rho * (a + (1 - 2 * x) * v)]


def main():
    print(f"SymPy {sp.__version__}")
    for s, r, rho, low in CASES:
        k = sp.Rational(3, s)
        eqs = reduced(k, rho)
        G = sp.groebner(eqs, a, x, v, t, order="lex")
        # 1. the reduced form solves the full complex equations
        h = (a, -v * (U[1] + x), -v * (U[2] + x))
        z = [U[j] + h[j] + x for j in range(3)]
        res = [h[0] * sp.conjugate(z[0]) - t, h[1] * sp.conjugate(z[1]) + t, h[2] * sp.conjugate(z[2]) + t,
               x - rho * sum(h), sum(U[j] * h[j] for j in range(3)) - k]
        for e in res:
            e = sp.expand(e)
            for part in (sp.re(e), sp.im(e)):
                rem = G.reduce(sp.expand(part))[1] if part != 0 else 0
                assert sp.simplify(rem) == 0, part
        # 2. compare with SIGNED.md's quartic in v
        Gv = sp.groebner(eqs, a, x, t, v, order="lex")
        elim_v = [g for g in Gv.exprs if g.free_symbols <= {v}][0]
        y = rho * k
        D = 1 + 3 * rho * v
        quartic = k * ((1 - 2 * v) * D * (D + y) + k * D ** 2) - v * (1 - v) * (2 * D ** 2 + y * D + 2 * y ** 2)
        ratio = sp.cancel(sp.Poly(elim_v, v).as_expr() / sp.expand(quartic))
        assert ratio.free_symbols == set(), "eliminant in v differs from SIGNED.md's quartic"
        # 3. eliminant in t, roots in (0, q]
        elim_t = sp.Poly([g for g in G.exprs if g.free_symbols <= {t}][0], t)
        count = elim_t.count_roots(0, Q) - (1 if elim_t.eval(0) == 0 else 0)
        assert count == 1, count
        (lo, hi), = [iv for iv, _ in elim_t.intervals(inf=0, sup=Q) if iv[1] > 0]
        lo, hi = elim_t.refine_root(lo, hi, eps=sp.Rational(1, 10 ** 30))
        # 4. rebuild the branch at the root and compare with signed.py
        root = sp.Float((lo + hi) / 2, 40)
        sol = sp.nsolve([e.subs(t, root) for e in eqs], (a, x, v), (k / 2, y, k / 2), prec=40)
        av, xv, vv = (abs(c) for c in sol)
        assert xv < sp.Rational(1, 20) and av < sp.Rational(1, 50) and vv < sp.Rational(1, 50)
        assert 0 < sol[2] < k
        cap_lo, cap_hi = lo * s ** 2 / r, hi * s ** 2 / r
        b_lo, b_hi = signed.bounds(s, F(str(r)), int(rho))
        inside = F(str(sp.Rational(cap_lo))) <= b_hi and F(str(sp.Rational(cap_hi))) >= b_lo
        assert inside
        print(f"{s} V, {r} ohm, rho = {rho}: Groebner eliminant in t of degree {elim_t.degree()}, "
              f"one root in (0, q]; cap in [{sp.N(cap_lo, 18)}, {sp.N(cap_hi, 18)}] W; "
              f"eliminant in v is a constant multiple of SIGNED.md's Q(v); "
              f"branch a = {sp.N(sol[0], 6)}, x = {sp.N(sol[1], 6)}, v = {sp.N(sol[2], 6)}; "
              f"agrees with signed.py's [{float(b_lo):.9f}, {float(b_hi):.9f}] W")
        if low:
            assert sp.Rational(low) < cap_lo


if __name__ == "__main__":
    main()
