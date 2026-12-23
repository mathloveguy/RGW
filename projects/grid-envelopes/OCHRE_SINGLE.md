# R21 · Can one heat pump change the feeder decision?

**Yes.** With one heat pump at an unknown customer, **1,342.4 W** of nominal electrical draw passes at every location. At **1,342.5 W** LOAD31 can violate the lower voltage limit. Ignoring the pump's voltage response moves the apparent allowance to **2,392.3 W** and the critical location to LOAD35. Exchanging the real and reactive coefficients misses every violating location in this test.

These are mathematical limits for one deliberately stressed minute. Keep the [IEEE European LV feeder](EUROPEAN.md) at 09:26, source 1.05 pu, nominal phase voltage 416/√3 V and band 0.95–1.10 pu. Give each of the 55 homes a budget of 1.52 times its original real demand at rated voltage. The original profile sums to 57,358 W. Ordinary demand uses the IEEE constant-power, 0.95 lagging model. The [heat-pump model](OCHRE_FEEDER.md#controlled-comparison) uses the same real watts at rated voltage and 0.84 lagging power factor under all three mappings. A pump replaces part of the allowance at one home. These limits do not specify heating output or a safe field rating.

[Sharing the allowance](OCHRE_POOL.md) reduces the labeled limit to 1,340.3 W. The [full day](OCHRE_DAY.md) has a different binding minute.

## Independent appliance demand

Allow the pump and ordinary demand to vary independently, with their sum at rated voltage within the home's budget. Limit only the pump's nominal draw. All other homes vary continuously within their own budgets.

| Pump mapping | Home | Passes through (W) | Fails at (W) |
|---|---:|---:|---:|
| Labeled | 31 | **1,342.4** | 1,342.5 |
| Labeled | 29 | 1,342.6 | 1,342.7 |
| Labeled | 48 | 2,484.0 | 2,484.1 |
| Labeled | 26 | 11,984.2 | 11,984.3 |
| Nominal | 35 | **2,392.3** | 2,392.4 |
| Nominal | 53 | 3,656.8 | 3,656.9 |
| Nominal | 26 | 3,758.6 | 3,758.7 |

Every unlisted location passes up to its full customer budget, including all 55 under the swapped mapping. For each failure set all B customers to their budgets and leave A and C idle, except for the listed pump. On phase B replace the listed number of ordinary watts by pump watts. On phase A run only the pump at that home. In all seven cases **639B falls below 0.95 pu**.

## Fixed proportions at LOAD29

Here a single control scales both components of LOAD29 together. At the full allowance of 15,915.92 W, let *a* be the share of real power used by the pump. Allow every other customer to vary independently. Use the labeled mapping.

| Test | Pass for all shares through | Failure for every share from |
|---|---:|---:|
| All continuous customer fractions | 66.4876% | 66.4877% |
| LOAD29 off or full, other 54 unrestricted | 85.5935% | 85.5936% |

Thus between **66.4877% and 85.5935%**, inclusive, every one of the 2⁵⁵ on/off combinations passes and partial use can still fail. The gaps of one part per million in the table remain unresolved. For the first row set LOAD29 to 37.8% of its allowance. For the second use 100%. In both cases set all B loads to full and the rest off.

For example, at a 75% pump share the minimum voltages for this pattern are as follows. The 40-digit calculations fall inside the integer enclosures.

| LOAD29 usage | Labeled 639B (pu) | Minimum over all bus phases (pu) |
|---|---:|---:|
| 0% | 0.9504893530–0.9504893545 | 0.950489353749 |
| 50% | **0.9496910943–0.9496910958** | **0.949691095041** |
| 100% | 0.9506689214–0.9506689230 | 0.950668922207 |

At 50% usage the nominal and swapped minima are 0.950966240761 and 0.951854386620. Both give the wrong decision for that point.

## How the continuous check works

[Local model](ochre_single.py) · [Derivative and placement checks](ochre_limits.py). The [earlier proof](OCHRE_FEEDER.md#how-to-verify-the-ranges) supplies the network matrix, polar enclosure, current rounding budget, existence and contraction on the branch connected to zero demand. All 2,718 bus phases are checked. There is no uniqueness claim outside the verified box.

1. In local voltage coordinates write $V=r e$ with unit direction $e$. For ordinary and pump real powers $b,h$ in common normalized units, the current is

   $$j=\frac{e}{r}\left[-b-hF_P(r)+i\left(\tau_b b+\tau_h hF_Q(r)\right)\right],\quad
   \tau_b=\sqrt{39}/19,\quad\tau_h=\sqrt{184}/21.$$

   Keep both laws at the same voltage. Current and its voltage derivative are affine in $(b,h)$. For a budget $L$ and independent pump cap $H\le L$, check vertices $(0,0),(L,0),(L-H,H),(0,H)$. For proportions, take each endpoint of total demand and each endpoint of the share interval. The integer support calculation checks linear inequalities on the resulting voltage-current enclosures.

2. To restrict a possible low-voltage minimum, let $B$ map currents to customer voltage changes and $D$ be the block diagonal derivative of current with respect to port voltage at fixed loads. For target voltage $(x,y)$ with network rows $A_x,A_y$, solve the adjoint equation

   $$w=xA_x+yA_y+wDB.$$

   The derivative of the target's squared magnitude divided by two with respect to a power control $p$ is $w\,\partial_p j$ with voltage held fixed in the partial derivative. This follows by differentiating the network equation. The contraction check makes $I-BD$ nonsingular, hence also $I-DB$. Integer interval arithmetic verifies that the adjoint map sends its proposed box into itself, including the one-unit network coefficient error. Existence within that box and uniqueness enclose the true derivative.

3. For every remaining low-voltage target, fix an ordinary load only if the derivative has the same strict sign throughout the box for all those targets. Move it to the worse endpoint, contract the voltage bounds and repeat. For the 66.4876% test, the first step fixes 37 customers, the next 17. Only 639B still needs checking. At fixed total power, replacing ordinary draw with pump draw lowers that voltage in the remaining region. For the independent cap tests the ordinary component at the selected home goes to its highest allowed value on B and to zero on A.

4. Test any remaining scalar interval by projecting onto a voltage direction near its center. Bisect only if the integer upper bound still admits a violation. The tight proportional test closes in 25 intervals. For the two proportional failure ranges, enclose the low point at the lower share and verify the negative replacement derivative over the full interval up to 100% for that same dispatch.

## Reproduce

Use the [v2 archive and dependencies](VOLTVAR_GLOBAL.md#reproduce) and mpmath. From the repository root run

~~~sh
python3 projects/grid-envelopes/ochre_limits.py "$IEEE" --crosscheck
python3 projects/grid-envelopes/ochre_derivatives.py "$IEEE"
~~~

Use `--mode shares` or `--mode placement` for one part. The script checks the specified pass and failure brackets. A solver failure or unresolved interval stops the run. The second calculation uses [a different network parser](eu_replay.py) and [complex iteration](eu_measured.py) for 14 point comparisons. A [separate numerical check](ochre_derivatives.py) rebuilt the primal Jacobian from that parser and verified 3,740 adjoint components inside the intervals across the seven cap cases and the tight proportional case.

AI checks on 22 December 2026. The comparisons hold equipment states fixed. The [dwelling runs](../grid-computation/oss-audits/OCHRE_VOLTAGE.md) examine actual software behavior. No field implementation or emissions effect was measured.
