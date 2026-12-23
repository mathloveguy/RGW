# When every on/off export pattern passes but partial use fails

On the [IEEE European LV feeder](https://ieee-pes-data-sharing.org/datasets/detail/4e38bf3e-d4b3-480c-83e4-167b7bf5dece) at a modeled 230 V source, **all $2^{55}$ on/off dispatches pass at 3,629.18 W per home. One partial dispatch exceeds 253 V.** The two first-failure thresholds differ by 0.67–0.69 W per home. This small gap makes a useful software test.

| Customer choice | Every nameplate from zero through | Violating nameplate | Enclosure of 906A in that violation |
|---|---:|---:|---:|
| Any fraction from 0 to 1 | 3,629.17 W | 3,629.18 W | 253.00004153–253.00004158 V |
| Either 0 or 1 | 3,629.85 W | 3,629.86 W | 253.00004482–253.00004488 V |

Both checks cover all 2,718 bus-phases on the high-voltage solution in the certified box. They bound the largest safe interval **starting at zero**. No monotonicity with nameplate is assumed. Uniqueness of the maximizing dispatch and possible separate safe intervals above the first failure remain open.

For household demand and a fixed fleet, use the [day study](VOLTVAR_DAY.md).

## What changes the answer

Use the [earlier test](VOLTVAR_230.md) with no household demand, a fixed 207–253 V band and identical inverters. All stay connected and regulate reactive power even when real output is zero. LOAD numbers are one-based.

* Turn on all 21 A homes and LOAD35, 36 and 37 on B. Leave all other homes idle except LOAD23, which exports **58.601%** of its allowance. At 3,629.18 W, LOAD44 reaches 225.3999965–225.3999966 V, almost exactly where its capacitive response switches off. Bus 906A breaches the ceiling.
* For the binary failure, replace partial LOAD23 by full LOAD10 at 3,629.86 W. The previous search tested this corner but left other corners open.

## How to check the bound

[Python driver](voltvar_global.py) · [integer support calculation](voltvar_support.cpp) · [source model](EU_PROOF.md)

Rotate each bus voltage into the local phase and divide by 230 V. Write $z_i=1+x_i=r_i e_i$ at the 55 customer ports. Let $A$ be the full rotated common-path impedance matrix multiplied by the tested nameplate $E$ and divided by $230^2$. Let $B$ select its customer rows. With common size multiplier $s\in[0,1]$ and fractions $f_i$,

$$
j_i=s(f_i+\mathrm i q(r_i))e_i/r_i,\qquad x=Bj,\qquad z_{\rm all}=1+Aj.
$$

Signed absorption $q$ is zero from 0.98 to 1.02 pu. Its two ramps have slope $220/27$ and saturate at $\pm22/45$ below 0.92 and above 1.08. This is a synthetic control curve.

**Preserve voltage and current together.** On a single ramp or flat segment, $(x_i,j_i)$ is affine in $(r,1/r)$ for fixed direction and usage. On $[a,b]$, enclose the reciprocal graph by its endpoints and the intersection of their tangents $(2ab/(a+b),2/(a+b))$. For the direction arc from unit vector $p$ to $v$, use the endpoints and $2(p+v)/|p+v|^2$. Take products of these vertices and both usage endpoints, splitting at every droop knee. Separate affinity puts every actual local pair in this convex hull. This keeps the correlation lost in the [slab calculation](VOLTVAR_230.md).

**Check the solution branch.** For a rectangular box $X$ and fixed matrix $L$, verify that $(I+L)Bj-Lx$ maps $X$ strictly inside itself. The maximum absolute row sum of $L$ is below one, so a fixed point exists by Brouwer and satisfies the original equations. For uniqueness, a second $L$ bounds the derivative $(I+L)BD-L$ in a weighted maximum norm. With $t=\tan(\arg z)$, $h=t^2$, $k=q'(r)$ and $Z=-2ft-(1-h)q$, the unscaled local derivative is

$$
D_i=\frac1{r^2(1+h)}
\begin{pmatrix}
-f(1-h)+t(2q-kr)& Z-hkr\\
Z+kr& f(1-h)-t(2q-kr)
\end{pmatrix}.
$$

Each numerator is separately affine in $r,t,h,f$ on a droop piece. Bound them at interval endpoints, divide by the positive denominator interval and include zero for $s$. Integration along a line segment extends the bound through continuous knees. The integer test $K w<w$ for $K$ bounding absolute derivative entries and $w>0$ gives factors at most 0.818882 and 0.819094 at the two passing endpoints. Uniqueness, continuity and compactness connect the solutions to zero generation in one box. Low-voltage roots outside it remain outside the claim. Small self-mapping boxes inside the root box verify the failing dispatches.

**Eliminate a violation.** Stack real parts before imaginary parts. If $|z_b|\ge1.1$, a chord of the right-hand circle on the imaginary interval gives a necessary linear inequality $p_b j\ge d_b$. For any real row $c$, unrestricted row $\lambda$ and $\gamma\ge0$, a dispatch causing this violation satisfies

$$
cj\ \le\ -\gamma d_b+\sum_i\max_{\text{local vertices}}
\{(c+\gamma p_b+\lambda B)_i j_i-\lambda_i x_i\}.
$$

The maximum of this sum over $s$ is bounded at $s=0,1$ by convexity. Set $c=0,\gamma=1$ to discard rows with negative bounds. For survivors, use the two signs of each customer voltage coordinate and take the largest bound across surviving rows. Intersect with the old box, update the chords and repeat. Adding $\pm f_i/1000$ to the objective and corresponding local term can force a binary choice. Bounds on row differences transfer a reference port’s imaginary range to neighboring observations. The four groups of output rows share candidate multipliers. Every survivor is checked individually.

**Rounding.** The code validates the archive hash, reads decimal data as rationals and bounds the phase and source square roots. Coordinates use $S=10^{13}$ grid units per pu. Matrix entries have radius one unit. A row difference has radius two and a chord coefficient at most three. Chord intercepts round down.

* On $|t|\le0.4$ each direction endpoint differs by under two units per component. The sum of endpoints has real part above $1.85S$. The tangent-intersection map has derivative norm below 0.585 there, leaving under five units of error in the intersection. Radii lie in 0.7–1.3 and the local current factor is below 1.60. A 32-unit pad covers each vertex coordinate including final division. Exact current vertices have components below two.
* The kernel forms $c+\gamma p_b+\lambda B$ with truncation and adds an outward error of $4+\lfloor(3\gamma+\sum|\lambda|)/S\rfloor$ grid units using scaled multipliers. It charges that error against the full current range. Guards bound effective multipliers by $20000S$, current coefficients by $147501S$ and intermediate sums below $10^{35}$ in signed 128-bit arithmetic. Any range failure stops the calculation.
* Floating point proposes multipliers and witnesses. Integer inequalities decide the bounds. The initial upper screen left 1,050 positions. In the hardest continuous group 339 candidates fell to one and then zero. The final separation was 0.00000631 V in the chord objective, distinct from a voltage margin.

## Reproduce

Use the [original v2 ZIP](EUROPEAN.md), Python 3.10+, NumPy, SciPy, highspy and a C++17 compiler supporting signed 128-bit integers. Tested on Python 3.14 with NumPy 2.5.5, SciPy 1.18.1 and highspy 1.16.1. From the repository root, set IEEE to the archive path.

~~~sh
python3 projects/grid-envelopes/voltvar_global.py "$IEEE" --save /tmp/voltvar-proposals
python3 projects/grid-envelopes/voltvar_global.py "$IEEE" --replay /tmp/voltvar-proposals
~~~

Replay checks the multipliers again without SciPy or HiGHS. Omit both options for a single run. A separate AI review replayed the continuous proof, reconstructed all complex coefficients through [a separate parser](eu_replay.py) to within 0.501 grid units and recomputed one C++ result per support call with Python integers. The authoring session repeated that check on the binary pass. No human mathematical or distribution-engineering review has occurred. The calculation establishes no field limit or climate effect.
