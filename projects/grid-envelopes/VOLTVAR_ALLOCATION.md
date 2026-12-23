# R18 · Can 50 of 55 customers keep a 3 kW export limit?

**Yes on the [IEEE benchmark day](VOLTVAR_DAY.md). Five customers must accept lower limits.** Under the same 3 kW ceiling, one fixed allocation also maximizes the sum of the 55 limits to within 0.01 W. At the critical minute, even allowing increases elsewhere cannot recover all the export capacity offered by the unsafe allocation.

This is a voltage calculation with perfect knowledge of the 1,440 demand snapshots. Every customer may independently use any part of the allowed generation. A zero export limit permits generation up to local demand. The assumed reactive response remains available at every home. No fairness weights, forecasts, line ratings or switching costs enter the objective.

## Fixed allocation over the day

Use one-based load numbers. Give **LOAD25, 29, 30 and 31 zero net export**, **LOAD34 865.66 W**, and the other 50 homes 3,000 W. This preserves **150,865.66 W** of the original 165,000 W sum. A safe uniform 1,874.12 W preserves 103,076.60 W. The additional 47,789.06 W in written limits comes with highly unequal access.

The [day calculation](VOLTVAR_DAY.md) proves all 1,435 other minutes safe at 3 kW, which covers every smaller box. The [allocation calculation](voltvar_allocation.py) checks the five exceptions individually. If changing limits at each minute is allowed, the minimum number of homes needing a lower limit is as follows.

| Time | Minimum | Example with only these homes set to zero |
|---|---:|---|
| 09:27 | 2 | 29, 31 |
| 09:28 | 5 | 25, 29, 30, 31, 34 |
| 10:20 | 2 | 52, 55 |
| 10:21 | 1 | 55 |
| 10:22 | 1 | 55 |

The examples need no interpolation. Lowering 865.66 W to zero at 09:28 gives a subset of the certified fixed box.

## Protecting each home's minimum

What if no one can receive less than the largest safe uniform limit on a 0.01 W grid? Under the same 3,000 W ceiling, **33 homes can keep 3,000 W and the day total can reach 140,232.60 W**. Both are optimal. Compare the written allowances, which need not all be usable at the same minute.

| Policy | Minimum (W) | Homes at 3 kW | Sum (W) |
|---|---:|---:|---:|
| Uniform | 1,874.12 | 0 | 103,076.60 |
| Maximum total preserving the uniform minimum | 1,874.12 | 33 | 140,232.60 |
| Maximum total without that minimum | 0 | 50 | 150,865.66 |

Set **LOAD18 to 1,876.08 W**. Set every A home except LOAD48, and also LOAD33, to 1,874.12 W. All other homes get 3,000 W. This adds 37,156 W over uniform limits and costs 10,633.06 W relative to unrestricted allocation. The [checker](voltvar_floor.py) verifies all five exceptional minutes. At 09:28 it splits the possible gross generation at LOAD19 into three closed intervals meeting at 643 W and 647 W. Near 645 W the inverter reaches a bend in its response. The 55 independent outputs remain continuous within each box.

**Why one more centiwatt fails.** Consider the 22 homes below 3 kW in this design. At 09:28 each can physically use the minimum plus at least 1.97 W. LOAD48 is already rating-limited. If any design gives these 22 at least 1.97 W in aggregate above their minima, they can use exactly 1.97 W extra between them. Use their minimum plus that increment, LOAD48 at rating, LOAD19 at 645.02 W gross and every other home at zero generation. This dispatch needs no extra access at LOAD19.

Split the extra at LOAD18 into [0, 1.93] and [1.93, 1.97] W. Within either interval the possible vectors of increments are convex combinations of the endpoint vectors that give the remainder to one other home. This gives 42 and 22 distinct vectors. At **fixed voltages** the currents are affine in these increments. With common equality multipliers and a common voltage box, a linear bound on all the endpoint images thus covers every mixture. This argument does not require the solved voltages to be affine.

Start inside the certified 3 kW branch. Intersect the box with the union's coordinate bounds and recompute the chord needed to reach 207 V at 639B. The largest chord excesses after one contraction are −20,650 and −324 in units of $10^{-13}$ per unit. Both regions therefore fail. The checker also re-evaluates each chord bound using Python integers. A separate network reconstruction putting the entire 1.97 W on LOAD18 gives 206.999999947 V. Consequently each of the 22 must be below 3 kW and their total increment must be below 1.97 W. The construction gives them 1.96 W.

## What can actually fit at 09:28?

A written allowance can exceed what an inverter can export after supplying demand. Let $E=3{,}629.17$ W be the active-power rating, $L_i$ demand and $C_i$ the nonnegative net limit. Use $U_i=\min(E,L_i+C_i)$ as the maximum generation. Count $\sum_i (U_i-L_i)_+$ as the sum of usable positive export limits. Two loads exceed $E$. They contribute zero, and their mandatory imports are excluded. The sum excludes losses and does not measure energy.

| Limits at 09:28 | Sum of usable positive export limits | Voltage check |
|---|---:|---|
| All 3,000 W | 144,949.53 W | Fails |
| All 1,874.12 W | 94,549.66 W | Passes |
| Preserve 1,874.12 W as a minimum | **121,216.96 W** | Passes, optimal to 0.01 W with that minimum and a 3 kW ceiling |
| Five changes above | **130,815.19 W** | Passes, optimal to 0.01 W under 3 kW |
| All $E$ | 164,724.01 W | Fails |
| Allow increases up to $E$ | **142,698.52 W** | Passes, optimal to 0.01 W at this minute |

The minimum-access plan gives all 33 other homes the ceiling and the 22 can use their entire increment. Its aggregate bound therefore also proves the usable optimum. For the last row give LOAD22, 25, 29, 30, 31 and 34 zero, LOAD20 **2,366.70 W**, and all other homes $E$. This makes **2,251.01 W** less usable than the unsafe 3 kW offer. The raised limits have only been tested at 09:28. The [earlier three-customer example](ALLOCATION.md) allowed full reallocation on a different circuit.

## Why no other allocation closes the gap

Write $U_i^0$ for maximum generation at a common ceiling $C^0$. For $0\le C_i\le C^0$, the reduction in usable exports at home $i$ is exactly $U_i^0-U_i$. It cannot exceed $C^0-C_i$ since minimum with $E$ is 1-Lipschitz.

**Necessary condition.** Test one adversarial use that exists for every candidate allocation. All A homes and two C homes, LOAD18 and LOAD33, generate at their allowed maxima. Other homes generate zero. A secure allocation needs at least 207 V at 639B. On selected homes allow output anywhere in $[\min(L_i,U_i^0),U_i^0]$. Count only the reduction from $U_i^0$ there. This relaxes the design problem since the other homes' reductions can only increase total loss. With an extended ceiling, the script also verifies that the solutions under 3 kW belong to the same high-voltage branch.

Assume the entire loss is at most the amount in the third column below. Even the relaxed problem contradicts that assumption. The last column is a bound **under the assumption**, used only to derive the contradiction.

| Minute and selected load | Ceiling (W) | Assumed maximum loss (W) | Last conditional lower bound (W), rounded down |
|---|---:|---:|---:|
| 568, 639B | 3,000 | 14,134.33 | 14,134.333045 |
| 568, 639B | 3,629.17 | 22,025.48 | 22,025.480566 |
| 567, 639B | 3,000 | 4,500 | 4,688.78 |
| 620, 899B | 3,000 | 4,300 | 4,435.31 |

Minute 567 uses all A plus 18, 19 and 33. Minute 620 uses all A plus 39, 42, 43 and 47. Even one completely stopped exporter can lose at most 3,000 W. The last two bounds rule out changing only one home. Four homes can lose at most 12,000 W, so at least five must change at 09:28. The other two lower bounds on the count follow from [explicit violations](VOLTVAR_DAY.md). At 09:28 the loss under the fixed allocation equals its written reduction of 14,134.34 W. Any fixed plan must pass that minute. This proves both the aggregate bound and the count over the whole day. The two displayed optima are exact for 0.01 W increments.

**Integer check.** Follow the [voltage-current construction](VOLTVAR_GLOBAL.md). Add one coordinate $s_i$ to each local vertex, equal to its selected power reduction divided by 15,000 W, rounded down. Power enters affinely. At an output between endpoints the convex combination therefore underestimates its reduction too. Let $b$ be the assumed loss budget in these units, rounded up. A chord on the current imaginary interval gives $pj\ge d$ as a necessary condition for reaching 207 V. For any $\gamma,\beta\ge0$ and row $\lambda$, and with $\alpha=0$ or $1$,

$$
cj-\alpha\sum_i s_i \ \le\
\beta b-\gamma d +\sum_i\max_{\rm local}
\{(c+\gamma p+\lambda B)_i j_i-\lambda_i x_i-(\alpha+\beta)s_i\}.
$$

Use $c=0,\alpha=1,\beta=0$ to bound the minimum reduction. With $\alpha=0$, the two signs of each row of $B$ bound the port box under both conditions. Intersect, update the chord and repeat. The [code](voltvar_allocation.py) uses Python integers for this bound with the same grid and vertex padding as the day check. Before division by $S^2$, the coefficient $Sc+\gamma p+\lambda B$ has radius $2S+3\gamma+\sum|\lambda|$ in scaled units. HiGHS proposes multipliers. The verifier evaluates every bound independently of the reported LP objective.

**Sufficiency** uses the full independent 55-dimensional ranges and all 2,718 voltage positions. For very narrow boxes it also tries an adjoint at a candidate dispatch and reuses earlier multipliers. Each inequality is rechecked on the current vertices.

## Reproduce

Use the [day inputs and dependencies](VOLTVAR_DAY.md#reproduce). The first command checks the remaining one-minute cases. The second verifies unrestricted allocation (`--mode necessary` or `--mode solutions` selects one half). The third verifies the minimum-access plan.

~~~sh
python3 projects/grid-envelopes/voltvar_day.py "$IEEE" --mode 1
python3 projects/grid-envelopes/voltvar_allocation.py "$IEEE"
python3 projects/grid-envelopes/voltvar_floor.py "$IEEE"
~~~

A separate AI review replayed the two unrestricted loss and feasibility checks at minute 568. It recomputed 29 sampled dual bounds with separate integer arithmetic. An independent power flow put 639B at 207.00000138 V and 207.00000123 V for the two designs on the selected dispatch. Restoring 0.01 W to LOAD34 in the first or LOAD20 in the second pushed each below 207 V. This local check supplements the global bounds. No field implementation, customer consent, welfare ranking or change in emissions has been demonstrated. A useful next comparison would repeat the allocation with [reactive support unavailable at idle](VOLTVAR_RESPONSE.md).
