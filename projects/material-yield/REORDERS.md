# R11 · A second panel reveals a gain. A third can erase it.

The [2018 Saint-Gobain final](https://roadef.org/challenge/2018/en/finalResults.php) left the same number of plates opened at both time limits. [R9](GLASS.md) found three batches where the wider final strip could accommodate an extra single replacement. **With two panels sharing one strip, B11 joins B15, X2 and X9.** In 72,636 of 1,470,268 alternative pairs, the wider strip avoids opening one fresh plate by the second order. A third order after the original strip expires brings **every one of these differences back to zero**, provided the next plate's remnants remain usable.

These are alternative order histories. Summing the differences would count the same piece of glass many times. No demand probabilities, actual purchases or emissions are observed.

## One order sequence on B11

All dimensions are mm. Plate 18 is the last one used, counting from zero. The three-minute strip starts at 4,556 and the one-hour strip at 3,725. Both end at 6,000 and have height 3,210.

1. Reorder item 1 (825 × 2,015) and item 3 (635 × 1,907) before expiry. Both fit individually at the right edge of the narrow strip. Neither can rotate there. Together they would require width at least 1,460 or height at least 3,922. Both exceed the available dimensions of 1,444 × 3,210. This impossibility holds even with no defects or cutting restrictions.
2. On the wide strip, take item 1 at lower left coordinate (4,540, 1,195) and item 3 at (5,365, 0). Cut vertically at 4,540 and 5,365, then trim each lane horizontally. The defects near x = 4,862 and 4,873 are below the first panel. The defect near 4,052 stays in the unused band. The narrow-strip plan can instead use the next fresh plate, ID 19, with both panels flush to the bottom at x = 0 and 825. Fresh plates opened so far are **one versus zero**.
3. Reorder item 4 (1,070 × 1,790) after plate 18 has expired. On plate 19 take it from the bottom at x = 1,460 in the first plan or x = 0 in the second. Both plans have opened **one** fresh plate. They retain right-hand strips of width 3,470 and 4,930 respectively. There is no terminal credit in the count. The strips could have different values to a buyer.

## Compare all pairs before expiry

Take two different original item IDs from the same batch. Equal dimensions retain their multiplicities. Both orders are known when cutting starts. Use the right-hand remnant inferred from the two official best scores, with its original defect map. A fresh plate, if needed, is the next in that batch's stack. No other stock is available. The objective is the minimum number of additional whole plates opened for the same accepted panels.

| Batch | Pairs | Both on 3-minute strip | Both on 1-hour strip | Gains | Gains allowing more layouts |
|---|---:|---:|---:|---:|---:|
| B11 | 37,401 | 28,860 | 37,040 | 8,180 | 8,063–8,184 |
| B15 | 92,665 | 24,794 | 78,841 | 54,047 | 51,750–54,636 |
| X2 | 30,381 | 136 | 4,552 | 4,416 | 4,416–4,916 |
| X9 | 27,028 | 45 | 6,038 | 5,993 | 5,947–6,083 |
| Other 26 | 1,282,793 | 1,282,793 | 1,282,793 | 0 | 0 |
| **Total** | **1,470,268** | **1,336,628** | **1,409,264** | **72,636** | **70,176–73,819** |

**Cutting rule.** Use two parallel lanes, vertical or horizontal, one per panel. Each lane spans the full depth of the remnant. Its width equals that of its panel along the separation axis. Rotate either panel by 90° if useful. Trim perpendicular to the lane at either or both ends. Every positive gap or trim must be at least 20. No cut or panel may touch a defect. Kerf is zero. The two lanes may share one cut. This follow-up rule allows more choices than the corner cuts in R9. It does not impose the original contest's first-cut direction, stages or stack order. The [contest definition, pp. 6–9](https://roadef.org/challenge/2018/files/Challenge_ROADEF_EURO_SG_Description.pdf#page=6) supplies the residual accounting and motivates the constraints.

**Exact lane test.** For each orientation, record all possible lane starts and ends on the integer grid. A defect with horizontal span $[a,c]$ prohibits vertical cuts in that interval. For a panel of width $w$, test both $x$ and $x+w$. At fixed $x$, sliding the panel down reaches a flush edge, the minimum trim or one mm above a defect. Checking these candidate heights suffices. Pool the possible starts and ends separately across rotations. Two panels fit in that order if the earliest end of the first leaves at least 20 before the latest start of the second, or if some end equals some start. The placements are independent once their lanes are separated. Repeat in reverse order and with axes exchanged.

**Bounds.** Relax to any axis-aligned placement, allowing defect boundary contact, arbitrary cuts and no minimum trim. Every disjoint pair of rectangles has disjoint interiors on at least one axis. The same endpoint test with zero gap therefore suffices, omitting cut restrictions. Flooring real coordinates preserves all weak separation inequalities with integer dimensions and integer defect edges. A definite gain has a new lane layout and no old relaxed placement. A possible gain needs a new relaxed placement, no old lane layout and different strips. These bounds apply to rules that include the lane layouts and stay within the relaxation. All 27 added bands have width at least 20 and a clear old cut line. Trimming the extra band can recover the narrow strip under the lane rule. No pair lost a fit.

## Why the expiry result holds for every pair

For each batch the script constructs three disjoint vertical slots on its next fresh plate. **Any item in the batch can use each slot.** Starting from the left, find an actual defect-free vertical lane for each item and take the largest of the resulting right endpoints. Start the next slot 20 beyond that maximum. These boundaries reserve space. Only the actual lanes are cut. The slots leave enough room for the panel-specific trims and the gap between lanes. This construction checks coordinates directly, separately from the bit sets used for the pair counts.

For example, the three intervals on B11 are [0, 1,401], [1,421, 2,822] and [2,842, 4,243]. Even the furthest third endpoint across the 30 batches, 5,941 on B9, lies within 6,000. This proves that a single fresh plate suffices for any three such orders, including repeats. If any order arrives after the original strip and all its derivatives expire, and early production of that order is unavailable, one new plate is necessary. The same argument covers expiry between the first two orders. The conclusion depends on carrying usable material from the fresh plate through the horizon.

## Reproduce and challenge

Use the [official B and X archives](https://roadef.org/challenge/2018/en/instances.php) and [final results HTML](https://roadef.org/challenge/2018/en/finalResults.php) as in [R9](GLASS.md#reproduce). From the repository root run

```sh
python3 projects/material-yield/reorders.py dataset_B.zip dataset_X.zip finalResults.php
```

The [script](reorders.py) checks archive hashes, reads listed defects, prints counts and slots for all 30 batches and checks pair multiplicity. The results page used here had SHA-256 `8efe8b39b4169eaa3f0265d587085b251fa2984e4a4f34afeb1279231f1df482`. This is an AI calculation with a geometric check, without independent shop review.

**Follow-up.** [R14](HORIZON.md) shows that a fourth panel preserves the tie and a fifth can break it under the parallel lane rule. Match remnant IDs and condition to actual expiry dates, replacement dimensions, production dates, use of remaining fresh stock and receipts. A purchase can be deferred without being avoided.
