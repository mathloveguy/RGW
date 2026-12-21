# REDUCED_NEUTRAL: corners and phase order when the return coupling is up to twice the phase impedance

Status: **proved** (Propositions 1–2, Theorem 1′, Corollaries 1′–3′, Lemma 2′) for the symmetric line model of [RETURN_PATH.md](RETURN_PATH.md) with $|b|\le2|a|$, on the hat-unit domain $|t_i|\le q=0.0145$. Every constant is an exact rational inequality. The phase-order part reuses the exact Taylor series of [PHASE_ORDER.md](PHASE_ORDER.md) to order $t^{11}$ with coefficient sums weighted for $|\beta|\le2$, plus a Cauchy tail. Floating-point solves and rational interval arithmetic check the statements. Checker: [reduced_neutral.py](reduced_neutral.py) (standard library only, about 30 s, 30/30 checks).

This is a model result about one source, one transposed line segment and three single-phase prosumers. It says nothing about deployed feeders, adoption or emissions.

## Claim

RETURN_PATH and PHASE_ORDER assume $|b|\le|a|$, where $a=Z_s-Z_m$ is the phase-loop part and $b=Z_m+Z_n-2Z_{pn}$ the return coupling. A neutral with a smaller cross-section than the phase conductors gives $|b|>|a|$. In a cable where resistance dominates, $|b|/|a|$ is roughly the ratio of neutral to phase resistance, so a half-section neutral gives about 2 (this estimate was not checked against cable data). For every complex $b$ with $|b|\le2|a|$:

1. **Corner reduction holds.** The voltage-acceptable root is unique and lies within $0.0816$ of $u$, so phase voltages stay in $[202.05,259.58]$ V and the voltage band never binds. $|w|^2$ is strictly convex in each power separately, with second derivative at least $0.4882$. So on any box of powers inside the domain, with different intervals per phase allowed, the maximum imbalance is attained at a vertex. R1's constants do not carry over (its polydisc of radius 0.07 is no longer mapped into itself, and the entries and column sums of $A$ grow to 3 and 7). The new bound uses that $\beta$ drops out of $w$ and its derivatives ($u^T\mathbf 1=0$), that $|\sum_it_iu_i^2|\le2q$ rather than $3q$, and separate bounds for the active and the idle phases.
2. **Exports: one active phase sets every export limit**, on every physical line ($\mathrm{Re}\,a>0$; $\mathrm{Im}\,a,\mathrm{Re}\,b,\mathrm{Im}\,b\ge0$), for every return angle. The gap is at least $1.4752\,|\beta|^2t^4$ even when its linear part vanishes. So RETURN_PATH's closed-form limit $L_+$, which depends only on the loop impedance $a+b$, is the exact export limit.
3. **Imports: two active phases set the import limit for every phase angle** when the return path's $X/R\le16.66$ for $|b|\le1.5|a|$, or $X/R\le14.05$ for $|b|\le2|a|$, at 230 V and $B=1$ V (15.78 and 13.29 at 220 V).
4. **A heavier return coupling lowers the import flip.** For phase $X/R\ge3$ the critical return $X/R$ is about 21.9 at $|b|=|a|$ (PHASE_ORDER), 18.0 at $|b|=1.5|a|$ and 15.3 at $|b|=2|a|$ (full model, floating point). All 12 tabulated values for $|b|/|a|\in\{1.5,2\}$ lie inside certified brackets, about ±5% wide (±7% for resistive phases).

## 1. Model

As in [RETURN_PATH.md §1](RETURN_PATH.md): $V=su+aI+b\,\mathbf 1\mathbf 1^TI$ with $220\le s\le240$ V, requirements $200\le|V_i|\le260$ V and $N=|u^TV|/3\le B\le1$ V. Hat units: $z=V/s$, $\hat h=|a|I/s$, $t_i=|a|P_i/s^2$ (export positive), $\zeta=a/|a|=e^{i\theta}$, $\beta=b/a$, $\gamma=\zeta\beta=b/|a|=|\beta|e^{i\varphi_b}$, $k=3B/s\le3/220$. Then
$$z=u+\zeta(\hat h+\beta\mathbf 1\mathbf 1^T\hat h),\qquad\hat h_i=t_i/\overline{z_i},\qquad w=u^Tz=\zeta\,u^T\hat h,\qquad N=s|w|/3 .$$
The only change from RETURN_PATH is $|\beta|\le2$ and the domain $q=0.0145$ instead of $0.0141$. The larger domain is needed because the one-phase export limit can reach $k+3k^2=0.014194$ when $|1+\beta|=3$ (§4).

## 2. Existence, uniqueness and voltages

**Lemma A.** For real $t\in[-q,q]^3$, $|\sum_it_iu_i|\le2q$ and $|\sum_it_iu_i^2|\le2q$.
*Proof.* $|\sum_it_iu_i|^2=\sum_it_i^2-\sum_{i<l}t_it_l$, since $2\mathrm{Re}(u_i\overline{u_l})=-1$ for $i\ne l$. This quadratic form is positive semidefinite (eigenvalues $0,\frac32,\frac32$), hence convex, so its maximum over the box is at a vertex. The vertex values are $0$ and $4q^2$. The same holds for $u_i^2$, which are the same three roots in another order. $\square$

**Proposition 1.** Let $|\zeta|=1$, $|\beta|\le2$ and $t\in[-q,q]^3$. The map $\Phi(z)_i=u_i+\zeta\bigl(t_i/\overline{z_i}+\beta\sum_jt_j/\overline{z_j}\bigr)$ sends the ball $\|z-u\|_\infty\le r$ into the ball of radius
$$\phi(r)=\frac q{1-r}+|\beta|\Bigl(2q+\frac{3qr}{1-r}\Bigr),$$
with sup-norm Lipschitz constant $(1+3|\beta|)q/(1-r)^2$. At $r=0.0816$: $\phi(r)=0.08152\le r$ and the Lipschitz constant is $0.1203$, so there is exactly one root in that ball. Its phase voltages lie in $[220(1-r),240(1+r)]=[202.05,259.58]$ V. Every voltage-acceptable root has $|z_i|\ge200/240$, so $\|z-u\|_\infty\le1.2q(1+3|\beta|)\le0.1218$. On that larger ball $\phi=0.0866$ and the Lipschitz constant is $0.1316$, so it holds one root too. Hence the voltage-acceptable root is unique and is the one within $0.0816$.

*Proof.* Write $z_j=u_j+e_j$ with $|e_j|\le r$. Then $t_j/\overline{z_j}=t_ju_j/(1+u_j\overline{e_j})=t_ju_j-t_ju_j^2\overline{e_j}/(1+u_j\overline{e_j})$. Lemma A bounds $|\sum_jt_ju_j|$ by $2q$ and the rest by $3qr/(1-r)$; the own term is at most $q/(1-r)$. The derivative of $t/\bar z$ in $\bar z$ is at most $q/(1-r)^2$, and row $i$ of $\Phi$ depends on $\overline{z_i}$ with weight 1 and on every $\overline{z_j}$ with weight $|\beta|$. $\square$

## 3. Convexity in each coordinate

**Proposition 2.** On the box, for each $j$ and each fixed value of the other powers, $\frac{d^2}{dt_j^2}|w|^2\ge0.4882$.

*Proof.* The map has Lipschitz constant below 1, so the root is smooth in the real powers (implicit function theorem, as in [THEOREM.md §3](THEOREM.md)). Let $d=1/(1-r)$ with $r=0.0816$, so $1/|z_i|\le d$, and $K=1+3|\beta|\le7$. Write $m_i=\partial z_i/\partial t_j$ and $g_i=\partial\hat h_i/\partial t_j=\delta_{ij}/\overline{z_i}-t_i\overline{m_i}/\overline{z_i}^2$, so $m=\zeta(g+\beta\mathbf 1\mathbf 1^Tg)$ and $w'=\zeta\sum_iu_ig_i$, in which $\beta$ does not appear.

* *First derivatives.* $\sum_i|g_i|\le d+qd^2\sum_i|m_i|$ and $\sum_i|m_i|\le K\sum_i|g_i|$, so $\Sigma_m:=\sum_i|m_i|\le Kd/(1-Kqd^2)$ and $H:=\sum_i|g_i|\le d+qd^2\Sigma_m$. Separately, $|m_j|\le(d+|\beta|H)/(1-qd^2)$ and $|m_l|\le|\beta|H/(1-qd^2)$ for $l\ne j$. Also $|w'|\ge|u_j/\overline{z_j}|-qd^2\Sigma_m\ge1/(1+r)-qd^2\Sigma_m=0.7756$.
* *Second derivatives.* $g_i'=-2\delta_{ij}\overline{m_i}/\overline{z_i}^2+2t_i\overline{m_i}^2/\overline{z_i}^3-t_i\overline{n_i}/\overline{z_i}^2$ with $n=m'=\zeta(g'+\beta\mathbf 1\mathbf 1^Tg')$. So $\sum_i|g_i'|\le2d^2|m_j|+2qd^3\sum_i|m_i|^2+qd^2K\sum_i|g_i'|$, and
$$|w''|\le\sum_i|g_i'|\le\frac{2d^2|m_j|+2qd^3\bigl(|m_j|^2+2\max_{l\ne j}|m_l|^2\bigr)}{1-Kqd^2}\le10.876 .$$
* *Size of $w$.* As in Proposition 1, $w=\zeta\bigl(\sum_it_iu_i^2-\sum_it_iu_i^3\overline{e_i}/(1+u_i\overline{e_i})\bigr)$, so $|w|\le2q+3qrd=0.03286$ by Lemma A.

Hence $(|w|^2)''=2|w'|^2+2\mathrm{Re}(\bar ww'')\ge2(0.7756)^2-2(0.03286)(10.876)=0.4882$, that is $|w'|^2-|w||w''|\ge0.2441$ in the normalization of RETURN_PATH and REACTANCE. $\square$

**Corollary (corner reduction).** Holding two powers fixed, the maximum of $|w|^2$ over an interval is at an endpoint. Repeating over the three coordinates, on any box inside the domain the maximum imbalance is attained at a vertex, and the voltage band does not bind there (Proposition 1).

The same chain gives $0.252$ at $|\beta|\le2.25$ and fails at $|\beta|\le2.5$ (margin $-0.016$, and the location radius $0.1008$ also exceeds the $1/12$ that the voltage band allows), so $|b|>2|a|$ needs a new idea.

## 4. One active phase and the domain

RETURN_PATH §4 holds verbatim because $|\Gamma_1|=|1+\beta|\le3$. With $\mu(m)=\mathrm{Re}\,\Gamma_1m^2+m\sqrt{1-(\mathrm{Im}\,\Gamma_1)^2m^2}$ (exports) and $\nu(m)=m\sqrt{1-(\mathrm{Im}\,\Gamma_1)^2m^2}-\mathrm{Re}\,\Gamma_1m^2$ (imports), both derivatives are at least $1-18m^2-6m>0.90$ on $[0,0.0152]$. Using $\sqrt{1-x}\ge1-x$ and $(\mathrm{Re}\,\Gamma_1)^2+(\mathrm{Im}\,\Gamma_1)^2\le9$, both are at least $m-3m^2$, which is $0.014507>q$ at $m=0.0152$. So each one-phase equation has exactly one root $m\le0.0152$ for $|t|\le q$. The one-phase export limit is at most $k+3k^2=0.014194<q$ and the one-phase import limit is at most $k$. Both vertex limits therefore lie inside the domain, where Propositions 1–2 apply.

## 5. The quadratic part of the one-minus-two-phase gap

Write $E(t)=|w_{\rm one}(t)|^2-|w_{\rm two}(t)|^2$ for the vertices $(t,0,0)$ and $(t,t,0)$, and $E=L+N$ with PHASE_ORDER's exact linear part
$$L(t)=\frac{2t^3P^2\bigl(\mathrm{Re}\,\gamma+2tP\,\mathrm{Re}\,\beta\bigr)}{1-t^2P^2},\qquad P=1/|y^0(t)|^2 .$$
Lemma 1 of PHASE_ORDER is an identity for the part linear in $(\beta,\bar\beta)$ and does not depend on $|\beta|$.

**Theorem 1′.** For $|\zeta|=1$, complex $\beta$ with $0<|\beta|\le2$ and real $0<|t|\le q$,
$$\Bigl|\frac{N(t)}{|\beta|^2t^4}-3\Bigr|\le\eta_5(|t|),\qquad\Bigl|\frac{N(t)}{|\beta|^2t^4}-3-K_5t\Bigr|\le\eta_6(|t|),$$
with PHASE_ORDER's $K_5=-6\cos(2\varphi_b-\theta)-18\cos\theta-24|\beta|\cos\varphi_b-4|\beta|\cos3\varphi_b$ and
$$\eta_m(t)=\sum_{n=m}^{11}A_nt^{n-4}+\frac{M_N}{\rho_S^2}\,\frac{(t/T)^{12}}{(1-t/T)\,t^4},\qquad(A_4,\dots,A_{11})=(3,80,819,7512,75276,776924,7970347,82462232),$$
$T=0.0488$, $\rho_S=2.02$, $M_N=0.04438$. Numerically $\eta_5(q)=1.5248$ and $\eta_6(q)=0.3648$; at $t=3/230$, $\eta_5=1.2702$ and $\eta_6=0.2267$; at $t=3/220$, $\eta_5=1.3642$ and $\eta_6=0.2733$.

*Proof.* As PHASE_ORDER Theorem 1, with these changes.
(a) *Polydisc.* For $|t|\le T$, $|\beta|,|\beta^*|\le\rho_S$ and at most two active phases, the complexified map sends $\|y-1\|_\infty,\|y^*-1\|_\infty\le R=0.44$ into itself ($(1+2\rho_S)T/(1-R)=0.4392$) and contracts (Lipschitz constant $0.7843$). The physical root lies within $0.0816<R$ of $1$ (Proposition 1) and $q<T$, so it is the restriction of the holomorphic fixed point.
(b) *Size.* $|F|\le5T^2/(1-R)^2=0.03797$ and $|L|\le2T^3\bar P^2\rho_S(1+2T\bar P)/(1-T^2\bar P^2)=0.00642$ with $\bar P=1/(1-R)^2$, so $|N|\le M_N=0.04438$.
(c) *Order two in $\beta$.* Schwarz's lemma on $|\lambda|\le\rho_S$ gives $|N(t,\lambda e^{i\psi},\lambda e^{-i\psi})|\le M_N|\lambda|^2/\rho_S^2$. So $K(t)=N/|\beta_0|^2$ is holomorphic on $|t|<T$ with $|K|\le M_N/\rho_S^2=0.01088$, and Cauchy's estimate bounds its coefficients from $t^{12}$ on. (PHASE_ORDER used the weaker bound $M_N$ here.)
(d) *Exact coefficients.* Every monomial of $N_n$ has degree $\deg\ge2$ in $(\beta,\bar\beta)$, so $|N_n(\beta_0)|\le|\beta_0|^2\sum|{\rm coeff}|\,2^{\deg-2}=A_n|\beta_0|^2$ for $|\beta_0|\le2$. $\square$

## 6. Exports

**Corollary 1′.** On every physical line with $0<|b|\le2|a|$ and every $0<t\le q$,
$$|w_{\rm one}(t)|^2-|w_{\rm two}(t)|^2\ \ge\ L(t)+1.4752\,|\beta|^2t^4\ >\ 0,\qquad L(t)\ge0 .$$
*Proof.* $L\ge0$ on physical lines exactly as in PHASE_ORDER §2 (its sign argument does not use $|\beta|\le1$), and $3-\eta_5(q)=1.4752$. By the corner reduction a common export box is limited by its one-phase and two-phase vertices (the three-phase vertex has $w=0$). The one-phase modulus increases with $t$ (§4), so the box is feasible exactly while the one-phase vertex is, and that limit is inside the domain (§4). $\square$

So the one-phase export vertex binds at every export power, and $L_+=\frac{3Bs}{|a|}\sqrt{1-(\frac{3BX_{\rm loop}}{s|a|})^2}+\frac{9B^2R_{\rm loop}}{|a|^2}$ with $R_{\rm loop}+iX_{\rm loop}=a+b$ is the exact export limit for every return angle and phase angle. The tightest case, resistive phases with a purely reactive return at $|b|=2|a|$ ($L\equiv0$), gives $E/(|\beta|^2t^4)=2.976,\,2.939,\,2.877,\,2.821$ at $t=0.002,\,0.005,\,0.01,\,0.0145$ (floating point), above the proved $1.4752$. Over 3,000 random physical lines with $1\le|\beta|\le2$ the smallest observed $N/(|\beta|^2t^4)$ was 2.102.

## 7. Imports

**Lemma 2′ (two-phase monotonicity).** For $|\zeta|=1$, $|\beta|\le2$, $|w_{\rm two}(t,t,0)|^2$ is strictly increasing in $|t|$ on $0<|t|\le q$. *Proof:* its series is $t^2+\sum_{n\ge3}c_nt^n$ with $|c_n|\le B_n$ for $n\le11$, where $B_n$ is the coefficient sum weighted by $2^{\deg}$, $(B_3,\dots,B_{11})=(10,41,294,1822,13908,108805,964166,8403186,73360092)$, and $|c_n|\le M_2/T^n$ beyond, $M_2=4T^2/(1-R)^2=0.03038$. So $\frac d{d|t|}|w_{\rm two}|^2\ge1.5243\,|t|$. $\square$

**Corollary 2′ (uniform import ordering).** Let $\theta,\varphi_b\in[0,\pi/2]$, $0<|\beta|\le\rho\le2$ and $k\le3/220$. With $c=\cos\varphi_b$ and $P_{\max}=1/(1-2\tau-3\tau^2)$, if
$$c(1-2\tau P_{\max})>2\tau(1+4.5\rho^2\tau^2)+\frac{2\tau^2(1+3\tau)}{1-2\tau-3\tau^2}+\frac{\rho\tau(3+\eta_6(\tau))}2+\rho\tau^2\bigl(6c^2+6c+\rho(6c+8c^3)\bigr)$$
holds at $\tau=k$, then the two-phase import vertex has strictly larger $|w|$ at every $\tau\in(0,k]$, so two phases set the import limit for every phase angle. The threshold $c_0$ and return $X/R=\sqrt{1-c_0^2}/c_0$:

| | 230 V | 220 V |
|---|---|---|
| $\lvert b\rvert\le1.5\lvert a\rvert$ | $c_0=0.05991$, $X/R\le16.66$ | $c_0=0.06325$, $X/R\le15.78$ |
| $\lvert b\rvert\le2\lvert a\rvert$ | $c_0=0.07097$, $X/R\le14.05$ | $c_0=0.07503$, $X/R\le13.29$ |

*Proof.* As PHASE_ORDER Corollary 2, with $|\beta|\le\rho$ kept. From Theorem 1′,
$E(-\tau)=-2\tau^3P^2|\beta|\bigl(c-2\tau P\cos(\varphi_b-\theta)\bigr)/(1-\tau^2P^2)+|\beta|^2\tau^4(3-K_5\tau+R)$ with $|R|\le\eta_6(\tau)$ and $P=P(-\tau)\in[1,1/(1-2\tau\cos\theta-3\tau^2)]$. Dividing by $2\tau^3P^2|\beta|$, it suffices that $c-2\tau P\cos(\varphi_b-\theta)>\rho\tau\bigl(3+\eta_6+\tau\max(0,-K_5)\bigr)/2$. Two bounds change with $\rho$: $\cos3\varphi_b=4c^3-3c$ gives
$$-K_5\le12\cos\theta+12c^2+12c+|\beta|(12c+16c^3),$$
and the $\theta$-dependent terms combine through $2\tau\sin\theta+6\rho\tau^2\cos\theta\le2\tau\sqrt{1+9\rho^2\tau^2}\le2\tau(1+4.5\rho^2\tau^2)$. The rest is as in PHASE_ORDER, including $2\tau P\sin\theta\le2\tau\sin\theta+2\tau^2(1+3\tau)/(1-2\tau-3\tau^2)$. The left side decreases and the right side increases in $\tau$. The difference increases in $c$ on $[0,1]$, because its $c$-derivative is at least $(1-2kP_{\max})-\rho k^2(18+30\rho)>0$. The checker verifies the inequality at $\tau=k$, $c=c_0$ in exact rationals. $\square$

**Corollary 3′ (which vertex binds at the import limit).** As PHASE_ORDER Corollary 3, with Lemma 2′ and Theorem 1′: if $E(-\tau_1)<0$ at the one-phase import limit $\tau_1=k\sqrt{1-(\mathrm{Im}\,\Gamma_1)^2k^2}-\mathrm{Re}\,\Gamma_1k^2$, two phases set the import limit; if $E(-\tau_1)>0$, one phase does.

Critical return $X/R$ at $k=3/230$: full model (floating point) and the bracket from the $\eta_6$ band. Rational interval arithmetic certifies that two phases bind at the left certified value and one phase at the right one; each enclosure of $E(-\tau_1)$ includes the band $\pm\eta_6$ and still excludes 0, by $7\cdot10^{-12}$ to $8\cdot10^{-11}$ in $|w|^2$.

| phase $X/R$ | $\lvert b\rvert/\lvert a\rvert$ | full model | certified two / one phase |
|---|---|---|---|
| 0 | 1.5 / 2 | 33.649 / 25.238 | 31.488 / 36.090; 23.585 / 27.025 |
| 1 | 1.5 / 2 | 20.544 / 17.064 | 19.699 / 21.457; 16.275 / 17.888 |
| 3 | 1.5 / 2 | 18.295 / 15.488 | 17.598 / 19.041; 14.813 / 16.190 |
| 10 | 1.5 / 2 | 17.990 / 15.275 | 17.302 / 18.725; 14.605 / 15.970 |
| 30 | 1.5 / 2 | 17.983 / 15.272 | 17.291 / 18.721; 14.598 / 15.970 |
| ∞ | 1.5 / 2 | 17.993 / 15.280 | 17.298 / 18.735; 14.603 / 15.981 |

These fit RETURN_PATH's leading-order criterion: near $\varphi_b=\pi/2$ two phases stay worst while $\cot\varphi_b<\frac k2(3|\beta|+4\sin\theta)$, which at $|\beta|=2$ and lossless phases gives $X/R\approx15.33$ against 15.280 in the full model. Since the critical value scales roughly like $1/(3|\beta|+4\sin\theta)$, a heavier return coupling moves the flip down. Corollary 2′ stays below every tabulated value (14.05 < 15.272 at $|b|=2|a|$, 16.66 < 17.983 at $1.5|a|$).

## 8. What changes in R16's conclusions

* The restriction $|b|\le|a|$ in RETURN_PATH and PHASE_ORDER is lifted to $|b|\le2|a|$ for the corner reduction, the uniqueness of the operating point, the one-phase formulas and the export ordering, with the domain enlarged to $q=0.0145$.
* The import ordering keeps the same shape, but the proved range shrinks as $|b|/|a|$ grows: return $X/R\le20.77$ at $|b|\le|a|$, $16.66$ at $1.5|a|$, $14.05$ at $2|a|$ (230 V). The full-model flip moves from about 21.9 to 15.3 for phase $X/R\ge3$.
* So a reduced neutral makes the one-phase import flip reachable at a lower return $X/R$. Whether any real low-voltage return path has $X/R$ near 15 is still not checked.

## 9. How this was checked

`python3 reduced_neutral.py` (30/30, about 30 s):

* **Part A1, exact (8 checks):** Lemma A on the vertices; Proposition 1 at $r=0.0816$ and at the a-priori radius; the voltage band; the convexity margin $0.4882$; the domain bounds of §4.
* **Part A2, exact (13 checks):** the series of both vertices through $t^{11}$ (as in phase_order.py), rational coefficients, $N$ of degree $\ge2$ in $\beta$, $N_4=3|\beta|^2$, the weighted $A_n$ and $B_n$, the polydisc, $M_N$, $\eta_5$, $\eta_6$, $c_N=1.4752$, Lemma 2′, Corollary 2′ for $\rho=1.5$ and $2$ at 230 V and 220 V.
* **Part B, floating point (8 checks plus tables):** second differences of $|w|^2$ on 4,000 random lines and boxes with $|\beta|\le2$ and any angles (smallest 1.575, proved 0.4882); the voltage band; the series against direct solves for $1\le|\beta|\le2$ (error $1.7\cdot10^{-7}$ of $|\beta|^2t^4$, within the proved tail); exports on 3,000 random physical lines; two-phase monotonicity on 200 random lines; every critical value inside its bracket; Corollary 2′ below every critical value.
* **Part C, rational interval arithmetic (1 check):** the 24 certified orderings of the table in §7.

## 10. Limitations

* $|b|>2|a|$ is open. The convexity chain of §3 fails at $|\beta|=2.5$ for this domain; a sharper bound on $|w''|$ might extend it. [HEAVY_RETURN.md](HEAVY_RETURN.md) (16 December 2026) extends the corner reduction to $|b|\le4|a|$ for boxes whose vertices pass the neutral test, and shows that the voltage band can bind at $|b|=5|a|$. A smaller domain does not help at the same $k$, because the one-phase export limit $k+|1+\beta|k^2$ grows with $|\beta|$.
* The signed pattern of [SIGNED_RETURN.md](SIGNED_RETURN.md) ("one export and two imports" against the reverse) was not redone for $|b|>|a|$.
* The brackets are wider than PHASE_ORDER's (about ±5% instead of ±1.3%) because the coefficient sums are weighted by powers of 2. They do not prove that the ordering changes only once between the certified points.
* Same model limits as R16: a fully transposed symmetric line, one segment, no shunt elements, no reactive power, no other loads. No cable data were used, so the claim that a half-section neutral gives $|b|\approx2|a|$ is a rough estimate.

## Handoff

* **What changed:** new files REDUCED_NEUTRAL.md (this note) and reduced_neutral.py in projects/grid-envelopes/; R16's row and evidence entry in GLOBAL.md, the R16 paragraph of README.md and the question in NEXT.md were updated on 16 December 2026.
* **How it was checked:** §9. Nothing in the proofs depends on floating point.
* **What remains uncertain:** independent review of Proposition 2's derivative bounds and of step (c) of Theorem 1′ (shared with PHASE_ORDER) would be valuable. A [separate AI check](SCHWARZ_CAUCHY.md) (21 December 2026) found both valid; the printed $M_N=0.04438$, $|w''|\le10.876$ and $|w|\le0.03286$ round slightly below their exact bounds (0.04438461, 10.87618, 0.03286498), which the checker uses. [`phase_order_series_check.py`](phase_order_series_check.py), written separately from the equations, reproduced the weighted $A_n$ and $B_n$ and Proposition 1's root bounds exactly. Expert review is still open.
* **Next questions:** (1) $|b|>2|a|$; (2) the signed pattern for $|b|>|a|$; (3) a cited typical $X/R$ for low-voltage return paths, including reduced neutrals; (4) unequal phase impedances (untransposed lines).
