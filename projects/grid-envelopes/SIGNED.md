# Exact signed cap for R1

**13 December 2026 · AI derivation, conditional on [R1 §§1–3](THEOREM.md).** Set $k=3B/s$. For $0<p=rL/s^2\le q$, the worst point of $[-L,L]^3$ is a permutation of $(+L,-L,-L)$. The opposite pattern ties only when $\rho=0$.

Run [`python3 projects/grid-envelopes/signed.py`](signed.py) from the root to bracket the algebraic threshold and check both endpoints with the contraction method.

[Lean now checks](LEAN.md) the unique root, the equivalence with physical feasibility for every signed limit and both numerical brackets in this note. It uses the R10 ordering and a direct comparison of scaled currents to handle parameter uncertainty.

## Comparing the corners

By separate convexity it suffices to check corners. The two uniform corners give zero since all currents are the same real multiple of their respective source phasors. Cycling phases and rotating the reference back preserves the measurement magnitude. It suffices to consider normalized injections $(t,-t,-t)$ with $t=\pm p$. Conjugation and exchanging the last two phases preserve this problem. By uniqueness, $x=\rho\sum_i h_i$ and $a=h_1$ are real. Since $h_j\overline{u_j+x}=t_j-|h_j|^2$ is real, write $h_j=-v(u_j+x)$ for $j=2,3$, with the same real $v$. Define $d=1-x+x^2$. Then

$$
 a(1+x+a)=t=dv(1-v),\qquad
 w=a+(1+x)v,\qquad
 x=\rho[a+(1-2x)v]=\rho(w-3xv).
$$

We have $|x|\le3q/0.93<0.05$ and $|a|,|v|<0.02$ from $|h_j|\le q/0.93$ and $|u_j+x|\ge0.95$. For any trial $x\in[-0.05,0.05]$, each scalar equation has a unique root in $(-0.02,0.02)$ by monotonicity and endpoint substitution. Both roots and $w$ have the sign of $t$. At an actual solution $x$ also has that sign if $\rho>0$.

Regard $x$ as independent and hold $t$ fixed. Implicit differentiation gives

$$
 \frac{1}{t}\frac{\partial w}{\partial x}
 =-\frac{1}{(1+x+a)(1+x+2a)}+
 \frac{1}{d(1-v)}+\frac{(1+x)(1-2x)}{d^2(1-2v)}
 \ge -\frac{1}{0.93\cdot0.91}+\frac{1}{1.06\cdot1.02}+
 \frac{0.95\cdot0.90}{1.06^2\cdot1.04}>0 .
$$

Thus $|w|$ increases with $x$ for either sign. At $x=0$ both magnitudes equal $(\sqrt{1+4p}-\sqrt{1-4p})/2>2p$, by rationalizing and strict concavity of the square root. A moving neutral therefore increases the magnitude for $t=p$ and decreases it for $t=-p$. In particular, the maximum $W(p)$ exceeds $k$ already at $p=k/2<q$.

## Algebraic threshold

The maximum is continuous and strictly increasing from zero. Indeed, every point of a smaller cube is interior to a larger cube, and separate strict convexity in §3 rules out an interior maximizer of $|w|^2$. At the unique crossing $W(p)=k$, $t=p$ and $0<v<k$ since $a>0$, $x\ge0$. Put $y=\rho k$, $D=1+3\rho v$. Substituting $x=y/D$ and $a=k-(1+x)v$ gives the quartic

$$
 Q(v)=k[(1-2v)D(D+y)+kD^2]-v(1-v)(2D^2+yD+2y^2)=0 .
$$

Conversely, any root in $(0,k)$ reconstructs $0\le x\le k$, $|a|\le k$, $0<p=dv(1-v)<k<q$, and $|z_j-u_j|\le2k<0.07$. Hence it gives the physical branch at the crossing. Uniqueness of that branch and the crossing imply uniqueness of this root. The endpoint signs follow from $Q/D^2=a(1+x+a)-dv(1-v)$, which is positive at $v=0$ and negative at $v=k$.

The exact cap is $L_\pm=(s^2/r)dv(1-v)$. Any larger cube contains a violation still inside the proof domain. For bisection, $dv(1-v)$ increases on $[0,k]$ because $x=y/D$ is nonincreasing and below $1/2$. At $s=230$, $r=0.4$, $\rho=B=1$, rational bisection gives $856.600450240132$–$856.600450240133$ W. The R1 contraction checker independently certifies the lower endpoint and rejects the upper endpoint, using these exact decimals in `verify.py --box -L L`. Its displayed bounds round outwards to ten decimal places.

## Parameter dependence

At fixed $p>0$ on the winning branch, $x(\rho)$ is continuous and injective since $a,v$ at given $x$ determine $\rho=x/[a+(1-2x)v]$. As $x(0)=0$ and $x(\rho)>0$ otherwise, $x$ and $W$ strictly increase with $\rho$. The cap therefore decreases with $\rho$.

For $\sigma=(1,-1,-1)$, differentiating in $p$ as in §3 gives
$\|h'\|_\infty\le 1/[0.93(1-\alpha)]<1.16$ and
$\max_i|h_i'-\sigma_i u_i|\le0.07/0.93+0.066(1.16)<0.16$.
Since $\sum_i\sigma_i u_i^2=2$ and $W=w$ here, $1.5<W'<2.5$. Thus $2pW'>3p>2.5p\ge W$. At fixed $B$ the derivative of $L_\pm$ in $s$ is $s(2p-W/W')/r>0$. The cap decreases in $r$ directly.

For $s\in[220,240]$ V, $r\in[0.38,0.42]$ Ω, $\rho\in[0,1]$ and fixed $B=1$ V, the tight common signed cap occurs at $s=220$, $r=0.42$, $\rho=1$, $B=1$. It is between $780.084606125543$ and $780.084606125544$ W. These digits distinguish algorithms on synthetic inputs. They do not represent measurement precision. A [branch-and-bound check](#continuous-check-by-branch-and-bound) over the whole parameter box confirms 780.0846 W and the corner of the first violation.

## Computer algebra check

**14 December 2026 · AI script using SymPy 1.14.** [`signed_cas.py`](signed_cas.py) hands the algebra above to an established computer algebra system. SymPy first confirms that the form $h_1=a$, $h_j=-v(u_j+x)$ satisfies the full complex corner equations and $w=k$ exactly, modulo the four real equations. A lexicographic Gröbner basis then eliminates $a$ and $x$. Its polynomial in $v$ is a constant multiple of $Q(v)$, and its polynomial in $t$ has degree four, or two when $\rho=0$. Sturm counting finds exactly one root in $(0,q]$, and exact rational refinement isolates it to $10^{-30}$.

| Case | Cap from the isolated root (W) | `signed.py` bracket (W) |
|---|---|---|
| 230 V, 0.4 Ω, $\rho=1$ | 856.600450240132251 | 856.600450240132–856.600450240133 |
| 230 V, 0.4 Ω, $\rho=0$ | 862.426627313883439 | matches $3B\sqrt{s^2-9B^2}/(2r)$ |
| 220 V, 0.42 Ω, $\rho=1$ | 780.084606125543618 | 780.084606125543–780.084606125544 |

At each root the rebuilt branch has $0<v<k$, $|a|,|v|<0.02$ and $|x|<0.05$, as the converse argument above requires. Deliberately altering the ansatz or the quartic makes the script fail. This confirms the reduction, the elimination and the digits with tools outside this repository. It does not check §3's corner reduction or the comparison of the two mixed corners, which rest on the AI proof and the [branch-and-bound check](#continuous-check-by-branch-and-bound).

## Continuous check by branch and bound

**14 December 2026 · AI implementation of a second argument.** [`bnb_caps.py`](bnb_caps.py) certifies the cap without §3's separate convexity or the corner comparison above. Over the whole box it first checks §2's domain numerically. The map sends the radius-0.07 rectangle about $u$ into itself, contracts there with factor at most 0.032 (0.048 for the R10 box), and every solution above 200 V lies within 0.030 (0.046) of $u$. It then encloses the fixed point over sub-boxes of powers by interval iteration from that rectangle. A box is accepted when the interval bound on $|w|^2$ is at most $k^2$. Otherwise any power whose interval partial derivative of $|w|^2$ has one sign moves to the endpoint that increases it, and a box with no such power is bisected. Arithmetic is IEEE double with every result widened by one unit in the last place, and inputs are exact decimals enclosed outward.

| Case | Certified box (W) | Boxes | Failing point (W) |
|---|---|---:|---|
| R1, equal phases | $[-856.60045, 856.60045]^3$ | 124 | two imports and one export of 856.60046 |
| [R10](FRONTIER.md), imports to 1,300 W | $[-1300, 384.205611]^3$ | 125 | two imports of 1,300 and one export of 384.205612 |
| [R5](UNEQUAL.md), mean 0.40 Ω | $[-846.88886, 846.88886]^3$ with every admissible resistance triple | 1,966 | export on 0.42 Ω, imports on 0.38 and 0.40 Ω, all of 846.88887 |
| R5, each 0.38–0.42 Ω | $[-816.07323, 816.07323]^3$ with every resistance triple | 1,229 | two imports and one export of 816.07324, all phases 0.42 Ω |
| R1 over $s$ 220–240 V, $r$ 0.38–0.42 Ω, $\rho$ 0–1 | $[-780.0846, 780.0846]^3$ with every $(s, r, \rho)$ | 1,996 | one export and two imports of 780.0847 at 220 V, 0.42 Ω, $\rho=1$ |

Each failing point is a thin enclosure above $k^2$, and the same search over the slightly larger box also fails. The last row works in physical units, with $t=rP/s^2$ and $N^2=s^2|w|^2/9$, and treats $s$, $r$ and $\rho$ as coordinates like the powers. Double precision resolves that cap only to $10^{-4}$ W, within the exact bracket [above](#parameter-dependence). The rows reproduce the brackets of the corner proofs and the monotonicity in $s$, $r$ and $\rho$, which answers the [open question](NEXT.md#best-next-question) of a continuous certificate for these boxes. The two methods share the model statement and the authoring AI, so this is not independent review.

## Formal SMT check (QF_NRA)

**15 December 2026 · Separate AI check using Z3 5.5.0.** [`signed_z3.py`](signed_z3.py) encodes the polynomial and rational-function inequalities of [R1 §§2–4](THEOREM.md), [this note](#comparing-the-corners), [R10](FRONTIER.md) and [R5](UNEQUAL.md) in the decidable theory of real closed fields (`QF_NRA`, solved by Z3's exact nonlinear real arithmetic engine `nlsat`). Run with `uv run --with z3-solver python3 projects/grid-envelopes/signed_z3.py` (under 0.5 s).

- **25 lemmas proved `unsat`** (no counterexample exists anywhere in the real domain):
  - **R1 §§2–4 (8 lemmas):** self-map radius $4q/0.93<0.07$, contraction factor $4q/0.93^2<0.066$, voltage band $200<s|z|<260$ on $[220,240]\times[0.93,1.07]$, uniqueness entry into the radius-0.07 ball, derivative bounds $|w'|>0.85$ and $|w''|<6.4$, §3's separate strict convexity $|w'|^2-|w||w''|>0$ (the key inequality behind the corner reduction), and §4's one-direction identity.
  - **Signed cap (10 lemmas):** scalar monotonicity and range coverage of $a(1+x+a)$ and $dv(1-v)$ on $[-0.05,0.05]\times[-0.02,0.02]^2$, sign determination of $(a,v,w,x)$ for both $t=\pm p$ when $\rho>0$, strict derivative sign $(1/t)\,\partial w/\partial x>0$ over the entire box, exact $x=0$ tie and $w(0,+p)>2p$, quartic endpoint signs $Q(0)>0>Q(k)$ for all $k\in(0,3/220]$ and $\rho\in[0,1]$, and converse branch reconstruction inside the polydisc.
  - **R10 and R5 (7 lemmas):** R10's shift bounds, $H'(z)>0.95$, the separated-shift gap $|w^+|-|w^-|>\rho(h-l)^2/3$, upper-endpoint monotonicity $dl/db>0$, $dh^*/db>0$, $h^*>l$, and R5's singleton ordering and resistance-box convexity $W_1^2-|w|_{\max}W_2>0.77$.
- **Three negative controls** (allowing $\rho=0$ in $x>0$, widening $x=0.9$ in $(1/t)\,\partial w/\partial x>0$, and tightening $|w'|>0.95$) each return `sat`.

**Scope.** Z3 formally checks every real-algebraic inequality in the corner reduction, mixed-corner comparison, quartic converse and R10/R5 gaps without discretization or floating-point rounding. It does not mechanically formalize the surrounding analytic steps (Banach fixed-point theorem, real implicit function theorem, complex chain-rule identities and differentiability in $x$ or $p$), nor does it replace human mathematical review.
