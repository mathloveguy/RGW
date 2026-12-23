# Saw kerf changes optimal purchases in the published benchmark

In four of the 13 original `bromro` instances with at most ten ordered parts, the minimum feasible purchase cost increases somewhere between zero and one dimension unit of kerf. A fifth instance becomes infeasible. The other eight keep the same optimum throughout. In instance 21, any positive kerf through one unit raises the optimum from 170 to 308 and erases the 138-unit advantage over the best period-by-period outcome. These are benchmark costs. The authors give no physical unit conversion or observed purchases. [Birgin, Romão and Ronconi, §§2–4 and Tables 2, 4–6](https://users.ime.usp.br/~egbirgin/publications/bromro.pdf)

## Costs across the full interval

Each entry gives **joint optimum / best total cost conditional on spending the minimum in period 0**. The conditional policy has perfect foresight for all cuts, tie choices and later purchases. Its difference from the joint optimum isolates the price of the first purchase decision. Instance 21 also permits the direct myopic comparison below.

| Instance | Kerf `k` in benchmark units | Joint / conditional purchase cost |
|---|---|---|
| 1 | 0 · (0, ½] · (½, 1] | 477 / 592 · 517 / 592 · 517 / infeasible |
| 2 | [0, ½] · (½, 1] | 262 / 262 · infeasible for both |
| 12 | [0, ⅔] · (⅔, 1] | 528 / 528 · 740 / 1,011 |
| 19 | [0, ⅕] · (⅕, 1] | 429 / 541 · 541 / 541 |
| 21 | 0 · (0, 1] | 170 / 308 · 308 / 308 |
| 7, 8 | [0, 1] | 360 / 375 each |
| 11, 13, 16 | [0, 1] | 300 / 300, 504 / 504, 760 / 1,067 respectively |
| 18, 20, 22 | [0, 1] | 836 / 836, 648 / 648, 343 / 343 respectively |

For instance 12, a larger kerf *creates* a 271-unit advantage for buying a different opening sheet. In instance 1 the cheapest opening can leave the shop unable to complete all orders. The size-based selection covers 13 of 25 instances and includes all qualifying cases.

## A hand proof for instance 21

One 2 × 1 part is due initially. Subsequent periods require one 10 × 3, one 3 × 10, then two 8 × 2 parts. Costs equal sheet areas. Only one sheet can be bought initially because every purchase must supply a current part.

- **At zero kerf**, buy the 10 × 17 for 170. Cut a 10-high bottom strip, separating the 2 × 1 cutting area from a right remnant for the 3 × 10. From the 10 × 7 upper remnant take the 10 × 3 in period 1 and retain 10 × 4 for both final parts. The only cheaper opening sheet, 12 × 11 for 132, cannot hold the 10 × 3 and 3 × 10 together. They require width or height 13. Every later purchase costs at least 176.
- **For any positive kerf**, the four later parts must have pairwise disjoint vertical intervals on a 10-wide sheet. Every pair has combined width greater than 10. They require height at least `3 + 10 + 2 + 2 + 3k > 17`. The remaining opening sheet costs 390. Thus no plan below 308 can succeed. For `k ≤ 1`, buy the 12 × 11 and stack the first part, second part and two final parts vertically over their due periods. They use height `8 + 3k ≤ 11`. Buy the 11 × 16 for the 3 × 10 in period 2. This attains 132 + 176 = 308.

**Period-by-period decisions.** The paper’s myopic rule minimizes immediate purchases and then maximizes usable leftover value. The catalogue here consists of a single 2 × 1 part. On the cheapest opening sheet, either tight two-precut order maximizes usable residual area at `130 − 13k` for `0 ≤ k ≤ 1`. The first full-length cut and the second short cut have combined length 13 in either order. Enlarging the cutting area sacrifices yield. Retaining a single remnant gives at most `max(12(10−k), 11(10−k))`.

Cutting horizontally first preserves a 12 × (10−k) top remnant. Period 1 can cut the 10 × 3 from it at zero purchase cost and preserve a 12 × (7−2k) top strip. For positive kerf the remaining right strip is too narrow for the catalogue, so this full-width top strip maximizes value. At zero kerf also retain the 2 × 3 right strip. Period 2 must buy the 11 × 16, and the saved top strip holds both final parts because `4+k ≤ 7−2k`. Hence 308 is attainable while optimizing locally at every period. Cutting vertically first is equally valuable initially, yet at positive kerf its two remnants have widths `10−k` and 2. Neither supplies the next 10-wide part, forcing a 460-unit purchase. A single unspecified tie-breaking convention can therefore change the reported myopic comparison.

## Exact calculation and checks

Use the published plate lists, prices, fixed orientations, due periods, purchase-period use and two possible orders of right/top guillotine precuts. An unused remnant may wait intact. Descendants expire by the age of the *original* purchase. The sweep allows reuse through the last due period. Within each cutting area allow non-guillotine placement and require a gap of at least `k` along one axis between each pair of parts. Each precut retaining a remnant also consumes `k`. No outer trim or separate allowance for finishing a waste edge is imposed. Terminal leftover value breaks purchase-cost ties in the paper and is omitted from the general sweep. The local tie calculation above treats it explicitly for each period. [Model, §§3.1–3.6](https://users.ime.usp.br/~egbirgin/publications/bromro.pdf#page=6)

The [solver and witness checker](bromro_kerf.py) enumerate the four possible directed axis separations for every pair in a cutting area. Longest paths give the minimum feasible width and height for each consistent set of separations. A remnant's earliest assigned period defines its cutting area. Partition its future items between the two strips in all ways and try both precut orders. Joining right adds widths plus one kerf and takes the larger height. Joining above exchanges the roles of the axes. Larger boxes dominated in both dimensions can be dropped because all joins are monotone. This recursion covers every admissible remnant tree. A final subset enumeration covers every assignment to the actual sheets, counting each sheet once.

For a fixed tree and set of separations each required span is a maximum of terms `a + b k`, with integer `a` and at most `N−1` gaps for `N` distinct parts. Each longest path uses distinct parts, and sums at a join combine disjoint groups. A layout stays feasible up to and including its limiting ratio of integer slack to gap count. Testing zero and every reduced fraction in (0, 1] with denominator at most `N−1` therefore determines the continuous intervals in the table. A separate tree traversal checks part coverage, pair spacing, sheet limits, periods, expiry and cost at each tested point. Zero-kerf costs also match all 52 published entries for these cases at expiry 0, 1, 2 and 3 in Tables 4–5.

Run from the repository root using standard Python 3. The script verifies the archive digest. If the local input is absent, use the [author-hosted ZIP](https://users.ime.usp.br/~egbirgin/sources/bromro2/bromro2-main.zip). The original instances are its `Instances/bromro/` files. [Author repository](https://github.com/oberlan/bromro2/tree/main/Instances)

```sh
python3 projects/material-yield/bromro_kerf.py workspace/agy/material-yield/bromro2-main.zip --sweep
python3 projects/material-yield/bromro_kerf.py workspace/agy/material-yield/bromro2-main.zip --instances 21 --kerfs 0 1/100 1 --trees
```

The witness labels give zero-based period, stock index and flattened item indices. Coordinates use integer multiples of the reciprocal of the kerf denominator. The outermost `top` or `right` node is the first precut. This is an AI calculation on synthetic published instances. A shop comparison needs usable sheet dimensions, finishing rules, kerfs and purchase receipts for the same orders.
