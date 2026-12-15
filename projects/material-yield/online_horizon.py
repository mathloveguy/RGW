"""Online cutting horizons, positive kerf sensitivity, and closing inventory on ROADEF/EURO 2018 glass.

Extends projects/material-yield/reorders.py (R11) and horizon.py (R14) on the official
ROADEF/EURO 2018 Saint-Gobain glass archives (30 batches: B1-B15, X1-X15; SHA-256 verified)
to test three shop-level assumptions omitted from R9/R11/R14:

  1. Positive kerf sensitivity (k = 0, 1, 2, 3, 5 mm):
     - Re-evaluates all 1,470,268 two-panel reorder pairs across all 30 batches (reproducing
       R11's exact 72,636 gains at k = 0) and B15's five-order returns (exact 6,749 at k = 0).
     - Tests R14's two-block elimination on B15 plate 24 (4,391 mm left block + 1,609 mm right
       block): the three-vertical-lane layout in HORIZON.md has only 24 mm slack and fails the
       20 mm minimum trim rule from k >= 2 mm, whereas stacking the two 1,481 x 1,586 late
       panels vertically inside the left block rescues all 6,749 cases through k = 9 mm.
  2. Online (non-clairvoyant) sequential trajectories on B15 (K = 1..50 random orders,
     400 paired trials) comparing raw fresh plates opened against closing-inventory-adjusted
     net glass consumed (fresh plates opened minus usable remaining strip area / (W * H)):
     - Explains R11/R14's "saves at K=2, ties at K=3-5, returns later" oscillation as an
       integer plate-count boundary effect: net glass drops once at expiry (losing only the
       unused leftover strip) and stays conserved thereafter, so raw plates permanently return
       by K = 10-50.
  3. Conversion of ROADEF's 1-hour strip-width gain (14,401 mm = 2.400 plate-equivalents
     across 27 of 30 batches) into actual long-run fresh plates saved (K = 50, 200 CRN trials
     per batch) as a function of remnant shelf-life E in {0, 1, 2, 5, 10, inf} orders, under
     both single-axis full-depth lanes and symmetric 2-stage guillotine shelf packing (plus a
     k = 3 mm kerf check).

Run from the repository root with the official ROADEF/EURO 2018 files:
    python3 projects/material-yield/online_horizon.py dataset_B.zip dataset_X.zip finalResults.php
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import sys
import time
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glass import H, SHA, W, data, infer, read_results
import horizon
import reorders
from replacements import rectangles


# =============================================================================
# PART 1: EXACT KERF SENSITIVITY (R11 & R14)
# =============================================================================

def lanes_kerf(length, depth, defects, part, kerf=0, cutting=True):
    """Exact feasible lane start/end bitsets when each internal cut removes `kerf` mm.

    Flush edges at 0 or `length`/`depth` take zero kerf; any positive trim needs >= 20 mm
    of waste plus `kerf` mm for the trim cut (so forbidden positive offset is (0, 20 + kerf)).
    Adjacent lanes share a cut at end_1 + kerf == start_2 or keep >= 20 mm waste between two
    cuts (start_2 >= end_1 + 20 + 2 * kerf). At kerf = 0 this matches reorders.lanes exactly.
    """
    trim = 20 if cutting else 0
    tk = trim + kerf if cutting else kerf
    starts = ends = 0
    for w, h in {part, part[::-1]}:
        slack_x = length - w
        if slack_x < 0:
            continue
        if slack_x == 0:
            xs = 1
        elif slack_x >= tk:
            xs = 1 | (1 << slack_x) | reorders.bits(tk, slack_x - tk)
        else:
            continue

        slack_y = depth - h
        if slack_y < 0:
            continue
        if slack_y == 0:
            ys = 1
        elif slack_y >= tk:
            ys = 1 | (1 << slack_y) | reorders.bits(tk, slack_y - tk)
        else:
            continue

        if cutting:
            for a, _, c, _ in defects:
                xs &= ~(reorders.bits(a, c + kerf) | reorders.bits(a - w - kerf, c - w))

        cand_y = {0, tk, slack_y}
        for _, _, _, d in defects:
            cand_y.add(d + 1 + kerf if cutting else d)
        for y in cand_y:
            if y < 0 or y > slack_y or not ((ys >> y) & 1):
                continue
            valid = xs
            for a, b, c, d in defects:
                y_lo = y - kerf if (cutting and y > 0) else y
                y_hi = y + h + kerf if (cutting and y + h < depth) else y + h
                if cutting and y_lo <= d and b <= y_hi:
                    valid &= ~reorders.bits(a - w, c)
                elif not cutting and y < d and b < y + h:
                    valid &= ~reorders.bits(a - w + 1, c - 1)
            starts |= valid
            ends |= valid << w
    earliest = (ends & -ends).bit_length() - 1 if ends else W + 1
    latest = starts.bit_length() - 1
    return earliest, latest, ends, starts


def catalog_kerf(width, boxes, parts, kerf=0, cutting=True):
    offset = W - width
    obs = [(a - offset, b, c - offset, d) for a, b, c, d in boxes if c >= offset]
    flipped = [(b, a, d, c) for a, b, c, d in obs]
    return {p: (lanes_kerf(width, H, obs, p, kerf, cutting),
                lanes_kerf(H, width, flipped, p, kerf, cutting))
            for p in parts}


def fits_kerf(table, p, q, kerf=0, cutting=True):
    trim = 20 if cutting else 0
    sep = trim + 2 * kerf if cutting else kerf
    for first, second in zip(table[p], table[q]):
        end_p, start_p, ends_p, starts_p = first
        end_q, start_q, ends_q, starts_q = second
        if (end_p + sep <= start_q or end_q + sep <= start_p
                or ((ends_p << kerf) & starts_q) or ((ends_q << kerf) & starts_p)):
            return True
    return False


def run_kerf_checks(archives, scores):
    print("=== PART 1: EXACT POSITIVE KERF SENSITIVITY (R11 ALL 30 BATCHES & R14 B15) ===")
    for k in (0, 1, 2, 3, 5):
        gains = {}
        tot = 0
        for j, letter in enumerate("BX"):
            with ZipFile(archives[j]) as z:
                for i, (a, b) in enumerate(zip(*scores[2 * j:2 * j + 2]), 1):
                    name = letter + str(i)
                    rows = data(z, name, "batch")
                    parts = Counter(tuple(sorted((int(r["LENGTH_ITEM"]), int(r["WIDTH_ITEM"])))) for r in rows)
                    area = sum(w * h * n for (w, h), n in parts.items())
                    m, old = infer(area, a)
                    _, new = infer(area, b)
                    if new == old:
                        continue
                    last = rectangles(data(z, name, "defects"), m - 1)
                    t_old = catalog_kerf(old, last, parts, k, True)
                    t_new = catalog_kerf(new, last, parts, k, True)
                    g = 0
                    for p, q in combinations_with_replacement(parts, 2):
                        cnt = parts[p] * parts[q] if p != q else parts[p] * (parts[p] - 1) // 2
                        if fits_kerf(t_new, p, q, k) and not fits_kerf(t_old, p, q, k):
                            g += cnt
                    if g:
                        gains[name] = g
                        tot += g
        print(f"  kerf={k} mm | R11 2-panel gains = {tot:6,d} | per batch: {gains}")
        if k == 0:
            assert gains == horizon.GAINS and tot == 72636

    print("\n  [B15 R14 5-order returns & 2-block elimination under kerf k]")
    with ZipFile(archives[0]) as z:
        items = {int(r["ITEM_ID"]): tuple(sorted((int(r["LENGTH_ITEM"]), int(r["WIDTH_ITEM"]))))
                 for r in data(z, "B15", "batch")}
        defects = data(z, "B15", "defects")
    last = rectangles(defects, 23)
    late = [items[j] for j in horizon.LATE]  # (1481, 1586), (1481, 1586), (1405, 1405)
    parts_set = set(items.values())

    for k in (0, 1, 2, 3, 5, 9, 10):
        t_old = catalog_kerf(588, last, parts_set, k, True)
        t_new = catalog_kerf(1609, last, parts_set, k, True)
        edge3 = sum(p[0] for p in late) + 2 * k
        # Left block width = 6000 - 1609 - k = 4391 - k.
        # Three contiguous vertical lanes take 4367 + 2k; remaining slack = 24 - 3k (if flush at split
        # cut, needs 24 - 3k == 0; if trimmed inside left block, trim cut takes k leaving waste 24 - 4k >= 20).
        rem_flush = (W - 1609 - k) - edge3
        waste_3lane = rem_flush - k
        ok_3lane = (rem_flush == 0) or (waste_3lane >= 20)
        # 2-stage stacked left block: stack two (1481, 1586) vertically (height 3172 + k, top cut + waste
        # leaves 3210 - 3172 - 2k = 38 - 2k >= 20 iff k <= 9), and place (1405, 1405) beside them.
        top_waste_stack = H - (1586 + k + 1586) - k
        ok_stack = (H - (1586 + k + 1586) == 0) or (top_waste_stack >= 20)

        if k in (0, 1, 2, 3, 5):
            ret_ex = ret_tr = all5 = one_n = 0
            for i, j in combinations(items, 2):
                p, q = items[i], items[j]
                if fits_kerf(t_old, p, q, k) or not fits_kerf(t_new, p, q, k):
                    continue
                if any(entry[2] for part in (p, q) for entry in t_old[part]):
                    one_n += 1
                    continue
                rem = W - (edge3 + k + p[0] + k + q[0])
                if rem < 0:
                    ret_ex += 1
                elif 0 < rem < 20 + k:
                    if all(sum(ws) + 4 * k != W for ws in product(p, q, *late)):
                        ret_tr += 1
                    else:
                        all5 += 1
                else:
                    all5 += 1
            if k == 0:
                assert (one_n, all5, ret_ex, ret_tr) == (43359, 3939, 6596, 153)
            print(f"    kerf={k:2d} mm: gains={one_n + all5 + ret_ex + ret_tr:5,d} | "
                  f"returns={ret_ex + ret_tr:4,d} (excess={ret_ex:4,d}, trim={ret_tr:3d}) | "
                  f"3-lane left_blk waste={waste_3lane:3d}mm (ok={str(ok_3lane):5s}) | "
                  f"2-stage stack top_waste={top_waste_stack:2d}mm (ok={str(ok_stack):5s})")
        else:
            print(f"    kerf={k:2d} mm: [block check] 3-lane left_blk waste={waste_3lane:3d}mm (ok={str(ok_3lane):5s}) | "
                  f"2-stage stack top_waste={top_waste_stack:2d}mm (ok={str(ok_stack):5s})")
    assert (24 - 4 * 2) < 20 and (38 - 2 * 9) == 20 and (38 - 2 * 10) == 18


# =============================================================================
# PART 2 & 3: ONLINE SEQUENTIAL CUTTING & CLOSING INVENTORY
# =============================================================================

def lane_step(width, depth, defects, part, x_cur, kerf=0):
    """Smallest valid x_end >= x_cur + w for a new full-depth parallel lane."""
    tk = 20 + kerf
    best = None
    for w, h in {part, part[::-1]}:
        slack_y = depth - h
        if slack_y < 0 or (0 < slack_y < tk):
            continue
        min_x = 0 if x_cur == 0 else x_cur + kerf
        sep_x = 0 if x_cur == 0 else x_cur + 20 + 2 * kerf
        cands = {min_x, max(sep_x, tk), width - w}
        for _, _, c, _ in defects:
            cands.add(c + 1 + kerf)
            cands.add(c + 1 - w)
        for x in sorted(cands):
            if x < min_x:
                continue
            if x_cur == 0 and 0 < x < tk:
                continue
            if x_cur > 0 and x != min_x and x < sep_x:
                continue
            x_end = x + w
            if x_end > width or (0 < width - x_end < tk):
                continue
            if any((x > 0 and a <= x and x - kerf <= c) or (x_end < width and a <= x_end + kerf and x_end <= c)
                   for a, _, c, _ in defects):
                continue
            y_cands = [0, tk, slack_y] + [d + 1 + kerf for a, _, c, d in defects if x_end >= a and c >= x]
            y_placed = None
            for y in sorted(set(y_cands)):
                if y < 0 or y > slack_y or (0 < y < tk) or (0 < slack_y - y < tk):
                    continue
                y_lo = y - kerf if y > 0 else y
                y_hi = y + h + kerf if y + h < depth else y + h
                if all(x_end < a or c < x or y_hi < b or d < y_lo for a, b, c, d in defects):
                    y_placed = y
                    break
            if y_placed is not None:
                if best is None or x_end < best[0]:
                    best = (x_end, w, h, y_placed)
                break
    return best


def shelf_fit_generic(w_strip, depth_strip, y_cur, x_strip, defects, part, kerf=0):
    """Symmetric 2-stage guillotine fit inside an already-cut lane [x_strip, x_strip + w_strip] x [0, depth_strip]."""
    tk = 20 + kerf
    sub_def = [(a - x_strip, b, c - x_strip, d) for a, b, c, d in defects if c >= x_strip and a <= x_strip + w_strip]
    best = None
    for w, h in {part, part[::-1]}:
        if w > w_strip or (0 < w_strip - w < tk):
            continue
        min_y = 0 if y_cur == 0 else y_cur + kerf
        sep_y = 0 if y_cur == 0 else y_cur + 20 + 2 * kerf
        cands_y = {min_y, max(sep_y, tk), depth_strip - h}
        for _, _, _, d in sub_def:
            cands_y.add(d + 1 + kerf)
        for y in sorted(cands_y):
            if y < min_y:
                continue
            if y_cur == 0 and 0 < y < tk:
                continue
            if y_cur > 0 and y != min_y and y < sep_y:
                continue
            y_end = y + h
            if y_end > depth_strip or (0 < depth_strip - y_end < tk):
                continue
            if any((y > 0 and b <= y and y - kerf <= d) or (y_end < depth_strip and b <= y_end + kerf and y_end <= d)
                   for _, b, _, d in sub_def):
                continue
            x_cands = [0, tk, w_strip - w] + [c + 1 + kerf for _, _, c, _ in sub_def]
            x_ok = False
            for x in x_cands:
                if x < 0 or x + w > w_strip or (0 < x < tk) or (0 < w_strip - x - w < tk):
                    continue
                x_lo = x - kerf if x > 0 else x
                x_hi = x + w + kerf if x + w < w_strip else x + w
                if all(x_hi < a or c < x_lo or y_end < b or d < y for a, b, c, d in sub_def):
                    x_ok = True
                    break
            if x_ok:
                if best is None or y_end < best:
                    best = y_end
                break
    return best


def simulate_online(init_width, last_defects, fresh_defects_list, part_seq, expiry_after=None, mode="lanes", kerf=0):
    """Simulate non-clairvoyant sequential cutting of `part_seq` from `init_width` + fresh plates."""
    offset = W - init_width
    init_obs_v = [(a - offset, b, c - offset, d) for a, b, c, d in last_defects if c >= offset]
    init_obs_h = [(b, a, d, c) for a, b, c, d in init_obs_v]
    plates = [{
        "is_init": True, "axis": None, "width": init_width, "depth": H,
        "defects_v": init_obs_v, "defects_h": init_obs_h, "x_cur": 0, "shelves": [],
    }]
    fresh_opened = 0
    plates_hist = []
    closing_hist = []

    for step, part in enumerate(part_seq, 1):
        if expiry_after is not None and step == expiry_after + 1:
            plates = [pl for pl in plates if not pl["is_init"]]

        placed = False
        if mode == "shelf":
            best_sh = None
            for pi, pl in enumerate(plates):
                defs = pl["defects_h"] if pl["axis"] == "h" else pl["defects_v"]
                for si, (sx0, sw, sy_cur) in enumerate(pl["shelves"]):
                    ny = shelf_fit_generic(sw, pl["depth"], sy_cur, sx0, defs, part, kerf)
                    if ny is not None:
                        key = (0 if pl["is_init"] else 1, sw - min(part), ny)
                        if best_sh is None or key < best_sh[0]:
                            best_sh = (key, pi, si, ny)
            if best_sh is not None:
                _, pi, si, ny = best_sh
                sx0, sw, _ = plates[pi]["shelves"][si]
                plates[pi]["shelves"][si] = (sx0, sw, ny)
                placed = True

        if not placed:
            for pl in plates:
                if pl["is_init"] and pl["axis"] is None:
                    res_v = lane_step(init_width, H, pl["defects_v"], part, 0, kerf)
                    res_h = lane_step(H, init_width, pl["defects_h"], part, 0, kerf)
                    cand = []
                    if res_v is not None:
                        cand.append((-(init_width - res_v[0]) * H, "v", res_v))
                    if res_h is not None:
                        cand.append((-(H - res_h[0]) * init_width, "h", res_h))
                    if cand:
                        cand.sort()
                        _, ax, (x_end, uw, uh, y0) = cand[0]
                        pl["axis"] = ax
                        pl["width"], pl["depth"] = (init_width, H) if ax == "v" else (H, init_width)
                        pl["x_cur"] = x_end
                        if mode == "shelf":
                            assert y0 + uh <= pl["depth"]
                            pl["shelves"].append((x_end - uw, uw, y0 + uh))
                        placed = True
                        break
                else:
                    defs = pl["defects_h"] if pl["axis"] == "h" else pl["defects_v"]
                    res = lane_step(pl["width"], pl["depth"], defs, part, pl["x_cur"], kerf)
                    if res is not None:
                        x_end, uw, uh, y0 = res
                        pl["x_cur"] = x_end
                        if mode == "shelf":
                            assert y0 + uh <= pl["depth"]
                            pl["shelves"].append((x_end - uw, uw, y0 + uh))
                        placed = True
                        break

        if not placed:
            defs = fresh_defects_list[fresh_opened % len(fresh_defects_list)]
            fresh_opened += 1
            res = lane_step(W, H, defs, part, 0, kerf)
            assert res is not None, f"Fresh plate placement failed for {part}"
            x_end, uw, uh, y0 = res
            assert y0 + uh <= H
            plates.append({
                "is_init": False, "axis": "v", "width": W, "depth": H,
                "defects_v": defs, "defects_h": [], "x_cur": x_end,
                "shelves": [(x_end - uw, uw, y0 + uh)] if mode == "shelf" else [],
            })

        rem_area = 0.0
        for pl in plates:
            rem_w = pl["width"] - pl["x_cur"]
            if rem_w >= 100:
                rem_area += rem_w * pl["depth"]
            if mode == "shelf":
                for _, sw, sy in pl["shelves"]:
                    if pl["depth"] - sy >= 100:
                        rem_area += sw * (pl["depth"] - sy)
        plates_hist.append(fresh_opened)
        closing_hist.append(rem_area / (W * H))
    return plates_hist, closing_hist


def run_online_checks(archives, scores):
    batch_meta = []
    for j, letter in enumerate("BX"):
        with ZipFile(archives[j]) as z:
            for i, (a, b) in enumerate(zip(*scores[2 * j:2 * j + 2]), 1):
                name = letter + str(i)
                rows = data(z, name, "batch")
                parts = [tuple(sorted((int(r["LENGTH_ITEM"]), int(r["WIDTH_ITEM"])))) for r in rows]
                area = sum(w * h for w, h in parts)
                m, old = infer(area, a)
                _, new = infer(area, b)
                defects = data(z, name, "defects")
                last = rectangles(defects, m - 1)
                fresh_list = [rectangles(defects, m + t) for t in range(25)]
                batch_meta.append((name, parts, old, new, last, fresh_list))

    tot_dw = sum(b[3] - b[2] for b in batch_meta)
    assert tot_dw == 14401
    theo_plates = tot_dw / W

    # Part 2: B15 online trajectory across K = 1..50 (400 paired trials)
    print("\n=== PART 2: B15 ONLINE TRAJECTORY — RAW PLATES VS CLOSING-INVENTORY NET GLASS ===")
    rng = np.random.default_rng(2026)
    horizons = (1, 2, 3, 4, 5, 10, 20, 50)
    b15 = [b for b in batch_meta if b[0] == "B15"][0]
    _, b15_parts, b15_old, b15_new, b15_last, b15_fresh = b15
    b15_seqs = [[b15_parts[idx] for idx in rng.integers(0, len(b15_parts), size=50)] for _ in range(400)]
    print(f"  B15 initial strip gain: {b15_new - b15_old} mm = {(b15_new - b15_old) / W:.3f} plate-equivalents (400 paired CRN trials)")
    for mode in ("lanes", "shelf"):
        for exp in (2, None):
            dp = np.zeros((len(b15_seqs), len(horizons)))
            dn = np.zeros((len(b15_seqs), len(horizons)))
            for si, seq in enumerate(b15_seqs):
                po, co = simulate_online(b15_old, b15_last, b15_fresh, seq, expiry_after=exp, mode=mode)
                pn, cn = simulate_online(b15_new, b15_last, b15_fresh, seq, expiry_after=exp, mode=mode)
                for hi, K in enumerate(horizons):
                    dp[si, hi] = po[K - 1] - pn[K - 1]
                    dn[si, hi] = (po[K - 1] - co[K - 1]) - (pn[K - 1] - cn[K - 1])
            el = f"exp={exp}" if exp is not None else "no-exp"
            print(f"  mode={mode:5s} {el:6s} | raw plates: " +
                  "  ".join(f"K={K:2d}:{dp[:, hi].mean():+.3f}" for hi, K in enumerate(horizons)))
            print(f"  {'':12s} | net glass : " +
                  "  ".join(f"K={K:2d}:{dn[:, hi].mean():+.3f}" for hi, K in enumerate(horizons)))

    # Part 3: All 30 batches summed (200 CRN trials per batch, K = 50) vs shelf-life E
    print(f"\n=== PART 3: ALL 30 BATCHES SUMMED (200 CRN TRIALS/BATCH, K=50) VS SHELF-LIFE E ===")
    print(f"  Theoretical 1-hour strip width gain = {tot_dw:,} mm = {theo_plates:.3f} plate-equivalents across 27 improved batches")
    n_tr = 200
    all_seqs = {
        name: [[parts[idx] for idx in rng.integers(0, len(parts), size=50)] for _ in range(n_tr)]
        for name, parts, old, new, _, _ in batch_meta if old != new
    }
    for mode, kerf in (("lanes", 0), ("shelf", 0), ("shelf", 3)):
        exp_list = (0, 1, 2, 5, 10, None) if kerf == 0 else (2, None)
        for exp in exp_list:
            tot_p = np.zeros(n_tr)
            tot_n = np.zeros(n_tr)
            for name, parts, old, new, last, fresh_list in batch_meta:
                if old == new:
                    continue
                for ti, seq in enumerate(all_seqs[name]):
                    po, co = simulate_online(old, last, fresh_list, seq, expiry_after=exp, mode=mode, kerf=kerf)
                    pn, cn = simulate_online(new, last, fresh_list, seq, expiry_after=exp, mode=mode, kerf=kerf)
                    tot_p[ti] += po[49] - pn[49]
                    tot_n[ti] += (po[49] - co[49]) - (pn[49] - cn[49])
            if exp == 0:
                assert np.all(tot_p == 0) and np.all(tot_n == 0)
            el = f"E={exp:2d}" if exp is not None else "E=inf"
            se_p = tot_p.std(ddof=1) / np.sqrt(n_tr)
            se_n = tot_n.std(ddof=1) / np.sqrt(n_tr)
            print(f"  mode={mode:5s} k={kerf}mm {el:5s} | K=50 plates={tot_p.mean():+.3f} ± {se_p:.3f} ({tot_p.mean() / theo_plates:5.1%}) | "
                  f"net_glass={tot_n.mean():+.3f} ± {se_n:.3f} ({tot_n.mean() / theo_plates:5.1%})")


def main():
    if len(sys.argv) != 4:
        sys.exit("Usage: python3 projects/material-yield/online_horizon.py dataset_B.zip dataset_X.zip finalResults.php")
    t0 = time.time()
    archives = [Path(sys.argv[1]), Path(sys.argv[2])]
    page = Path(sys.argv[3])
    for j, letter in enumerate("BX"):
        if sha256(archives[j].read_bytes()).hexdigest() != SHA[letter]:
            sys.exit(f"Expected official archive {letter}")
    scores = read_results(page)
    run_kerf_checks(archives, scores)
    run_online_checks(archives, scores)
    print(f"\nTotal runtime: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
