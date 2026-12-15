# When should a shop reserve its offcuts?

**R4 · Using both offcuts today avoids buying one sheet, then forces two purchases tomorrow.** Packing the two confirmed orders together requires one new sheet. A third order can erase that advantage.

| Policy | Cumulative fresh sheets after A | After A+B | Remaining usable widths after A+B (mm) | After A+B+C |
|---|---:|---:|---|---:|
| Minimize purchases one order at a time | 0 | 2 | 107, 107, 407, 407 | 2 |
| Reserve offcuts for B | 1 | 1 | 7, 7, 14 | 2 |

## Synthetic job

All dimensions are mm. The shop holds two 610 × 610 grade A remnants and a 1,010 × 610 sheet of incompatible grade B. New grade A sheets measure 1,010 × 610. Removing 5 mm on each edge, including the trim cut, leaves 600 × 600 remnants and 1,000 × 600 sheets. Subsequent cuts remove a 3 mm kerf. Keep the grain orientation fixed. Cut vertical strips first, then divide them horizontally. Returned widths are already trimmed.

- **A** needs two 490 × 600 panels. Use one remnant per panel or take both from a single new sheet. The second layout leaves 1,000 − 490 − 3 − 490 − 3 = 14 mm.
- **B** needs two 590 × 290 panels and two 590 × 307 panels. A pair fills one strip because 290 + 3 + 307 = 600. Each strip fits a reserved offcut. The 107 mm leftovers from A cannot supply either strip. Two strips cannot share one fresh sheet.
- **C**, an optional later order, needs two 400 × 600 panels. Two 407 mm leftovers serve it, while the reservation plan requires one new sheet.

For A+B the finished area is 1,296,000 mm² against 720,000 mm² of eligible opening stock. This proves at least one purchase. The reserved layout attains it. For A+B+C the area rises to 1,776,000 mm², above 1,320,000 available with one purchase. Both plans attain two. The remaining inventory differs even then.

If A is certain and the only possible later work is B, compare these two commitments assuming equal sheet prices, zero terminal credit and no carrying cost. Reserving costs one sheet. Using the offcuts immediately costs two times the probability of B in expectation. Reserve when that probability exceeds one half. Confirmed C changes the calculation.

## Reproduce

Run `python3 projects/material-yield/check.py`. The [checker](check.py) independently reconstructs the two-stage cuts, checks each ordered dimension and copy count, deducts kerfs and carries only the remaining pieces. It also checks the third order.

We ran [PackingSolver 0.1.1424](https://pypi.org/project/packingsolver/0.1.1424/) in sequential mode on A, then B with its actual remaining inventory, and on A+B jointly. Its [variable-sized bin packing objective](https://github.com/fontanf/packingsolver) uses costs 10 per new sheet and 1 per eligible offcut as a tie-break, since fewer than ten offcuts can be used. The returned coordinates passed the same checker. The area and width arguments establish the optima independently of solver status. To repeat the comparison with that package available in Python 3.12+, add `--solver`. Order C uses explicit layouts in both modes.

**R6 · Published comparison.** A [three-period example from Birgin, Romão and Ronconi](KERF.md) has an optimum purchase cost of 53 versus 77 when jobs are planned separately. The winning layout needs an exact-width offcut. Any positive kerf below half a dimension unit raises the optimum to 77 under the same order deadlines.

**R9 · Competition results.** The [Saint-Gobain glass challenge](GLASS.md) shows an 8.82% reduction in scored loss between two time budgets. None of the 30 batches used fewer plates. In a hypothetical one-panel reorder, only three batches could benefit from the added width under the tested cutting policy.

**R11 · Shared remnants.** In [two-panel reorders](REORDERS.md), four batches benefit in at least one case. The wider strip avoids a fresh plate in 72,636 of 1,470,268 alternative pairs under a parallel cutting rule. A third request after the original remnant expires erases every difference in plate count if fresh stock remains usable. Ending inventory can still differ.

**R14 · Five orders, kerf, and online horizons.** A [fourth order](HORIZON.md) still leaves every R11 gain tied after expiry. With three specified late orders in B15, the fifth panel restores a one-plate advantage in 6,749 histories. A separate block for the early work removes all those differences at zero kerf, though its 3-vertical-lane layout (`24 mm` slack) fails the 20 mm minimum trim rule for `k ∈ [2, 7] mm` (`k = 8 mm` is an exact flush fit; rescued through `k = 9 mm` by 2-stage vertical stacking in the left block), while R11/R14 counts themselves are robust to 1–3 mm kerfs. Simulating non-clairvoyant online cutting through `K = 50` orders across all 30 batches ([`online_horizon.py`](online_horizon.py), overlap-free after a separate AI audit) shows the `K = 3–5` expiry tie is an integer plate-count boundary artifact: crediting closing usable strip area keeps net glass conserved from expiry onward (`+0.11` plates on B15 lanes, `+0.08` shelves), and raw plate savings permanently return by `K = 10–50`. Across all 30 batches (`14,401 mm = 2.400` plate-equivalents of 1-hour gain), remnant shelf-life governs real plate conversion: `0%` at `E = 0`, `9–14%` at `E = 2` orders, `19–33%` at `E = 5`, `47–79%` at `E = 10`, and `76%` (single-axis lanes) to `95%` (2-stage shelves, `96%` at `3 mm` kerf) when remnants do not expire.

**Next test.** Obtain observed shop remnant shelf-lives (`E` orders/days before discard), glass-grade compatibility across batches, cut losses, and actual stock receipts to anchor which regime (`E = 0–2` vs `E ≥ 10`) applies in practice. The examples establish no measured physical saving or emissions effect.

[Back to RGW projects](../GLOBAL.md)
