# R21 · A shared heat-pump allowance

**Checking every single location misses a violation.** Put 671 W of rated electrical demand at LOAD29 and another 671 W at LOAD31. Keep ordinary demand at its allowance on phase B and at zero elsewhere. Bus 639B falls to 0.949999449832 pu. All **55 single-home placements** pass even at 1,342.4 W. The difference is small and establishes a mathematical limitation of the placement test.

Use the [same 09:26 experiment](OCHRE_SINGLE.md). Each customer has a nominal real-power budget $L_i$ of 1.52 times its IEEE profile. Allow ordinary draw $b_i$ and pump draw $h_i$ at **every** customer, with $b_i,h_i\ge0$, $b_i+h_i\le L_i$ and $\sum_i h_i\le T$. The voltage band is 0.95–1.10 pu. Every pass covers all 2,718 bus phases and the continuous set of allocations.

| Pump response | Passes through $T$ | First tested failure | Dispatch at failure |
|---|---:|---:|---|
| Labeled | **1,340.3 W** | **1,340.4 W** | 670.2 W at each of LOAD29 and LOAD31 |
| Nominal | 2,392.3 W | 2,392.4 W | LOAD35 alone |
| Swapped | Full local budgets | No failure | Every mixture passes |

At the labeled failure, 639B is in [0.94999998865, 0.94999999015] pu. A separate 40-digit calculation gives 0.949999989399 pu. Use the same ordinary dispatch as above. For the nominal failure replace that amount of ordinary demand at LOAD35, on phase B. At both thresholds the unresolved interval is 0.1 W. The swapped result permits a total nominal budget of 87,184.16 W at this minute.

**Scope.** These are static stress tests with fixed electrical laws. The split changes the labeled allowance by about 2 W. Omitting the voltage response changes it by about 1,052 W. The [whole-day test](OCHRE_DAY.md) rules out using the 1.52 multiplier throughout the day, even without pumps.

## Proof of the pass bounds

[Checker](ochre_pool.py) · [Local current bounds](ochre_single.py) · [Adjoint derivation](OCHRE_SINGLE.md#how-the-continuous-check-works)

1. Start with independent local polygons, replacing the shared cap by $h_i\le T$ separately. Verify existence and contraction on the zero-connected branch. No high-voltage candidates remain for the labeled or nominal cap. For all unresolved low-voltage targets, fix an ordinary draw only when its derivative has a common strict sign. This fixes 34, then 19, then 2 more controls in each case. For fixed $h$, the worst remaining ordinary draw is $L_i-h_i$ on B and zero on A and C.
2. Restore the shared cap. At **fixed voltages**, currents are affine in $h$. To bound a linear expression in voltage and current, use the same network equality multiplier at zero and each vertex $T e_i$ of the enclosing simplex, then take the largest upper bound. The same affine expression is bounded throughout their convex hull. Vertices beyond a local budget may extrapolate $b_i$ below zero. The current rounding guard uses absolute coefficients there. No power flow or feasibility at these artificial vertices is assumed. Only 639B still needs checking.
3. Let $G=|V_{639B}|^2/2$. For each site let $a_i$ be the direct current change for a unit of pump demand, subtracting the ordinary change on B. With the [adjoint](ochre_limits.py) $w$, the derivative is $w_i a_i$. LOAD29 in the labeled case and LOAD35 in the nominal case can each accept the whole cap. Their derivatives are strictly negative throughout the corresponding reduced domains. A minimum therefore uses the whole cap. For a transfer from $j$ to this receiver $i$, test the sign of

   $$w_i a_i-w_j a_j=(w_i-w_j)a_i+w_j(a_i-a_j).$$

   Either separate bounds or a strict negative upper bound using the right-hand side eliminates $j$. For the latter, apply the adjoint equation to the **difference** of the network columns, allowing two units of matrix error. Keep the same $w_j$ at both terms in the last difference. The current support includes 128 units per component at scale $10^{13}$, covering the [rounding terms](OCHRE_FEEDER.md#how-to-verify-the-ranges) before support-kernel rescaling.
4. In the labeled run the first reductions leave LOAD25, 29, 30 and 31. Tightening with the equality $\sum h_i=T$ leaves only 29 and 31. Bisect the possible LOAD29 interval, keeping LOAD31 equal to the remainder. The common-multiplier bound at the two endpoints of each interval covers every intermediate allocation. Eight intervals suffice. The nominal run reduces to LOAD35 directly.
5. For the swapped mapping check the full independent local triangles with [conditional voltage bounds](VOLTVAR_DAY.md). This excludes 443 low-voltage candidates in 21 checks. No upper candidates or subdivisions remain.

## Reproduce

Use the [IEEE v2 archive, Python packages and C++ compiler](VOLTVAR_GLOBAL.md#reproduce) plus mpmath. From the repository root run

~~~sh
python3 projects/grid-envelopes/ochre_pool.py "$IEEE" --crosscheck
python3 projects/grid-envelopes/ochre_derivatives.py "$IEEE"
~~~

The point comparisons use [another network reader](eu_replay.py) and [complex iteration](eu_measured.py). A separate [primal derivative calculation](ochre_derivatives.py) checked 5,961 labeled and 5,940 nominal transfer bounds at feasible draws on the reduced faces. This numerical check tests the interval implementation. The number of intervals and reductions describes the recorded run. Failure to close a proof raises an error. AI checks on 22 December 2026. No expert review, field rating or measured climate effect.
