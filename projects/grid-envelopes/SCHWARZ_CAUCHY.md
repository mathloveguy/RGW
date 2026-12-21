# Independent check of the Schwarz-plus-Cauchy step

21 December 2026 · AI check in a separate session, not an expert review · Checker: [schwarz_cauchy_check.py](schwarz_cauchy_check.py) (numpy, about 25 s, 54 checks)

**The step is valid as written in all three places it is used:**

- [PHASE_ORDER](PHASE_ORDER.md) Theorem 1 (c);
- [REDUCED_NEUTRAL](REDUCED_NEUTRAL.md) Theorem 1′ (c);
- [SIGNED_NEUTRAL](SIGNED_NEUTRAL.md) §3.

The derivative chain of REDUCED_NEUTRAL Proposition 2 closes, with a lower bound of 0.488224 on $(|w|^2)''$. No proof or conclusion changes.

Eight decimals printed in those documents fall slightly on the wrong side of the exact bound. The checkers use the exact rationals, so these are display roundings only. HEAVY_RETURN Proposition 3 was not checked.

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

## Not covered

- HEAVY_RETURN Proposition 3.
- The exact series code that produces $A_n$. The FFT coefficients are consistent with it but do not verify it.
- PHASE_ORDER's claim that the physical root lies within 0.07 of $u$. B1 confirms numerically that the complexified fixed point is the physical root.
- An expert's review, and formalisation in a proof assistant.
