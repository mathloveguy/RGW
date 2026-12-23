# Independent power ranges on a resistive three-phase feeder

**Result R1 · Mathematical draft · Synthetic model · 12 December 2026**

[Overview](README.md) · [Checker](verify.py) · [Test inputs](cases.csv) · [Numerical enclosures](results.txt)

## Claim

For the model below, checking the eight corners suffices for a continuous rectangular range of injections in the stated domain. The maximum common independent export limit has a closed form. The import answer differs, and a box allowing both signs is a third problem.

This is a proposed reference case for testing algorithms. There is no claim of novelty, independent engineering validation, or permission to use these values in a network. An academic review of the assumptions and argument is welcome.

The [Lean verification](LEAN.md) covers the model, voltage-acceptable branch, rectangular corner reduction and exact limits. Its proof uses a current contraction and a finite secant bound in place of derivatives.

## 1. Model and scope

Use complex RMS voltages. Put $\omega=e^{2\pi i/3}$ and $u=(1,\omega^2,\omega)^T$. The balanced source is $s u$ with $220\le s\le240$ volts. Three identical phase resistances are $r>0$ ohms. A shared return path has effective resistance $\rho r$, $0\le\rho\le1$. The receiving neutral can shift for $\rho>0$. The endpoint $\rho=0$ represents a fixed neutral. A positive $P_i$ in watts means export, and negative means import. The model has constant real powers, no reactive power, no line reactance, no mutual impedance, no other loads and no controls.

With current directed toward the source on each phase, the neutral carries the sum in the opposite direction. Writing $V_i$ for phase-to-neutral voltage gives

$$
 I_i=P_i/\overline{V_i},\qquad
 V_i=s u_i+rI_i+\rho r\sum_j I_j.
$$

The only requirements are $200\le |V_i|\le260$ volts and negative-sequence voltage $N=|u^T V|/3\le B$ with $0<B\le1$ volt. The transpose is **without conjugation**. These are test assumptions. The model omits thermal limits, dynamics, protection, most power-quality criteria, load variability beyond the specified set and equipment tolerances.

Define $z=V/s$, $h=rI/s$, $t=rP/s^2$, $A=\mathrm{Id}+\rho\mathbf{1}\mathbf{1}^T$. For all independent ranges in this note require

$$
 |t_i|\le q=0.0141,\qquad
 h_i=t_i/\overline{z_i},\qquad z=u+A h,\qquad
 w=u^T h=u^T z .
$$

The last equality follows from $u^T u=u^T\mathbf{1}=0$. Consequently $N=s|w|/3$. Although the common term cancels from this expression, it affects the currents through the voltages.

## 2. Existence and all acceptable roots

For fixed $t$ the map $F(z)=u+A(t/\overline z)$ uses componentwise division. In the maximum norm it maps the closed polydisc $\|z-u\|_\infty\le0.07$ into itself. The image radius is at most $4q/0.93<0.07$. The Lipschitz constant satisfies

$$
 \alpha=4q/0.93^2<0.066.
$$

Here 4 bounds both row and column sums of $A$. The contraction theorem gives a unique fixed point in the polydisc. All its phase magnitudes lie between $220(0.93)=204.6$ and $240(1.07)=256.8$ volts.

**A failed imbalance test on this branch rules out every voltage-acceptable solution.** Any solution meeting the 200 V floor has $1/|z_i|\le240/200$. Thus its distance from $u$ is at most $4q(240/200)<0.07$, so it must be the same fixed point. Roots violating the floor need no classification.

## 3. Why corners suffice here

Treat complex variables as pairs of real variables. Since the state derivative has norm below one, the implicit function theorem gives smooth local dependence on the real powers. The fixed point is in the interior of the polydisc. Uniqueness identifies these local functions, including their extensions at the boundary.

Fix all but one coordinate $t_j$. Primes denote derivatives with respect to that coordinate. With $D=\mathrm{diag}(t_i/\overline{z_i}^2)$,

$$
 h'=e_j/\overline{z_j}-D\overline{z'},\qquad z'=A h'.
$$

The column sum bound gives $\|h'\|_1\le1/[0.93(1-\alpha)]<1.16$. Each entry of $A$ is at most 2, so $\|z'\|_\infty<2.32$. In $w'$ the first term has magnitude at least $1/1.07$ and the remainder at most $\alpha\|h'\|_1$. Therefore $|w'|>0.85$. Differentiating again gives

$$
 h_i''=-2\delta_{ij}\overline{z_i'}/\overline{z_i}^2
 +2t_i(\overline{z_i'})^2/\overline{z_i}^3
 -D_{ii}\overline{z_i''},\qquad z''=A h''.
$$

It follows that

$$
 |w''|\le\|h''\|_1\le
 \frac{2(2.32)/0.93^2+6q(2.32)^2/0.93^3}{1-\alpha}<6.4.
$$

Together with $|w|\le3q/0.93<0.046$ this gives

$$
 \frac{1}{2}(|w|^2)''=|w'|^2+\mathrm{Re}(\overline w w'')
 >0.85^2-0.046(6.4)>0.
$$

So squared imbalance is **strictly convex in each coordinate separately**. Holding the other coordinates fixed, one endpoint does at least as well as any interior point when maximizing. Repeat for all three coordinates to obtain a maximizing vertex. This proves the corner reduction even when the three intervals differ. Neither joint convexity nor monotonicity is assumed. The included command-line checker uses a common interval on all three phases. For differing intervals the [six mixed corners suffice and each can be needed](../grid-computation/README.md#which-corners-decide-unequal-customer-ranges).

## 4. Exact common one-direction limits

Let $k=3B/s$, $g(a)=a+(1+\rho)a^2$. The largest independent export limit, meaning every triple in $[0,L_+]^3$ is acceptable, is

$$
 L_+=\frac{s^2}{r}g(k)=\frac{3B}{r}\bigl(s+3B(1+\rho)\bigr).
$$

For imports define $L_-$ as a positive magnitude for the box $[-L_-,0]^3$. Set

$$
 X=\frac{k}{1+2\rho k+\sqrt{(1+2\rho k)^2+4\rho k}}.
$$

Then

$$
 L_-=\frac{s^2}{r}\left(
 \frac X2-(1+2\rho)X^2+
 \frac{3X}{2(1-4\rho X)}-\frac{3X^2}{(1-4\rho X)^2}\right).
$$

Both bounds apply through the endpoint. The exact formulas use no power-flow iteration. The normalized export limit is below $q$ since $k\le3/220$ and $\rho\le1$. The import limit will be at most $s^2[k-(1+\rho)k^2]/r$.

### Derivation

At a vertex of either one-direction cube, active phases have the same signed normalized power $t$ and the rest are zero. With zero or three active phases, $w=0$ by symmetry. With one active phase, current is aligned with its source phasor with signed magnitude $a$, where $t=g(a)$ and $|w|=|a|$. This follows by rotating that source phasor to 1 and using $t=h_i\overline{z_i}$ real. The current is small by Section 2.

With two active phases rotate the reference and permute the phases so their source phasors are $\exp(\pm i\pi/3)$ and the remaining one is $-1$. The measurement weights rotate and permute with them, which preserves $|w|$. By conjugation and exchange symmetry and uniqueness, $h_1=x+iy$, $h_2=x-iy$, $h_3=0$. Then

$$
 z_1=1/2+(1+2\rho)x+i(\sqrt3/2+y),\qquad
 y=\frac{\sqrt3 x}{1+4\rho x}.
$$

Indeed the imaginary part of $h_1\overline{z_1}=t$ vanishes. Since $\mathrm{Re}(z_1)>0$, $x$ has the sign of $t$ and $|x|\le q/0.93<0.016$. The real part gives $t=T(x)$, where

$$
 T(x)=x/2+(1+2\rho)x^2+\frac{3x}{2(1+4\rho x)}+\frac{3x^2}{(1+4\rho x)^2}.
$$

The imbalance magnitude is $|w|=|x-\sqrt3 y|=|f(x)|$ with

$$
 f(x)=\frac{2x(1-2\rho x)}{1+4\rho x}.
$$

The key identity, obtainable by clearing the positive denominator, is

$$
 T(x)-g(f(x))=
 \frac{4\rho x^2(1+14\rho x+6x+4\rho^2x^2)}{(1+4\rho x)^2}\ge0 .
$$

The parenthesis is at least $1-20(0.016)>0$. The inequality is strict for nonzero power with $\rho>0$. Since $g$ increases on $[-0.046,0.046]$, which contains both $a$ and $f(x)$, we get $f(x)\le a$.

* For **exports**, $0\le f(x)\le a$. One active phase is worst. It reaches the limit at $a=k$. Independently, any acceptable single active phase has $|I|\le 3B/r$ and $|V|\le s+(1+\rho)r|I|$, excluding every larger export ceiling.
* For **imports**, $f(x)\le a\le0$. Two active phases are worst, strictly so for $\rho>0$ and nonzero power. The function $x(t)$ is continuous and injective, because $t=T(x)$ determines $t$ from $x$. It increases since it preserves sign and vanishes at zero. Also $f'(x)=2(1-4\rho x-8\rho^2 x^2)/(1+4\rho x)^2>0$ here. From $t=0$ down to $t=g(-k)$ the signed two-phase response therefore reaches $-k$ exactly once. Solving $f(-X)=-k$ yields the displayed $X$ and $L_-=-s^2 T(-X)/r$. Any larger import cube contains a two-phase point just beyond the threshold still within the proof domain. Section 2 excludes any other acceptable root there.

If $\rho=0$ the one- and two-phase values tie for either direction. For $s=230$, $r=0.4$, $B=1$ the formulas recover the independent 1,747.5 W export and 1,702.5 W import limits of the [fixed-neutral analytic reference](https://github.com/frederikgeth/PowerOptLab.jl/blob/4dc76ca9eb72edafc4afdbf51f582837c34097bd/docs/src/tutorials/doe_analytic_reference.md). For $\rho=1$ the corresponding values become 1,770 W and approximately 1,660.80712 W. The single-phase import calculation alone would give 1,680 W.

**Sensitivity example.** If $s$ varies in [220,240], $r$ in [0.38,0.42] and $\rho$ in [0,1] independently while $B=1$, the export formula increases with $s$ and $\rho$ and decreases with $r$. Thus a common guarantee over this entire illustrative parameter set is exactly $3(220+3)/0.42=11150/7$ W per phase. The example illustrates dependence on assumptions. No uncertainty distribution or measured operating range is implied.

## 5. Mixed signs and machine-checkable enclosures

**13 December 2026 extension.** [The exact signed threshold](SIGNED.md) uses §§1–3 to order the two mixed corners, derive the cap as a root of a polynomial of degree at most four and prove parameter monotonicity. The [one-corner result](FRONTIER.md) extends the ordering to every common interval and gives the largest upper endpoint for a fixed lower endpoint. The independent enclosure method below still checks all corners.

The checker uses Section 3 directly. It does not plug in the closed-form capacities. At each corner it computes a rounded candidate in the field of rational combinations $a+b\omega$, then recomputes the exact residual. In this field $|a+b\omega|^2=a^2-ab+b^2$ and $\omega^2=-1-\omega$. All square-root enclosures use integer square roots with outward rounding.

If the candidate $\hat z$ lies in the polydisc, the true solution is within $\|F(\hat z)-\hat z\|_\infty/(1-\alpha)$ in maximum norm. Multiplying that radius by $s$ bounds the error in the voltage imbalance, since the three weights have unit magnitude and the measurement divides by three. If the enclosure satisfies $\mathrm{lo}\le B<\mathrm{hi}$, the checker returns `UNRESOLVED`. This does not imply nonexistence.

For the shared-neutral example at $s=230$, $r=0.4$, $\rho=B=1$, the saved [results](results.txt) certify the cube $[-856.60045,856.60045]^3$ W. At magnitude 856.60046 W the corner with two importing and one exporting exceeds the limit. Inclusion of nested cubes gives a rigorous bracket for the symmetric ceiling. The many decimal places describe numerical resolution in this exact synthetic model. They carry no physical accuracy claim.

The arithmetic tool checks constants and bounds conditional on this derivation. It does not formally verify the proof, establish prior-art priority, or evaluate the practicality of the model.
