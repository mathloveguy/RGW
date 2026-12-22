# PHASE_ORDER: one active phase or two, for every return angle

Status: **proved** (Lemma 1, Theorem 1, Corollaries 1–3, Lemma 2) for the symmetric line model of [RETURN_PATH.md](RETURN_PATH.md) with $|b|\le|a|$. The proofs use exact Taylor coefficients to order $t^{11}$, computed in exact rational arithmetic, and a Cauchy bound for the rest of the series; every constant is an exact rational. Floating-point solves and rational interval arithmetic check the statements. Checker: [phase_order.py](phase_order.py) (standard library only, about 30 s, 18/18 checks).

## Claim

For a box of equal per-phase powers, R1's corner reduction leaves two candidates for the worst vertex: one active phase or two. RETURN_PATH proved which one binds only for return-path $X/R\le2.676$ (exports) and $X/R\le3.566$ (imports). This note settles both questions for every return angle.

1. **The gap splits exactly into a part linear in the return path and a positive quadratic part.** In hat units,
$$|w_{\rm one}|^2-|w_{\rm two}|^2=\underbrace{\frac{2t^3P^2\bigl(\mathrm{Re}\,\gamma+2tP\,\mathrm{Re}\,\beta\bigr)}{1-t^2P^2}}_{L(t),\ \text{exact}}+N(t),\qquad \bigl|N(t)-3|\beta|^2t^4\bigr|\le0.84\,|\beta|^2t^4 ,$$
for every phase angle, every complex $\beta=b/a$ with $|\beta|\le1$ and $0<|t|\le q$. Here $\gamma=b/|a|$ and $P=1/|y^0(t)|^2$ is an explicit function of $t$ and $\arg a$ alone.
2. **Exports: one active phase is always the worst vertex** for every physical line ($\mathrm{Re}\,a>0$; $\mathrm{Im}\,a,\mathrm{Re}\,b,\mathrm{Im}\,b\ge0$; $0<|b|\le|a|$), whatever the return angle, at every export power in the domain. The gap is at least $2.16\,|\beta|^2t^4$ even when the linear part vanishes (resistive phases, purely reactive return). So RETURN_PATH's closed-form one-phase limit $L_+$ is the exact export limit for every return angle. This answers RETURN_PATH's next question (4).
3. **Imports: two active phases set the limit for every phase angle whenever the return path's $X/R\le20.77$** at 230 V and $B=1$ V ($X/R\le19.79$ at 220 V). RETURN_PATH proved this only up to 3.566.
4. **The import flip is located to about ±1.3% (about ±3% for resistive phases).** Theorem 1 with the exact $t^5$ term decides the sign of the gap up to $\pm0.087\,|\beta|^2t^4$ at $t\le3/230$. All 18 critical return $X/R$ values of RETURN_PATH §8 (floating point) lie inside certified brackets. For example the smallest, 21.855 (phase $X/R$ 30, $|b|=|a|$), lies in $[21.591,22.136]$: interval arithmetic certifies that two phases bind at return $X/R$ 21.591 and one phase binds at 22.136.

## 1. Model and notation

As in RETURN_PATH §1: $V=su+aI+b\,\mathbf 1\mathbf 1^TI$, $\zeta=a/|a|=e^{i\theta}$, $\beta=b/a$, $\gamma=\zeta\beta=b/|a|=|\beta|e^{i\varphi_b}$, hat powers $t_i=|a|P_i/s^2$ (export positive), $k=3B/s$, $q=0.0141$. In offset form ([SIGNED_RETURN.md](SIGNED_RETURN.md) §1) $y_i=\bar u_iz_i$ solves
$$y_i=1+c\,\bar u_i+\zeta t_i/\overline{y_i},\qquad c=\zeta\beta S,\quad S=\sum_jt_ju_j/\overline{y_j},\qquad w=\sum_iu_i^2y_i .$$
The one-phase vertex has $t=(t,0,0)$ and the two-phase vertex $t=(t,t,0)$; write $E(t)=|w_{\rm one}|^2-|w_{\rm two}|^2$. At $\beta=0$ the phases decouple and $E\equiv0$: $w_{\rm one}=y^0-1$ and $w_{\rm two}=-\omega^2(y^0-1)$, where $y^0=1+\zeta t/\overline{y^0}$ is the decoupled one-phase solution. Its modulus is explicit:
$$|y^0(t)|^2=\tfrac12\Bigl[(1+2t\cos\theta)+\sqrt{(1+2t\cos\theta)^2-4t^2}\Bigr],\qquad P(t)=1/|y^0(t)|^2 .$$

## 2. The exact linear part

**Lemma 1.** For fixed $\zeta$ and $t$, the part of $E$ that is linear in $(\beta,\bar\beta)$ is exactly
$$L(t)=\frac{2t^3P^2\bigl(\mathrm{Re}\,\gamma+2tP\,\mathrm{Re}\,\beta\bigr)}{1-t^2P^2}.$$

*Proof.* Linearize at $\beta=0$. Put $p=1/\overline{y^0}$, $W=\zeta tp=y^0-1$ and $g=\zeta t p^2=Wp$ (for an active phase; $g=0$ for an idle one). To first order $c=\zeta\beta S^0$, and $\delta y_i=\bar u_ic-g_i\overline{\delta y_i}$ gives $\delta y_i=(\bar u_ic-g_iu_i\bar c)/(1-|g_i|^2)$, hence $\delta w=\sum_i(u_ic-g_i\bar c)/(1-|g_i|^2)$ (using $u_i^2\bar u_i=u_i$, $u_i^3=1$).
*One phase:* $c=\beta W$ and $\delta w=g(c\bar g-\bar c)/(1-|g|^2)$, so $\delta|w|^2=2\mathrm{Re}(\bar W\delta w)=\bigl[2\mathrm{Re}\beta\,|W|^2|g|^2-2\mathrm{Re}(\beta W^2\bar g)\bigr]/(1-|g|^2)$.
*Two phases:* $S^0=-tp\,\omega$, so $c=-\beta\omega W$ and $\delta w=g(2\bar\beta\bar\omega\bar W+\beta\omega^2W\bar g)/(1-|g|^2)$; with $w^0=-\omega^2W$ this gives $\delta|w|^2=-\bigl[2\mathrm{Re}\beta\,|W|^2|g|^2+4\mathrm{Re}(\beta W^2\bar g)\bigr]/(1-|g|^2)$.
Subtracting, $\delta E=\bigl[4\mathrm{Re}\beta\,|W|^2|g|^2+2\mathrm{Re}(\beta W^2\bar g)\bigr]/(1-|g|^2)$. Finally $|W|^2=t^2P$, $|g|^2=t^2P^2$ and $W^2\bar g=|W|^2\,\zeta tP$, which gives $L$. $\square$

The same computation holds verbatim in the complexified model of §3 (with $\bar\beta$ an independent variable), and the checker confirms it: through $t^{11}$, $E-L$ has no term of degree below 2 in $(\beta,\bar\beta)$.

**Sign.** $P>0$ and $t^2P^2<1$, so $L(t)$ has the sign of $t\,(\mathrm{Re}\,\gamma+2tP\,\mathrm{Re}\,\beta)$. On every physical line $\mathrm{Re}\,\gamma=|\beta|\cos\varphi_b\ge0$ and $\mathrm{Re}\,\beta=|\beta|\cos(\varphi_b-\theta)\ge0$, so $L\ge0$ for exports. $L\equiv0$ only when $\cos\varphi_b=\cos(\varphi_b-\theta)=0$: resistive phases with a purely reactive return.

Expanding $L$ recovers RETURN_PATH's coefficients: $L=2\mathrm{Re}\gamma\,t^3-4\mathrm{Re}(\zeta\gamma)t^4+O(t^5)$, using $\mathrm{Re}\gamma\,\mathrm{Re}\zeta=\tfrac12[\mathrm{Re}(\zeta\gamma)+\mathrm{Re}\beta]$. The term $-4\mathrm{Re}(\zeta\gamma)t^4$, which made the fourth-order criterion look sign-indefinite, belongs to the exact linear part. What is left is $3|\beta|^2t^4$.

## 3. The quadratic part

**Theorem 1.** For $|\zeta|=1$, complex $\beta$ with $|\beta|\le1$ and real $0<|t|\le q$, write $E(t)=L(t)+N(t)$. Then
$$\Bigl|\frac{N(t)}{|\beta|^2t^4}-3\Bigr|\le\eta_5(|t|),\qquad\Bigl|\frac{N(t)}{|\beta|^2t^4}-3-K_5t\Bigr|\le\eta_6(|t|),$$
$$K_5=-6\cos(2\varphi_b-\theta)-18\cos\theta-24|\beta|\cos\varphi_b-4|\beta|\cos3\varphi_b ,$$
$$\eta_m(t)=\sum_{n=m}^{11}A_nt^{n-4}+\frac{M_N\,(t/T)^{12}}{(1-t/T)\,t^4},\qquad (A_4,\dots,A_{11})=(3,52,438,3240,23319,165760,1171898,8289688),$$
with $T=0.069$ and $M_N=0.05220$. Numerically $\eta_5(q)=0.8392$ and $\eta_6(q)=0.1060$; at $t=3/230$, $\eta_5=0.7653$ and $\eta_6=0.0871$.

*Proof.*
(a) *Complexification.* Treat $t$ as complex and replace $\bar y_i$, $\bar\beta$ by independent unknowns $y_i^*$ and an independent parameter $\beta^*$: $y_i^*=1+c^*u_i+\bar\zeta t_i/y_i$, $c^*=\bar\zeta\beta^*\sum_jt_j\bar u_j/y_j$. For $|t|\le T=0.069$, $|\beta|,|\beta^*|\le\rho=1.01$ and at most two active phases, the map sends the polydisc $\|y-1\|_\infty,\|y^*-1\|_\infty\le0.3$ into itself, since $(1+2\rho)T/0.7=0.2977$, and contracts, with Lipschitz constant $(1+2\rho)T/0.49=0.4253$. So the fixed point is holomorphic in $(t,\beta,\beta^*)$. For real parameters ($t$ real, $\beta^*=\bar\beta$) the physical root of R1 lies within 0.07 of $u$, so $(y,\bar y)$ is that unique fixed point. Hence $E$ and $L$ are restrictions of holomorphic functions $F=w_{\rm one}w_{\rm one}^*-w_{\rm two}w_{\rm two}^*$ and $L(t,\beta,\beta^*)$.
(b) *Size.* $w=\zeta\sum_{\rm active}u_i^2t/y_i^*$, so $|w|,|w^*|\le n_{\rm active}T/0.7$ and $|F|\le5T^2/0.49=0.04858$. With $|P|\le1/0.49$, $|L|\le2T^3|P|^2\rho(1+2T|P|)/(1-T^2|P|^2)=0.00362$. So $|N|\le M_N=0.05220$ on the polydisc.
(c) *Order two in $\beta$.* $F(t,0,0)=0$, and Lemma 1 removes the linear part, so $N$ vanishes to second order in $(\beta,\beta^*)$. For a real-case $\beta_0=|\beta_0|e^{i\psi}$, the function $\lambda\mapsto N(t,\lambda e^{i\psi},\lambda e^{-i\psi})$ is holomorphic on $|\lambda|\le\rho$ with a double zero at 0, so Schwarz's lemma gives $|N|\le M_N|\lambda|^2/\rho^2$. Hence $K(t)=N(t;\beta_0)/|\beta_0|^2$ is holomorphic on $|t|<T$ with $|K|\le M_N$. By Cauchy's estimate its $t^n$ coefficient is at most $M_N/T^n$, which bounds the tail from $t^{12}$ on.
(d) *Exact coefficients.* The checker iterates the fixed-point equations as power series over $\mathbb Q(\omega)[\zeta,\bar\zeta,\beta,\bar\beta]$, with $\zeta\bar\zeta=1$. All coefficients of $E$ come out rational. Every monomial of $N_n$ ($n\le11$) has degree $\ge2$ in $(\beta,\bar\beta)$, so $|N_n(\beta_0)|\le A_n|\beta_0|^2$, where $A_n$ is the sum of the absolute values of the coefficients. $N_4=3|\beta|^2$ and $N_5=-6\mathrm{Re}(\zeta\beta^2)-18|\beta|^2\mathrm{Re}\zeta-24|\beta|^2\mathrm{Re}\gamma-4\mathrm{Re}\gamma^3$, which is $|\beta|^2K_5$ in angles. $\square$

The ratios $A_{n+1}/A_n$ settle near 7.07, consistent with a radius of convergence in $t$ of about 0.14, ten times $q$.

## 4. Exports

**Corollary 1.** Let $\mathrm{Re}\,b\ge0$ and $\mathrm{Re}(b/a)\ge0$. This holds on every physical line, because both $\arg a$ and $\arg b$ lie in $[0,\pi/2]$. If $0<|b|\le|a|$, then for every $0<t\le q$
$$|w_{\rm one}(t)|^2-|w_{\rm two}(t)|^2\ \ge\ L(t)+2.1608\,|\beta|^2t^4\ >\ 0,\qquad L(t)\ge0 .$$
So the one-phase export vertex is strictly worse at every export power. Since the export limit lies inside the domain ($k+2k^2<q$), it is set by one phase and equals RETURN_PATH's $L_+=\frac{3Bs}{|a|}\sqrt{1-(\frac{3BX_{\rm loop}}{s|a|})^2}+\frac{9B^2R_{\rm loop}}{|a|^2}$, for every return angle and every phase angle. At $b=0$ the two vertices tie exactly.

The tightest case, resistive phases with a purely reactive return ($L\equiv0$), gives $E/t^4=2.976,\,2.940,\,2.881,\,2.834$ at $t=0.002,\,0.005,\,0.01,\,0.0141$ for $|b|=|a|$ (floating point), above the proved $2.161$. Over 3,000 random physical lines the smallest observed $N/(|\beta|^2t^4)$ was 2.400.

## 5. Imports

For imports ($t=-\tau$, $0<\tau\le q$), Theorem 1 reads
$$E(-\tau)=-\frac{2\tau^3P^2|\beta|\bigl(\cos\varphi_b-2\tau P\cos(\varphi_b-\theta)\bigr)}{1-\tau^2P^2}+|\beta|^2\tau^4\bigl(3-K_5\tau+R\bigr),\qquad|R|\le\eta_6(\tau),$$
with $P=P(-\tau)\ge1$. Two phases are the worse import vertex when the first, negative term dominates. Its leading order reproduces RETURN_PATH §7's criterion $2\cos\varphi_b\gtrless k(3|\beta|-4\cos(\theta+\varphi_b))$, but now with every order of the linear part and a proved remainder.

**Lemma 2 (two-phase monotonicity).** For $|\zeta|=1$, $|\beta|\le1$, $|w_{\rm two}(t,t,0)|^2$ is strictly increasing in $|t|$ on $0<|t|\le q$. *Proof:* its series is $t^2+\sum_{n\ge3}c_nt^n$ with $|c_n|\le B_n$ for $n\le11$, $(B_3,\dots,B_{11})=(6,21,94,418,2012,10507,63618,405882,2595844)$, and $|c_n|\le M_2/T^n$ beyond, $M_2=4T^2/0.49$. So $\frac{d}{d|t|}|w_{\rm two}|^2\ge|t|\,(2-\sum_{n=3}^{11}nB_n|t|^{n-2}-\text{tail})\ge1.728\,|t|$. $\square$
(The one-phase vertex is monotone by RETURN_PATH §4, and its modulus is at least $\tau$, so the import limit has $\tau\le k$.)

**Corollary 2 (uniform import ordering).** Let $\theta,\varphi_b\in[0,\pi/2]$, $0<|\beta|\le1$ and $k=3B/s\le3/220$. If
$$\cos\varphi_b\ \ge\ c_0(k):\qquad c_0(3/230)=0.04810\ (\text{return }X/R\le20.77),\qquad c_0(3/220)=0.05046\ (X/R\le19.79),$$
then the two-phase import vertex has strictly larger $|w|$ at every $\tau\in(0,k]$, so two phases set the import limit, for every phase $X/R$.
*Proof.* Divide the criterion by $2\tau^3P^2|\beta|$. With $P\ge1$, $|\beta|\le1$, $\cos(\varphi_b-\theta)\le\cos\varphi_b+\sin\theta$, $-K_5\le12\cos\theta+12\cos^2\varphi_b+48\cos\varphi_b$ and $P\le1/(1-2\tau\cos\theta-3\tau^2)$, a sufficient condition (with $c=\cos\varphi_b$) is
$$c\,(1-2\tau P_{\max})>2\tau(1+4.5\tau^2)+\frac{2\tau^2(1+3\tau)}{1-2\tau-3\tau^2}+\frac{\tau(3+\eta_6(\tau))}2+\tau^2(6c^2+24c),\qquad P_{\max}=\frac1{1-2\tau-3\tau^2}.$$
Here the $\theta$-dependent terms were combined through $2\tau\sin\theta+6\tau^2\cos\theta\le2\tau\sqrt{1+9\tau^2}$. The left side decreases and the right side increases in $\tau$, and the difference increases in $c$ on $[0,1]$. The checker verifies the inequality at $\tau=k$, $c=c_0$ in exact rationals. $\square$

**Corollary 3 (which vertex binds at the import limit).** Let $\tau_1=k\sqrt{1-(\mathrm{Im}\,\Gamma_1)^2k^2}-\mathrm{Re}\,\Gamma_1k^2$ with $\Gamma_1=\zeta(1+\beta)$, the power at which the one-phase import vertex reaches $k$ (RETURN_PATH §4). If $E(-\tau_1)<0$, two phases set the import limit. If $E(-\tau_1)>0$, one phase sets it, by Lemma 2. Theorem 1 decides that sign whenever $\bigl|L(-\tau_1)+|\beta|^2\tau_1^4(3-K_5\tau_1)\bigr|>\eta_6(\tau_1)|\beta|^2\tau_1^4$.

Critical return $X/R$ at $k=3/230$: full-model floating point (as in RETURN_PATH §8) and the Theorem 1 bracket. The certified values come from rational interval arithmetic at $X/R$ just outside each bracket. Two phases bind at the left value and one phase at the right value. Each certified interval for $E(-\tau_1)$ includes the remainder band $\pm\eta_6$ and still excludes 0, by $10^{-14}$ to $10^{-11}$ in $|w|^2$.

| phase $X/R$ | $\lvert b\rvert/\lvert a\rvert$ | full model | bracket | certified two / one phase |
|---|---|---|---|---|
| 0 | 0.25 / 0.5 / 1 | 201.889 / 100.945 / 50.473 | [196.90, 207.72] / [98.43, 103.84] / [49.19, 51.89] | 196.895 / 207.718; 98.432 / 103.843; 49.185 / 51.889 |
| 1 | 0.25 / 0.5 / 1 | 41.816 / 34.650 / 25.799 | [41.59, 42.07] / [34.35, 34.99] / [25.45, 26.17] | 41.593 / 42.068; 34.343 / 34.995; 25.453 / 26.175 |
| 3 | 0.25 / 0.5 / 1 | 33.353 / 28.646 / 22.333 | [33.21, 33.52] / [28.43, 28.89] / [22.07, 22.62] | 33.206 / 33.518; 28.429 / 28.888; 22.065 / 22.622 |
| 10 | 0.25 / 0.5 / 1 | 32.289 / 27.867 / 21.869 | [32.15, 32.44] / [27.66, 28.10] / [21.61, 22.15] | 32.148 / 32.445; 27.658 / 28.099; 21.607 / 22.150 |
| 30 | 0.25 / 0.5 / 1 | 32.244 / 27.837 / 21.855 | [32.10, 32.40] / [27.63, 28.07] / [21.59, 22.13] | 32.103 / 32.400; 27.627 / 28.069; 21.591 / 22.136 |
| ∞ | 0.25 / 0.5 / 1 | 32.266 / 27.855 / 21.868 | [32.13, 32.42] / [27.65, 28.09] / [21.61, 22.15] | 32.125 / 32.423; 27.645 / 28.089; 21.604 / 22.150 |

(Phase $X/R=\infty$ means a lossless phase conductor, $\theta=\pi/2$. Theorem 1 needs only $|\zeta|=1$.)

## 6. What changes in RETURN_PATH's conclusions

* RETURN_PATH's ordering theorem needed return $X/R\le2.676$ for exports and $\le3.566$ for imports; the gap between those values and about 21 was floating point only. Now: exports hold for every return angle, imports up to 20.77 at 230 V (19.79 at 220 V), and the flip region above is located with proved brackets.
* The fourth-order criterion of RETURN_PATH §7 is explained. Its sign-indefinite term $-4\mathrm{Re}(\zeta\gamma)t^4$ belongs to the exact linear part $L$, which is non-negative for exports on physical lines. The genuinely quadratic part is $3|\beta|^2t^4$ up to a proved 28%, or 3.5% once the explicit $t^5$ term is kept.
* For REACTANCE's lines ($b=\rho a$, one common angle) the same statements hold with $X/R$ the common value. So exports always bind with one phase, and imports with two phases up to $X/R\approx20.8$ at 230 V.

## 7. How this was checked

`python3 phase_order.py` (18/18, about 30 s):

* **Part A, exact (12 checks):** the series of both vertices through $t^{11}$ over $\mathbb Q(\omega)[\zeta,\bar\zeta,\beta,\bar\beta]$, with rational coefficients; the gap vanishes through $t^2$ and starts with $2\mathrm{Re}\gamma\,t^3$; $E-L$ has no term below degree 2 in $\beta$ (Lemma 1 to order 11); $N_4=3|\beta|^2$ and the stated $N_5$; $|w_{\rm two}|^2=t^2+O(t^3)$; the polydisc self-map and contraction; $M_N$, $\eta_5$, $\eta_6$, $c_N=2.1608$; Lemma 2's margin; Corollary 2 at 230 V and 220 V.
* **Part B, floating point (7 checks plus tables):** the series against direct solves on 400 random lines (any phase angle, complex $\beta$, both signs; error $3\cdot10^{-8}$ of $|\beta|^2t^4$); the closed form of $P$; exports on 3,000 random physical lines; the observed constants (50.8 against the proved 59.5 for $\eta_5/t$; 402.7 against 533.1 after the $t^5$ term); two-phase monotonicity on 200 random lines; every full-model critical value inside its bracket; Corollary 2 below every critical value.
* **Part C, rational interval arithmetic (1 check):** the 36 certified orderings of the table in §5.

## 8. Limitations

* The model is RETURN_PATH's: a fully transposed symmetric line, equal per-phase boxes, $|b|\le|a|$, and the hat-unit domain $|t|\le q$. Untransposed geometry is not covered.
* The certified table brackets the critical value. It does not prove that the ordering changes only once between the two certified points; Corollary 2 covers everything below 20.77 at 230 V, and floating point shows a single change.
* $|b|>|a|$ remains open here. The method extends directly: only $\rho$ and the polydisc change, and the exact series are already computed for general $\beta$. [REDUCED_NEUTRAL.md](REDUCED_NEUTRAL.md) has since done this for $|b|\le2|a|$.
* No field data: whether real low-voltage return paths reach $X/R\approx20$ is RETURN_PATH's next question (3).

## Handoff

* **What changed:** new files PHASE_ORDER.md (this note) and phase_order.py in projects/grid-envelopes/. No other file was edited.
* **How it was checked:** exact rational series and bounds (Part A), floating-point solves of the full model (Part B), rational interval arithmetic (Part C).
* **What remains uncertain:** nothing in the proofs depends on floating point. Independent review of Lemma 1's algebra and of step (c) of Theorem 1 (Schwarz plus Cauchy) would be valuable. A [separate AI check](SCHWARZ_CAUCHY.md) (21 December 2026) found step (c) valid and tested its hypotheses on the complexified model. Separately written exact-integer series code ([`phase_order_series_check.py`](phase_order_series_check.py), not a computer algebra system) reproduced Lemma 1, $N_4$, $N_5$, all $A_n$ and $B_n$, and the 0.07 root bound. Expert review is still open.
* **GLOBAL.md (done 16 December 2026: recorded as R16; the suggestion below is kept for reference):** an agent with edit rights should add an evidence entry under the grid-envelopes row, for example: "PHASE_ORDER: for the symmetric line model with $|b|\le|a|$, the one-minus-two-phase gap is an exact linear term (non-negative for exports on physical lines) plus $3|\beta|^2t^4$ up to a proved 28%. Hence one phase sets the export limit for every return angle, and two phases set the import limit for every phase angle when the return path's $X/R\le20.77$ (230 V, $B=1$ V; 19.79 at 220 V). All tabulated import flip points are certified within about ±1.3% (±3% for resistive phases) (proved; exact series to $t^{11}$ plus a Cauchy tail)." RETURN_PATH's open item "export ordering for return $X/R>2.676$" can be marked closed.
* **Next questions:** (1) constants for $|b|\le2|a|$; (2) a cited typical return-path $X/R$ for LV cables and overhead lines; (3) the signed-pattern band of SIGNED_RETURN, whose third-order coefficient might be handled by the same exact-series-plus-Cauchy method; (4) an independent check in a proof assistant.
