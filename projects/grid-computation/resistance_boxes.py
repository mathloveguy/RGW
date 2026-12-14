"""R5's model with phase resistances varying in a box: is |w|^2 convex in each d_j?

z = u + D h + 1 1^T h, h_j = t_j / conj(z_j), w = u^T D h, |t_j| <= q, d_j in [0.95, 1.05].
0. The proof's constants in exact rationals (see README, "Resistances that vary within a box").
1. Random points (t, d) with |t_j| >= 0.1 q: second derivative of |w|^2 in each d_j by central differences,
   and the ratio |w| |w''| / |w'|^2 (convexity holds where Re(conj(w) w'') + |w'|^2 >= 0).
2. Random power and resistance boxes: max |w| over a 5x5x5 resistance grid at each of the
   eight power corners, against the max over the 64 corner-vertex pairs.

If |w|^2 is convex in each d_j separately, its maximum over a resistance box lies at a
vertex, so the six mixed power corners at the eight resistance vertices decide the box.
3. The same derivatives at 300 points with |t_j| < 0.1 q in 40-digit arithmetic, since
   double-precision finite differences there are dominated by the solver's tolerance
   (d_j has no effect at t_j = 0).
Parts 1-3 are sampled checks of the bounds in part 0.

Run from the repository root: python3 projects/grid-computation/resistance_boxes.py
Requires numpy and mpmath.
"""
import itertools
from fractions import Fraction as F

import mpmath as mp
import numpy as np

# Part 0: exact constants. eps_i = |h_i| <= q/m; p = dz/dd_j, r = d2z/dd_j^2.
qf, m, zmax = F(141, 10000), F(93, 100), F(107, 100)
alpha = F(405, 100) * qf / m ** 2                       # contraction factor, < R5's 0.067
P = 1 / (1 - alpha)                                     # ||p|| <= P eps_j
R = (2 * P / m + 2 * alpha * P ** 2 / m) / (1 - alpha)  # ||r|| <= R eps_j^2
c = F(315, 100) * qf / m                                 # 1.05 sum_i eps_i <= c
beta = c * P / m                                        # |w' - u_j h_j| <= beta eps_j
W1 = 1 - beta                                           # |w'| >= W1 eps_j
W2 = 2 * P / m + c * (2 * P ** 2 / m ** 2 + R / m)      # |w''| <= W2 eps_j^2
wmax = c                                                # |w| <= 1.05 sum eps_i <= c
half = W1 ** 2 - wmax * W2                              # (1/2) d2|w|^2 >= half eps_j^2
for name, v in (("alpha", alpha), ("P", P), ("R", R), ("beta", beta), ("|w'| / eps_j >=", W1),
                ("|w''| / eps_j^2 <=", W2), ("|w| <=", wmax), ("half second derivative / eps_j^2 >=", half),
                ("|w||w''| / |w'|^2 <=", wmax * W2 / W1 ** 2),
                ("|w'| / |t_j| >=", W1 / zmax), ("|w''| / t_j^2 <=", W2 / m ** 2),
                ("second derivative / t_j^2 >=", 2 * half / zmax ** 2)):
    print(f"{name:40s} {float(v):.6f}")
assert alpha < F(67, 1000) and half > 0

Q = 0.0141
OMEGA = np.exp(2j * np.pi / 3)
U = np.array([1, OMEGA ** 2, OMEGA])
CORNERS = np.array(list(itertools.product((0, 1), repeat=3)), bool)


def solve(t, d):
    t, d = np.broadcast_arrays(t, d)
    z = np.ones(t.shape) * U
    for _ in range(300):
        h = t / np.conj(z)
        nz = U + d * h + h.sum(-1, keepdims=True)
        if np.max(np.abs(nz - z)) < 1e-15:
            break
        z = nz
    else:
        raise RuntimeError("no convergence")
    return (U * d * (t / np.conj(nz))).sum(-1)


rng = np.random.default_rng(7)
n, e = 200000, 2e-3
t = rng.uniform(-Q, Q, (n, 3))
d = rng.uniform(0.95 + e, 1.05 - e, (n, 3))
worst = 0.0
for j in range(3):
    step = np.zeros(3); step[j] = e
    wp, w0, wm = solve(t, d + step), solve(t, d), solve(t, d - step)
    f = lambda w: np.abs(w) ** 2
    second = (f(wp) - 2 * f(w0) + f(wm)) / e ** 2
    w1, w2 = (wp - wm) / (2 * e), (wp - 2 * w0 + wm) / e ** 2
    ratio = np.abs(w0) * np.abs(w2) / np.maximum(np.abs(w1) ** 2, 1e-300)
    scale = np.abs(t[:, j]) ** 2
    keep = np.abs(t[:, j]) >= 0.1 * Q
    second, ratio, scale, w1, w2, tj = second[keep], ratio[keep], scale[keep], w1[keep], w2[keep], t[keep, j]
    print(f"d_{j+1}: min d2|w|^2/dd^2 / t_j^2 = {np.min(second / scale):.4f}, "
          f"negative second differences {int((second < 0).sum())}, max |w||w''|/|w'|^2 = {ratio.max():.4f}, "
          f"max |w''| / t_j^2 = {np.max(np.abs(w2) / scale):.4f}, min |w'| / |t_j| = {np.min(np.abs(w1) / np.abs(tj)):.4f} ({keep.sum():,} points with |t_j| >= 0.1 q)")
    worst = max(worst, ratio.max())

m, G = 20000, 5
x = rng.uniform(-Q, Q, (m, 3, 2)); lo, hi = x.min(-1), x.max(-1)
y = rng.uniform(0.95, 1.05, (m, 3, 2)); dlo, dhi = y.min(-1), y.max(-1)
T = np.where(CORNERS, hi[:, None, :], lo[:, None, :])            # m, 8, 3
grid = np.linspace(0, 1, G)
pts = np.array(list(itertools.product(grid, repeat=3)))           # G^3, 3
Dg = dlo[:, None, :] + pts[None] * (dhi - dlo)[:, None, :]       # m, G^3, 3
Wg = np.abs(solve(T[:, :, None, :], Dg[:, None, :, :]))          # m, 8, G^3
vert = np.all((pts == 0) | (pts == 1), axis=1)
gmax, vmax = Wg.max((1, 2)), Wg[:, :, vert].max((1, 2))
print(f"{m:,} boxes: grid max minus vertex max, largest {np.max(gmax - vmax):+.2e} "
      f"(relative {np.max((gmax - vmax) / gmax):+.2e}); best vertex is a mixed power corner in "
      f"{np.mean(np.isin(Wg[:, :, vert].max(2).argmax(1), [1, 2, 3, 4, 5, 6])):.2%}")

mp.mp.dps = 40
UM = [mp.mpc(1), mp.expjpi(mp.mpf(4) / 3), mp.expjpi(mp.mpf(2) / 3)]


def mp_w(t, d):
    z = list(UM)
    for _ in range(200):
        h = [t[k] / mp.conj(z[k]) for k in range(3)]
        s = h[0] + h[1] + h[2]
        nz = [UM[k] + d[k] * h[k] + s for k in range(3)]
        if max(abs(nz[k] - z[k]) for k in range(3)) < mp.mpf(10) ** -38:
            break
        z = nz
    return sum(UM[k] * d[k] * t[k] / mp.conj(nz[k]) for k in range(3))


rng = np.random.default_rng(11)
e = mp.mpf(10) ** -8
lo_second, hi_ratio, n = mp.inf, 0, 0
for _ in range(300):
    j = int(rng.integers(3))
    t = [mp.mpf(float(x)) for x in rng.uniform(-Q, Q, 3)]
    t[j] = mp.mpf(float(rng.uniform(-0.1, 0.1) * Q)) * mp.mpf(10) ** (-int(rng.integers(0, 4)))
    d = [mp.mpf(float(x)) for x in rng.uniform(0.951, 1.049, 3)]
    dp, dm = list(d), list(d); dp[j] += e; dm[j] -= e
    wp, w0, wm = mp_w(t, dp), mp_w(t, d), mp_w(t, dm)
    f2 = (abs(wp) ** 2 - 2 * abs(w0) ** 2 + abs(wm) ** 2) / e ** 2
    w1, w2 = (wp - wm) / (2 * e), (wp - 2 * w0 + wm) / e ** 2
    lo_second = min(lo_second, f2 / t[j] ** 2)
    hi_ratio = max(hi_ratio, abs(w0) * abs(w2) / abs(w1) ** 2)
    n += 1
print(f"{n} points, |t_j| from 1e-3 q to 0.1 q: min d2|w|^2/dd_j^2 / t_j^2 = {mp.nstr(lo_second, 6)}, "
      f"max |w||w''|/|w'|^2 = {mp.nstr(hi_ratio, 6)}")
