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

All five methods returned identical verdicts on all 566 boxes, all four full-bound methods matched to ten decimal places, and every *Verdict* witness was independently re-checked. A five-pass run agreed within 6–13% on timing ratios and identically on vertex counts and verdicts. Run `python3 projects/grid-computation/resistance_box_check.py --repeat 9`.

**Audit of the resistance-box pruner and extension to source asymmetry.** Two new scripts — [`r3_z3.py`](r3_z3.py) (Z3 5.5.0 `QF_NRA` formal checks) and [`source_asymmetry_check.py`](source_asymmetry_check.py) (exact rational constants, 50-digit witnesses, stress tests and nine-pass exact rational benchmarks) — audit `resistance_box_check.py` and extend the unequal-range + resistance-box theory to arbitrary unbalanced three-phase sources $E_j = s(u_j + \delta_j)$ with $|\delta_j| \le \varepsilon$, where $z = v + Dh + \rho\mathbf1\mathbf1^Th$, $v_j = u_j + \delta_j$ and $w = u^Tz = w_{\text{src}} + u^TDh$ with open-circuit offset $w_{\text{src}} = u^T\delta$.

- **Formal and adversarial audit of `resistance_box_check.py`.** `r3_z3.py` proves in exact `QF_NRA` algebra (Part A) the $\mathbb{Q}(\omega)$ inner-product identity $\operatorname{Re}(\bar xy)=x_ay_a-\tfrac12(x_ay_b+x_by_a)+x_by_b$, the affine formula $L_j(t,d)$, the exact sign-split $[L_{\min}, L_{\max}]$ enclosure over $B_d$, monotonicity of $E(t,d)\le E(t,\overline d)$, and the bilinear/Cauchy-Schwarz assembly of $\mathcal E_j$. `source_asymmetry_check.py` Part 0b samples 25,000 random resistance boxes (75,000 phase derivatives, including exact $t_j=0$ zeros; zero violations, $\max|\text{exact}-L_j|/\text{err}_j=0.8964$) and 200 rational edge-case boxes against all eight vertices (zero dropped optima and zero `power_box_bound` violations).
- **What survives under source asymmetry (proved in exact rationals and Z3 `QF_NRA`).** We certify two domains with $|t_j|\le 0.0141$, $d_j\in[0.95,1.05]$ and $\rho\in[0,1]$: the **EN 50160 domain** ($\varepsilon = 0.02$, 2% complex per-phase unbalance covering up to $\pm 4.6$ V or $\pm 1.15^\circ$, $r_z = 0.07$, $m = 0.91$, $s\in[220,238]$ V) and the **full R1/R5 voltage-band domain** ($\varepsilon = 0.014$, $r_z = 0.069$, $m = 0.917$, $s\in[220,240]$ V on $[200,260]$ V). Because $|w_{\text{src}}|\le 3\varepsilon$ raises $W_{\max}$ to $0.1088$ at $\varepsilon=0.02$, a decoupled bound on $|w'|^2 - |w||w''|$ fails; instead, factoring out $r_j=|z_j|$ from the exact $2\times2$ derivative system for $|h'_j|$ vs $\sum_{i\ne j}|h'_i|$ yields a coupled bound $r_j^2|w'|^2 > W_{\max}(r_j^2|w''|)$ proved universally over all $(d_j,r_j)\in[0.95,1.05]\times[m,M]$ in Z3 `QF_NRA` (critical $|w|\ge 0.1546$ vs $W_{\max}=0.1088$ at $\varepsilon=0.02$, margin $+0.0458$; fails at $\varepsilon=0.04$ as negative control C1). Varying-resistance convexity ($W_{1,d}^2 - W_{\max}W_{2,d} = 0.6006 > 0$) also holds. Crucially, **the six mixed power corners still decide every box even though `HHH` and `LLL` no longer give zero and can violate the 1 V limit on their own**, because $|\partial w/\partial t_j - d_ju_j^2| \le 0.1809 < d_{\min}/2 = 0.475$, so Z3's universal projection lemma ($\min_j\operatorname{Re}(\bar eu_j^2)\le -1/2$) still forces a mixed corner to strictly beat both uniform corners. Moreover, when **source magnitudes** $s_j\in[\underline s_j,\overline s_j]$ or **source phase angles** $\phi_j\in[\underline\phi_j,\overline\phi_j]$ also vary in a box within $|\delta_j|\le 0.02$, $|w|^2$ is strictly convex in each $s_j$ ($\text{half}_s = 0.8722$) and each $\phi_j$ ($\text{half}_\phi = 0.7148$), and the same projection argument eliminates both uniform source vertices too (`dev_s = 0.0576`, `dev_phi = 0.0788 < 0.5`), cutting 3-way simultaneous uncertainty from $8^3=512$ vertices to $6\times8\times6=288$ (confirmed on 2,000 random 3-way boxes each for $\pm2\%$ magnitude and $\pm1.1^\circ$ angle against 200 interior points per box: zero uniform or interior winners). All 32 `QF_NRA` lemmas prove UNSAT (+ 4 negative controls SAT) in 2.47 s in `r3_z3.py` (including 6 end-to-end 4-way closure lemmas added after the separate AI audit below).
- **What breaks under tiny source asymmetry (50-digit witnesses, error $<5\times10^{-46}$ V).** Rotation symmetry, R10's single-corner shortcut and R5's "export on largest resistance" rule all break immediately:
  - On a *symmetric* `[-815, 815]^3` W box with equal `0.40 Ω` resistances (certified at balanced source), adding `±0.25 V` (`±0.11%`) to one phase flips to VIOLATION and makes **each of the six mixed corners** the unique failing corner (`HLL/LHL/LLH = 1.03394 V` vs next `0.98352 V`; `LHH/HLH/HHL = 1.02334 V` vs next `0.99570 V`).
  - On `[-816, 816]^3` W with `(0.38, 0.40, 0.42) Ω` resistances, `+0.30 V` on phase 1 makes `HLL` (export on the *smallest* `0.38 Ω` resistance) fail at `1.04110 V`, while R5's balanced-source winner `LLH` (export on `0.42 Ω`) stays passing at `0.91913 V`.
  - With source `(228, 230, 232)` V on `[0, 1000]^3` W, both uniform corners exceed 1 V (`LLL = 1.15470 V`, `HHH = 1.14635 V`), yet mixed `LLH` still strictly wins at `1.66943 V`.
  - Shifting phase B by `0.0001°` at R1's signed cap `±856.600450240133 W` splits the three rotation-equivalent corners (`HLL = 0.9998849 V`, `LHL = 1.0000000 V`, `LLH = 1.0001151 V`, split `0.0002303 V`), reproducing the [DSS replay](../grid-envelopes/DSS.md)'s symmetry breaking directly.
- **Exact rational checker and source-adjusted pruner (`source_asymmetry_check.py`).** Expanding around $v_j = u_j + \delta_j$ with $c_j = u_j/\overline{v_j} \in \mathbb{Q}(\omega)$ and $w_0(t,d) = w_{\text{src}} + \sum_k d_kc_kt_k$ keeps the linear error $O(q^2)$, $E_{\text{src}}(t,d) = \sum_k d_k|t_k|(d_k|t_k|+\rho\sum_i|t_i|)/(m^2|v_k|)$, and preserves an exact rational affine derivative $L_j(t,d) = \operatorname{Re}(\overline{w_{\text{src}}}c_j)t_j + \sum_k d_k\operatorname{Re}(\overline{c_k}c_j)t_kt_j$ in the $(1,\omega)$ basis. Across three workloads (764 boxes total, nine rotating passes on Python 3.14, macOS arm64, 15 December 2026):

| Workload | Method | Vertices enclosed per box | Median time (ms) | Speed-up vs all 64 / mixed 48 |
|---|---|---:|---:|---:|
| `random_1v` (300 boxes, $\|\delta\|\le 0.004$, 1 V limit: 265 viol, 35 cert) | All 64 vertices | 62.83 | 2,416.3 | 1.00× / 0.75× |
| | Mixed 48 | 47.12 | 1,818.1 | 1.33× / 1.00× |
| | Linear 48 | 17.50 | 1,121.3 | 2.15× / 1.62× |
| | Pruned (deriv + linear) | 2.93 | 354.0 | 6.83× / 5.14× |
| | Verdict | 0.06 | 171.1 | 14.12× / 10.63× |
| `near_1v` (264 boxes within 1% of 1 V: 135 viol, 129 cert) | All 64 vertices | 62.67 | 2,169.5 | 1.00× / 0.75× |
| | Mixed 48 | 47.00 | 1,634.0 | 1.33× / 1.00× |
| | Linear 48 | 13.70 | 881.2 | 2.46× / 1.85× |
| | Pruned (deriv + linear) | 2.18 | 274.3 | 7.91× / 5.96× |
| | Verdict | 1.34 | 219.8 | 9.87× / 7.44× |
| `en50160` (200 boxes, $\|\delta\|\le 0.02$, 4.6 V limit: 1 viol, 199 cert) | All 64 vertices | 63.52 | 1,612.6 | 1.00× / 0.76× |
| | Mixed 48 | 47.64 | 1,219.1 | 1.32× / 1.00× |
| | Linear 48 | 15.66 | 697.0 | 2.31× / 1.75× |
| | Pruned (deriv + linear) | 2.51 | 213.2 | 7.57× / 5.72× |
| | Verdict | 0.03 | 82.1 | 19.64× / 14.85× |

All five methods agree on every verdict, all four full-bound methods match to ten decimal places, zero retries occur, and every *Verdict* witness is independently re-verified. Run `uv run --with z3-solver python3 projects/grid-computation/r3_z3.py` and `python3 projects/grid-computation/source_asymmetry_check.py --repeat 9`.

**Exact 3-way simultaneous `(power × resistance × source-magnitude)` pruner (`source_box_3way.py`).** When per-phase source magnitudes $a_j \in [\underline a_j, \overline a_j] \subseteq [0.98, 1.02]$ also vary simultaneously with power and resistance ($v_j = a_j u_j$), the linearized sequence voltage collapses to $w_0(t,d,a) = \sum_j c_j u_j^2$ with $c_j = a_j + d_j t_j/a_j$ strictly increasing in $a_j$ and monotone in $d_j$. Both partial derivatives $\partial(\tfrac12|w|^2)/\partial a_j$ and $\partial(\tfrac12|w|^2)/\partial d_j$ share the same leading functional $S_j = c_j - \tfrac12\sum_{k\ne j} c_k$, enabling coupled iterative $(a_j, d_j)$ derivative-sign fixing inside a 3-stage exact $\mathbb Q(\omega)$ pruner (box-level power-corner drop + coupled $(a,d)$ fixing + vertex-level linear bound). Across 25,000 adversarial 3-way boxes (75,000 $\partial/\partial a_j$ and 75,000 $\partial/\partial d_j$ finite-difference checks) and 200 rational edge cases, **0 violations** occurred ($\max|\text{exact}-S|/\text{err} = 0.7357$, $\max|\text{exact}-L|/\text{err} = 0.7348$). Five-pass exact $\mathbb Q(\omega)$ timing across 260 3-way boxes (100% verdict and 10-decimal agreement, 0 retries):

| Workload | Method | Vertices enclosed per box | Median time (ms) | Speed-up vs all 512 / mixed 288 |
|---|---|---:|---:|---:|
| `random_3way` (100 boxes, ±0.5% src, 99 viol / 1 cert) | All 512 / Mixed 288 / Lin 288 | 446.7 / 262.6 / 18.8 | 5,747 / 3,360 / 950 | 1.00× / 1.71× / 6.05× |
| | Pruned (coupled 3-way) | 2.76 | 148.9 | **38.59× / 22.56×** |
| | Verdict | 1.03 | 126.4 | **45.47× / 26.58×** |
| `near_1v_3way` (80 boxes within ±2% of 1 V, 37 viol / 43 cert) | All 512 / Mixed 288 / Lin 288 | 378.4 / 232.2 / 11.0 | 3,929 / 2,409 / 644 | 1.00× / 1.63× / 6.10× |
| | Pruned (coupled 3-way) | 2.38 | 112.5 | **34.94× / 21.42×** |
| | Verdict | 1.55 | 105.2 | **37.34× / 22.90×** |
| `en50160_wide` (80 boxes, full ±2% src, 80 viol / 0 cert) | All 512 / Mixed 288 / Lin 288 | 476.8 / 273.0 / 13.2 | 4,946 / 2,807 / 721 | 1.00× / 1.76× / 6.86× |
| | Pruned (coupled 3-way) | 5.20 | 289.3 | **17.10× / 9.71×** |
| | Verdict | 1.00 | 236.0 | **20.96× / 11.90×** |

Run `python3 projects/grid-computation/source_box_3way.py --repeat 5`.

**Exact 4-way simultaneous `(power × resistance × source-magnitude × source-angle)` pruner (`source_box_4way.py` & `r3_z3.py` Part D).** Parameterizing each phase's source angle via the exact Eisenstein unit-circle rotation $r(s) = \frac{(1+2s-3s^2)+4s\omega}{1+3s^2} \in \mathbb Q(\omega)$ ($|r(s)| = 1$ identically, $\phi(s) = 2\arctan(\sqrt3\,s) \approx 198.48^\circ\,s$) keeps every complex source phasor $v_j = a_j r(s_j) u_j$ strictly inside $\mathbb Q(\omega)$ with zero trigonometric approximation and checks $|a_j r(s_j) - 1|^2 = (a_j-1)^2 + 12 a_j s_j^2/(1+3s_j^2) \le 0.02^2$ in exact rationals. Part D of [`r3_z3.py`](r3_z3.py) proves in exact Z3 5.5.0 `QF_NRA` algebra (32 total lemmas UNSAT + 4 negative controls SAT in 2.47 s, covering Eisenstein unit norm, uniform-vertex elimination, cyclic phases 1–3, angle-difference bounds, outward rounding signs, arc-radius endpoints, 4-corner interior box containment, and $\mu>0, d\mu/da>0$) that simultaneous magnitude-and-angle uncertainty still eliminates all three uniform vertex families ($|r(s)-1|\le 0.0201 \implies \text{dev}_{s,\text{4way}} = 0.0777 < 1/2$, reducing $8^4 = 4{,}096$ vertices to $6\times 8\times 6\times 6 = 1{,}728$ mixed vertices) and establishes the exact $\mathbb Q(\omega)$ radial ($S_j$) and tangential ($T_j$) leading derivatives for $w_0 = \sum_k \mu_k r(s_k) u_k^2$ (with zero $\sqrt3$ in $f_1, f_2$ and monotone sign-strict $f_1, f_2, g_1, g_2$ on $|\sin\Delta|\le 0.05$). Across 25,000 adversarial 4-way boxes (225,000 derivatives: $\partial/\partial a_j$, $a_j^{-1}\partial/\partial\phi_j$, $\partial/\partial d_j$) and 100 rational edge-case boxes + 4 tie-regression boxes against all 4,096 vertices + 5,000 interior points, **0 violations** occurred ($\max|\text{err}|/\text{bd} = 0.6699, 0.3774, 0.6497$). Direct wall-time 3-pass exact $\mathbb Q(\omega)$ benchmarking across 75 4-way boxes (100% verdict and outward 10-decimal agreement across all 5 methods, 0 retries):

| Workload | Method | Vertices enclosed per box | Median time (ms) | Speed-up vs all 4,096 / mixed 1,728 |
|---|---|---:|---:|---:|
| `random_4way` (25 boxes, ±0.5% mag / ±0.40° angle, 1.5 V: 23 viol / 2 cert) | All 4,096 / Mixed 1,728 / Lin 1,728 | 3,358.7 / 1,520.6 / 24.8 | 11,523 / 5,231 / 1,497 | 1.00× / 2.20× / 7.70× |
| | Pruned (coupled 4-way) | 5.52 | 282.7 | **40.77× / 18.51×** |
| | Verdict | 3.08 | 274.2 | **42.02× / 19.08×** |
| `near_1v_4way` (25 boxes within ±3% of 1 V, 11 viol / 14 cert) | All 4,096 / Mixed 1,728 / Lin 1,728 | 2,795.5 / 1,336.3 / 18.3 | 9,860 / 4,714 / 1,367 | 1.00× / 2.09× / 7.21× |
| | Pruned (coupled 4-way) | 2.24 | 89.6 | **109.99× / 52.58×** |
| | Verdict | 1.88 | 88.2 | **111.78× / 53.44×** |
| `en50160_4way` (25 boxes, ±1.0% mag / ±0.97° angle, 3.0 V: 19 viol / 6 cert) | All 4,096 / Mixed 1,728 / Lin 1,728 | 3,850.2 / 1,658.9 / 20.7 | 13,224 / 5,707 / 1,616 | 1.00× / 2.32× / 8.18× |
| | Pruned (coupled 4-way) | 13.08 | 869.8 | **15.20× / 6.56×** |
| | Verdict | 4.48 | 839.7 | **15.75× / 6.80×** |

Run `python3 projects/grid-computation/source_box_4way.py --repeat 3`.

**Independent AI audit of `r3_z3.py`, `source_asymmetry_check.py`, `source_box_3way.py`, and `source_box_4way.py` (15 December 2026).** A separate AI session checked all Z3 premises for non-vacuity, tested 10,000 full-boundary 4-way derivatives (0 violations), fuzzed 300 degenerate boxes (0D points, 1D/2D faces, zero-power fixed-source ties), and verified all 5 methods on exact outward 10-decimal rounding. The audit caught one critical tie-pruning bug in `source_box_3way.py` and `source_box_4way.py`: `if bh <= best_box_lo: break` (and Stage-3 `l_hi <= best_lo`) dropped exact ties on zero-power fixed-source boxes where a mixed corner `(0,0,0)` had `bl == bh == best_box_lo` (producing a false `CERTIFIED` verdict on a `1.0005 V` violation!). Switching to strict `<` in Stages 2–3, upgrading 10-decimal comparisons to outward `ref.decimal`, adding 4 tie-regression boxes to both scripts, and adding the 6 Z3 closure lemmas (`D5b`, `D6`–`D10`) to `r3_z3.py` resolved every finding (0 failures on full re-audit). This is a separate AI audit, not human review.

**Algebraic equality on unequal corners (exploratory check).** Parameterizing by neutral shift $n=x+i\sqrt3\,y$ and real multipliers $m_j=(z_j/D_j-1)/d_j$ with $D_j=u_j+n$ gives five polynomial equations over $\mathbb Q$ without $\sqrt3$, plus $|w|^2=k^2$. For fixed neutral ($\rho=0$), phases decouple into quadratics and SymPy's `minimal_polynomial(|w|^2)` decides unequal-resistance equality in ~18 ms. For $\rho=1$, an overdetermined `grevlex` Gröbner basis decides simple exact rational witnesses (1,770 W in 0.70 s; a three-distinct-power rational witness in 1.70 s), but stalls in pure-Python SymPy on generic unequal triples with distinct resistances.

## Open-source climate & grid software audits

Four AI audit batches contain **254 patch records across 73 repositories**. Removing the known DEM-01 / DEMAND-01 duplicate gives 253 candidate findings. These counts track files and the recorded overlap. Some reports require narrower claims and some overlap prior work.

- **Batch 1** · [16 reproductions across seven libraries](oss-audits/README.md). [Scope review, updated 22 December 2026](oss-audits/REVIEW.md), keeps thirteen for human review, holds two and withdraws one combined proposal. Two separate sessions reached the same result on OCHRE-01, OCHRE-02, PP-02, PANDAPIPES-01 and PANDAPIPES-02. All thirteen review cases [persist in the current PyPI releases](oss-audits/REVIEW.md#checks-on-released-packages) of OCHRE, pandapipes, pandapower, oemof-solph, PyPSA and pvlib. In OCHRE the documented voltage input never reaches the equipment, which hides the reversed ZIP scaling. Remaining holds: PYPSA-02 (no release contains `cycles_max`) and ATLITE-01 (custom cutouts only). On release copies [the fixes for all thirteen review cases remove the recorded behaviour](oss-audits/REVIEW.md#fixes-on-the-releases) (PP-01–03 and PYPSA-01 hand-ported). A [24 December check of upstream code](oss-audits/HEAD_CHECK.md) found the cited lines unchanged for all thirteen and one duplicate: PP-03 was reported upstream by another account on 23 December ([pandapower issue 3426](https://github.com/e2nIEE/pandapower/issues/3426)), so it should not be posted as new. Next: report the others only with owner approval, repeating the duplicate search just before posting. [Additional dwelling tests](oss-audits/OCHRE_VOLTAGE.md) and [hot-water tests](oss-audits/PANDAPIPES_FLOW.md) narrow the scope.
- **Batch 2 — [`oss-audits-2/`](oss-audits-2/README.md)** (re-verified `2026-12-20`, **15 bugs across 5 libraries**, broadened read-only duplicate searches clear, **15/15 repros + patches with regression tests verified**): `PyPSA/linopy` (3), `oemof/tespy` (1), `calliope-project/calliope` (4; subsequently observed moved to live `main @ 79d9578b` with `CALLIOPE-05.patch` still applying cleanly), `NatLabRockies/rdtools` (3), and `NatLabRockies/floris` (4). A [release check, 21 December 2026](oss-audits-2/REVIEW.md), reproduced all 15 on the current PyPI releases (LINOPY-03 only under opt-in semantics) and ranked them by reach: nine can silently change results. On release copies [all 15 fixes pass](oss-audits-2/REVIEW.md#fixes-on-the-releases); LINOPY-01 and -02 were hand-ported. Next: duplicate searches and contribution rules, then report only with owner approval.
- **Batch 3 — [`oss-audits-3/`](oss-audits-3/README.md)** (verified `2026-12-21` by separate AI verifier `oss-verifier`, **175 raw / 174 unique bugs across 18 audit subdirectories**; `175` gitignored local PR/issue drafts under `workspace/agy/oss_3/*/pr_drafts/`, `0` external GitHub mutations): spans grid/expansion optimizers, renewables/wind/PV/battery hybrids, district heating, climate emulators, GHG unit registries, and climate-risk/IAM tooling, plus two clean audits (`openscm-runner`, `pvlib-python` Wave 7), one build-blocked repo (`PyBaMM`, Rust `cargo>=1.89`), one 404 (`DIW-Berlin/emobpy`), and caught upstream duplicates dropped (e.g., `TemoaProject/temoa#375`/merged PR `#400` on `unstable`). Cross-cutting verified companion reports: A [release sample](oss-audits-3/RELEASE_SAMPLE.md) of 14 random cases all reproduced on current PyPI releases (95% interval for the batch: 76.8–100%). A [Top 25 release check](oss-audits-3/TOP25_RELEASE_CHECK.md) reproduced 21 of the 22 triage candidates not checked before; PP-09 is fixed in pandapower 3.5.6, so it is a `develop` regression.
  - [`FRESHNESS_AND_DEDUP.md`](oss-audits-3/FRESHNESS_AND_DEDUP.md) (`check_batch_inventory.py`) — live freshness check (`31/31` B1+B2 untouched) and programmatic hunk dedup (`DEM-01 == DEMAND-01`).
  - [`POLICY_COMPLIANCE.md`](oss-audits-3/POLICY_COMPLIANCE.md) (`check_pr_drafts.py`) — automated draft hygiene (`0` LLM co-author tags, `0` local paths, `0` missing non-default target branches), strict AI-policy / DCO / issue-first gates, and Top-10 Permissive + Top-10 Strict-Human-Rewrite priority lists.
  - Realistic full-scale benchmarks: [`IMPACT_BENCHMARKS.md`](oss-audits-3/IMPACT_BENCHMARKS.md) (`10` bugs), [`IMPACT_BENCHMARKS_2.md`](oss-audits-3/IMPACT_BENCHMARKS_2.md) (`11` bugs), and [`IMPACT_BENCHMARKS_3.md`](oss-audits-3/IMPACT_BENCHMARKS_3.md) (`11` bugs) — `32` benchmarked bugs distinguishing systemic distortions (`PVDEG-01`, `HOPP-01`, `OEMOF-03`, `OSCM-01`, `PYPSAEUR-02..05`, `DEMAND-02`, `TESPY-03`, `TEMOA-02`, `ENTSOE-01`) from reporting-only (`PP-04`, `SWITCH-04`, `URBS-04`, `OCHRE-09`, `FINE-09`) and conditional/measure-zero cases (`FAIR-02/03`, `OPENOA-03`, `PYPSA-04`).
  - [`HEAT_AND_CARBON_MODEL_RISKS.md`](oss-audits-3/HEAT_AND_CARBON_MODEL_RISKS.md) — cross-direction synthesis mapping verified Batch 1–3 bugs across 6 modeling stages onto P5 `industrial-heat/marginal/` heat-electrification and carbon-accounting pitfalls.
- **Batch 4** · [48 additional reproductions in 18 repositories](oss-audits-4/). A [release check, 21 December 2026](oss-audits-4/RELEASE_CHECK.md), reproduced 11 of the 12 triage candidates on current PyPI releases; OGE-01 has no release. FLUIDS-02 matches its own docstring and tests, so it should be raised as a convention question, and TEASER-01 changes only a reported total. On release copies all 11 fixes make their repros pass, and a [random sample of 8 of the other 36 cases](oss-audits-4/RELEASE_SAMPLE.md) also reproduces, and its fixes pass on release copies. Next: duplicate searches on development branches, then report only with owner approval.
- **Review of the 37 queued reports, 22 December 2026** · [TRIAGE_REVIEW.md](oss-audits-3/TRIAGE_REVIEW.md) keeps 26 for human review, rewrites three claims, holds seven and withdraws one. Report PUDL-01, PUDL-02 and the new silicone finding SIL-03 first, once the owner approves.
- **Unit errors in published PUDL data, 22 December 2026** · [A check of PUDL's tables](pudl-units/) found wrong units in five columns, including outage minutes given in hours and energy costs a million times too low. A sixth column contradicts its definition, and a seventh, real fuel prices, is empty for EIA's 2025 and 2026 outlooks. Patches for six were run on original files. PUDL's 2025 FERC plant tables also leave out about 40 GW of utility wind and solar, because FERC moved those plants to a new schedule. [The missing rows](pudl-units/ferc_renewables_2025.csv) are ready to use. [Similar checks on seven other datasets](pudl-units/OTHER_DATASETS.md) found that PowerGenome prices coal at $0 wherever EIA projects no coal use, which is most of the country by 2050. They found that NREL's 2025 Annual Technology Baseline swaps two residential solar cost series, which puts 2050 costs at least 12% too high in one scenario, and keeps outdated financing after that technology's tax credit ends. They also show that PyPSA-USA still uses a superseded large-nuclear cost that is 4.8% too high. CodeCarbon's Google Cloud figures are two editions old, and a patch is ready. ReEDS's plant costs match NREL's source. There was one minor error in PyPSA's technology data and nothing new in Our World in Data's files, although its public CO₂ file still understates regional totals including land use. Next, report the PUDL, PowerGenome and NREL findings once the owner approves.
- **Gas power labeled as coal in EIA's hourly data, 22 December 2026** · [Four US grid areas](hourly-fuel-labels/) still count converted units as coal, which could overstate their fossil CO₂ by about 8–15% in live trackers. Nevada corrected its label on 31 July 2026. [Two reports](hourly-fuel-labels/REPORTS.md) are written and on hold.
- **Battery charging counted as gas in California, 25 December 2026** · Until 15 December 2025, EIA's hourly gas figure for California's main grid [rose about 1 MWh for each MWh batteries charged](hourly-fuel-labels/CALIFORNIA_GAS.md). In 2025 it shows 11.1 GW of midday gas where smokestacks show 3.3 GW. Geothermal power appears to have been inside gas too. Do not compare the gas or total-generation columns across that date.

**Upstream PR status (checked read-only `2026-12-21`).** [`chengts95/rustpower#18`](https://github.com/chengts95/rustpower/pull/18) is **`MERGED`** (`2026-12-19T17:08:48Z`, `662024ff`). [`dclee131/PowerFlowCVXRS#4`](https://github.com/dclee131/PowerFlowCVXRS/pull/4) remains **`OPEN`** (no maintainer response yet).

**Next test.** For exact algebraic equality at moving-neutral unequal corners, test a compiled Gröbner/resultant backend or keep high-precision rational refinement for non-equality cases; await human/external review and upstream maintainer feedback on [dclee131/PowerFlowCVXRS#4](https://github.com/dclee131/PowerFlowCVXRS/pull/4), and owner authorization (plus human-authored rewrites for the `10` strict-AI repos and full `CLIMADA`/`ixmp4` CI) before opening any upstream issues/PRs from `oss-audits/`, `oss-audits-2/`, or `oss-audits-3/`.

- **Batch 4 — [`oss-audits-4/`](oss-audits-4/README.md)** (verified `2026-12-21` by separate AI verifier `oss-verifier`, **48 bugs across 6 subdirs / 18 previously unaudited repos**, bringing Batches 1–4 to **`254` raw / `253` unique bugs across `73` patch-bearing repos**; `48` gitignored local PR/issue drafts under `workspace/agy/oss-audits-4-drafts/`, `0` external GitHub mutations): spans `heat-buildings-process` (`12`: `biosteam`, `electrolyzer`, `ht`, `hplib`), `emissions-lca` (`8`: `open-grid-emissions`, `silicone`, `pymrio`, `brightway2-calc`), `grid-uc-expansion` (`15`: `Dispa-SET`, `gridpath`, `andes`, `pudl`), `solar-tea-buildings` (`4`: `gsee`, `TEASER`), `mv-grid-emissions` (`5`: `gridemissions`, `eeweather`), and `process-thermo` (`4`: `thermo`, `fluids`). Includes policy/license flags (`pudl` LLM policy, `pymrio` LGPL-3.0 issue-first, `eeweather` open `PR#116`, `gridemissions` >2.4-yr inactivity) and polite skips (`StorageVET`, `ProFAST`, `pvfactors`, `opendsm`). See [`oss-audits-3/OWNER_TRIAGE_PACK.md`](oss-audits-3/OWNER_TRIAGE_PACK.md) for the curated permissive triage pack. All Batch 4 items remain AI-authored local proposals pending explicit owner authorization.
