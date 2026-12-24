# R5 · Is the mean phase resistance enough?

**No.** At 850 W per phase the equal-resistance model passes. Two imports of 850 W on 0.38 and 0.40 Ω phases together with one export of 850 W on the 0.42 Ω phase breach 1 V, despite the same mean resistance. Keep the neutral at 0.40 Ω throughout.

| Allowed phase resistances (Ω) | Worst negative sequence at ±850 W | Largest common symmetric cap per phase |
|---|---:|---:|
| All 0.40 | 0.99223928 V | [856.60045, 856.60046] W |
| Each 0.38–0.42 with mean 0.40 | 1.00369573 V | [846.88886, 846.88887] W |
| Each 0.38–0.42 independently | 1.04187267 V | [816.07323, 816.07324] W |

From the root, run [`python3 projects/grid-envelopes/unequal.py`](unequal.py) for outward rational enclosures and [`python3 projects/grid-envelopes/neutral.py`](neutral.py) for a separate floating-point current-balance replay. The latter gives 1.0036957316817 V for the failing triple. This AI-derived extension and its AI review concern a synthetic resistive circuit. No field calibration or operational recommendation is implied.

**Unequal reactances matter too.** [A follow-up](UNEQUAL_REACTANCE.md) finds that using the mean reactance allows 4.0% too much power when phases differ by 20% at a reactance/resistance ratio of 0.25. The worst export then sits on the middle reactance.

## Why finitely many tests cover both continuous ranges

Use the [R1 specification and notation](THEOREM.md#1-model-and-scope) with $s=230$ V, $B=1$ V and resistance unit $r_0=0.4$ Ω. The only change is the phase resistances $r_i=r_0d_i$, with $0.95\le d_i\le1.05$. Set $D=\operatorname{diag}(d)$, $A=D+\mathbf1\mathbf1^T$, $t_i=r_0 P_i/s^2$ and $p=r_0 L/s^2\le q=0.0141$. Then

$$
h_i=t_i/\overline{z_i},\qquad z=u+Ah,\qquad w=u^Tz=u^TDh,\qquad N=s|w|/3 .
$$

The zero cube is trivial. Take $p>0$. Row and column sums of $A$ are at most 4.05. With $m=0.93$, the image radius $4.05q/m<0.07$ and contraction factor $4.05q/m^2<\alpha=0.067$ give the same unique high-voltage branch as in R1. Every solution above the 200 V floor is within $4.05q(230/200)<0.07$ of $u$ in maximum norm, and this whole ball satisfies the voltage limits. The contraction also gives smooth dependence by the implicit function theorem.

### Power vertices

Fix $D$ and differentiate in one $t_j$. Write $T=\operatorname{diag}(t_i/\overline{z_i}^2)$. As in [R1 §3](THEOREM.md#3-why-corners-suffice-here), $h'=e_j/\overline{z_j}-T\overline{z'}$ and $z'=Ah'$. Hence

$$
\|h'\|_1\le\frac1{m(1-\alpha)}<1.16,\quad
\|z'\|_\infty<2.05(1.16)<2.38,\quad
|w'|\ge\frac{0.95}{1.07}-1.05\alpha(1.16)>0.80.
$$

Differentiating once more gives
$|w''|\le 1.05\|h''\|_1\le 1.05[2(2.38)/m^2+6q(2.38)^2/m^3]/(1-\alpha)<6.9$.
Since $|w|\le3(1.05)p/m<3.39p<0.048$, half the second derivative of $|w|^2$ exceeds $0.8^2-0.048(6.9)>0$. Move each power to an endpoint without decreasing the maximum.

### Resistance vertices

Now $t_i=\sigma_i p$ with $\sigma_i\in\{-1,1\}$. Vary $d$ along a single coordinate or a transfer between two coordinates. Write $E=D'$ with diagonal $\delta=e_i$ or $e_i-e_j$ respectively. Primes now refer to this variation. We have

$$
z'=Eh+Ah',\quad h'=-T\overline{z'},\qquad
z''=2Eh'+Ah'',\quad h''_i=2t_i(\overline{z'_i})^2/\overline{z_i}^3-(T\overline{z''})_i.
$$

In the maximum norm these imply

$$
\|z'\|_\infty\le\frac{p}{m(1-\alpha)}<1.16p,\quad
\|h'\|_\infty<1.35p^2,\quad
\|h''\|_\infty\le\frac{2(1.16)^2/m^3+2(1.35)/m^2}{1-\alpha}p^3<7p^3 .
$$

Write $H=w/p$ and $H_0=\sum_i d_i\sigma_i u_i^2$. Each $h_i/p$ differs from $\sigma_i u_i$ by at most $0.07/m$. Thus

$$
|H'-H_0'|\le 2(0.07)/m+3(1.05)(1.35)q<0.211,\quad
|H''|\le[4(1.35)+3(1.05)(7)q]p<5.72p .
$$

The leading derivative $H_0'$ has magnitude 1 for a single coordinate and either 1 or $\sqrt3$ for a transfer by the 120° spacing. So $|H'|>0.78$ and $|H'|^2+\operatorname{Re}(\overline H H'')>0.78^2-3.39(5.72)q>0$.

With independent resistances, move each to an endpoint. With fixed sum 3, transfer between any two interior coordinates until one reaches its bound, choosing the better endpoint. Repetition leaves at most one interior coordinate, forcing a permutation of $(0.95,1,1.05)$. The checker evaluates all 8 or 6 resistance vertices against all eight power corners. It uses $u^Tz$ in the residual enclosure. Nested power cubes then give the cap brackets.

### Which phase should carry the largest resistance?

A further reduction is possible. Since $|H-H_0|<0.238$, comparison with $d=(1,1,1)$ gives $|H|<0.388$ at uniform signs and $1.612<|H|<2.388$ at mixed signs. Call the phase with the single opposite sign $i$, the others $j,k$. For a single coordinate increase or a transfer $e_i-e_j$, $|H_0'|=1$. The error in $\operatorname{Re}(\overline H H')$ relative to its leading value is below $0.238+2.388(0.211)<0.743$. The leading values for increasing $i$, increasing $j$ and transferring from $j$ to $i$ are

$$
 d_i+(d_j+d_k)/2,\qquad d_j+(d_i-d_k)/2,\qquad d_k+(d_i-d_j)/2 .
$$

Each is at least 0.90. Thus unconstrained resistances are worst at all three maxima. With the fixed mean, increase the singleton resistance to its maximum first, then use transfer convexity on the other two. This conclusion uses the symmetric power bounds and exact source angles. The checker does not assume this ordering.

### Why the single opposite sign is export

By cyclic rotation place the singleton on phase 1. Set $\sigma=(1,-1,-1)$, $b=\sigma\odot u$ and use componentwise multiplication and division below. For $\tau=\pm p$, put $f_\tau=h(\tau\sigma)/\tau$. Then

$$
 f_\tau=b/(1+g_\tau),\qquad g_\tau=\tau u\odot\overline{Af_\tau}.
$$

Use the maximum norm. We have $\|g_\tau\|\le0.07$ and $\|f_\tau-b\|\le0.07/0.93$. Consequently $\|g_++g_-\|\le 2p(4.05)(0.07)/0.93<0.009$. The product $J=(1+g_+)(1+g_-)$ has $\|J-1\|<0.014$ and each component has magnitude at least $0.93^2$.

Let $M=(f_++f_-)/2$ and $K=(f_+-f_-)/(2p)$. Adding the fractions gives $\|M-b\|\le (0.009/2+0.07^2)/0.93^2<0.011$. Subtraction yields $K=-b\odot u\odot\overline{AM}/J$. Since $\sum b_i=2$, $\|Ab\|\le3.05$. Therefore $K_0=-b\odot u\odot\overline{Ab}$ satisfies

$$
\|K-K_0\|\le [4.05(0.011)+3.05(0.014)]/0.93^2<0.102 .
$$

Write $E_0=u^TDM$, $E_1=u^TDK$. Then $|E_0-2|<0.15+3.15(0.011)<0.185$. Also $u^TDK_0=-\sum d_i^2u_i^2-2\sum d_i\sigma_i$, so $|E_1-2|<3(0.1025)+6(0.05)+3.15(0.102)<0.93$. Thus $\operatorname{Re}(\overline{E_0}E_1)>4-2(0.185)-2.185(0.93)>0$, giving $|E_0+pE_1|>|E_0-pE_1|$.

Hence one export on the highest resistance and two imports attain the maximum for each uncertainty set. The two orders of the remaining phases agree by conjugation. The full vertex check above remains independent of this last reduction.

## Continuous branch and bound, 14 December 2026

[`bnb_caps.py`](bnb_caps.py) checks both R5 caps without the vertex arguments above. It encloses the fixed point over sub-boxes of powers and resistances, moves coordinates whose interval partial derivative has one sign, and bisects the rest. The hexagon of resistance triples with mean 0.40 Ω is covered exactly by three rhombi. It certifies ±846.88886 W in 1,966 boxes and ±816.07323 W in 1,229, and finds the failing vertices above at 846.88887 and 816.07324 W. See [the method](SIGNED.md#continuous-check-by-branch-and-bound).

## Independent replay, 14 December 2026

[`unequal_replay.py`](unequal_replay.py) shares no code with `unequal.py` or `verify.py`. It works in volts and amperes, solves each vertex by Newton's method at 40 significant digits and searches the continuous sets from random starts. Run `python3 projects/grid-envelopes/unequal_replay.py` from the root. It takes under two minutes.

- **Vertices and caps.** The three ±850 W maxima agree with the table to all printed digits, with residuals below 2 × 10⁻³⁹ V. The worst fixed-mean vertex puts the export on 0.42 Ω and the imports on 0.38 and 0.40 Ω. Bisection on the vertex maximum gives caps of 856.60045024, 846.88886515 and 816.07323758 W, each inside its bracket.
- **Continuous search.** For each set, 400 SLSQP runs over powers and resistances, the fixed mean imposed as an equality, found nothing above the vertex maximum at 850 W or at the upper cap bracket. The best points were vertices, agreeing to within 6 × 10⁻¹⁴ V of floating-point noise.
- **Derivative bounds.** At 300 random resistances, power corners and loads between 0.2q and q, central differences gave at most 0.105 for $|H'-H_0'|$ (bound 0.211) and 2.43 for $|H''|/p$ (bound 5.72). These were taken along single-coordinate and transfer directions. Along the singleton-ordering moves the smallest $\operatorname{Re}(\overline H H')$ was 0.767, against the guaranteed 0.157. Along single powers, half the second derivative of $|w|^2$ was at least 0.784, against 0.31.

This is a separate AI check of the same model with ordinary floating-point and high-precision arithmetic, not an interval certificate. Sampling cannot prove the derivative bounds. No independent human review has been made.

## Line-by-line recheck and range of the argument, 24 December 2026

[`unequal_constants.py`](unequal_constants.py) recomputes every numeric bound above in exact rational arithmetic, as a function of the resistance spread $\varepsilon$ ($1-\varepsilon\le d_i\le1+\varepsilon$), the power bound $q$ and the ball radius. Run `python3 projects/grid-envelopes/unequal_constants.py`. It takes about a second.

- **All 26 printed constants are valid at 5%, and the four closing inequalities hold.** Each rounded constant bounds its exact value on the correct side. The margins are 0.309 for power vertices, 0.335 for resistance vertices, 0.157 for the singleton ordering and 1.598 for the export singleton. A separate reading of each derivation step, including the transfer derivative and the singleton ordering, found no gap.
- **The argument as written closes for any spread up to 9.24%.** Every bound grows with $\varepsilon$ and every leading term shrinks, so one check at the endpoint covers the range. The steps stop closing at different spreads: power vertices at 18.55%, the singleton ordering at 10.33% and the export singleton at 9.24%. The resistance-vertex step still closes at 30%, and mixed signs provably beat uniform signs up to 24%. Using the smallest admissible ball, radius $1.15(4+\varepsilon)q$, moves 9.24% only to 9.43%.
- **Comparing the two mixed patterns vertex by vertex reaches further.** The last proof bounds $E_0$ and $E_1$ around their equal-resistance values. At a resistance vertex their leading values are known exactly, and the same remainders then give the ranges below.

| Statement | Proved for spreads up to | Step that stops it |
|---|---:|---|
| Fixed mean: the worst point has one export and two imports | 18.55% | power vertices |
| Fixed mean: and the export is on the largest resistance | 10.33% | singleton ordering |
| Independent: all three resistances at the maximum, one export | 10.33% | singleton ordering |

These limits belong to the bounds, not to the circuit. The vertex comparison alone holds to 22.8% for all six fixed-mean permutations.

### The export rule is not universal

With the mean fixed, floating-point evaluation of all 48 vertices finds one export on the largest resistance and two imports worst up to a spread of 28.26% at $p=q$ and 28.69% as $p\to0$. From there to the 30% tested, the worst vertex has one import on the largest resistance and two exports. At 30% and $p=q$ the two patterns give 2.3488 V and 2.3451 V. With independent resistances the export pattern stays worst at every spread tested, up to 30%.

The small-power threshold has a closed form. Put the single opposite sign on a phase of relative resistance $x$, with the other two at $y$ and $z$. The leading terms of $E_0$ and $E_1$ in the last proof are $E_0=x-y\omega-z\omega^2$ and $E_1=-(x^2+y^2\omega+z^2\omega^2)-2(x-y-z)$, so

$$
\operatorname{Re}(\overline{E_0}E_1)=\Bigl[x+\tfrac{y+z}{2}\Bigr]\Bigl[-x^2+\tfrac{y^2+z^2}{2}-2x+2(y+z)\Bigr]+\tfrac34(z-y)(z^2-y^2).
$$

For $(x,y,z)=(1+\varepsilon,\,1-\varepsilon,\,1)$ this is $4-13\varepsilon-3\varepsilon^2-\varepsilon^3$. It changes sign at the real root of $\varepsilon^3+3\varepsilon^2+13\varepsilon=4$, about 0.2869. With all three resistances at $1+\varepsilon$ it is $4(1+\varepsilon)^2$, which never changes sign. Run the script with `--sample` to reproduce the vertex comparison, the two voltages and the crossing.

So "export on the largest resistance" is proved to 10.33% by this written argument, observed to about 28% and reversed from about 28.7% to the 30% tested, for a fixed mean. The [certificate below](#certified-range-by-branch-and-bound-24-december-2026) now covers it to 28.25%. Above 18.55% this chain no longer proves the power-vertex reduction, so the comparisons beyond it cover vertices only.

A separate AI check with its own code reproduced the crossings (0.28255 at $p=q$, 0.28688 at $p=0.001q$), both voltages and the cubic by hand, re-derived each parametrised bound, and sampled the derivative bounds at 9%: the largest $|H'-H_0'|$ was 0.108 against a bound of 0.212. It did not sample $H''$, and it preceded the vertex-by-vertex table. This is an AI recheck of arithmetic and derivations in a synthetic resistive circuit. It is not an expert review and says nothing about measured resistance spreads.

## Certified range by branch and bound, 24 December 2026

**With a fixed mean, "one export on the largest resistance and two imports" is now certified as the worst case for every spread up to 28.25%, and the reversal is certified from 28.7% to 30%.**

[`unequal_bnb.py`](unequal_bnb.py) covers the full nonlinear model of this note: neutral fixed at 0.40 Ω, relative resistances $d_i\in[1-\varepsilon,1+\varepsilon]$ and all powers $|t_i|\le p$. It treats every $0<p\le q=0.0141$, which is ±1864.7 W per phase at 0.40 Ω and 230 V. The ±850 W example is inside that range. The maximum is over the whole continuous set of powers and resistances. It is unique up to relabelling phases, which leaves $|w|$ unchanged.

- **Independent resistances, $\varepsilon\le0.30$.** The worst case is one export and two imports with all three resistances at $1+\varepsilon$.
- **Fixed mean, $\varepsilon\le0.2825$.** The worst case is one export on $1+\varepsilon$ and two imports on $1$ and $1-\varepsilon$.
- **Fixed mean, $0.287\le\varepsilon\le0.30$.** The worst case is one import on $1+\varepsilon$ and two exports on $1$ and $1-\varepsilon$.
- **Where the fixed-mean rule first fails.** At each of these two powers the rule holds below a narrow interval and fails from there to 30%. At ±850 W the switch lies in $[0.2859861,\,0.2859862]$. At $p=q$ it lies in $[0.2825500,\,0.2825501]$.

| Claim, for all $p\le q$ | Previously proved to | Now certified to | Sampling suggests |
|---|---:|---:|---|
| Fixed mean: one export and two imports | 18.55% | 28.25% | 28.255% at $p=q$ |
| Fixed mean: and the export is on the largest resistance | 10.33% | 28.25% | 28.255% at $p=q$ |
| Fixed mean: import on the largest resistance is worst | not proved | from 28.7% to 30% | from about 28.69% as $p\to0$ |
| Independent: one export, all resistances at the maximum | 10.33% | 30% | at least 30% |

### Method

The script encloses the fixed point and its derivatives over whole boxes of powers and resistances. It uses integer interval arithmetic with outward rounding, and splits a box when the sign is not yet decided. The steps are:

1. The ball of radius 0.07 around $u$ still contains exactly one solution, and every solution above 200 V, for $\varepsilon\le0.30$.
2. $|w|^2$ is strictly convex in each single power, so the powers can be taken at $\pm p$. This removes the 18.55% limit. The old proof bounded $w$, $w'$ and $w''$ separately at their worst; the boxes keep them together.
3. Equal signs give $|w|/p<1.5$ for any resistances. One export at the claimed worst-case resistances gives more than 1.5, so equal signs cannot be worst.
4. With independent resistances and mixed signs, $|w|^2$ increases in each $d_i$. So all three go to the maximum.
5. With a fixed mean and mixed signs, $|w|^2$ is strictly convex along transfers between two phases. So the resistances are a permutation of $(1-\varepsilon,1,1+\varepsilon)$.
6. With one export, all placements tie at $\varepsilon=0$. The lead of the largest resistance over the other two placements has a positive derivative in $\varepsilon$ up to 0.30. This removes the 10.33% limit.
7. Flipping all signs changes $|w|^2$ by $4p^3\operatorname{Re}(\overline{E_0}E_1)$, with $E_0,E_1$ as above. The sign of this product is certified at each placement. It is always positive for the middle and smallest resistance, so an import there never wins. On the largest resistance it changes sign, which gives the switch.

### Limits

- For powers other than the two listed, the switch is only known to lie between 28.25% and 28.7%. A single switch is not proved there. At the two listed powers, a single crossing inside the $10^{-7}$ bracket is not certified either.
- Nothing is certified above 30%. The ball argument in step 1 stops at about 31.7% for $p=q$.
- The result locates the worst case. It does not say the 1 V limit is met. At ±850 W the limit is already breached at a 5% spread.
- This is an AI derivation for a synthetic resistive circuit with a fixed neutral. A second AI session read the script line by line, tested its interval routines against random inputs, checked that the seven steps imply the claims and searched for counterexamples with its own solver and local optimisation. It found none and corrected step 3 and the headline. The session that commissioned both reran the script and reproduced the two crossings (0.2825500 and 0.2859862) with a third short solver. No person has reviewed it. It says nothing about measured resistance spreads.

### Reproduce

Run `python3 projects/grid-envelopes/unequal_bnb.py` from the root. It needs only the Python standard library (3.9 or later). It took 27 seconds and 18 MB on a shared laptop, and prints PASS or FAIL for each step.

As a separate check, a floating-point Newton solver in watts and volts searched 50,000 random points for each resistance set at nine spreads and both powers. No point exceeded the certified pattern, and its crossings were 0.28598616 and 0.28255004. Finite differences agreed with the enclosed derivatives at 200 random points per formula. That check is sampling, not part of the certificate, and its scripts are not in the repository.
