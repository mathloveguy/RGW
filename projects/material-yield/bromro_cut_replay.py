"""Top-down feasibility on physical cut positions. No strict-region code or OR tools."""

from functools import cache
from fractions import Fraction
from zipfile import ZipFile
import sys
from csv import DictReader
from pathlib import Path


def solve(archive, n, k):
    q, g = k.denominator, k.numerator
    data = iter(map(int, ZipFile(archive).read(f"bromro2-main/Instances/bromro/{n}.txt").split()))

    def take(m):
        return [next(data) for _ in range(m)]

    P = next(data)
    counts = take(P)
    order = []
    for p, m in enumerate(counts):
        order += [(p, a * q, b * q) for a, b in zip(take(m), take(m))]
    take(2 * next(data))
    stock = []
    for p, m in enumerate(take(P)):
        stock += [(p, a * q, b * q, a * b * c) for a, b, c in zip(take(m), take(m), take(m))]
    full = 2 ** len(order) - 1

    def subsets(mask):
        m = mask
        while m:
            yield m
            m = (m - 1) & mask

    @cache
    def info(mask):
        items = [v for i, v in enumerate(order) if mask & (1 << i)]
        p = items[0][0]
        future = sum(1 << i for i, v in enumerate(order) if mask & (1 << i) and v[0] > p)
        return (
            p,
            future,
            max(a for t, a, b in items),
            max(b for t, a, b in items),
            sum(a * b for t, a, b in items),
        )

    @cache
    def pack(w, h, mask, axes=3):
        p, f, mw, mh, area = info(mask)
        if w < mw or h < mh or w * h < area:
            return False
        if mask.bit_count() == 1:
            return (w == mw or w >= mw + g) and (h == mh or h >= mh + g)
        # Peel a genuine right/top remnant carrying solely future parts. Its
        # remaining sibling may peel just one more on the perpendicular axis.
        # With all parts due now perform arbitrary productive guillotine cuts.
        groups = f if f else mask
        for b in subsets(groups):
            a = mask ^ b
            if not a or (not f and a > b):
                continue
            _, _, wa, ha, _ = info(a)
            _, _, wb, hb, _ = info(b)
            if not f or axes & 1:
                for cut in range(wa, w - g - wb + 1):
                    if pack(cut, h, a, axes & 2 if f else 3) and pack(w - g - cut, h, b):
                        return True
            if not f or axes & 2:
                for cut in range(ha, h - g - hb + 1):
                    if pack(w, cut, a, axes & 1 if f else 3) and pack(w, h - g - cut, b):
                        return True
        return False

    # For one sheet with specified mask insist on stock-period use, inherited expiry.
    history = {(0, 0): 0}
    first = None
    for t in range(P):
        due = sum(1 << i for i, (p, *_) in enumerate(order) if p == t)
        horizon = sum(1 << i for i, (p, *_) in enumerate(order) if t <= p <= t + 3)
        for p, w, h, c in stock:
            if t != p:
                continue
            possible = [m for m in subsets(horizon) if m & due and pack(w, h, m)]
            ns = history.copy()
            for (mask, initial), cost in history.items():
                for m in possible:
                    if mask & m:
                        continue
                    state = m | mask, initial + (c if t == 0 else 0)
                    ns[state] = min(ns.get(state, 10**9), cost + c)
            history = ns
        history = {k: v for k, v in history.items() if k[0] & due == due}
        if t == 0:
            first = min((f for m, f in history), default=None)
        if not history:
            break
    return first, min(history.values(), default=None), history.get((full, first))


def at(row, k):
    a, b = Fraction(row["min_k"]), Fraction(row["max_k"])
    return (a < k or a == k and row["min_included"] == "1") and (
        k < b or k == b and row["max_included"] == "1"
    )


if __name__ == "__main__":
    archive = Path(sys.argv[1])
    table = (
        Path(sys.argv[2])
        if len(sys.argv) > 2
        else Path(__file__).with_name("bromro_guillotine.csv")
    )
    with table.open() as f:
        records = list(DictReader(f))
    count = 0
    for n in [2, 1, 21, 7]:
        for k in map(Fraction, ["0", "1/8", "1/3", "4/11", "2/5", "3/7", "1/2", "4/7", "2/3", "1"]):
            (row,) = [r for r in records if int(r["instance"]) == n and at(r, k)]
            expected = tuple(int(row[key]) if row[key] else None for key in "FJC")
            actual = solve(archive, n, k)
            if actual != expected:
                raise ValueError((n, k, actual, expected))
            count += 1
    print("PASS", count, "independent comparisons of F, J and C")
