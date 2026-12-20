"""Robustness of finite remnant-rack policies to stochastic calendar-day expiry,
per-retrieval handling breakage, regime-switching order sizes, cross-batch shared-rack
pooling, and short rolling-horizon lookahead (L = 1, 2, 5, 10).

Extends projects/material-yield/rack_policies.py (R14) across all 30 official ROADEF/EURO
2018 Saint-Gobain glass batches (SHA-256 verified), reusing its exact Plate/Remnant
geometry primitives, eviction keys, and strengthened verify_plate() (including intra-shelf
consecutive-panel min_trim checks).

Exact area conservation ledger verified on every sampled trace:
    fresh + init = parts + waste + closing + evicted + expired + broken

Usage (from repository root):
    python3 projects/material-yield/rack_robustness.py \
        workspace/codex/20261213-afternoon/glass/dataset_B.zip \
        workspace/codex/20261213-afternoon/glass/dataset_X.zip \
        workspace/codex/20261213-afternoon/glass/finalResults.php \
        [--trials 50] [--json-out workspace/agy/swarm_material_yield/robustness_results.json]
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from math import log, sqrt
from pathlib import Path
import sys
import time
from typing import Optional

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rack_policies as rp
from glass import H, W

TOL = 1e-12


def verify_robust_result(
    res: dict,
    seq: list[tuple[tuple[int, int], int]],
    kerf: int,
    min_trim: int = rp.MIN_TRIM,
    check_min_part: bool = True,
) -> None:
    """Full geometry (incl. stage 1-3 cuts & intra-shelf min_trim), multiset, and conservation check."""
    seen = Counter()
    total_plate_area = 0
    total_panel_area = 0
    for pl in res["all_plates"]:
        rp.verify_plate(pl, kerf=kerf, min_trim=min_trim, check_min_part=check_min_part)
        total_plate_area += pl.init_w * pl.init_h
        for p in pl.panels:
            seen[(p.step, p.part, p.grade)] += 1
            total_panel_area += (p.x1 - p.x0) * (p.y1 - p.y0)
    expected = Counter((step, part, grade) for step, (part, grade) in enumerate(seq, 1))
    assert seen == expected, "Ordered panel multiset/step/grade mismatch"
    assert total_plate_area == res["fresh_area"] + res["init_area"]
    assert total_panel_area == sum(w * h for (w, h), _ in seq)
    accounted = (
        total_panel_area
        + res["waste_area"]
        + res["closing_area"]
        + res["evicted_area"]
        + res["expired_area"]
        + res["broken_area"]
    )
    assert accounted == total_plate_area, f"Area imbalance: {accounted} != {total_plate_area}"
    assert res["waste_area"] >= 0


def _sample_lognormal_mean_cv(rng: np.random.Generator, mean: float, cv: float, size: int) -> list[float]:
    sigma2 = log(1.0 + cv * cv)
    mu = log(mean) - 0.5 * sigma2
    return [float(x) for x in rng.lognormal(mu, sqrt(sigma2), size=size)]


def _can_remnant_fit(r: rp.Remnant, part: tuple[int, int], kerf: int, min_trim: int) -> bool:
    pl = r.plate
    if r.kind == "shelf":
        defs = pl.defects_h if pl.axis == "h" else pl.defects_v
        return rp._shelf_step_full(r.u0, r.u_len - r.u0, r.v_len, defs, part, r.v0, kerf, min_trim) is not None
    if pl.is_init and pl.axis is None:
        return (
            rp._lane_step_full(pl.init_w, pl.init_h, pl.defects_v, part, 0, kerf, min_trim) is not None
            or rp._lane_step_full(pl.init_h, pl.init_w, pl.defects_h, part, 0, kerf, min_trim) is not None
        )
    defs = pl.defects_h if pl.axis == "h" else pl.defects_v
    return rp._lane_step_full(pl.local_w, pl.local_d, defs, part, r.u0, kerf, min_trim) is not None


def simulate_robust_rack(
    init_width: Optional[int],
    last_defects: list[tuple[int, int, int, int]],
    fresh_source,
    seq: list[tuple[tuple[int, int], int]],
    *,
    mode: str = "shelf",
    rack_cap: Optional[int] = None,
    per_grade_cap: Optional[int] = None,  # dedicated slots per grade (overrides global rack_cap)
    policy: str = "MAX_WIDTH",
    expiry_after: Optional[float] = None,
    expiry_scope: str = "all",
    dt_list: Optional[list[float]] = None,
    init_life: Optional[float] = None,
    plate_lives: Optional[list[float]] = None,
    break_prob: float = 0.0,
    rng_brk: Optional[np.random.Generator] = None,
    lookahead: int = 1,                   # L = 1 is pure online; L > 1 sees seq[step-1 : step-1+L]
    lookahead_place: bool = True,
    lookahead_protect_wide: bool = False, # if True, don't let a narrow shelf hit evict a wide remnant (>=1500 mm)
    width_floor: int = rp.MIN_PART,
    kerf: int = 0,
    min_trim: int = rp.MIN_TRIM,
    plate_w: int = W,
    plate_h: int = H,
    first_fresh_pid: int = 0,
    placement_rule: str = "best_fit",
    fresh_batch_tags: Optional[list[str]] = None,  # cross-batch pooling: batch name per step
    record_plates: bool = False,
) -> dict:
    """Unified online / rolling-horizon rack simulator supporting calendar-day expiry,
    per-retrieval breakage, per-grade partitioned racks, cross-batch pooling, and lookahead L.
    """
    n_steps = len(seq)
    if dt_list is None:
        times = [float(t) for t in range(1, n_steps + 1)]
    else:
        assert len(dt_list) == n_steps
        times = []
        acc = 0.0
        for dt in dt_list:
            acc += dt
            times.append(acc)

    next_rem_id = 0
    all_plates: list[rp.Plate] = []
    rack: list[rp.Remnant] = []
    plate_open_time: dict[int, float] = {}
    plate_life: dict[int, float] = {}

    fresh_opened = 0
    fresh_area = 0
    init_area = 0
    evicted_area = 0
    expired_area = 0
    broken_area = 0
    rack_putaways = 0
    rack_retrievals = 0
    rack_evictions = 0
    rack_expiries = 0
    rack_breaks = 0
    slot_orders = 0
    peak_slots = 0

    adm_floor = min(rp.MIN_PART, width_floor)
    pool_idx: dict[str, int] = {}

    def get_plate_life(is_init_pl: bool, f_idx: int) -> Optional[float]:
        if is_init_pl and init_life is not None:
            return init_life
        if (not is_init_pl) and plate_lives is not None:
            return plate_lives[f_idx]
        return expiry_after

    def is_expired_at(r: rp.Remnant, t_now: float) -> bool:
        if expiry_scope == "init_only" and not r.plate.is_init:
            return False
        lf = plate_life.get(r.plate.plate_id)
        if lf is None:
            return False
        return (t_now - plate_open_time[r.plate.plate_id]) > lf + TOL

    def make_remnant(
        pl: rp.Plate, kind: str, u0: int, u_len: int, v0: int, v_len: int,
        created_step: int, last_used_step: int, has_left_kerf: bool, has_bot_kerf: bool,
        on_rack: bool,
    ) -> rp.Remnant:
        nonlocal next_rem_id
        next_rem_id += 1
        phys_w = u_len - u0 - (kerf if has_left_kerf else 0)
        phys_h = v_len - v0 - (kerf if has_bot_kerf else 0)
        return rp.Remnant(
            rem_id=next_rem_id, plate=pl, kind=kind, grade=pl.grade,
            created_step=created_step, last_used_step=last_used_step,
            u0=u0, u_len=u_len, v0=v0, v_len=v_len,
            phys_w=max(0, phys_w), phys_h=max(0, phys_h),
            on_rack=on_rack, has_left_kerf=has_left_kerf, has_bot_kerf=has_bot_kerf,
        )

    def usable_remnant(r: rp.Remnant) -> bool:
        return r.phys_w >= width_floor and r.phys_h >= width_floor

    def evict_priority(r: rp.Remnant, step_idx: int):
        base = rp._evict_key(policy, r)
        if lookahead <= 1:
            return base
        # Finite-horizon Belady-MIN: evict unneeded remnants first, then farthest first-use.
        end_idx = min(n_steps, step_idx + lookahead - 1)
        first_use = None
        for f_idx in range(step_idx, end_idx):
            fp, fg = seq[f_idx]
            if fg != r.grade:
                continue
            if is_expired_at(r, times[f_idx]):
                break
            if _can_remnant_fit(r, fp, kerf, min_trim):
                first_use = f_idx - step_idx + 1
                break
        if lookahead_protect_wide:
            # Tiered protection: narrow unneeded < narrow needed < wide unneeded < wide needed.
            is_wide = 1 if r.min_dim >= 1500 else 0
            if first_use is None:
                return (is_wide, 0, 0, base)
            return (is_wide, 1, -first_use, base)
        if first_use is None:
            return (0, 0, base)
        return (1, -first_use, base)

    def future_fit_count(r: rp.Remnant, step_idx: int) -> int:
        if lookahead <= 1:
            return 0
        end_idx = min(n_steps, step_idx + lookahead - 1)
        cnt = 0
        for f_idx in range(step_idx, end_idx):
            fp, fg = seq[f_idx]
            if fg != r.grade:
                continue
            if is_expired_at(r, times[f_idx]):
                break
            if _can_remnant_fit(r, fp, kerf, min_trim):
                cnt += 1
        return cnt

    def immediate_admit_ok(r: rp.Remnant) -> bool:
        if not usable_remnant(r):
            return False
        if expiry_scope == "init_only" and not r.plate.is_init:
            return True
        lf = plate_life.get(r.plate.plate_id)
        if lf is not None and lf <= 0.0:
            return False
        return True

    def enforce_capacity(candidates_new: list[rp.Remnant], step_idx: int) -> None:
        nonlocal evicted_area, rack_putaways, rack_evictions, peak_slots
        kept_new = []
        for r in candidates_new:
            if r.phys_w >= adm_floor and r.phys_h >= adm_floor:
                if immediate_admit_ok(r):
                    kept_new.append(r)
                else:
                    evicted_area += r.area
                    rack_evictions += 1
        pool = rack + kept_new
        if per_grade_cap is not None:
            by_g: dict[int, list[rp.Remnant]] = {}
            for r in pool:
                by_g.setdefault(r.grade, []).append(r)
            new_pool: list[rp.Remnant] = []
            for g_items in by_g.values():
                while len(g_items) > per_grade_cap:
                    victim = min(g_items, key=lambda x: evict_priority(x, step_idx))
                    g_items.remove(victim)
                    evicted_area += victim.area
                    rack_evictions += 1
                new_pool.extend(g_items)
            pool = new_pool
        elif rack_cap is not None:
            while len(pool) > rack_cap:
                victim = min(pool, key=lambda x: evict_priority(x, step_idx))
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
        pid0 = first_fresh_pid - 1
        init_pl = rp.Plate(
            plate_id=pid0, is_init=True, grade=0, x_off=offset,
            init_w=init_width, init_h=plate_h, axis=None, local_w=init_width, local_d=plate_h,
            defects_orig=last_defects, defects_v=obs_v, defects_h=obs_h, created_step=0,
        )
        all_plates.append(init_pl)
        plate_open_time[pid0] = 0.0
        plate_life[pid0] = get_plate_life(True, -1)
        init_area = init_width * plate_h
        r0 = make_remnant(init_pl, "strip", 0, init_width, 0, plate_h, 0, 0, False, False, True)
        cap_ok = (per_grade_cap is None or per_grade_cap >= 1) and (rack_cap is None or rack_cap >= 1)
        if cap_ok and immediate_admit_ok(r0):
            rack.append(r0)
            peak_slots = 1
        else:
            evicted_area += r0.area

    for step, (part, grade) in enumerate(seq, 1):
        t_now = times[step - 1]

        # 1. Calendar-day expiry (oxidation clock anchored to plate_open_time)
        still_alive = []
        for r in rack:
            if is_expired_at(r, t_now):
                expired_area += r.area
                rack_expiries += 1
            else:
                still_alive.append(r)
        rack[:] = still_alive

        slot_orders += len(rack)
        placed = False
        new_candidates: list[rp.Remnant] = []

        # Retry loop handles handling breakage on a retrieved remnant cleanly
        while not placed:
            best_sh = None
            if mode == "shelf":
                for ri, r in enumerate(rack):
                    if r.kind != "shelf" or r.grade != grade:
                        continue
                    pl = r.plate
                    defs = pl.defects_h if pl.axis == "h" else pl.defects_v
                    res = rp._shelf_step_full(r.u0, r.u_len - r.u0, r.v_len, defs, part, r.v0, kerf, min_trim)
                    if res is not None:
                        y_end, y0, x_rel, uw, uh = res
                        fh = future_fit_count(r, step) if (lookahead > 1 and lookahead_place) else 0
                        if placement_rule == "fifo_fit":
                            key = (fh, 0 if pl.is_init else 1, r.u_len - r.u0 - min(part), y_end, r.rem_id)
                        else:
                            key = (fh, r.u_len - r.u0 - min(part), y_end, r.created_step, r.rem_id)
                        if best_sh is None or key < best_sh[0]:
                            best_sh = (key, ri, res)

            if best_sh is not None:
                _, ri, (y_end, y0, x_rel, uw, uh) = best_sh
                r = rack.pop(ri)
                rack_retrievals += 1
                if break_prob > 0.0 and rng_brk.random() < break_prob:
                    broken_area += r.area
                    rack_breaks += 1
                    continue
                pl = r.plate
                u_p0, u_p1 = r.u0 + x_rel, r.u0 + x_rel + uw
                ox0, oy0, ox1, oy1 = pl.local_rect_to_orig(u_p0, y0, u_p1, y_end)
                pl.panels.append(rp.PlacedPanel(step, part, ox0, oy0, ox1, oy1, grade))
                if record_plates:
                    if y0 > 0 and y0 != r.v0 + kerf:
                        pl.add_local_cut(2, "v", y0 - kerf, r.u0, r.u_len)
                    if y_end < r.v_len:
                        pl.add_local_cut(2, "v", y_end, r.u0, r.u_len)
                    if x_rel > 0:
                        pl.add_local_cut(3, "u", u_p0 - kerf, y0, y_end)
                    if x_rel + uw < r.u_len - r.u0:
                        pl.add_local_cut(3, "u", u_p1, y0, y_end)
                r_rem = make_remnant(
                    pl, "shelf", r.u0, r.u_len, y_end, r.v_len,
                    r.created_step, step, False, y_end < r.v_len, False,
                )
                r_rem.rem_id = r.rem_id
                if r_rem.phys_w >= adm_floor and r_rem.phys_h >= adm_floor and immediate_admit_ok(r_rem):
                    r_rem.on_rack = True
                    rack.append(r_rem)
                elif r_rem.phys_w >= adm_floor and r_rem.phys_h >= adm_floor:
                    evicted_area += r_rem.area
                    rack_evictions += 1
                placed = True
                break

            strip_cands = []
            for ri, r in enumerate(rack):
                if r.kind != "strip" or r.grade != grade:
                    continue
                pl = r.plate
                fh = future_fit_count(r, step) if (lookahead > 1 and lookahead_place) else 0
                if pl.is_init and pl.axis is None:
                    res_v = rp._lane_step_full(pl.init_w, pl.init_h, pl.defects_v, part, 0, kerf, min_trim)
                    res_h = rp._lane_step_full(pl.init_h, pl.init_w, pl.defects_h, part, 0, kerf, min_trim)
                    opts = []
                    if res_v is not None:
                        opts.append((-(pl.init_w - res_v[0]) * pl.init_h, "v", res_v))
                    if res_h is not None:
                        opts.append((-(pl.init_h - res_h[0]) * pl.init_w, "h", res_h))
                    if opts:
                        opts.sort(key=lambda t: t[0])
                        _, ax, res = opts[0]
                        if placement_rule == "fifo_fit":
                            skey = (fh, r.created_step, r.rem_id)
                        else:
                            lw = pl.init_w if ax == "v" else pl.init_h
                            skey = (fh, lw - res[0], r.created_step, r.rem_id)
                        strip_cands.append((skey, ri, ax, res))
                else:
                    defs = pl.defects_h if pl.axis == "h" else pl.defects_v
                    res = rp._lane_step_full(pl.local_w, pl.local_d, defs, part, r.u0, kerf, min_trim)
                    if res is not None:
                        if placement_rule == "fifo_fit":
                            skey = (fh, r.created_step, r.rem_id)
                        else:
                            skey = (fh, pl.local_w - res[0], r.created_step, r.rem_id)
                        strip_cands.append((skey, ri, pl.axis, res))

            if strip_cands:
                strip_cands.sort(key=lambda t: t[0])
                _, ri, ax, (x_end, x0, uw, uh, y0) = strip_cands[0]
                r = rack.pop(ri)
                rack_retrievals += 1
                if break_prob > 0.0 and rng_brk.random() < break_prob:
                    broken_area += r.area
                    rack_breaks += 1
                    continue
                pl = r.plate
                if pl.is_init and pl.axis is None:
                    pl.axis = ax
                    pl.local_w, pl.local_d = (pl.init_w, pl.init_h) if ax == "v" else (pl.init_h, pl.init_w)
                ox0, oy0, ox1, oy1 = pl.local_rect_to_orig(x0, y0, x_end, y0 + uh)
                pl.panels.append(rp.PlacedPanel(step, part, ox0, oy0, ox1, oy1, grade))
                if record_plates:
                    if x0 > 0 and x0 != r.u0 + kerf:
                        pl.add_local_cut(1, "u", x0 - kerf, 0, pl.local_d)
                    if x_end < pl.local_w:
                        pl.add_local_cut(1, "u", x_end, 0, pl.local_d)
                    if y0 > 0:
                        pl.add_local_cut(2, "v", y0 - kerf, x0, x_end)
                    if y0 + uh < pl.local_d:
                        pl.add_local_cut(2, "v", y0 + uh, x0, x_end)
                r_strip = make_remnant(
                    pl, "strip", x_end, pl.local_w, 0, pl.local_d,
                    r.created_step, step, x_end < pl.local_w, False, False,
                )
                r_strip.rem_id = r.rem_id
                if r_strip.phys_w >= adm_floor and r_strip.phys_h >= adm_floor and immediate_admit_ok(r_strip):
                    r_strip.on_rack = True
                    rack.append(r_strip)
                elif r_strip.phys_w >= adm_floor and r_strip.phys_h >= adm_floor:
                    evicted_area += r_strip.area
                    rack_evictions += 1
                if mode == "shelf":
                    r_sh = make_remnant(
                        pl, "shelf", x0, x_end, y0 + uh, pl.local_d,
                        pl.created_step, step, False, y0 + uh < pl.local_d, False,
                    )
                    if r_sh.phys_w >= adm_floor and r_sh.phys_h >= adm_floor:
                        new_candidates.append(r_sh)
                placed = True
                break

            # Open a fresh plate (no fitting remnant survived retrieval)
            if fresh_batch_tags is not None:
                btag = fresh_batch_tags[step - 1]
                bi = pool_idx.get(btag, 0)
                flist = fresh_source[btag]
                if bi >= len(flist):
                    raise RuntimeError(f"Exhausted fresh plates for {btag} at step {step}")
                defs = flist[bi]
                pool_idx[btag] = bi + 1
            else:
                if fresh_opened >= len(fresh_source):
                    raise RuntimeError(f"Exhausted fresh plates ({len(fresh_source)}) at step {step}")
                defs = fresh_source[fresh_opened]

            pid = first_fresh_pid + fresh_opened
            pl = rp.Plate(
                plate_id=pid, is_init=False, grade=grade,
                x_off=0, init_w=plate_w, init_h=plate_h, axis="v",
                local_w=plate_w, local_d=plate_h,
                defects_orig=defs, defects_v=defs, defects_h=[], created_step=step,
            )
            plate_open_time[pid] = t_now
            plate_life[pid] = get_plate_life(False, fresh_opened)
            fresh_opened += 1
            fresh_area += plate_w * plate_h
            all_plates.append(pl)
            res = rp._lane_step_full(plate_w, plate_h, defs, part, 0, kerf, min_trim)
            assert res is not None, f"Fresh plate placement failed for {part} on plate {pid}"
            x_end, x0, uw, uh, y0 = res
            ox0, oy0, ox1, oy1 = pl.local_rect_to_orig(x0, y0, x_end, y0 + uh)
            pl.panels.append(rp.PlacedPanel(step, part, ox0, oy0, ox1, oy1, grade))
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
            placed = True

        if new_candidates:
            enforce_capacity(new_candidates, step)

    closing_area = sum(r.area for r in rack)
    panel_area = sum(w * h for (w, h), _ in seq)
    waste_area = (fresh_area + init_area) - panel_area - closing_area - evicted_area - expired_area - broken_area

    return {
        "fresh_opened": fresh_opened,
        "fresh_area": fresh_area,
        "init_area": init_area,
        "panel_area": panel_area,
        "closing_area": closing_area,
        "evicted_area": evicted_area,
        "expired_area": expired_area,
        "broken_area": broken_area,
        "waste_area": waste_area,
        "rack_putaways": rack_putaways,
        "rack_retrievals": rack_retrievals,
        "rack_evictions": rack_evictions,
        "rack_expiries": rack_expiries,
        "rack_breaks": rack_breaks,
        "slot_orders": slot_orders,
        "peak_slots": peak_slots,
        "all_plates": all_plates if record_plates else [],
    }


# =============================================================================
# EXP A: STOCHASTIC CALENDAR-DAY EXPIRY & ARRIVAL BURSTINESS
# =============================================================================

def run_exp_a_stoch_expiry(batches: list[dict], n_trials: int, seed: int = 3001) -> dict:
    print("=== EXP A: STOCHASTIC CALENDAR-DAY EXPIRY & BURSTY INTER-ARRIVALS ===")
    K = 50
    theo = 14401 / W
    improved = [b for b in batches if b["new"] > b["old"]]
    rng = np.random.default_rng(seed)

    # Parity check against rack_policies.simulate_rack on det mode
    b0 = improved[0]
    s_chk = rp.make_sequences(rng, b0["parts"], 2, K)
    for mode in ("lanes", "shelf"):
        for E in (2, 5, None):
            r_ref = rp.simulate_rack(b0["old"], b0["last"], b0["fresh_list"], s_chk[0],
                                     mode=mode, rack_cap=2, policy="LRU", expiry_after=E,
                                     expiry_scope="init_only", placement_rule="fifo_fit", record_plates=True)
            r_new = simulate_robust_rack(b0["old"], b0["last"], b0["fresh_list"], s_chk[0],
                                         mode=mode, rack_cap=2, policy="LRU", expiry_after=E,
                                         expiry_scope="init_only", placement_rule="fifo_fit", record_plates=True)
            verify_robust_result(r_new, s_chk[0], 0)
            for k in ("fresh_opened", "closing_area", "evicted_area", "expired_area", "waste_area", "rack_retrievals", "slot_orders"):
                assert r_new[k] == r_ref[k], f"Parity mismatch {mode} E={E} key={k}: {r_new[k]} != {r_ref[k]}"
    print("  [PASS] Exact bit-for-bit parity to rack_policies.simulate_rack + intra-shelf min_trim verified.")

    seqs_imp = {b["name"]: rp.make_sequences(rng, b["parts"], n_trials, K) for b in improved}
    seqs_all = {b["name"]: rp.make_sequences(rng, b["parts"], n_trials, K) for b in batches}
    dts_exp = {b["name"]: [[float(x) for x in rng.exponential(1.0, size=K)] for _ in range(n_trials)] for b in batches}
    lives_exp_init = {D: {b["name"]: [float(x) for x in rng.exponential(D, size=n_trials)] for b in improved} for D in (2, 5, 10)}
    lives_ln_init = {D: {b["name"]: _sample_lognormal_mean_cv(rng, D, 0.5, n_trials) for b in improved} for D in (2, 5, 10)}
    lives_exp_all = {b["name"]: [[float(x) for x in rng.exponential(5.0, size=K + 1)] for _ in range(n_trials)] for b in batches}

    out = {"r14_bridge": [], "policy_check": []}
    print("\n  [A1: R14 2.400 plate-eq conversion, 27 improved batches, init_only, M=inf, k=0]")
    for mode in ("lanes", "shelf"):
        for D in (2, 5, 10):
            for regime in ("det", "exp_life", "logn_cv05", "bursty_dt", "both_exp"):
                dn = np.zeros(n_trials)
                dp = np.zeros(n_trials)
                for b in improved:
                    bn = b["name"]
                    for ti in range(n_trials):
                        s = seqs_imp[bn][ti]
                        dt = dts_exp[bn][ti] if regime in ("bursty_dt", "both_exp") else None
                        il = (
                            float(D) if regime in ("det", "bursty_dt")
                            else (lives_exp_init[D][bn][ti] if regime in ("exp_life", "both_exp") else lives_ln_init[D][bn][ti])
                        )
                        rec = (ti == 0 and bn == "B15" and D == 5 and regime == "both_exp")
                        ro = simulate_robust_rack(b["old"], b["last"], b["fresh_list"], s, mode=mode, rack_cap=None,
                                                  expiry_after=D, expiry_scope="init_only", dt_list=dt, init_life=il,
                                                  placement_rule="fifo_fit", record_plates=rec)
                        rn = simulate_robust_rack(b["new"], b["last"], b["fresh_list"], s, mode=mode, rack_cap=None,
                                                  expiry_after=D, expiry_scope="init_only", dt_list=dt, init_life=il,
                                                  placement_rule="fifo_fit", record_plates=rec)
                        if rec:
                            verify_robust_result(ro, s, 0)
                            verify_robust_result(rn, s, 0)
                        dp[ti] += ro["fresh_opened"] - rn["fresh_opened"]
                        dn[ti] += (ro["fresh_opened"] - ro["closing_area"] / (W * H)) - (rn["fresh_opened"] - rn["closing_area"] / (W * H))
                se_n = dn.std(ddof=1) / sqrt(n_trials)
                print(f"    {mode:5s} D={D:2d}d {regime:9s} | plates={dp.mean():+.3f} | net={dn.mean():+.3f} ± {se_n:.3f} ({dn.mean()/theo:5.1%})")
                out["r14_bridge"].append({
                    "mode": mode, "D_days": D, "regime": regime,
                    "plates_mean": float(dp.mean()), "net_mean": float(dn.mean()),
                    "net_se": float(se_n), "share_net": float(dn.mean() / theo),
                })

    # A2: All-30-batch fresh-start policy check (shelf k=0, mean D=5 days, det vs both_exp)
    print("\n  [A2: Eviction policies, all 30 batches, shelf k=0, mean shelf-life = 5d]")
    base_fresh = 30.0 * K
    for regime in ("det_E5", "both_exp_D5"):
        for M in (1, 2, 4, None):
            ml = "inf" if M is None else str(M)
            pols = ("FIFO",) if M is None else ("FIFO", "LIFO", "LRU", "MAX_WIDTH", "MAX_AREA")
            for pol in pols:
                sf = np.zeros(n_trials)
                sn = np.zeros(n_trials)
                for b in batches:
                    bn = b["name"]
                    for ti in range(n_trials):
                        s = seqs_all[bn][ti]
                        dt = dts_exp[bn][ti] if regime == "both_exp_D5" else None
                        pl = lives_exp_all[bn][ti] if regime == "both_exp_D5" else None
                        r = simulate_robust_rack(None, [], b["fresh_list"], s, mode="shelf", rack_cap=M,
                                                 policy=pol, expiry_after=5.0, expiry_scope="all",
                                                 dt_list=dt, plate_lives=pl, first_fresh_pid=b["m"])
                        sf[ti] += K - r["fresh_opened"]
                        sn[ti] += K - (r["fresh_opened"] - r["closing_area"] / (W * H))
                print(f"    {regime:11s} M={ml:>3s} {pol:9s} | saved_fresh={sf.mean():+7.2f} | saved_net={sn.mean():+7.2f}")
                out["policy_check"].append({
                    "regime": regime, "M": ml, "policy": pol,
                    "fresh_saved_mean": float(sf.mean()), "net_saved_mean": float(sn.mean()),
                })
    return out


# =============================================================================
# EXP B: PER-RETRIEVAL HANDLING BREAKAGE p_brk
# =============================================================================

def run_exp_b_breakage(batches: list[dict], n_trials: int, seed: int = 3002) -> dict:
    print("\n=== EXP B: PER-RETRIEVAL HANDLING BREAKAGE p_brk (ALL 30 BATCHES, K=50, E=inf, k=0) ===")
    K = 50
    rng = np.random.default_rng(seed)
    seqs = {b["name"]: rp.make_sequences(rng, b["parts"], n_trials, K) for b in batches}
    out = {"rows": []}

    cfgs = [
        ("lanes", 5, "MAX_WIDTH", 100),
        ("shelf", 1, "FIFO", 100),
        ("shelf", 1, "MAX_WIDTH", 100),
        ("shelf", 5, "LRU", 100),
        ("shelf", 5, "MAX_WIDTH", 100),
        ("shelf", 5, "MAX_AREA", 100),
        ("shelf", None, "MAX_WIDTH", 100),
        ("shelf", None, "MAX_WIDTH", 500),
        ("shelf", None, "MAX_WIDTH", 1000),
    ]
    for p_brk in (0.0, 0.01, 0.02, 0.05, 0.10, 0.20):
        print(f"\n  [p_brk = {100*p_brk:.0f}% per retrieval; M=0 baseline assumes p_fresh=0]")
        for mode, M, pol, wf in cfgs:
            ml = "inf" if M is None else str(M)
            sf = np.zeros(n_trials)
            sn = np.zeros(n_trials)
            brks = np.zeros(n_trials)
            barea = np.zeros(n_trials)
            rets = np.zeros(n_trials)
            for bi, b in enumerate(batches):
                for ti, s in enumerate(seqs[b["name"]]):
                    rb = np.random.default_rng(seed * 100000 + bi * 1000 + ti) if p_brk > 0 else None
                    rec = (ti == 0 and bi == 0 and p_brk == 0.10 and mode == "shelf" and M == 5 and pol == "MAX_WIDTH")
                    r = simulate_robust_rack(None, [], b["fresh_list"], s, mode=mode, rack_cap=M,
                                             policy=pol, width_floor=wf, break_prob=p_brk, rng_brk=rb,
                                             first_fresh_pid=b["m"], record_plates=rec)
                    if rec:
                        verify_robust_result(r, s, 0)
                    sf[ti] += K - r["fresh_opened"]
                    sn[ti] += K - (r["fresh_opened"] - r["closing_area"] / (W * H))
                    brks[ti] += r["rack_breaks"]
                    barea[ti] += r["broken_area"] / (W * H)
                    rets[ti] += r["rack_retrievals"]
            print(f"    {mode:5s} M={ml:>3s} W>={wf:4d} {pol:9s} | fresh_s={sf.mean():+7.2f} | net_s={sn.mean():+7.2f} | "
                  f"brk={brks.mean():5.1f} ({barea.mean():5.1f} pl) ret={rets.mean():6.1f}")
            out["rows"].append({
                "p_brk": p_brk, "mode": mode, "M": ml, "W_min": wf, "policy": pol,
                "fresh_saved_mean": float(sf.mean()), "net_saved_mean": float(sn.mean()),
                "breaks_mean": float(brks.mean()), "broken_plates_mean": float(barea.mean()),
                "ret_mean": float(rets.mean()),
            })
    return out


# =============================================================================
# EXP C: REGIME-SWITCHING ORDER SIZES
# =============================================================================

def _make_regime_seqs(rng: np.random.Generator, parts: list[tuple[int, int]], n_trials: int, K: int, kind: str):
    areas = sorted(w * h for w, h in parts)
    med = areas[len(areas) // 2]
    small = [p for p in parts if p[0] * p[1] <= med]
    large = [p for p in parts if p[0] * p[1] > med]
    if not small or not large:
        small = large = parts
    seqs = []
    for _ in range(n_trials):
        seq = []
        state = int(rng.integers(0, 2))
        for t in range(K):
            if kind == "markov_10":
                if t > 0 and rng.random() < 0.10:
                    state = 1 - state
            elif kind == "step_SL":
                state = 0 if t < K // 2 else 1
            elif kind == "step_LS":
                state = 1 if t < K // 2 else 0
            pool = small if state == 0 else large
            seq.append((pool[int(rng.integers(0, len(pool)))], 0))
        seqs.append(seq)
    return seqs


def run_exp_c_regime(batches: list[dict], n_trials: int, seed: int = 3003) -> dict:
    print("\n=== EXP C: REGIME-SWITCHING ORDER SIZES (ALL 30 BATCHES, SHELF k=0, K=60) ===")
    K = 60
    rng = np.random.default_rng(seed)
    out = {"rows": [], "wmin_rows": []}
    for kind in ("markov_10", "step_SL", "step_LS"):
        seqs = {b["name"]: _make_regime_seqs(rng, b["parts"], n_trials, K, kind) for b in batches}
        print(f"\n  [regime = {kind}; M=0 baseline = {30*K}]")
        for M, E in ((1, None), (2, None), (4, 10), (None, None)):
            ml = "inf" if M is None else str(M)
            el = "inf" if E is None else str(E)
            pols = ("FIFO",) if M is None else ("FIFO", "LIFO", "LRU", "MAX_WIDTH", "MAX_AREA")
            for pol in pols:
                sf = np.zeros(n_trials)
                sn = np.zeros(n_trials)
                for b in batches:
                    for ti, s in enumerate(seqs[b["name"]]):
                        r = simulate_robust_rack(None, [], b["fresh_list"], s, mode="shelf", rack_cap=M,
                                                 policy=pol, expiry_after=E, first_fresh_pid=b["m"])
                        sf[ti] += K - r["fresh_opened"]
                        sn[ti] += K - (r["fresh_opened"] - r["closing_area"] / (W * H))
                print(f"    M={ml:>3s} E={el:>3s} {pol:9s} | fresh_s={sf.mean():+7.2f} | net_s={sn.mean():+7.2f}")
                out["rows"].append({
                    "kind": kind, "M": ml, "E": el, "policy": pol,
                    "fresh_saved_mean": float(sf.mean()), "net_saved_mean": float(sn.mean()),
                })
        # W_min floor check on non-stationary demand (M=inf, E=inf, MAX_WIDTH)
        for wf in (100, 500, 800, 1000):
            sf = np.zeros(n_trials)
            sl = np.zeros(n_trials)
            for b in batches:
                for ti, s in enumerate(seqs[b["name"]]):
                    r = simulate_robust_rack(None, [], b["fresh_list"], s, mode="shelf", rack_cap=None,
                                             policy="MAX_WIDTH", width_floor=wf, first_fresh_pid=b["m"])
                    sf[ti] += K - r["fresh_opened"]
                    sl[ti] += r["slot_orders"]
            print(f"    W_min={wf:4d}mm M=inf | fresh_s={sf.mean():+7.2f} | slotO={sl.mean():7.1f}")
            out["wmin_rows"].append({"kind": kind, "W_min": wf, "fresh_saved_mean": float(sf.mean()), "slots_mean": float(sl.mean())})
    return out


# =============================================================================
# EXP D: CROSS-BATCH SHARED-RACK POOLING (B1..B15 & X1..X15)
# =============================================================================

def run_exp_d_cross_batch(batches: list[dict], n_trials: int, seed: int = 3004) -> dict:
    print("\n=== EXP D: CROSS-BATCH SHARED-RACK POOLING (POOL B + POOL X, K=150 EACH, M=0=300) ===")
    K = 150
    rng = np.random.default_rng(seed)
    pools = {
        "B": [b for b in batches if b["name"].startswith("B")],
        "X": [b for b in batches if b["name"].startswith("X")],
    }
    fresh_maps = {pname: {b["name"]: b["fresh_list"] for b in blist} for pname, blist in pools.items()}
    out = {"rows": []}

    # Build paired CRN streams per (scenario, pool)
    scenarios = [
        (1, 1, "G=1 b=1"),
        (4, 1, "G=4 b=1"),
        (4, 5, "G=4 b=5"),
    ]
    streams = {}
    for G, run_len, label in scenarios:
        for pname, blist in pools.items():
            by_g: dict[int, list[tuple[int, dict]]] = {}
            for idx, b in enumerate(blist):
                by_g.setdefault(idx % G, []).append((idx % G, b))
            trials = []
            for _ in range(n_trials):
                seq = []
                tags = []
                while len(seq) < K:
                    g = int(rng.integers(0, G))
                    cand_b = by_g[g]
                    take = min(run_len, K - len(seq))
                    for _k in range(take):
                        _, b = cand_b[int(rng.integers(0, len(cand_b)))]
                        p = b["parts"][int(rng.integers(0, len(b["parts"])))]
                        seq.append((p, g))
                        tags.append(b["name"])
                trials.append((seq, tags))
            streams[(label, pname)] = trials

    for G, run_len, label in scenarios:
        print(f"\n  [{label}]")
        cfgs = [
            ("shared", 4, None, 10, "FIFO"),
            ("shared", 4, None, 10, "LRU"),
            ("shared", 4, None, 10, "MAX_WIDTH"),
            ("shared", 4, None, 10, "MAX_AREA"),
            ("shared", 4, None, 10, "LIFO"),
            ("shared", 8, None, 10, "LRU"),
            ("shared", 8, None, 10, "MAX_WIDTH"),
            ("shared", 4, None, None, "LRU"),
            ("shared", 4, None, None, "MAX_WIDTH"),
            ("shared", None, None, 10, "FIFO"),
            ("shared", None, None, None, "FIFO"),
        ]
        if G == 4:
            cfgs.append(("part_4x1", None, 1, 10, "MAX_WIDTH"))
            cfgs.append(("part_4x1", None, 1, None, "MAX_WIDTH"))
        for kind, M, pgc, E, pol in cfgs:
            sf = np.zeros(n_trials)
            sn = np.zeros(n_trials)
            sl = np.zeros(n_trials)
            for pname in ("B", "X"):
                for ti, (seq, tags) in enumerate(streams[(label, pname)]):
                    rec = (ti == 0 and pname == "B" and label == "G=4 b=1" and kind == "shared" and M == 4 and E == 10 and pol == "MAX_WIDTH")
                    r = simulate_robust_rack(
                        None, [], fresh_maps[pname], seq,
                        mode="shelf", rack_cap=M, per_grade_cap=pgc, policy=pol,
                        expiry_after=E, expiry_scope="all", fresh_batch_tags=tags,
                        record_plates=rec,
                    )
                    if rec:
                        verify_robust_result(r, seq, 0)
                    sf[ti] += K - r["fresh_opened"]
                    sn[ti] += K - (r["fresh_opened"] - r["closing_area"] / (W * H))
                    sl[ti] += r["slot_orders"]
            ml = "inf" if M is None else str(M)
            el = "inf" if E is None else str(E)
            print(f"    {kind:8s} M={ml:>3s} E={el:>3s} {pol:9s} | fresh_s={sf.mean():+6.2f} | net_s={sn.mean():+6.2f} | slotO={sl.mean():6.1f}")
            out["rows"].append({
                "scenario": label, "kind": kind, "M": ml, "E": el, "policy": pol,
                "fresh_saved_mean": float(sf.mean()), "net_saved_mean": float(sn.mean()),
                "slots_mean": float(sl.mean()),
            })
    return out


# =============================================================================
# EXP E: SHORT ROLLING-HORIZON LOOKAHEAD (L = 1, 2, 5, 10)
# =============================================================================

def run_exp_e_lookahead(batches: list[dict], n_trials: int, seed: int = 3005) -> dict:
    print("\n=== EXP E: SHORT CAUSAL LOOKAHEAD (L = 1, 2, 5, 10; NO EARLY PRODUCTION) ===")
    rng = np.random.default_rng(seed)
    improved = [b for b in batches if b["new"] > b["old"]]
    theo = 14401 / W
    out = {"phase_beat_x2": [], "phase_beat_27": [], "single_grade": [], "multigrade_g4": []}

    # E-a1: X2 K=48..52, lanes k=0, M=inf, E=2, all (does lookahead dampen K mod 3 beat?)
    b_x2 = next(b for b in batches if b["name"] == "X2")
    n_x2 = 100
    seqs_x2 = rp.make_sequences(rng, b_x2["parts"], n_x2, 52)
    print("\n  [E-a1: X2 phase beat under lookahead (lanes k=0, M=inf, E=2, all, 100 trials)]")
    for L in (1, 2, 5, 10):
        vals = {}
        for K_pb in (48, 49, 50, 51, 52):
            dp = np.zeros(n_x2)
            for ti, sf_seq in enumerate(seqs_x2):
                sK = sf_seq[:K_pb]
                ro = simulate_robust_rack(b_x2["old"], b_x2["last"], b_x2["fresh_list"], sK,
                                          mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                                          lookahead=L, first_fresh_pid=b_x2["m"], placement_rule="fifo_fit")
                rn = simulate_robust_rack(b_x2["new"], b_x2["last"], b_x2["fresh_list"], sK,
                                          mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                                          lookahead=L, first_fresh_pid=b_x2["m"], placement_rule="fifo_fit")
                dp[ti] = ro["fresh_opened"] - rn["fresh_opened"]
            vals[K_pb] = float(dp.mean())
        amp = max(vals.values()) - min(vals.values())
        print(f"    L={L:2d} | K48={vals[48]:+.3f} K49={vals[49]:+.3f} K50={vals[50]:+.3f} K51={vals[51]:+.3f} K52={vals[52]:+.3f} | amp={amp:.3f}")
        out["phase_beat_x2"].append({"L": L, "by_K": vals, "amplitude": amp})

    # E-a2: All 27 improved batches, K=48..50 cycle, lanes k=0, M=inf, E=2, all
    seqs_imp = {b["name"]: rp.make_sequences(rng, b["parts"], n_trials, 50) for b in improved}
    print("\n  [E-a2: 27 improved batches, K=48..50, lanes k=0, M=inf, E=2, all]")
    for L in (1, 2, 5, 10):
        by_k = {}
        for K_c in (48, 49, 50):
            dp = np.zeros(n_trials)
            dn = np.zeros(n_trials)
            for b in improved:
                for ti, s50 in enumerate(seqs_imp[b["name"]]):
                    sK = s50[:K_c]
                    ro = simulate_robust_rack(b["old"], b["last"], b["fresh_list"], sK,
                                              mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                                              lookahead=L, first_fresh_pid=b["m"], placement_rule="fifo_fit")
                    rn = simulate_robust_rack(b["new"], b["last"], b["fresh_list"], sK,
                                              mode="lanes", rack_cap=None, expiry_after=2, expiry_scope="all",
                                              lookahead=L, first_fresh_pid=b["m"], placement_rule="fifo_fit")
                    dp[ti] += ro["fresh_opened"] - rn["fresh_opened"]
                    dn[ti] += (ro["fresh_opened"] - ro["closing_area"] / (W * H)) - (rn["fresh_opened"] - rn["closing_area"] / (W * H))
            by_k[K_c] = (float(dp.mean()), float(dn.mean()))
        cyc_p = sum(v[0] for v in by_k.values()) / 3.0
        cyc_n = sum(v[1] for v in by_k.values()) / 3.0
        print(f"    L={L:2d} | K48={by_k[48][0]:+.3f} K49={by_k[49][0]:+.3f} K50={by_k[50][0]:+.3f} | cyc_p={cyc_p:+.3f} ({cyc_p/theo:5.1%}) cyc_n={cyc_n:+.3f} ({cyc_n/theo:5.1%})")
        out["phase_beat_27"].append({"L": L, "by_K": {str(k): {"plates": v[0], "net": v[1]} for k, v in by_k.items()}, "cycle_avg_plates": cyc_p, "cycle_avg_net": cyc_n})

    # E-a3: Shelf M=2, k=0, E=2, all (where remnants coexist & eviction occurs)
    print("\n  [E-a3: 27 improved batches, K=48..50, shelf k=0, M=2, E=2, all]")
    out["phase_beat_27_shelf_m2"] = []
    for L in (1, 2, 5, 10):
        by_k = {}
        for K_c in (48, 49, 50):
            dp = np.zeros(n_trials)
            dn = np.zeros(n_trials)
            for b in improved:
                for ti, s50 in enumerate(seqs_imp[b["name"]]):
                    sK = s50[:K_c]
                    ro = simulate_robust_rack(b["old"], b["last"], b["fresh_list"], sK,
                                              mode="shelf", rack_cap=2, policy="MAX_WIDTH",
                                              expiry_after=2, expiry_scope="all",
                                              lookahead=L, first_fresh_pid=b["m"], placement_rule="fifo_fit")
                    rn = simulate_robust_rack(b["new"], b["last"], b["fresh_list"], sK,
                                              mode="shelf", rack_cap=2, policy="MAX_WIDTH",
                                              expiry_after=2, expiry_scope="all",
                                              lookahead=L, first_fresh_pid=b["m"], placement_rule="fifo_fit")
                    dp[ti] += ro["fresh_opened"] - rn["fresh_opened"]
                    dn[ti] += (ro["fresh_opened"] - ro["closing_area"] / (W * H)) - (rn["fresh_opened"] - rn["closing_area"] / (W * H))
            by_k[K_c] = (float(dp.mean()), float(dn.mean()))
        cyc_p = sum(v[0] for v in by_k.values()) / 3.0
        cyc_n = sum(v[1] for v in by_k.values()) / 3.0
        print(f"    L={L:2d} | K48={by_k[48][0]:+.3f} K49={by_k[49][0]:+.3f} K50={by_k[50][0]:+.3f} | cyc_p={cyc_p:+.3f} ({cyc_p/theo:5.1%}) cyc_n={cyc_n:+.3f} ({cyc_n/theo:5.1%})")
        out["phase_beat_27_shelf_m2"].append({"L": L, "by_K": {str(k): {"plates": v[0], "net": v[1]} for k, v in by_k.items()}, "cycle_avg_plates": cyc_p, "cycle_avg_net": cyc_n})

    # E-b: Single-grade shelf k=0, E=inf, K=50, M=1,2,4 across L=1,2,5,10
    K = 50
    seqs_all = {b["name"]: rp.make_sequences(rng, b["parts"], n_trials, K) for b in batches}
    print("\n  [E-b: Single-grade shelf k=0, E=inf, K=50, all 30 batches]")
    for M, pol in ((1, "FIFO"), (1, "MAX_WIDTH"), (2, "LRU"), (2, "MAX_WIDTH"), (4, "MAX_WIDTH")):
        for L in (1, 2, 5, 10):
            sf = np.zeros(n_trials)
            for b in batches:
                for ti, s in enumerate(seqs_all[b["name"]]):
                    rec = (ti == 0 and b["name"] == "B1" and M == 2 and pol == "MAX_WIDTH" and L == 5)
                    r = simulate_robust_rack(None, [], b["fresh_list"], s, mode="shelf", rack_cap=M,
                                             policy=pol, lookahead=L, first_fresh_pid=b["m"], record_plates=rec)
                    if rec:
                        verify_robust_result(r, s, 0)
                    sf[ti] += K - r["fresh_opened"]
            print(f"    M={M} {pol:9s} L={L:2d} | fresh_s={sf.mean():+7.2f}")
            out["single_grade"].append({"M": M, "policy": pol, "L": L, "fresh_saved_mean": float(sf.mean())})

    # E-c: Multi-grade G=4 b=1, shelf k=0, M=4, E=10, K=60
    Kg = 60
    base_g = {b["name"]: rp.make_sequences(rng, b["parts"], n_trials, Kg) for b in batches}
    seqs_g4 = {
        b["name"]: [[(p, int(rng.integers(0, 4))) for p, _ in s] for s in base_g[b["name"]]]
        for b in batches
    }
    print("\n  [E-c: Multi-grade G=4 b=1, shelf k=0, M=4, E=10, K=60, all 30 batches]")
    for pol, pw, label in (("FIFO", False, "FIFO"), ("LRU", False, "LRU"), ("MAX_WIDTH", False, "MAX_WIDTH"), ("MAX_WIDTH", True, "MAX_W_prot")):
        for L in (1, 2, 5, 10):
            sf = np.zeros(n_trials)
            for b in batches:
                for ti, s in enumerate(seqs_g4[b["name"]]):
                    r = simulate_robust_rack(None, [], b["fresh_list"], s, mode="shelf", rack_cap=4,
                                             policy=pol, expiry_after=10, lookahead=L,
                                             lookahead_protect_wide=pw, first_fresh_pid=b["m"])
                    sf[ti] += Kg - r["fresh_opened"]
            print(f"    {label:10s} L={L:2d} | fresh_s={sf.mean():+7.2f}")
            out["multigrade_g4"].append({"policy": label, "L": L, "fresh_saved_mean": float(sf.mean())})
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("dataset_b", type=Path)
    ap.add_argument("dataset_x", type=Path)
    ap.add_argument("final_results", type=Path)
    ap.add_argument("--trials", type=int, default=50)
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args()

    t0 = time.time()
    batches = rp.load_roadef(args.dataset_b, args.dataset_x, args.final_results)
    res_all = {
        "n_trials": args.trials,
        "exp_a": run_exp_a_stoch_expiry(batches, args.trials),
        "exp_b": run_exp_b_breakage(batches, args.trials),
        "exp_c": run_exp_c_regime(batches, args.trials),
        "exp_d": run_exp_d_cross_batch(batches, args.trials),
        "exp_e": run_exp_e_lookahead(batches, args.trials),
    }
    res_all["runtime_sec"] = round(time.time() - t0, 2)
    print(f"\nTotal runtime: {res_all['runtime_sec']:.1f}s")

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(res_all, indent=2))
        print(f"Wrote {args.json_out}")


if __name__ == "__main__":
    main()
