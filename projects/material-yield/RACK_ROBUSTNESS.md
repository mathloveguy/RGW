# Robustness of remnant-rack policies to shop noise, pooling, and lookahead

[`rack_robustness.py`](rack_robustness.py) stress-tests the [finite-rack findings](RACK_POLICIES.md) across all 30 official ROADEF/EURO 2018 Saint-Gobain glass batches under five shop-level perturbations: stochastic calendar-day expiry, per-retrieval handling breakage `p_brk`, regime-switching order sizes, cross-batch shared-rack pooling (and shared vs partitioned racks), and short rolling-horizon lookahead (`L = 1, 2, 5, 10`, with no early production). All simulations reuse [`rack_policies.py`](rack_policies.py)'s exact geometry primitives and strengthened `verify_plate()`, which now also enforces intra-shelf consecutive-panel `min_trim` (`gap == k` or `gap ≥ 20 + 2k`) alongside stage 1–3 cut/defect checks and exact area conservation including broken glass: `fresh + init = parts + waste + closing + evicted + expired + broken`.

These are **AI Monte Carlo simulations** (`50` paired CRN trials per cell, seeds `3001–3005`, `100` trials for `X2` phase beat; AI-verified, not human-reviewed). Synthetic order streams, breakage draws, and expiry hazards substitute for measured shop records; no adoption, physical glass savings, or avoided emissions are inferred.

## 1. Stochastic calendar-day expiry & bursty arrivals (`Exp A`)

Exact bit-for-bit parity with `rack_policies.simulate_rack` (plus intra-shelf `min_trim`) passes in deterministic mode (`dt = 1`, `shelf_life = E`). Replacing fixed order-count shelf life with random calendar-day oxidation (`exp_life`: `S ~ Exp(D)`, `logn_cv05`: `LogNormal(mean = D, CV = 0.5)`) and/or bursty arrivals (`bursty_dt`: `dt ~ Exp(1)`, `both_exp`: both exponential) leaves `init_only` conversion of ROADEF's `2.400` plate-eq 1-hour gain strongly sensitive to variance at `D = 10 d`:

| Mode | Mean `D` | `det` net (%) | `bursty_dt` net (%) | `logn_cv05` net (%) | `exp_life` net (%) | `both_exp` net (%) |
|---|---:|---:|---:|---:|---:|---:|
| `lanes` | `2 d` | `+0.383` (15.9%) | `+0.372` (15.5%) | `+0.292` (12.2%) | `+0.225` (9.4%) | `+0.373` (15.5%) |
| `lanes` | `5 d` | `+0.858` (35.7%) | `+0.913` (38.1%) | `+0.846` (35.3%) | `+0.745` (31.0%) | `+0.793` (33.0%) |
| `lanes` | `10 d` | `+1.909` (79.5%) | `+1.718` (71.6%) | `+1.520` (63.3%) | `+1.105` (46.1%) | `+1.140` (47.5%) |
| `shelf` | `2 d` | `+0.232` (9.7%) | `+0.207` (8.6%) | `+0.203` (8.4%) | `+0.171` (7.1%) | `+0.221` (9.2%) |
| `shelf` | `5 d` | `+0.473` (19.7%) | `+0.471` (19.6%) | `+0.456` (19.0%) | `+0.466` (19.4%) | `+0.510` (21.2%) |
| `shelf` | `10 d` | `+1.142` (47.6%) | `+1.053` (43.9%) | `+0.998` (41.6%) | `+0.859` (35.8%) | `+0.892` (37.2%) |

*(SE spans `±0.021` to `±0.060` plate-eq; `lanes` retains higher conversion under short/noisy shelf lives, while `exp_life` drops `D = 10 d` conversion by `33.5 pp` on `lanes` and `11.8 pp` on `shelf` due to early-expiry realizations.)*

On fresh-start all-30-batch eviction (`shelf, k = 0, K = 50`, baseline `1,500`, `both_exp_D5` vs `det_E5`), geometry-based eviction stays dominant: at `M = 1`, `MAX_WIDTH` saves **`+1,168.06`** (`MAX_AREA +1,167.80`) vs `LIFO +997.92` and `FIFO/LRU +370.88` (`797` plates worse; vs `+1,227.98 / +1,214.02 / +435.06` under `det_E5`). At `M = 4`, `MAX_AREA` (`+1,198.46`), `MAX_WIDTH` (`+1,197.48`), and `LRU` (`+1,196.48`) nearly match `M = ∞` (`+1,199.60`), ahead of `FIFO` (`+1,128.02`) and `LIFO` (`+1,097.74`).

## 2. Per-retrieval handling breakage (`Exp B`, `p_brk`)

All 30 batches (`K = 50, E = ∞, k = 0`, baseline `M = 0 = 1,500` conservatively assumes zero breakage on auto-fed fresh packs). When a retrieved remnant shatters with probability `p_brk`, its entire remaining area enters `broken_area` and placement retries.

| `p_brk` | `lanes M = 5` `MAX_WIDTH` (broken pl) | `shelf M = 5` `MAX_WIDTH` (broken pl) | `shelf − lanes` | `shelf M = ∞` `W_min = 100` | `W_min = 500` (Δ vs 100) | `W_min = 1,000` |
|---:|---:|---:|---:|---:|---:|---:|
| `0%` | `+1,320.84` (0.0) | `+1,374.24` (0.0) | `+53.40` | `+1,382.24` | `+1,375.72` (−0.47%) | `+1,320.78` |
| `1%` | `+1,313.66` (7.0) | `+1,370.36` (4.5) | `+56.70` | `+1,378.28` | `+1,370.60` (−0.56%) | `+1,313.68` |
| `2%` | `+1,307.32` (13.6) | `+1,366.48` (8.7) | `+59.16` | `+1,374.38` | `+1,366.32` (−0.59%) | `+1,306.90` |
| `5%` | `+1,284.22` (36.9) | `+1,351.54` (23.7) | `+67.32` | `+1,360.84` | `+1,349.88` (−0.81%) | `+1,284.86` |
| `10%` | `+1,240.90` (79.4) | `+1,324.74` (51.1) | `+83.84` | `+1,336.58` | `+1,323.12` (−1.01%) | `+1,244.02` |
| `20%` | `+1,136.58` (182.6) | `+1,255.42` (120.3) | `+118.84` | `+1,272.70` | `+1,250.28` (−1.76%) | `+1,146.96` |

- **Piece-level `shelf` racks lose *less* glass to breakage than `lanes`**, reversing the naive intuition that more retrievals hurt `shelf`: every `lanes` retrieval handles a full-height residual strip (`182.6` broken plate-eq at `p_brk = 20%`), whereas many `shelf` retrievals handle smaller shelf offcuts (`120.3` broken plate-eq, `34%` less). The `shelf − lanes` gap more than doubles from `+53.40` (`0%`) to `+118.84` (`20%`).
- **`W_min = 500 mm` stays within `0.81%` of `100 mm` through `p_brk = 5%`** (`−1.76%` at `20%`, because raising `W_min` forces larger strips to be handled on each retrieval). `shelf M = 5` `MAX_AREA` beats `MAX_WIDTH` and `LRU` at every `p_brk` (`+1,263.36` vs `+1,255.42` / `+1,253.96` at `20%`), and `shelf M = 1 MAX_WIDTH` crushes `FIFO` (`+1,133.10` vs `+360.96` at `20%`).

## 3. Regime-switching order sizes (`Exp C`)

All 30 batches (`shelf, k = 0, K = 60`, baseline `M = 0 = 1,800`), splitting each batch's items at median area into small (`S`) and large (`L`): 2-state Markov switching (`markov_10`, `p_switch = 0.10`, mean run `10`), `step_SL` (`30 S → 30 L`), and `step_LS` (`30 L → 30 S`).

| Regime | `M = 1, E = ∞` `FIFO` / `LIFO` / `MAX_WIDTH` | `M = 2, E = ∞` `FIFO` / `LRU` / `MAX_AREA` | `M = 4, E = 10` `FIFO` / `LRU` / `MAX_AREA` | `W_min = 100 → 500 mm` (`M = ∞`) fresh Δ / `slotO` Δ |
|---|---:|---:|---:|---:|
| `markov_10` | `+505.98` / `+306.80` / `+1,583.90` | `+1,187.28` / `+1,623.20` / `+1,629.00` | `+1,517.48` / `+1,597.60` / `+1,599.66` | `−11.34` (−0.68%) / `−53.9%` |
| `step_SL` | `+502.40` / `+358.56` / `+1,583.64` | `+1,183.80` / `+1,623.96` / `+1,628.70` | `+1,509.98` / `+1,595.10` / `+1,597.10` | `−12.82` (−0.78%) / `−52.8%` |
| `step_LS` | `+514.64` / `+269.98` / `+1,585.18` | `+1,189.68` / `+1,625.46` / `+1,630.06` | `+1,514.82` / `+1,596.60` / `+1,598.30` | `−10.68` (−0.64%) / `−50.4%` |

Both findings from [RACK_POLICIES.md](RACK_POLICIES.md) survive abrupt small↔large demand shifts: `MAX_WIDTH`/`MAX_AREA` dominate age-based eviction across every capacity, and `W_min = 500 mm` cuts `slot_orders` `50.4–53.9%` while sacrificing `< 0.8%` of fresh-plate savings.

## 4. Cross-batch shared-rack pooling & shared vs partitioned slots (`Exp D`)

Two 15-batch pools (**Pool B**: `B1–B15`; **Pool X**: `X1–X15`), `K = 150` pooled orders each (`shelf, k = 0`, baseline `M = 0 = 300`, fresh plates drawn per batch with zero wrap-around). Incompatible grades map batches via `idx % G`.

| Scenario | `shared M = 4, E = 10` `FIFO` / `LRU` / `MAX_WIDTH` / `LIFO` | `shared M = ∞, E = 10` | `part_4x1, E = 10` `MAX_WIDTH` | `slotO`: `shared` vs `part_4x1` |
|---|---:|---:|---:|---:|
| `G = 1, b = 1` | `+258.46` / `+270.96` / `+271.06` / `+260.92` | `+271.12` | — | — |
| `G = 4, b = 1` | `+128.02` / `+135.00` / `+211.78` / `+119.44` | `+211.82` | `+211.72` | `1,067.9` vs `851.6` (−20.3%) |
| `G = 4, b = 5` | `+240.06` / `+250.54` / `+250.58` / `+173.14` | `+250.88` | `+247.60` | `1,030.3` vs `495.9` (−51.9%) |

Heterogeneous batch pooling replicates the isolated-batch results: `G = 4, b = 1` cuts `FIFO` savings by `50.5%` (`+258.46 → +128.02`), `MAX_WIDTH` retains **`99.98%`** of `M = ∞, E = 10` (`+211.78` vs `+211.82`, `MAX_AREA +211.80`), and `b = 5` batching restores `FIFO` to `−7.1%`. Comparing four pooled slots (`shared M = 4, MAX_WIDTH`) against four dedicated 1-slot-per-grade sub-racks (`part_4x1, MAX_WIDTH`): at `b = 1` they tie on plates (`+211.78` vs `+211.72`) while `part_4x1` uses `20.3%` fewer `slot_orders`; at `b = 5`, pooling saves `+2.98` more plates (`+1.2%`) while `part_4x1` cuts `slot_orders` by `51.9%`. (At `E = ∞, G = 4, b = 1`, `part_4x1` saves `+263.42` vs `shared +263.02`, whereas `LRU` collapses to `+135.22`.)

## 5. Short rolling-horizon lookahead (`Exp E`, `L = 1, 2, 5, 10`)

Strictly rolling-horizon causal: at step `t`, the policy sees `seq[t − 1 : t − 1 + L]` with no early production of future orders. `L = 1` matches pure online cutting. Naive lookahead evicts unneeded remnants first and keeps the soonest-needed remnant (finite-horizon Belady-MIN tie-broken by the base policy), and placement prefers the fitting remnant with the fewest future hits.

- **Lookahead does *not* dampen the `K mod (E + 1)` renewal-clock phase beat (`E-a`).** Across `L = 1, 2, 5, 10`:
  - `X2` (`lanes, k = 0, M = ∞, E = 2, all`, `100` trials): identical `K48 = +0.000, K49 = +0.330, K50 = +0.150, K51 = +0.000, K52 = +0.330` (`amp = 0.330`).
  - All 27 improved batches (`lanes, M = ∞, E = 2, all`): identical `K48 = +0.000, K49 = +1.560, K50 = +1.100`, cycle-avg `+0.887` (`36.9%`) plates / `+0.888` (`37.0%`) net.
  - All 27 improved batches (`shelf, M = 2, E = 2, all`): identical `K48 = +0.000, K49 = +1.560, K50 = +1.140`, cycle-avg `+0.900` (`37.5%`) plates / `+0.894–0.895` (`37.2–37.3%`) net.
  *(The phase shift is locked on order 1 by the initial strip-width difference; without early cutting, a 10-order window cannot realign the plate-opening clock.)*
- **Single-grade lookahead (`E-b`, `shelf, k = 0, E = ∞, K = 50`).** Going from `L = 1` to `L = 2` captures `49–100%` of the `L = 1 → 10` gain: `M = 1 FIFO` jumps `+437.54 → +1,082.82` at `L = 2` (`100%`, unchanged at `L = 5, 10`); `M = 2 LRU` `+1,354.22 → +1,359.44` (`L = 2`, `70%`) `→ +1,361.66` (`L = 10`); `M = 2 MAX_WIDTH` `+1,354.74 → +1,360.84` (`L = 2`, `85%`) `→ +1,361.90` (`L = 10`); `M = 4 MAX_WIDTH` `+1,371.48 → +1,374.22` (`L = 2`, `49%`) `→ +1,377.04` (`L = 10`).
- **Negative finding — naive Belady-MIN *hurts* `MAX_WIDTH` on multi-grade racks (`E-c`, `G = 4, b = 1, shelf, k = 0, M = 4, E = 10, K = 60`).**

| Policy | `L = 1` | `L = 2` | `L = 5` | `L = 10` | `Δ (L = 10 − L = 1)` |
|---|---:|---:|---:|---:|---:|
| `FIFO` | `+742.12` | `+933.98` | `+1,164.76` | `+1,194.60` | `+452.48` |
| `LRU` | `+790.16` | `+967.44` | `+1,166.42` | `+1,197.06` | `+406.90` |
| `MAX_WIDTH` (naive Belady-MIN) | `+1,250.78` | `+1,239.24` | `+1,215.56` | `+1,208.98` | **`−41.80`** |
| `MAX_W_prot` (wide-remnant tiered) | `+1,250.78` | `+1,250.90` | `+1,250.88` | `+1,250.92` | `+0.14` |

Unlike uniform-value cache blocks, 2D remnants have vastly unequal reusable mass: naive Belady-MIN lets a narrow shelf offcut with an imminent grade hit evict a `≥ 1,500 mm` main strip whose grade falls outside the next `L − 1` orders. Tiered protection (`narrow unneeded < narrow needed < wide unneeded < wide needed`, `MAX_W_prot`) eliminates the regression completely (`+1,250.92`). Note that even `FIFO`/`LRU` with `L = 10` (`+1,194.60 / +1,197.06`) still trail *zero-lookahead* `MAX_WIDTH` (`+1,250.78`).

## Limits

All five tests use synthetic random perturbations anchored to ROADEF/EURO 2018 item sizes (exponential/lognormal shelf lives, i.i.d. breakage independent of aspect ratio or operator handling, 2-state area-split regimes, uniform cross-batch grade mapping, and greedy rolling-horizon heuristics rather than optimal `L`-step re-nesting). Real shop data — observed expiry days, measured crane breakage rates by remnant size, actual grade/batch schedules, and rack footprint costs — remain the gating next evidence.

## Reproduce

```sh
python3 projects/material-yield/rack_robustness.py \
  workspace/codex/20261213-afternoon/glass/dataset_B.zip \
  workspace/codex/20261213-afternoon/glass/dataset_X.zip \
  workspace/codex/20261213-afternoon/glass/finalResults.php \
  --trials 50 --json-out workspace/agy/swarm_material_yield/robustness_results.json
```

Runtime: `290.2 s` (`4 m 50 s`) on Python `3.14.3` / NumPy `2.4.4`.
