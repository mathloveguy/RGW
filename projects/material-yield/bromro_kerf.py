"""Exact purchase costs for small Birgin--Romao--Ronconi benchmark instances."""

import argparse
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from zipfile import ZipFile

ARCHIVE_SHA = "b1f82016106661e3bae6ee5811cc937ea64e3f7b49fd0d5faad33d48495444b7"


def load(path, number):
    if sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError("unexpected benchmark archive")
    with ZipFile(path) as archive:
        raw = archive.read(f"bromro2-main/Instances/bromro/{number}.txt")
    values = iter(map(int, raw.split()))

    def take(n):
        return [next(values) for _ in range(n)]

    periods = next(values)
    counts = take(periods)
    items = [list(zip(take(n), take(n))) for n in counts]
    catalog_size = next(values)
    catalog = list(zip(take(catalog_size), take(catalog_size)))
    if not all(
        any(a <= w and b <= h for a, b in catalog)
        for period in items
        for w, h in period
    ):
        raise ValueError(
            "an ordered part cannot fit a catalogue item inside its envelope"
        )
    stock = [list(zip(take(n), take(n), take(n))) for n in take(periods)]
    return items, stock


def subsets(mask):
    sub = mask
    while sub:
        yield sub
        sub = (sub - 1) & mask
    yield 0


def frontier(options):
    """Keep only coordinatewise minimal enclosing boxes, with one witness each."""
    best_height = float("inf")
    out = {}
    for w, h in sorted(options):
        if h < best_height:
            out[w, h] = options[w, h]
            best_height = h
    return out


def compact(length, arcs, gap):
    """Longest paths yield the least coordinates satisfying the chosen separations."""
    starts = [0] * len(length)
    for _ in length:
        changed = False
        for left, right in arcs:
            low = starts[left] + length[left] + gap
            if low > starts[right]:
                starts[right] = low
                changed = True
        if not changed:
            return starts
    return None  # positive-length cycle


def solve(items, stock, kerf, expiry):
    if kerf < 0 or expiry < 0:
        raise ValueError("kerf and expiry must be nonnegative")
    scale, gap = kerf.denominator, kerf.numerator
    dims = [(w * scale, h * scale) for period in items for w, h in period]
    if max(map(len, items)) > 4:
        raise ValueError("reference solver limited to four items due per period")
    masks = []
    start = 0
    for period in items:
        masks.append(((1 << len(period)) - 1) << start)
        start += len(period)
    full = (1 << len(dims)) - 1

    @lru_cache(None)
    def cutting_area(mask):
        ids = [i for i in range(len(dims)) if mask >> i & 1]
        widths, heights = zip(*(dims[i] for i in ids))
        pairs = list(combinations(range(len(ids)), 2))
        options = {}
        for choices in product(range(4), repeat=len(pairs)):
            arcs = [[], []]
            for (a, b), choice in zip(pairs, choices):
                arcs[choice // 2].append((b, a) if choice % 2 else (a, b))
            x = compact(widths, arcs[0], gap)
            y = compact(heights, arcs[1], gap)
            if x is None or y is None:
                continue
            size = (
                max(v + w for v, w in zip(x, widths)),
                max(v + h for v, h in zip(y, heights)),
            )
            options[size] = ("items", tuple(zip(ids, x, y)))
        return frontier(options)

    def join(a, b, axis):
        if not b:
            return a
        (w, h), tree = a
        (v, t), child = b
        if axis == "right":
            return (w + gap + v, max(h, t)), (axis, tree, child)
        return (max(w, v), h + gap + t), (axis, tree, child)

    @lru_cache(None)
    def remnant(mask):
        p = next(p for p, m in enumerate(masks) if m & mask)
        current = mask & masks[p]
        future = mask ^ current
        options = {}
        for branch in subsets(future):
            other = future ^ branch
            for b0 in remnant(branch).items() if branch else [None]:
                for b1 in remnant(other).items() if other else [None]:
                    for a in cutting_area(current).items():
                        for first, second in [("right", "top"), ("top", "right")]:
                            size, tree = join(join(a, b0, first), b1, second)
                            options[size] = tree
        return frontier(options)

    # Map a purchased subset of items to its minimum total cost and construction.
    # Preserve separate first-period spends for the cheapest-first comparison.
    plans = {(0, 0): (0, ())}
    first_cost = None
    for p, objects in enumerate(stock):
        eligible = sum(masks[p : p + expiry + 1])
        for j, (w, h, unit) in enumerate(objects):
            cost = w * h * unit
            patterns = {}
            for mask in subsets(eligible):
                if mask & masks[p]:
                    fit = next(
                        (
                            tree
                            for (v, t), tree in remnant(mask).items()
                            if v <= w * scale and t <= h * scale
                        ),
                        None,
                    )
                    if fit is not None:
                        patterns[mask] = (p, j, fit)
            updated = plans.copy()
            for (served, first_spend), (spent, witness) in plans.items():
                for mask, tree in patterns.items():
                    if served & mask:
                        continue
                    key = (served | mask, first_spend + (cost if p == 0 else 0))
                    if spent + cost < updated.get(key, (float("inf"),))[0]:
                        updated[key] = (spent + cost, witness + (tree,))
            plans = updated
        plans = {key: v for key, v in plans.items() if key[0] & masks[p] == masks[p]}
        if p == 0:
            first_cost = min((k[1] for k in plans), default=None)
    cheapest = min((v for (m, f), v in plans.items() if m == full), default=(None, ()))
    restricted = plans.get((full, first_cost), (None, ()))
    cutting_area.cache_clear()
    remnant.cache_clear()
    return first_cost, cheapest, restricted


def verify(items, stock, kerf, expiry, solution, first_cost=None):
    """Read a witness bottom-up, checking cut periods, coordinate gaps, stock and cost."""
    total, purchases = solution
    if total is None:
        return
    scale, gap = kerf.denominator, kerf.numerator
    parts = [
        (p, w * scale, h * scale) for p, order in enumerate(items) for w, h in order
    ]
    seen_parts, seen_stock = set(), set()
    cost = initial = 0

    def read(tree, root_period):
        # Peel the (last-built, hence first-cut) outer strip, then the other strip.
        children = {}
        while tree[0] != "items":
            axis, inner, child = tree
            assert axis in ("right", "top") and axis not in children
            children[axis] = read(child, root_period)
            tree = inner
        rectangles = []
        current = None
        for i, x, y in tree[1]:
            p, w, h = parts[i]
            assert i not in seen_parts and x >= 0 and y >= 0
            assert current in (None, p) and root_period <= p <= root_period + expiry
            seen_parts.add(i)
            current = p
            for u, v, a, b in rectangles:
                assert (
                    x + w + gap <= u
                    or u + a + gap <= x
                    or y + h + gap <= v
                    or v + b + gap <= y
                )
            rectangles.append((x, y, w, h))
        w = max(x + a for x, y, a, b in rectangles)
        h = max(y + b for x, y, a, b in rectangles)
        for axis, (p, a, b) in reversed(list(children.items())):
            assert p > current
            if axis == "right":
                w, h = w + gap + a, max(h, b)
            else:
                w, h = max(w, a), h + gap + b
        return current, w, h

    for p, j, tree in purchases:
        assert (p, j) not in seen_stock
        seen_stock.add((p, j))
        origin, w, h = read(tree, p)
        W, H, c = stock[p][j]
        assert origin == p and w <= W * scale and h <= H * scale
        cost += W * H * c
        if p == 0:
            initial += W * H * c
    assert seen_parts == set(range(len(parts))) and cost == total
    assert first_cost is None or initial == first_cost


# Primary objective in Tables 4--5 at xi = 0,1,2,3. See the note for the selection.
SOURCE = {
    1: (592, 477, 477, 477),
    2: (712, 412, 262, 262),
    7: (885, 375, 375, 360),
    8: (885, 495, 375, 360),
    11: (1371, 542, 542, 300),
    12: (2261, 1181, 698, 528),
    13: (2234, 946, 918, 504),
    16: (1751, 1024, 1024, 760),
    18: (1750, 992, 992, 836),
    19: (1483, 937, 541, 429),
    20: (1982, 1166, 869, 648),
    21: (1608, 308, 308, 170),
    22: (900, 343, 343, 343),
}


def checked(items, stock, k, expiry):
    first, joint, limited = solve(items, stock, k, expiry)
    verify(items, stock, k, expiry, joint)
    verify(items, stock, k, expiry, limited, first)
    return first, joint, limited


def sweep(archive):
    print("instance  kerf interval  cheapest-first-spend  joint-cost  conditional-cost")
    for n in range(1, 26):
        items, stock = load(archive, n)
        count = sum(map(len, items))
        if count > 10:
            continue
        for expiry, expected in enumerate(SOURCE[n]):
            assert checked(items, stock, Fraction(0), expiry)[1][0] == expected
        ends = sorted({Fraction(i, j) for j in range(1, count) for i in range(j + 1)})
        runs = []
        for k in ends:
            first, joint, limited = checked(items, stock, k, len(items))
            cost = first, joint[0], limited[0]
            if not runs or cost != runs[-1][2]:
                runs.append([runs[-1][1] if runs else None, k, cost])
            else:
                runs[-1][1] = k
        for low, high, cost in runs:
            interval = f"( {low}, {high} ]" if low is not None else f"[ 0, {high} ]"
            print(n, interval, *cost, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument(
        "--sweep",
        action="store_true",
        help="verify source costs and all intervals through k=1",
    )
    parser.add_argument("--instances", type=int, nargs="+", default=[21])
    parser.add_argument(
        "--kerfs",
        type=Fraction,
        nargs="+",
        default=[Fraction(0), Fraction(1, 100), Fraction(1)],
    )
    parser.add_argument("--expiry", type=int, default=4)
    parser.add_argument("--trees", action="store_true")
    args = parser.parse_args()
    if args.sweep:
        sweep(args.archive)
        return
    for n in args.instances:
        items, stock = load(args.archive, n)
        for k in args.kerfs:
            first, joint, limited = checked(items, stock, k, args.expiry)
            print(n, k, first, joint[0], limited[0], flush=True)
            if args.trees:
                print("joint", joint[1], "conditional", limited[1], flush=True)


if __name__ == "__main__":
    main()
