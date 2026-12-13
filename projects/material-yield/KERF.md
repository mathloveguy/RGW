# A published offcut saving disappears with a positive cut width

Birgin, Romão and Ronconi's [three-period example, Figure 2 and discussion](https://users.ime.usp.br/~egbirgin/publications/bromro.pdf#page=5) costs 77 in their period-by-period solution and 53 with advance planning. We recover their optimum. Adding even a small positive saw kerf raises the optimum to 77. The original model allows zero-width separation. This is a change of assumptions.

| Period | Sheets available for purchase | Parts due now |
|---|---|---|
| 0 | 6 × 4 or 5 × 5 | 3 × 3 |
| 1 | 4 × 7 or 4 × 8 | 4 × 5 and 3 × 1 |
| 2 | 5 × 5 | 2 × 5 |

Keep the published dimensions, one sheet of each listed type, fixed orientation, same-period production and unit price per unit area. Retain usable rectangular remnants across both period boundaries. Minimize purchase cost first. Break ties by the area of final offcuts capable of making a listed part. For the sensitivity test, require a gap of at least $k$ between parts separated by a cut. All dimensions use the paper's units. No edge trim is added.

## Check the purchase bound

The [assignment and carry rules, §§3.3–3.4](https://users.ime.usp.br/~egbirgin/publications/bromro.pdf#page=7) permit a new sheet to generate remnants only if used in that period. Period 0 has one part and must buy exactly one sheet. The 4 × 5 cannot fit a remnant of a sheet that supplied the 3 × 3. It forces a second purchase in period 1. A 2 × 5 cannot fit alongside it on either period-1 sheet. Their combined width is 6 and their combined height is 10. This argument allows arbitrary axis-aligned layouts.

- **Zero kerf.** The 6 × 4 is too short to supply the final part. Start with the 5 × 5 instead. Reserve a 2 × 5 strip for period 2. Take the 3 × 3 from the remaining 3 × 5, then the 3 × 1 from its 3 × 2 remnant in period 1. Buy the 4 × 7 in period 1 for the 4 × 5. This costs 25 + 28 = **53** and leaves 3 × 1 and 4 × 2, worth 11. The only cheaper two-sheet pair costs 52 and fails. The remaining area 53 − (9 + 20 + 3 + 10) = 11 bounds the tie-break from above.
- **Any $0<k<0.5$.** The 3 × 3 and 2 × 5 require at least $5+k$ width when placed side by side, or $8+k$ height if stacked. Neither fits on the 5 × 5. A third purchase is necessary. It costs at least 25 because no further sheet can be bought in period 0. Buying the 6 × 4, 4 × 7 and last 5 × 5 attains the lower bound of 24 + 28 + 25 = **77**. Stack the two period-1 parts in the 4 × 7. A height of $5+k+1+k<7$ permits both cuts, and the 3 × 1 can be trimmed from the 4 × 1 strip.

**What to check with a buyer.** If a supplier offers $(5+k)\times5$ in period 0 at the same unit rate, the reserved strip fits again and a two-purchase plan costs $53+5k$. Measure usable width after trims and kerf. Also distinguish the right to carry uncut stock from the right to carry offcuts.

AI derivation on the authors' 2019 manuscript, SHA-256 `27fc7b04e487557836925edfee85425d6b80e8ab7d236ae997b34562cd259309`. This is a stress test of an illustration. No factory purchase or material reduction is inferred.
