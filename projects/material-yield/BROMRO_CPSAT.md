# Kerf sensitivity across all 25 bromro instances

An independent CP-SAT calculation extends the [small-instance enumeration](BROMRO_KERF.md) to the full published `bromro` collection. Over zero to one benchmark unit, the joint optimum becomes more expensive in **11 of 25 instances**, one instance becomes infeasible, and 13 retain their original cost. In six of the 25, every positive kerf through one unit raises the joint optimum. The 13 earlier sweeps agree throughout the interval.

The cost of planning changes in both directions. In instance 9, the initial minimum purchase cost jumps from 300 to 600 for any positive kerf. Consequently, the advantage of joint planning disappears even though its optimum remains 600. In instance 6, a positive kerf of at most ¼ creates a 175-unit advantage, which disappears above ¼. Instance 25 acquires a 44-unit advantage for positive kerf through one unit. These are synthetic benchmark costs. [Birgin, Romão and Ronconi, §§2–4, Tables 1–6](https://users.ime.usp.br/~egbirgin/publications/bromro.pdf)

[Full-width finishing cuts](BROMRO_GUILLOTINE.md) change the comparison. The prices below permit the blade to overhang a waste edge.

## Twelve larger instances

`F` is the minimum purchase cost of period 0 considered alone. `J` is the joint minimum purchase cost. `C` is the minimum total cost subject to spending `F` in period 0, allowing full foresight of all later orders and ties. This conditional policy measures the consequence of the initial purchase decision.

| Instance | Kerf interval | F | J | C |
|---|---|---:|---:|---:|
| 3 | 0 | 90 | 290 | 290 |
| | (0, 1] | 90 | 334 | 334 |
| 4 | 0 | 72 | 104 | 152 |
| | (0, ½] | 72 | 176 | 192 |
| | (½, ¾] | 72 | 176 | 222 |
| | (¾, 1] | 72 | 208 | 222 |
| 5 | [0, ¼] | 104 | 194 | 194 |
| | (¼, ¾] | 104 | 212 | 212 |
| | (¾, 1] | 104 | 294 | 294 |
| 6 | 0 | 374 | 374 | 374 |
| | (0, ¼] | 374 | 420 | 595 |
| | (¼, ⅗] | 374 | 595 | 595 |
| | (⅗, 1] | 374 | 614 | 614 |
| 9 | 0 | 300 | 600 | 2,100 |
| | (0, 1] | 600 | 600 | 600 |
| 10 | [0, ½] | 315 | 799 | 990 |
| | (½, 1] | 315 | 990 | 990 |
| 14 | [0, 1] | 1,320 | 1,320 | 1,320 |
| 15 | [0, 1] | 988 | 988 | 988 |
| 17 | [0, 1] | 585 | 585 | 585 |
| 23 | 0 | 120 | 312 | 344 |
| | (0, ⅕] | 120 | 312 | 445 |
| | (⅕, ⅔] | 120 | 416 | 445 |
| | (⅔, 1] | 192 | 416 | 416 |
| 24 | [0, 1] | 441 | 441 | 441 |
| 25 | 0 | 418 | 418 | 418 |
| | (0, 1] | 418 | 616 | 660 |

### Why instance 9 switches immediately

Period 0 offers a 30 × 20 sheet for 600 and two 10 × 10 sheets for 300 each. At zero kerf a single 10 × 10 accommodates all six opening parts, as shown by these fixed-orientation placements (coordinates are lower-left corners).

| Part | (x, y) |
|---|---|
| 10 × 1 | (0, 9) |
| 2 × 9 | (8, 0) |
| 8 × 2 | (0, 7) |
| 3 × 7 | (0, 0) |
| 5 × 4 | (3, 0) |
| 2 × 2 | (3, 4) |

For the cheapest opening purchase of 300, the three 10 × 10 sheets available across periods 0 and 1 together have only 300 units of area, while total demand is 303. The 30 × 20 available at period 1 costs 1,800 and is therefore required, giving the lower bound of 2,100. The checked witness attains it. Buying the opening 30 × 20 alone is feasible for all four periods and attains the joint lower bound of 600.

For `k > 0`, the opening 10 × 1 and 2 × 9 have widths summing to 12 and heights summing to 10. They cannot share a 10 × 10 with any positive gap. Spending 300 is therefore infeasible. A single opening 30 × 20 still supplies all four orders at `k = 1`, verified by the solver witness, and remains feasible at every smaller kerf. Both policies then cost 600 throughout `(0, 1]`.

## Calculation and checks

The [CP-SAT implementation](bromro_cpsat.py) enumerates purchase subsets in cost order, pruning only with necessary conditions. These include individual eligibility, at least one current-period part per purchased sheet, and a capacity bound for each subset of roots. Inflating each part's width and height by `k` gives disjoint inflated rectangles on a root inflated by `k` in each dimension. Hence the sum of inflated areas of parts that can use only a given subset of roots cannot exceed the sum of inflated root areas.

For each remaining purchase set a separate feasibility model places rectangles in absolute integer coordinates relative to each root. A full binary tree gives the right and top remnants at each later period. The two alternative cut orders impose exact rectangle boundaries and deduct `k` per retained cut. Unused remnants pass intact to one child. The roots must supply a part in their purchase period. Every item has exactly one assignment in its due period. Orientation is fixed. Age is measured from the original purchase. Each ordered part contains a catalogue item in these inputs, so every retained ancestor can qualify as usable. No outer trim or extra waste-edge finishing allowance is included. The objective is purchase cost, with no terminal leftover valuation. In the 32-part instance 10, non-overlap constraints act within each cutting region, since separate regions already have kerf separation from their precuts.

A separate top-down checker reconstructs each cut from the full stock dimensions and verifies timing, part coverage, orientation, spacing, expiry, and exact purchase cost. All cheaper viable purchase sets were proved infeasible by CP-SAT; candidate pruning accounts for the rest. CP-SAT uses integer arithmetic after scaling by the rational kerf denominator. Every feasible real layout has a grid witness: fix a remnant tree and choose one directed separation for each pair inside a cutting area. Compact each area's positions by longest paths, combine minimal child boxes, and enlarge to the available stock as needed. All resulting dimensions are integral after scaling.

For `N` parts the limiting dimensions of a fixed layout are maxima of terms `a + b k` with integer `a` and `0 ≤ b ≤ N−1`. The longest paths use distinct parts, and combining disjoint subtrees contributes one gap at each join. Every feasible layout therefore remains available up to an inclusive limiting ratio with denominator at most `N−1`. Its minimum costs are constant on each interval between such ratios. In particular `k = 1/(N−1)` represents the entire positive right limit. Joint and first-period optimum costs are nondecreasing. Conditional cost is nondecreasing within an interval where `F` is constant. Matching the exact triple at two checked endpoints certifies all intermediate grid points. Where two triples differ, the endpoints must be consecutive in the rational grid. For example, the 32-part instance 10 has an exact joint optimum of 799 at `k = ½` and 990 at the next possible breakpoint `16/31`.

All 100 zero-kerf purchase costs for expiry 0, 1, 2 and 3 match Tables 4–5 of the paper, including the four infeasible combinations. The author archive is the source of dimensions. Instance 10's printed Table 1 dimensions differ from the archive (e.g., opening 14 × 21 and 19 × 19 in print, versus 15 × 21 and 22 × 22 in the archive). The archive's opening stock costs sum to 799, consistent with the published optimum at expiry 3. Instance 2 contains the unused trailing tokens `4 6 1`; the authors' reader in `Sources/MIP/main.cpp` reads the declared stock counts and stops before those tokens.

### Reproduce

Use the [author-hosted archive](https://users.ime.usp.br/~egbirgin/sources/bromro2/bromro2-main.zip), SHA-256 `b1f82016106661e3bae6ee5811cc937ea64e3f7b49fd0d5faad33d48495444b7`. [Author repository](https://github.com/oberlan/bromro2)

```sh
python3.13 -m venv /tmp/rgw-bromro
/tmp/rgw-bromro/bin/pip install ortools==9.14.6206
/tmp/rgw-bromro/bin/python projects/material-yield/bromro_cpsat.py bromro2-main.zip --source-check --seconds 120
/tmp/rgw-bromro/bin/python projects/material-yield/bromro_cpsat.py bromro2-main.zip --sweep --seconds 120
/tmp/rgw-bromro/bin/python projects/material-yield/bromro_cpsat.py bromro2-main.zip --kerfs right --seconds 120
```

The [saved checks](bromro_cpsat_checks.jsonl) include the evaluated endpoints, source checks and feasibility witnesses. Use `--audit projects/material-yield/bromro_cpsat_checks.jsonl` with the same archive and script to check the witnesses, purchase-subset bookkeeping and endpoint coverage without rerunning CP-SAT. `--output path.jsonl` appends records from a new solve. Each witness region records the flattened root index, the descent path (`R`/`T`), the scaled root-relative box and cutting-area dimensions, a flag for the initial right cut, and the flattened part indices with their coordinates. The verifier uses these coordinates to reconstruct the actual cuts. CP-SAT caps each purchase-set solve by `--seconds` and reports lower/upper costs separately if a proof is incomplete. In the recorded runs all comparisons were resolved exactly.

These are AI-checked calculations on benchmark inputs. A field comparison requires measured usable stock dimensions, actual cut and finishing allowances, order deadlines and purchase receipts.
