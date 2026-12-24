#!/usr/bin/env python3
"""Mixed export/import limits on the published cable matrices of CABLE_MATRICES.md.

Prints every number in CABLE_MIXED.md. Floating point: all corners by bisection, a second
power flow with explicit conductors, and random points. Numerical evidence, not a proof.
Reads the transcribed matrices from cable_matrices.py unmodified (they stay under their
authors' licences, see that file). Needs numpy.
Run: OMP_NUM_THREADS=1 python3 cable_mixed.py
"""
import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from itertools import product  # noqa: E402

import numpy as np  # noqa: E402

import cable_matrices as C  # noqa: E402

T0 = time.time()
S, B = 230.0, 1.0                                   # source volts, imbalance limit in volts
U = np.array(C.L.U)
SEQ = C.L.SEQ                                       # order[p] = core carrying source phase p+1
ALL = np.array([p for p in product((-1, 0, 1), repeat=3) if any(p)], float)   # 26 on/off/sign patterns
GROUP = {"export": (ALL >= 0).all(1), "import": (ALL <= 0).all(1),
         "mixed": (abs(ALL).sum(1) == 3) & (abs(ALL.sum(1)) == 1), "any": np.ones(26, bool)}

# Published in CABLE_MATRICES.md section 3: export, import, averaged export, averaged import (kW km).
PUB = {"Al 4x150 measured": (2.617, 2.505, 3.001, 2.824), "4-core 95": (1.939, 1.851, 2.152, 2.022),
       "4-core 185": (3.312, 3.156, 3.908, 3.684), "4-core 300": (4.214, 4.066, 5.664, 5.367),
       "BS 5467 4x95 Cu": (2.838, 2.723, 3.337, 3.146), "4-core 95 bonded": (1.975, 1.907, 2.137, 2.045),
       "4-core 185 bonded": (3.398, 3.268, 3.878, 3.718), "4-core 300 bonded": (4.360, 4.220, 5.632, 5.394),
       "3-core 95": (2.163, 2.032, 2.162, 2.032), "3-core 185": (3.985, 3.755, 3.985, 3.755),
       "3-core 300": (5.939, 5.516, 5.939, 5.516)}


def cables():
    """name -> (conductor matrix, return conductors, 3x3 phase matrix)."""
    out = {"Al 4x150 measured": (C.L.Z4M, [3], C.L.loop(C.L.Z4M))}
    for tag, ret in (("", [3]), (" bonded", [3, 4])):
        for n in ("4-core 95", "4-core 185", "4-core 300"):
            out[n + tag] = (C.full(n), ret, C.G.loop_matrix(C.full(n), ret))
        if not tag:
            out["BS 5467 4x95 Cu"] = ([r + [0] for r in C.BS5467_FE] + [[0] * 4], [3], C.BS5467_FE)
    for n in ("3-core 95", "3-core 185", "3-core 300"):
        out[n] = (C.full(n), [3], C.G.loop_matrix(C.full(n), [3]))
    return out


def imbalance(t, z):
    """Negative-sequence volts for powers t (kW km, export positive, last axis = phase) on a 3x3 matrix in ohm/km."""
    p, e = np.asarray(t, float) * 1000, S * U
    v = np.broadcast_to(e, p.shape).astype(complex)
    for _ in range(200):
        new = e + (p / v.conj()) @ z.T
        gap, v = abs(new - v).max(), new
        if gap < 1e-11:
            break
    if not (gap < 1e-9 and abs(v).min() >= 200 and abs(v).max() <= 260):
        raise ArithmeticError("no accepted voltage solution")
    return abs((v * U).sum(-1)) / 3


def rays(z):
    """Largest power along each of the 26 patterns before the imbalance reaches 1 V."""
    lo, hi = np.zeros(26), np.full(26, 0.2)
    while (imbalance(ALL * hi[:, None], z) < B).any() and hi.max() < 12:       # step up to a bracket
        n = imbalance(ALL * hi[:, None], z)
        lo, hi = np.where(n < B, hi, lo), np.where(n < B, hi + 0.2, hi)
    for _ in range(45):
        mid = (lo + hi) / 2
        n = imbalance(ALL * mid[:, None], z)
        lo, hi = np.where(n < B, mid, lo), np.where(n < B, hi, mid)
    return lo


def name(p, order):
    word = {1: "exports", -1: "imports"}
    s = {order[i]: int(p[i]) for i in range(3)}                                # core -> sign
    odd = next(c for c in s if s[c] == np.sign(-sum(s.values())))
    return "%s %s" % ("abc"[odd], word[s[odd]]), "abc"[odd], s[odd]


def summary(Zp, order=(0, 1, 2)):
    """Mixed limit, how much too generous the averaged matrix is, worst corner, margin to the worst corner of another core."""
    d, o, _ = C.R.transposed(Zp)
    m = np.flatnonzero(GROUP["mixed"])
    r = rays(np.array(C.L.permuted(Zp, order)))[m]
    a = rays(np.array([[d if i == j else o for j in range(3)] for i in range(3)]))[m].min()
    who = [name(ALL[i], order) for i in m]
    k = r.argmin()
    return r[k], a / r[k] - 1, who[k][0], min(x for x, w in zip(r, who) if w[1] != who[k][1]) / r[k] - 1


def sensitivity(rng):
    print("\nSensitivity of the worst core (sequence a-b-c)")
    for cab, (_, _, Zp) in cables().items():
        if not cab.startswith("3-core"):
            print("  %-18s worst corner of any other core is %.1f%% higher" % (cab, 100 * summary(Zp)[3]))
    for dl in (0.00132, 0.00265):                   # CABLE_MATRICES.md section 3, added to adjacent pairs
        Z4 = [[z + (dl if i != j and abs(i - j) != 2 else 0) for j, z in enumerate(r)] for i, r in enumerate(C.L.Z4M)]
        print("  Al 4x150 with %.5f ohm/km uneven mutual resistance: mixed %.3f, too generous %.1f%%, %s, margin %.1f%%" % (
            (dl,) + (lambda q: (q[0], 100 * q[1], q[2], 100 * q[3]))(summary(C.L.loop(Z4)))))
    out = []
    for _ in range(200):                            # last printed digit of BS 5467 is 1 milliohm/km
        e = np.triu(rng.uniform(-.0005, .0005, (3, 3)) + 1j * rng.uniform(-.0005, .0005, (3, 3)))
        e = e + np.triu(e, 1).T
        out.append(summary([[C.BS5467_FE[i][j] + e[i, j] for j in range(3)] for i in range(3)]))
    print("  BS 5467, 200 random rounding draws: too generous %.1f to %.1f%%, worst corners %s" % (
        100 * min(x[1] for x in out), 100 * max(x[1] for x in out), sorted({x[2] for x in out})))


def main():
    rng = np.random.default_rng(2026)
    ok_pub, ok_pf, worst_rand, npts, rows, flips = 0.0, [9, 0, 9], -9.0, 0, {}, []
    for cab, (Z, ret, Zp) in cables().items():
        d, o, _ = C.R.transposed(Zp)
        avg = rays(np.array([[d if i == j else o for j in range(3)] for i in range(3)]))
        A = {g: avg[m].min() for g, m in GROUP.items()}
        res = {}
        for seq, order in SEQ.items():
            z = np.array(C.L.permuted(Zp, order))
            r = rays(z)
            lim = {g: r[m].min() for g, m in GROUP.items()}
            idx = np.flatnonzero(GROUP["mixed"])
            idx = idx[np.argsort(r[idx])]
            res[seq] = (lim, idx, r)
            L = lim["mixed"]
            # Second power flow: explicit conductor currents, 300 m, watts.
            at, up = (C.pf_general(Z, ret, order, [f * L / .3 * 1000 * x for x in ALL[idx[0]]]) for f in (1, 1.001))
            ok_pf = [min(ok_pf[0], at), max(ok_pf[1], at), min(ok_pf[2], up)]
            # Random points in the box, on its faces, and near its corners.
            q = rng.uniform(-1, 1, (90000, 3))
            q[30000:60000, 0] = np.sign(q[30000:60000, 0])
            q[30000:60000] = rng.permuted(q[30000:60000], axis=1)
            q[60000:] = np.sign(q[60000:]) * (1 - .05 * abs(q[60000:]))
            worst_rand = max(worst_rand, imbalance(q * L, z).max() - B)
            npts += len(q)
        lim, idx, r = res["a-b-c"]
        got = (lim["export"], lim["import"], A["export"], A["import"])
        ok_pub = max(ok_pub, max(abs(x - y) for x, y in zip(got, PUB[cab])))
        order = SEQ["a-b-c"]
        rows[cab] = dict(E=lim["export"], I=lim["import"], M=lim["mixed"], any=lim["any"], A=A["mixed"], over=A["mixed"] / lim["mixed"] - 1,
                         pat=name(ALL[idx[0]], order), gap=r[idx[1]] / r[idx[0]] - 1, second=name(ALL[idx[1]], order)[0],
                         AE=A["export"], AI=A["import"])
        lr, ir, rr = res["c-b-a"]
        rev = name(ALL[ir[0]], SEQ["c-b-a"])
        flips.append((cab, lr["mixed"], rev[0], A["mixed"] / lr["mixed"] - 1, lr["mixed"] / lim["mixed"] - 1))
        x = rows[cab]
        ap = np.flatnonzero(GROUP["mixed"])
        aw = ap[avg[ap].argmin()]
        print("%-18s export %.3f import %.3f mixed %.3f (%s; next: %s, +%.2f%%) | below export %.1f%%, below import %.1f%% | "
              "averaged mixed %.3f (%s) | too generous: mixed %.1f%%, export %.1f%%, import %.1f%%" % (
                  cab, x["E"], x["I"], x["M"], x["pat"][0], x["second"], 100 * x["gap"], 100 * (1 - x["M"] / x["E"]), 100 * (1 - x["M"] / x["I"]),
                  x["A"], "one export" if ALL[aw].sum() < 0 else "one import", 100 * x["over"], 100 * (x["AE"] / x["E"] - 1), 100 * (x["AI"] / x["I"] - 1)))
        print("%-18s   all six mixed corners: %s" % ("", ", ".join("%s %.3f" % (name(ALL[i], order)[0], r[i]) for i in idx)))
    print("\nReverse phase sequence (c-b-a):")
    for f in flips:
        print("  %-18s mixed %.3f, %s, averaged check %.1f%% too generous, limit change %+.3f%%" % (f[0], f[1], f[2], 100 * f[3], 100 * f[4]))
    four = [v for k, v in rows.items() if not k.startswith("3-core")]
    rng_ = lambda f, v: "%.1f to %.1f%%" % (100 * min(map(f, v)), 100 * max(map(f, v)))
    print("\nFour-core rows: too generous, mixed", rng_(lambda v: v["over"], four))
    print("All rows: mixed below export", rng_(lambda v: 1 - v["M"] / v["E"], rows.values()), "; below import", rng_(lambda v: 1 - v["M"] / v["I"], rows.values()))
    print("Averaged one-direction import limit against the true mixed limit, four-core:", rng_(lambda v: v["AI"] / v["M"] - 1, four))
    sensitivity(rng)
    print("\nCheck 1: largest difference from the 44 published limits: %.5f kW km" % ok_pub)
    print("Check 2: second power flow at the mixed limit %.6f to %.6f V; at 1.001 times it at least %.6f V" % tuple(ok_pf))
    print("Check 3: %d random points; highest imbalance minus 1 V: %.2e V" % (npts, worst_rand))
    print("Check 4: patterns with an idle phase or equal signs never bind the either-way box:", all(abs(v["any"] - v["M"]) < 1e-9 for v in rows.values()))
    print("%.1f s" % (time.time() - T0))


if __name__ == "__main__":
    main()
