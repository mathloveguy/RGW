"""Where can an R11 plate-count difference return after the old strip expires?"""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys
from zipfile import ZipFile

from glass import H, SHA, W, data, infer, read_results
from reorders import catalog, fits, fresh_end
from replacements import rectangles

LATE = (312, 313, 289)
GAINS = {"B11": 8180, "B15": 54047, "X2": 4416, "X9": 5993}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def vertical(x, part, defects):
    """Full-height lane with the short side along x, flush to the bottom."""
    w, h = part
    require(0 <= x <= W-w and 0 < h <= H and H-h not in range(1, 20), "lane size")
    for a, b, c, _ in defects:
        require((x+w < a or c < x or h < b) and not (a <= x <= c or a <= x+w <= c),
                "lane hits defect")
    return x+w


def layout(parts, defects):
    """Check inter-lane gaps and plate edges, including the last trim."""
    end = 0
    for x, part in parts:
        require(x == end or x-end >= 20, "lane gap")
        end = vertical(x, part, defects)
    require(end == W or W-end >= 20, "end waste")
    return end


def four_slots(parts, defects):
    left, slots = 0, []
    for _ in range(4):
        right = max(fresh_end(p, left, defects) for p in parts)
        slots.append((left, right))
        left = right+20
    return slots


def b15_four(items, fresh):
    # Any nonexceptional panel can take slot two. The others work for every item.
    require(fresh == [(2298, 2317, 2302, 2321)], "fresh plate geometry")
    special = items[143]
    require(special == (995, 2343), "exception dimensions")
    for p in set(items.values()):
        require(vertical(0, p, fresh) <= 1481, "first slot")
        require(vertical(3002, p, fresh) <= 4483, "third slot")
        require(W-p[0] >= 4519 and vertical(W-p[0], p, fresh) == W, "last slot")
        if p != special:
            x = 1521 if 2298 <= 1501+p[0] <= 2302 else 1501
            require(vertical(x, p, fresh) <= 2982, "second slot")
    layout([(x, special) for x in (0, 1015, 2303, 3318)], fresh)


def b15_five(items, old, new, fresh, following):
    late = [items[j] for j in LATE]
    require(late == [(1481, 1586), (1481, 1586), (1405, 1405)], "suffix changed")
    require(sorted((p[0] for p in items.values()), reverse=True)[:3] ==
            [p[0] for p in late], "expected three largest short sides")
    # Input conditions for the arbitrary-suffix block argument in HORIZON.md.
    require(min(w for w, h in items.values()) > 39 and
            max(w for w, h in items.values() if (w, h) != late[0]) == 1405 and
            {p for p in items.values() if p[1] >= 2317} == {(995, 2343)},
            "review sizes for block argument")
    # All three late panels on plate 24. Its rightmost 1609 mm is defect-free.
    edge = layout(list(zip((0, 1481, 2962), late)), fresh)
    require(edge == 4367 and W-1609-edge >= 20 and all(c < W-1609 for _, _, c, _ in fresh),
            "separate early block")
    layout([(0, late[-1])], following)
    counts = Counter()
    for i, j in combinations(items, 2):
        p, q = items[i], items[j]
        if fits(old, p, q) or not fits(new, p, q):
            continue
        if any(entry[2] for part in (p, q) for entry in old[part]):
            counts["one early fits narrow"] += 1
            continue
        # Both early orders must come from fresh stock. With one lane per panel,
        # even the shortest possible sum excludes horizontal lanes.
        gap = W-edge-p[0]-q[0]
        if gap < 0:
            counts["excess width"] += 1
        elif 0 < gap < 20:
            # Every positive gap needs 20. Check whether any rotation fills exactly.
            require(all(sum(widths) != W for widths in product(p, q, *late)), "check flush fit")
            counts["short trim"] += 1
        else:
            layout([(0, late[0]), (1481, late[1]), (2962, late[2]),
                    (edge, p), (edge+p[0], q)], fresh)
            counts["all five fit"] += 1
    require(sum(counts.values()) == GAINS["B15"], "early pairs changed")
    # All defects in the strip lie inside the unused horizontal band, checked below.
    require(items[316] == (1021, 1283) and items[309] == (1390, 1586), "example panels")
    require(fits(new, items[316], items[309]) and not fits(old, items[316], items[309]),
            "example strip verdicts")
    layout([(0, items[316]), (1501, items[309]), (3002, late[0]), (4519, late[1])], fresh)
    print("B15", dict(counts), "return", counts["excess width"] + counts["short trim"])


def run(archives, page):
    results = read_results(page)
    for name in GAINS:
        j, idx = "BX".index(name[0]), int(name[1:])-1
        path = archives[j]
        require(sha256(path.read_bytes()).hexdigest() == SHA[name[0]], "archive changed")
        with ZipFile(path) as z:
            items = {int(r["ITEM_ID"]): tuple(sorted((int(r["LENGTH_ITEM"]), int(r["WIDTH_ITEM"]))))
                     for r in data(z, name, "batch")}
            defects = data(z, name, "defects")
        area = sum(w*h for w, h in items.values())
        m, a = infer(area, results[2*j][idx])
        n, b = infer(area, results[2*j+1][idx])
        require(m == n, "changed plate count")
        fresh = rectangles(defects, m)
        if name != "B15":
            print(name, "four slots", four_slots(set(items.values()), fresh))
            continue
        require((m, a, b) == (24, 588, 1609), "changed B15 strips")
        last = rectangles(defects, m-1)
        require(sorted((y, d) for x, y, c, d in last if c >= W-b)
                == [(1168, 1172), (1190, 1191)], "example horizontal waste band")
        b15_four(items, fresh)
        tables = [catalog(w, last, set(items.values()), True) for w in (a, b)]
        b15_five(items, *tables, fresh, rectangles(defects, m+1))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python3 horizon.py dataset_B.zip dataset_X.zip finalResults.php")
    run([Path(f) for f in sys.argv[1:3]], Path(sys.argv[3]))
