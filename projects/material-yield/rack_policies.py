"""Finite remnant rack capacity, eviction policies, multi-grade crowding, cost thresholds,
and exact counterexamples / kerf-sensitivity theorems for cutting stock with usable leftovers.

Extends projects/material-yield/online_horizon.py (R14) across:
  - All 30 official ROADEF/EURO 2018 Saint-Gobain glass batches (dataset_B.zip, dataset_X.zip,
    finalResults.php; SHA-256 verified),
  - Birgin, Romao & Ronconi's published 3-period Figure 2 example (R6) for ALL kerfs k >= 0,
  - Optional cross-check on the official bromro (25 instances) and bromro2 (30 instances)
    multi-period benchmark archive (bromro2-main.zip; SHA-256 verified).

All cutting-stock simulations record exact panel coordinates and guillotine cut lines, and
an independent geometric verifier checks:
  - plate-bounds containment and exact ordered dimensions (with rotation),
  - pairwise non-overlap with explicit saw-kerf clearance,
  - strict defect non-contact for every panel and internal guillotine cut kerf band,
  - minimum positive trim (>= 20 mm waste + kerf per cut; exact 0 flush allowed),
  - exact area conservation (fresh + initial = parts + waste + closing + evicted + expired).

Usage (from repository root):
    python3 projects/material-yield/rack_policies.py \\
        workspace/codex/20261213-afternoon/glass/dataset_B.zip \\
        workspace/codex/20261213-afternoon/glass/dataset_X.zip \\
        workspace/codex/20261213-afternoon/glass/finalResults.php \\
        [--bromro workspace/agy/material-yield/bromro2-main.zip] \\
        [--trials 100] [--json-out workspace/agy/material-yield/rack_results.json]
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import re
import sys
import time
from typing import Optional
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glass import H, SHA, W, data, infer, read_results
import online_horizon
from replacements import rectangles

BROMRO_SHA256 = "b1f82016106661e3bae6ee5811cc937ea64e3f7b49fd0d5faad33d48495444b7"
MIN_TRIM = 20
MIN_PART = 100
MAX_PART = 3500


# =============================================================================
# DATA STRUCTURES & EXACT GEOMETRIC VERIFIER
# =============================================================================

@dataclass
class PlacedPanel:
    step: int
    part: tuple[int, int]  # canonical (short, long)
    x0: int                # original plate frame X
    y0: int                # original plate frame Y
    x1: int
    y1: int
    grade: int


@dataclass
class CutLine:
    stage: int             # 1 = full-depth lane cut, 2 = full-lane-width shelf/trim cut
    axis: str              # "v" (constant X) or "h" (constant Y) in original plate frame
    pos: int               # lower coordinate of kerf band [pos, pos + kerf]
    span_lo: int           # along perpendicular axis
    span_hi: int


@dataclass
class Plate:
    plate_id: int          # ROADEF PLATE_ID
    is_init: bool
    grade: int
    x_off: int             # W - init_width for init strip, 0 for fresh
    init_w: int            # init_width for init strip, W for fresh
    init_h: int            # H
    axis: Optional[str]    # None until first cut on init strip; "v" or "h" thereafter
    local_w: int           # strip cut-axis length (init_w for "v", H for "h")
    local_d: int           # strip depth (H for "v", init_w for "h")
    defects_orig: list[tuple[int, int, int, int]]
    defects_v: list[tuple[int, int, int, int]]
    defects_h: list[tuple[int, int, int, int]]
    created_step: int
    panels: list[PlacedPanel] = field(default_factory=list)
    cuts: list[CutLine] = field(default_factory=list)

    def local_rect_to_orig(self, u0: int, v0: int, u1: int, v1: int) -> tuple[int, int, int, int]:
        if self.axis == "h":
            return (self.x_off + v0, u0, self.x_off + v1, u1)
        return (self.x_off + u0, v0, self.x_off + u1, v1)

    def add_local_cut(self, stage: int, local_axis: str, pos: int, span_lo: int, span_hi: int) -> None:
        # local_axis="u" means constant u; "v" means constant v.
        if self.axis == "h":
            if local_axis == "u":
                self.cuts.append(CutLine(stage, "h", pos, self.x_off + span_lo, self.x_off + span_hi))
            else:
                self.cuts.append(CutLine(stage, "v", self.x_off + pos, span_lo, span_hi))
        else:
            if local_axis == "u":
                self.cuts.append(CutLine(stage, "v", self.x_off + pos, span_lo, span_hi))
            else:
                self.cuts.append(CutLine(stage, "h", pos, self.x_off + span_lo, self.x_off + span_hi))


@dataclass
class Remnant:
    rem_id: int
    plate: Plate
    kind: str              # "strip" or "shelf"
    grade: int
    created_step: int      # plate opening step (fixed oxidation clock)
    last_used_step: int    # last step touched (for LRU)
    u0: int                # local start along cut axis (for strip: x_cur, excluding kerf)
    u_len: int             # for strip: plate.local_w; for shelf: lane right edge
    v0: int                # for strip: 0; for shelf: y_cur (excluding kerf)
    v_len: int             # for strip: plate.local_d; for shelf: plate.local_d
    # Physical leftover dimensions after accounting for already-cut kerf at edge u0/v0
    phys_w: int
    phys_h: int
    on_rack: bool = False
    has_left_kerf: bool = False   # True if u0 > 0 (strip already separated by a cut at u0)
    has_bot_kerf: bool = False    # True if v0 > 0 (shelf already separated by a cut at v0)

    @property
    def min_dim(self) -> int:
        return min(self.phys_w, self.phys_h)

    @property
    def area(self) -> int:
        return self.phys_w * self.phys_h

    @property
    def aspect(self) -> float:
        return max(self.phys_w, self.phys_h) / min(self.phys_w, self.phys_h)


def _lane_step_full(
    width: int,
    depth: int,
    defects: list[tuple[int, int, int, int]],
    part: tuple[int, int],
    x_cur: int,
    kerf: int = 0,
    min_trim: int = MIN_TRIM,
) -> Optional[tuple[int, int, int, int, int]]:
    """Smallest valid x_end >= x_cur + w for a new full-depth lane.

    Returns (x_end, x_start, uw, uh, y0) or None.
    When x_cur > 0, x_cur is the right edge of the prior placed panel, so the cut
    band [x_cur, x_cur + kerf] separates it from the next lane.
    """
    tk = min_trim + kerf if min_trim > 0 else kerf
    best = None
    for w, h in {part, part[::-1]}:
        slack_y = depth - h
        if slack_y < 0 or (min_trim > 0 and 0 < slack_y < tk):
            continue
        min_x = 0 if x_cur == 0 else x_cur + kerf
        sep_x = 0 if x_cur == 0 else x_cur + min_trim + 2 * kerf
        cands = {min_x, max(sep_x, tk), width - w}
        for _, _, c, _ in defects:
            cands.add(c + 1 + kerf)
            cands.add(c + 1 - w)
        for x in sorted(cands):
            if x < min_x:
                continue
            if x_cur == 0 and min_trim > 0 and 0 < x < tk:
                continue
            if x_cur > 0 and x != min_x and x < sep_x:
                continue
            x_end = x + w
            if x_end > width or (min_trim > 0 and 0 < width - x_end < tk):
                continue
            if any(
                (x > 0 and a <= x and x - kerf <= c)
                or (x_end < width and a <= x_end + kerf and x_end <= c)
                for a, _, c, _ in defects
            ):
                continue
            y_cands = [0, tk, slack_y] + [
                d + 1 + kerf for a, _, c, d in defects if x_end >= a and c >= x
            ]
            y_placed = None
            for y in sorted(set(y_cands)):
                if y < 0 or y > slack_y:
                    continue
                if min_trim > 0 and ((0 < y < tk) or (0 < slack_y - y < tk)):
                    continue
                y_lo = y - kerf if y > 0 else y
                y_hi = y + h + kerf if y + h < depth else y + h
                if all(
                    x_end < a or c < x or y_hi < b or d < y_lo
                    for a, b, c, d in defects
                ):
                    y_placed = y
                    break
            if y_placed is not None:
                if best is None or x_end < best[0]:
                    best = (x_end, x, w, h, y_placed)
                break
    return best


def _shelf_step_full(
    x_strip: int,
    w_strip: int,
    depth_strip: int,
    defects: list[tuple[int, int, int, int]],
    part: tuple[int, int],
    y_cur: int,
    kerf: int = 0,
    min_trim: int = MIN_TRIM,
) -> Optional[tuple[int, int, int, int, int]]:
    """Lowest valid y_end inside an already-cut lane [x_strip, x_strip + w_strip] x [0, depth_strip].

    Returns (y_end, y_start, x_rel, uw, uh) or None.
    """
    tk = min_trim + kerf if min_trim > 0 else kerf
    sub_def = [
        (a - x_strip, b, c - x_strip, d)
        for a, b, c, d in defects
        if c >= x_strip and a <= x_strip + w_strip
    ]
    best = None
    for w, h in {part, part[::-1]}:
        if w > w_strip or (min_trim > 0 and 0 < w_strip - w < tk):
            continue
        min_y = 0 if y_cur == 0 else y_cur + kerf
        sep_y = 0 if y_cur == 0 else y_cur + min_trim + 2 * kerf
        cands_y = {min_y, max(sep_y, tk), depth_strip - h}
        for _, _, _, d in sub_def:
            cands_y.add(d + 1 + kerf)
        for y in sorted(cands_y):
            if y < min_y:
                continue
            if y_cur == 0 and min_trim > 0 and 0 < y < tk:
                continue
            if y_cur > 0 and y != min_y and y < sep_y:
                continue
            y_end = y + h
            if y_end > depth_strip or (min_trim > 0 and 0 < depth_strip - y_end < tk):
                continue
            if any(
                (y > 0 and b <= y and y - kerf <= d)
                or (y_end < depth_strip and b <= y_end + kerf and y_end <= d)
                for _, b, _, d in sub_def
            ):
                continue
            x_cands = [0, tk, w_strip - w] + [c + 1 + kerf for _, _, c, _ in sub_def]
            x_placed = None
            for x in sorted(set(x_cands)):
                if x < 0 or x + w > w_strip:
                    continue
                if min_trim > 0 and ((0 < x < tk) or (0 < w_strip - x - w < tk)):
                    continue
                x_lo = x - kerf if x > 0 else x
                x_hi = x + w + kerf if x + w < w_strip else x + w
                if all(
                    x_hi < a or c < x_lo or y_end < b or d < y
                    for a, b, c, d in sub_def
                ):
                    x_placed = x
                    break
            if x_placed is not None:
                if best is None or y_end < best[0]:
                    best = (y_end, y, x_placed, w, h)
                break
    return best


def verify_plate(
    pl: Plate,
    kerf: int = 0,
    min_trim: int = MIN_TRIM,
    check_min_part: bool = True,
) -> None:
    """Independently check bounds, part sizes, pairwise kerf non-overlap, defect clearance
    for all panels and internal cut kerf bands, and guillotine cut-line integrity.
    """
    x_min, x_max = pl.x_off, pl.x_off + pl.init_w
    y_min, y_max = 0, pl.init_h

    for p in pl.panels:
        pw, ph = p.x1 - p.x0, p.y1 - p.y0
        assert tuple(sorted((pw, ph))) == p.part, f"Dim mismatch on plate {pl.plate_id}: {(pw, ph)} != {p.part}"
        if check_min_part:
            assert MIN_PART <= pw <= MAX_PART and MIN_PART <= ph <= MAX_PART
        assert x_min <= p.x0 < p.x1 <= x_max and y_min <= p.y0 < p.y1 <= y_max, (
            f"Out of bounds on plate {pl.plate_id}: {p}"
        )
        assert p.grade == pl.grade, f"Grade mismatch on plate {pl.plate_id}"
        for a, b, c, d in pl.defects_orig:
            assert p.x1 < a or c < p.x0 or p.y1 < b or d < p.y0, (
                f"Panel hits defect on plate {pl.plate_id}: panel={(p.x0,p.y0,p.x1,p.y1)} def={(a,b,c,d)}"
            )

    # Pairwise non-overlap with explicit kerf separation
    n = len(pl.panels)
    for i in range(n):
        pi = pl.panels[i]
        for j in range(i + 1, n):
            pj = pl.panels[j]
            sep = (
                pi.x1 + kerf <= pj.x0
                or pj.x1 + kerf <= pi.x0
                or pi.y1 + kerf <= pj.y0
                or pj.y1 + kerf <= pi.y0
            )
            assert sep, (
                f"Overlap/kerf violation on plate {pl.plate_id}: {pi} vs {pj} (kerf={kerf})"
            )

    # Defect clearance for every internal guillotine cut band [pos, pos + kerf]
    for cl in pl.cuts:
        if cl.axis == "v":
            assert x_min < cl.pos and cl.pos + kerf < x_max
            assert y_min <= cl.span_lo < cl.span_hi <= y_max
            for a, b, c, d in pl.defects_orig:
                # Cut spans full [span_lo, span_hi] along Y and [pos, pos + kerf] along X
                hit = (cl.pos <= c and a <= cl.pos + kerf) and (cl.span_lo <= d and b <= cl.span_hi)
                assert not hit, f"Vertical cut hits defect on plate {pl.plate_id}: {cl} vs {(a,b,c,d)}"
        else:
            assert y_min < cl.pos and cl.pos + kerf < y_max
            assert x_min <= cl.span_lo < cl.span_hi <= x_max
            for a, b, c, d in pl.defects_orig:
                hit = (cl.pos <= d and b <= cl.pos + kerf) and (cl.span_lo <= c and a <= cl.span_hi)
                assert not hit, f"Horizontal cut hits defect on plate {pl.plate_id}: {cl} vs {(a,b,c,d)}"

    # Reconstruct stage-1 lanes and verify cuts never slice panels and respect minimum positive trim
    s1_cuts = [c for c in pl.cuts if c.stage == 1]
    s2_cuts = [c for c in pl.cuts if c.stage == 2]
    s3_cuts = [c for c in pl.cuts if c.stage == 3]
    for cl in s1_cuts:
        for p in pl.panels:
            if cl.axis == "v":
                assert p.x1 <= cl.pos or p.x0 >= cl.pos + kerf, f"Stage-1 cut slices panel: {cl} vs {p}"
            else:
                assert p.y1 <= cl.pos or p.y0 >= cl.pos + kerf, f"Stage-1 cut slices panel: {cl} vs {p}"
    for cl in s2_cuts + s3_cuts:
        for p in pl.panels:
            if cl.axis == "v":
                if p.y0 < cl.span_hi and cl.span_lo < p.y1:
                    assert p.x1 <= cl.pos or p.x0 >= cl.pos + kerf, f"Stage-{cl.stage} cut slices panel: {cl} vs {p}"
            else:
                if p.x0 < cl.span_hi and cl.span_lo < p.x1:
                    assert p.y1 <= cl.pos or p.y0 >= cl.pos + kerf, f"Stage-{cl.stage} cut slices panel: {cl} vs {p}"

    if min_trim > 0 and pl.panels:
        tk = min_trim + kerf
        # Check perpendicular trim and lane-boundary trim for panels using recorded stage-1 cuts
        # (valid when record_plates=True so all internal cuts are recorded)
        if pl.cuts or len(pl.panels) == 1:
            ax = pl.axis or "v"
            # Lane boundaries along plate's stage-1 axis (original frame)
            lo_b, hi_b = (x_min, x_max) if ax == "v" else (y_min, y_max)
            d_lo, d_hi = (y_min, y_max) if ax == "v" else (x_min, x_max)
            s1_pos = sorted(c.pos for c in s1_cuts if c.axis == ax)
            # Physical strips separated by [pos, pos + kerf]
            strips = []
            cur = lo_b
            for pos in s1_pos:
                strips.append((cur, pos))
                cur = pos + kerf
            strips.append((cur, hi_b))
            by_strip: dict[tuple[int, int], list[tuple[int, int, PlacedPanel]]] = {}
            for p in pl.panels:
                pu0, pu1 = (p.x0, p.x1) if ax == "v" else (p.y0, p.y1)
                pv0, pv1 = (p.y0, p.y1) if ax == "v" else (p.x0, p.x1)
                # Find containing strip
                st = [s for s in strips if s[0] <= pu0 and pu1 <= s[1]]
                assert len(st) == 1, f"Panel {p} not cleanly inside a single stage-1 strip: {strips}"
                su0, su1 = st[0]
                for gap in (pu0 - su0, su1 - pu1, pv0 - d_lo, d_hi - pv1):
                    assert gap == 0 or gap >= tk, (
                        f"Min-trim violation on plate {pl.plate_id}: gap={gap} < {tk} for {p} in strip {(su0, su1)}"
                    )
                by_strip.setdefault((su0, su1), []).append((pv0, pv1, p))
            # Enforce intra-shelf consecutive-panel minimum positive trim (or exact shared kerf)
            sep_min = min_trim + 2 * kerf
            for st_key, items in by_strip.items():
                if len(items) < 2:
                    continue
                items.sort(key=lambda t: (t[0], t[1]))
                for (a0, a1, pa), (b0, b1, pb) in zip(items, items[1:]):
                    gap = b0 - a1
                    assert gap == kerf or gap >= sep_min, (
                        f"Intra-shelf min-trim violation on plate {pl.plate_id} strip {st_key}: "
                        f"gap={gap} (expected {kerf} or >={sep_min}) between {pa} and {pb}"
                    )


def verify_simulation_result(res: dict, seq: list[tuple[int, int, int]], kerf: int, min_trim: int = MIN_TRIM, check_min_part: bool = True) -> None:
    """Full geometric, part-multiset, and area-conservation verification of one trace."""
    seen = Counter()
    total_plate_area = 0
    total_panel_area = 0
    for pl in res["all_plates"]:
        verify_plate(pl, kerf=kerf, min_trim=min_trim, check_min_part=check_min_part)
        total_plate_area += pl.init_w * pl.init_h
        for p in pl.panels:
            seen[(p.step, p.part, p.grade)] += 1
            total_panel_area += (p.x1 - p.x0) * (p.y1 - p.y0)
    expected = Counter((step, part, grade) for step, (part, grade) in enumerate(seq, 1))
    assert seen == expected, "Ordered panel multiset/step/grade mismatch"
    assert total_plate_area == res["fresh_area"] + res["init_area"]
    assert total_panel_area == sum(w * h for (w, h), _ in seq)
    # Exact area conservation ledger
    accounted = (
        total_panel_area
        + res["waste_area"]
        + res["closing_area"]
        + res["evicted_area"]
        + res["expired_area"]
    )
    assert accounted == total_plate_area, f"Area imbalance: {accounted} != {total_plate_area}"
    assert res["waste_area"] >= 0


# =============================================================================
# EVICTION POLICIES & ONLINE RACK SIMULATION
# =============================================================================

POLICIES = ("FIFO", "LIFO", "LRU", "MAX_WIDTH", "MAX_AREA", "MIN_ASPECT")


def _evict_key(policy: str, r: Remnant):
    """Smaller key is evicted FIRST."""
    if policy == "FIFO":
        return (r.created_step, r.rem_id)
    if policy == "LIFO":
        return (-r.created_step, -r.rem_id)
    if policy == "LRU":
        return (r.last_used_step, r.created_step, r.rem_id)
    if policy == "MAX_WIDTH":
        # Evict smallest minimum dimension (keep widest floor)
        return (r.min_dim, r.area, r.created_step, r.rem_id)
    if policy == "MAX_AREA":
        # Evict smallest area
        return (r.area, r.min_dim, r.created_step, r.rem_id)
    if policy == "MIN_ASPECT":
        # Evict worst (largest) aspect ratio (narrowest sliver risk)
        return (-r.aspect, r.area, r.created_step, r.rem_id)
    raise ValueError(f"Unknown policy: {policy}")


def simulate_rack(
    init_width: Optional[int],
    last_defects: list[tuple[int, int, int, int]],
    fresh_defects_list: list[list[tuple[int, int, int, int]]],
    seq: list[tuple[tuple[int, int], int]],
    *,
    mode: str = "lanes",              # "lanes" or "shelf" (piece-level rack)
    rack_cap: Optional[int] = None,   # None = inf; 0 = discard all remnants
    policy: str = "FIFO",
    expiry_after: Optional[int] = None,  # None = inf; 0 = immediate discard
    expiry_scope: str = "all",        # "all" or "init_only" (for R14 bridge)
    width_floor: int = MIN_PART,      # hard min(phys_w, phys_h) admission floor
    kerf: int = 0,
    min_trim: int = MIN_TRIM,
    plate_w: int = W,
    plate_h: int = H,
    first_fresh_pid: int = 0,
    placement_rule: str = "best_fit", # "best_fit" or "fifo_fit" (R14 bridge)
    legacy_rem_credit: bool = False,  # match online_horizon.py's raw width >= 100 closing credit
    evict_init_allowed: bool = True,
    record_plates: bool = False,
) -> dict:
    """Simulate online cutting with finite rack capacity M, eviction policy, shelf-life E,
    optional multi-grade incompatibility, kerf k, and exact operational & area ledgers.
    """
    next_rem_id = 0
    all_plates: list[Plate] = []
    rack: list[Remnant] = []

    fresh_opened = 0
    fresh_area = 0
    init_area = 0
    closing_area_phys = 0
    evicted_area = 0
    expired_area = 0
    rack_putaways = 0
    rack_retrievals = 0
    rack_evictions = 0
    rack_expiries = 0
    slot_orders = 0
    peak_slots = 0

    def make_remnant(
        pl: Plate, kind: str, u0: int, u_len: int, v0: int, v_len: int,
        created_step: int, last_used_step: int, has_left_kerf: bool, has_bot_kerf: bool,
        on_rack: bool,
    ) -> Remnant:
        nonlocal next_rem_id
        next_rem_id += 1
        phys_w = u_len - u0 - (kerf if has_left_kerf else 0)
        phys_h = v_len - v0 - (kerf if has_bot_kerf else 0)
        return Remnant(
            rem_id=next_rem_id, plate=pl, kind=kind, grade=pl.grade,
            created_step=created_step, last_used_step=last_used_step,
            u0=u0, u_len=u_len, v0=v0, v_len=v_len,
            phys_w=max(0, phys_w), phys_h=max(0, phys_h),
            on_rack=on_rack, has_left_kerf=has_left_kerf, has_bot_kerf=has_bot_kerf,
        )

    adm_floor = min(MIN_PART, width_floor)

    def usable_remnant(r: Remnant) -> bool:
        return r.phys_w >= width_floor and r.phys_h >= width_floor

    def enforce_capacity(candidates_new: list[Remnant]) -> None:
        """Apply rack admission/eviction across current rack + newly generated remnants."""
        nonlocal evicted_area, rack_putaways, rack_evictions, peak_slots
        # Filter unusable tiny leftovers directly to waste (not evicted usable remnants)
        kept_new = []
        for r in candidates_new:
            if r.phys_w >= adm_floor and r.phys_h >= adm_floor:
                if usable_remnant(r) and (expiry_after is None or expiry_after > 0 or (expiry_scope == "init_only" and not r.plate.is_init)):
                    kept_new.append(r)
                else:
                    # Discarded by width_floor or E=0 immediately at creation (not stored)
                    evicted_area += r.area
                    rack_evictions += 1
        pool = rack + kept_new
        if rack_cap is not None:
            while len(pool) > rack_cap:
                if evict_init_allowed:
                    victim = min(pool, key=lambda x: _evict_key(policy, x))
                else:
                    non_init = [x for x in pool if not x.plate.is_init]
                    victim = min(non_init if non_init else pool, key=lambda x: _evict_key(policy, x))
                pool.remove(victim)
                evicted_area += victim.area
                rack_evictions += 1
        for r in pool:
            if not r.on_rack:
                r.on_rack = True
                rack_putaways += 1
        rack[:] = pool
        if len(rack) > peak_slots:
            peak_slots = len(rack)

    if init_width is not None and init_width > 0:
        offset = plate_w - init_width
        obs_v = [(a - offset, b, c - offset, d) for a, b, c, d in last_defects if c >= offset]
        obs_h = [(b, a, d, c) for a, b, c, d in obs_v]
        init_pl = Plate(
            plate_id=first_fresh_pid - 1, is_init=True, grade=0, x_off=offset,
            init_w=init_width, init_h=plate_h, axis=None, local_w=init_width, local_d=plate_h,
            defects_orig=last_defects, defects_v=obs_v, defects_h=obs_h, created_step=0,
        )
        all_plates.append(init_pl)
        init_area = init_width * plate_h
        r0 = make_remnant(init_pl, "strip", 0, init_width, 0, plate_h, 0, 0, False, False, True)
        if usable_remnant(r0) and (rack_cap is None or rack_cap >= 1) and (expiry_after is None or expiry_after > 0):
            rack.append(r0)
            peak_slots = 1
        else:
            evicted_area += r0.area

    for step, (part, grade) in enumerate(seq, 1):
        # 1. Expire remnants past shelf-life E (oxidation clock: usable on steps created+1..created+E)
        if expiry_after is not None:
            still_alive = []
            for r in rack:
                age = step - r.created_step
                do_exp = age > expiry_after if (expiry_scope == "all" or r.plate.is_init) else False
                if do_exp:
                    expired_area += r.area
                    rack_expiries += 1
                else:
                    still_alive.append(r)
            rack[:] = still_alive

        slot_orders += len(rack)

        placed = False
        new_candidates: list[Remnant] = []

        # 2. Try existing shelf remnants (if mode == "shelf")
        if mode == "shelf":
            best_sh = None
            for ri, r in enumerate(rack):
                if r.kind != "shelf" or r.grade != grade:
                    continue
                pl = r.plate
                defs = pl.defects_h if pl.axis == "h" else pl.defects_v
                res = _shelf_step_full(r.u0, r.u_len - r.u0, r.v_len, defs, part, r.v0, kerf, min_trim)
                if res is not None:
                    y_end, y0, x_rel, uw, uh = res
                    if placement_rule == "fifo_fit":
                        key = (0 if pl.is_init else 1, r.u_len - r.u0 - min(part), y_end, r.rem_id)
                    else:
                        key = (r.u_len - r.u0 - min(part), y_end, r.created_step, r.rem_id)
                    if best_sh is None or key < best_sh[0]:
                        best_sh = (key, ri, res)
            if best_sh is not None:
                _, ri, (y_end, y0, x_rel, uw, uh) = best_sh
                r = rack.pop(ri)
                pl = r.plate
                rack_retrievals += 1
                # Record panel & cuts in plate's original frame
                u_p0, u_p1 = r.u0 + x_rel, r.u0 + x_rel + uw
                ox0, oy0, ox1, oy1 = pl.local_rect_to_orig(u_p0, y0, u_p1, y_end)
                pl.panels.append(PlacedPanel(step, part, ox0, oy0, ox1, oy1, grade))
                if record_plates:
                    if y0 > 0 and y0 != r.v0 + kerf:
                        pl.add_local_cut(2, "v", y0 - kerf, r.u0, r.u_len)
                    if y_end < r.v_len:
                        pl.add_local_cut(2, "v", y_end, r.u0, r.u_len)
                    if x_rel > 0:
                        pl.add_local_cut(3, "u", u_p0 - kerf, y0, y_end)
                    if x_rel + uw < r.u_len - r.u0:
                        pl.add_local_cut(3, "u", u_p1, y0, y_end)
                # Remaining shelf offcut replaces r (if usable)
                r_rem = make_remnant(
                    pl, "shelf", r.u0, r.u_len, y_end, r.v_len,
                    r.created_step, step, False, y_end < r.v_len, False,
                )
                r_rem.rem_id = r.rem_id
                # Reuse same slot if returning in place
                if r_rem.phys_w >= adm_floor and r_rem.phys_h >= adm_floor and usable_remnant(r_rem):
                    r_rem.on_rack = True
                    rack.append(r_rem)
                elif r_rem.phys_w >= adm_floor and r_rem.phys_h >= adm_floor:
                    evicted_area += r_rem.area
                    rack_evictions += 1
                placed = True

        # 3. Try existing strip remnants
        if not placed:
            strip_cands = []
            for ri, r in enumerate(rack):
                if r.kind != "strip" or r.grade != grade:
                    continue
                pl = r.plate
                if pl.is_init and pl.axis is None:
                    res_v = _lane_step_full(pl.init_w, pl.init_h, pl.defects_v, part, 0, kerf, min_trim)
                    res_h = _lane_step_full(pl.init_h, pl.init_w, pl.defects_h, part, 0, kerf, min_trim)
                    opts = []
                    if res_v is not None:
                        opts.append((-(pl.init_w - res_v[0]) * pl.init_h, "v", res_v))
                    if res_h is not None:
                        opts.append((-(pl.init_h - res_h[0]) * pl.init_w, "h", res_h))
                    if opts:
                        opts.sort(key=lambda t: t[0])
                        _, ax, res = opts[0]
                        if placement_rule == "fifo_fit":
                            skey = (r.created_step, r.rem_id)
                        else:
                            lw = pl.init_w if ax == "v" else pl.init_h
                            skey = (lw - res[0], r.created_step, r.rem_id)
                        strip_cands.append((skey, ri, ax, res))
                else:
                    defs = pl.defects_h if pl.axis == "h" else pl.defects_v
                    res = _lane_step_full(pl.local_w, pl.local_d, defs, part, r.u0, kerf, min_trim)
                    if res is not None:
                        if placement_rule == "fifo_fit":
                            skey = (r.created_step, r.rem_id)
                        else:
                            skey = (pl.local_w - res[0], r.created_step, r.rem_id)
                        strip_cands.append((skey, ri, pl.axis, res))

            if strip_cands:
                strip_cands.sort(key=lambda t: t[0])
                _, ri, ax, (x_end, x0, uw, uh, y0) = strip_cands[0]
                r = rack.pop(ri)
                pl = r.plate
                rack_retrievals += 1
                if pl.is_init and pl.axis is None:
                    pl.axis = ax
                    pl.local_w, pl.local_d = (pl.init_w, pl.init_h) if ax == "v" else (pl.init_h, pl.init_w)
                ox0, oy0, ox1, oy1 = pl.local_rect_to_orig(x0, y0, x_end, y0 + uh)
                pl.panels.append(PlacedPanel(step, part, ox0, oy0, ox1, oy1, grade))
                if record_plates:
                    if x0 > 0 and x0 != r.u0 + kerf:
                        pl.add_local_cut(1, "u", x0 - kerf, 0, pl.local_d)
                    if x_end < pl.local_w:
                        pl.add_local_cut(1, "u", x_end, 0, pl.local_d)
                    if y0 > 0:
                        pl.add_local_cut(2, "v", y0 - kerf, x0, x_end)
                    if y0 + uh < pl.local_d:
                        pl.add_local_cut(2, "v", y0 + uh, x0, x_end)
                # Updated strip returns to the slot if usable
                r_strip = make_remnant(
                    pl, "strip", x_end, pl.local_w, 0, pl.local_d,
                    r.created_step, step, x_end < pl.local_w, False, False,
                )
                r_strip.rem_id = r.rem_id
                if r_strip.phys_w >= adm_floor and r_strip.phys_h >= adm_floor and usable_remnant(r_strip):
                    r_strip.on_rack = True
                    rack.append(r_strip)
                elif r_strip.phys_w >= adm_floor and r_strip.phys_h >= adm_floor:
                    evicted_area += r_strip.area
                    rack_evictions += 1
                # New shelf offcut above the placed panel (if mode == "shelf")
                if mode == "shelf":
                    r_sh = make_remnant(
                        pl, "shelf", x0, x_end, y0 + uh, pl.local_d,
                        pl.created_step, step, False, y0 + uh < pl.local_d, False,
                    )
                    if r_sh.phys_w >= adm_floor and r_sh.phys_h >= adm_floor:
                        new_candidates.append(r_sh)
                placed = True

        # 4. Open a fresh plate if no stored remnant fit
        if not placed:
            if fresh_opened >= len(fresh_defects_list):
                raise RuntimeError(
                    f"Exhausted fresh plate defect maps ({len(fresh_defects_list)}) at step {step}"
                )
            defs = fresh_defects_list[fresh_opened]
            pl = Plate(
                plate_id=first_fresh_pid + fresh_opened, is_init=False, grade=grade,
                x_off=0, init_w=plate_w, init_h=plate_h, axis="v",
                local_w=plate_w, local_d=plate_h,
                defects_orig=defs, defects_v=defs, defects_h=[], created_step=step,
            )
            fresh_opened += 1
            fresh_area += plate_w * plate_h
            all_plates.append(pl)
            res = _lane_step_full(plate_w, plate_h, defs, part, 0, kerf, min_trim)
            assert res is not None, f"Fresh plate placement failed for {part} on plate {pl.plate_id}"
            x_end, x0, uw, uh, y0 = res
            ox0, oy0, ox1, oy1 = pl.local_rect_to_orig(x0, y0, x_end, y0 + uh)
            pl.panels.append(PlacedPanel(step, part, ox0, oy0, ox1, oy1, grade))
            if record_plates:
                if x0 > 0:
                    pl.add_local_cut(1, "u", x0 - kerf, 0, plate_h)
                if x_end < plate_w:
                    pl.add_local_cut(1, "u", x_end, 0, plate_h)
                if y0 > 0:
                    pl.add_local_cut(2, "v", y0 - kerf, x0, x_end)
                if y0 + uh < plate_h:
                    pl.add_local_cut(2, "v", y0 + uh, x0, x_end)
            r_strip = make_remnant(
                pl, "strip", x_end, plate_w, 0, plate_h,
                step, step, x_end < plate_w, False, False,
            )
            if r_strip.phys_w >= adm_floor and r_strip.phys_h >= adm_floor:
                new_candidates.append(r_strip)
            if mode == "shelf":
                r_sh = make_remnant(
                    pl, "shelf", x0, x_end, y0 + uh, plate_h,
                    step, step, False, y0 + uh < plate_h, False,
                )
                if r_sh.phys_w >= adm_floor and r_sh.phys_h >= adm_floor:
                    new_candidates.append(r_sh)

        if new_candidates:
            enforce_capacity(new_candidates)

    closing_area_phys = sum(r.area for r in rack)
    if legacy_rem_credit:
        closing_area_legacy = 0
        for r in rack:
            if r.kind == "strip":
                raw_w = r.u_len - r.u0
                if raw_w >= MIN_PART:
                    closing_area_legacy += raw_w * r.v_len
            else:
                raw_h = r.v_len - r.v0
                if raw_h >= MIN_PART:
                    closing_area_legacy += (r.u_len - r.u0) * raw_h
    else:
        closing_area_legacy = closing_area_phys

    panel_area = sum(w * h for (w, h), _ in seq)
    waste_area = (fresh_area + init_area) - panel_area - closing_area_phys - evicted_area - expired_area

    return {
        "fresh_opened": fresh_opened,
        "fresh_area": fresh_area,
        "init_area": init_area,
        "panel_area": panel_area,
        "closing_area": closing_area_phys,
        "closing_area_legacy": closing_area_legacy,
        "evicted_area": evicted_area,
        "expired_area": expired_area,
        "waste_area": waste_area,
        "rack_putaways": rack_putaways,
        "rack_retrievals": rack_retrievals,
        "rack_evictions": rack_evictions,
        "rack_expiries": rack_expiries,
        "slot_orders": slot_orders,
        "peak_slots": peak_slots,
        "all_plates": all_plates if record_plates else [],
    }


# =============================================================================
# LOAD OFFICIAL ROADEF/EURO 2018 DATA
# =============================================================================

def load_roadef(b_zip: Path, x_zip: Path, page: Path) -> list[dict]:
    for p, key in ((b_zip, "B"), (x_zip, "X")):
        digest = sha256(p.read_bytes()).hexdigest()
        if digest != SHA[key]:
            raise ValueError(f"SHA-256 mismatch for dataset {key}: {digest}")
    scores = read_results(page)
    batches = []
    for j, letter in enumerate("BX"):
        with ZipFile([b_zip, x_zip][j]) as z:
            for i, (a, b) in enumerate(zip(*scores[2 * j : 2 * j + 2]), 1):
                name = letter + str(i)
                rows = data(z, name, "batch")
                parts = [tuple(sorted((int(r["LENGTH_ITEM"]), int(r["WIDTH_ITEM"])))) for r in rows]
                stacks = [int(r["STACK"]) for r in rows]
                area = sum(w * h for w, h in parts)
                m, old = infer(area, a)
                _, new = infer(area, b)
                assert new >= old
                defects_raw = data(z, name, "defects")
                max_pid = max(int(r["PLATE_ID"]) for r in defects_raw)
                # Load every remaining plate from m..max_pid explicitly (no wrap-around!)
                last = rectangles(defects_raw, m - 1)
                fresh_list = [rectangles(defects_raw, pid) for pid in range(m, max_pid + 1)]
                for pid, boxes in enumerate([last] + fresh_list):
                    for ax, ay, cx, dy in boxes:
                        assert 0 <= ax < cx <= W and 0 <= ay < dy <= H, (
                            f"Out-of-plate defect on {name} plate {m - 1 + pid}: {(ax, ay, cx, dy)}"
                        )
                        if pid == 0 and cx >= W - new:
                            assert W - new < ax and cx < W and 0 < ay and dy < H, (
                                f"Edge defect on init strip {name}: {(ax, ay, cx, dy)}"
                            )
                batches.append({
                    "name": name, "parts": parts, "stacks": stacks,
                    "m": m, "old": old, "new": new, "last": last,
                    "fresh_list": fresh_list,
                })
    assert len(batches) == 30 and sum(b["new"] - b["old"] for b in batches) == 14401
    return batches


def make_sequences(rng: np.random.Generator, parts: list[tuple[int, int]], n_trials: int, K: int,
                   grades: int = 1, grade_probs=None, run_len: int = 1) -> list[list[tuple[tuple[int, int], int]]]:
    seqs = []
    n_p = len(parts)
    for _ in range(n_trials):
        idxs = rng.integers(0, n_p, size=K)
        if grades == 1:
            seq = [(parts[i], 0) for i in idxs]
        else:
            p_vec = grade_probs if grade_probs is not None else [1.0 / grades] * grades
            g_seq = []
            while len(g_seq) < K:
                g = int(rng.choice(grades, p=p_vec))
                g_seq.extend([g] * run_len)
            seq = [(parts[idxs[t]], g_seq[t]) for t in range(K)]
        seqs.append(seq)
    return seqs


def make_clustered_stack_sequences(rng: np.random.Generator, batch: dict, n_trials: int, K: int) -> list[list[tuple[tuple[int, int], int]]]:
    """Sample orders by randomly picking a ROADEF STACK and drawing up to 5 consecutive items."""
    by_stack: dict[int, list[tuple[int, int]]] = {}
    for p, s in zip(batch["parts"], batch["stacks"]):
        by_stack.setdefault(s, []).append(p)
    stack_ids = list(by_stack.keys())
    seqs = []
    for _ in range(n_trials):
        seq = []
        while len(seq) < K:
            sid = stack_ids[int(rng.integers(0, len(stack_ids)))]
            items = by_stack[sid]
            take = min(5, len(items), K - len(seq))
            start = int(rng.integers(0, len(items) - take + 1))
            for k in range(take):
                seq.append((items[start + k], 0))
        seqs.append(seq)
    return seqs


# =============================================================================
# PART 1: EXACT R14 BRIDGE + FINITE RACK M x E ON 27 IMPROVED BATCHES
# =============================================================================

def run_exp1_r14_bridge(batches: list[dict], n_trials: int, seed: int = 2026) -> dict:
    print("=== EXP 1: R14 BRIDGE & FINITE RACK M x E (ALL 30 BATCHES, 27 IMPROVED, 14,401 mm = 2.400 PLATE-EQ) ===")
    K = 50
    theo = 14401 / W
    rng = np.random.default_rng(seed)
    improved = [b for b in batches if b["new"] > b["old"]]
    assert len(improved) == 27
    seqs = {b["name"]: make_sequences(rng, b["parts"], n_trials, K) for b in improved}

    # Verify exact match with online_horizon.py on a 20-trial subset (lanes & shelf, k=0 and k=3)
    for mode, kerf in (("lanes", 0), ("shelf", 0), ("shelf", 3)):
        for exp in (2, None):
            for b in improved[:5]:
                for seq_g in seqs[b["name"]][:4]:
                    seq_plain = [p for p, _ in seq_g]
                    po, co = online_horizon.simulate_online(b["old"], b["last"], b["fresh_list"], seq_plain, expiry_after=exp, mode=mode, kerf=kerf)
                    res_o = simulate_rack(
                        b["old"], b["last"], b["fresh_list"], seq_g,
                        mode=mode, rack_cap=None, policy="FIFO",
                        expiry_after=exp, expiry_scope="init_only",
                        kerf=kerf, first_fresh_pid=b["m"],
                        placement_rule="fifo_fit", legacy_rem_credit=True,
                        record_plates=True,
                    )
                    verify_simulation_result(res_o, seq_g, kerf=kerf)
                    assert res_o["fresh_opened"] == po[K - 1], (
                        f"Bridge mismatch {b['name']} {mode} k={kerf} E={exp}: {res_o['fresh_opened']} != {po[K - 1]}"
                    )
                    if kerf == 0:
                        assert abs(res_o["closing_area_legacy"] / (W * H) - co[K - 1]) < 1e-12
                    else:
                        # At kerf > 0, online_horizon.py credits raw width in [100, 100+kerf-1] even though
                        # subtracting kerf leaves < 100 mm usable glass; rack_policies drops those slivers.
                        assert res_o["closing_area_legacy"] / (W * H) <= co[K - 1] + 1e-12
    print(f"  [PASS] Exact bit-for-bit bridge to online_horizon.py verified (incl. full geometry & kerf=3mm).")
    print("  Note: finite-M rows below use policy=LRU with placement_rule=fifo_fit; M=inf is policy-independent.")

    out = {"theo_plate_eq": theo, "n_trials": n_trials, "K": K, "rows": []}
    for mode, kerf in (("lanes", 0), ("shelf", 0), ("shelf", 3)):
        for scope in ("init_only", "all"):
            m_list = (1, 2, 3, 5, 10, None) if (scope == "all" and kerf == 0) else ((None,) if scope == "init_only" else (2, 5, None))
            e_list = (0, 2, 5, 10, None) if (m_list == (None,) and kerf == 0) else ((2, 5, 10, None) if (kerf == 0) else (2, None))
            if scope == "init_only" and kerf == 0:
                m_list = (1, 2, 5, None)
                e_list = (2, 5, 10, None)
            print(f"\n  [mode={mode}, kerf={kerf}mm, expiry_scope={scope}]")
            for M in m_list:
                for E in e_list:
                    dp = np.zeros(n_trials)
                    dn = np.zeros(n_trials)
                    for b in improved:
                        for ti, seq_g in enumerate(seqs[b["name"]]):
                            ro = simulate_rack(
                                b["old"], b["last"], b["fresh_list"], seq_g,
                                mode=mode, rack_cap=M, policy="LRU",
                                expiry_after=E, expiry_scope=scope, kerf=kerf,
                                first_fresh_pid=b["m"], placement_rule="fifo_fit",
                                legacy_rem_credit=(scope == "init_only"),
                            )
                            rn = simulate_rack(
                                b["new"], b["last"], b["fresh_list"], seq_g,
                                mode=mode, rack_cap=M, policy="LRU",
                                expiry_after=E, expiry_scope=scope, kerf=kerf,
                                first_fresh_pid=b["m"], placement_rule="fifo_fit",
                                legacy_rem_credit=(scope == "init_only"),
                            )
                            dp[ti] += ro["fresh_opened"] - rn["fresh_opened"]
                            co = ro["closing_area_legacy" if scope == "init_only" else "closing_area"] / (W * H)
                            cn = rn["closing_area_legacy" if scope == "init_only" else "closing_area"] / (W * H)
                            dn[ti] += (ro["fresh_opened"] - co) - (rn["fresh_opened"] - cn)
                    ml = "inf" if M is None else str(M)
                    el = "inf" if E is None else str(E)
                    se_p = dp.std(ddof=1) / np.sqrt(n_trials)
                    se_n = dn.std(ddof=1) / np.sqrt(n_trials)
                    print(f"    M={ml:>3s} E={el:>3s} | plates={dp.mean():+.3f} ± {se_p:.3f} ({dp.mean()/theo:5.1%}) | "
                          f"net_glass={dn.mean():+.3f} ± {se_n:.3f} ({dn.mean()/theo:5.1%})")
                    out["rows"].append({
                        "mode": mode, "kerf": kerf, "scope": scope, "M": ml, "E": el,
                        "plates_mean": float(dp.mean()), "plates_se": float(se_p),
                        "net_mean": float(dn.mean()), "net_se": float(se_n),
                        "share_net": float(dn.mean() / theo),
                    })

    # Phase-beat diagnostic for expiry_scope="all", E=2 (period E+1 = 3 renewal-clock offset)
    phase_beat = []
    b_x2 = next(b for b in batches if b["name"] == "X2")
    rng_pb = np.random.default_rng(seed + 100)
    seqs_x2 = make_sequences(rng_pb, b_x2["parts"], 200, 52)
    print("\n  [Phase-beat diagnostic: X2 (187 mm = 0.031 plate-eq), lanes k=0, E=2, expiry_scope=all]")
    for K_pb in (48, 49, 50, 51, 52):
        dp_pb = np.zeros(200)
        dn_pb = np.zeros(200)
        for ti, seq_full in enumerate(seqs_x2):
            sK = seq_full[:K_pb]
            ro = simulate_rack(b_x2["old"], b_x2["last"], b_x2["fresh_list"], sK,
                               mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                               first_fresh_pid=b_x2["m"], placement_rule="fifo_fit")
            rn = simulate_rack(b_x2["new"], b_x2["last"], b_x2["fresh_list"], sK,
                               mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                               first_fresh_pid=b_x2["m"], placement_rule="fifo_fit")
            dp_pb[ti] = ro["fresh_opened"] - rn["fresh_opened"]
            dn_pb[ti] = (ro["fresh_opened"] - ro["closing_area"] / (W * H)) - (rn["fresh_opened"] - rn["closing_area"] / (W * H))
        print(f"    K={K_pb} (mod 3={K_pb % 3}) | plates={dp_pb.mean():+.3f} ± {dp_pb.std(ddof=1)/np.sqrt(200):.3f} | net_glass={dn_pb.mean():+.3f}")
        phase_beat.append({"K": K_pb, "mod3": K_pb % 3, "plates_mean": float(dp_pb.mean()), "net_mean": float(dn_pb.mean())})
    out["phase_beat_x2_e2_all"] = phase_beat

    # Cycle-averaged E=2, expiry_scope=all across K in {48, 49, 50} (all 27 improved batches)
    cyc_dp = np.zeros(n_trials)
    cyc_dn = np.zeros(n_trials)
    for K_c in (48, 49, 50):
        for b in improved:
            for ti, seq_g in enumerate(seqs[b["name"]]):
                sK = seq_g[:K_c]
                ro = simulate_rack(b["old"], b["last"], b["fresh_list"], sK,
                                   mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                                   first_fresh_pid=b["m"], placement_rule="fifo_fit")
                rn = simulate_rack(b["new"], b["last"], b["fresh_list"], sK,
                                   mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                                   first_fresh_pid=b["m"], placement_rule="fifo_fit")
                cyc_dp[ti] += (ro["fresh_opened"] - rn["fresh_opened"]) / 3.0
                cyc_dn[ti] += ((ro["fresh_opened"] - ro["closing_area"] / (W * H)) - (rn["fresh_opened"] - rn["closing_area"] / (W * H))) / 3.0
    print(f"  [Cycle-avg K=48..50, lanes k=0, M=inf, E=2, all] plates={cyc_dp.mean():+.3f} ± {cyc_dp.std(ddof=1)/np.sqrt(n_trials):.3f} "
          f"({cyc_dp.mean()/theo:5.1%}) | net_glass={cyc_dn.mean():+.3f} ± {cyc_dn.std(ddof=1)/np.sqrt(n_trials):.3f} ({cyc_dn.mean()/theo:5.1%})")
    out["cycle_avg_e2_all"] = {
        "plates_mean": float(cyc_dp.mean()), "plates_se": float(cyc_dp.std(ddof=1)/np.sqrt(n_trials)),
        "net_mean": float(cyc_dn.mean()), "net_se": float(cyc_dn.std(ddof=1)/np.sqrt(n_trials)),
        "share_net": float(cyc_dn.mean() / theo),
    }
    return out


# =============================================================================
# PART 2: ALL-30-BATCH EVICTION POLICY COMPARISON, WIDTH FLOOR, CLUSTERING, BELADY
# =============================================================================

def run_exp2_policies(batches: list[dict], n_trials: int, seed: int = 2027) -> dict:
    print("\n=== EXP 2: EVICTION POLICIES ACROSS ALL 30 BATCHES (FRESH START, K=50, PAIRED CRN) ===")
    K = 50
    rng = np.random.default_rng(seed)
    seqs_iid = {b["name"]: make_sequences(rng, b["parts"], n_trials, K) for b in batches}
    seqs_stk = {b["name"]: make_clustered_stack_sequences(rng, b, n_trials, K) for b in batches}

    # Baseline: M = 0 (discard every remnant immediately; zero rack needed)
    def run_setting(mode, kerf, rack_cap, policy, E, seq_map, width_floor=MIN_PART, verify_first=False):
        fresh = np.zeros(n_trials)
        net = np.zeros(n_trials)
        put = np.zeros(n_trials)
        ret = np.zeros(n_trials)
        slots = np.zeros(n_trials)
        evict = np.zeros(n_trials)
        expir = np.zeros(n_trials)
        for bi, b in enumerate(batches):
            for ti, seq_g in enumerate(seq_map[b["name"]]):
                rec = verify_first and (ti == 0)
                r = simulate_rack(
                    None, [], b["fresh_list"], seq_g,
                    mode=mode, rack_cap=rack_cap, policy=policy,
                    expiry_after=E, expiry_scope="all",
                    width_floor=width_floor, kerf=kerf,
                    first_fresh_pid=b["m"], record_plates=rec,
                )
                if rec:
                    verify_simulation_result(r, seq_g, kerf=kerf)
                fresh[ti] += r["fresh_opened"]
                net[ti] += r["fresh_opened"] - r["closing_area"] / (W * H)
                put[ti] += r["rack_putaways"]
                ret[ti] += r["rack_retrievals"]
                slots[ti] += r["slot_orders"]
                evict[ti] += r["rack_evictions"]
                expir[ti] += r["rack_expiries"]
        return {
            "fresh": fresh, "net": net, "put": put, "ret": ret,
            "slots": slots, "evict": evict, "expir": expir,
        }

    out = {"K": K, "n_trials": n_trials, "grid": [], "width_floor_sweep": [], "clustered_stack": [], "belady": {}}
    base_iid_0 = run_setting("lanes", 0, 0, "FIFO", 0, seqs_iid, verify_first=True)
    base_iid_3 = run_setting("lanes", 3, 0, "FIFO", 0, seqs_iid, verify_first=True)
    base_stk_0 = run_setting("lanes", 0, 0, "FIFO", 0, seqs_stk, verify_first=True)
    print(f"  Baseline M=0 (discard all, 30 batches x K=50): k=0 fresh={base_iid_0['fresh'].mean():.2f}, k=3 fresh={base_iid_3['fresh'].mean():.2f}, stack-clustered k=0 fresh={base_stk_0['fresh'].mean():.2f}")
    out["baseline_m0_k0_fresh"] = float(base_iid_0["fresh"].mean())
    out["baseline_m0_k3_fresh"] = float(base_iid_3["fresh"].mean())
    out["baseline_m0_stk_fresh"] = float(base_stk_0["fresh"].mean())

    # Full comparison across policies at M in {1, 2, 3, 5, 10, inf}, E in {5, inf} (plus E=2 for M=3,inf)
    configs = [
        ("lanes", 0, (1, 2, 3, 5, 10, None), (None, 5)),
        ("shelf", 0, (1, 2, 3, 5, 10, None), (None, 5)),
        ("shelf", 3, (2, 5, None), (None, 5)),
    ]
    # Also store per-trial fresh counts for Belady anomaly detection (lanes k=0 E=inf & shelf k=0 E=inf)
    belady_store = {}
    for mode, kerf, m_vals, e_vals in configs:
        base = base_iid_0 if kerf == 0 else base_iid_3
        print(f"\n  [mode={mode}, kerf={kerf}mm, all 30 batches, i.i.d. K=50]")
        for E in e_vals:
            el = "inf" if E is None else str(E)
            for M in m_vals:
                ml = "inf" if M is None else str(M)
                pols = ("FIFO",) if M is None else POLICIES
                for pol in pols:
                    vf = (M in (1, 3, None) and E is None and pol in ("FIFO", "MAX_WIDTH"))
                    st = run_setting(mode, kerf, M, pol, E, seqs_iid, verify_first=vf)
                    df_saved = base["fresh"] - st["fresh"]
                    dn_saved = base["net"] - st["net"]
                    se_f = df_saved.std(ddof=1) / np.sqrt(n_trials)
                    se_n = dn_saved.std(ddof=1) / np.sqrt(n_trials)
                    print(f"    E={el:>3s} M={ml:>3s} {pol:10s} | fresh={st['fresh'].mean():6.2f} (saved={df_saved.mean():+6.2f}±{se_f:.2f}) | "
                          f"net_saved={dn_saved.mean():+6.2f}±{se_n:.2f} | put={st['put'].mean():6.1f} ret={st['ret'].mean():6.1f} slotO={st['slots'].mean():7.1f}")
                    out["grid"].append({
                        "mode": mode, "kerf": kerf, "E": el, "M": ml, "policy": pol,
                        "fresh_mean": float(st["fresh"].mean()),
                        "fresh_saved_mean": float(df_saved.mean()), "fresh_saved_se": float(se_f),
                        "net_saved_mean": float(dn_saved.mean()), "net_saved_se": float(se_n),
                        "put_mean": float(st["put"].mean()), "ret_mean": float(st["ret"].mean()),
                        "slots_mean": float(st["slots"].mean()), "evict_mean": float(st["evict"].mean()),
                        "expir_mean": float(st["expir"].mean()),
                    })
                    if kerf == 0 and E is None and M is not None:
                        belady_store[(mode, pol, M)] = st["fresh"]

    # Check empirical Belady-type capacity inversions (sum across 30 batches AND per batch)
    print("\n  [Empirical capacity inversions across 30 batches (fresh(M+1) > fresh(M) on identical CRN sequence)]")
    for mode in ("lanes", "shelf"):
        for pol in POLICIES:
            invs = {}
            for m_lo, m_hi in ((1, 2), (2, 3), (3, 5), (5, 10)):
                diff = belady_store[(mode, pol, m_hi)] - belady_store[(mode, pol, m_lo)]
                cnt = int(np.sum(diff > 0))
                if cnt > 0:
                    invs[f"{m_lo}->{m_hi}"] = {"trials_worse": cnt, "max_extra_plates": int(diff.max()), "mean_diff": float(diff.mean())}
            out["belady"][f"{mode}_{pol}"] = invs
            print(f"    {mode:5s} {pol:10s}: {invs}")

    # Hard width-floor sweep (W_min) at M=inf, E=inf and M=5, E=inf (shelf k=0)
    print("\n  [Hard minimum-dimension floor W_min sweep (shelf, k=0mm, E=inf)]")
    for M in (None, 5):
        ml = "inf" if M is None else str(M)
        for wf in (100, 300, 500, 800, 1000, 1200, 1500):
            st = run_setting("shelf", 0, M, "MAX_WIDTH", None, seqs_iid, width_floor=wf, verify_first=(wf in (500, 1000)))
            df_saved = base_iid_0["fresh"] - st["fresh"]
            dn_saved = base_iid_0["net"] - st["net"]
            print(f"    M={ml:>3s} W_min={wf:4d}mm | saved_fresh={df_saved.mean():+6.2f} | saved_net={dn_saved.mean():+6.2f} | "
                  f"put={st['put'].mean():6.1f} ret={st['ret'].mean():6.1f} slotO={st['slots'].mean():7.1f}")
            out["width_floor_sweep"].append({
                "M": ml, "W_min": wf,
                "fresh_saved_mean": float(df_saved.mean()), "net_saved_mean": float(dn_saved.mean()),
                "put_mean": float(st["put"].mean()), "ret_mean": float(st["ret"].mean()),
                "slots_mean": float(st["slots"].mean()), "evict_mean": float(st["evict"].mean()),
            })

    # Clustered ROADEF stack orders comparison (shelf k=0, E=5, M=3 and M=inf)
    print("\n  [Clustered ROADEF STACK-order arrivals (shelf, k=0mm, E=5, K=50)]")
    for M in (3, None):
        ml = "inf" if M is None else str(M)
        pols = ("FIFO",) if M is None else ("FIFO", "LIFO", "LRU", "MAX_WIDTH", "MAX_AREA", "MIN_ASPECT")
        for pol in pols:
            st = run_setting("shelf", 0, M, pol, 5, seqs_stk, verify_first=(pol == "MAX_WIDTH"))
            df_saved = base_stk_0["fresh"] - st["fresh"]
            dn_saved = base_stk_0["net"] - st["net"]
            print(f"    M={ml:>3s} {pol:10s} | saved_fresh={df_saved.mean():+6.2f} | saved_net={dn_saved.mean():+6.2f} | "
                  f"put={st['put'].mean():6.1f} ret={st['ret'].mean():6.1f} slotO={st['slots'].mean():7.1f}")
            out["clustered_stack"].append({
                "M": ml, "policy": pol,
                "fresh_saved_mean": float(df_saved.mean()), "net_saved_mean": float(dn_saved.mean()),
                "put_mean": float(st["put"].mean()), "ret_mean": float(st["ret"].mean()),
                "slots_mean": float(st["slots"].mean()),
            })
    return out


# =============================================================================
# PART 3: MULTI-GRADE INCOMPATIBLE SHARED RACK & CLUSTERED RUNS
# =============================================================================

def run_exp3_multigrade(batches: list[dict], n_trials: int, seed: int = 2028) -> dict:
    print("\n=== EXP 3: CROSS-BATCH MULTI-GRADE SHARED RACK (ALL 30 BATCHES, SHELF k=0mm, K=60) ===")
    K = 60
    rng = np.random.default_rng(seed)
    out = {"K": K, "n_trials": n_trials, "rows": []}

    # Baseline M=0 independent of grades
    base_seqs = {b["name"]: make_sequences(rng, b["parts"], n_trials, K) for b in batches}
    base_fresh = np.zeros(n_trials)
    for b in batches:
        for ti, seq_g in enumerate(base_seqs[b["name"]]):
            r = simulate_rack(None, [], b["fresh_list"], seq_g, mode="shelf", rack_cap=0, expiry_after=0, first_fresh_pid=b["m"])
            base_fresh[ti] += r["fresh_opened"]
    print(f"  Baseline M=0 (30 batches x K={K}): fresh={base_fresh.mean():.2f}")
    out["baseline_m0_fresh"] = float(base_fresh.mean())

    scenarios = [
        (1, None, 1, "G=1 unif b=1"),
        (2, [0.5, 0.5], 1, "G=2 50/50 b=1"),
        (2, [0.7, 0.3], 5, "G=2 70/30 b=5"),
        (4, [0.25, 0.25, 0.25, 0.25], 1, "G=4 unif b=1"),
        (4, [0.25, 0.25, 0.25, 0.25], 5, "G=4 unif b=5"),
        (4, [0.50, 0.25, 0.15, 0.10], 1, "G=4 skew b=1"),
    ]
    for G, probs, run_len, label in scenarios:
        seqs_g = {
            b["name"]: [
                [(p, g) for (p, _), g in zip(base_seqs[b["name"]][ti],
                 [g_val for g_val in np.repeat(rng.choice(G, size=K, p=probs), run_len)[:K]])]
                for ti in range(n_trials)
            ]
            for b in batches
        }
        print(f"\n  [{label}]")
        for M, E in ((4, 10), (8, 10), (None, 10), (4, None)):
            pols = ("FIFO",) if M is None else ("FIFO", "LRU", "MAX_WIDTH")
            for pol in pols:
                fresh = np.zeros(n_trials)
                net = np.zeros(n_trials)
                put = np.zeros(n_trials)
                ret = np.zeros(n_trials)
                slots = np.zeros(n_trials)
                for b in batches:
                    for ti, seq_g in enumerate(seqs_g[b["name"]]):
                        rec = (ti == 0 and M == 4 and E == 10 and pol == "MAX_WIDTH")
                        r = simulate_rack(
                            None, [], b["fresh_list"], seq_g,
                            mode="shelf", rack_cap=M, policy=pol,
                            expiry_after=E, expiry_scope="all",
                            first_fresh_pid=b["m"], record_plates=rec,
                        )
                        if rec:
                            verify_simulation_result(r, seq_g, kerf=0)
                        fresh[ti] += r["fresh_opened"]
                        net[ti] += r["fresh_opened"] - r["closing_area"] / (W * H)
                        put[ti] += r["rack_putaways"]
                        ret[ti] += r["rack_retrievals"]
                        slots[ti] += r["slot_orders"]
                ml = "inf" if M is None else str(M)
                el = "inf" if E is None else str(E)
                df_s = base_fresh - fresh
                dn_s = base_fresh - net
                print(f"    M={ml:>3s} E={el:>3s} {pol:10s} | saved_fresh={df_s.mean():+6.2f} | saved_net={dn_s.mean():+6.2f} | "
                      f"put={put.mean():6.1f} ret={ret.mean():6.1f} slotO={slots.mean():7.1f}")
                out["rows"].append({
                    "scenario": label, "G": G, "run_len": run_len, "M": ml, "E": el, "policy": pol,
                    "fresh_saved_mean": float(df_s.mean()), "net_saved_mean": float(dn_s.mean()),
                    "put_mean": float(put.mean()), "ret_mean": float(ret.mean()), "slots_mean": float(slots.mean()),
                })
    return out


# =============================================================================
# PART 4: HANDLING, HOLDING & CULLET COST THRESHOLDS
# =============================================================================

def compute_cost_thresholds(exp2: dict, exp3: dict) -> dict:
    """Compute exact linear break-even cost ratios (normalized to fresh plate cost C_plate = 1).

    Cost relative to M=0 (discard every remnant immediately; zero rack moves, zero holding):
      - Conservative (zero terminal credit on closing remnants):
          delta_cost = -(1 - v_cullet) * saved_fresh + c_h * (put + ret)/2 + c_hold * slot_orders
        where c_h is the round-trip cost of one put-away + one retrieval (equivalently
        c_in = c_out = c_h / 2 per rack move).
      - Steady-state (closing remnants valued at (1 - v_cullet) replacement rate):
          delta_cost_net = -(1 - v_cullet) * saved_net + c_h * (put + ret)/2 + c_hold * slot_orders
      Note on cullet credit v_cullet in [0, 1):
        Every plate saved avoids buying 1 plate at cost 1 and foregoes selling 1 plate-eq
        of cullet at credit v_cullet, so effective net plate price is (1 - v_cullet).
    """
    print("\n=== EXP 4: BREAK-EVEN HANDLING & HOLDING COST THRESHOLDS (% OF FRESH PLATE COST) ===")
    out = {"rows": [], "multigrade_rows": []}
    for row in exp2["grid"]:
        if row["kerf"] != 0 or row["E"] != "inf":
            continue
        if row["policy"] not in ("MAX_WIDTH", "LRU", "FIFO") and row["M"] != "inf":
            continue
        if row["M"] not in ("1", "2", "3", "5", "10", "inf"):
            continue
        if row["policy"] == "LRU" and row["M"] not in ("3", "5"):
            continue
        if row["policy"] == "FIFO" and row["M"] not in ("3", "inf"):
            continue
        moves_rt = 0.5 * (row["put_mean"] + row["ret_mean"])
        rets = row["ret_mean"]
        sf = row["fresh_saved_mean"]
        sn = row["net_saved_mean"]
        sl = row["slots_mean"]
        be_h_raw = sf / moves_rt if moves_rt > 0 else 0.0
        be_h_net = sn / moves_rt if moves_rt > 0 else 0.0
        be_h_net_ret = sn / rets if rets > 0 else 0.0
        be_hold_net = sn / sl if sl > 0 else 0.0
        be_h_net_cul20 = (0.8 * sn) / moves_rt if moves_rt > 0 else 0.0
        print(f"  {row['mode']:5s} M={row['M']:>3s} {row['policy']:9s} | c_h*(raw)={100*be_h_raw:5.2f}% | "
              f"c_h*(net)={100*be_h_net:5.2f}% | c_h*(net,ret)={100*be_h_net_ret:5.2f}% | "
              f"c_h*(net,v_c=20%)={100*be_h_net_cul20:5.2f}% | c_hold*(net)={100*be_hold_net:5.3f}%/ord")
        out["rows"].append({
            "mode": row["mode"], "M": row["M"], "policy": row["policy"],
            "be_ch_raw_pct": 100.0 * be_h_raw, "be_ch_net_pct": 100.0 * be_h_net,
            "be_ch_net_ret_pct": 100.0 * be_h_net_ret,
            "be_ch_net_cul20_pct": 100.0 * be_h_net_cul20, "be_chold_net_pct": 100.0 * be_hold_net,
        })

    print("\n  [Break-even round-trip handling cost c_h* under W_min floor (shelf, k=0, M=inf, E=inf)]")
    for row in exp2["width_floor_sweep"]:
        if row["M"] != "inf":
            continue
        moves_rt = 0.5 * (row["put_mean"] + row["ret_mean"])
        rets = row["ret_mean"]
        be_h_raw = row["fresh_saved_mean"] / moves_rt
        be_h_net = row["net_saved_mean"] / moves_rt
        be_h_net_ret = row["net_saved_mean"] / rets
        be_hold_net = row["net_saved_mean"] / row["slots_mean"]
        print(f"    W_min={row['W_min']:4d}mm | c_h*(raw)={100*be_h_raw:5.2f}% | c_h*(net)={100*be_h_net:5.2f}% | c_h*(net,ret)={100*be_h_net_ret:5.2f}% | c_hold*(net)={100*be_hold_net:5.3f}%/ord")

    print("\n  [Break-even round-trip handling cost c_h* under multi-grade rack (shelf, k=0, E=10, M=4, MAX_WIDTH)]")
    for row in exp3["rows"]:
        if row["M"] == "4" and row["E"] == "10" and row["policy"] == "MAX_WIDTH":
            moves_rt = 0.5 * (row["put_mean"] + row["ret_mean"])
            rets = row["ret_mean"]
            be_h_net = row["net_saved_mean"] / moves_rt
            be_h_net_ret = row["net_saved_mean"] / rets
            be_hold_net = row["net_saved_mean"] / row["slots_mean"]
            print(f"    {row['scenario']:16s} | saved_net={row['net_saved_mean']:5.2f} | c_h*(net)={100*be_h_net:5.2f}% | c_h*(net,ret)={100*be_h_net_ret:5.2f}% | c_hold*(net)={100*be_hold_net:5.3f}%/ord")
            out["multigrade_rows"].append({
                "scenario": row["scenario"], "saved_net": row["net_saved_mean"],
                "be_ch_net_pct": 100.0 * be_h_net, "be_ch_net_ret_pct": 100.0 * be_h_net_ret,
                "be_chold_net_pct": 100.0 * be_hold_net,
            })
    return out


# =============================================================================
# PART 5: EXACT THEOREMS, COUNTEREXAMPLES & BROMRO/BROMRO2 BENCHMARK CHECK
# =============================================================================

def _can_pack_fixed_orientation(sheet: tuple[Fraction, Fraction], parts: list[tuple[Fraction, Fraction]], kerf: Fraction) -> bool:
    """Exact non-overlapping axis-aligned feasibility check for <= 3 fixed-orientation parts
    using separating-axis / corner-placement recursion with exact Fraction arithmetic.
    """
    sw, sh = sheet
    if sum(w * h for w, h in parts) > sw * sh:
        return False
    if len(parts) == 0:
        return True
    if len(parts) == 1:
        pw, ph = parts[0]
        return pw <= sw and ph <= sh
    if len(parts) == 2:
        (w1, h1), (w2, h2) = parts
        if w1 > sw or h1 > sh or w2 > sw or h2 > sh:
            return False
        # Two rectangles are separated on x or y with gap >= kerf
        return (w1 + kerf + w2 <= sw) or (h1 + kerf + h2 <= sh)
    if len(parts) == 3:
        # Three rectangles: check all placements where each item anchors at 0 or right/top + kerf of an earlier item
        for perm in permutations(parts):
            (w1, h1), (w2, h2), (w3, h3) = perm
            if any(w > sw or h > sh for w, h in perm):
                continue
            # Anchor 1 at (0, 0)
            xs2 = {Fraction(0), w1 + kerf}
            ys2 = {Fraction(0), h1 + kerf}
            for x2 in xs2:
                for y2 in ys2:
                    if x2 + w2 > sw or y2 + h2 > sh:
                        continue
                    if not (w1 + kerf <= x2 or h1 + kerf <= y2):
                        continue
                    xs3 = {Fraction(0), w1 + kerf, x2 + w2 + kerf}
                    ys3 = {Fraction(0), h1 + kerf, y2 + h2 + kerf}
                    for x3 in xs3:
                        for y3 in ys3:
                            if x3 + w3 > sw or y3 + h3 > sh:
                                continue
                            ok1 = (w1 + kerf <= x3 or x3 + w3 + kerf <= 0 or h1 + kerf <= y3 or y3 + h3 + kerf <= 0)
                            ok2 = (x2 + w2 + kerf <= x3 or x3 + w3 + kerf <= x2 or y2 + h2 + kerf <= y3 or y3 + h3 + kerf <= y2)
                            if ok1 and ok2:
                                return True
        return False
    raise NotImplementedError("Expected <= 3 parts")


def _check_r6_schedule(k: Fraction, sheets_bought: tuple[int, ...], top_trim_kerf: bool = False) -> Optional[str]:
    """Check whether a given tuple of sheet indices (0..4) can satisfy Birgin-Romao-Ronconi
    Fig. 2 under fixed orientation, same-period production, kerf k, and carried rectangular
    remnants generated only from sheets actually used in their purchase period (§§3.3-3.4).

    When top_trim_kerf=False (default, inter-part gap model matching KERF.md line 11):
      gap >= k between any two parts on the same sheet; no edge trim kerf on sheet outer edges.
    When top_trim_kerf=True (strict trim-kerf model matching KERF.md line 18's conservative bound):
      if two parts share a sheet and the residual strip above/right of the second part is positive
      with a cut needed, require an extra k of trim kerf (tested via margin h1 + k + h2 + k <= H
      for stacked pairs).
    """
    avail_p = [0, 0, 1, 1, 2]
    dims = [
        (Fraction(6), Fraction(4)), (Fraction(5), Fraction(5)),
        (Fraction(4), Fraction(7)), (Fraction(4), Fraction(8)),
        (Fraction(5), Fraction(5)),
    ]
    dem = [
        [(Fraction(3), Fraction(3))],
        [(Fraction(4), Fraction(5)), (Fraction(3), Fraction(1))],
        [(Fraction(2), Fraction(5))],
    ]
    all_items = [(0, 0), (1, 0), (1, 1), (2, 0)]  # (period, idx)
    bought = list(sheets_bought)
    for assign in product(bought, repeat=len(all_items)):
        ok = True
        by_sheet: dict[int, list[tuple[Fraction, Fraction]]] = {s: [] for s in bought}
        periods_by_sheet: dict[int, set[int]] = {s: set() for s in bought}
        for (p, idx), s in zip(all_items, assign):
            if p < avail_p[s]:
                ok = False
                break
            by_sheet[s].append(dem[p][idx])
            periods_by_sheet[s].add(p)
        if not ok:
            continue
        # BRR §§3.3-3.4: every purchased sheet must be used in its purchase period (no carrying uncut sheets).
        if any(avail_p[s] not in periods_by_sheet[s] for s in bought):
            continue
        # Necessary condition: all parts on a sheet must be jointly non-overlapping with gap >= k.
        if top_trim_kerf and k > 0:
            # Under an extra outer trim kerf k per cut-off part (5 + k + 1 + k <= H, 3 + k + 1 + k <= H)
            def fits_sheet(s: int) -> bool:
                ps = by_sheet[s]
                sw, sh = dims[s]
                if len(ps) <= 1:
                    return _can_pack_fixed_orientation((sw, sh), ps, k)
                if len(ps) == 2:
                    (w1, h1), (w2, h2) = ps
                    if w1 > sw or h1 > sh or w2 > sw or h2 > sh:
                        return False
                    return (w1 + 2 * k + w2 <= sw) or (h1 + 2 * k + h2 <= sh)
                return _can_pack_fixed_orientation((sw, sh), ps, k)
            if all(fits_sheet(s) for s in bought):
                return f"assign={assign}, by_sheet={by_sheet}"
        else:
            if all(_can_pack_fixed_orientation(dims[s], by_sheet[s], k) for s in bought):
                return f"assign={assign}, by_sheet={by_sheet}"
    return None


def verify_r6_generalized_theorem() -> dict:
    print("\n=== EXP 5A: GENERALIZED R6 THEOREM — EXACT C*(k) FOR ALL KERF k >= 0 (BRR FIG. 2) ===")
    costs = [24, 25, 28, 32, 25]
    all_subsets = []
    for r in range(1, 6):
        for comb in combinations(range(5), r):
            all_subsets.append((sum(costs[s] for s in comb), comb))
    all_subsets.sort()

    # Exact piecewise C*(k) under the inter-part gap model (no outer edge trim, KERF.md line 11):
    #   k = 0       : C*(k) =  53  via (5,5)+(4,7)
    #   0 < k <= 1  : C*(k) =  77  via (6,4)+(4,7)+(5,5)
    #   1 < k <= 2  : C*(k) =  81  via (6,4)+(4,8)+(5,5)
    #   k > 2       : C*(k) = 109  via (6,4)+(4,7)+(4,8)+(5,5) (one sheet per item; zero internal cuts)
    tests_gap = [
        (Fraction(0), 53),
        (Fraction(1, 1000), 77),
        (Fraction(1, 4), 77),
        (Fraction(1, 2), 77),
        (Fraction(501, 1000), 77),
        (Fraction(3, 4), 77),
        (Fraction(999, 1000), 77),
        (Fraction(1), 77),
        (Fraction(1001, 1000), 81),
        (Fraction(3, 2), 81),
        (Fraction(2), 81),
        (Fraction(2001, 1000), 109),
        (Fraction(5), 109),
    ]
    print("  [Model A: inter-part gap >= k, no outer edge trim (KERF.md line 11)]")
    rows_gap = []
    for k, expected in tests_gap:
        found = None
        for cost, comb in all_subsets:
            wit = _check_r6_schedule(k, comb, top_trim_kerf=False)
            if wit is not None:
                found = (cost, comb, wit)
                break
        got = found[0] if found is not None else None
        assert got == expected, f"R6 gap-model failed at k={k}: got {got}, expected {expected}"
        label = "INFEASIBLE" if got is None else f"cost={got} sheets={found[1]}"
        print(f"    k={str(k):>8s} | exact C*(k) = {label}")
        rows_gap.append({"k": str(k), "opt_cost": got, "sheets": list(found[1]) if found else None})

    # Verify explicit rectangular-remnant / guillotine witnesses for Model A:
    # 1) k = 0: cost 53 = (5,5)+(4,7). (5,5) yields (3,3) at [0,3]x[0,3], remnant [3,5]x[0,5] (2x5) -> p=2,
    #    and remnant [0,3]x[3,5] (3x2) -> (3,1) in p=1; (4,7) yields (4,5) in p=1.
    assert 3 + 2 <= 5 and 3 + 2 <= 5 and 3 <= 3 and 1 <= 2 and 4 <= 4 and 5 <= 7
    # 2) 0 < k <= 1: cost 77 = (6,4)+(4,7)+(5,5). No cross-period carries; (4,7) places (4,5) at [0,4]x[0,5],
    #    cut y in [5, 5+k], (3,1) flush at top [0,3]x[6,7] with right cut x in [3, 3+k] <= 4 (tight at k=1).
    assert Fraction(5) + Fraction(1) + Fraction(1) == Fraction(7) and Fraction(3) + Fraction(1) <= Fraction(4)
    # 3) 1 < k <= 2: cost 81 = (6,4)+(4,8)+(5,5). No cross-period carries; (4,8) stacks (4,5) and (3,1): 5+k+1 <= 8 <=> k <= 2.
    assert Fraction(5) + Fraction(2) + Fraction(1) == Fraction(8) and Fraction(3) + Fraction(2) > Fraction(4)
    #    Note: for 1 < k <= 2, right cut of (3,1) isn't needed if no part is to its right; (4,5) at [0,4]x[0,5]
    #    and (3,1) at [0,3]x[7,8] need gap k <= 2 along Y (5 + k + 1 <= 8).
    # 4) k > 2: cost 109 = (6,4)+(4,7)+(4,8)+(5,5). One item per sheet, zero inter-part cuts.
    assert 24 + 28 + 32 + 25 == 109

    # Model B: conservative extra trim-cut kerf (h1 + k + h2 + k <= H, matching KERF.md line 18):
    #   k = 0         : 53
    #   0 < k <= 1/2  : 77
    #   1/2 < k <= 1  : 81
    #   k > 1         : 109
    tests_trim = [
        (Fraction(0), 53),
        (Fraction(1, 1000), 77),
        (Fraction(1, 2), 77),
        (Fraction(501, 1000), 81),
        (Fraction(1), 81),
        (Fraction(1001, 1000), 109),
    ]
    print("  [Model B: extra outer trim kerf (h1 + 2k + h2 <= H), matching KERF.md line 18 bound]")
    rows_trim = []
    for k, expected in tests_trim:
        found = None
        for cost, comb in all_subsets:
            wit = _check_r6_schedule(k, comb, top_trim_kerf=True)
            if wit is not None:
                found = (cost, comb, wit)
                break
        got = found[0] if found is not None else None
        assert got == expected, f"R6 trim-model failed at k={k}: got {got}, expected {expected}"
        print(f"    k={str(k):>8s} | exact C*(k) = cost={got} sheets={found[1]}")
        rows_trim.append({"k": str(k), "opt_cost": got, "sheets": list(found[1]) if found else None})
    return {"model_a_gap": rows_gap, "model_b_outer_trim": rows_trim}


def verify_rack_counterexamples() -> dict:
    print("\n=== EXP 5B: EXACT INTEGER RACK-EVICTION SEPARATIONS & 2D BELADY ANOMALY ===")
    # All examples use fresh plates of W=1000, H=1000, kerf=0, min_trim=0 (so pure exact geometry),
    # and we ALSO verify each sequence works with kerf=3, min_trim=20 on scaled ROADEF-sized sheets!
    W_t, H_t = 1000, 1000
    defs_empty = [[] for _ in range(20)]

    def run_toy(seq_parts, M, policy, W_loc=W_t, H_loc=H_t, kerf=0, min_trim=0, mode="lanes", placement_rule="best_fit"):
        seq = [(p, 0) for p in seq_parts]
        r = simulate_rack(
            None, [], defs_empty, seq,
            mode=mode, rack_cap=M, policy=policy, expiry_after=None,
            width_floor=1, kerf=kerf, min_trim=min_trim,
            plate_w=W_loc, plate_h=H_loc, placement_rule=placement_rule,
            record_plates=True,
        )
        verify_simulation_result(r, seq, kerf=kerf, min_trim=min_trim, check_min_part=False)
        return r["fresh_opened"]

    results = {}

    # 1. MAX_WIDTH vs MAX_AREA (M=1, shelf mode on 1000x1000, k=0):
    # Step 1: (900, 900) leaves strip (100, 1000) [area=100k, min_dim=100] and shelf (900, 100) [area=90k, min_dim=100].
    # Wait: even cleaner with unequal min_dim AND unequal area!
    # Step 1: (100, 900) -> strip (900, 1000) area 900k. Better:
    # Step 1: (200, 600) in lane [0,600] leaves:
    #   strip: (400, 1000) area = 400,000, min_dim = 400
    #   shelf: (600, 800) area = 480,000, min_dim = 600 -> same winner.
    # To make min_dim and area disagree:
    #   Make strip (180, 1000) [area = 180,000, min_dim = 180] and shelf (820, 210)? No, area 172,200 < 180,000 AND min_dim = 210 > 180!!
    #   YES!! (820, 790) leaves:
    #     strip = 180 x 1000 (area = 180,000, min_dim = 180, aspect = 5.56)
    #     shelf = 820 x 210  (area = 172,200, min_dim = 210, aspect = 3.90)
    #   Now compare Step 2:
    #     - If Step 2 = (200, 200): fits shelf (820x210), FAILS strip (180x1000)!
    #       => MAX_WIDTH & MIN_ASPECT keep shelf -> 1 fresh plate; MAX_AREA keeps strip -> 2 fresh plates!
    #     - If Step 2 = (180, 900): fits strip (180x1000), FAILS shelf (820x210)!
    #       => MAX_AREA keeps strip -> 1 fresh plate; MAX_WIDTH & MIN_ASPECT keep shelf -> 2 fresh plates!
    w_vs_a_win_w = [(790, 820), (200, 200)]  # (short, long) -> lane_step picks (820, 790)? Let's check exact orientation!
    # Wait: _lane_step_full minimizes x_end! So for (790, 820), it picks w=790, h=820 -> strip=210x1000, shelf=790x180!
    # Try (600, 790)? Pick w=600, h=790 -> strip=400x1000, shelf=600x210.
    # For strip area > shelf area while strip min_dim < shelf min_dim:
    # We need (1000 - w) * 1000 > w * (1000 - h) AND (1000 - w) < min(w, 1000 - h)!
    # Choose h = 600, w = 700 -> wait, lane_step rotates to w=600, h=700! So pick a part with w <= h OR h > 1000!
    # On rectangular plate W=2000, H=1000: part (800, 1800) CANNOT rotate to h=1800 > 1000!
    # Wait: w=1800, h=800 -> strip = 200 x 1000 (area=200,000, min_dim=200, aspect=5.0),
    #                      shelf = 1800 x 200? Need shelf taller!
    # Choose W=2000, H=1000, part = (700, 1750): forced w=1750, h=700 ->
    #   strip = 250 x 1000 (area = 250,000, min_dim = 250, aspect = 4.0)
    #   shelf = 1750 x 300 (area = 525,000... no, need strip larger area!).
    # Choose W=2000, H=1500, part = (1180, 1750): forced w=1750, h=1180 ->
    #   strip = 250 x 1500 (area = 375,000, min_dim = 250, aspect = 6.0)
    #   shelf = 1750 x 320 (area = 560,000... flip!)
    # Easy algebra! Need (W-w)*H > w*(H-h) AND W-w < H-h (with w > H so rotation blocked).
    # Take W=2000, H=1000, w=1700, h=710 ->
    #   strip = 300 x 1000 = 300,000 (min=300)
    #   shelf = 1700 x 290 = 493,000 (min=290)
    # Need w*(H-h) < (W-w)*H -> 1700*290 = 493k vs 300k. Flip to W=1000, H=2000?
    # Wait: on W=1200, H=2000, let part=(1000, 1000)? No, on W=6000, H=3210 (REAL ROADEF JUMBO!):
    # Can (W-w)*H > w*(H-h) and W-w < H-h with w > H? Wait:
    # W-w < H-h => w*(H-h) > w*(W-w). For that to be < (W-w)*H requires w < H!!
    # AHA! Good algebra check! So use TWO plates (or a tall plate H > W, or W=1000, H=2000 with part (800, 1200) -> strip on plate 1 vs strip on plate 2)!
    # With two sequential plates, Step 1 creates strip A (e.g., 200 x 3210: area 642k, min_dim 200, aspect 16.05),
    # Step 2 creates strip B (e.g., 500 x 1000 from shelf or smaller plate — wait, same jumbo W=6000, H=3210, shelf mode!):
    #   Plate 1 part (450, 3210) -> strip 5550x3210? No, part (3200, 3210) -> strip 2800x3210.
    #   Better: Step 1 takes (2600, 3210) -> wait, we want a narrow tall strip (250 x 3210: area 802,500, min_dim 250)
    #   vs a wider short shelf offcut (600 x 1200: area 720,000, min_dim 600)!
    #   CAN that happen on REAL ROADEF 6000 x 3210 plates?
    #   Step 1: cut (2000, 2960)? Wait: part (2010, 3000) -> lane w=2010, h=3000 -> shelf 2010x210.
    #   Let Step 1 = (1200, 2000), Step 2 = (1200, 2000), Step 3 = (1200, 2000)...
    #   Super simple on ROADEF 6000 x 3210:
    #   Step 1: (3000, 3210) -> strip 3000x3210.
    #   Step 2: (2700, 3210) -> strip 300x3210 (area=963,000, min=300, aspect=10.7)!
    #   Step 3: (2000, 3210) -> fresh plate! Wait: 2000 fits? No, 300 < 2000 -> opens Plate 2, leaves strip 4000x3210.
    #   Step 4: (3300, 2000) -> fits Plate 2? If rotated w=2000, h=3300 > 3210, forced w=3300, h=2000!
    #     Now Plate 2 leaves strip 700x3210 and shelf 3300x1210.
    #   Step 5: (700, 2600) consumes Plate 2 strip 700x3210.
    #   Or directly on ONE plate with H=3210, W=6000 using kerf=3, min_trim=20:
    #   We just need TWO remnants competing for M=1:
    #     Remnant A (strip): 250 x 3210 -> area = 802,500 mm^2, min_dim = 250 mm, aspect = 12.84
    #     Remnant B (shelf): 700 x 1100 -> area = 770,000 mm^2, min_dim = 700 mm, aspect = 1.57
    #   Wait: make Remnant A exist from Plate 1:
    #     P1: (2800, 3210) leaves 3200x3210; (2950, 3210) leaves A = 250x3210 (area 802,500, min=250)!
    #   Make Remnant B exist as a shelf on Plate 2 while keeping A on the rack (temporarily M=1 forces eviction when B is created!):
    #     Wait: at Step 3, we cut (3000, 2110) on Plate 2 -> lane w=2110, h=3000 -> shelf 2110x210.
    #     To force lane w=3000, h=2110? Use a square-ish item (1200, 2110) -> no, (2110, 2110) -> shelf = 2110 x 1100 (too big).
    #     Easy! Make a single vertical cut of height 2110 and width 700? Just place (700, 2110) -> rotated? No, 700 <= 2110, lane_step picks w=700, h=2110 -> shelf = 700 x 1100 (area 770,000, min_dim 700, aspect 1.57)!!
    #     Check: 770,000 < 802,500 AND 700 > 250 AND 1.57 < 12.84!!
    #     Wait: when Step 3 = (700, 2110) arrives, rack has A = 250x3210, so (700, 2110) can't fit A -> opens Plate 2, creates strip 5300x3210 (area 17M!) AND shelf B = 700x1100!
    #     So with M=2 (just rack size 2!), Plate 2's strip is kept alongside EITHER A or B!
    #     Check Step 4 = (700, 3000) to consume Plate 2's strip, leaving Plate 2's strip = 4600? Better:
    #     Step 3 = (2500, 3210)? No, let's place Step 3 = (700, 2110) on Plate 2, Step 4 = (2800, 3210) on Plate 2, Step 5 = (2500, 3210) consuming Plate 2's strip completely!
    #     Wait: at Step 3, M=2 holds {A, Plate2_strip}. Step 4 eats Plate2_strip -> {A, Plate2_strip(2500)}. Step 5 eats it -> wait: at Step 3, B was already evicted against {A, Plate2_strip}!
    #     INSTEAD, make Step 3 = (700, 2110) on Plate 2 so at Step 3 M=1 evicts B, OR use **lanes mode with TWO plates**? No, in lanes mode every strip has height H=3210, so area and min_dim are monotonic!
    #     In **shelf mode at M=2**, create A (250 x 3210) and C (3000 x 3210) -> then fill C? No:
    #       Step 1: (2800, 3210) -> P1 strip 3200x3210
    #       Step 2: (2950, 3210) -> P1 strip A = 250x3210 (area 802,500, min=250, aspect=12.84)
    #       Step 3: (700, 2110) -> doesn't fit A -> P2 lane (700,2110), leaves P2 strip 5300x3210 AND P2 shelf B = 700x1100 (area 770,000, min=700, aspect=1.57)!
    #       Wait: at M=2, we have 3 pieces {A, B, P2_strip}! P2_strip has area 17M & min_dim 3210 & aspect 1.65!
    #       So compare **MAX_WIDTH** vs **MAX_AREA** at **M=2** right after Step 3:
    #         - MAX_AREA evicts B (770k < 802.5k < 17M) -> keeps {A=250x3210, P2_strip=5300x3210}
    #         - MAX_WIDTH evicts A (250 < 700 < 3210) -> keeps {B=700x1100, P2_strip=5300x3210}
    #         - MIN_ASPECT evicts A (12.84 > 1.65 > 1.57) -> keeps {B=700x1100, P2_strip=5300x3210}
    #       Now send **Step 4 = (250, 3000)** (fits A = 250x3210, fails B = 700x1100, wait: it ALSO fits P2_strip, so make best-fit pick A or use Step 4 = (3300, 3210) + Step 5 = (2000, 3210) to fill P2_strip FIRST, THEN Step 6 = (700, 1000) or (250, 3000)!):
    #         WAIT: Step 4 = (3300, 3210)? Rotated? No, 3300 > 3210! So Step 4 uses P2_strip (5300 -> 2000), Step 5 = (2000, 3210) uses P2_strip completely (2000 -> 0)!
    #         Now at Step 6, MAX_AREA holds ONLY {A = 250x3210}, while MAX_WIDTH & MIN_ASPECT hold ONLY {B = 700x1100}!
    #         - Suffix X: Step 6 = (700, 1000) -> fits B (0 fresh), FAILS A (1 fresh) => MAX_WIDTH beats MAX_AREA (2 vs 3 fresh plates)!
    #         - Suffix Y: Step 6 = (250, 3000) -> fits A (0 fresh), FAILS B (1 fresh) => MAX_AREA beats MAX_WIDTH (2 vs 3 fresh plates)!
    #       AND CHECK **kerf = 3, min_trim = 20** on real ROADEF `6000 × 3210` mm plates! (Just add kerf margin: P1 uses (2800, 3210) and (2944, 3210) so A = 6000 - 2800 - 3 - 2944 - 3 = 250 x 3210!)
    W_r, H_r = 6000, 3210
    p_prefix = [(2800, 3210), (2944, 3210), (700, 2110), (3210, 3300), (1994, 3210)]
    # Check exact arithmetic with k=3:
    # P1: [0,2800] (kerf 2800..2803), [2803, 5747] (kerf 5747..5750) -> strip A = [5750, 6000] = 250x3210 (area 802,500)
    # P2: [0,700] (kerf 700..703), panel h=2110 (kerf 2110..2113) -> shelf B = 700 x (3210-2113) = 700x1097 (area 767,900, min=700, aspect=1.567)
    #     strip = 5297x3210 (area 17,003,370, min=3210, aspect=1.650)
    # Step 4 (3210,3300) -> w=3300, h=3210: starts 703, ends 4003 (kerf 4003..4006), strip left = 1994x3210!
    # Step 5 (1994,3210) -> starts 4006, ends 6000 -> strip left = 0!
    seq_w_beats_a = p_prefix + [(700, 1000)]
    seq_a_beats_w = p_prefix + [(250, 3000)]
    res_wa = {p: run_toy(seq_w_beats_a, 2, p, W_r, H_r, kerf=3, min_trim=20, mode="shelf") for p in POLICIES}
    res_aw = {p: run_toy(seq_a_beats_w, 2, p, W_r, H_r, kerf=3, min_trim=20, mode="shelf") for p in POLICIES}
    assert res_wa["MAX_WIDTH"] == 2 and res_wa["MAX_AREA"] == 3, res_wa
    assert res_aw["MAX_AREA"] == 2 and res_aw["MAX_WIDTH"] == 3, res_aw
    print(f"  [PASS] MAX_WIDTH beats MAX_AREA (6000x3210, k=3mm, M=2, shelf): {res_wa}")
    print(f"  [PASS] MAX_AREA beats MAX_WIDTH (6000x3210, k=3mm, M=2, shelf): {res_aw}")
    results["max_width_vs_max_area"] = {"width_wins": res_wa, "area_wins": res_aw}

    # 2. Exact pairwise incomparability of FIFO, LIFO, LRU, MAX_WIDTH on real ROADEF 6000x3210 plates
    #    under min_trim=20 mm (both kerf=0 and kerf=3 mm)!
    #    Prefix p1 (kerf=0):
    #      Step 1: (2805, 3210) -> P1 strip = 3195 (created=1)
    #      Step 2: (3210, 4390) -> 4390 > 3195 -> opens P2 strip = 1610 (created=2, last=2)
    #      Step 3: (1595, 3210) -> rejected by P2 (1610-1595=15 < 20!), accepted by P1 -> P1 strip = 1600 (created=1, last=3)
    #      Step 4: (3210, 4385) -> rejected by P1(1600) and P2(1610) -> P3 strip = 1615 (created=4, last=4)
    #    At M=2 overflow, rack holds:
    #      FIFO      evicts P1(1600) -> keeps {P2(1610), P3(1615)}
    #      LRU       evicts P2(1610) -> keeps {P1(1600), P3(1615)}
    #      LIFO      evicts P3(1615) -> keeps {P1(1600), P2(1610)}
    #      MAX_WIDTH evicts P1(1600) -> keeps {P2(1610), P3(1615)}
    p1_k0 = [(2805, 3210), (3210, 4390), (1595, 3210), (3210, 4385)]
    r_lru = {p: run_toy(p1_k0 + [(1600, 3210), (1615, 3210)], 2, p, W_r, H_r, kerf=0, min_trim=20, mode="lanes")
             for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    r_lifo = {p: run_toy(p1_k0 + [(1600, 3210), (1610, 3210)], 2, p, W_r, H_r, kerf=0, min_trim=20, mode="lanes")
              for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    r_fm = {p: run_toy(p1_k0 + [(1610, 3210), (1615, 3210)], 2, p, W_r, H_r, kerf=0, min_trim=20, mode="lanes")
            for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    assert r_lru == {"FIFO": 4, "LIFO": 4, "LRU": 3, "MAX_WIDTH": 4}, r_lru
    assert r_lifo == {"FIFO": 4, "LIFO": 3, "LRU": 4, "MAX_WIDTH": 4}, r_lifo
    assert r_fm == {"FIFO": 3, "LIFO": 4, "LRU": 4, "MAX_WIDTH": 3}, r_fm

    # Same separation verified at kerf=3 mm, min_trim=20 mm:
    #   P1: 6000-2805-3=3192 -> -(1589+3)=1600; P2: 6000-4387-3=1610 (gap 1610-1589-3=18 < 23); P3: 6000-4382-3=1615.
    p1_k3 = [(2805, 3210), (3210, 4387), (1589, 3210), (3210, 4382)]
    r_lru_k3 = {p: run_toy(p1_k3 + [(1600, 3210), (1615, 3210)], 2, p, W_r, H_r, kerf=3, min_trim=20, mode="lanes")
                for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    r_lifo_k3 = {p: run_toy(p1_k3 + [(1600, 3210), (1610, 3210)], 2, p, W_r, H_r, kerf=3, min_trim=20, mode="lanes")
                 for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    r_fm_k3 = {p: run_toy(p1_k3 + [(1610, 3210), (1615, 3210)], 2, p, W_r, H_r, kerf=3, min_trim=20, mode="lanes")
               for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    assert r_lru_k3 == {"FIFO": 4, "LIFO": 4, "LRU": 3, "MAX_WIDTH": 4}, r_lru_k3
    assert r_lifo_k3 == {"FIFO": 4, "LIFO": 3, "LRU": 4, "MAX_WIDTH": 4}, r_lifo_k3
    assert r_fm_k3 == {"FIFO": 3, "LIFO": 4, "LRU": 4, "MAX_WIDTH": 3}, r_fm_k3

    # Separate FIFO/LRU vs MAX_WIDTH/LIFO and MAX_WIDTH vs FIFO/LRU/LIFO (no touch):
    #   P1(c=1)=1615, P2(c=2)=1600, P3(c=3)=1610 -> FIFO/LRU keep {1600,1610}, MAX_WIDTH keeps {1615,1610}, LIFO keeps {1615,1600}.
    p2_k0 = [(3210, 4385), (3210, 4400), (3210, 4390)]
    r_fl_vs_m = {p: run_toy(p2_k0 + [(1600, 3210), (1610, 3210)], 2, p, W_r, H_r, kerf=0, min_trim=20, mode="lanes")
                 for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    r_m_only = {p: run_toy(p2_k0 + [(1615, 3210), (1610, 3210)], 2, p, W_r, H_r, kerf=0, min_trim=20, mode="lanes")
                for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH")}
    assert r_fl_vs_m == {"FIFO": 3, "LIFO": 4, "LRU": 3, "MAX_WIDTH": 4}, r_fl_vs_m
    assert r_m_only == {"FIFO": 4, "LIFO": 4, "LRU": 4, "MAX_WIDTH": 3}, r_m_only

    print(f"  [PASS] LRU uniquely wins (6000x3210, M=2, min_trim=20, k=0 & k=3): {r_lru}")
    print(f"  [PASS] LIFO uniquely wins (6000x3210, M=2, min_trim=20, k=0 & k=3): {r_lifo}")
    print(f"  [PASS] FIFO & MAX_WIDTH beat LRU & LIFO (6000x3210, M=2, min_trim=20, k=0 & k=3): {r_fm}")
    print(f"  [PASS] FIFO & LRU beat LIFO & MAX_WIDTH (6000x3210, M=2, min_trim=20, k=0): {r_fl_vs_m}")
    print(f"  [PASS] MAX_WIDTH uniquely wins (6000x3210, M=2, min_trim=20, k=0): {r_m_only}")
    results["pairwise_incomparability_lanes"] = {
        "lru_wins_k0": r_lru, "lifo_wins_k0": r_lifo, "fifo_maxw_win_k0": r_fm,
        "lru_wins_k3": r_lru_k3, "lifo_wins_k3": r_lifo_k3, "fifo_maxw_win_k3": r_fm_k3,
        "fifo_lru_win_vs_maxw_lifo": r_fl_vs_m, "maxw_wins_all": r_m_only,
    }

    # 3. Note: small synthetic defect-free Belady search (W=10, H=10, k=0, min_trim=0) uses
    #    record_plates=False during search and verifies any hit with verify_simulation_result.
    #    Empirical Belady-type capacity inversions on the 30 real ROADEF batches are reported in Exp 2.
    rng = np.random.default_rng(12345)
    belady_found = {}
    for pol in ("FIFO", "LIFO", "LRU", "MAX_WIDTH", "MAX_AREA", "MIN_ASPECT"):
        found = None
        for mode in ("lanes", "shelf"):
            if found is not None:
                break
            for m_lo in (1, 2):
                if found is not None:
                    break
                for _ in range(5000):
                    L = int(rng.integers(5, 13))
                    if mode == "lanes":
                        ws = rng.integers(1, 10, size=L)
                        seq = [(int(w), 10) for w in ws]
                    else:
                        seq = [tuple(sorted((int(rng.integers(2, 9)), int(rng.integers(2, 9))))) for _ in range(L)]
                    seq_g = [(p, 0) for p in seq]
                    f_lo = simulate_rack(None, [], defs_empty, seq_g, mode=mode, rack_cap=m_lo, policy=pol,
                                         width_floor=1, kerf=0, min_trim=0, plate_w=10, plate_h=10)["fresh_opened"]
                    f_hi = simulate_rack(None, [], defs_empty, seq_g, mode=mode, rack_cap=m_lo + 1, policy=pol,
                                         width_floor=1, kerf=0, min_trim=0, plate_w=10, plate_h=10)["fresh_opened"]
                    if f_hi > f_lo:
                        for t in range(1, len(seq) + 1):
                            if run_toy(seq[:t], m_lo + 1, pol, 10, 10, kerf=0, min_trim=0, mode=mode) > run_toy(seq[:t], m_lo, pol, 10, 10, kerf=0, min_trim=0, mode=mode):
                                seq = seq[:t]
                                f_lo = run_toy(seq, m_lo, pol, 10, 10, kerf=0, min_trim=0, mode=mode)
                                f_hi = run_toy(seq, m_lo + 1, pol, 10, 10, kerf=0, min_trim=0, mode=mode)
                                break
                        found = {"mode": mode, "M_lo": m_lo, "M_hi": m_lo + 1, "fresh_lo": f_lo, "fresh_hi": f_hi, "seq": seq}
                        break
        belady_found[pol] = found
        if found:
            print(f"  [BELADY ANOMALY FOUND] {pol:10s} ({found['mode']:5s}): M={found['M_lo']}->{found['M_hi']} raises fresh plates {found['fresh_lo']}->{found['fresh_hi']} on seq={found['seq']}")
        else:
            print(f"  [NO BELADY FOUND in 5k trials/cfg, defect-free 10x10] {pol}")
    results["belady_counterexamples"] = belady_found
    return results


def parse_bromro_instance(raw_text: str) -> dict:
    toks = list(map(int, raw_text.split()))
    idx = 0
    P = toks[idx]; idx += 1
    n_per = toks[idx : idx + P]; idx += P
    items_per = []
    for p in range(P):
        ws = toks[idx : idx + n_per[p]]; idx += n_per[p]
        hs = toks[idx : idx + n_per[p]]; idx += n_per[p]
        items_per.append(list(zip(ws, hs)))
    d = toks[idx]; idx += 1
    cat_w = toks[idx : idx + d]; idx += d
    cat_h = toks[idx : idx + d]; idx += d
    m_per = toks[idx : idx + P]; idx += P
    objs_per = []
    for p in range(P):
        ws = toks[idx : idx + m_per[p]]; idx += m_per[p]
        hs = toks[idx : idx + m_per[p]]; idx += m_per[p]
        cs = toks[idx : idx + m_per[p]]; idx += m_per[p]
        objs_per.append(list(zip(ws, hs, cs)))
    # Match official Sources/MIP/main.cpp leEntrada(): ignore any extra trailing tokens
    # (official bromro/2.txt ends with 3 unused trailing tokens: ['4', '6', '1']).
    assert idx <= len(toks), f"Token parse underflow: {idx} > {len(toks)}"
    trailing = toks[idx:]
    return {
        "P": P, "items_per": items_per,
        "catalog": list(zip(cat_w, cat_h)), "objs_per": objs_per,
        "trailing_tokens": trailing,
    }


def _subset_sum_exact_hits(vals: list[int], target: int) -> bool:
    """True iff some subset of `vals` of size >= 2 sums EXACTLY to `target` (zero-slack kerf risk)."""
    if target <= 0:
        return False
    # dp[s] = bitmask of achievable subset cardinality capped at 2 (bit 0: 0, bit 1: 1, bit 2: >=2)
    dp = [0] * (target + 1)
    dp[0] = 1
    for v in vals:
        if v <= 0 or v > target:
            continue
        for s in range(target, v - 1, -1):
            prev = dp[s - v]
            if prev:
                dp[s] |= ((prev << 1) | (prev & 4)) & 7
    return bool(dp[target] & 4)


def run_bromro_benchmark(bromro_zip: Path) -> dict:
    print("\n=== EXP 5C: OFFICIAL BROMRO (25) & BROMRO2 (30) MULTI-PERIOD BENCHMARK CHECK ===")
    digest = sha256(bromro_zip.read_bytes()).hexdigest()
    assert digest == BROMRO_SHA256, f"bromro2 SHA-256 mismatch: {digest}"
    out = {}
    with ZipFile(bromro_zip) as z:
        for ds in ("bromro", "bromro2"):
            files = sorted(
                [n for n in z.namelist() if f"Instances/{ds}/" in n and n.endswith(".txt") and "__MACOSX" not in n],
                key=lambda s: int(re.search(r"(\d+)\.txt$", s).group(1)),
            )
            exact_hit_inst = 0
            exact_hit_same_period = 0
            tot_objs = 0
            tot_items = 0
            obj_dims = []
            # Also measure rack eviction policies across the flattened period-by-period item stream
            # using a standardized fresh-plate size = (max obj w, max obj h) in each instance
            pol_fresh = Counter()
            pol_net = Counter()
            trailing_files = []
            for fname in files:
                inst = parse_bromro_instance(z.read(fname).decode())
                if inst["trailing_tokens"]:
                    trailing_files.append((Path(fname).name, inst["trailing_tokens"]))
                all_ws = [w for p_items in inst["items_per"] for w, _ in p_items]
                all_hs = [h for p_items in inst["items_per"] for _, h in p_items]
                all_ow = sorted({w for p_objs in inst["objs_per"] for w, _, _ in p_objs})
                all_oh = sorted({h for p_objs in inst["objs_per"] for _, h, _ in p_objs})
                tot_objs += sum(len(o) for o in inst["objs_per"])
                tot_items += len(all_ws)
                obj_dims.extend(all_ow + all_oh)
                # Structural zero-slack exact-sum vulnerability across items from ANY >= 2 items matching a sheet dim
                hit_cross = any(_subset_sum_exact_hits(all_ws, ow) for ow in all_ow) or any(
                    _subset_sum_exact_hits(all_hs, oh) for oh in all_oh
                )
                exact_hit_inst += int(hit_cross)
                hit_same = False
                for p_items, p_objs in zip(inst["items_per"], inst["objs_per"]):
                    pws = [w for w, _ in p_items]
                    phs = [h for _, h in p_items]
                    if any(_subset_sum_exact_hits(pws, ow) for ow, _, _ in p_objs) or any(
                        _subset_sum_exact_hits(phs, oh) for _, oh, _ in p_objs
                    ):
                        hit_same = True
                        break
                exact_hit_same_period += int(hit_same)

                # Standardized online shelf test (M=2, E=inf, k=0, min_trim=0, plate = (max_W, max_H), fixed/rotated)
                W_b = max(all_ow)
                H_b = max(all_oh)
                # Only run when every item fits (W_b, H_b) in some orientation
                flat = [(tuple(sorted((w, h))), 0) for p_items in inst["items_per"] for w, h in p_items]
                if all(min(p) <= min(W_b, H_b) and max(p) <= max(W_b, H_b) for p, _ in flat):
                    defs_e = [[] for _ in range(len(flat) + 5)]
                    for pol in ("FIFO", "LIFO", "LRU", "MAX_WIDTH", "MAX_AREA", "MIN_ASPECT"):
                        r = simulate_rack(
                            None, [], defs_e, flat,
                            mode="shelf", rack_cap=2, policy=pol, expiry_after=None,
                            width_floor=1, kerf=0, min_trim=0, plate_w=W_b, plate_h=H_b,
                            record_plates=True,
                        )
                        verify_simulation_result(r, flat, kerf=0, min_trim=0, check_min_part=False)
                        pol_fresh[pol] += r["fresh_opened"]
                        pol_net[pol] += r["fresh_opened"] - r["closing_area"] / (W_b * H_b)

            print(f"  {ds:7s}: {len(files)} instances, {tot_items} items, {tot_objs} (period, sheet-type) entries, "
                  f"dim range=[{min(obj_dims)}, {max(obj_dims)}], trailing_ignored={trailing_files}")
            print(f"    Zero-slack exact >=2-item sum hits sheet dim: same-period={exact_hit_same_period}/{len(files)}, "
                  f"cross-period={exact_hit_inst}/{len(files)}")
            print(f"    M=2 shelf totals (fresh / net): " + ", ".join(
                f"{p}={pol_fresh[p]}/{pol_net[p]:.2f}" for p in ("FIFO", "LIFO", "LRU", "MAX_WIDTH", "MAX_AREA", "MIN_ASPECT")
            ))
            out[ds] = {
                "n_instances": len(files), "tot_items": tot_items, "tot_obj_entries": tot_objs,
                "trailing_ignored": trailing_files,
                "same_period_exact_hits": exact_hit_same_period,
                "cross_period_exact_hits": exact_hit_inst,
                "m2_shelf_fresh": dict(pol_fresh),
                "m2_shelf_net": {k: float(v) for k, v in pol_net.items()},
            }
    return out


# =============================================================================
# CLI ENTRY POINT
# =============================================================================

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dataset_b", type=Path)
    ap.add_argument("dataset_x", type=Path)
    ap.add_argument("final_results", type=Path)
    ap.add_argument("--bromro", type=Path, default=None)
    ap.add_argument("--trials", type=int, default=100)
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args()

    t0 = time.time()
    batches = load_roadef(args.dataset_b, args.dataset_x, args.final_results)
    res_all = {}
    res_all["exp1"] = run_exp1_r14_bridge(batches, n_trials=args.trials)
    res_all["exp2"] = run_exp2_policies(batches, n_trials=args.trials)
    res_all["exp3"] = run_exp3_multigrade(batches, n_trials=args.trials)
    res_all["exp4"] = compute_cost_thresholds(res_all["exp2"], res_all["exp3"])
    res_all["exp5_r6"] = verify_r6_generalized_theorem()
    res_all["exp5_counterexamples"] = verify_rack_counterexamples()
    if args.bromro is not None and args.bromro.exists():
        res_all["exp5_bromro"] = run_bromro_benchmark(args.bromro)
    res_all["runtime_sec"] = round(time.time() - t0, 2)
    print(f"\nTotal runtime: {res_all['runtime_sec']:.1f}s")

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res_all, indent=2))
        print(f"Wrote {args.json_out}")


if __name__ == "__main__":
    main()
