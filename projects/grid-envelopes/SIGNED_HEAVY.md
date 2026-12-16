# SIGNED_HEAVY: the signed corner on transposed lines with return couplings up to 4.57 times the phase impedance

[Signed cap on a general line](SIGNED_RETURN.md) · [Signed corner for reduced neutrals](SIGNED_NEUTRAL.md) · [Heavy phase order](HEAVY_PHASE_ORDER.md) · [Return split](RETURN_SPLIT.md) · [Checker](signed_heavy.py)

16 December 2026 · AI-authored proofs and a computer-assisted certificate (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used. Builds on [RETURN_SPLIT](RETURN_SPLIT.md) (Theorem A′), [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md) (its parameter-free bounds, Lemma 2 and its certificate code), [SIGNED_RETURN](SIGNED_RETURN.md) (§2, reduction to two vertices) and [SIGNED_NEUTRAL](SIGNED_NEUTRAL.md) (the third- and fifth-order laws).

Status: Theorem 1 (corner reduction on the signed cube) and Lemma 2 (the cap lies inside it) are **proved**, with every constant checked in exact rational arithmetic. Theorem 5 (which signed corner binds) is **certified** by interval Taylor arithmetic with outward rounding over every phase angle, every return X/R up to 1000 and every coupling ratio from 2 to 4.57, on top of a proved third-order coefficient (Lemma 3) and a proved Cauchy tail (Lemma 4). The thresholds and caps in §5 are floating point. Checker: [signed_heavy.py](signed_heavy.py) (standard library only, 12/12 checks, about 3 min on 4 cores).

This is a model result about one source, one transposed line segment and three single-phase prosumers, as in R16. It says nothing about deployed feeders, adoption or emissions.

## Claim

Write the symmetric (transposed) line as $V=su+aI+b\,\mathbf 1\mathbf 1^TI$ ([RETURN_PATH §1](RETURN_PATH.md)), with phase angle $\theta=\arg a$ and return angle $\varphi=\arg b$ both in $[0,\pi/2]$ (nonnegative resistances and reactances), return X/R $=\tan\varphi$, and coupling ratio $g=|b|/|a|$. Take $220\le s\le240$ V, $0<B\le1$ V, and the symmetric signed box $[-L,L]^3$ of per-phase powers with $\tau=|a|L/s^2$. As in [SIGNED_RETURN](SIGNED_RETURN.md), **EII** is one phase exporting $L$ and two importing $L$, and **EEI** is two exporting and one importing.

1. **Corner reduction on the signed cube up to $g=4.57$ (Theorem 1, proved).** For every such line with $g\le4.57$ and every point of the cube $[-q,q]^3$, with $q=0.0075$ for $220\le s\le230$ V and $q=0.0072$ for $230\le s\le240$ V, there is exactly one operating point in the voltage band, the band never binds, and $|w|^2$ is strictly convex in each power. So on every signed box inside the cube the largest imbalance is at a vertex, and the signed limit is $\max(G(\tau),G(-\tau))$, where $G(\tau)$ is $|w|$ at EII and $G(-\tau)$ at EEI. This needs no hypothesis on the vertices; [HEAVY_RETURN](HEAVY_RETURN.md) covered mixed-sign boxes only up to $4|a|$ and only when their vertices pass the neutral test.
2. **The cap lies inside the cube (Lemma 2, proved).** At the cube's EII vertex $|w|$ already exceeds $k=3B/s$, so the symmetric signed cap is below $q$.
3. **One export with two imports sets the cap (Theorem 5, certified).** For $2\le g\le4.57$, every phase angle and every return X/R up to 1000, $G(\tau)>G(-\tau)$ for all $0<\tau\le0.0075$. So EII sets the symmetric signed cap, uniformly in $s\in[220,240]$ V and $B\le1$ V, and it is the larger class on every smaller symmetric box too. This is SIGNED_NEUTRAL's angle rule carried from $|b|\le2|a|$ to $4.57|a|$, with the third-order law $G(\tau)^2-G(-\tau)^2=16g\cos\varphi\,\tau^3+O(\tau^5)$ (Lemma 3).
4. **Consequence for real lines (model result).** Every one of [RETURN_XR](RETURN_XR.md)'s 319 standard configurations with $2<g\le4.57$ has return X/R at most 5.04, far inside the certified range. With [SIGNED_NEUTRAL](SIGNED_NEUTRAL.md) for $g\le2$, one export with two imports now provably sets the symmetric signed cap on all 4,720 configurations of RETURN_XR in the transposed model. With [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md) and [REDUCED_NEUTRAL](REDUCED_NEUTRAL.md), all three of R16's patterns (one export, two imports, and one export with two imports on the signed box) are proved on every one of them.

In floating point the binding class changes at a return X/R between 1058 ($g=4.57$) and 1842 ($g=2$) over the whole range $0<\tau\le0.0075$ (§5), so the certified 1000 is within 5.5% of the truth at $g=4.57$. When the return path is purely reactive, EEI binds instead in floating point; that case is not proved here for $g>2$.

## 1. Model and notation

As in [HEAVY_PHASE_ORDER §1](HEAVY_PHASE_ORDER.md): hat units $z=u+\hat Z\hat h$, $\hat h_i=t_i/\overline{z_i}$, $u=(1,\omega^2,\omega)$, $\hat Z=\zeta I+\gamma\mathbf 1\mathbf 1^T$ with $\zeta=e^{i\theta}$ and $\gamma=b/|a|=ge^{i\varphi}$, imbalance $w=u^Tz$, $N=s|w|/3\le B$, so $|w|\le k=3B/s\le3/220$. Since $\hat Z^Tu=\zeta u$, $w=\zeta\sum_lu_l\hat h_l$.

On the signed box take $t=\tau v$ with $v=(1,-1,-1)$, so $\tau>0$ is EII and $\tau<0$ is EEI, and put $G(\tau)=|w(\tau v)|$ and $D(\tau)=G(\tau)^2-G(-\tau)^2$. The identities used are $\sum_lu_l=\sum_lu_l^2=0$, $\sum_lv_lu_l=\sum_lv_lu_l^2=2$, $\sum_lv_l=-1$ and $u_l^3=1$.

## 2. Corner reduction on the signed cube (Theorem 1)

Theorem A′ of [RETURN_SPLIT §2](RETURN_SPLIT.md) is stated for the export and import boxes, but its proof uses only $|t_l|\le q$ on the whole domain and, on each box $B$ of the partition, the box quantities $q_l=\max_B|t_l|$, $\lambda_B$ and $\Lambda^i_B$. So it holds word for word on the cube $T=[-q,q]^3$, with these changes, all taken with $\beta=\gamma$, $A=\zeta I$ and $b=4.57\ge|\gamma|$ as in [HEAVY_PHASE_ORDER §2.2](HEAVY_PHASE_ORDER.md):

* **(L).** On the cube, $\lambda_T(u)=\lambda_T(u^2)=2q$: the vertices $\pm q\mathbf 1$ give 0, and the six mixed vertices give $q|1-\omega^2-\omega|=2q$. With $\lambda_T(A_{i\cdot}\circ u)=q$, (L) reads $q+dqr\le r_a$ and $2q+bH\tau+3dqr_a\le H$ with $\tau=2q+3dqr$.
* **(P).** The cube is split into the $2^3$ orthant boxes $\prod_l[0,q]$ or $[-q,0]$ (the checker also allows $4^3$), so every box has one sign per coordinate. On a box, $\lambda_B(c)=\lambda_B(u^2)=\lambda_B(u)$, $|v_j|=1$, $\eta_i\le dq_i$, and $\lambda_B(v\circ u^2)=\max_B|t_1+t_2+t_3|$, because $v_lu_l^2=\zeta u_l^3=\zeta$ (for a same-sign box this is $Q$, as in HEAVY_PHASE_ORDER). Further $\Lambda^i_B\le|1+\zeta t_i|+b\lambda_B(u)$ with $|1+\zeta t_i|\le1+q_i$ where the box allows $t_i>0$ and $\le1+q_i^2/2$ where $t_i\le0$ (because $\mathrm{Re}\,\zeta\ge0$).
* **Lower voltage bound.** [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md) Lemma 2 holds box by box: $|z_i|\ge\ell_i-b\lambda_B(u)-d\rho_Bq_i-b\Gamma_B$ with $\ell_i=1$ where $t_i\ge0$ on the box and $\ell_i=1-q_i$ where $t_i\le0$.

**Theorem 1.** For every symmetric line with $\theta,\varphi\in[0,\pi/2]$ and $g\le4.57$, conditions (L), (U) and (P) of Theorem A′ hold on $[-0.0075,0.0075]^3$ for $s\in[220,230]$ V and on $[-0.0072,0.0072]^3$ for $s\in[230,240]$ V. Hence at every point of the cube there is exactly one operating point with phase voltages in $[200,260]$ V, the voltage band never binds, and $|w|^2$ is strictly convex along every segment parallel to a coordinate axis. On every box inside the cube the largest $|w|$ is at a vertex, and for $L\le q$ the signed limit on $[-L,L]^3$ is $M(L)=\max(G(L),G(-L))$.

*Proof.* The conditions are checked in exact rational arithmetic, every quotient and square root rounded outward (check A1): one partition into $2^3$ boxes suffices on both intervals, with location radius $r=0.0835$ and $0.0798$, $|z_i|\le1.0835$ and $1.0798$ against the limits $260/230$ and $260/240=1.0833$, and $|z_i|\ge0.9165$ and $0.9202$. Theorem A′ then gives uniqueness, the voltage band and convexity. Convexity along each axis puts the maximum of $|w|$ over a box at a vertex. With uniqueness, [SIGNED_RETURN §2](SIGNED_RETURN.md) applies word for word: the cyclic relabeling gives $w=0$ at $\pm(L,L,L)$ and makes the six mixed vertices two classes of equal $|w|$, $G(L)$ and $G(-L)$. $\square$

The half-width 0.0075 does not work above 230 V: at 240 V its bound on $|z_i|$ exceeds $260/240$ (check A3). That bound is nearly sharp: in floating point $|z_i|$ reaches 1.078 at a vertex of that cube ($g=4.57$, $\theta=0$, return angle 60°), against $260/240=1.0833$. Hence the two half-widths.

## 3. The cap lies inside the cube (Lemma 2)

**Lemma 2.** For $g\le4.57$, $G(0.0075)\ge0.014080>3/220$ and $G(0.0072)\ge0.013563>3/230$. So for $s\in[220,230]$ V the symmetric signed cap $L^*$ satisfies $\tau^*<0.0075$, and for $s\in[230,240]$ V it satisfies $\tau^*<0.0072$.

*Proof.* Apply Theorem A′'s refinement to the one-point box $\{qv\}$ inside the cube. By its "size of $w$" step, $w=\sum_ic_it_i-\sum_iv_it_iu_ip_i\overline{e_i}$ with $c_i=\zeta u_i^2$, $\overline{e_i}=\overline{\zeta t_ip_i}+\bar\gamma\overline{S_h}$, $|p_i|\le d$ and $|S_h|\le H_B$. Here $|\sum_ic_it_i|=q|\sum_iu_i^2v_i|=2q$ and $|\sum_iv_it_iu_ip_i|\le|\sum_it_i|+3d\rho_Bq=q+3d\rho_Bq$, so
$$G(q)\ge2q-bH_B(q+3d\rho_Bq)-3d^2q^2 .$$
The constants are computed exactly from the location radius of Theorem 1 (check A2). Since $k=3B/s\le3/s_1$ on each interval and $M(L)$ is continuous and nondecreasing with $M(0)=0$, the first $L$ with $M(L)=k$ is below $q$. $\square$

In floating point the largest cap at 220 V over a 10° grid of both angles is $\tau^*=0.006865$ at $g=4.57$ (check D5), so the cube is about 9% larger than needed.

## 4. Which corner binds (Lemmas 3–4, Theorem 5)

### 4.1 The third-order law

**Lemma 3.** $D(\tau)$ has only odd powers, and $D(\tau)=16g\cos\varphi\,\tau^3+O(\tau^5)$.

*Proof.* $D$ is odd by definition. Write $p_l=1/\overline{z_l}=u_l+p_{l,1}\tau+O(\tau^2)$. At first order $z_{i,1}=\sum_l\hat Z_{il}v_lu_l=\zeta v_iu_i+2\gamma$, so $p_{l,1}=-u_l^2\overline{z_{l,1}}=-\bar\zeta v_lu_l-2\bar\gamma u_l^2$. Then $w=\zeta\tau\sum_lu_lv_lp_l$ has $w_1=\zeta\sum_lu_l^2v_l=2\zeta$ and $w_2=\zeta\sum_lu_lv_lp_{l,1}=-\sum_lu_l^2-2\zeta\bar\gamma\sum_lv_l=2\zeta\bar\gamma$. So $G(\tau)^2=4\tau^2+2\mathrm{Re}(w_1\overline{w_2})\tau^3+O(\tau^4)=4\tau^2+8\mathrm{Re}\,\gamma\,\tau^3+O(\tau^4)$, and $D=16\,\mathrm{Re}\,\gamma\,\tau^3+O(\tau^5)$. $\square$

This is SIGNED_NEUTRAL's $c_3$; its fifth-order law $D_5=16g(A\cos\varphi+B)$ is a polynomial identity in $\gamma$ and holds here too (check D2, at 40 random lines with $g\le4.57$).

### 4.2 Holomorphic extension and Cauchy bounds

**Lemma 4.** Let $R=21/50$, $T=\min\bigl(R(1-R)/(1+g(2+R)),\ 0.999(1-R)^2/(1+3g)\bigr)$ and $M=2T^2(2+R)^2/(1-R)^2$. Replace $\overline{z}$ by an independent unknown $\tilde z=\bar u+\tilde e$ and let $\tau$ be complex. For $|\tau|\le T$ the system $e_i=\tau\sum_l\hat Z_{il}v_l/\tilde z_l$, $\tilde e_i=\tau\sum_l\overline{\hat Z_{il}}v_l/z_l$ has exactly one solution with $|e_i|,|\tilde e_i|\le R$; it is holomorphic in $\tau$, and $\Phi=w\tilde w$ with $w=\zeta\tau\sum_lu_lv_l/\tilde z_l$ and $\tilde w=\bar\zeta\tau\sum_l\overline{u_l}v_l/z_l$ satisfies $|\Phi(\tau)-\Phi(-\tau)|\le M$. At real $\tau$ with $|\tau|\le0.0075$ this solution is the physical operating point, and $\Phi(\tau)-\Phi(-\tau)=D(\tau)$. Hence $|D_n|\le M/T^n$. At $g=4.57$, $T=0.02020$, $M=0.01421$ and $0.0075=0.371\,T$.

*Proof.* $\tilde p_l=1/\tilde z_l=u_l/(1+x_l)$ with $x_l=u_l\tilde e_l$, $|x_l|\le R$, so $|\tilde p_l|\le1/(1-R)$ and $|\sum_lv_l\tilde p_l|\le|\sum_lv_lu_l|+3R/(1-R)=(2+R)/(1-R)$. Hence $|e_i|\le T(1+g(2+R))/(1-R)\le R$ (self-map), and the same holds for $\tilde e$. The derivative of $\tilde p_l$ in $\tilde e_l$ is at most $1/(1-R)^2$, so the map has Lipschitz constant at most $T(1+3g)/(1-R)^2<1$ (contraction), and the fixed point is the uniform limit of holomorphic iterates. Since $\sum_lu_l^2v_l=2$, the same estimate gives $|w|,|\tilde w|\le T(2+R)/(1-R)$. For real $\tau$ the conjugated system has the conjugated solution, so uniqueness gives $\tilde e=\bar e$ and $\Phi=G^2$. Theorem 1's location step puts the physical operating point within $r=0.0835<R$ of $u$ for $|\tau|\le0.0075$, so it is this fixed point. Cauchy's estimate on $|\tau|\le T$ gives the coefficient bound. The self-map and contraction inequalities only get easier as $g$ decreases, so the constants computed at the top of a $g$-slab hold on the whole slab. $\square$

### 4.3 The certificate

Write $D(\tau)/\tau^3=D_3+\tau^2H(\tau)$ with $D_3=16g\cos\varphi$ and $H=\sum_{n\ge5\text{ odd}}D_n\tau^{n-5}$. On a box of parameters $\sigma=\tan(\theta/2)\in[\sigma_0,\sigma_1]$, $r=\tan(\varphi/2)\in[r_0,r_1]$, $g\in[g_0,g_1]$, the checker:

* computes $D_5,\dots,D_{21}$ by the recursion $z_{i,n}=\sum_l\hat Z_{il}v_lp_{l,n-1}$, $p_{l,n}=-u_l\sum_{m=1}^n\overline{z_{l,m}}\,p_{l,n-m}$, $w_n=\zeta\sum_lu_lv_lp_{l,n-1}$, $\Phi_n=\sum_mw_m\overline{w_{n-m}}$, $D_n=2\Phi_n$ ($n$ odd), in disc arithmetic (complex midpoint and radius, every operation rounded outward), with forward-mode derivatives in $(\sigma,r,g)$, and encloses each $D_n$ on the box by a centered form (its value at the center plus the derivative bound times the half-widths), as in [HEAVY_PHASE_ORDER §3.3](HEAVY_PHASE_ORDER.md);
* bounds the tail beyond order 21 by Lemma 4: $|\sum_{n>21}D_n\tau^{n-5}|\le(M/T^5)\,x^{17}/(1-x)$, $x=\tau/T$, which adds at most $1.8\cdot10^{-5}$ to $D/\tau^3$ at $\tau=0.0075$ (check B2);
* uses the exact $D_3\ge16g_0\cos\varphi(r_1)$ and asks $D_3+\tau^2H(\tau)>0$ on six subintervals of $(0,0.0075]$, evaluating $H$ by interval Horner in $\tau^2$;
* bisects a failing box along the parameter whose derivative term is largest.

**Theorem 5 (certified).** For $2\le g\le4.57$, $0\le\theta\le\pi/2$ and $0\le\varphi\le\arctan1000$, $G(\tau)>G(-\tau)$ for every $0<\tau\le0.0075$.

*Proof.* The certificate passes on eleven slabs of width 0.25 in $g$ (the last 4.5–4.57), each starting from a $4\times8$ grid in $(\sigma,r)$: 11,653 boxes, 22,954 box checks, smallest margin $2.1\cdot10^{-6}$ in $D/\tau^3$ (check C1). $\square$

**Corollary 6.** On every symmetric line with $2\le g\le4.57$, $\theta\in[0,\pi/2]$ and return X/R at most 1000, at every $s\in[220,240]$ V and $0<B\le1$ V, the symmetric signed cap is set by EII alone: $G(\tau^*)=k>G(-\tau^*)$. For every $L$ up to the cap the signed limit is $G(L)$.

*Proof.* By Lemma 2 the cap is below 0.0075, Theorem 1 makes the signed limit $\max(G,G(-\cdot))$ there, and Theorem 5 makes $G$ the larger. $\square$

With the return X/R raised to 1100 at $g\in[4.5,4.57]$, or to 2000 at $g\in[2,2.25]$, the certificate gets stuck on boxes with return X/R from 1091 and 1970 (check C2), close to the floating-point thresholds below.

## 5. Floating-point thresholds and reference caps

Largest return X/R with $D>0$ on all of $0<\tau\le0.0075$, at the worst phase angle (check D4):

| $g$ | 2 | 2.5 | 3 | 3.5 | 4 | 4.57 |
|---|---|---|---|---|---|---|
| return X/R | 1842 | 1625 | 1448 | 1301 | 1177 | 1058 |
| worst phase angle | 36° | 33° | 30° | 30° | 27° | 27° |

On $0<\tau\le0.0069$, which contains every cap found in check D5, the same thresholds are 2178 to 1256. The threshold falls with $g$ roughly as SIGNED_NEUTRAL's fifth-order term predicts: near $\varphi=90°$ the sign is set by $\cos\varphi+\tau^2B$ with $B=-3g\cos\theta-5\sin2\theta$.

Reference caps ($|a|=0.4$ Ω, $s=230$ V, $B=1$ V, W per phase, floating point):

| phase X/R | $\lvert b\rvert/\lvert a\rvert$ | return X/R | cap | binds | proved by |
|---|---|---|---|---|---|
| 0.25 | 3 | 0.25 | 845.789 | EII | Corollary 6 |
| 1 | 3 | 1 | 851.417 | EII | Corollary 6 |
| 1 | 4 | 1 | 848.104 | EII | Corollary 6 |
| 0.25 | 4.57 | 0.5 | 839.857 | EII | Corollary 6 |
| 1 | 4.57 | 5 | 861.975 | EII | Corollary 6 |
| 3 | 4.57 | 5 | 862.315 | EII | Corollary 6 |
| 1 | 4.57 | 1000 | 867.530 | EII | Corollary 6 |
| 0 | 4.57 | purely reactive | 866.744 | EEI | not proved |

At $g=4.57$ with a resistive return the EEI corner's $|w|$ at the cap is about 5% below EII's; near X/R 1000 the two differ by about $2\cdot10^{-5}$ of $k$.

## 6. What changes in R16's conclusions

* R16's corner reduction holds on the signed cube for every transposed line with return coupling up to $4.57|a|$ and every angle, so signed boxes, not only the export and import boxes, are decided at their vertices there.
* One export with two imports sets the symmetric signed cap for $2\le g\le4.57$ whenever the return resistance is nonnegative and the return X/R is at most 1000, at every $s$ from 220 to 240 V.
* So, in the transposed model, all three of R16's patterns are proved on every one of RETURN_XR's 4,720 standard configurations: REDUCED_NEUTRAL and SIGNED_NEUTRAL for the 4,401 with $g\le2$, HEAVY_PHASE_ORDER and this note for the 319 with $2<g\le4.57$ (return X/R at most 5.04 throughout).

## 7. How this was checked

`python3 signed_heavy.py` (12/12, about 3 min on 4 cores):

* **Part A, exact (3 checks):** A1 Theorem 1's conditions on both $s$-intervals; A2 Lemma 2's vertex bounds; A3 the half-width 0.0075 fails at 240 V (the upper voltage bound).
* **Part B, exact (2 checks):** B1 Lemma 4's self-map, contraction, range ($0.371T$) and the physical root inside the polydisc (location radius $0.0835<0.42$); B2 the Cauchy tail's contribution at $\tau=0.0075$ ($1.8\cdot10^{-5}$, below 0.1% of the smallest $D_3$).
* **Part C, interval certificate (2 checks):** C1 Theorem 5 on all cores; C2 the certificate gets stuck just past the floating-point threshold.
* **Part D, floating point (5 checks):** D1 the order-27 series of $D$ against direct solves (largest error $1.9\cdot10^{-11}$ of $16g\tau^3$); D2 $D_1=0$, $D_3=16g\cos\varphi$ and SIGNED_NEUTRAL's $D_5$ at 40 random lines; D3 the centered enclosures contain the floating-point coefficients at random points (at most 0.169 of the allowed width used); D4 the thresholds of §5; D5 the caps at 220 V stay below 0.0075.

The certificate reuses [heavy_phase_order.py](heavy_phase_order.py)'s disc arithmetic. While writing this note, three roundings in that file's Part C were made directed (a sum of radii, two products in the margin, and a complex modulus in the centered form). Its checker was re-run with the same output (13/13).

## 8. Limitations

* Same model limits as R16: a fully transposed symmetric line, one segment, no shunt elements, no reactive power, no other loads, one customer per phase, equal ranges on the three phases (so only EII and EEI compete).
* Theorem 5 needs the return X/R to be at most 1000. The highly reactive band is not decided for $g>2$, and the purely reactive case (EEI in floating point) is not proved here; for $g\le2$ SIGNED_NEUTRAL's fourth-order rule proves EEI there for most phase angles (its Corollary 3).
* Theorem 5 is computer-assisted: its correctness rests on the disc arithmetic, the centered forms and the bisection driver. The arithmetic rounds every operation outward, and check D3 tests the enclosures, but the code has not been independently reviewed.
* The caps themselves are floating point. Certifying one needs an interval enclosure at its EII vertex only.
* Above $4.57|a|$ nothing is proved for the signed cube. On the same-sign boxes the voltage band never binds up to $5.294|a|$ ([BAND_THRESHOLD](BAND_THRESHOLD.md)); on the signed cube it binds between $5.3|a|$ and $6|a|$ in floating point.

## Handoff

* **What changed:** new files SIGNED_HEAVY.md (this note) and signed_heavy.py in projects/grid-envelopes/; heavy_phase_order.py (three roundings made directed, same output); R16's row and the Grid envelopes row in GLOBAL.md, the R16 paragraph of README.md, NEXT.md and the next-question lists of HEAVY_PHASE_ORDER and SIGNED_NEUTRAL point here (16 December 2026).
* **How it was checked:** §7. Theorem 1 and Lemma 2 use exact rational arithmetic only; Theorem 5 uses outward-rounded floating-point interval arithmetic.
* **What remains uncertain:** an independent review of the certificate code, shared with HEAVY_PHASE_ORDER.
* **Next questions:** (1) the voltage threshold between $4.57|a|$ and $5|a|$ (answered on the same-sign boxes by [BAND_THRESHOLD](BAND_THRESHOLD.md), and on the cube of the signed limit by [SIGNED_THRESHOLD](SIGNED_THRESHOLD.md): Theorem 1's corner reduction holds there up to $5.912|a|$ and fails at $5.9122|a|$); (2) EEI for a purely reactive return at $g>2$ (a certificate for $D/\tau^5<0$ at $\varphi=90°$ away from the lossless tie at $\theta=90°$); (3) certified enclosures of the reference caps; (4) a proof that the import ordering changes only once in the return angle.
