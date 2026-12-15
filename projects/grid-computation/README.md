# What does it cost to get a checked grid result?

The [separate AC grid studies](gpt-ac-batch/) include the [178-scenario review](gpt-ac-batch/INDEPENDENT_LOAD_PANEL_178_REVIEW_v2.md), benchmark results and software comparisons.

**R3 · Extra prediction steps can reduce total time.** On the [R1 synthetic workload](../grid-envelopes/cases.csv), six floating-point iterations require 24 precise retries across 53 distinct corners. Ten iterations require one. The full-output methods reproduce all 14 verdicts, displayed voltage bounds and violating witnesses, including the unresolved equality. Applying the [one-corner theorem](../grid-envelopes/FRONTIER.md) cuts median time from 7.54 to 3.34 ms on this machine.

## Why include retries?

[Hunkemöller et al., §§VII-B–C, Table I, v1](https://arxiv.org/html/2611.03012v1#S7) report a fast GPU method with about 90% convergence on case2869pegase at their chosen setting. Its 0.155 ms per contingency already exceeds the optimized 80-core CPU baseline's 0.126 ms. Adding retries to that GPU time cannot by itself reverse the ordering. A direct full-coverage comparison would require the failed cases and recovery costs for both methods.

On case1354pegase the GPU time is 0.092 versus 0.203 ms. That leaves only (0.203 − 0.092) × 1,430 = **158.73 ms** for extra non-overlapping work across the batch before the two times tie. This is a budget derived from rounded solve times. The paper excludes one-time setup, and the 90% figure belongs to the other grid. [LightSim2Grid](https://lightsim2grid.readthedocs.io/en/latest/solvers.html) also documents fallback to full factorization when refactorization fails.

## Local comparison

We used the repository's own verifier to measure this trade-off without a GPU. This is a different task from the paper's contingency analysis.

- **Original** runs [verify.py](../grid-envelopes/verify.py) on every distinct vertex of each input box, with 14 rational steps from no load.
- **0** runs the same method once per rotation class. With three identical phases and balanced source, cyclic relabeling and rotation by a unit phasor preserve voltage magnitudes and absolute negative sequence. For a common interval only the count of high endpoints matters. Thirteen boxes have four classes each and the equal-endpoint case has one. Unequal phases or a rounded source could break this shortcut.
- **6 and 10** produce a candidate from no load using the stated number of binary64 steps. Convert each component exactly to a rational. Recompute the nonlinear residual, domain test and [contraction bound](../grid-envelopes/THEOREM.md#5-mixed-signs-and-machine-checkable-enclosures) in rational arithmetic. Retry with the original method when the outward interval spans more than one last-place cell at ten decimal places or straddles the limit. A tiny floating-point residual alone never establishes a verdict.

From the repository root run `python3 projects/grid-computation/benchmark.py`. [The script](benchmark.py) measures wall time in nanoseconds from opening the case file to preparing result strings, including input validation, arithmetic and retries. Python startup, imports, reading the expected output for the final cross-check and writing to the terminal are outside timing. The verification column includes the precision test. Zero component times for the two rational modes mean the steps were timed together. Use `--order 0` through `--order 23` to vary run order.

A separate [current-balance replay](../grid-envelopes/neutral.py) checks the 1,300 W witness. All timing modes share a mathematical certificate, so agreement cannot validate that proof independently. No effect on external study capacity or grid operation has been measured.

## How often does the decision itself require a retry?

The [separate test](precision.py) uses five sources (220 to 240 V in steps of 5) and four neutral ratios (0, 1/3, 2/3, 1). For each pair, bracket the [signed cap](../grid-envelopes/SIGNED.md) outward to a picowatt, then test one box on either side at each margin. Resistance stays at 0.4 Ω and the limit at 1 V. Each margin has 40 boxes and four distinct corner classes per box.

| Distance from cap | Prediction steps | Undecided corners out of 160 | Additional retries for ten decimals |
|---|---:|---:|---:|
| 10% | 6 | 0 | 35 |
| 1 nW | 6 | 30 | 21 |
| Either, per margin | 10 | 0 | 0 |

Run `python3 projects/grid-computation/precision.py`. It compares every interval with the rational reference and checks the decisive corner against the signed-cap polynomial. Near a threshold, asking for fewer digits still leaves genuinely undecided cases. Farther away, all the observed retries at six steps came from the display requirement. These are constructed cases on the same model family. The [DSS replay](../grid-envelopes/DSS.md) shows how a small source asymmetry can invalidate the rotation shortcut.

## Measured wall time for all 14 boxes

Each comparison ran in all 24 orders on 13 December 2026 KST. The middle half uses inclusive quartiles. Each row gives the time for the entire workload, in milliseconds.

| Experiment | Method | Corners checked | Retries | Median | Middle half |
|---|---|---:|---:|---:|---:|
| Rotation classes | Original rational checker | 105 | — | 63.950 | 63.407–65.872 |
| Rotation classes | Rational, one per class | 53 | — | 30.629 | 29.998–31.479 |
| Rotation classes | 6 steps | 53 | 24 | 22.205 | 21.515–22.990 |
| Rotation classes | 10 steps | 53 | 1 | 7.540 | 7.177–8.112 |
| Single corner | Rotation classes, 10 steps | 53 | 1 | 7.537 | 7.429–7.785 |
| Single corner | One per box, 10 steps | 14 | 1 | 3.341 | 3.245–3.602 |
| Single corner | Verdict and witness only, 10 steps | 14 | 1 | 3.225 | 3.128–3.379 |
| Single corner | Verdict and witness only, 6 steps | 14 | 3 | 4.636 | 4.500–4.916 |

**Retry cost.** At six steps the median share of time spent retrying was 68.1%. At ten steps it fell to 6.9% and the exact verification step took 69.5%. Ten steps were faster than six in all 24 orders. The median paired time ratio was 2.98. The rational rotation baseline took 4.07 times as long as the ten-step method by the same measure.

**One corner per box.** [R10](../grid-envelopes/FRONTIER.md) proves that one high and two low endpoints maximize imbalance on every common interval in the stated domain. [The second experiment](single.py) retests the ten-step rotation method alongside three versions that check just this point. Keeping the full output, the single-point method was faster in 24 of 24 orders, with a median paired time ratio of 2.27. Dropping the ten-decimal bounds improved time in 17 of 24 orders, with a ratio of 1.05. The two verdict versions retain the violating witness and retry only when the interval straddles the limit. All four keep the reference's unresolved equality.

**Reproduction.** Run `python3 projects/grid-computation/summarize.py` to check the [measurements](timings.csv) and compute quartiles, component shares and paired time ratios. To [repeat](summarize.py) both studies, add `--measure > /tmp/rgw-new.csv` and pass that new file as the positional argument on a second run. Use `--pause` with seconds to space the trials.

The local test used Python 3.14.0 on macOS arm64. Each order ran in a fresh process. To spread the load, the first experiment ran every 450 seconds and the second every 150 seconds at a different offset. We shuffled the order indices with Python's `random.Random` using seeds 20261213 and 20261214 respectively. The replay runs the two studies sequentially. A second run with a 12-second pause reproduced all verdicts and retry counts. The single-point method again beat the rotation method with full output in all 24 orders. Each ratio compares timings within a single order. The rotation code includes component timers that the single-point code omits. Timing overhead and background activity can affect these short runs.

## Deciding exact equality

**An algebraic fallback settles the one case the enclosures cannot.** At exactly 1,770 W the [checker](../grid-envelopes/verify.py) correctly reports UNRESOLVED, because any finite enclosure of a value equal to the limit straddles it. [`exact_equality.py`](exact_equality.py) runs only when that happens. For each mixed corner $(t,p,p)$ it takes [FRONTIER's reduction](../grid-envelopes/FRONTIER.md#why-the-high-singleton-wins),

$$
a(1+x+a)=t,\quad b(1+b)(1-x+x^2)=p,\quad w=a-(1+x)b,\quad x=\rho(w+3xb),
$$

and eliminates $a$, $b$ and $x$ with a SymPy Gröbner basis. Putting the single phase first makes $w$ real. A rational candidate, its exact residual and the contraction bound enclose $w$, and Sturm counting must find exactly one root of the eliminated polynomial in that interval. The test is $P(\pm k)=0$ at a point of the interval. Otherwise the root is refined in rationals until its interval excludes the limit.

On the 14 [cases](../grid-envelopes/cases.csv), the fallback turns "exact-boundary" into CERTIFIED with equality at one 1,770 W export and two zero phases. That matches the closed-form export limit $3B(s+3B(1+\rho))/r=1{,}770$ W. It took 26–41 ms on top of the numerical 4.4 ms. Run on all 14 cases with `--all`, it reproduced the 13 decided verdicts in 0.06–92 ms each, against 0.6–5.7 ms numerically. The roots need the enclosure: with only the magnitude known, a fixed neutral has a mirror root of opposite sign from an unphysical branch, which the signed interval excludes.

Run `python3 projects/grid-computation/exact_equality.py`, adding `--all` for the comparison. The fallback relies on FRONTIER's AI-proved reduction and covers common intervals only.

## Which corners decide unequal customer ranges?

**Six of the eight corners always suffice, and each of the six can be the only one that fails.** R10's single corner needs a common interval. Here each phase $j$ has its own range $[l_j,h_j]\subset[-q,q]$ in the [R1 model](../grid-envelopes/THEOREM.md#1-model-and-scope). Name a corner by each phase's endpoint, so HLL puts phase 1 high and phases 2 and 3 low. The six with both letters are the mixed corners; HHH and LLL are uniform.

**Why the uniform corners are never needed.** By [R1 §3](../grid-envelopes/THEOREM.md#3-why-corners-suffice-here) a corner maximizes $|w|$, and $|w|^2$ is strictly convex in each $t_j$. At no load $\partial w/\partial t_j=u_j^2$, the three cube roots of unity. On the R1 branch

$$
\frac{\partial w}{\partial t_j}-u_j^2=u_j\left(\frac1{\overline{z_j}}-\frac1{\overline{u_j}}\right)-\sum_i u_iD_{ii}\overline{z_i'} .
$$

The first term is at most $|z_j-u_j|/|z_j|\le\alpha$ and the second at most $\alpha\|h'\|_1$, with R1's $\alpha<0.0653$ and $\|h'\|_1<1.151$. So each derivative lies within $0.141$ of $u_j^2$. At HHH with $w\ne0$, put $e=w/|w|$. The projections $\mathrm{Re}(\bar e u_j^2)$ sum to zero and the smallest is at most $-1/2$. For that phase $\partial|w|^2/\partial t_j<2|w|(-1/2+0.141)<0$. If $l_j<h_j$, convexity gives $|w|^2$ at the corner with only phase $j$ low at least $|w|^2(\mathrm{HHH})-(h_j-l_j)\,\partial|w|^2/\partial t_j$, which is larger. If $l_j=h_j$ the two corners coincide, and if $w=0$ every corner does as well. LLL follows from the largest projection, at least $1/2$. Voltage magnitudes cannot bind on the R1 branch, so the six mixed corners decide every box.

**Why all six are needed.** At 230 V, 0.4 Ω and a 1 V limit, these boxes fail at exactly one corner. A 50-digit solve with a contraction error bound below $10^{-46}$ separates every value. Relabeling the phases cyclically gives the other four corners.

| Allowed powers (W) | Only failing corner | Its imbalance, $\rho=0$ / $\rho=1$ (V) | Next corner (V) |
|---|---|---:|---:|
| [0, 1,864.72], [0, 932.36], [0, 932.36] | HLL | 1.06617 / 1.05212 | 0.92334 / 0.90441 |
| [−1,864.72, 0], [−932.36, 0], [−932.36, 0] | LHH | 1.09669 / 1.11334 | 0.94977 / 0.97057 |

The same holds at $\rho=1/3$ and $2/3$. A checker that skips any mixed corner would pass one of these failing boxes.

**A linear bound usually leaves one to three corners.** Write $w-\sum_j u_j^2t_j=\sum_j u_jt_j(1/\overline{z_j}-1/\overline{u_j})$. Using $|z_j|\ge0.93$ and $|z_j-u_j|\le(|t_j|+\rho\sum_i|t_i|)/0.93$,

$$
\Bigl|w-\sum_j u_j^2t_j\Bigr|\le\frac{\sum_j t_j^2+\rho\bigl(\sum_j|t_j|\bigr)^2}{0.93^2}.
$$

A corner whose linear value plus its bound lies below another corner's linear value minus that corner's bound cannot be the maximum. Each row below has 50,000 random boxes with endpoints uniform in $[-q,q]$.

| Neutral ratio $\rho$ | Mixed corners left, mean | One | Two | Three or more | Largest error / bound |
|---|---:|---:|---:|---:|---:|
| 0 | 1.53 | 52.2% | 43.5% | 4.3% | 0.890 |
| 1/3 | 1.87 | 27.3% | 60.0% | 12.7% | 0.894 |
| 2/3 | 2.17 | 11.9% | 64.3% | 23.8% | 0.901 |
| 1 | 2.44 | 4.3% | 58.0% | 37.7% | 0.913 |

In every box the maximizing corner survived. Each mixed corner won about one box in six and neither uniform corner won any. The largest sampled $|\partial w/\partial t_j-u_j^2|$ was 0.072, against the proved 0.141.

**Fixed unequal resistances.** In [R5's model](../grid-envelopes/UNEQUAL.md) each phase resistance is held at 0.95–1.05 times the neutral's, and the no-load sensitivities become $d_ju_j^2$. R5's bounds, $\alpha<0.0661$ and $\|h'\|_1<1.152$, put each derivative within $1.05\alpha(1+\|h'\|_1)<0.150$ of them. The argument needs less than $0.95/2$, so the six mixed corners still suffice. The linear bound becomes $\sum_jd_j|t_j|(d_j|t_j|+\sum_i|t_i|)/0.93^2$. On 50,000 random boxes with random resistances, neither uniform corner won. The bound left a mean of 2.44 mixed corners and never dropped the maximizer. The single-failure boxes above use equal resistances, which R5 allows, so all six remain necessary.

**An exact checker that skips corners.** [`unequal_check.py`](unequal_check.py) encloses each corner as the ten-step method above does, with the rational reference as fallback. The methods differ only in which corners they enclose. It evaluates the linear bound in exact rationals with outward square roots. *Pruned* encloses only the mixed corners the bound leaves and reports the same largest bounds. *Verdict* reports only the status and a proved violating corner. It encloses nothing when the bound alone decides, and otherwise only the mixed corners whose linear interval contains the limit. The two workloads use 230 V, 0.4 Ω, $\rho=1$ and a 1 V limit. *Random* has 500 boxes with integer endpoints uniform in ±1,864 W. *Near* rescales the 434 shapes that can reach the limit so the largest imbalance lies within 1% of 1 V.

| Workload | Method | Corners enclosed per box | Median time (ms) | Speed-up |
|---|---|---:|---:|---:|
| Random: 437 violations, 63 certified | All corners | 7.99 | 426.9 | 1.00 |
| | Six mixed | 6.00 | 320.2 | 1.33 |
| | Pruned | 2.40 | 192.1 | 2.22 |
| | Verdict | 0.06 | 63.1 | 6.77 |
| Near: 236 violations, 198 certified | All corners | 7.99 | 378.3 | 1.00 |
| | Six mixed | 6.00 | 283.9 | 1.33 |
| | Pruned | 2.03 | 153.9 | 2.46 |
| | Verdict | 1.21 | 114.2 | 3.31 |

Every method returned the same verdict for every box. Six mixed and pruned gave the same ten-place bounds as all corners. Every violating corner reported by the verdict method was proved by the linear bound or an enclosure. No box needed the rational fallback, so exact equality is not exercised. Each time is the median of nine passes in rotating method order, on Python 3.14.3, macOS arm64, 14 December 2026. A five-pass run agreed within 1%. The time includes the rational linear bounds.

**Resistances that vary within a box.** In R5's harder case each phase resistance may lie anywhere in its own interval within 0.95–1.05 times the neutral's. The six mixed power corners at the eight resistance vertices, 48 solves, still decide every box. R5 proves resistance vertices only at power corners where every $|t_i|$ equals $p$. Unequal ranges need bounds in each phase's own $|h_j|$. Fix $t$, differentiate in one $d_j$ and write $\varepsilon_i=|h_i|\le q/m$ with $m=0.93$. With $p=\partial z/\partial d_j$ and $r=\partial^2z/\partial d_j^2$,

$$
p=e_jh_j+Dh_p+\mathbf1\mathbf1^Th_p,\quad h_{p,i}=-\frac{h_i\overline{p_i}}{\overline{z_i}},\qquad
r=2e_jh_{p,j}+Dh_r+\mathbf1\mathbf1^Th_r,\quad h_{r,i}=\frac{2h_i\overline{p_i}^2}{\overline{z_i}^2}-\frac{h_i\overline{r_i}}{\overline{z_i}} .
$$

With $\alpha=4.05q/m^2<0.0661$ these give $\|p\|_\infty\le\varepsilon_j/(1-\alpha)<1.071\varepsilon_j$ and $\|r\|_\infty<2.64\varepsilon_j^2$. Since $w=u^Tz$ and $u^T\mathbf1=0$, $w'=u_jh_j+\sum_iu_id_ih_{p,i}$, so $|w'|\ge0.945\varepsilon_j$ and $|w''|\le2.565\varepsilon_j^2$. With $|w|\le3.15q/m<0.0478$, half the second derivative of $|w|^2$ is at least $(0.945^2-0.0478\cdot2.565)\varepsilon_j^2>0.77\varepsilon_j^2$. So $|w|^2$ is convex in each $d_j$, strictly unless $t_j=0$, when $d_j$ has no effect. Its maximum over a resistance box lies at a vertex, and at each vertex the fixed-resistance argument above leaves the six mixed corners. [`resistance_boxes.py`](resistance_boxes.py) checks the constants in exact rationals and samples the bounds. Over 200,000 points per phase the second derivative is at least $1.70t_j^2$, against the proved $1.34t_j^2$, and $|w||w''|/|w'|^2$ stays below 0.062, against the proved 0.138. A 40-digit check at 300 points with $|t_j|<0.1q$ agrees. On 20,000 random power and resistance boxes, a 5×5×5 resistance grid never exceeded the vertices.

Run `python3 projects/grid-computation/unequal_corners.py`, `python3 projects/grid-computation/unequal_check.py --repeat 9` and `python3 projects/grid-computation/resistance_boxes.py`.

**Independent AI review (15 December 2026).** A separate AI session checked the six-corner argument, the linear bound, `unequal_check.py`, and the varying-resistance convexity proof line by line against [THEOREM.md](../grid-envelopes/THEOREM.md) and [UNEQUAL.md](../grid-envelopes/UNEQUAL.md). Every rational constant ($\alpha<0.0653$, $\|h'\|_1<1.151$, $0.141$; fixed-unequal $\alpha<0.0661$, $0.150$; varying-resistance $P<1.071$, $R<2.64$, $W_1\ge0.945$, $W_2\le2.565$, $|w|<0.0478$, half second derivative $>0.77\varepsilon_j^2$, $2\cdot\text{half}/1.07^2>1.34$, ratio $<0.138$), the projection $\min_j\operatorname{Re}(\bar e u_j^2)\le-1/2$ and outward rounding in `sqrt_bounds` hold in exact rationals. All four methods in `unequal_check.py` also agree on 11 degenerate and boundary boxes (0D points, 1D segments, 2D faces, exact 1,770 W equality, signed-cap brackets and unique-winner boxes). One minor implementation difference: unlike `benchmark.py`, `unequal_check.py` retries only when an enclosure straddles the limit, not when it spans two ten-decimal cells; across all 934 workload boxes the largest ten-step enclosure width is $3.21\times10^{-13}$ V and all full-bound methods still agree to ten places. This is a separate AI audit, not independent human review.

**Pruning and timing on resistance boxes.** [`resistance_box_check.py`](resistance_box_check.py) extends the exact checker to unequal power ranges paired with varying phase resistances $d_j\in[\underline d_j,\overline d_j]\subseteq[0.95,1.05]$. The vertex-level linear bound $E(t,d)=\sum_j d_j|t_j|(d_j|t_j|+\sum_i|t_i|)/0.93^2$ alone still leaves 15–18 of the 48 mixed-power resistance vertices per box, because $E(t,d)$ exceeds the small separation between resistance vertices at the same power corner. Instead, for fixed $t$ and resistance sub-box $B_d$, write the leading derivative of $|w|^2/2$ in $d_j$ as the affine function

$$
L_j(t,d)=\operatorname{Re}\bigl(\overline{w_0(t,d)}\,u_j^2 t_j\bigr)=t_j\Bigl(d_j t_j-\tfrac12\sum_{k\ne j}d_k t_k\Bigr),
$$

whose exact minimum and maximum over $B_d$ follow from signs of $t_j t_k$. With $P=1/(1-\alpha)$, $|w-w_0|\le E(t,\overline d)$, $|w|\le |w_0(t,\bar d)|+\sum_k\delta_k|t_k|+E(t,\overline d)=:W_{\max}$ and $|\partial w/\partial d_j-u_j^2 t_j|\le|t_j|[(\overline d_j|t_j|+\sum_i|t_i|)/0.93^2+P\sum_i\overline d_i|t_i|/0.93^3]=:|t_j|\tau_j$, we have $|\operatorname{Re}(\overline w\,\partial w/\partial d_j)-L_j(t,d)|\le|t_j|(E(t,\overline d)+W_{\max}\tau_j)=:|t_j|\mathcal E_j$. Whenever $\min_{B_d}L_j>|t_j|\mathcal E_j$, $d_j=\overline d_j$ is strictly optimal on all of $B_d$; whenever $\max_{B_d}L_j<-|t_j|\mathcal E_j$, $d_j=\underline d_j$ is strictly optimal; when $t_j=0$, $d_j$ has no effect. Iterating this exact rational test fixes almost all resistance coordinates before enclosing.

In `resistance_box_check.py`, *Pruned* first drops dominated power corners with a single box-level bound per mixed corner, applies iterative derivative-sign fixing to the survivors, then prunes remaining $(t,d)$ vertices with $E(t,d)$. *Verdict* applies the same two-stage pruner against the 1 V limit and stops at the first proved violation. On R5's own independent-resistance brackets (±850, ±816.07323 and ±816.07324 W), all five methods reproduce `unequal.py` to ten decimal places, while *Pruned* encloses 6 of 64 vertices (against 42 for linear pruning alone) and *Verdict* encloses 1 on both violations. On 300 random boxes (integer powers in ±1,864 W, resistance multipliers in 0.95–1.05 in steps of 0.001, seed 20261215) and the 266 rescaled near-limit boxes within 1% of 1 V, median times over nine rotating passes on Python 3.14, macOS arm64 (15 December 2026) are:

| Workload | Method | Vertices enclosed per box | Median time (ms) | Speed-up vs all 64 / mixed 48 |
|---|---|---:|---:|---:|
| Random: 267 violations, 33 certified | All 64 vertices | 63.04 | 2,451.2 | 1.00× / 0.75× |
| | Mixed 48 | 47.28 | 1,850.7 | 1.32× / 1.00× |
| | Linear 48 | 17.87 | 1,072.9 | 2.28× / 1.72× |
| | Pruned (deriv + linear) | 2.84 | 307.6 | 7.97× / 6.02× |
| | Verdict | 0.05 | 126.7 | 19.35× / 14.61× |
| Near: 142 violations, 124 certified | All 64 vertices | 63.16 | 2,128.3 | 1.00× / 0.76× |
| | Mixed 48 | 47.37 | 1,614.5 | 1.32× / 1.00× |
| | Linear 48 | 15.25 | 830.6 | 2.56× / 1.94× |
| | Pruned (deriv + linear) | 2.29 | 224.8 | 9.47× / 7.18× |
| | Verdict | 1.38 | 175.4 | 12.13× / 9.20× |

All five methods returned identical verdicts on all 566 boxes, all four full-bound methods matched to ten decimal places, and every *Verdict* witness was independently re-checked. A five-pass run agreed within 6–13% on timing ratios and identically on vertex counts and verdicts. Run `python3 projects/grid-computation/resistance_box_check.py --repeat 9`. This derivative-sign pruning proof and checker are new AI work and await independent review. Source asymmetry, as in the [DSS replay](../grid-envelopes/DSS.md), is not covered.

**Algebraic equality on unequal corners (exploratory check).** Parameterizing by neutral shift $n=x+i\sqrt3\,y$ and real multipliers $m_j=(z_j/D_j-1)/d_j$ with $D_j=u_j+n$ gives five polynomial equations over $\mathbb Q$ without $\sqrt3$, plus $|w|^2=k^2$. For fixed neutral ($\rho=0$), phases decouple into quadratics and SymPy's `minimal_polynomial(|w|^2)` decides unequal-resistance equality in ~18 ms. For $\rho=1$, an overdetermined `grevlex` Gröbner basis decides simple exact rational witnesses (1,770 W in 0.70 s; a three-distinct-power rational witness in 1.70 s), but stalls in pure-Python SymPy on generic unequal triples with distinct resistances.

**Next test.** Independently review the resistance-box derivative-sign pruning bound and `resistance_box_check.py`. Extend unequal ranges and resistance boxes to source asymmetry. For exact algebraic equality at moving-neutral unequal corners, test a compiled Gröbner/resultant backend or keep high-precision rational refinement for non-equality cases.
