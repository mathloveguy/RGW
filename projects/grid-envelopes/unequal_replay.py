"""Independent replay of R5 (UNEQUAL.md) in physical units.

This script shares no code with unequal.py or verify.py. It checks four things:

1. Vertex values. Each operating point is solved in volts and amperes,
       V_i = 230 u_i + r_i I_i + 0.4 sum_j I_j,   I_i = P_i / conj(V_i),
   by Newton's method on the six real unknowns at 40 significant digits, from
   the balanced source. The residual is printed. N = |u^T V| / 3 without
   conjugation. The worst vertex at +-850 W is compared with UNEQUAL.md.
2. Caps. The largest common cap is bisected on the vertex maximum and compared
   with the brackets in UNEQUAL.md.
3. Continuous search. Powers in [-P, P]^3 and resistances in the allowed set
   (independent box, or box with fixed sum 1.2 ohm) are searched from random
   starts with SLSQP, in double precision with a separate fixed-point solver.
   No point found may exceed the vertex maximum. This tests the vertex
   reduction, but a finite search is not a proof.
4. Derivative bounds. Along single-resistance and transfer directions, at
   random resistances and power corners, central differences estimate H' and
   H'' in the notation of UNEQUAL.md, and along each power the second
   derivative of |w|^2. The smallest margins against the stated bounds are
   printed.

Run from the repository root:
    python3 projects/grid-envelopes/unequal_replay.py [--starts 400] [--seed 1]
"""
import argparse
import cmath
import itertools

import mpmath as mp
import numpy as np
from scipy.optimize import minimize

mp.mp.dps = 40
S, R0, RN = 230, mp.mpf("0.4"), mp.mpf("0.4")
U = [mp.mpc(1), mp.expjpi(mp.mpf(-2) / 3), mp.expjpi(mp.mpf(2) / 3)]
LO, HI = mp.mpf("0.95"), mp.mpf("1.05")
SETS = {
    "equal": [(1, 1, 1)],
    "fixed mean": sorted(set(itertools.permutations((LO, 1, HI)))),
    "independent": list(itertools.product((LO, HI), repeat=3)),
}
TABLE = {"equal": ("0.99223928", "856.60045", "856.60046"),
         "fixed mean": ("1.00369573", "846.88886", "846.88887"),
         "independent": ("1.04187267", "816.07323", "816.07324")}


def solve_mp(d, P):
    """Newton on (Re V, Im V); returns V and the final residual norm."""
    r = [R0 * mp.mpf(k) for k in d]
    P = [mp.mpf(p) for p in P]
    V = [S * u for u in U]

    def resid(V):
        I = [p * v / abs(v) ** 2 for p, v in zip(P, V)]
        tot = sum(I)
        return [v - S * u - ri * i - RN * tot for v, u, ri, i in zip(V, U, r, I)], I

    for _ in range(12):
        G, _ = resid(V)
        J = mp.matrix(6, 6)
        dI = []
        for p, v in zip(P, V):
            a, b, n4 = v.real, v.imag, abs(v) ** 4
            dI.append((p * mp.mpc(b * b - a * a, -2 * a * b) / n4,
                       p * mp.mpc(-2 * a * b, a * a - b * b) / n4))
        for i in range(3):
            for k in range(3):
                for c in range(2):
                    g = (mp.mpc(1) if c == 0 else mp.mpc(0, 1)) if i == k else mp.mpc(0)
                    g -= (r[i] * (i == k) + RN) * dI[k][c]
                    J[2 * i, 2 * k + c], J[2 * i + 1, 2 * k + c] = g.real, g.imag
        rhs = mp.matrix([x for g in G for x in (-g.real, -g.imag)])
        step = mp.lu_solve(J, rhs)
        V = [v + mp.mpc(step[2 * i], step[2 * i + 1]) for i, v in enumerate(V)]
    G, _ = resid(V)
    return V, max(abs(g) for g in G)


def neg_seq(V):
    return abs(sum(u * v for u, v in zip(U, V))) / 3


def vertex_max(case, watts):
    best, worst_res = None, mp.mpf(0)
    for d in SETS[case]:
        for sg in itertools.product((-1, 1), repeat=3):
            V, res = solve_mp(d, [s * mp.mpf(watts) for s in sg])
            if min(abs(v) for v in V) < 200 or max(abs(v) for v in V) > 260:
                raise ArithmeticError("voltage limit")
            worst_res = max(worst_res, res)
            n = neg_seq(V)
            if best is None or n > best[0]:
                best = (n, d, sg)
    return best, worst_res


# ---- double precision, for the continuous search and derivative estimates ----
UF = np.array([1, cmath.exp(-2j * cmath.pi / 3), cmath.exp(2j * cmath.pi / 3)])


def solve_f(d, P):
    r = 0.4 * np.asarray(d, float)
    P = np.asarray(P, float)
    V = S * UF
    for _ in range(60):
        I = P / np.conj(V)
        V = S * UF + r * I + 0.4 * I.sum()
    return V


def n_f(d, P):
    return abs(UF @ solve_f(d, P)) / 3


def search(case, watts, starts, rng):
    lo, hi = (1.0, 1.0) if case == "equal" else (0.95, 1.05)
    best = (-1.0, None)
    for _ in range(starts):
        x0 = np.r_[rng.uniform(-watts, watts, 3), rng.uniform(lo, hi, 3)]
        if case == "fixed mean":
            x0[3:] += (3 - x0[3:].sum()) / 3
            x0[3:] = np.clip(x0[3:], lo, hi)
        cons = [{"type": "eq", "fun": lambda x: x[3:].sum() - 3}] if case == "fixed mean" else []
        res = minimize(lambda x: -n_f(x[3:], x[:3]), x0, method="SLSQP",
                       bounds=[(-watts, watts)] * 3 + [(lo, hi)] * 3, constraints=cons,
                       options={"ftol": 1e-14, "maxiter": 300})
        x = res.x
        if case == "fixed mean" and abs(x[3:].sum() - 3) > 1e-9:
            continue
        x = np.r_[np.clip(x[:3], -watts, watts), np.clip(x[3:], lo, hi)]
        val = n_f(x[3:], x[:3])
        if val > best[0]:
            best = (val, x)
    return best


def H(d, sg, p):
    """H = w/p in UNEQUAL.md's normalization, at powers sg*p (t units)."""
    watts = p * S ** 2 / 0.4
    V = solve_f(d, np.asarray(sg) * watts)
    return (UF @ V) / S / p


def derivative_margins(rng, samples):
    q = 0.0141
    out = {"|H'-H0'| (bound 0.211)": 0.0, "|H''|/p (bound 5.72)": 0.0,
           "min Re(conj H H') on ordering moves (bound > 0.90-0.743)": np.inf,
           "min (|w|^2)''/2 along a power (bound > 0)": np.inf}
    eps = 1e-4
    for _ in range(samples):
        p = rng.uniform(0.2, 1.0) * q
        d = rng.uniform(0.95 + 2 * eps, 1.05 - 2 * eps, 3)
        sg = rng.choice([-1, 1], 3)
        moves = [np.eye(3)[i] for i in range(3)] + [np.eye(3)[i] - np.eye(3)[j]
                                                    for i in range(3) for j in range(3) if i != j]
        h0 = H(d, sg, p)
        for e in moves:
            hp, hm = H(d + eps * e, sg, p), H(d - eps * e, sg, p)
            d1 = (hp - hm) / (2 * eps)
            d2 = (hp - 2 * h0 + hm) / eps ** 2
            H0p = np.sum(e * sg * UF ** 2)
            out["|H'-H0'| (bound 0.211)"] = max(out["|H'-H0'| (bound 0.211)"], abs(d1 - H0p))
            out["|H''|/p (bound 5.72)"] = max(out["|H''|/p (bound 5.72)"], abs(d2) / p)
        if len(set(sg)) == 2:          # mixed signs: singleton i, others j, k
            i = int(np.flatnonzero(sg == (1 if (sg == 1).sum() == 1 else -1))[0])
            j, k = [x for x in range(3) if x != i]
            for e in (np.eye(3)[i], np.eye(3)[j], np.eye(3)[k],
                      np.eye(3)[i] - np.eye(3)[j], np.eye(3)[i] - np.eye(3)[k]):
                d1 = (H(d + eps * e, sg, p) - H(d - eps * e, sg, p)) / (2 * eps)
                key = "min Re(conj H H') on ordering moves (bound > 0.90-0.743)"
                out[key] = min(out[key], (np.conj(h0) * d1).real)
        # power direction: vary t_j through the whole range at fixed d
        j = rng.integers(3)
        tj = rng.uniform(-0.95, 0.95) * q
        t = np.asarray(sg, float) * p
        ws = []
        for dt in (-eps * q, 0.0, eps * q):
            tt = t.copy()
            tt[j] = tj + dt
            ws.append(abs(UF @ solve_f(d, tt * S ** 2 / 0.4) / S) ** 2)
        key = "min (|w|^2)''/2 along a power (bound > 0)"
        out[key] = min(out[key], (ws[0] - 2 * ws[1] + ws[2]) / (eps * q) ** 2 / 2)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--starts", type=int, default=400)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--samples", type=int, default=300)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    for case, (worst, lo_w, hi_w) in TABLE.items():
        (n, d, sg), res = vertex_max(case, 850)
        signs = "".join("+" if s > 0 else "-" for s in sg)
        print(f"{case:12} +-850 W: worst N {mp.nstr(n, 12)} V (UNEQUAL.md {worst}), "
              f"R {[float(R0 * mp.mpf(k)) for k in d]} ohm, P signs {signs}, "
              f"max residual {mp.nstr(res, 3)} V")
        assert abs(n - mp.mpf(worst)) < mp.mpf("5e-9"), case
        a_, b_ = mp.mpf(lo_w) - 1, mp.mpf(hi_w) + 1
        for _ in range(60):
            mid = (a_ + b_) / 2
            (m, _, _), _ = vertex_max(case, mid)
            a_, b_ = (mid, b_) if m <= 1 else (a_, mid)
        print(f"{'':12} cap {mp.nstr(a_, 14)} W, bracket [{lo_w}, {hi_w}]")
        assert mp.mpf(lo_w) <= a_ <= mp.mpf(hi_w), case
        for watts in (850.0, float(a_)):
            if case == "equal" and watts != 850.0:
                continue
            val, x = search(case, watts, a.starts, rng)
            (vm, _, _), _ = vertex_max(case, watts)
            print(f"{'':12} continuous search at {watts:.5f} W: best {val:.12f} V, "
                  f"vertex max {float(vm):.12f} V, excess {val - float(vm):+.1e} V; "
                  f"at P {np.round(x[:3], 3).tolist()} W, d {np.round(x[3:], 4).tolist()}")
            assert val <= float(vm) + 1e-9, case
    for k, v in derivative_margins(rng, a.samples).items():
        print(f"{k}: {v:.4f}")


if __name__ == "__main__":
    main()
