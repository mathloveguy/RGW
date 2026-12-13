"""Bounds on which single reorder could benefit from retaining the last strip."""
from collections import Counter
from fractions import Fraction as F
import hashlib
from pathlib import Path
import sys
from zipfile import ZipFile

from glass import W, H, data, infer, read_results, SHA


def rectangles(rows, plate):
    boxes = []
    for r in rows:
        if int(r["PLATE_ID"]) == plate:
            x, y, w, h = (F(r[name]) for name in ("X", "Y", "WIDTH", "HEIGHT"))
            if any(z.denominator != 1 for z in (x, y, w, h)):
                raise ValueError("Review defect rounding")
            boxes.append(tuple(map(int, (x, y, x+w, y+h))))
    return boxes


def witness(strip, defects, part):
    # Either orientation. One vertical cut to isolate a strip, then a horizontal cut.
    for w, h in (part, part[::-1]):
        if not (100 <= w <= min(strip, 3500) and 100 <= h <= H):
            continue
        if 0 < strip-w < 20 or 0 < H-h < 20:
            continue
        for x in (W-strip, W-w):
            line = x+w if x == W-strip else x
            if w < strip and any(a <= line <= c for a, _, c, _ in defects):
                continue
            for y in (0, H-h):
                if all(x+w < a or c < x or y+h < b or d < y for a, b, c, d in defects):
                    return x, y, w, h
    return None


def possible(strip, part):
    return any(w <= strip and h <= H for w, h in (part, part[::-1]))


def assess(archive, name, a, b):
    items = data(archive, name, "batch")
    parts = [(int(row["LENGTH_ITEM"]), int(row["WIDTH_ITEM"])) for row in items]
    area = sum(w*h for w, h in parts)
    m, old = infer(area, a)
    n, new = infer(area, b)
    if n != m or new < old:
        raise ValueError("Check the two final scores")
    defects = data(archive, name, "defects")
    last, fresh = (rectangles(defects, i) for i in (m-1, m))
    count = Counter()
    for item, part in zip(items, parts):
        count["parts"] += 1
        before = witness(old, last, part)
        after = witness(new, last, part)
        count["new"] += bool(after)
        count["old"] += bool(before)
        if before and not after:
            raise ArithmeticError(f"Loss of corner access in {name}")
        if before:
            continue
        alternative = witness(W, fresh, part)
        if not alternative:
            raise ArithmeticError(f"Need another fallback for {name}")
        if new == old or not possible(new, part):
            continue
        count["upper"] += 1
        if after:
            count["gain"] += 1
            count["lower"] += not possible(old, part)
            if name == "B15" and item["ITEM_ID"] == "0":
                print("B15 item 0 (x, y, width, height):", after, "fresh:", alternative)
    return count


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python3 replacements.py dataset_B.zip dataset_X.zip finalResults.php")
    scores = read_results(Path(sys.argv[3]))
    total = Counter()
    for j, letter in enumerate("BX"):
        file = Path(sys.argv[j+1])
        if hashlib.sha256(file.read_bytes()).hexdigest() != SHA[letter]:
            raise ValueError("Expected official archives")
        with ZipFile(file) as archive:
            for i, (a, b) in enumerate(zip(*scores[2*j:2*j+2]), 1):
                batch = letter+str(i)
                counts = assess(archive, batch, a, b)
                if counts["upper"]:
                    print(batch, dict(counts))
                total.update(counts)
    if total["new"]-total["old"] != total["gain"]:
        raise ArithmeticError("Unreconciled reorders")
    print("Totals", dict(total))
