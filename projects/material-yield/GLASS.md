# R9 · A better glass-cutting score with the same number of plates

**The best one-hour scores improved on 27 of 30 batches and tied on three. Every batch kept the same plate count.** The entire improvement in the ROADEF/EURO 2018 Saint-Gobain final comes from wider strips left on the last plate. Seven of the added strips contain a listed defect.

| Final set | Parts | Improved batches | Plates at either time limit | Loss at 3 min (m²) | Loss at 1 hour (m²) |
|---|---:|---:|---:|---:|---:|
| B | 4,558 | 13 of 15 | 246 | 310.541844 | 284.194164 |
| X | 4,265 | 14 of 15 | 198 | 213.534445 | 193.654915 |
| Total | 8,823 | 27 of 30 | 444 | 524.076289 | 477.849079 |

These are [best published scores per instance and time limit](https://roadef.org/challenge/2018/en/finalResults.php). The winners may differ. We are comparing the reported outcomes across two time budgets, without estimating the effect of longer runtime on any particular solver.

## Recover the plate count without the layouts

The [objective, equation (1), pp. 6–7](https://roadef.org/challenge/2018/files/Challenge_ROADEF_EURO_SG_Description.pdf#page=6) credits only the full-height strip to the right of the last first-stage cut on the final plate. Plates are used in order. Let $A$ be the total ordered part area, $L$ the reported loss, $m$ the plate count and $r$ the final strip width. In millimetres,

$$
A+L=3210(6000m-r),\qquad 0\le r<6000.
$$

So $m=\lceil(A+L)/(3210\cdot6000)\rceil$. All 60 sums divide exactly by 3,210. For seven batches the part area alone precludes any further plate reduction. The area test alone cannot settle the other 23.

**B10.** The parts total 345,904,837 mm². The losses are 26,012,183 and 21,951,533 mm². Both require the twentieth plate. Its credited width grows from 4,138 to 5,403 mm. That adds the band from x = 597 to 1,862 mm on plate ID 19. Defect 53 begins at x = 1,842 mm and lies inside the band. This need not prevent reuse of smaller pieces.

The total score drop of 46.22721 m² (8.82%) equals 14,401 mm of added strip width times 3,210 mm. Without later reuse, the two sets of solutions consume the same gross area less the same finished parts. Combining strips from different batches into hypothetical whole plates would lose their individual dimensions, defects and order constraints.

## When could a wider strip replace a fresh plate?

Consider one replacement panel before expiry, with only the final strip available. Try each original item in isolation, retaining duplicate sizes as separate orders. Reset inventory for each test. The two-cut policy takes a panel from any corner, in either orientation, by a vertical cut followed by a horizontal cut if needed. Require a width of 100–3,500 mm, a height of at least 100 mm and any positive trim at least 20 mm. Reject contact with a mapped defect along the vertical cut or anywhere on the panel. This follow-up policy is a separate assumption.

| Batch | Individual tests | Fit on 3-minute strip | Fit on 1-hour strip | Extra fits | Bounds allowing more layouts |
|---|---:|---:|---:|---:|---:|
| B15 | 431 | 230 | 417 | 187 | 176–201 |
| X2 | 247 | 17 | 98 | 81 | 81–86 |
| X9 | 233 | 10 | 188 | 178 | 170–216 |
| Other 27 | 7,912 | 7,912 | 7,912 | 0 | 0 |
| Total | 8,823 | 8,169 | 8,615 | 446 | 427–503 |

Whenever the smaller strip fails, the next fresh plate in that batch passes the same two-cut test. No existing fit was lost. For example, B15 item 0 measures 764 × 879 mm. It cannot fit in either orientation on 588 mm. On the 1,609 mm strip, use the lower left corner at (4,391, 0) mm on plate ID 23. The cut at x = 5,155 clears both defects. The next fresh plate, ID 24, could also supply it.

For any more permissive axis-aligned layout rule retaining these cuts, count a definite gain when the old strip is too small in both orientations and the new strip passes. A gain is impossible if the old strip already passes, the new strip is too small or the strips coincide. The bounds count possible switches to using a strip. The 446 are alternative one-panel scenarios, not a cumulative reduction in plates. If remnants expire before the order, neither policy gets this benefit.

## Reproduce

Download the official [B archive](https://roadef.org/challenge/2018/files/dataset_B.zip), [X archive](https://roadef.org/challenge/2018/files/dataset_X.zip) and [final results HTML](https://roadef.org/challenge/2018/en/finalResults.php). Run [`python3 projects/material-yield/glass.py dataset_B.zip dataset_X.zip finalResults.php`](glass.py). Repeat with [`replacements.py`](replacements.py) in place of `glass.py` for the follow-up table. The last input is the saved HTML source. The script checks both archive hashes, sums the parts, reconstructs each pair of losses and counts defect rectangles wholly inside each added band using zero-based plate IDs. The [official checker archive](https://roadef.org/challenge/2018/files/checker.zip) confirms the dimensions in `instances_checker/global_param.csv` and the area identity in its C++ source.

This AI-assisted accounting check accepts the contest feasibility results. It does not verify individual cutting layouts or record procurement. To test a purchase claim, match each residual to a subsequent order before expiry and record the replacement stock that would otherwise have been cut.
