"""Which corners decide R1 boxes whose three customer ranges differ?

Normalized R1 model (../grid-envelopes/THEOREM.md): z = u + A h, h_j = t_j / conj(z_j),
A = I + rho 11^T, w = u^T h, |t_j| <= q = 0.0141. A corner names each phase's endpoint,
low (L) or high (H), so HLL puts phase 1 at its upper and phases 2 and 3 at their lower
endpoints. The six corners with both letters are "mixed".

1. Prints the constant in the proof that the six mixed corners suffice:
   |dw/dt_j - u_j^2| <= alpha + alpha / (0.93 (1 - alpha)) < 1/2.
2. Solves all eight corners of 50,000 random boxes for each of four neutral ratios
   (seed 1), reports which corner wins, checks the linear bound
   |w - sum u_j^2 t_j| <= (sum t_j^2 + rho (sum |t_j|)^2) / 0.93^2,
   counts the mixed corners that survive it and checks dw/dt_j against u_j^2.
   Repeats this with fixed unequal phase resistances 0.95-1.05 times the neutral's (R5's model,
   seed 2), where |dw/dt_j - d_j u_j^2| <= 0.150 < 0.475 and
   |w - sum d_j u_j^2 t_j| <= sum_j d_j |t_j| (d_j |t_j| + sum_i |t_i|) / 0.93^2.
3. Solves six boxes at 50 digits for each neutral ratio. Each has a different mixed corner
   as its unique maximizer, and at 230 V with a 1 V limit only that corner fails.

Run from the repository root: python3 projects/grid-computation/unequal_corners.py
Requires numpy and mpmath.
"""
import itertools

import mpmath as mp
import numpy as np

Q = 0.0141
OMEGA = np.exp(2j * np.pi / 3)
U = np.array([1, OMEGA ** 2, OMEGA])
C = U ** 2
CORNERS = list(itertools.product((0, 1), repeat=3))
NAMES = ["".join("LH"[b] for b in c) for c in CORNERS]
MIXED = [i for i, c in enumerate(CORNERS) if 0 < sum(c) < 3]
RHOS = (("0", 0, 1), ("1/3", 1, 3), ("2/3", 2, 3), ("1", 1, 1))


def solve(t, rho):
    """Fixed point for power triples t[..., 3]; returns w."""
    z = np.broadcast_to(U, t.shape).astype(complex)
    for _ in range(200):
        h = t / np.conj(z)
        nz = U + h + rho * h.sum(axis=-1, keepdims=True)
        if np.max(np.abs(nz - z)) < 1e-15:
            break
        z = nz
    else:
        raise RuntimeError("no convergence")
    return (U * (t / np.conj(nz))).sum(axis=-1)


def random_boxes(rng, n=50000):
    alpha = 4 * Q / 0.93 ** 2
    hnorm = 1 / (0.93 * (1 - alpha))
    print(f"Proof constant: alpha = {alpha:.6f}, |h'|_1 <= {hnorm:.6f}, "
          f"|dw/dt_j - u_j^2| <= alpha + alpha |h'|_1 = {alpha + alpha * hnorm:.6f} < 1/2")
    for label, num, den in RHOS:
        rho = num / den
        x = rng.uniform(-Q, Q, size=(n, 3, 2))
        lo, hi = x.min(-1), x.max(-1)
        T = np.where(np.array(CORNERS, bool), hi[:, None, :], lo[:, None, :])
        w = solve(T, rho)
        a = np.abs(w)
        best = a.argmax(-1)
        lin = (C * T).sum(-1)
        E = ((T ** 2).sum(-1) + rho * np.abs(T).sum(-1) ** 2) / 0.93 ** 2
        floor = (np.abs(lin) - E)[:, MIXED].max(-1)
        surv = ((np.abs(lin) + E)[:, MIXED] >= floor[:, None]).sum(-1)
        assert np.all(np.abs(w - lin) <= E) and np.all((np.abs(lin) + E)[np.arange(n), best] >= floor)
        counts = np.bincount(best, minlength=8)
        t0 = rng.uniform(-Q, Q, size=(2000, 3))
        dev = max(np.max(np.abs((solve(t0 + d, rho) - solve(t0 - d, rho)) / 2e-7 - C[j]))
                  for j, d in enumerate(np.eye(3) * 1e-7))
        print(f"\nrho = {label}: {n:,} random boxes with endpoints uniform in [-q, q]")
        print("  maximizing corner: " + ", ".join(f"{NAMES[i]} {counts[i]:,}" for i in range(8)))
        print(f"  best mixed minus best uniform corner, smallest: {np.min(a[:, MIXED].max(-1) - a[:, [0, 7]].max(-1)):+.2e}")
        print(f"  largest |w - linear| / bound: {np.max(np.abs(w - lin) / E):.3f}; largest |dw/dt_j - u_j^2| "
              f"at 2,000 random points: {dev:.4f}")
        print(f"  mixed corners left by the linear bound: mean {surv.mean():.2f}; "
              + ", ".join(f"{k} {np.mean(surv == k):.1%}" for k in range(1, 7)))


def resistances(rng, n=50000):
    """R5's model with fixed unequal phase resistances r0 d_j, d_j in [0.95, 1.05], neutral r0:
    A = D + 11^T, w = u^T D h. Same tests as random_boxes, with d drawn per box."""
    m = 0.93
    alpha = 4.05 * Q / m ** 2
    hnorm = 1 / (m * (1 - alpha))
    print(f"\nFixed unequal resistances: alpha = {alpha:.6f}, |h'|_1 <= {hnorm:.6f}, "
          f"|dw/dt_j - d_j u_j^2| <= 1.05 (alpha + alpha |h'|_1) = {1.05 * (alpha + alpha * hnorm):.6f} < 0.95/2")
    x = rng.uniform(-Q, Q, size=(n, 3, 2))
    d = rng.uniform(0.95, 1.05, size=(n, 1, 3))
    lo, hi = x.min(-1), x.max(-1)
    T = np.where(np.array(CORNERS, bool), hi[:, None, :], lo[:, None, :])
    z = np.broadcast_to(U, T.shape).astype(complex)
    for _ in range(200):
        h = T / np.conj(z)
        nz = U + d * h + h.sum(axis=-1, keepdims=True)
        if np.max(np.abs(nz - z)) < 1e-15:
            break
        z = nz
    else:
        raise RuntimeError("no convergence")
    w = (U * d * (T / np.conj(nz))).sum(-1)
    a = np.abs(w)
    best = a.argmax(-1)
    lin = (d * C * T).sum(-1)
    aT = np.abs(T)
    E = (d * aT * (d * aT + aT.sum(-1, keepdims=True))).sum(-1) / m ** 2
    floor = (np.abs(lin) - E)[:, MIXED].max(-1)
    surv = ((np.abs(lin) + E)[:, MIXED] >= floor[:, None]).sum(-1)
    assert np.all(np.abs(w - lin) <= E) and np.all((np.abs(lin) + E)[np.arange(n), best] >= floor)
    counts = np.bincount(best, minlength=8)
    print(f"  {n:,} random boxes and resistances: maximizing corner " + ", ".join(f"{NAMES[i]} {counts[i]:,}" for i in range(8)))
    print(f"  best mixed minus best uniform corner, smallest: {np.min(a[:, MIXED].max(-1) - a[:, [0, 7]].max(-1)):+.2e}; "
          f"largest |w - linear| / bound {np.max(np.abs(w - lin) / E):.3f}")
    print(f"  mixed corners left by the linear bound: mean {surv.mean():.2f}; "
          + ", ".join(f"{k} {np.mean(surv == k):.1%}" for k in range(1, 7)))


def mp_w(t, rho, q):
    om = mp.expjpi(mp.mpf(2) / 3)
    u = [mp.mpc(1), om ** 2, om]
    z = list(u)
    for _ in range(300):
        h = [t[j] / mp.conj(z[j]) for j in range(3)]
        nz = [u[j] + h[j] + rho * sum(h) for j in range(3)]
        done = max(abs(nz[j] - z[j]) for j in range(3)) < mp.mpf(10) ** -45
        z = nz
        if done:
            break
    h = [t[j] / mp.conj(z[j]) for j in range(3)]
    resid = max(abs(u[j] + h[j] + rho * sum(h) - z[j]) for j in range(3))
    assert max(abs(z[j] - u[j]) for j in range(3)) < mp.mpf("0.07")
    return abs(sum(u[j] * z[j] for j in range(3))), 3 * resid / (1 - 4 * q / mp.mpf("0.93") ** 2)


def unique_winners():
    mp.mp.dps = 50
    q = mp.mpf("0.0141")
    k = 3 * mp.mpf(1) / 230
    s2r = mp.mpf(230) ** 2 / mp.mpf("0.4")
    print(f"\n50-digit boxes; at 230 V, 0.4 ohm and a 1 V limit, |w| may not exceed k = 3/230 = {mp.nstr(k, 8)}")
    bases = (([0, 0, 0], [q, q / 2, q / 2]), ([-q, -q / 2, -q / 2], [0, 0, 0]))
    for label, num, den in RHOS:
        rho = mp.mpf(num) / den
        for lo0, hi0 in bases:
            for shift in range(3):
                lo, hi = lo0[3 - shift:] + lo0[:3 - shift], hi0[3 - shift:] + hi0[:3 - shift]
                vals = [mp_w([hi[j] if c[j] else lo[j] for j in range(3)], rho, q) for c in CORNERS]
                order = sorted(range(8), key=lambda i: -vals[i][0])
                err = max(e for _, e in vals)
                assert vals[order[0]][0] - vals[order[1]][0] > 2 * err
                assert vals[order[0]][0] - err > k > vals[order[1]][0] + err
                watts = ", ".join(f"[{mp.nstr(a * s2r, 6)}, {mp.nstr(b * s2r, 6)}]" for a, b in zip(lo, hi))
                print(f"  rho {label:3s} box {watts} W: only {NAMES[order[0]]} fails, |w| {mp.nstr(vals[order[0]][0], 8)};"
                      f" next {NAMES[order[1]]} {mp.nstr(vals[order[1]][0], 8)}; error bound {mp.nstr(err, 2)}")


def main():
    random_boxes(np.random.default_rng(1))
    resistances(np.random.default_rng(2))
    unique_winners()


if __name__ == "__main__":
    main()
