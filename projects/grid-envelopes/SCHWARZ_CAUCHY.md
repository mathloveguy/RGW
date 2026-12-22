# Independent check of the Schwarz-plus-Cauchy step and the convexity bounds

21 December 2026 · AI check in a separate session, not an expert review · Checkers: [schwarz_cauchy_check.py](schwarz_cauchy_check.py) (numpy, about 25 s, 54 checks) and [heavy_return_p3_check.py](heavy_return_p3_check.py) (numpy, about 20 s, 11 checks)

**The step is valid as written in all three places it is used:**

- [PHASE_ORDER](PHASE_ORDER.md) Theorem 1 (c);
- [REDUCED_NEUTRAL](REDUCED_NEUTRAL.md) Theorem 1′ (c);
- [SIGNED_NEUTRAL](SIGNED_NEUTRAL.md) §3.

The derivative chain of REDUCED_NEUTRAL Proposition 2 closes, with a lower bound of 0.488224 on $(|w|^2)''$. No proof or conclusion changes.

[HEAVY_RETURN](HEAVY_RETURN.md) Propositions 2 and 3 also hold: the proof steps check, and every entry of the four-piece table reproduces from the stated formulas.

Eight decimals printed in those documents fall slightly on the wrong side of the exact bound. The checkers use the exact rationals, so these are display roundings only.

## The argument

Step (c) needs four things. Each holds.

1. **A holomorphic extension.** For complex $t$ and independent $\beta,\beta^*$, the complexified map maps a polydisc into itself and contracts there. Its fixed point is a uniform limit of holomorphic iterates, so it is holomorphic. The physical root lies inside the polydisc, so it is the restriction of that fixed point.
   - PHASE_ORDER: image radius 0.297686 ≤ 0.3 and Lipschitz constant 0.425265.
   - REDUCED_NEUTRAL: image radius 0.4392 ≤ 0.44, Lipschitz constant 0.784286, and a physical root within 0.0816 of 1.
   - All recomputed exactly.
2. **A bound on the polydisc.** $|F|\le5T^2/(1-R)^2$ uses $w=\zeta\sum_{\rm active}u_i^2t/y_i^*$, which follows from $\sum u_i=\sum u_i^2=0$. The bound on $|L|$ uses $|P|\le1/(1-R)^2$ and $|\mathrm{Re}\,\gamma|,|\mathrm{Re}\,\beta|\le\rho$, after replacing $\mathrm{Re}\,\gamma$ by $(\zeta\beta+\bar\zeta\beta^*)/2$ and $\mathrm{Re}\,\beta$ by $(\beta+\beta^*)/2$.
   - PHASE_ORDER: $|F|+|L|=0.0521955\le M_N=0.05220$.
   - REDUCED_NEUTRAL: $|F|+|L|=0.04438461$. Both checkers use this exact sum.
3. **A double zero in $\lambda$ for every complex $t$, not only real $t$.** $F(t,0,0)=0$ because the phases decouple.
   - The linear part of $F$ in $(\beta,\beta^*)$ has the form $A(t)\beta+B(t)\beta^*$. For real $t$, Lemma 1 fixes $A$ and $B$, since $\beta$ and $\bar\beta$ are independent over $\mathbb R$.
   - Both sides are holomorphic in $t$, so the identity theorem extends Lemma 1 to $|t|<T$. This justifies the documents' remark that Lemma 1 "holds verbatim" in the complexified model.
   - Schwarz's lemma for a double zero on $|\lambda|\le\rho$ then gives $|N|\le M_N|\lambda|^2/\rho^2$.
   - PHASE_ORDER keeps the weaker $M_N$, which is valid and 2% conservative.
4. **Cauchy's estimate on $|t|=T$.** $K(t)=N(t;\beta_0,\bar\beta_0)/|\beta_0|^2$ is holomorphic in $t$ with $|K|\le M_N/\rho^2$. Its Taylor coefficients are therefore at most that bound divided by $T^n$, and summing from $n=12$ gives the tails in $\eta_m$.

SIGNED_NEUTRAL §3 applies the steps in the other order, and that order is also valid:

- Cauchy's estimate first bounds each coefficient $c_n(\beta,\tilde\beta)$, which is holomorphic on the bidisc.
- Each $c_n$ vanishes at $\beta=\tilde\beta=0$.
- The one-variable Schwarz lemma along $\lambda\mapsto(\lambda\beta/g,\lambda\tilde\beta/g)$, with $g=\max(|\beta|,|\tilde\beta|)$, then gives the factor $g/\rho$.
- Its three polydiscs satisfy image radius $<0.46$ and Lipschitz constant $<0.86$: (0.45926, 0.85048), (0.45833, 0.84877) and (0.45759, 0.84739) for $\rho=1,\tfrac32,2$.

## Numerical checks on the complexified model

The phase-order checkers test the real model. This check solves the complexified fixed point at complex $t$ with $\beta^*$ independent of $\beta$, so the hypotheses of step (c) are tested where they are used. Taylor coefficients are taken by FFT on circles in the complex $t$ plane, and derivatives by Cauchy integrals.

| Check | PHASE_ORDER | REDUCED_NEUTRAL |
|---|---|---|
| Complexified gap against the physical model in $z$ coordinates (200 real points) | agree to $3\cdot10^{-13}t^2$ | same run |
| Largest $\lvert y-1\rvert$ on $\lvert t\rvert=T$, $\lvert\beta\rvert=\lvert\beta^*\rvert=\rho$ (3,000 samples) | 0.165 (polydisc 0.3) | 0.176 (polydisc 0.44) |
| Largest sampled $\lvert N\rvert$ on that boundary | 0.00023 (bound 0.0522) | 0.00022 (bound 0.0444) |
| Largest $\lvert K\rvert$ on $\lvert t\rvert=T$ | 0.00021 (bound 0.0522) | 0.00005 (bound 0.0109) |
| Taylor coefficients of $K$ below $t^4$ | $<4\cdot10^{-12}$ | $<2\cdot10^{-11}$ |
| $c_4-3$, $c_5-K_5$ | $2\cdot10^{-10}$, $6\cdot10^{-9}$ | $4\cdot10^{-10}$, $2\cdot10^{-8}$ |
| Largest $\lvert c_n\rvert/A_n$, $n=4,\dots,11$ | 1.00, 0.85, 0.77, 0.71, 0.66, 0.61, 0.57, 0.53 | 1.00, 0.89, 0.75, 0.65, 0.59, 0.54, 0.49, 0.45 |
| $N/\lambda^2$ at complex $t$, $\lambda=10^{-3}$ against $10^{-2}$ | changes by at most 0.28% | changes by at most 0.21% |

Removing the $2tP\,\mathrm{Re}\,\beta$ term from $L$ makes $N/\lambda^2$ grow by a factor of 9.5 or more per decade, so the $\lambda$ test detects a wrong linear part.

**Proposition 2, 1,500 samples.** These use $|\beta|\le2$, and each coordinate is at $\pm q$ with probability one half.

| Bound | Sampled extreme | Stated bound |
|---|---|---|
| $\lvert w'\rvert$ | at least 0.911 | 0.7756 |
| $\lvert w''\rvert$ | at most 8.06 | 10.876 |
| $(\lvert w\rvert^2)''$ | at least 1.58 | 0.4882 |

## Printed decimals

The documents print constants rounded to nearest. Eight of them land on the unsafe side by less than one unit in the last digit:

| Constant | Printed | Exact |
|---|---|---|
| PHASE_ORDER $\lvert F\rvert$ bound | 0.04858 | 0.04858163 |
| PHASE_ORDER $\eta_5(3/230)$ | 0.7653 | 0.7653431 |
| REDUCED_NEUTRAL $M_N$ | 0.04438 | 0.04438461 |
| REDUCED_NEUTRAL $\eta_6(3/230)$ | 0.2267 | 0.2267125 |
| REDUCED_NEUTRAL $\eta_5(3/220)$ | 1.3642 | 1.364226 |
| REDUCED_NEUTRAL $\eta_6(3/220)$ | 0.2733 | 0.273317 |
| Proposition 2 $\lvert w''\rvert$ bound | 10.876 | 10.87618 |
| Proposition 2 $\lvert w\rvert$ bound | 0.03286 | 0.03286498 |

`phase_order.py` and `reduced_neutral.py` compute $M_N=M_F+M_L$ and every $\eta$ exactly, so no certified statement depends on these decimals. A reader who reuses one as a bound should round it outward.

## What this suggests

The polydisc bound $M_N$ is about 200 times the sampled maximum of $|N|$. In REDUCED_NEUTRAL the Cauchy tail is 10.9% of $\eta_5(q)$, against 1% in PHASE_ORDER.

A rigorous sharper bound on $|F|$ could narrow $\eta_5$, $\eta_6$ and the import-flip brackets for $|b|\le2|a|$. One route is interval evaluation on the polydisc, or the $\sum u_i$ cancellation of Lemma A carried to complex $t$. The sampled maximum is not a proof, and this was not attempted.

## HEAVY_RETURN Propositions 2 and 3

**The derivative equations.** With $\kappa_i=\bar\zeta t_ip_i^2$, the first-derivative equation $g_i=\delta_{ij}p_i-\kappa_i(\overline{g_i}+\bar\beta\bar S)$ follows from $\partial p_i=-p_i^2\overline{\partial z_i}$.

- The second derivative is $g_i'=F_i-\kappa_i(\overline{g_i'}+\bar\beta\bar S')$, with $F_i=-2\delta_{ij}p_i^2\overline{\partial z_i}+2t_ip_i^3\overline{\partial z_i}^2$.
- That gives the stated bounds $|F_j|\le2d^2m_j+2qd^3m_j^2$ and $|F_l|\le2qd^3m_l^2$.

**The cancellation sums.** The bounds on $|\sigma|$ and $|\sigma_u|$ follow from $p_i^2=u_i^2(1-\overline{e_i}p_i)^2$, $u_i^3=1$, $\overline{e_i}=\bar\zeta t_i\overline{p_i}+\bar c$, (I3) and Lemma 1.

**Summing the $g$ equation.** This gives $|S|(1-\rho|\sigma|-3\rho\epsilon^2/(1-\epsilon))\le d/(1-\epsilon)$, and the same steps give $|S'|$ and $|w''|$.

**Replaying the bounds.** The checker replays Proposition 2's iteration from the a-priori ball $R_0=0.22776$ in floating point, without reusing `heavy_return.py`. It settles at $\lambda=0.015933$, $|S_h|\le0.017464$, $|w|\le0.018273$ and $r=0.085828$.

The four pieces give the following. Every value matches the table to its printed digits.

| Piece | $r$ | $\lvert w\rvert$ | $\lvert w'\rvert$ | $\lvert w''\rvert$ | Margin |
|---|---|---|---|---|---|
| 1 | 0.0322672 | 0.00490785 | 0.753878 | 16.6677 | 0.486529 |
| 2 | 0.0494588 | 0.0094582 | 0.744198 | 17.9636 | 0.383928 |
| 3 | 0.0673061 | 0.0139121 | 0.733345 | 19.4561 | 0.267119 |
| 4 | 0.0858277 | 0.0182732 | 0.72093 | 21.1913 | 0.132509 |

Without the split, one piece over $[0,\lambda]$ still closes, with margin 0.0282. The split raises the constant from 0.0282 to 0.1325; convexity holds either way.

**Sampled operating points.** 1,200 points were sampled with $|w|\le k=3/220$ and $|\beta|\le4$, about half of them at $|\beta|=4$. A point is a box whose single vertex passes the test. Derivatives come from Cauchy integrals in each $t_j$.

- **Location.** Sampled $|\ell|\le0.014456$, $|w|\le0.013630$ and $|z-u|\le0.074231$, all inside Proposition 2's bounds.
- **Derivative bounds by piece.** Every sample meets its own piece's bounds.

| Piece | $\lvert w'\rvert$ at least | $\lvert w''\rvert$ at most | Margin at least |
|---|---|---|---|
| 1 | 0.835 | 12.53 | 0.687 |
| 2 | 0.831 | 13.53 | 0.649 |
| 3 | 0.839 | 14.37 | 0.652 |
| 4 | 0.864 | 14.44 | 0.653 |

The smallest sampled margin is 0.649, against the bound 0.1325.

Points of boxes with good vertices satisfy $|w|\le k$ by the Theorem. This sampling therefore covers the right set, but it presupposes the result for interior points. It is a consistency check, not an independent proof.

## Exact series and root location, rechecked separately

Two items were left open above. [`phase_order_series_check.py`](phase_order_series_check.py) now covers both, plus SIGNED_NEUTRAL's series. It uses the standard library only, runs in about 1 s, and passes all 27 checks. It was written from the equations of PHASE_ORDER §§1–3, not from `phase_order.py` or `reduced_neutral.py`. It solves the complexified fixed point order by order through $t^{11}$ over $\mathbb Z[\omega]$, with Laurent polynomials in $\zeta$.

- **Series.** It reproduces every stated constant exactly: $E_3=2\mathrm{Re}\,\gamma$, Lemma 1 (no term of $E-L$ below degree 2 in $(\beta,\beta^*)$), $N_4=3|\beta|^2$, $N_5=|\beta|^2K_5$, $A_4,\dots,A_{11}$ and Lemma 2's $B_3,\dots,B_{11}$. It also reproduces REDUCED_NEUTRAL's weighted $A_n$ and $B_n$. Every coefficient is a rational integer. Dropping $\zeta$ from $c=\zeta\beta S$ breaks Lemma 1 (168 low-degree monomials) and changes $A_4$ from 3 to 11, so the comparison is sensitive. The series agrees with direct solves on 40 random lines to $1.3\cdot10^{-7}$ of $|\beta|^2t^4$.
- **Root location.** In exact rationals, every voltage-acceptable root has $\|z-u\|_\infty\le1.2\cdot4q=0.06768\le0.07$. The 0.07 ball maps into itself (radius 0.06065) with Lipschitz constant 0.06521. RETURN_PATH's sharper radius 0.04655 is self-mapped by Lemma A's bound (0.045054). REDUCED_NEUTRAL Proposition 1's numbers (0.08152, 0.1203, 0.1218, 0.0866, 0.1316) also hold. So the physical root lies inside PHASE_ORDER's 0.3 polydisc and is the holomorphic fixed point, as step (a) states.
- **SIGNED_NEUTRAL §§2–3 (Part 3).** For the signed vertex $t=\tau(1,-1,-1)$ through $\tau^{15}$ it reproduces $c_3=8(\gamma+\bar\gamma)$, the stated $c_5$ as a polynomial identity, and every $C_n$ for $\rho=1,\tfrac32,2$. For $\rho=\tfrac32$, $C_{15}=53228795634937/2$, which the table rounds up. It also confirms the polydisc and $\varepsilon_7(q)$. Three more printed decimals fall on the unsafe side: $\varepsilon_7(q)=1.003$, $2.757$ and $7.635\cdot10^{-4}$, against exact values 1.00330, 2.75739 and 7.63527. `signed_neutral.py` computes $\varepsilon_7$ in exact rationals.

## Not covered

- An expert's review, and formalisation in a proof assistant.
