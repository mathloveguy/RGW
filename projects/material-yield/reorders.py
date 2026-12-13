"""Check two-panel reorders and a three-panel fallback. Standard library only."""
from collections import Counter
from hashlib import sha256
from itertools import combinations_with_replacement
from pathlib import Path
import sys
from zipfile import ZipFile

from glass import H, SHA, W, data, infer, read_results
from replacements import rectangles


def bits(lo, hi):
    """Integer coordinates lo through hi, clipped at zero."""
    lo = max(0, lo)
    return ((1 << (hi - lo + 1)) - 1) << lo if hi >= lo else 0


def placements(slack, minimum):
    if slack < 0 or 0 < slack < minimum:
        return 0
    return 1 | (1 << slack) | bits(minimum, slack - minimum)


def lanes(length, depth, defects, part, cutting):
    """Feasible end and start coordinates on one axis, pooling both rotations."""
    trim = 20 if cutting else 0
    starts = ends = 0
    for w, h in {part, part[::-1]}:
        xs = placements(length - w, trim)
        ys = placements(depth - h, trim)
        if not xs or not ys:
            continue
        if cutting:
            # Both full-depth sides of a lane must miss every defect.
            for a, _, c, _ in defects:
                xs &= ~(bits(a, c) | bits(a - w, c - w))
        # The lowest feasible y is flush, at the trim limit or just above a defect.
        for y in {0, trim, depth - h, *(d + int(cutting) for _, _, _, d in defects)}:
            if not (ys >> y) & 1:
                continue
            valid = xs
            for a, b, c, d in defects:
                if cutting and y <= d and b <= y + h:
                    valid &= ~bits(a - w, c)
                elif not cutting and y < d and b < y + h:
                    valid &= ~bits(a - w + 1, c - 1)
            starts |= valid
            ends |= valid << w
    earliest = (ends & -ends).bit_length() - 1 if ends else W + 1
    latest = starts.bit_length() - 1
    return earliest, latest, ends, starts


def catalog(width, boxes, parts, cutting):
    offset = W - width
    obs = [(a - offset, b, c - offset, d) for a, b, c, d in boxes if c >= offset]
    if any(not (0 < a < c < width and 0 < b < d < H) for a, b, c, d in obs):
        raise ValueError("Review defect on strip edge")
    flipped = [(b, a, d, c) for a, b, c, d in obs]
    return {p: (lanes(width, H, obs, p, cutting), lanes(H, width, flipped, p, cutting))
            for p in parts}


def fits(table, p, q, cutting=True):
    # Either axis and either order. Set intersection also allows a shared cut.
    trim = 20 if cutting else 0
    for first, second in zip(table[p], table[q]):
        end_p, start_p, ends_p, starts_p = first
        end_q, start_q, ends_q, starts_q = second
        if (end_p + trim <= start_q or end_q + trim <= start_p
                or ends_p & starts_q or ends_q & starts_p):
            return True
    return False


def fresh_end(part, left, defects):
    """Find an actual vertical lane on the next plate, independent of the bit sets."""
    best = W + 1
    for w, h in {part, part[::-1]}:
        xs = {left, max(left, 20), W - w}
        for _, _, c, _ in defects:
            xs.update((c + 1, c + 1 - w))
        ys = {0, 20, H - h, *(d + 1 for _, _, _, d in defects)}
        for x in xs:
            if x < left or x + w > W or 0 < x < 20 or 0 < W - x - w < 20:
                continue
            if any(a <= x <= c or a <= x + w <= c for a, _, c, _ in defects):
                continue
            for y in ys:
                if y < 0 or y + h > H or 0 < y < 20 or 0 < H - y - h < 20:
                    continue
                if all(x + w < a or c < x or y + h < b or d < y for a, b, c, d in defects):
                    best = min(best, x + w)
    if best > W:
        raise ArithmeticError(f"No constructive fallback for {part} at {left}")
    return best


def three_slots(parts, defects):
    left, slots = 0, []
    for _ in range(3):
        right = max(fresh_end(p, left, defects) for p in parts)
        slots.append((left, right))
        left = right + 20
    return slots


def assess(archive, name, a, b):
    rows = data(archive, name, "batch")
    parts = Counter(tuple(sorted((int(r["LENGTH_ITEM"]), int(r["WIDTH_ITEM"])))) for r in rows)
    if any(min(p) < 100 or max(p) > 3500 for p in parts):
        raise ValueError("Review panel dimensions")
    area = sum(w * h * n for (w, h), n in parts.items())
    m, old = infer(area, a)
    n, new = infer(area, b)
    defects = data(archive, name, "defects")
    last, fresh = (rectangles(defects, i) for i in (m - 1, m))
    if n != m or new < old or 0 < new - old < 20:
        raise ValueError("Review strip nesting")
    short = catalog(old, last, parts, True)
    long = catalog(new, last, parts, True)
    loose = catalog(old, last, parts, False)
    wide = catalog(new, last, parts, False)
    totals = Counter()
    for p, q in combinations_with_replacement(parts, 2):
        count = parts[p] * parts[q] if p != q else parts[p] * (parts[p] - 1) // 2
        if not count:
            continue
        before, after = fits(short, p, q), fits(long, p, q)
        possible_old, possible_new = fits(loose, p, q, False), fits(wide, p, q, False)
        if (before and not possible_old) or (after and not possible_new) or (possible_old and not possible_new):
            raise ArithmeticError((name, p, q))
        totals["pairs"] += count
        totals["old"] += count * before
        totals["new"] += count * after
        totals["gain"] += count * (after and not before)
        totals["loss"] += count * (before and not after)
        totals["lower"] += count * (after and not possible_old)
        totals["upper"] += count * (possible_new and not before and new != old)
    if totals["pairs"] != len(rows) * (len(rows) - 1) // 2:
        raise ArithmeticError("Pair count mismatch")
    return totals, three_slots(parts, fresh)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python3 reorders.py dataset_B.zip dataset_X.zip finalResults.php")
    scores = read_results(Path(sys.argv[3]))
    total = Counter()
    for j, letter in enumerate("BX"):
        path = Path(sys.argv[j + 1])
        if sha256(path.read_bytes()).hexdigest() != SHA[letter]:
            sys.exit("Expected official archives")
        with ZipFile(path) as archive:
            for i, (a, b) in enumerate(zip(*scores[2*j:2*j+2]), 1):
                name = letter + str(i)
                counts, slots = assess(archive, name, a, b)
                print(name, dict(counts), "fresh slots", slots)
                total.update(counts)
    print("Totals", dict(total))
