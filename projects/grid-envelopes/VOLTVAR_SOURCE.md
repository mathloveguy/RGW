# R19 · How much can one source setting recover?

With every inverter responding, **2,848.46 W of net export per home passes at one fixed source magnitude** on the IEEE European LV test day. At 2,848.47 W two permitted dispatches rule out *every* nonnegative fixed magnitude. At 230 V the corresponding [R17](VOLTVAR_DAY.md) bracket is 1,874.12–1,874.13 W.

The tight result uses a source of exactly 232.887788999994 V. A less sensitive comparison is **2,500 W throughout 232.5–234.5 V**, even if the common magnitude changes within that range each minute. This second result is a lower bound.

Use the [same synthetic model and archive](VOLTVAR_DAY.md#model-and-thresholds) at all 1,440 minutes. The actual source magnitude changes, the 230 V normalization, droop knees, 207–253 V band, transformer impedance and 3,629.17 W active rating stay fixed. Each of 55 outputs independently ranges from zero to its load plus the net allowance, capped by the rating. Reactive control remains active at zero output. Only the source is adjusted. There is no model of regulator steps, response times, availability, thermal limits or equipment tolerances.

## The two conflicting demands

At a given limit, run all A homes and the listed extra homes at their allowed maxima. Set one other home's gross output as shown and leave the remaining homes at zero. Numbers are the archive's LOAD identifiers. The table shows approximate voltages from a separate AI power flow at the fixed source.

| Minute | Extra homes at maximum | Partial home | Position | At 2,848.46 W | At 2,848.47 W |
|---|---|---|---|---:|---:|
| 568 · 09:28 | 18, 19, 24, 33 | 27 at 1,424.83 W | 639B | 207.000018 V | 206.999993 V |
| 620 · 10:20 | 10, 11, 23, 35, 36, 37 | 15 at 3,113.23 W | 906A | 252.999963 V | 253.000027 V |

These point values explain the conflict. The exclusion below allows nonmonotone responses and multiple solution branches. For a larger cap, keep the two 2,848.47 W dispatches unchanged. Both remain admissible.

## Lower bounds

Use the [integer support checks](VOLTVAR_GLOBAL.md) and [loaded currents](VOLTVAR_DAY.md#verification). Let $e$ be one in every real coordinate and zero in every imaginary coordinate, $B$ the port matrix, $A$ the observation matrix and $d$ the source magnitude divided by 230 minus one. Store $y=Bj$ at the ports. Build the local voltage-current hulls in physical normalized coordinates $e+de+y$, then subtract $(1+d)e$ from voltage. Shift each observation constraint by its source term. The self-map and uniqueness tests apply in $y$ on the enclosed high-voltage branch.

* At minute 568 split the real coordinate of LOAD43 into four closed intervals at grid approximations to 243, 246 and 249 V. Also bound differences from that port before excluding low-voltage violations. The intervals cover the original domain, including shared endpoints.
* For a continuous source interval, build the local hulls once over its full translated span. For fixed dual multipliers the bound is a sum of maxima of affine functions of the *same* $d$ plus affine terms. Evaluate the complete sum at both ends. Convexity bounds all intermediate values. The local radius and angle bounds already include all intermediate sources. If a numerical proposal fails, the checker can subdivide the source range and restrict the inherited solution box on both closed halves. Minute 429 required this step.

## Why no fixed magnitude works at the next cent

Assume a solution meets the band everywhere. In normalized units every port has magnitude at least 0.9. With $H=15{,}000$ VA, load $L_i$, output $P_i$, rating $E$ and $h=\sqrt{39}/19$, this gives

$$
J_i=\frac{\sqrt{(P_i-L_i)^2+(hL_i+22E/45)^2}}{0.9H},
\qquad |j_i|\le J_i,\qquad R_i=\sum_k |B_{ik}|J_k.
$$

Here $B_{ik}$ is a complex coefficient in the phase-rotated equations. Thus $|z_i-(1+d)|\le R_i$. A nonnegative source must satisfy $0.9-\min R_i\le 1+d\le1.1+\min R_i$. Outward bounds verify positive real parts throughout the remaining region.

For minute 568 retain the part at or below the fixed source and for minute 620 the part at or above it. Each initial box contains every compliant root for that side. In $x=z-e$ coordinates intersect with the circular voltage band and an outer image of the equations. For observation matrix $C$ and any multiplier $M$, the image of interest is

$$
de+Cj+M(de+Bj-x).
$$

The last term vanishes at a root. Bound the source term once by its endpoint values and the rest by local hull support. Use both signs and round real upper square roots upward. When necessary bisect the source interval, giving each half the parent enclosure. All intervals are rejected by integer inequalities.

| Minute | Rejected intervals | Image evaluations | Maximum depth |
|---:|---:|---:|---:|
| 568 | 16 | 109 | 15 |
| 620 | 11 | 70 | 10 |

A separate AI check reproduced the point values from the independent network parser. It identified an upper square root rounded down in the initial exclusion code. With upward rounding both exclusions passed again with the counts above.

On 22 December 2026 a fresh run of each full-day command below matched all 1,440 earlier rows after sorting by minute. Both runs reached their largest reported contraction bound at minute 566, 0.779331 at the fixed source and 0.755384 over the interval. This checks repeatability of the same proof code.

## Reproduce

Use the [IEEE v2 archive](EUROPEAN.md#reproduce), [dependencies](VOLTVAR_GLOBAL.md#reproduce) and its path in IEEE. The first command runs the two exclusions and the critical passing minutes. The other two check all minutes for the fixed source and the source interval. Use --start and --end for inclusive minute ranges, or --mode exclusion for the upper bound alone.

~~~sh
python3 projects/grid-envelopes/voltvar_source.py "$IEEE"
python3 projects/grid-envelopes/voltvar_source.py "$IEEE" --mode day
python3 projects/grid-envelopes/voltvar_source.py "$IEEE" --mode range
~~~

[Source](voltvar_source.py) · [Variable inverter response](VOLTVAR_RESPONSE.md). The decimal precision separates mathematical cases. Field performance, adoption and emissions effects are unknown.
