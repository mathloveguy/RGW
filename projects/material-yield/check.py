"""Check stock and cut geometry independently. Use --solver for PackingSolver."""
import argparse
from collections import Counter, defaultdict

A = [(490, 600)] * 2
B = [(590, 290), (590, 307)] * 2
C = [(400, 600)] * 2
EDGE, KERF, HEIGHT = 5, 3, 600
FRESH = 1010 - 2*EDGE
# Raw width, raw height, grade. New remnants enter the ledger already trimmed.
OPENING = [(610, 610, "A"), (610, 610, "A"), (1010, 610, "B")]


def initial():
    return [w-2*EDGE for w, h, grade in OPENING if grade == "A" and h-2*EDGE == HEIGHT]


def audit(parts, inventory, layouts):
    """One entry per blank: (usable width, bought, [(left,bottom,width,height), ...])."""
    stock = list(inventory)
    made = Counter()
    bought = 0
    returned = []
    for width, new, rects in layouts:
        if new:
            assert width == FRESH
            bought += 1
        else:
            stock.remove(width)  # fails on a missing or already consumed offcut
        columns = defaultdict(list)
        for x, y, w, h in rects:
            assert 0 <= x < x+w <= width and 0 <= y < y+h <= HEIGHT
            columns[x, w].append((y, h))
            made[w, h] += 1
        assert columns
        cursor = 0
        for (x, w), stack in sorted(columns.items()):
            assert x == cursor
            bottom = 0
            for y, h in sorted(stack):
                assert y == bottom
                bottom += h + KERF
            assert bottom-KERF == HEIGHT
            cursor = x+w+KERF
        if cursor-KERF != width:
            assert cursor <= width  # allow for the last cut before a remnant
            if cursor < width:
                returned.append(width-cursor)
    assert made == Counter(parts)  # dimensions are ordered, rotation is forbidden
    return bought, sorted(stock + returned)


def solver(parts, inventory):
    import packingsolver.rectangleguillotine as g
    builder = g.InstanceBuilder()
    builder.set_objective(g.Objective.VariableSizedBinPacking)
    builder.set_number_of_stages(2)
    builder.set_first_stage_orientation(g.CutOrientation.Vertical)
    builder.set_cut_type(g.CutType.Exact)
    builder.set_cut_thickness(KERF)
    bins = []
    for w, copies in sorted(Counter(inventory).items()):
        builder.add_bin_type(w, HEIGHT, cost=1, copies=copies)
        bins.append((w, False))
    builder.add_bin_type(FRESH, HEIGHT, cost=10, copies=len(parts))
    bins.append((FRESH, True))
    kinds = list(dict.fromkeys(parts))
    for w, h in kinds:
        builder.add_item_type(w, h, copies=parts.count((w, h)), oriented=True)
    instance = builder.build()
    params = g.OptimizeParameters()
    params.optimization_mode = g.OptimizationMode.NotAnytimeSequential
    params.verbosity_level = 0
    params.time_limit = 1
    output = g.optimize(instance, params)
    sol = output.solution
    assert sol.full() and sol.feasible()
    result = []
    for i in range(sol.number_of_different_bins()):
        blank = sol.bin(i)
        rects = [(q.l, q.b, q.r-q.l, q.t-q.b) for q in blank.nodes
                 if q.d > 0 and q.item_type_id >= 0]
        result.extend([(*bins[blank.bin_type_id], rects)] * blank.copies)
    return audit(parts, inventory, result)


def run(use_solver):
    stock = initial()
    panel = [(0, 0, 490, 600)]
    pair = [(0, 0, 590, 290), (0, 293, 590, 307)]
    small = [(0, 0, 400, 600)]
    # Deterministic feasible layouts. Solver mode replaces the first two decisions.
    greedy_a = [(600, False, panel)] * 2
    greedy_b = [(1000, True, pair)] * 2
    reserve = [(1000, True, panel+[(493, 0, 490, 600)])] + [(600, False, pair)] * 2
    for policy in ("use now", "reserve"):
        if policy == "use now":
            count, left = solver(A, stock) if use_solver else audit(A, stock, greedy_a)
            assert count == 0
            extra, left = solver(B, left) if use_solver else audit(B, left, greedy_b)
            count += extra
            assert count == 2 and left == [107, 107, 407, 407]
            third = [(407, False, small)] * 2
        else:
            count, left = solver(A+B, stock) if use_solver else audit(A+B, stock, reserve)
            assert count == 1 and left == [7, 7, 14]
            third = [(1000, True, small+[(403, 0, 400, 600)])]
        print(policy, "after A+B:", count, "new, remaining widths", left)
        extra, left = audit(C, left, third)
        assert count + extra == 2
        print(policy, "after A+B+C:", count+extra, "new, remaining widths", left)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", action="store_true", help="solve A, then B, and A+B jointly")
    run(parser.parse_args().solver)
