"""Guillotine regions and kerf-sized finishing allowances for bromro."""

from functools import lru_cache
from fractions import Fraction
from pathlib import Path
from itertools import product
from collections import Counter
import argparse
import csv
import json
import sys
from math import prod
from time import monotonic
from ortools.sat.python import cp_model
import bromro_cpsat as orig


# A dimension (x, False) fits exactly x or at least x + k.
# A dimension (x, True) fits every size from x upward.
def join(a, b, k):
    """The two sides of a productive cut share a kerf of width k."""
    x, t = a
    y, u = b
    return (x + y + k, t or u)


def meet(a, b, k):
    # (x,False): x or >=x+k. (x,True): >=x.
    x, t = a
    y, u = b
    if t and u:
        return max(x, y), True
    if t:
        return meet(b, a, k)
    if u:
        return a if x >= y else (max(x + k, y), True)
    if x > y:
        return meet(b, a, k)
    return (y if x == y or y - x >= k else y + k, x < y < x + k)


def contains(a, b, k):
    """Does a cover all sizes allowed in b?"""
    x, t = a
    y, u = b
    return y >= x if t else (y >= x + k or (not u and x == y))


def fits(a, y, k):
    x, t = a
    return y >= x if t else y == x or y >= x + k


def frontier(options, k):
    kept = {}
    for d in sorted(options):
        if any(contains(w, d[0], k) and contains(h, d[1], k) for w, h in kept):
            continue
        kept = {
            a: v
            for a, v in kept.items()
            if not (contains(d[0], a[0], k) and contains(d[1], a[1], k))
        }
        kept[d] = options[d]
    return kept


@lru_cache(None)
def regions(items, k, finish):
    """Canonical sorted list of item dimensions, respecting multiplicity."""
    if len(items) == 1:
        w, h = items[0]
        return {((w, not finish), (h, not finish)): None}
    opts = {}
    # The first piece goes on one fixed side to remove mirror duplicates.
    for mask in range(1, (1 << len(items)) - 1, 2):
        a = tuple(v for i, v in enumerate(items) if mask >> i & 1)
        b = tuple(v for i, v in enumerate(items) if not (mask >> i & 1))
        for x, y in product(regions(a, k, finish), regions(b, k, finish)):
            for axis in (0, 1):
                d = [None] * 2
                d[axis] = join(x[axis], y[axis], k)
                d[1 - axis] = meet(x[1 - axis], y[1 - axis], k)
                opts.setdefault(tuple(d), (axis, a, x, b, y))
    return frontier(opts, k)


def layouts(types, counts, k, finish):
    """Mixed-radix code for an order subset, min width & height + endpoint flags."""
    radix = []
    scale = 1
    for n in counts:
        radix.append(scale)
        scale *= n + 1
    options = []
    for qty in product(*(range(n + 1) for n in counts)):
        code = sum(m * j for m, j in zip(radix, qty))
        if code == 0:
            continue
        items = tuple(d for d, n in zip(types, qty) for _ in range(n))
        for (w, r), (h, s) in regions(items, k, finish):
            options.append((code, w, int(not r), h, int(not s)))
    return radix, options


def cp_build(parts, stock, kerf, expiry, finish, selected):
    """Assign dated orders to a purchase subset via two future strips per region."""
    q, k = kerf.denominator, kerf.numerator
    model = cp_model.CpModel()
    by_date = []
    for t in range(max(p for p, w, h in parts) + 1):
        tally = Counter((w * q, h * q) for p, w, h in parts if p == t)
        types = tuple(sorted(tally))
        counts = tuple(tally[x] for x in types)
        radix, catalogue = layouts(types, counts, k, finish)
        by_date.append((types, counts, radix, catalogue, []))
    iv = model.new_int_var
    bv = model.new_bool_var
    choices = {}

    def area(r, path):
        p, _, W, H, _ = stock[r]
        W, H = W * q, H * q
        # Active, used now, right strip cut first.
        a, u, rf = (bv("") for _ in range(3))
        w, cw, x = [iv(0, W, "") for _ in range(3)]
        h, ch, y = [iv(0, H, "") for _ in range(3)]
        dx, dy = bv(""), bv("")
        t = p + len(path)
        types, counts, radix, catalogue, demands = by_date[t]
        quantities = [iv(0, n, "") for n in counts]
        demands.append(quantities)
        code = iv(0, prod(n + 1 for n in counts) - 1, "")
        model.add(code == sum(n * j for n, j in zip(radix, quantities)))
        model.add(code >= u)
        model.add(code <= prod(n + 1 for n in counts) * u)
        options = [row for row in catalogue if row[1] <= W and row[3] <= H]
        model.add_allowed_assignments([code, x, dx, y, dy], [(0, 0, 0, 0, 0)] + options)
        model.add(w <= W * a)
        model.add(h <= H * a)
        model.add(w >= a)
        model.add(h >= a)
        model.add(cw <= W * u)
        model.add(ch <= H * u)
        for span, z, b in ((cw, x, dx), (ch, y, dy)):
            if k:
                gap = bv("")
                model.add(gap <= b)
                model.add(span == z).only_enforce_if(gap)
                model.add(span >= z + k * b).only_enforce_if(gap.Not())
            else:
                model.add(span >= z)
        choices[r, path] = (a, u, w, h, cw, ch, rf, quantities, types)
        if t == min(len(by_date) - 1, p + expiry):
            model.add(a == u)
            model.add(w == cw)
            model.add(h == ch)
            model.add(rf == 0)
        else:
            ar, wr, hr = area(r, path + "R")
            at, wt, ht = area(r, path + "T")
            # If not used this period, the entire plate waits in T.
            model.add_max_equality(a, [u, at])
            model.add(ar <= u)
            model.add(rf <= ar)
            model.add(rf <= at)
            model.add(cw + k * ar + wr == w).only_enforce_if(u)
            model.add(ch + k * at + ht == h).only_enforce_if(u)
            model.add(hr == h).only_enforce_if(rf)
            model.add(hr == ch).only_enforce_if([ar, rf.Not()])
            model.add(wt == cw).only_enforce_if(rf)
            model.add(wt == w).only_enforce_if([at, rf.Not()])
            model.add(ht == h).only_enforce_if(u.Not())
        return a, w, h

    for r, (_, _, W, H, c) in enumerate(stock):
        if r not in selected:
            continue
        a, w, h = area(r, "")
        model.add(a == choices[r, ""][1])
        model.add(a == 1)
        model.add(w == a * W * q)
        model.add(h == a * H * q)
    for types, counts, radix, _, demands in by_date:
        for j, n in enumerate(counts):
            model.add(sum(row[j] for row in demands) == n)
    return model, choices


def cp_solve(parts, stock, kerf, expiry, finish, selected, seconds=60):
    model, choices = cp_build(parts, stock, kerf, expiry, finish, selected)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 42
    status = solver.solve(model)
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return (solver.status_name(status), None, None)
    regs = []
    q = kerf.denominator
    roots = []
    for (r, path), data in choices.items():
        a, u, w, h, cw, ch, rf, qty, types = data
        if not solver.value(a):
            continue
        if not path:
            roots.append(r)
        cells = [
            (x // q, y // q, solver.value(n)) for (x, y), n in zip(types, qty) if solver.value(n)
        ]
        regs.append((r, path, list(map(solver.value, (w, h, cw, ch, rf))), cells))
    return solver.status_name(status), orig.cost(stock, roots), regs


def tree_for(items, kerf, W, H, finish):
    q, k = kerf.denominator, kerf.numerator
    dims = tuple(sorted((w * q, h * q) for w, h, n in items for _ in range(n)))

    def descend(ds, box):
        if len(ds) == 1:
            return (ds[0][0] // q, ds[0][1] // q)
        axis, u, x, v, y = regions(ds, k, finish)[box]
        return (axis, descend(u, x), descend(v, y))

    box = next(d for d in regions(dims, k, finish) if fits(d[0], W, k) and fits(d[1], H, k))
    return descend(dims, box)


def purchase_plan(regs, kerf, finish):
    m = {(r, path): (dims, cells) for r, path, dims, cells in regs}

    def schedule(r, path):
        if (r, path) not in m:
            return None
        (_, _, cw, ch, rf), cells = m[r, path]
        now = tree_for(cells, kerf, cw, ch, finish) if cells else None
        return rf, now, schedule(r, path + "R"), schedule(r, path + "T")

    return [(r, schedule(r, "")) for r, path in m if not path]


def check_plan(plan, parts, stock, kerf, expiry, finish):
    """Keep a fixed cut tree but resize the stock regions for the given kerf."""
    q, k = kerf.denominator, kerf.numerator
    due = Counter(parts)

    def convert(t, period):
        if len(t) == 2:
            w, h = t
            due[period, w, h] -= 1
            return w * q, h * q
        axis, l, r = t
        if axis not in (0, 1):
            raise ValueError("cut axis")
        return axis, convert(l, period), convert(r, period)

    def read(node, t, age):
        rf, now, right, top = node
        if rf not in (0, 1) or (rf and not (right and top)):
            raise ValueError("precut order")
        if age > expiry:
            raise ValueError("expired")
        if not now:
            if age == 0 or right or not top:
                raise ValueError("invalid carry")
            return read(top, t + 1, age + 1)
        out = convert(now, t)
        for axis in (1, 0) if rf else (0, 1):
            child = (right, top)[axis]
            if child:
                out = axis, out, read(child, t + 1, age + 1)
        return out

    def shape(t):
        if len(t) == 2:
            return ((t[0], not finish), (t[1], not finish))
        axis, p, r = t
        x, y = shape(p), shape(r)
        d = [None, None]
        d[axis] = join(x[axis], y[axis], k)
        d[1 - axis] = meet(x[1 - axis], y[1 - axis], k)
        return tuple(d)

    def split(t, w, h):
        # Execute each edge-to-edge cut. A nonzero finishing cut must
        # consume at least one kerf in the strict model.
        if len(t) == 2:
            for rem in (w - t[0], h - t[1]):
                if rem < 0 or (finish and 0 < rem < k):
                    raise ValueError("trim")
            return
        axis, p, r = t
        left = [w, h]
        right = [w, h]
        a, b = shape(p)[axis], shape(r)[axis]
        span = left[axis] - k
        left[axis] = a[0] if fits(b, span - a[0], k) else span - b[0]
        right[axis] = span - left[axis]
        if min(*left, *right) <= 0:
            raise ValueError("dimension")
        split(p, *left)
        split(r, *right)

    if len({i for i, _ in plan}) != len(plan):
        raise ValueError("duplicate purchase")
    for i, node in plan:
        if not 0 <= i < len(stock):
            raise ValueError("purchase index")
        p, _, w, h, _ = stock[i]
        t = read(node, p, 0)
        x, y = shape(t)
        if not fits(x, w * q, k) or not fits(y, h * q, k):
            return False
        split(t, w * q, h * q)
    if any(due.values()):
        raise ValueError("demand mismatch")
    return True


def tests(n):
    values = sorted({Fraction(i, j) for j in range(1, n + 1) for i in range(j + 1)})
    yield Fraction(0), 0, 0
    for a, b in zip(values, values[1:]):
        yield Fraction(a.numerator + b.numerator, a.denominator + b.denominator), a, b
        yield b, b, b


class Study:
    def __init__(self, archive, instance, finish, expiry=3):
        self.n = instance
        self.finish = finish
        self.expiry = expiry
        self.full = orig.load(archive, instance)
        self.initial = orig.load(archive, instance, 1)
        self.plans = []
        self.known = {}
        self.solved = 0

    def optimum(self, kerf, opening_only=False, first=None):
        parts, stock = self.initial if opening_only else self.full
        for selected in orig.candidates(parts, stock, kerf, self.expiry, first):
            key = opening_only, selected
            if key in self.failed:
                continue
            pool = self.known.setdefault(key, [])
            for i in pool:
                if check_plan(self.plans[i], parts, stock, kerf, self.expiry, self.finish):
                    return orig.cost(stock, selected), i
            st, c, regs = cp_solve(parts, stock, kerf, self.expiry, self.finish, selected)
            self.solved += 1
            if st == "INFEASIBLE":
                self.failed.add(key)
                continue
            if st not in ("OPTIMAL", "FEASIBLE"):
                raise RuntimeError((self.n, kerf, selected, st))
            plan = purchase_plan(regs, kerf, self.finish)
            if not check_plan(plan, parts, stock, kerf, self.expiry, self.finish):
                raise ValueError("unusable solution")
            i = len(self.plans)
            pool.append(i)
            self.plans.append(plan)
            return c, i
        return None, None

    def at(self, kerf):
        self.failed = set()
        f = self.optimum(kerf, True)
        j = self.optimum(kerf)
        c = (None, None) if j[0] is None else self.optimum(kerf, first=f[0])
        return f, j, c

    def sweep(self):
        """Singletons and open intervals have to be tested separately."""
        started = monotonic()
        results = []
        for index, (k, lo, hi) in enumerate(reversed(list(tests(len(self.full[0]))))):
            items = self.at(k)
            row = [str(k), str(lo), str(hi), items]
            results.append(row)
            if index % 100 == 0:
                print(
                    "step",
                    self.n,
                    index,
                    k,
                    items,
                    "models",
                    self.solved,
                    "s",
                    round(monotonic() - started, 2),
                    file=sys.stderr,
                    flush=True,
                )
            regions.cache_clear()
        return dict(
            n=self.n,
            finish=self.finish,
            expiry=self.expiry,
            plans=self.plans,
            records=results[::-1],
            models=self.solved,
        )


def compress(result):
    """Store one copy of each plan and runs of identical plan references."""
    runs = []
    for i, (_, _, _, items) in enumerate(result["records"], 1):
        if runs and runs[-1][1] == items:
            runs[-1][0] = i
        else:
            runs.append([i, items])
    return dict(n=result["n"], plans=result["plans"], runs=runs)


def audit(archive, data):
    """Replay every feasible plan, including at both sides of each cost switch.
    Lower bounds and infeasibility require --solve.
    """
    n = data["n"]
    study = Study(archive, n, True)
    grid = list(tests(len(study.full[0])))
    start = 0
    rows = []
    for end, refs in data["runs"]:
        if not start < end <= len(grid) or len(refs) != 3:
            raise ValueError("kerf range")
        f, j, c = [val for val, _ in refs]
        if j is not None and (f is None or j < f):
            raise ValueError("joint")
        if c is not None and (j is None or c < j):
            raise ValueError("conditional")
        for k, a, b in grid[start:end]:
            for obj, (val, idx) in enumerate(refs):
                if val is None and idx is None:
                    continue
                parts, stock = study.full if obj else study.initial
                if not 0 <= idx < len(data["plans"]):
                    raise ValueError("missing plan")
                plan = data["plans"][idx]
                if not check_plan(plan, parts, stock, k, 3, True):
                    raise ValueError((n, k, obj, "cuts"))
                if orig.cost(stock, [r for r, _ in plan]) != val:
                    raise ValueError("purchase cost")
                if obj == 2 and sum(stock[r][4] for r, _ in plan if stock[r][0] == 0) != f:
                    raise ValueError("opening purchase cost")
            rows.append((k, a, b, (f, j, c)))
        start = end
    if start != len(grid) or rows[0][-1][1] != orig.SOURCE[n][-1]:
        raise ValueError("coverage or source cost")
    return rows


def bands(rows):
    """Coalesce consecutive price triples, retaining inclusivity independently."""
    out = []
    for _, a, b, costs in rows:
        if out and out[-1][4] == costs:
            out[-1][2:4] = [b, int(a == b)]
        else:
            out.append([a, int(a == b), b, int(a == b), costs])
    return out


def report(studies, path=None):
    table = []
    drops = []
    equal_ends = []
    isolated = []
    drop_count = point_count = 0
    for n, rows in sorted(studies.items()):
        for a, i, b, j, prices in bands(rows):
            table.append([n, a, i, b, j, *prices])
        prices = [float("inf") if x[-1][1] is None else x[-1][1] for x in rows]
        drops_here = [i for i in range(1, len(prices)) if prices[i - 1] > prices[i]]
        drop_count += len(drops_here)
        point_count += sum(
            rows[i][1] == rows[i][2] and (i + 1 == len(rows) or prices[i] < prices[i + 1])
            for i in drops_here
        )
        if drops_here:
            drops.append(n)
        if len(set(prices)) > 1 and prices[0] == prices[-1]:
            equal_ends.append(n)
        if any(left > p < right for left, p, right in zip(prices, prices[1:], prices[2:])):
            isolated.append(n)
    print(sum(map(len, studies.values())), "tests,", len(table), "price bands")
    print("J decreases or returns to feasibility", drops)
    print(drop_count, "decreases,", point_count, "limited to one exact width")
    print("J differs inside, endpoints equal", equal_ends)
    print("J has strict local minima inside (0,1)", isolated)
    if path:
        with path.open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow("instance min_k min_included max_k max_included F J C".split())
            writer.writerows(table)


def overhang(archive, checks, instances):
    """Compare guillotine costs with the original spacing model at its saved tests."""
    groups = {}
    count = 0
    for line in checks.read_text().splitlines():
        row = json.loads(line)
        n, e, k = row["instance"], row["expiry"], Fraction(row["kerf"])
        if n not in instances:
            continue
        count += 1
        expected = tuple(
            (row[name] or {}).get("upper") for name in ("first", "joint", "conditional")
        )
        assert expected == tuple(
            (row[name] or {}).get("lower") for name in ("first", "joint", "conditional")
        )
        c = groups.setdefault((n, e), {})
        # Expiry-only source checks constrain J alone.
        fields = (1,) if row["first"] is None else (0, 1, 2)
        want = c.setdefault(k, {})
        for j in fields:
            if want.setdefault(j, expected[j]) != expected[j]:
                raise ValueError("conflicting reference")
    for (n, e), points in sorted(groups.items()):
        study = Study(archive, n, False, e)
        for k, want in sorted(points.items(), reverse=True):
            got = tuple(obj for obj, _ in study.at(k))
            if any(got[j] != v for j, v in want.items()):
                raise ValueError((n, e, k, got, want))
            regions.cache_clear()
        print("match", n, "expiry", e, len(points), "widths", flush=True)
    total = sum(map(len, groups.values()))
    print("PASS", total, "distinct overhang cases from", count, "records")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--instances", type=int, nargs="+", default=list(range(1, 26)))
    parser.add_argument("--csv", type=Path, help="Write interval cost table")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--audit",
        type=Path,
        default=Path(__file__).with_suffix(".jsonl"),
        help="Replay saved strict plans (default)",
    )
    group.add_argument(
        "--solve",
        type=Path,
        help="Compute strict optima for every interval and save cut plans to a new file",
    )
    group.add_argument(
        "--compare",
        type=Path,
        help="Re-solve each case in bromro_cpsat_checks.jsonl with overhang allowed",
    )
    group.add_argument(
        "--kerf", type=Fraction, help="Solve a single rational width, including full finishing cuts"
    )
    args = parser.parse_args()
    instances = set(args.instances)
    if not instances or not instances.issubset(range(1, 26)):
        parser.error("instance must be in 1..25")
    if args.compare:
        overhang(args.archive, args.compare, instances)
        return
    if args.kerf is not None:
        if not 0 <= args.kerf <= 1:
            parser.error("kerf must be in [0,1]")
        for n in sorted(instances):
            refs = Study(args.archive, n, True).at(args.kerf)
            print(n, str(args.kerf), *(val for val, _ in refs))
        return
    studies = {}
    if args.solve:
        with args.solve.open("x") as output:
            for n in sorted(instances):
                data = compress(Study(args.archive, n, True).sweep())
                studies[n] = audit(args.archive, data)
                print(json.dumps(data, separators=(",", ":")), file=output, flush=True)
    else:
        for line in args.audit.read_text().splitlines():
            data = json.loads(line)
            n = data["n"]
            if n not in instances:
                continue
            if n in studies:
                raise ValueError("duplicate instance")
            studies[n] = audit(args.archive, data)
        if set(studies) != instances:
            raise ValueError("missing instances")
    report(studies, args.csv)


if __name__ == "__main__":
    main()
