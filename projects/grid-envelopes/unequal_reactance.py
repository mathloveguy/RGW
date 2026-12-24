"""R5 follow-up: unequal phase reactances on the three-phase feeder of UNEQUAL.md.

Prints every number in UNEQUAL_REACTANCE.md. Floating-point evaluation of all
vertices plus random interior points: numerical evidence, not a proof.
Needs numpy. Run: OMP_NUM_THREADS=1 python3 unequal_reactance.py
"""

from itertools import permutations, product

import numpy as np

S, R0 = 230.0, 0.40                     # volts, ohms: the values used in UNEQUAL.md
PQ = 0.0141 * S**2 / R0                 # upper power level of UNEQUAL.md, 1864.7 W
ROT = np.exp(2j * np.pi / 3)
U = np.array([1, ROT**2, ROT])          # phase j+1 lags phase j by 120 degrees
SIGNS = np.array(list(product((-1, 1), repeat=3)), float)
RANK = ("lowest", "middle", "highest")


def imbalance(p, z, zn):
    """Negative-sequence volts. p in W (export positive), z phase ohms, zn neutral ohms."""
    p, z, e = np.asarray(p, float), np.asarray(z, complex), S * U
    v = np.broadcast_to(e, np.broadcast_shapes(p.shape, z.shape)).copy()
    for _ in range(80):
        i = p / v.conj()
        new = e + z * i + zn * i.sum(-1, keepdims=True)
        gap, v = abs(new - v).max(), new
        if gap < 1e-12:
            break
    # Same requirement as R5: a converged solution with every phase in 200-260 V.
    if not (gap < 1e-9 and abs(v).min() >= 200 and abs(v).max() <= 260):
        raise ArithmeticError("no accepted voltage solution")
    return abs((v * U).sum(-1)) / 3


def neutral(k, same=True):
    """0.40 ohm return, with the mean phase X/R (default) or purely resistive."""
    return R0 * (1 + 1j * k) if same else R0 + 0j


def fixed_mean(k, e):
    """Six orders of the reactances X(1-e), X, X(1+e), in units of R0."""
    return np.array(list(permutations((k * (1 - e), k, k * (1 + e)))))


def table(p, x, zn, r=1.0):
    """Imbalance for each reactance row (first axis) and each sign pattern."""
    return imbalance(p * SIGNS[None], (R0 * (r + 1j * x))[:, None], zn)


def pattern(n, x):
    a, b = np.unravel_index(n.argmax(), n.shape)
    s = SIGNS[b]
    if abs(s.sum()) == 3:
        return "equal signs"
    j = int(np.flatnonzero(s != np.sign(s.sum()))[0])
    order = np.argsort(np.argsort(x[a]))
    return (f"one {'export' if s[j] > 0 else 'import'} on {RANK[order[j]]} X, "
            f"lagging phase {RANK[order[(j + 1) % 3]]}")


EXPECTED = "one export on middle X, lagging phase highest"


def worst(p, k, e, same=True):
    x = fixed_mean(k, e)
    n = table(p, x, neutral(k, same))
    return n.max(), pattern(n, x)


def mean_only(p, k, same=True):
    return table(p, np.full((1, 3), k), neutral(k, same)).max()


def bisect(f, lo, hi, steps=45):
    """Switch point of a predicate that is False at lo and True at hi."""
    assert not f(lo) and f(hi)
    for _ in range(steps):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(mid) else (mid, hi)
    return (lo + hi) / 2


def cap(f):
    return bisect(lambda p: f(p) > 1, 100.0, 1500.0)


def independent(k, e):
    """All eight ways to put each reactance at X(1-e) or X(1+e)."""
    return k * (1 + e * SIGNS)


def independent_import(p, k, e, same):
    x = independent(k, e)
    return "import" in pattern(table(p, x, neutral(k, same)), x)


def newton(p, z, zn):
    """Second solver: Newton on the six real voltage parts, matrix form of the circuit."""
    a, e = np.linalg.inv(np.diag(z) + zn), S * U

    def miss(y):
        v = y[:3] + 1j * y[3:]
        g = (a @ (v - e)) * v.conj() - p
        return np.r_[g.real, g.imag]

    y = np.r_[e.real, e.imag]
    for _ in range(12):
        jac = np.array([(miss(y + d) - miss(y - d)) / 2e-3 for d in 1e-3 * np.eye(6)]).T
        y = y - np.linalg.solve(jac, miss(y))
    assert abs(miss(y)).max() < 1e-8
    return abs(((y[:3] + 1j * y[3:]) * U).sum()) / 3


def import_wins(p, k, e, same):
    return "import" in worst(p, k, e, same)[1]


def main():
    rng = np.random.default_rng(5)
    print("1. Reproduce R5 (no reactance)")
    r5 = np.array(list(permutations((0.95, 1, 1.05))))
    n = lambda p: imbalance(p * SIGNS[None], R0 * r5[:, None], R0).max()
    flat = lambda p: imbalance(p * SIGNS, np.full(3, R0), R0).max()
    print(f"   850 W equal {flat(850):.8f} V, 0.38/0.40/0.42 {n(850):.8f} V")
    print(f"   caps {cap(flat):.5f} W and {cap(n):.5f} W")
    assert abs(flat(850) - 0.99223928) < 1e-8 and abs(n(850) - 1.00369573) < 1e-8

    print("2. Fixed-mean reactance, neutral with the mean X/R")
    print("   X/R spread  mean-model V  true V  mean cap  true cap  cap too high  rule 0.87*e*k/(1+k^2)")
    for k in (0.1, 0.25, 0.5, 1.0):
        cm = cap(lambda p: mean_only(p, k))
        for e in (0.05, 0.20, 0.50):
            v, pat = worst(850, k, e)
            c = cap(lambda p: worst(p, k, e)[0])
            assert pat == EXPECTED
            print(f"   {k:4.2f} {e:4.0%}  {mean_only(850, k):.4f}  {v:.4f}  {cm:.1f}  {c:.1f}"
                  f"  {cm / c - 1:6.1%}  {3**.5 / 2 * e * k / (1 + k * k):6.1%}")

    print("3. Pattern scan, X/R 0.05-1.50, spread 1-100%, two powers, two neutrals")
    bad = total = 0
    lift = np.inf
    for same, p, k, e in product((True, False), (850, PQ), np.arange(1, 31) / 20,
                                 np.arange(1, 101) / 100):
        total += 1
        x = fixed_mean(k, e)
        t = table(p, x, neutral(k, same))
        bad += pattern(t, x) != EXPECTED
        # Smallest rise over the mean-reactance answer for any single feeder arrangement.
        lift = min(lift, t.max(1).min() / mean_only(p, k, same) - 1)
    print(f"   {total} cases, {bad} not '{EXPECTED}'")
    print(f"   smallest rise over the mean model for any one arrangement: {lift:.2e} (positive = mean unsafe)")

    print("4. Where one import first wins, for any spread up to 100%")
    grid = np.arange(1, 101) / 100
    for same, p in product((True, False), (850, PQ)):
        k = bisect(lambda q: any(import_wins(p, q, e, same) for e in grid), 1.5, 3.0, 14)
        print(f"   neutral {'mean X/R ' if same else 'resistive'} {p:6.1f} W: X/R = {k:.3f}")
    for p in (850, PQ):
        e = bisect(lambda e: import_wins(p, 3.0, e, True), 0.01, 0.30)
        print(f"   X/R = 3, mean-X/R neutral, {p:.1f} W: spread {e:.4%}, then {worst(p, 3.0, e + .001)[1]}")

    print("   tiny-power check of the rule 'middle while lowest X < sqrt(3) R' (1 W)")
    for k in (2.0, 3.0):
        e = bisect(lambda e: "middle X" in worst(1.0, k, e)[1].split(",")[0], 0.02, 0.9, 30)
        print(f"   X/R = {k:.0f}: switch at {e:.2%}, rule {1 - 3**.5 / k:.2%}")

    print("5. Same +/-0.02 ohm spread, 850 W")
    a, b, c = flat(850), n(850), worst(850, 0.25, 0.2)[0]
    m = mean_only(850, 0.25)
    print(f"   in R (R5): +{b / a - 1:.2%} volts; in X (0.08/0.10/0.12): +{c / m - 1:.2%} volts")

    print("6. Order of the reactances along the phases, X = 0.08/0.10/0.12 ohm, 850 W")
    for x in ((0.2, 0.25, 0.3), (0.3, 0.25, 0.2)):
        t = table(850, np.array([x]), neutral(0.25))
        print(f"   phases 1,2,3 = {x} x 0.4: {t.max():.4f} V, {pattern(t, np.array([x]))}")

    print("7. Independent reactances, neutral as before")
    x = independent(0.25, 0.2)
    t = table(850, x, neutral(0.25))
    a, b = np.unravel_index(t.argmax(), t.shape)
    print(f"   X/R 0.25, 20%, 850 W: worst {t.max():.4f} V at X/R {x[a]}, signs {SIGNS[b]};"
          f" all highest {t[-1].max():.4f} V")
    ct = cap(lambda p: table(p, x, neutral(0.25)).max())
    ch = cap(lambda p: table(p, x[-1:], neutral(0.25)).max())
    print(f"   caps: true {ct:.1f} W, all highest {ch:.1f} W ({ch / ct - 1:.1%} too high)")
    for same, p in product((True, False), (850, PQ)):
        e = bisect(lambda e: independent_import(p, 1.0, e, same), 0.05, 0.95)
        later = all(independent_import(p, 1.0, f, same) for f in np.arange(e + .001, 1, .005))
        k = bisect(lambda q: independent_import(p, q, 1.0, same), 0.3, 1.0, 20)
        print(f"   neutral {'mean X/R ' if same else 'resistive'} {p:6.1f} W: one import wins at X/R 1"
              f" from spread {e:.2%} (stays to 100%: {later}); at 100% spread from X/R {k:.3f}")
    low = sum(independent_import(p, k, e, same) for same, p, k, e in product(
        (True, False), (850, PQ), np.arange(1, 58) / 100, np.arange(1, 51) / 50))
    print(f"   X/R 0.01-0.57, spread 2-100%: one import worst in {low} of {4 * 57 * 50} cases")

    print("8. Both unequal: R 0.38/0.40/0.42 and X 0.08/0.10/0.12, any orders, 850 W")
    x = fixed_mean(0.25, 0.2)
    pairs = [(r, y) for r in r5 for y in x]
    both = np.array([r + 1j * y for r, y in pairs])
    t = imbalance(850 * SIGNS[None], R0 * both[:, None], neutral(0.25))
    a, b = np.unravel_index(t.argmax(), t.shape)
    print(f"   worst {t.max():.4f} V (+{t.max() / m - 1:.2%}), R {pairs[a][0]}, X/R {pairs[a][1]}, signs {SIGNS[b]}")

    exports = 0
    for er in np.arange(1, 31) / 100:
        z = np.array([1 + er * np.array(q) + 1j * y for q in permutations((-1, 0, 1)) for y in x])
        q = imbalance(850 * SIGNS[None], R0 * z[:, None], neutral(0.25))
        exports += SIGNS[np.unravel_index(q.argmax(), q.shape)[1]].sum() == -1
    print(f"   R spread 1-30% with the same X spread: one export worst in {exports} of 30")

    print("9. Random interior points against the vertex maximum")
    over, count = -np.inf, 0
    cases = [(k, e, p, s) for k in (0.1, 0.25, 0.5, 1.0) for e in (0.05, 0.2, 0.5, 1.0)
             for p in (850, PQ) for s in (True, False)] + [(3.0, 0.3, 850, True)]
    for k, e, p, same in cases:
        # Uniform weights on the six orders fill the fixed-mean hexagon.
        y = rng.dirichlet(np.full(6, 0.4), 20000) @ fixed_mean(k, e)
        load = p * rng.uniform(-1, 1, (20000, 3))
        near = rng.random((20000, 3)) < 0.6          # push many powers to their limits
        load = np.where(near, p * np.sign(load), load)
        over = max(over, (imbalance(load, R0 * (1 + 1j * y), neutral(k, same))
                          / worst(p, k, e, same)[0]).max())
        count += 20000
    free = -np.inf
    for k, e in ((0.25, 0.2), (1.0, 0.3), (1.0, 0.6)):
        y = k * (1 + e * np.clip(rng.uniform(-1.5, 1.5, (20000, 3)), -1, 1))
        load = 850 * np.clip(rng.uniform(-2, 2, (20000, 3)), -1, 1)
        top = table(850, independent(k, e), neutral(k)).max()
        free = max(free, (imbalance(load, R0 * (1 + 1j * y), neutral(k)) / top).max())
    print(f"   independent reactances, 60000 points: largest ratio minus one {free - 1:.1e}")
    w = rng.dirichlet(np.full(36, 0.1), 20000) @ both
    load = 850 * np.clip(rng.uniform(-2, 2, (20000, 3)), -1, 1)
    top = (imbalance(load, R0 * w, neutral(0.25)) / t.max()).max()
    print(f"   {count} points in {len(cases)} cases: largest ratio {over:.6f}")
    print(f"   both unequal, 20000 points: largest ratio {top:.6f}")
    print("10. Second solver (Newton), 850 W, all vertices")
    for k, e in ((0.25, 0.2), (1.0, 0.5), (3.0, 0.16)):
        second = max(newton(850 * q, R0 * (1 + 1j * y), neutral(k))
                     for q in SIGNS for y in fixed_mean(k, e))
        print(f"   X/R {k}, {e:.0%}: {second:.10f} V, difference {abs(second - worst(850, k, e)[0]):.1e} V")


if __name__ == "__main__":
    main()