# R14 · When does the plate-count difference return?

**Five panels suffice, and four cannot suffice, among the 72,636 early pairs identified in [R11](REORDERS.md).** After two early orders, let the original strip and every piece from it expire. A third order then forces both plans to open a fresh plate. The tie persists through any fourth order. A fifth can restore the one-plate difference if the shop cuts a separate parallel lane for each panel. In batch B15, allowing a separate block for the early work eliminates every such return through five orders.

This compares minimum counts over known order histories. Cutting stock can be reserved for later orders. No late panel may be produced before expiry. Fresh stock and its remaining pieces persist. Use the next plates in stack order, zero kerf, rotations, the original defects and 20 mm minimum positive trims. In the lane case each plate has a single lane direction across its life, with one panel per full-depth lane. This is a follow-up policy, separate from the competition rules.

## A sequence that goes from one plate saved to zero and back

In B15, plate 23 ends with a 588 mm or 1,609 mm strip. Reorder items 316 and 309 before expiry. Then request items 312, 313 and 289. Plate IDs start at zero. Coordinates are in mm.

| Item | Short × long | Narrow-strip plan | Wide-strip plan |
|---|---:|---|---|
| 316 | 1,021 × 1,283 | Plate 24 at x = 0 | Plate 23, horizontal lane at y = 0, height 1,021 |
| 309 | 1,390 × 1,586 | Plate 24 at x = 1,501 | Plate 23, horizontal lane at y = 1,192, height 1,586 |
| 312 | 1,481 × 1,586 | Plate 24 at x = 3,002 | Plate 24 at x = 0 |
| 313 | 1,481 × 1,586 | Plate 24 at x = 4,519 | Plate 24 at x = 1,481 |
| 289 | 1,405 × 1,405 | Plate 25 at x = 0 | Plate 24 at x = 2,962 |

On plate 23 start both panels at x = 4,391. The two strip defects lie inside the waste band between the lanes. All other entries use the short side along x and y = 0. The fresh plate counts after two, three, four and five orders are **1, 1, 1, 2** versus **0, 1, 1, 1**. Neither early panel can fit the narrow strip. The sum of the five short sides is 6,778 mm, too long in either direction even if the first cuts anticipate every future order.

## Why any fourth request still fits

Only four batches had gains in R11. On the next plate in each of B11, X2 and X9, extend the [three-slot construction](REORDERS.md#why-the-expiry-result-holds-for-every-pair) by one. Four disjoint intervals, each usable by **any** panel in the batch, end by x = 5,664, 4,052 and 5,893 respectively. Each actual vertical cut and panel avoids the defects.

On B15 the only defect on plate 24 is [2,298, 2,302] × [2,317, 2,321]. Use vertical lanes starting at 0, 1,501, 3,002 and flush with the right edge. Put any panel except item 143 in the second slot. Move its start to 1,521 if its right edge would cross the defect. The [checker](horizon.py) verifies every allowed slot choice. In particular the second lane ends by 2,982 and the third by 4,483. If all four requests repeat item 143 (995 × 2,343), start at 0, 1,015, 2,303 and 3,318 instead. These slots are reservations, so a late item can occupy an earlier position without being cut early.

This gives one fresh plate even if the narrower strip is discarded immediately. At least one fresh plate is necessary once an order arrives after expiry.

## Count the returns in B15

Append the same three late orders 312, 313, 289 to each of the 54,047 gaining B15 pairs. These are three distinct IDs with the largest short sides. A late request may repeat an early ID. The choices deliberately stress the plate width. They have no frequency interpretation.

| Narrow-strip case | Early pairs | Fresh plates by order five |
|---|---:|---:|
| At least one early order fits the narrow strip | 43,359 | 1 |
| Neither fits, but all five fit the next plate | 3,939 | 1 |
| Five shortest sides exceed 6,000 | 6,596 | 2 |
| Positive remainder below 20, no exact fill after rotation | 153 | 2 |
| **Total** | **54,047** | **6,749 cases need two** |

The wide plan always needs one. For the first row on the narrow plan, use the four-slot result. In the other rows, all five must come from fresh stock. The three late orders alone span at least 4,367 mm, ruling out horizontal lanes. Reserve x = 0 through 4,367 for them as in the table. The defect lies above the second panel. Put the early panels side by side on the right. This works whenever the remaining width is zero or at least 20. If the remainder is between 1 and 19, only an exact fill could work, and the checker excludes it in all 32 rotations. In each failure case, four fit plate 24 and the last square fits plate 25.

## A different cutting rule removes every B15 return through five

Allow a plate to be divided vertically into rectangular blocks with a separate lane direction in each. On plate 24 reserve the rightmost 1,609 mm for the early pair. It is defect-free. Every successful wide-strip layout transfers there intact. For the chosen late orders the left block has 4,391 mm available and needs 4,367, leaving a legal 24 mm trim. Thus a single initial split removes all 6,749 differences.

In fact the left block can take **any three** later B15 requests, including repeats.

- If all three are 1,481 × 1,586, stack two at the left in a 1,481 mm block, leaving 38 mm above. Put the third beside them at x = 1,481 below the defect.
- Otherwise the short sides sum to at most 1,481 + 1,481 + 1,405 = 4,367. Only item 143 is high enough to hit the defect. Put any copies first. Up to two copies fit entirely to its left. For three copies use x = 0, 1,015 and 2,303.
- For the remaining cases start the three lanes contiguously at zero. If a vertical edge intersects the defect's x interval, shift the entire group right by 20 when slack is at least 40, or by the whole slack when it is 24–39. The movement clears that edge. The shortest side in the batch is 195, so no other edge enters the defect. All gaps are zero or at least 20 and the first two copies of item 143 still clear the defect.

## Online cutting, positive kerf, and closing inventory across all 30 batches

The constructions above assume zero kerf, known future orders (clairvoyant slot reservation), and raw integer plate counts with no closing inventory credit. [`online_horizon.py`](online_horizon.py) relaxes all three across the 30 official ROADEF/EURO 2018 batches:

- **Positive kerf (`k = 0, 1, 2, 3, 5 mm`).** Unlike the exact-fit synthetic example in [R6](KERF.md), R11's 72,636 gaining two-panel reorder pairs (`B11, B15, X2, X9`) and R14's 6,749 five-order B15 returns are robust to 1–3 mm kerfs (`72,636 / 72,606 / 72,791` pairs; `6,755 / 6,792 / 6,908` B15 returns) and drop only 2.1% at 5 mm (`71,086` pairs, `6,821` B15 returns). However, the **three-vertical-lane left-block layout** on B15 plate 24 (`4,391 − 4,367 = 24 mm` slack) **fails the 20 mm minimum trim rule for `k ∈ [2, 7] mm`** (`waste = 24 − 4k ≤ 16 mm`; flush slack `24 − 3k ∈ [3, 18] mm`; `k = 8 mm` is an exact zero-slack flush fit and `k ≥ 9 mm` exceeds width). Vertically stacking the two `1,481 × 1,586` late panels inside the left block rescues all 6,749 cases through `k = 9 mm` (`top_waste = 38 − 2k = 20 mm`), failing only at `k = 10 mm`.
- **Closing inventory removes the K = 3–5 expiry illusion on B15.** Over 400 paired non-clairvoyant random order sequences drawn from B15's own parts (`1,021 mm = 0.170` plate-equivalents gained on plate 23) with expiry after `E = 2` orders, raw plates saved reproduces the R11/R14 sawtooth (`+0.438` at `K=1`, `+0.460` at `K=2`, `0.000` at `K=3–5`, returning to `+0.220 / +0.135 / +0.117` at `K=10/20/50` under single-axis lanes; `+0.463` at `K=2`, `0.000` at `K=3–5`, `+0.087 / +0.055 / +0.083` at `K=10/20/50` under overlap-free 2-stage shelves). Crediting closing usable strip area (`net glass = fresh plates − closing usable area / (W·H)`) eliminates the oscillation: net glass drops once at expiry (`0.161 → 0.112` lanes; `0.137 → 0.068` shelves) by the unused strip discarded from plate 23, then stays conserved through `K = 50` (`0.106` lanes; `0.080` shelves; `0.130 / 0.147` without expiry), proving the `K = 3–5` tie is an integer boundary artifact while early-banked space on plate 24 persists permanently.
- **How much of ROADEF's 2.400-plate 1-hour gain (`14,401 mm` across 27 batches) converts into fewer fresh plates?** Over 200 common-random-number trials per batch through `K = 50` online orders (a separate AI audit verified zero panel overlaps and exact defect clearance after fixing a shelf vertical-offset bug):

| Cutting rule & kerf | Remnant shelf-life `E` | K = 50 fresh plates saved (± SE) | Net glass saved (± SE) | Share of 2.400 plate-eq |
|---|---|---:|---:|---:|
| Single-axis lanes (`0 mm`) | `E = 0` | `0.000 ± 0.000` | `0.000 ± 0.000` | 0.0% |
| | `E = 1` | `+0.160 ± 0.026` | `+0.182 ± 0.011` | 7.6% |
| | `E = 2` | `+0.320 ± 0.035` | `+0.341 ± 0.014` | 14.2% |
| | `E = 5` | `+0.925 ± 0.066` | `+0.795 ± 0.024` | 33.1% |
| | `E = 10` | `+1.840 ± 0.096` | `+1.883 ± 0.029` | 78.5% |
| | `E = ∞` (no expiry) | `+1.985 ± 0.100` | `+1.823 ± 0.025` | 76.0% |
| 2-stage guillotine shelves (`0 mm`) | `E = 1` | `+0.200 ± 0.033` | `+0.106 ± 0.009` | 4.4% |
| | `E = 2` | `+0.280 ± 0.037` | `+0.216 ± 0.011` | 9.0% |
| | `E = 5` | `+0.650 ± 0.062` | `+0.455 ± 0.018` | 19.0% |
| | `E = 10` | `+1.420 ± 0.092` | `+1.119 ± 0.024` | 46.6% |
| | `E = ∞` (no expiry) | `+2.630 ± 0.114` | `+2.279 ± 0.024` | 94.9% |
| 2-stage guillotine shelves (`3 mm`) | `E = 2` / `E = ∞` | `+0.240` / `+2.540` | `+0.214` / `+2.298` | 8.9% / 95.8% |

Two-stage shelf packing creates an operational trade-off: because it packs more panels per unit width into the narrower 3-minute strip, more of the 1-hour extra width expires unused under short remnant shelf-lives (`E = 1–10`, converting 4–47% vs 8–79% for single-axis lanes), whereas without expiry it captures **95%** (`2.28–2.30` of `2.400` plate-equivalents, even at 3 mm kerf) while single-axis lanes lose 24% to unretained offcuts above shorter panels. (The raw `+2.63` plates at `E = ∞` includes `+0.35` plate-equivalents of higher closing stock sitting on the extra fresh plates opened by the 3-minute plan; subtracting closing stock restores the physical `≤ 2.400` conservation bound.)

## Reproduce and challenge

With the [official archives and score page](GLASS.md#reproduce), run `python3 projects/material-yield/horizon.py dataset_B.zip dataset_X.zip finalResults.php` after [R11](REORDERS.md), and `python3 projects/material-yield/online_horizon.py dataset_B.zip dataset_X.zip finalResults.php` for the kerf, online trajectory, and 30-batch conversion checks. These are AI calculations, Monte Carlo simulations on batch item distributions, and geometric arguments. No actual order, shop procedure or change in purchasing has been observed.

**Next evidence.** Measure actual shop remnant shelf-life (`E` orders or days before expiry), glass grade compatibility across batches, and whether real shop cutting software retains 2-stage shelf offcuts or only full-height strips.
