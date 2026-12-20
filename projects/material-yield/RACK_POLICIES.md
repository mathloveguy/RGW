# Finite remnant racks, eviction policies, multi-grade crowding, and kerf bounds

[`rack_policies.py`](rack_policies.py) extends [R14](HORIZON.md) and [`online_horizon.py`](online_horizon.py) across all 30 official ROADEF/EURO 2018 Saint-Gobain glass batches, Birgin, Romão & Ronconi's published [three-period example (R6)](KERF.md), and the official `bromro`/`bromro2` multi-period benchmark archive. These are **AI simulations, exact rational/integer checks, and AI-verified Python code** (not human-reviewed; no shop observations, physical savings, or emissions reductions are inferred). *(Wave 3 update: `verify_plate()` now also enforces intra-shelf consecutive-panel `min_trim`, and [`rack_robustness.py`](rack_robustness.py) / [RACK_ROBUSTNESS.md](RACK_ROBUSTNESS.md) test stochastic expiry, breakage, regime shifts, cross-batch pooling, and short lookahead.)*

## Model rules and verification

- **Geometry & verifier (`verify_plate`, `verify_simulation_result`).** Every placed panel records exact integer coordinates in the plate's original frame and every internal cut records its stage (`1` full-depth lane, `2` lane-width shelf/trim, `3` vertical trim inside a shelf), axis, and kerf band `[pos, pos + k]`. The verifier asserts plate bounds, exact ordered dimensions (with 90° rotation), `100–3,500 mm` panel bounds on ROADEF, grade equality, pairwise non-overlap with explicit kerf `k`, defect non-contact for all panels and internal cuts, non-slicing across all three cut stages, `20 mm` minimum positive trim (flush `0` allowed), ordered part-multiset equality, and exact area conservation: `fresh + init = parts + waste + closing + evicted + expired`.
- **Remnant state & rack rules.** Each stored remnant is a `strip` (full-depth right-hand residual of a plate) or a `shelf` (top residual above a placed panel inside a cut lane, in piece-level `shelf` mode). Oxidation/expiry age is fixed to `step − plate.created_step` (usable while age `≤ E`). Physical remnant dimensions subtract `kerf` on already-cut edges; remnants with `min(phys_w, phys_h) < adm_floor = min(100, width_floor)` pass directly to `waste_area`, while those in `[adm_floor, width_floor)` or rejected at `E = 0` / `M = 0` / capacity overflow enter `evicted_area` (and `rack_evictions`). When a stored remnant is retrieved and cut, any usable leftover returns in place to the same slot (incrementing `rack_retrievals` without incrementing `rack_putaways`).
- **Eviction policies (victim = minimum key).** `FIFO` `(created_step, rem_id)`, `LIFO` `(-created_step, -rem_id)`, `LRU` `(last_used_step, created_step, rem_id)`, `MAX_WIDTH` `(min_dim, area, created_step, rem_id)`, `MAX_AREA` `(area, min_dim, created_step, rem_id)`, and `MIN_ASPECT` `(-aspect, area, created_step, rem_id)`.
- **ROADEF bridge & data hygiene.** All 30 official batches load explicit remaining fresh plates `m..max_pid` with zero wrap-around (`73–95` fresh plates available per batch vs `K ≤ 60`). SHA-256 hashes match [`glass.py`](glass.py); `online_horizon.py` matches bit-for-bit on tested `lanes`/`shelf` traces at `k = 0` and `k = 3 mm` (with `rack_policies.py` dropping slivers in `[100, 100 + k − 1] mm` that shrink below `100 mm` after kerf).

## Key audit fixes applied (20 December 2026)

Six bugs in the initial uncommitted draft of `rack_policies.py` were caught and fixed before generating the tables below:

1. `_can_pack_fixed_orientation` raised `NotImplementedError` on 1-sheet 4-item assignments in Exp 5A; fixed by checking total part area `≤ sw · sh` first.
2. `_check_r6_schedule` omitted the Birgin et al. §§3.3–3.4 requirement that every purchased sheet be used in its purchase period (`avail_p[s] in periods_by_sheet[s]`).
3. `verify_r6_generalized_theorem` conflated inter-part gap with outer trim kerf and missed the 4-sheet `109` solution; corrected to verify both Models A and B below.
4. `simulate_rack` hardcoded `MIN_PART = 100` for remnant retention even when `width_floor < 100`, silently discarding all remnants in `10 × 10` Belady tests and `bromro`/`bromro2` (`290/290` and `1,641/1,641` fresh plates); replaced with `adm_floor = min(MIN_PART, width_floor)`.
5. `verify_rack_counterexamples` used `lanes` strips `{1600, 2200, 1900}` where `{2200, 1900}` dominates both alternatives; replaced with verified `min_trim = 20 mm` witnesses (`k = 0` and `k = 3 mm`).
6. `parse_bromro_instance` crashed on official `bromro/2.txt` (3 unused trailing tokens `[4, 6, 1]` ignored by the authors' own `Sources/MIP/main.cpp` `leEntrada()`); updated to `idx <= len(toks)` and logged ignored tokens. Also added `stage-3` cut recording/checks and explicit `min_trim` checks in `verify_plate`, removed a dead `rack_evictions += 0` line, labeled `policy=LRU` in Exp 1 finite-`M`, added the `X2` phase-beat diagnostic, and added `c_h*(net, ret)` in Exp 4.

## 1. Finite rack `M × E` bridge to R14 (27 improved batches, `2.400` plate-eq)

Paired CRN (`100` trials, seed `2026`, `K = 50`, `placement_rule = fifo_fit`, `policy = LRU` when `M < ∞`; `M = ∞` is policy-independent). Net glass = `fresh − closing_usable / (W·H)`, expressed as a share of `14,401 / 6,000 = 2.400` plate-equivalents.

| Mode & kerf | Expiry scope | `M` | `E = 2` net (%) | `E = 5` net (%) | `E = 10` net (%) | `E = ∞` net (%) |
|---|---|---:|---:|---:|---:|---:|
| `lanes`, `0 mm` | `init_only` | `1` | `+0.410 ± 0.034` (17.1%) | `+0.845 ± 0.058` (35.2%) | `+2.001 ± 0.069` (83.4%) | `+2.016 ± 0.068` (84.0%) |
| `lanes`, `0 mm` | `init_only` | `2` | `+0.358 ± 0.021` (14.9%) | `+0.830 ± 0.043` (34.6%) | `+1.929 ± 0.051` (80.4%) | `+2.037 ± 0.048` (84.9%) |
| `lanes`, `0 mm` | `init_only` | `5` | `+0.328 ± 0.018` (13.7%) | `+0.796 ± 0.033` (33.2%) | `+1.884 ± 0.038` (78.5%) | `+1.902 ± 0.039` (79.2%) |
| `lanes`, `0 mm` | `init_only` | `∞` | `+0.332 ± 0.016` (13.8%) | `+0.793 ± 0.030` (33.0%) | `+1.880 ± 0.037` (78.3%) | `+1.833 ± 0.036` (76.4%) |
| `lanes`, `0 mm` | `all` | `∞` | `+1.176 ± 0.073` (49.0%) | `+1.131 ± 0.056` (47.1%) | `+1.904 ± 0.052` (79.3%) | `+1.833 ± 0.036` (76.4%) |
| `shelf`, `0 mm` | `init_only` | `1` | `+2.354 ± 0.267` (98.1%) | `+2.465 ± 0.289` (102.7%) | `+2.465 ± 0.289` (102.7%) | `+2.465 ± 0.289` (102.7%) |
| `shelf`, `0 mm` | `init_only` | `2` | `+0.346 ± 0.034` (14.4%) | `+0.676 ± 0.051` (28.2%) | `+1.751 ± 0.078` (73.0%) | `+2.319 ± 0.082` (96.6%) |
| `shelf`, `0 mm` | `init_only` | `5` | `+0.328 ± 0.042` (13.7%) | `+0.623 ± 0.059` (25.9%) | `+1.581 ± 0.089` (65.9%) | `+2.592 ± 0.115` (108.0%) |
| `shelf`, `0 mm` | `init_only` | `∞` | `+0.225 ± 0.016` (9.4%) | `+0.459 ± 0.025` (19.1%) | `+1.085 ± 0.036` (45.2%) | `+2.261 ± 0.031` (94.2%) |
| `shelf`, `0 mm` | `all` | `2` | `+1.205 ± 0.077` (50.2%) | `+1.155 ± 0.059` (48.1%) | `+1.986 ± 0.080` (82.7%) | `+2.319 ± 0.082` (96.6%) |
| `shelf`, `0 mm` | `all` | `5` | `+1.221 ± 0.082` (50.9%) | `+1.165 ± 0.064` (48.5%) | `+2.080 ± 0.083` (86.7%) | `+2.592 ± 0.115` (108.0%) |
| `shelf`, `0 mm` | `all` | `∞` | `+1.221 ± 0.082` (50.9%) | `+1.169 ± 0.065` (48.7%) | `+1.954 ± 0.089` (81.4%) | `+2.261 ± 0.031` (94.2%) |
| `shelf`, `3 mm` | `init_only` | `∞` | `+0.226 ± 0.016` (9.4%) | — | — | `+2.292 ± 0.034` (95.5%) |
| `shelf`, `3 mm` | `all` | `∞` | `+1.220 ± 0.082` (50.8%) | — | — | `+2.293 ± 0.034` (95.5%) |

*(All `M = 1, 2, 3, 5, 10, ∞` rows at `lanes, all, E = 2` give identical `plates = +1.260 ± 0.092` and `net = +1.176 ± 0.073`. Full grid in `rack_results.json`.)*

Two structural effects stand out:

- **Finite-`M` eviction cascades break the `≤ 100%` conservation bound.** At `M = ∞, E = ∞`, zero glass is evicted or expired, so `net_glass ≤ 2.400` (`76.4%` lanes, `94.2%` shelf, matching [HORIZON.md](HORIZON.md) within Monte Carlo SE). At `M = 1` or `M = 5` in `shelf` mode, avoiding one early fresh plate alters downstream evictions over the next 50 orders, inflating SE `3.7–9.3×` (`0.031 → 0.115–0.289`) and letting sample mean `net_glass` reach `102.7–108.0%`.
- **All-plate expiry (`expiry_scope = all`) creates a `K mod (E + 1)` renewal-clock phase beat.** Under `E = 2` on all plates (lifetime `E + 1 = 3` orders), absorbing even one small initial panel shifts every subsequent plate's expiry cycle by one order. On `X2` (`187 mm = 0.031` plate-eq, `200` trials, `lanes, k = 0`), `plates_saved` oscillates deterministically with `K mod 3`: **`+0.000 ± 0.000`** at `K = 48, 51`, **`+0.345 ± 0.034`** at `K = 49, 52`, and **`+0.155 ± 0.026`** at `K = 50` (`net`: `+0.041, +0.300, +0.160, +0.043, +0.300`). Averaged over one full cycle `K ∈ {48, 49, 50}` across all 27 improved batches (`M = ∞, E = 2, all`), savings are `+0.970 ± 0.045` (`40.4%`) plates and `+0.979 ± 0.045` (`40.8%`) net glass — smaller than the single-horizon `K = 50` snapshot (`52.5%` / `49.0%`), and still dominated by renewal-clock shifting rather than direct conversion of the `2.400` plate-eq strip width.

## 2. Eviction policies, width floor, and clustered orders (all 30 batches, `K = 50`)

Fresh start (`init_width = None`), paired CRN (`100` trials, seed `2027`, `best_fit`), baseline `M = 0` (discard all remnants) = **`1,500.00` fresh plates** (`30 × 50`) across `k = 0`, `k = 3 mm`, and stack-clustered orders.

| Mode (`k = 0 mm`) | `E` | `M` | `FIFO` | `LIFO` | `LRU` | `MAX_WIDTH` | `MAX_AREA` | `MIN_ASPECT` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `lanes` (fresh saved) | `∞` | `1` | `+1,314.53` | `+447.26` | `+1,314.53` | `+1,314.53` | `+1,314.53` | `+1,314.53` |
| `lanes` (fresh saved) | `∞` | `2` | `+1,319.78` | `+816.94` | `+1,319.73` | `+1,320.04` | `+1,320.04` | `+1,320.04` |
| `lanes` (fresh saved) | `∞` | `3` | `+1,320.28` | `+1,077.83` | `+1,320.27` | `+1,320.43` | `+1,320.43` | `+1,320.43` |
| `lanes` (fresh saved) | `∞` | `5` | `+1,320.47` | `+1,279.82` | `+1,320.46` | `+1,320.47` | `+1,320.47` | `+1,320.47` |
| `lanes` (fresh saved) | `5` | `1` | `+1,227.69` | `+1,214.34` | `+1,227.69` | `+1,227.69` | `+1,227.69` | `+1,227.69` |
| `shelf` (fresh saved) | `∞` | `1` | `+438.20` | `+303.23` | `+438.20` | `+1,318.50` | `+1,318.23` | `+836.77` |
| `shelf` (fresh saved) | `∞` | `2` | `+1,002.79` | `+380.87` | `+1,353.85` | `+1,354.29` | `+1,358.13` | `+1,054.47` |
| `shelf` (fresh saved) | `∞` | `3` | `+1,192.38` | `+455.27` | `+1,364.07` | `+1,366.34` | `+1,369.24` | `+1,156.43` |
| `shelf` (fresh saved) | `∞` | `5` | `+1,323.30` | `+590.56` | `+1,371.82` | `+1,374.22` | `+1,377.02` | `+1,253.59` |
| `shelf` (fresh saved) | `∞` | `10` | `+1,378.30` | `+907.64` | `+1,379.05` | `+1,379.96` | `+1,381.36` | `+1,338.44` |
| `shelf` (fresh saved) | `5` | `1` | `+438.20` | `+1,213.82` | `+438.20` | `+1,228.02` | `+1,227.88` | `+1,004.38` |
| `shelf` (fresh saved) | `5` | `2` | `+1,001.06` | `+1,220.75` | `+1,229.50` | `+1,229.62` | `+1,229.64` | `+1,184.08` |
| `shelf` (fresh saved) | `5` | `3` | `+1,169.13` | `+1,223.72` | `+1,229.74` | `+1,229.79` | `+1,229.74` | `+1,214.12` |

`M = ∞` upper bounds: `lanes` `+1,320.47` (`E = ∞`, net `+1,339.05`) / `+1,227.80` (`E = 5`, `M ≥ 2`); `shelf` `+1,381.70` (`E = ∞`, net `+1,418.33`) / `+1,229.83` (`E = 5`, `M ≥ 10`). At `k = 3 mm`, `shelf` savings drop by only `0.03–1.15` plates at `M = ∞` (`+1,380.55` at `E = ∞`, `+1,229.80` at `E = 5`) and preserve the exact policy ranking.

- **Piece-level `shelf` racks punish age-based eviction severely at `M = 1`.** Under `shelf, M = 1`, `FIFO` and `LRU` let a small newly created shelf offcut evict the wide main strip, losing **`880` plates** vs `MAX_WIDTH` (`+438.20` vs `+1,318.50`); `LIFO` loses **`1,015` plates** (`+303.23`) because it keeps the newest sliver. Geometry-based eviction (`MAX_AREA`, `MAX_WIDTH`) dominates across `M = 1..10`.
- **Empirical Belady inversions on ROADEF (`k = 0, E = ∞`, summed over 30 batches).** Only `shelf LIFO` inverted (`1 → 2`: 1/100 trials worse, max `+5` plates, mean `−77.64`; `2 → 3`: 1/100 trials worse, max `+10` plates, mean `−74.40`). The other 11 mode × policy combinations showed `0/100` aggregate inversions.
- **Minimum-dimension floor `W_min` (`shelf, k = 0, E = ∞, M = ∞, MAX_WIDTH`).** Raising `W_min` from `100 mm` to `500 mm` sacrifices only `5.45` fresh plates (`0.4%`: `+1,381.70 → +1,376.25`, `net +1,418.33 → +1,402.40`) while cutting occupied `slot_orders` by **`54.9%`** (`21,362 → 9,638`) and put-aways by `17.6%` (`916 → 754`). At `800 mm`, fresh savings drop `2.9%` (`+1,341.11`) and `slot_orders` drop `82.4%` (`3,758`). At `1,000 / 1,200 / 1,500 mm`, fresh savings are `+1,320.02 / +1,305.52 / +1,289.51` (`slot_orders 1,996 / 1,448 / 1,293`). At `M = 5`, `W_min = 500 mm` loses `2.94` fresh plates (`+1,371.28`) for `22.6%` fewer `slot_orders` (`5,378` vs `6,947`).
- **Clustered ROADEF `STACK`-order arrivals (`shelf, k = 0, E = 5, K = 50`).** Preserves the policy ranking within `~1` plate of i.i.d. (`M = 3`: `MAX_AREA +1,228.74`, `MAX_WIDTH +1,228.68`, `LRU +1,228.66`, `LIFO +1,216.08`, `MIN_ASPECT +1,193.94`, `FIFO +1,159.02`; `M = ∞`: `+1,228.78`).

## 3. Multi-grade shared rack crowding (all 30 batches, `shelf, k = 0, K = 60`)

Paired CRN (`100` trials, seed `2028`), `M = 0` baseline = **`1,800.00` fresh plates** (`30 × 60`). Orders carry incompatible grades with run length `b` consecutive same-grade orders.

| Scenario | `M = 4, E = 10` `FIFO` | `LRU` | `MAX_WIDTH` | `M = ∞, E = 10` | `M = 4, E = ∞` `FIFO` / `LRU` / `MAX_WIDTH` |
|---|---:|---:|---:|---:|---:|
| `G = 1` unif `b = 1` | `+1,531.88` | `+1,604.82` | `+1,605.97` | `+1,607.24` | `+1,537.15` / `+1,645.37` / `+1,648.67` |
| `G = 2` 50/50 `b = 1` | `+1,226.15` | `+1,326.09` | `+1,472.54` | `+1,473.58` | `+1,228.16` / `+1,353.11` / `+1,615.05` |
| `G = 2` 70/30 `b = 5` | `+1,471.82` | `+1,545.98` | `+1,549.85` | `+1,551.63` | `+1,473.75` / `+1,569.43` / `+1,620.88` |
| `G = 4` unif `b = 1` | `+745.25` | `+791.21` | `+1,249.54` | `+1,250.20` | `+745.25` / `+792.23` / `+1,543.57` |
| `G = 4` unif `b = 5` | `+1,429.97` | `+1,495.12` | `+1,495.81` | `+1,497.42` | `+1,430.29` / `+1,501.84` / `+1,571.16` |
| `G = 4` skew `b = 1` | `+881.80` | `+962.41` | `+1,291.00` | `+1,292.27` | `+881.86` / `+971.98` / `+1,549.66` |

Interleaved incompatible grades (`G = 4, b = 1`) cut `M = 4` savings in half under `FIFO` (`−51.4%`) and `LRU` (`−50.7%`), while `MAX_WIDTH` retains **`99.95%`** of `M = ∞, E = 10` (`+1,249.54` vs `+1,250.20`, beating `LRU` by **`+458.33`** plates at `E = 10` and **`+751.34`** plates at `E = ∞`). Batching same-grade orders into runs of `b = 5` nearly eliminates the crowding penalty (`+1,495.12` vs `+1,495.81`).

## 4. Break-even handling and holding cost thresholds

Relative to `M = 0` with fresh plate cost normalized to `1` and cullet credit `v_c ∈ [0, 1)`, net steady-state savings break even at round-trip handling cost `c_h* = (1 − v_c) · saved_net / moves` and holding cost `c_hold* = (1 − v_c) · saved_net / slot_orders` (per occupied slot-order). Because in-place strip reuse increments `rack_retrievals` without incrementing `rack_putaways`, the table reports **both** `(put + ret) / 2` (`c_h*(net)`, the original formula) and `ret` (`c_h*(net, ret)`, assuming one retrieve + one re-rack per cut on a stored remnant).

| Setting (`k = 0, E = ∞`) | `c_h*(raw)` | `c_h*(net)` | `c_h*(net, ret)` | `c_h*(net, v_c = 20%)` | `c_hold*(net)` |
|---|---:|---:|---:|---:|---:|
| `lanes`, `M = 1`, `MAX_WIDTH` | 175.27% | 177.22% | 101.11% | 141.78% | 91.627%/ord |
| `lanes`, `M = 5`, `MAX_WIDTH` | 176.06% | 178.49% | 101.38% | 142.80% | 37.545%/ord |
| `lanes`, `M = ∞`, `FIFO` | 176.06% | 178.54% | 101.41% | 142.83% | 36.590%/ord |
| `shelf`, `M = 1`, `MAX_WIDTH` | 162.08% | 163.82% | 101.07% | 131.06% | 90.896%/ord |
| `shelf`, `M = 3`, `FIFO` | 98.67% | 100.27% | 101.61% | 80.21% | 28.184%/ord |
| `shelf`, `M = 3`, `LRU` | 111.59% | 112.92% | 101.19% | 90.34% | 32.047%/ord |
| `shelf`, `M = 3`, `MAX_WIDTH` | 125.71% | 127.20% | 101.18% | 101.76% | 32.190%/ord |
| `shelf`, `M = 5`, `MAX_WIDTH` | 123.33% | 125.08% | 101.42% | 100.06% | 20.062%/ord |
| `shelf`, `M = ∞`, `FIFO` | 120.27% | 123.46% | 102.65% | 98.77% | 6.639%/ord |
| `shelf`, `M = ∞`, `W_min = 500 mm` | 129.19% | 131.64% | 101.90% | 105.31% | 14.551%/ord |
| `shelf`, `M = ∞`, `W_min = 1,000 mm` | 164.14% | 166.17% | 101.23% | 132.94% | 66.935%/ord |
| `shelf`, `M = ∞`, `W_min = 1,500 mm` | 171.75% | 173.84% | 101.22% | 139.07% | 100.973%/ord |

Multi-grade (`shelf, k = 0, E = 10, M = 4, MAX_WIDTH`): `c_h*(net)` spans `107.53–115.16%`, `c_h*(net, ret)` spans `101.34–105.99%`, and `c_hold*(net)` spans `20.830–28.438%/ord`. Note that `c_h*(net, ret)` slightly exceeds `100%` solely because closing usable stock is credited; with `v_c = 20%` cullet credit, the per-retrieval break-even is `81–85%` of plate cost (`80.9–82.1%` in Table 4, up to `84.8%` in multi-grade `G = 4, b = 1`; no CAPEX, rack footprint, breakage, or defect-inspection labor included).

## 5. Exact theorems, counterexamples, and `bromro`/`bromro2` check

- **Generalized R6 exact `C*(k)` for all kerfs `k ≥ 0` (Birgin, Romão & Ronconi Fig. 2, `Fraction` enumeration with §§3.3–3.4 purchase-period use rule).**
  - **Model A (inter-part gap `≥ k`, no outer edge trim, matching [KERF.md](KERF.md) line 11):** `k = 0 → 53` (`(5,5) + (4,7)`), `0 < k ≤ 1 → 77` (`(6,4) + (4,7) + (5,5)`, with `(3,1)` flush to the top edge of `(4,7)` and right cut `x ∈ [3, 3 + k] ≤ 4`), `1 < k ≤ 2 → 81` (`(6,4) + (4,8) + (5,5)`), `k > 2 → 109` (`(6,4) + (4,7) + (4,8) + (5,5)`, one sheet per item, zero inter-part cuts).
  - **Model B (extra outer trim kerf `h₁ + 2k + h₂ ≤ H`, matching [KERF.md](KERF.md) line 18's conservative bound):** `k = 0 → 53`, `0 < k ≤ 1/2 → 77`, `1/2 < k ≤ 1 → 81`, `k > 1 → 109`.
  - Checked at exact rational boundaries `0, 1/1000, 1/4, 1/2, 501/1000, 3/4, 999/1000, 1, 1001/1000, 3/2, 2, 2001/1000, 5` (Model A) and `0, 1/1000, 1/2, 501/1000, 1, 1001/1000` (Model B). Every cheaper subset fails the relaxed non-overlap necessary condition; explicit guillotine witnesses attain every regime.
- **Pairwise policy incomparability (`6,000 × 3,210` mm, `M = 2`, `min_trim = 20 mm`, all verified by `verify_simulation_result`).**
  - `shelf, k = 3 mm`: `MAX_WIDTH` beats `MAX_AREA` (`2` vs `3` plates) and `MAX_AREA` beats `MAX_WIDTH` (`2` vs `3` plates).
  - `lanes, k = 0 & k = 3 mm`: `LRU` uniquely wins (`3` vs `4` for `FIFO/LIFO/MAX_WIDTH`), `LIFO` uniquely wins (`3` vs `4`), and `FIFO/MAX_WIDTH` beat `LRU/LIFO` (`3` vs `4`). At `k = 0`, `FIFO/LRU` beat `LIFO/MAX_WIDTH` (`3` vs `4`) and `MAX_WIDTH` uniquely wins (`3` vs `4`).
- **Exact 2D cutting-stock Belady anomalies (`10 × 10` defect-free sheets, `k = 0, min_trim = 0`, `fresh(M + 1) > fresh(M)`).** Inside `rack_policies.py` (`m_lo ∈ {1, 2}`, 5k trials/cfg), 5 of 6 policies invert: `LIFO` (`lanes 1 → 2: 6 → 7`), `LRU` (`lanes 2 → 3: 5 → 6`), `MAX_WIDTH` (`shelf 1 → 2: 1 → 2` on `[(2,7),(4,6),(4,4),(2,4),(3,4)]`), `MAX_AREA` (`shelf 1 → 2: 3 → 4`), and `MIN_ASPECT` (`shelf 1 → 2: 3 → 4`). A separate standalone check with `verify_simulation_result` also found a `FIFO` inversion (`shelf 3 → 4: 3 → 4` on `[(2,8),(5,6),(3,7),(5,8),(3,5),(6,8),(3,5),(4,5)]`).
- **Official `bromro` (25) & `bromro2` (30) benchmark archive (`bromro2-main.zip`, SHA-256 `b1f82016…44b7`).**
  - Zero-slack exact `≥ 2`-item subset-sum hits matching a sheet dimension exist in `19/25` same-period / `25/25` cross-period (`bromro`, 290 items, dims `[4, 40]`, `bromro/2.txt` trailing `[4, 6, 1]` ignored) and `30/30` same-period / `30/30` cross-period (`bromro2`, 1,641 items, dims `[30, 100]`). This diagnoses *existence* of zero-slack sums, not whether published optima use them.
  - Standardized `M = 2, E = ∞, k = 0, min_trim = 0` shelf stream on each instance's largest sheet `(max_W, max_H)` (`fresh / net`): `bromro` `FIFO 56/43.43`, `LIFO 57/49.82`, `LRU 29/16.10`, `MAX_WIDTH 29/15.98`, `MAX_AREA 29/15.54`, `MIN_ASPECT 35/23.74`; `bromro2` `FIFO 186/171.53`, **`LIFO 1,157/1,155.75`**, `LRU 63/48.93`, `MAX_WIDTH 66/50.38`, `MAX_AREA 63/48.93`, `MIN_ASPECT 119/107.83`. This tests online eviction on benchmark item distributions, not the benchmark's multi-period purchase cost.

## Limits

Synthetic i.i.d., stack-clustered, and fixed-run-length multi-grade streams drawn from ROADEF batch item sizes substitute for real shop demand; `rack_policies.py` uses greedy online placement (not optimal offline re-nesting), excludes breakage/CAPEX/floor-space constraints/labor learning, and models expiry as discrete order count rather than calendar days. `bromro`/`bromro2` `M = 2` tests omit multi-period sheet availability and varying sheet costs.

## Reproduce

```sh
python3 projects/material-yield/rack_policies.py \
  workspace/codex/20261213-afternoon/glass/dataset_B.zip \
  workspace/codex/20261213-afternoon/glass/dataset_X.zip \
  workspace/codex/20261213-afternoon/glass/finalResults.php \
  --bromro workspace/agy/material-yield/bromro2-main.zip \
  --trials 100 --json-out workspace/agy/swarm_material_yield/rack_results.json
```

Runtime: `860.0 s` (`14 m 20 s`) on Python `3.14.3` / NumPy `2.4.4`.
