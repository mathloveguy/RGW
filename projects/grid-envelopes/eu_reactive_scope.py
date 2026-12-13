"""Floating-point preview of an R12-style proof for R15 (EUROPEAN.md).

R15 lets each customer choose a fraction f in [0, 1] of its allowance and,
independently, a ratio r in [r_lo, 1] of the 0.95-lagging Q/P, so the inputs
form a box. EU_PROOF.md section 3 decides R12 from a candidate vertex per
output row and an allowance E for derivative parts of the wrong sign. This
script repeats that construction in floating point: the derivatives of every
bus-phase magnitude with respect to f_j and r_j come from implicit
differentiation of the fixed point (checked against finite differences), and
their ranges over the box are taken from sampled points (random corners,
random interior points, endpoint ratios and all 27 phase vertices). A row
passes the lower test if |v(d)| - E >= lo, and the upper test analogously.

It reports, just below each 26-pattern threshold of eu_reactive.py, how many
rows fail, whether each row's candidate is a phase pattern and how many
customer signs are mixed. Sampled ranges are not enclosures: a pass is a
preview of whether an interval version (as in eu_box.py) could succeed, not a
proof.

Run from the repository root:
    python3 projects/grid-envelopes/eu_reactive_scope.py European_LV_Test_Feeder_v2.zip [samples]
"""
import itertools
import math
import sys
import numpy as np

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eu_replay import Grid, feeder, VBASE  # noqa: E402

zpath = sys.argv[1]

TAN = math.sqrt(39) / 19
fd = feeder(zpath)
g = Grid(fd)
Zl, Z, v0 = g.Zl, fd["Z"], g.v0
v0l = v0[g.bus]


def state(lam, f, r):
    s = lam * g.p * f * (1 + 1j * TAN * r)
    x = v0l.copy()
    for _ in range(300):
        nx = v0l - Zl @ np.conj(s / x)
        if np.max(np.abs(nx - x)) < 1e-11:
            x = nx
            break
        x = nx
    else:
        raise RuntimeError("no convergence")
    v = v0 - Z @ np.conj(s / x)
    return s, x, v


def jac(lam, f, r):
    """|v| (pu) and its derivatives (pu) w.r.t. f_j and r_j: arrays (2718,), (2718,55), (2718,55)."""
    s, x, v = state(lam, f, r)
    ds = np.concatenate([np.diag(lam * g.p * (1 + 1j * TAN * r)),
                         np.diag(1j * lam * g.p * f * TAN)], axis=1)          # (55, 110)
    a = np.conj(ds / x[:, None])
    D = np.conj(s / x ** 2)
    M = Zl * D[None, :]
    A, B = M.real, M.imag
    I = np.eye(55)
    K = np.block([[I - A, -B], [-B, I + A]])
    b = -Zl @ a
    uw = np.linalg.solve(K, np.vstack([b.real, b.imag]))
    dx = uw[:55] + 1j * uw[55:]
    di = a - D[:, None] * np.conj(dx)
    dv = -Z @ di
    mag = np.abs(v)
    dmag = (np.conj(v)[:, None] * dv).real / mag[:, None] / VBASE
    return mag / VBASE, dmag[:, :55], dmag[:, 55:]


def check_fd(lam, rlo, rng):
    f, r = rng.random(55), rng.uniform(rlo, 1, 55)
    m, df, dr = jac(lam, f, r)
    eps = 1e-6
    j = 7
    f2 = f.copy(); f2[j] += eps
    r2 = r.copy(); r2[j] += eps
    fdf = (np.abs(state(lam, f2, r)[2]) / VBASE - m) / eps
    fdr = (np.abs(state(lam, f, r2)[2]) / VBASE - m) / eps
    print(f"finite-difference check: max error df {np.abs(fdf - df[:, j]).max():.1e} "
          f"(scale {np.abs(df[:, j]).max():.1e}), dr {np.abs(fdr - dr[:, j]).max():.1e} "
          f"(scale {np.abs(dr[:, j]).max():.1e})")


def scope(lam, rlo, lo, hi, rng, n):
    fmin = np.full((2718, 55), np.inf); fmax = -fmin.copy()
    rmin = fmin.copy(); rmax = -rmin.copy()
    pts = []
    for k in range(n):
        if k % 3 == 0:     # corners
            f = (rng.random(55) < 0.5).astype(float)
        else:
            f = rng.random(55)
        r = np.where(rng.random(55) < 0.3, rng.choice([rlo, 1.0], 55), rng.uniform(rlo, 1, 55))
        pts.append((f, r))
    # include every per-phase vertex pattern
    for states in itertools.product(range(3), repeat=3):
        f = np.array([0.0 if states[p] == 0 else 1.0 for p in g.ph])
        r = np.array([rlo if states[p] == 1 else 1.0 for p in g.ph])
        pts.append((f, r))
    for f, r in pts:
        _, df, dr = jac(lam, f, r)
        np.minimum(fmin, df, out=fmin); np.maximum(fmax, df, out=fmax)
        np.minimum(rmin, dr, out=rmin); np.maximum(rmax, dr, out=rmax)
    span_r = 1 - rlo
    out = {}
    for side in ("low", "high"):
        sgn = 1.0 if side == "low" else -1.0       # minimize v (low) or maximize (high)
        # choose per customer: on if moving f down is (mostly) favorable, etc.
        gfmin, gfmax = (fmin, fmax) if side == "low" else (-fmax, -fmin)   # derivative of sgn*v
        grmin, grmax = (rmin, rmax) if side == "low" else (-rmax, -rmin)
        on = (-gfmin) > gfmax                       # derivative mostly negative -> turn on
        rhi = (-grmin) > grmax                      # dv/dr mostly negative -> r = 1
        # adverse parts: on -> f moves down, adverse if derivative > 0 (gfmax>0)
        Ef = np.where(on, np.maximum(0, gfmax), np.maximum(0, -gfmin))
        Er = np.where(rhi, np.maximum(0, grmax), np.maximum(0, -grmin)) * span_r
        E = (Ef + Er).sum(1)
        mixed_f = (fmin < 0) & (fmax > 0)
        mixed_r = (rmin < 0) & (rmax > 0)
        out[side] = (on, rhi, E, mixed_f, mixed_r)
    return out


def evaluate(lam, rlo, lo, hi, res, label):
    print(f"== {label}: lambda {lam}, r in [{rlo}, 1], band {lo}-{hi}")
    worst = {}
    for side in ("low", "high"):
        on, rhi, E, mf, mr = res[side]
        cache = {}
        fails, pattern_rows, margins = 0, 0, []
        for i in range(2718):
            key = (tuple(on[i]), tuple(rhi[i]))
            if key not in cache:
                f = on[i].astype(float)
                r = np.where(rhi[i], 1.0, rlo)
                cache[key] = np.abs(state(lam, f, r)[2]) / VBASE
            vd = cache[key][i]
            bound = vd - E[i] if side == "low" else vd + E[i]
            margin = bound - lo if side == "low" else hi - bound
            margins.append(margin)
            # is the candidate a per-phase pattern? (same state for all customers of each phase)
            st = np.where(on[i], np.where(rhi[i], 2, 1), 0)
            phase_uniform = all(len(set(st[g.ph == p][on[i][g.ph == p]])) <= 1 and
                                (on[i][g.ph == p].all() or not on[i][g.ph == p].any()) for p in range(3))
            pattern_rows += phase_uniform
            fails += margin < 0
        margins = np.array(margins)
        k = int(np.argmin(margins))
        print(f"  {side}: rows failing the sampled bound {fails}; candidate is a phase pattern on "
              f"{pattern_rows} of 2718 rows; smallest margin {margins[k]:+.2e} at {g.name(k)} "
              f"(E {E[k]:.2e}); mixed-sign pairs f {int(mf.sum())}, r {int(mr.sum())} on "
              f"{int((mf | mr).any(1).sum())} rows")
        pos = E > 0
        if pos.any():
            kk = np.flatnonzero(pos)[np.argmin(margins[pos])]
            print(f"   rows with E > 0: {int(pos.sum())}, largest E {E[pos].max():.2e}, "
                  f"smallest margin among them {margins[kk]:+.2e} at {g.name(kk)}")
        order = np.argsort(margins)[:5]
        print("   tightest rows:", ", ".join(f"{g.name(i)} {margins[i]:+.1e} (E {E[i]:.1e})" for i in order))


rng = np.random.default_rng(1)
check_fd(1.9, 0.0, rng)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
for lam, rlo, lo, label in ((1.9555, 0.0, 0.90, "lagging only, 0.90-1.10, below 1.956064"),
                            (1.5470, -1.0, 0.90, "lagging or leading, 0.90-1.10, below 1.547579"),
                            (1.5265, 0.0, 0.95, "lagging only, 0.95-1.10, below 1.526758"),
                            (1.5265, -1.0, 0.95, "lagging or leading, 0.95-1.10, below 1.526758")):
    res = scope(lam, rlo, lo, 1.10, rng, n)
    evaluate(lam, rlo, lo, 1.10, res, label)
