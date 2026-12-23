# Full-width finishing cuts can reverse the kerf comparison

On the [25 bromro benchmarks](BROMRO_CPSAT.md), increasing the blade width makes the joint purchase cheaper or restores feasibility in **13 cases** if every cut has to fit inside the material. All 19 such drops occur at isolated widths. None of those improvements survives an arbitrarily small change to a neighboring tested interval. Instances 7, 8, 11 and 22 have the same price at both ends of the range and a higher price inside it.

The distinction is at the waste edge. A shop able to shave a strip thinner than the kerf can use the [previous price intervals](BROMRO_CPSAT.md) on these instances. Requiring through cuts alone reproduces all those prices. A shop that needs a full kerf for every trim should use the [new intervals](bromro_guillotine.csv) and check its usable dimensions and tolerances. Neither calculation measures actual purchases or emissions.

## Why instance 2 comes back at exactly ½

Only the 14 × 8 sheet can supply the three opening pieces, 3 × 7, 6 × 8 and 4 × 8. The other sheet is only 6 high. A horizontal line through the first piece also crosses both full-height pieces. Their widths sum to 13. Two productive cuts use `2k` of the one remaining unit. Any positive waste strip needs at least one more full cut.

| Kerf | Feasible opening | Joint cost |
|---|---|---:|
| [0, ⅓] | Trim the excess | 262 |
| (⅓, ½) | Too little room to trim | Infeasible |
| ½ | Both cuts fit exactly | 262 |
| (½, 1] | Too little room for the parts | Infeasible |

At ½, cut three vertical strips and trim the first to height 7. The opening remainder cannot supply the next 5 × 3 piece even by area. Buy the 15 × 10 sheet in period 1. In a strip of width 5 cut two 2 × 5 pieces side by side and the 5 × 3 piece in another row. Keep the right strip of width 9½. In period 2 cut a 5 × 3 and a 3 × 2 one above the other in a strip of width 5. Its right neighbor is 4 wide, enough to stack two 2 × 3 pieces in period 3. Total cost is 112 + 150. The same purchases work below or at ⅓ with more room to trim.

Instance 12 shows the planning consequence. Joint cost is 528 at ½ and ⅔, but **740 everywhere between them**. Insisting on the cheapest opening purchase raises 740 to 1,011. A price at an exact fit gives no guarantee over a tolerance interval.

## Method

Use [Birgin, Romão and Ronconi's input archive](https://users.ime.usp.br/~egbirgin/sources/bromro2/bromro2-main.zip) with fixed orientation, due periods and expiry 3. The [original comparison](BROMRO_CPSAT.md) explains the archive discrepancy for instance 10. A purchased sheet must supply a current order. Up to two strips, right and top in either cut order, may carry work forward. Unused stock from an earlier period may wait intact until expiry. Inside the area used now, every cut crosses its current rectangle. This last rule and the waste-edge rule are model extensions.

In the CSV, `F` is the opening minimum alone, `J` the full-horizon minimum, and `C` the full minimum subject to spending `F` at opening. An empty price means infeasible. The two inclusion flags distinguish exact endpoints from open intervals. A kerf of 1 means one benchmark dimension unit.

For a fixed binary cut tree each axis allows either `D(x) = {x} ∪ [x+k, ∞)` or `R(x) = [x, ∞)`. A finished leaf starts at its part dimensions in type D, or R if the blade may overhang. A waste-only cut can be deferred to the leaves. Along a split dimension send its excess to one child. Along a shared dimension send it to both. Any added width of at least one kerf preserves either type.

- Along a productive cut, sum the two lower dimensions and add `k`. The result is D if both were D and R otherwise. Give any excess to a ray if available, or to one D child when the excess is at least `k`.
- Perpendicular to the cut, intersect the allowed sets. For example, when `x < y < x+k`, the intersection of D(x) and D(y) is R(y+k). For equal minima or a gap of at least `k`, take D of the larger minimum.
- Enumerate all bipartitions of the current order subset, both axes and all undominated pairs of sets. Discard a pair only if another contains it on both axes. CP-SAT allocates the resulting layouts to dated regions. Purchase subsets are considered in increasing cost using the earlier necessary conditions. An unresolved solve stops the run.

For a tree with `N` parts, each lower dimension is piecewise `a + b k` for integer `a` and `0 ≤ b ≤ N−1`. A join adds one to the sum of the child slopes. An intersection can add at most one to a child slope and the other child has at least one part. A comparison, including a fit against integer stock, can add one further kerf. Every change therefore occurs at a rational with reduced denominator at most `N`. Check every such point in [0,1] and one mediant in each open interval. At a rational width the split rule above constructs grid dimensions after scaling by the denominator, so integer coordinates suffice.

## Checks and reproduction

The [solver](bromro_guillotine.py) checked 2,729 points and open intervals, yielding 90 price bands. [Saved trees](bromro_guillotine.jsonl) record purchases and cut directions. Each run stores an exclusive end index in the ordered test grid and three cost and plan-index pairs. Replay checks achievable costs, order timing and full cuts at all representatives. Rerun the optimization to prove cheaper subsets infeasible. A [separate top-down enumeration](bromro_cut_replay.py) of physical cut positions matched all 120 prices or infeasibilities at 40 combinations of instances 1, 2, 7 and 21 and rational widths.

Allowing overhang matched all 239 distinct settings in the 272 [earlier checks](bromro_cpsat_checks.jsonl), including 100 zero-kerf comparisons across expiry 0–3. That model supplies a lower bound. A slicing tree with overhang can be reused at any smaller width. Matching at each right endpoint thus covers the intervening interval for `F` and `J`, and for `C` when `F` is fixed. This reasoning does not apply with full-width finishing.

Use Python 3.13 and OR-Tools 9.14.6206 from [the previous setup](BROMRO_CPSAT.md#reproduce). Run here with the pinned archive path in `ZIP` and a fresh output directory in `OUT`.

```sh
python bromro_guillotine.py "$ZIP" --csv "$OUT/prices.csv"
cmp bromro_guillotine.csv "$OUT/prices.csv"
python bromro_cut_replay.py "$ZIP"
python bromro_guillotine.py "$ZIP" --instances 2 7 12 --kerf 1/2
python bromro_guillotine.py "$ZIP" --compare bromro_cpsat_checks.jsonl
python bromro_guillotine.py "$ZIP" --solve "$OUT/plans.jsonl" --csv "$OUT/full.csv"
cmp bromro_guillotine.csv "$OUT/full.csv"
```

The two methods are AI checks. The next useful comparison needs measured stock, the actual minimum trim, blade overhang policy, and purchases against identical jobs.
