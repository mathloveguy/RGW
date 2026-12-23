"""Exact-cost/bounded CP-SAT comparison for the Birgin--Romao--Ronconi archive."""

import json
from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from time import monotonic
from zipfile import ZipFile

from ortools.sat.python import cp_model

ARCHIVE_SHA = "b1f82016106661e3bae6ee5811cc937ea64e3f7b49fd0d5faad33d48495444b7"
SOURCE = {
    1: (592, 477, 477, 477),
    2: (712, 412, 262, 262),
    3: (534, 290, 290, 290),
    4: (None, 184, 136, 104),
    5: (None, 204, 194, 194),
    6: (1177, 716, 595, 374),
    7: (885, 375, 375, 360),
    8: (885, 495, 375, 360),
    9: (None, None, 1200, 600),
    10: (1881, 1299, 990, 799),
    11: (1371, 542, 542, 300),
    12: (2261, 1181, 698, 528),
    13: (2234, 946, 918, 504),
    14: (3111, 1567, 1567, 1320),
    15: (3834, 2284, 1563, 988),
    16: (1751, 1024, 1024, 760),
    17: (2204, 1385, 832, 585),
    18: (1750, 992, 992, 836),
    19: (1483, 937, 541, 429),
    20: (1982, 1166, 869, 648),
    21: (1608, 308, 308, 170),
    22: (900, 343, 343, 343),
    23: (1047, 344, 344, 312),
    24: (1445, 705, 705, 441),
    25: (1200, 924, 660, 418),
}


def load(path, instance, periods=None):
    if sha256(path.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError("unexpected benchmark archive")
    with ZipFile(path) as archive:
        values = iter(
            map(
                int,
                archive.read(f"bromro2-main/Instances/bromro/{instance}.txt").split(),
            )
        )

    def take(count):
        return [next(values) for _ in range(count)]

    total = next(values)
    pieces = [list(zip(take(n), take(n))) for n in take(total)]
    catalog_size = next(values)
    catalog = list(zip(take(catalog_size), take(catalog_size)))
    sheets = [list(zip(take(n), take(n), take(n))) for n in take(total)]
    # Instance 2 has three trailing tokens after its declared sheets.
    # The author reader uses the declared stock counts, as in Table 1.
    assert list(values) == ([4, 6, 1] if instance == 2 else [])
    assert all(
        any(a <= w and b <= h for a, b in catalog) for order in pieces for w, h in order
    )
    parts = [(p, w, h) for p, order in enumerate(pieces[:periods]) for w, h in order]
    stock = [
        (p, j, w, h, w * h * c)
        for p, order in enumerate(sheets[:periods])
        for j, (w, h, c) in enumerate(order)
    ]
    return parts, stock


def cost(stock, selected):
    return sum(stock[r][4] for r in selected)


def candidates(parts, stock, kerf, expiry, first_cost=None):
    """Cheap necessary tests for every purchase subset."""
    q, k = kerf.denominator, kerf.numerator
    areas = [(w * q + k) * (h * q + k) for _, w, h in parts]
    limits = [(w * q + k) * (h * q + k) for _, _, w, h, _ in stock]
    all_eligible = [
        {
            r
            for r, (p, _, W, H, _) in enumerate(stock)
            if p <= t <= p + expiry and w <= W and h <= H
        }
        for t, w, h in parts
    ]
    periods = sorted({p for p, _, _ in parts})
    found = []
    for bits in product((False, True), repeat=len(stock)):
        selected = tuple(r for r, b in enumerate(bits) if b)
        if not selected:
            continue
        if (
            first_cost is not None
            and sum(stock[r][4] for r in selected if stock[r][0] == 0) != first_cost
        ):
            continue
        # All assigned parts must have an eligible root. Each root needs a due part.
        eligible = [a.intersection(selected) for a in all_eligible]
        if any(not a for a in eligible):
            continue
        if any(
            not any(
                parts[i][0] == stock[r][0] and r in a for i, a in enumerate(eligible)
            )
            for r in selected
        ):
            continue
        if any(
            sum(stock[r][0] == p for r in selected) > sum(t == p for t, _, _ in parts)
            for p in periods
        ):
            continue
        # For any set of roots, the parts that cannot go outside it must fit in aggregate.
        # This is the weighted Hall condition and includes the prefix-area tests.
        if any(
            sum(areas[i] for i, a in enumerate(eligible) if a.issubset(group))
            > sum(limits[r] for r in group)
            for n in range(1, len(selected) + 1)
            for group in combinations(selected, n)
        ):
            continue
        found.append(selected)
    return sorted(found, key=lambda selected: (cost(stock, selected), selected))


@dataclass
class Region:
    active: object
    used: object
    x: object
    y: object
    w: object
    h: object
    cw: object
    ch: object
    right_first: object
    assignments: dict


def model_for(parts, stock, selected, kerf, expiry):
    """Fixed purchase subset; physical coordinates relative to each root's origin."""
    q, k = kerf.denominator, kerf.numerator
    scaled = [(p, w * q, h * q) for p, w, h in parts]
    max_w = max(stock[r][2] * q for r in selected)
    max_h = max(stock[r][3] * q for r in selected)
    model = cp_model.CpModel()
    # On the 32-part case, apply NoOverlap2D within each region. Separation
    # across regions is already enforced by the physical precuts.
    local_packing = len(parts) >= 25
    x = [model.new_int_var(0, max_w - w, f"x{i}") for i, (_, w, _) in enumerate(scaled)]
    y = [model.new_int_var(0, max_h - h, f"y{i}") for i, (_, _, h) in enumerate(scaled)]
    # Integer slots encode identical-part ordering; a tie is sorted by x/y.
    slot_choices = [[] for _ in parts]
    regions = {}
    root_assignments = {}
    last = max(p for p, _, _ in parts)

    def region(root, path):
        p, _, W, H, _ = stock[root]
        t = p + len(path)
        W, H = W * q, H * q
        name = f"r{root}{path}"
        a = model.new_bool_var(f"{name}active")
        u = model.new_bool_var(f"{name}used")
        rx = model.new_int_var(0, W, f"{name}x")
        ry = model.new_int_var(0, H, f"{name}y")
        w = model.new_int_var(0, W, f"{name}w")
        h = model.new_int_var(0, H, f"{name}h")
        cw = model.new_int_var(0, W, f"{name}cw")
        ch = model.new_int_var(0, H, f"{name}ch")
        rf = model.new_bool_var(f"{name}rightfirst")
        count = len(regions)
        assignments = {}
        model.add(rx + w <= W)
        model.add(ry + h <= H)
        model.add(w >= a)
        model.add(h >= a)
        model.add(w <= W * a)
        model.add(h <= H * a)
        model.add(cw <= W * u)
        model.add(ch <= H * u)
        model.add(cw <= w)
        model.add(ch <= h)
        model.add(rf <= u)
        for i, (due, iw, ih) in enumerate(scaled):
            if due != t or iw > W or ih > H:
                continue
            b = model.new_bool_var(f"{name}part{i}")
            assignments[i] = b
            slot_choices[i].append((count, b))
            root_assignments[root].setdefault(i, []).append(b)
            model.add(x[i] >= rx).only_enforce_if(b)
            model.add(y[i] >= ry).only_enforce_if(b)
            model.add(x[i] + iw <= rx + cw).only_enforce_if(b)
            model.add(y[i] + ih <= ry + ch).only_enforce_if(b)
        model.add_max_equality(u, list(assignments.values()) or [0])
        if local_packing:
            xi, yi = [], []
            for i, b in assignments.items():
                _, iw, ih = scaled[i]
                xi.append(
                    model.new_optional_fixed_size_interval_var(
                        x[i], iw + k, b, f"{name}xi{i}"
                    )
                )
                yi.append(
                    model.new_optional_fixed_size_interval_var(
                        y[i], ih + k, b, f"{name}yi{i}"
                    )
                )
            model.add_no_overlap_2d(xi, yi)
        node = Region(a, u, rx, ry, w, h, cw, ch, rf, assignments)
        regions[root, path] = node
        if t == min(last, p + expiry):
            model.add(a == u)
            model.add(cw == w)
            model.add(ch == h)
            model.add(rf == 0)
            return node
        right = region(root, path + "R")
        top = region(root, path + "T")
        model.add_max_equality(a, [u, right.active, top.active])
        model.add(right.active <= u)
        # Without a right or top descendant, the entire extent belongs to the
        # cutting area. An unused remnant passes intact to its top child.
        model.add(cw == w).only_enforce_if([u, right.active.Not()])
        model.add(ch == h).only_enforce_if([u, top.active.Not()])
        model.add(rf == 0).only_enforce_if(right.active.Not())
        model.add(rf == 0).only_enforce_if(top.active.Not())
        model.add(right.x == rx + cw + k).only_enforce_if(right.active)
        model.add(right.y == ry).only_enforce_if(right.active)
        model.add(right.w + cw + k == w).only_enforce_if(right.active)
        model.add(right.h == h).only_enforce_if([right.active, rf])
        model.add(right.h == ch).only_enforce_if([right.active, rf.Not()])
        model.add(top.x == rx).only_enforce_if(top.active)
        model.add(top.y == ry + ch + k).only_enforce_if([top.active, u])
        model.add(top.h + ch + k == h).only_enforce_if([top.active, u])
        model.add(top.w == cw).only_enforce_if([top.active, rf])
        model.add(top.w == w).only_enforce_if([top.active, rf.Not()])
        model.add(top.y == ry).only_enforce_if([top.active, u.Not()])
        model.add(top.h == h).only_enforce_if([top.active, u.Not()])
        return node

    for r in selected:
        root_assignments[r] = {}
        root = region(r, "")
        model.add(root.used == 1)
        model.add(root.x == 0)
        model.add(root.y == 0)
        model.add(root.w == stock[r][2] * q)
        model.add(root.h == stock[r][3] * q)
    slots = []
    for i, choices in enumerate(slot_choices):
        model.add_exactly_one(b for _, b in choices)
        slot = model.new_int_var(0, len(regions) - 1, f"slot{i}")
        model.add(slot == sum(j * b for j, b in choices))
        slots.append(slot)
    # Swap indistinguishable copies without constraining other objects.
    for i, dims in enumerate(parts):
        previous = next((j for j in range(i - 1, -1, -1) if parts[j] == dims), None)
        if previous is not None:
            model.add(slots[previous] <= slots[i])
            same = model.new_bool_var(f"same{i}")
            model.add(slots[previous] == slots[i]).only_enforce_if(same)
            model.add(slots[previous] != slots[i]).only_enforce_if(same.Not())
            model.add(x[previous] <= x[i]).only_enforce_if(same)
    # All parts cut from a root must be separated by >= k, including those
    # on different branches or cut in different periods. Inflate by k on
    # the positive sides and use the exact optional-rectangle constraint.
    for r, assignments in root_assignments.items():
        xv, yv, areas = [], [], []
        for i, choices in assignments.items():
            _, w, h = scaled[i]
            b = model.new_bool_var(f"root{r}part{i}")
            model.add(b == sum(choices))
            xv.append(
                model.new_optional_fixed_size_interval_var(
                    x[i], w + k, b, f"root{r}xi{i}"
                )
            )
            yv.append(
                model.new_optional_fixed_size_interval_var(
                    y[i], h + k, b, f"root{r}yi{i}"
                )
            )
            areas.append((w + k) * (h + k) * b)
        if not local_packing:
            model.add_no_overlap_2d(xv, yv)
        model.add(sum(areas) <= (stock[r][2] * q + k) * (stock[r][3] * q + k))
    return model, regions, x, y


def extract(solver, regions, x, y):
    witness = []
    for (root, path), node in regions.items():
        if solver.value(node.active):
            witness.append(
                [
                    root,
                    path,
                    [
                        solver.value(getattr(node, name))
                        for name in ("x", "y", "w", "h", "cw", "ch", "right_first")
                    ],
                    [
                        [i, solver.value(x[i]), solver.value(y[i])]
                        for i, b in node.assignments.items()
                        if solver.value(b)
                    ],
                ]
            )
    return witness


def verify(parts, stock, selected, kerf, expiry, witness):
    """Check physical cuts top-down from full stock. No solver API involved."""
    q, k = kerf.denominator, kerf.numerator
    active = {(r, path): (dims, placements) for r, path, dims, placements in witness}
    assert len(active) == len(witness)
    assert len(set(selected)) == len(selected)
    seen_parts = set()
    seen_nodes = set()

    def walk(root, path, rectangle):
        p = stock[root][0]
        key = root, path
        dims, placements = active[key]
        x, y, w, h, cw, ch, rf = dims
        assert rectangle == (x, y, w, h) and w > 0 and h > 0
        assert 0 <= cw <= w and 0 <= ch <= h and rf in (0, 1)
        period = p + len(path)
        assert period <= p + expiry
        seen_nodes.add(key)
        for i, ix, iy in placements:
            due, pw, ph = parts[i]
            pw, ph = pw * q, ph * q
            assert i not in seen_parts and due == period
            assert x <= ix and ix + pw <= x + cw and y <= iy and iy + ph <= y + ch
            for j, jx, jy in placements:
                if j >= i:
                    continue
                _, jw, jh = parts[j]
                jw, jh = jw * q, jh * q
                assert (
                    ix + pw + k <= jx
                    or jx + jw + k <= ix
                    or iy + ph + k <= jy
                    or jy + jh + k <= iy
                )
            seen_parts.add(i)
        right = (root, path + "R") in active
        top = (root, path + "T") in active
        if not placements:
            assert path and top and not right and cw == ch == 0
            walk(root, path + "T", rectangle)
            return
        # Explicitly simulate the two ordered guillotine cuts.
        assert right or cw == w
        assert top or ch == h
        if rf:
            if right:
                walk(root, path + "R", (x + cw + k, y, w - cw - k, h))
            if top:
                walk(root, path + "T", (x, y + ch + k, cw, h - ch - k))
        else:
            if top:
                walk(root, path + "T", (x, y + ch + k, w, h - ch - k))
            if right:
                walk(root, path + "R", (x + cw + k, y, w - cw - k, ch))

    for root in selected:
        _, _, W, H, _ = stock[root]
        walk(root, "", (0, 0, W * q, H * q))
    assert seen_nodes == set(active) and seen_parts == set(range(len(parts)))


def test_subset(parts, stock, selected, kerf, expiry, seconds):
    model, regions, x, y = model_for(parts, stock, selected, kerf, expiry)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 1
    solver.parameters.max_memory_in_mb = 1200
    solver.parameters.random_seed = 42
    status = solver.solve(model)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        witness = extract(solver, regions, x, y)
        verify(parts, stock, selected, kerf, expiry, witness)
        return "feasible", witness
    if status == cp_model.INFEASIBLE:
        return "infeasible", None
    if status == cp_model.UNKNOWN:
        return "unknown", None
    raise RuntimeError(solver.response_stats())


def run(parts, stock, kerf, expiry, seconds, first_cost=None, cache=None):
    """Test purchase sets in increasing cost, recording all unresolved lower sets."""
    start = monotonic()
    cache = {} if cache is None else cache
    unresolved = []
    tested = []
    for selected in candidates(parts, stock, kerf, expiry, first_cost):
        price = cost(stock, selected)
        record = cache.get(selected)
        if record is None or record[0] == "unknown":
            s = monotonic()
            status, witness = test_subset(parts, stock, selected, kerf, expiry, seconds)
            cache[selected] = status, witness
            tested.append([selected, price, status, round(monotonic() - s, 3)])
        else:
            status, witness = record
        if status == "unknown":
            unresolved.append(price)
        elif status == "feasible":
            return {
                "lower": min([price] + unresolved),
                "upper": price,
                "selected": selected,
                "witness": witness,
                "tests": tested,
                "elapsed": round(monotonic() - start, 3),
            }
    return {
        "lower": min(unresolved) if unresolved else None,
        "upper": None,
        "tests": tested,
        "elapsed": round(monotonic() - start, 3),
    }


def compute(archive, instance, kerf, expiry, seconds, only_joint=False):
    parts, stock = load(archive, instance)
    cache = {}
    first = None
    if not only_joint:
        a, b = load(archive, instance, 1)
        first = run(a, b, kerf, 0, seconds)
    joint = run(parts, stock, kerf, expiry, seconds, cache=cache)
    conditional = None
    if first and first["lower"] == first["upper"] and first["upper"] is not None:
        conditional = run(
            parts, stock, kerf, expiry, seconds, first_cost=first["upper"], cache=cache
        )
        if conditional["upper"] is not None:
            assert (
                sum(stock[r][4] for r in conditional["selected"] if stock[r][0] == 0)
                == first["upper"]
            )
    return {
        "instance": instance,
        "kerf": str(kerf),
        "expiry": expiry,
        "first": first,
        "joint": joint,
        "conditional": conditional,
    }


def save(result, path):
    if path is not None:
        with path.open("a") as fh:
            fh.write(json.dumps(result) + "\n")


def signature(result):
    return tuple(
        (r["lower"], r["upper"]) if r else None
        for r in (result["first"], result["joint"], result["conditional"])
    )


def is_exact(result):
    return all(r is None or r[0] == r[1] for r in signature(result))


def sweep(archive, instance, expiry, seconds, output):
    # For any fixed remnant tree and pair separations, compacted spans are
    # maxima of a+b*k with integral a, 0 <= b <= N-1. Feasibility changes
    # only at reduced fractions with denominator at most N-1, inclusive.
    n = len(load(archive, instance)[0])
    points = sorted({Fraction(i, j) for j in range(1, n) for i in range(j + 1)})
    cache = {}

    def at(i):
        if i not in cache:
            result = compute(archive, instance, points[i], expiry, seconds)
            save(result, output)
            cache[i] = result
        return cache[i]

    def fill(lo, hi):
        a, b = at(lo), at(hi)
        # Joint and opening minima are nondecreasing. The conditional
        # minimum is nondecreasing within an interval of fixed opening cost.
        if is_exact(a) and is_exact(b) and signature(a) == signature(b):
            for i in range(lo + 1, hi):
                cache[i] = a
        elif hi - lo > 1:
            mid = (lo + hi) // 2
            fill(lo, mid)
            fill(mid, hi)

    fill(0, len(points) - 1)
    runs = []
    for i, k in enumerate(points):
        result = cache[i]
        sig = signature(result)
        if runs and runs[-1][2] == sig:
            runs[-1][1] = k
        else:
            runs.append([points[i - 1] if i else None, k, sig])
    for lo, hi, sig in runs:
        interval = f"({lo}, {hi}]" if lo is not None else f"[0, {hi}]"
        print(instance, interval, *sig, flush=True)


def audit(archive, records):
    """Replay the witness and exact cost bookkeeping of a saved calculation."""

    def check(result, parts, stock, kerf, expiry, tests, first_cost=None):
        assert result["lower"] == result["upper"]
        upper = result["upper"]
        options = candidates(parts, stock, kerf, expiry, first_cost)
        # Cheaper sets need a recorded infeasibility result or valid pruning.
        for selected in options:
            if upper is None or cost(stock, selected) < upper:
                assert tests[selected] == "infeasible"
        if upper is not None:
            selected = tuple(result["selected"])
            assert selected in options and cost(stock, selected) == upper
            assert tests[selected] == "feasible"
            verify(parts, stock, selected, kerf, expiry, result["witness"])

    def statuses(*results):
        out = {}
        for result in results:
            if result is not None:
                for selected, price, status, elapsed in result["tests"]:
                    out[tuple(selected)] = status
        return out

    sweeps, source = {}, set()
    count = 0
    for line in records.read_text().splitlines():
        r = json.loads(line)
        k, n, expiry = Fraction(r["kerf"]), r["instance"], r["expiry"]
        parts, stock = load(archive, n)
        first, joint, conditional = r["first"], r["joint"], r["conditional"]
        check(joint, parts, stock, k, expiry, statuses(joint))
        if first is None:
            assert k == 0 and joint["upper"] == SOURCE[n][expiry]
            source.add((n, expiry))
        else:
            a, b = load(archive, n, 1)
            check(first, a, b, k, 0, statuses(first))
            if first["upper"] is not None:
                check(
                    conditional,
                    parts,
                    stock,
                    k,
                    expiry,
                    statuses(joint, conditional),
                    first["upper"],
                )
            else:
                assert conditional is None and joint["upper"] is None
            sig = signature(r)
            group = sweeps.setdefault((n, expiry), {})
            assert k not in group or group[k] == sig
            group[k] = sig
        count += 1
    for (n, expiry), points in sweeps.items():
        size = len(load(archive, n)[0])
        grid = sorted({Fraction(i, j) for j in range(1, size) for i in range(j + 1)})
        indices = {k: i for i, k in enumerate(grid)}
        assert min(points) == 0 and max(points) == 1
        for lo, hi in zip(sorted(points), sorted(points)[1:]):
            if points[lo] != points[hi]:
                assert indices[hi] == indices[lo] + 1
    print(
        f"Checked {count} records, {len(source)} source objectives, and {len(sweeps)} complete sweeps."
    )


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--instances", type=int, nargs="+", default=list(range(1, 26)))
    parser.add_argument("--kerfs", nargs="+", default=["0", "right", "1"])
    parser.add_argument("--expiry", type=int, nargs="+", default=[3])
    parser.add_argument(
        "--seconds", type=float, default=60, help="time limit per purchase set"
    )
    parser.add_argument("--only-joint", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        help="append evaluated endpoints and witnesses as JSON lines",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--source-check", action="store_true")
    mode.add_argument("--sweep", action="store_true")
    mode.add_argument(
        "--audit", type=Path, help="check saved exact sweep and source results"
    )
    args = parser.parse_args()
    if args.audit:
        audit(args.archive, args.audit)
        return
    for n in args.instances:
        if args.source_check:
            for expiry, expected in enumerate(SOURCE[n]):
                result = compute(
                    args.archive, n, Fraction(0), expiry, args.seconds, True
                )
                save(result, args.output)
                assert (
                    result["joint"]["lower"] == result["joint"]["upper"] == expected
                ), (n, expiry, result, expected)
                print(n, expiry, expected, flush=True)
            continue
        count = len(load(args.archive, n)[0])
        for expiry in args.expiry:
            if args.sweep:
                sweep(args.archive, n, expiry, args.seconds, args.output)
                continue
            for raw in args.kerfs:
                k = Fraction(1, count - 1) if raw == "right" else Fraction(raw)
                result = compute(
                    args.archive, n, k, expiry, args.seconds, args.only_joint
                )
                save(result, args.output)
                print(n, k, expiry, *signature(result), flush=True)


if __name__ == "__main__":
    main()
