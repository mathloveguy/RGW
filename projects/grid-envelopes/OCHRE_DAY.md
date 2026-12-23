# R21 · Which minute limits mixed heat-pump demand?

**09:28 sets the limit in all five tests.** On the IEEE day, total demand peaks at 57,358 W at 09:26. Two minutes later total demand is down to 48,070 W, but phase B has risen from 33,698 to 35,822 W. Under the 1.52 multiplier used for the [placement experiment](OCHRE_SINGLE.md), ordinary demand alone on B can bring 639B to **0.936279922033 pu** at 09:28.

For pumps that **add** demand while preserving the original household loads, see the [per-home allowance and five-minute comparison](OCHRE_ADDITIONAL.md).

## Whole-day comparison

Scale each customer's original real power at **each minute** by the same multiplier. Let each customer independently use any nonnegative combination of ordinary and pump demand up to that minute's scaled allowance at nominal voltage. The [electrical assumptions](OCHRE_FEEDER.md#controlled-comparison) stay fixed, including the 1.05 pu source and 0.95–1.10 pu band. Ordinary demand is constant power at 0.95 lagging power factor. The pump uses 0.84 lagging power factor. There is no shared pump cap in this table.

| Demand allowed | Passes at all 1,440 minutes | Fails at 09:28 | 639B at failure (pu) |
|---|---:|---:|---:|
| Ordinary only | 1.353975 | 1.353976 | 0.949999957260 |
| Ordinary and labeled pump | **1.308023** | **1.308024** | **0.949999927909** |
| Ordinary and nominal pump | 1.268471 | 1.268472 | 0.949999939337 |
| Ordinary and swapped pump | 1.347956 | 1.347957 | 0.949999988009 |
| Swapped pump only | 1.560370 | 1.560371 | 0.949999954751 |

With arbitrary mixtures, exchanging the two voltage-response curves raises the apparent multiplier by **3.05%**. Omitting voltage dependence lowers it by **3.02%**. When only pumps are allowed the swapped model overstates the multiplier by **19.29%**. The labeled and nominal limits apply to the pump-only case as well, since their failing dispatches use only pumps.

### Recreate the failing dispatches

Run the named customers at the full scaled profile. Leave all unmentioned customers off.

- **Ordinary only** uses all phase B homes.
- **Labeled and nominal** use pumps on all A and B homes.
- **Swapped mixture** uses pumps at LOAD1, 2, 3, 6, 7, 10, 11, 13 and 15, and ordinary loads at the remaining B homes.
- **Swapped pumps only** uses all B homes plus LOAD1 and LOAD3.

Each upper point is separated from 0.95 by an integer voltage enclosure. The table reports a second calculation to twelve decimal places. The two bounds leave one part in a million of multiplier unresolved.

## Shared pump cap at a fixed multiplier

Fix the multiplier at **1.35**, between the labeled and ordinary-only limits. This leaves some room for pumps but makes their location material. Add a single constraint on the sum of nominal electrical watts used by pumps in any minute, keeping all individual budgets in force. This is a simultaneous demand cap. A watt of pump demand can displace an ordinary watt.

| Pump response | Every split passes through | A split fails at | 639B at failure (pu) |
|---|---:|---:|---:|
| Labeled | **874.0 W** | 874.1 W | 0.949999981101 |
| Nominal | 1,572.8 W | 1,572.9 W | 0.949999987954 |
| Swapped | 4,361.3 W | 4,361.4 W | 0.949999999235 |

**The nominal model changes from conservative to optimistic.** It understates the uniform multiplier by 3.02% with unrestricted mixtures, yet overstates the shared allowance at 1.35 by about 80%. Using the swapped curves overstates this allowance by a factor of 4.99. The percentages depend on the chosen stress level. At the original 1.52, no pump cap can repair the ordinary-only failure.

At 09:28, fill phase B with ordinary demand and leave the other phases off. Apply these changes to that pattern.

| Response | Pump draw at the failing split |
|---|---|
| Labeled | On A, run LOAD29 at 498.15 W, LOAD31 at 260.55 W, LOAD30 at 63 W and LOAD25 at 52.4 W. |
| Nominal | At LOAD35 replace 1,572.9 W of ordinary demand. |
| Swapped | On B replace 59.40 W at LOAD2, 533.25 W at LOAD6, 74.25 W at LOAD7, 66.15 W at LOAD11 and 3,628.35 W at LOAD10. |

The [shared-cap checker](ochre_cap.py) extends the [09:26 proof](OCHRE_POOL.md#proof-of-the-pass-bounds). For each possible low-voltage minimum, the adjoint bounds identify which ordinary draws must reach their worse endpoint. With any remaining ordinary draws free, write $b_i=f_i(L_i-h_i)$ with $0\le f_i\le1$. For fixed voltages and fractions the support expression is affine in pump powers. For a fixed pump allocation it is affine in each fraction. Bound it using the vertices of the enclosing pump simplex and both endpoints of each free fraction. Only 639B remains.

For the remaining pump budget $R$, count a site as a receiver only if the ordinary endpoint has been fixed, the pump draw can rise until the local cap, and its derivative on half the squared voltage is strictly negative. The receiver capacities sum to at least $R$, so any minimizer spends all $R$. Use strict transfer derivatives on the same domain.

- A site must be empty if receivers that strictly improve on it have combined capacity at least $R$. Otherwise one such receiver has room for a transfer.
- A receiver must be full if the sites it cannot strictly improve on, including itself, have combined capacity at most $R$. If it has room, a less favorable site must hold positive demand.

After fixing full draws, subtract them from the remaining budget. The labeled check fixes LOAD29 and LOAD31 at their caps. Only the split between LOAD25 and LOAD30 remains. The nominal case reduces to LOAD35. In the swapped case, two rounds reduce 55 pump sites to five, three full. One final interval covers the split between LOAD10 and LOAD11. Every minute other than 09:28 passes even with unrestricted mixtures at **1.354** in each model, by the stronger test below.

## Verification

[The checker](ochre_day.py) reads 79,200 profile values. To cover a block of minutes, take the highest allowance of each customer in that block, even if those maxima occurred at different times. This enlarges the allowed load set. A pass covers every minute in the block. Split inconclusive blocks until the [conditional voltage proof](OCHRE_FEEDER.md#how-to-verify-the-ranges) can check the individual minutes. No averaging is used. Verify complete, nonoverlapping coverage of all minute indices. The independent customer triangles have vertices $(0,0),(L_i,0),(0,L_i)$ in ordinary and pump demand. The single-component cases use just the allowed edge.

The checker uses the stated pass multiplier at 09:28 and at least 1.354 everywhere else. It covers the ordinary, labeled, nominal, swapped and pump-only swapped cases in 56, 56, 56, 64 and 65 blocks respectively. The largest contraction bound is 0.276672.

For each pass, verify existence on the branch connected to zero, a contraction bound and both voltage limits on all 2,718 bus phases. At 09:28 the labeled case needs nine conditional checks and two subdivisions. A separate CSV reader compares all profile values and time labels. A complex iteration at 40 digits checks the lower and upper dispatches and the 1.52 ordinary failure, using floating-point network inputs.

From the repository root use the [pinned IEEE v2 archive and dependencies](VOLTVAR_GLOBAL.md#reproduce) plus mpmath.

~~~sh
python3 projects/grid-envelopes/ochre_day.py "$IEEE" --crosscheck --verbose
python3 projects/grid-envelopes/ochre_cap.py "$IEEE" --crosscheck
~~~

The verbose rows report model, inclusive first and last minute numbers, contraction bound, initial low and high candidates, checks and subdivisions. Use `--points-only` on the first command to replay its 11 dispatches. The second checks the three pump caps at 09:28 and repeats the three failures using the separate solver. Both commands are needed for the full-day pump-cap claim.

These are AI-checked electrical stress tests on one public benchmark day. They allow dispatch to change independently every minute and do not model heating service, cycling or thermal storage. No field capacity or emissions impact was measured.
