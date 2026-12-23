"""Certify heat-pump placement and response thresholds on the IEEE day. See OCHRE_SINGLE.md."""

import argparse
from fractions import Fraction
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import voltvar_global as vg
from eu_case import require
from ochre_feeder import MODELS, SOURCE, TAU, UNIT, C, N, S, Z, profile

from ochre_single import STD, K, Single

BUS = (639 - 1) * 3 + 1
MIN = 95 * S // 100
# Each reported limit is the largest tenth-watt step that passed.
LIMITS = {
    "labels": {26: 119842, 29: 13426, 31: 13424, 48: 24840},
    "swapped": {},
    "nominal": {26: 37586, 35: 23923, 53: 36568},
}


def product_bounds(x, y):
    p = [a * b for a in x for b in y]
    return min(p), max(p)


def adjoint(h, i, volts, d):
    """Enclose row w=(vx A_R + vy A_I) + w D B by a verified interval self map."""
    rows = [i, i + vg.ROWS]
    end = volts[:, rows].astype(object)
    end[:, 0] += S
    mat = np.vstack([h.A[rows], h.B]).astype(object)
    pos, neg = np.maximum(mat, 0), np.minimum(mat, 0)
    # d is ordered xx,xy,yx,yy at each port.
    d = d.astype(object)
    w = np.zeros((2, 2 * N), dtype=object)
    for step in range(40):
        state = []
        for a in range(2):
            diag = []
            for b in range(2):
                x = w[:, b * N : (b + 1) * N]
                y = d[:, 2 * b + a]
                corners = [s * t for s in x for t in y]
                diag.append(np.stack([np.minimum.reduce(corners), np.maximum.reduce(corners)]))
            state.append(diag[0] + diag[1])
        v = np.hstack([end * S, *state])
        lo, hi = v
        error = sum(np.maximum(abs(lo), abs(hi)))
        left = (lo @ pos + hi @ neg - error) // (S * S)
        right = -((-hi @ pos - lo @ neg - error) // (S * S))
        if np.all(w[0] <= left) and np.all(w[1] >= right):
            return w
        if step < 14:
            w = np.stack([left, right])
        else:
            w = np.stack([np.minimum(left, w[0]) - 10, np.maximum(right, w[1]) + 10])
    raise RuntimeError("adjoint enclosure not closed")


def signs(w, domain, site, active, reactive):
    """Signs for ordinary load and for replacing equal watts at one site."""
    dirs = []
    for i, (r, s, a, b) in enumerate(domain.T.tolist()):
        vals = [
            x * (-S * S - t * q) + y * S * (q - t)
            for x, y, t, q in product(w[:, i], w[:, i + N], (a, b), (STD, STD + 1))
        ]
        dirs.append(1 if min(vals) > 0 else -1 if max(vals) < 0 else 0)
    # Difference in the two injection laws after factoring out Re(V)/r².
    r, s, a, b = domain[:, site].tolist()

    def values(coeff):
        z, c, p = coeff
        require(z + c + p == 100 and 2 * z + c >= 0 and z >= 0, "quadratic range")
        # Bound around r=1, retaining exact slope and outward interval for square.
        dr = (r - S, s - S)
        x, y = product_bounds(dr, dr)
        return (
            100 * S * S + (2 * z + c) * S * dr[0] + z * x,
            100 * S * S + (2 * z + c) * S * dr[1] + z * y,
        )

    delta = [
        (100 * S * S - f) * S * (x * S + y * t) + (tau * g - 100 * S * S * q) * (y * S - x * t)
        for x, y, t, f, g, tau, q in product(
            w[:, site],
            w[:, site + N],
            (a, b),
            values(active),
            values(reactive),
            (TAU, TAU + 1),
            (STD, STD + 1),
        )
    ]
    return dirs, max(delta) < 0


def contract(h, rect, params, n=5):
    for _ in range(n):
        rect = vg.intersect(rect, h.image(rect, params, h.B))
        require(np.all(rect[0] <= rect[1]), "empty")
    return rect


def prove(h, right, ind=False, model="labels", pin=None):
    """Eliminate ordinary controls only with a common strict derivative sign."""
    site = h.site
    require(pin in (None, 0, 1) and not (pin is not None and ind), "pin")
    h.mix(0, right, ind)
    par = (h.weights(K), *MODELS[model])
    rect, theta = h.root(par)
    require(np.all(rect[0] < 0) and np.all(rect[1] > 0), "branch")
    if pin is not None:
        g = h.load[site] * K * pin
        par[0][site] = (g, g)
        rect = contract(h, rect, par)
    bounds, rows, over = h.screen(rect, par)
    require(len(over) == 0, "high")
    stages = []
    for stage in range(4):
        if not len(rows):
            return theta, stages, 0
        dom = vg.polar(h.physical(rect))
        d = h.slopes(dom, par)
        target = np.where(h.ph == 1, -1, 1)
        left = np.ones(N, bool)
        mixes = []
        for i in rows:
            w = adjoint(h, i, bounds, d)
            dirs, negative = signs(w, dom, site, *par[1:])
            left &= np.array(dirs) == target
            mixes.append(negative)
        idx = []
        for k, (a, b) in enumerate(par[0]):
            if k != site and left[k] and b != a:
                v = b if h.ph[k] == 1 else 0
                par[0][k] = (v, v)
                idx.append(k + 1)
        stages.append(len(idx))
        if not idx:
            break
        require(stage < 3, "incomplete sign check")
        rect = contract(h, rect, par)
        bounds, lo, _ = h.screen(rect, par)
        rows = np.intersect1d(rows, lo)
    require(list(rows) == [BUS] and left[site] and all(mixes), "sign proof")
    for k, (a, b) in enumerate(par[0]):
        if k != site:
            require(a == b == (h.load[k] * K if h.ph[k] == 1 else 0), "pattern")
    # At a fixed pump draw, minimize in ordinary draw first. On phase B
    # this fills the remaining capacity. On phase A it removes that draw.
    # With a tied share, replacing ordinary by heat lowers the voltage.
    if ind and h.ph[site] == 1:
        h.mix(right, right)
        par[0][site] = (h.load[site] * K, h.load[site] * K)
    elif ind:
        h.mix(UNIT, UNIT)
        amount = Fraction(h.load[site] * K * right, UNIT)
        require(int(amount) == amount, "independent power quantization")
        par[0][site] = (0, int(amount))
    else:
        h.mix(right, right)
    n = segment(h, rect, par)
    return theta, stages, n


def segment(h, rect, params, depth=0):
    """Prove a lower projection for a full interval of one remaining real load."""
    site = h.site
    rect = contract(h, rect, params, 3)
    a, b = params[0][site]
    j = int(np.flatnonzero(h.ports == BUS)[0])
    if int(rect[0, j]) + SOURCE > 95 * S // 100:
        return 1
    angle = (
        (int(rect[0, j + N]) + int(rect[1, j + N]))
        * S
        // (2 * SOURCE + int(rect[0, j]) + int(rect[1, j]))
    )
    p, d = h.low_planes(np.array([BUS]), angle)
    cloud, inv = h.prep(rect, params)
    lam = vg.rounded((p / S) @ inv)
    score = h.extreme(
        cloud,
        np.zeros_like(p),
        lam,
        planes=p,
        rhs=d + h.shift,
        gamma=np.array([S], dtype=Z),
        low=True,
    )[0, 0]
    if score < 0:
        return 1
    require(depth < 24 and a + 1 < b, "unresolved interval")
    count = 0
    c = (a + b) // 2
    for interval in ((a, c), (c, b)):
        w = list(params[0])
        w[site] = interval
        count += segment(h, rect, (w, *params[1:]), depth + 1)
    return count


def point(h, model, share, usage, net, violation=True):
    """All B at capacity, except the special customer whose total is specified."""
    h.mix(share, share)
    f = profile(h, K, "B", {})
    f[h.site] = Fraction(K * usage, UNIT)
    obs, theta = h.enclose(K, model, f)
    lo, hi = map(int, obs[BUS])
    if violation:
        require(hi < MIN, "no verified low-voltage violation")
    else:
        require(obs[:, 0].min() > MIN and obs[:, 1].max() < vg.LIMIT, "endpoint")
    print(
        f"{model} LOAD{h.site + 1} at {float(usage) / UNIT:g}, share {float(share) / UNIT:.9f}, "
        f"639B [{lo / S:.13f}, {hi / S:.13f}], theta {theta}",
        flush=True,
    )
    if net is None:
        return
    from eu_measured import MeasuredGrid, mp_check, pf_to_t

    # Independent network parser and complex-voltage iteration. At the mixed
    # port, reactive coefficients are weighted by nominal reactive power.
    tau = np.full(N, pf_to_t(0.95))
    fp = np.tile(np.array(C) / 100, (N, 1))
    fq = fp.copy()
    a = float(share) / UNIT
    p, q = (np.array(v) / 100 for v in MODELS[model])
    j = h.site
    x = tau[j] * (1 - a)
    y = pf_to_t(0.84) * a
    tau[j] = x + y
    fp[j] = (1 - a) * fp[j] + a * p
    fq[j] = (x * fq[j] + y * q) / tau[j]
    grid = MeasuredGrid(net, fp, fq, base_t=tau)
    require(
        np.array_equal(h.ports, grid.bus) and np.array_equal(np.rint(grid.p * 100), h.load),
        "inputs",
    )
    mi, ma, _, res = mp_check(net, grid, "1.52", np.asarray(f, dtype=float) / K, tau, 0.95)
    for v, (low, high) in [(mi, obs.min(axis=0)), (ma, obs.max(axis=0))]:
        require(int(low) < v * S < int(high), "point mismatch")
    require(res < 1e-29, "40-digit residual")
    print(
        f"  40-digit min {float(mi):.12f} max {float(ma):.12f} residual {float(res):.3e}",
        flush=True,
    )


def reject_tail(h, left, usage, net):
    """A fixed dispatch violates 639B for every tied share from left to one."""
    h.mix(left, UNIT)
    params = (h.weights(K), *MODELS["labels"])
    box, theta = h.root(params)
    require(np.all(box[0] < 0) and np.all(box[1] > 0), "path")
    f = profile(h, K, "B", {})
    f[h.site] = Fraction(K * usage, UNIT)
    fixed = (h.weights(K, f), *params[1:])
    box = contract(h, box, fixed)
    volts, _, _ = h.screen(box, fixed)
    dom = vg.polar(h.physical(box))
    w = adjoint(h, BUS, volts, h.slopes(dom, fixed))
    require(signs(w, dom, h.site, *fixed[1:])[1], "mix derivative")
    print(f"Tail from {left / UNIT} decreases at 639B, theta {theta}")
    point(h, "labels", left, usage, net)


def shares(h, net):
    h.select(29)
    for pin in (None, 0, 1):
        bound = 664876 if pin is None else 855935
        print("LOAD29 tied", bound / UNIT, "pin", pin, prove(h, bound, pin=pin), flush=True)
    reject_tail(h, 664877, 378000, net)
    reject_tail(h, 855936, UNIT, net)
    for usage in (0, 500000, UNIT):
        point(h, "labels", 750000, usage, net, usage == 500000)
    for model in ("nominal", "swapped"):
        point(h, model, 750000, 500000, net, False)


def placement(h, net):
    for name, limits in LIMITS.items():
        n = 0
        peak = 0
        for number in range(1, N + 1):
            h.select(number)
            if number not in limits:
                h.mix(0, UNIT)
                theta, _ = h.pass_box(K, name, 95, False, profile(h, K, "B", {}))
                n += 1
                peak = max(peak, theta)
                continue
            # 1 tenth W = 10 centiwatts, converted to a share in millionths.
            amount = limits[number]
            full = h.load[h.site] * K
            low = Fraction(amount * 10 * UNIT**2, full)
            high = Fraction((amount + 1) * 10 * UNIT**2, full)
            check = prove(h, low, ind=True, model=name)
            print(name, "LOAD", number, "passes through W", amount / 10, check, flush=True)
            share, usage = (high, UNIT) if h.ph[h.site] == 1 else (UNIT, high)
            point(h, name, share, usage, net)
        require(n + len(limits) == N, "site count")
        print(name, "all mixtures pass at", n, "sites, maximum theta there", peak, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--mode", choices=("all", "shares", "placement"), default="all")
    parser.add_argument("--crosscheck", action="store_true")
    args = parser.parse_args()
    net = None
    if args.crosscheck:
        from eu_measured import feeder

        net = feeder(args.archive)
    with TemporaryDirectory() as td:
        h = Single(args.archive, vg.compile_kernel(Path(td)))
        if args.mode != "placement":
            shares(h, net)
        if args.mode != "shares":
            placement(h, net)


if __name__ == "__main__":
    main()
