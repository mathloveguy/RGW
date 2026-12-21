# Which additional observation narrows the relevant uncertainty most?

**Conditional calculation for one comparable seam.** If a defensible bound on local variation exists, the reduction in uncertainty from the next observation can be calculated before seeing the result. Changing the extraction plan can reverse which location is most useful. This is a mathematical illustration. No value of the bound has been validated at either mine.

## A decision that changes with the mine plan

Three exact observations on a line at positions 0, 4 and 10 all have zero residual from a **fixed** trend. The residual can change by at most one unit per unit distance. The two unsampled blocks at 2 and 7 therefore have intervals [−2,2] and [−3,3]. Choose one observation, with absolute error at most 0.5. The table reports widths of the feasible weighted mean and how much width the new observation must remove, even for the least informative admissible value.

| Shares of the two blocks | Prior width | Guaranteed reduction at 2 | Guaranteed reduction at 7 |
|---|---:|---:|---:|
| 50%, 50% | 5.0 | 1.5 | 2.5 |
| 80%, 20% | 4.4 | 2.4 | 1.0 |
| 10%, 90% | 5.8 | 0.3 | 4.5 |

At equal costs the larger gap is preferred with equal weights. The shorter gap wins when the first block supplies 80% of the target. This remains relevant if the target is **next year's** release-weighted tonnes and the life-of-mine shares differ.

## Derivation

Let $f$ be a real residual on a metric space with $|f(i)-f(j)|\le Ld(i,j)$. Existing observations constrain $a_j\le f(j)\le b_j$ at a nonempty finite set of sites. Use a common unit and basis. Define

$$
l_i=\max_j(a_j-Ld(i,j)),\qquad u_i=\min_j(b_j+Ld(i,j)).
$$

Every feasible value lies between them. At observed sites require $l_j\le u_j$. This is sufficient because each envelope is $L$-Lipschitz by the triangle inequality and satisfies all observed intervals. Thus they are feasible simultaneously at **all** targets as two extremal functions. For nonnegative weights $w_i$, the sharp width of $\sum_i w_i f(i)$ is $W=\sum_i w_i(u_i-l_i)$. A fixed known trend adds the same quantity at both endpoints.

Consider measuring at $x$ with absolute error at most $\eta$. A possible reading $y$ must lie in $[l_x-\eta,u_x+\eta]$. Every point of this interval is possible since convex combinations of the two envelopes attain each intermediate true value at $x$. Assume the measurement adds only the interval $[y-\eta,y+\eta]$. Set

$$
D_i=Ld(i,x)+\eta,\qquad A_i=u_i-D_i,\qquad B_i=l_i+D_i.
$$

The updated upper envelope is $\min(u_i,y+D_i)$ and the updated lower is $\max(l_i,y-D_i)$. Subtraction gives the exact **guaranteed** reduction

$$
G(x)=\min_{l_x-\eta\le y\le u_x+\eta}
\sum_i w_i\big[(A_i-y)_+ +(y-B_i)_+\big].
$$

Twice each bracket is $|y-A_i|+|y-B_i|+A_i-B_i$. Hence sort the two breakpoints per target, each with weight $w_i$, find a weighted median and clip it to the feasible interval. Substitution gives $G(x)$. After computing the old envelopes, the cost for one candidate is linear in the number of observations for its bounds plus $O(n\log n)$ for $n$ targets, assuming constant-time distances.

## Limits that matter in the field

* A small observed slope does not certify a bound between observations. On [0,2], two zeros at the ends admit a tent of height one at the centre under $L=1$. Plugging in the observed slope of zero would falsely assert certainty. Establish geological support, check held-out holes and stress plausible bounds. Without a defensible bound the guarantee has no empirical force.
* Keep geological domains, compatible strata, measurement support and gas basis explicit. A fault, changing recovery, an updated trend or a shared calibration constraint can invalidate the model or change sharpness. A methane or CO₂e total requires appropriate nonnegative weights and justified conversion factors. Raw gas content and unknown composition do not determine it.
* Separate gains can overlap. Take two unit-weight targets each a unit from a zero anchor and 0.1 apart, $L=1$, exact measurements. The prior width is four. Either site alone guarantees 3.8, while both together give four. Recompute after each result. For an entire borehole crossing several strata, summing separate guaranteed reductions across strata is justified as an exact guarantee only when the respective worst cases are jointly attainable.
* An uncertainty bound is a decision aid. The calculation gives no stopping threshold, no claim of statutory sufficiency and no estimated abatement.

Run `python3 placement.py` in this directory to reproduce the three examples with [the standard-library implementation](placement.py). The script also checks the asymmetric case with observations 0 and 2 at positions 0 and 4. At position 2 the original interval [0,2] has width two. An error bound of 0.25 leaves at most 0.5. The algebra received a separate AI check. Independent field and expert review remain open.
