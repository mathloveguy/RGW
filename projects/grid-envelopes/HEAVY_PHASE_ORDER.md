# HEAVY_PHASE_ORDER: which phases bind on transposed lines with return couplings up to 4.57 times the phase impedance

[Return split](RETURN_SPLIT.md) · [Reduced neutrals](REDUCED_NEUTRAL.md) · [Heavy return couplings](HEAVY_RETURN.md) · [Return X/R of real lines](RETURN_XR.md) · [Checker](heavy_phase_order.py)

16 December 2026 · AI-authored proofs and a computer-assisted certificate (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used. Builds on [RETURN_SPLIT](RETURN_SPLIT.md) (Theorem A′), [BINDING_SETS](BINDING_SETS.md) (Lemma 2, cyclic symmetry) and [HEAVY_RETURN](HEAVY_RETURN.md) (Lemma 2).

Status: Theorem 1 (corner reduction) is **proved**, with every constant checked in exact rational arithmetic. Theorems 2 and 3 (which phases bind) are **certified** by interval Taylor arithmetic with outward rounding over every phase angle, return angle and coupling ratio in their range, on top of a proved third-order coefficient and a proved Cauchy tail. The critical return X/R values in §4 are floating point. Checker: [heavy_phase_order.py](heavy_phase_order.py) (standard library only, 13/13 checks, about 3 min on 4 cores and roughly four times as long on one).

This is a model result about one source, one transposed line segment and three single-phase prosumers, as in R16. It says nothing about deployed feeders, adoption or emissions.

## Claim

Write the symmetric (transposed) line as $V=su+aI+b\,\mathbf 1\mathbf 1^TI$ ([RETURN_PATH §1](RETURN_PATH.md)), with phase angle $\theta=\arg a$ and return angle $\varphi=\arg b$ both in $[0,\pi/2]$ (nonnegative resistances and reactances), return X/R $=\tan\varphi$, and coupling ratio $g=|b|/|a|$. Take $220\le s\le240$ V and $0<B\le1$ V.

1. **Corner reduction up to $g=4.57$, for every line (Theorem 1, proved).** On every such line with $g\le4.57$, at every point of the export box $[0,q_+]^3$ and the import box $[-q_-,0]^3$, which contain every box that R16's limits are taken over, there is exactly one operating point in the voltage band, the band never binds, and $|w|^2$ is strictly convex in each power. So a box of same-sign powers is feasible exactly when its vertices satisfy $N\le B$, and the common export or import limit is the smallest vertex-ray limit. This needs no hypothesis on the vertices: it extends [HEAVY_RETURN](HEAVY_RETURN.md)'s result for same-sign boxes from $4|a|$ to $4.57|a|$, and proves convexity on the whole export and import boxes, where HEAVY_RETURN proved it only on boxes whose vertices pass the neutral test.
2. **One export binds for every angle (Theorem 2, certified).** For $2\le g\le4.57$ and every $\theta,\varphi$, the one-phase vertex reaches the neutral limit first, so the export limit is the closed form $L_+=\frac{3Bs}{|a|}\sqrt{1-(\frac{3BX_{\rm loop}}{s|a|})^2}+\frac{9B^2R_{\rm loop}}{|a|^2}$ with $R_{\rm loop}+iX_{\rm loop}=a+b$, as REDUCED_NEUTRAL proved for $g\le2$.
3. **Two imports bind unless the return path is highly reactive (Theorem 3, certified).** For every phase angle, two phases set the import limit when the return X/R is at most

| $g=\lvert b\rvert/\lvert a\rvert$ | 2–2.25 | 2.25–2.5 | 2.5–2.75 | 2.75–3 | 3–3.25 | 3.25–3.5 | 3.5–3.75 | 3.75–4 | 4–4.25 | 4.25–4.5 | 4.5–4.57 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| certified return X/R bound | 13.3 | 12.4 | 11.6 | 11.0 | 10.4 | 9.8 | 9.3 | 8.9 | 8.4 | 8.1 | 8.0 |

uniformly in $s\in[220,240]$ V and $B\le1$ V. In floating point the ordering actually changes at a return X/R of 8.20 at $g=4.57$ and 220 V with reactive phases (§4), so the certificate is within 2.4% of the truth there.

4. **Consequence for real lines (model result).** [RETURN_XR](RETURN_XR.md) found 319 standard configurations (source-earthed cables and bundles with half or quarter-section neutrals) with $2<g\le4.57$, all with return X/R at most 5.04, and could only check them in floating point; for the 20 with $g>4$ even the corner reduction and the voltage band were floating point only. Theorems 1–3 now prove, in the transposed model, that every one of them has a well-defined corner reduction and binds one export and two imports. With [REDUCED_NEUTRAL](REDUCED_NEUTRAL.md) for $g\le2$, this covers all 4,720 configurations of RETURN_XR.

The method stops near 4.57: the same parameter-free bounds fail at $g=5$ between 235 and 240 V, on the upper voltage bound (check A2). That is consistent with HEAVY_RETURN's interval-certified point at $5|a|$ where the voltage band binds first, but A2 itself proves nothing at $5|a|$.

## 1. Model and notation

Hat units as in [UNTRANSPOSED_CORNERS §1](UNTRANSPOSED_CORNERS.md#1-model) and [RETURN_SPLIT §2](RETURN_SPLIT.md#2-theorem-a): $z=V/s=u+\hat Z\hat h$, $\hat h_i=t_i/\overline{z_i}$, $t_i=|a|P_i/s^2$ (export positive), $u=(1,\omega^2,\omega)$ with $\omega=e^{2\pi i/3}$, $w=u^Tz$, $N=s|w|/3\le B$, i.e. $|w|\le k=3B/s\le3/220$. For the transposed line
$$\hat Z=\zeta I+\gamma\mathbf 1\mathbf 1^T,\qquad \zeta=e^{i\theta},\quad \gamma=b/|a|=g\,e^{i\varphi},\quad \mu=\zeta+\gamma .$$
Since $\mathbf 1^Tu=0$ and $u^Tu=0$, $v=\hat Z^Tu=\zeta u$ and $w=\zeta\sum_lu_l\hat h_l$. The model depends on $s$ only through $k$ and the band $[200/s,260/s]$ for $|z_i|$.

$e_S$ is the vertex-ray limit of the phase set $S$: the largest $\tau$ with $|w|\le k$ all along $t=\pm\tau'\mathbf 1_S$, $0\le\tau'\le\tau$. On a transposed line the three single phases have equal limits $e_{\rm one}$, the three pairs equal limits $e_{\rm two}$ ([BINDING_SETS](BINDING_SETS.md) Lemma 2), and the triple has $w\equiv0$ (cyclic relabeling fixes $\tau\mathbf 1$ and multiplies $w$ by $\omega^2$), so it never binds. Write
$$E(t)=|w_{\rm one}(t)|^2-|w_{\rm two}(t)|^2,\qquad w_{\rm one}(t)=w(t,0,0),\quad w_{\rm two}(t)=w(t,t,0).$$

## 2. Corner reduction (Theorem 1)

### 2.1 The one-phase limit in closed form

**Lemma 1.** On one active phase, $x=t/\overline{z_1}$ satisfies $x=t-\bar\mu|x|^2$, and $|w_{\rm one}|=|x|$. Hence
$$e_{\rm one}^{\rm exp}=\mathrm{Re}\,\mu\,k^2+k\sqrt{1-k^2(\mathrm{Im}\,\mu)^2}\le k+(1+g)k^2,\qquad e_{\rm one}^{\rm imp}=k\sqrt{1-k^2(\mathrm{Im}\,\mu)^2}-\mathrm{Re}\,\mu\,k^2\le k .$$

*Proof.* With $t=(t,0,0)$, $z_1=1+\mu x$ and $w=\zeta x$. Then $t=x\overline{z_1}=x+\bar\mu|x|^2$. Taking moduli with $\rho=|x|$: $\rho^2=(t-\mathrm{Re}\mu\,\rho^2)^2+(\mathrm{Im}\mu)^2\rho^4$, so $t=\mathrm{Re}\mu\,\rho^2\pm\rho\sqrt{1-(\mathrm{Im}\mu)^2\rho^2}$, with the plus sign for exports and the minus sign for imports on the branch through $0$. That branch is the physical one, since $|x|=|t|/|z_1|\le1.2|t|$ in the band, and on it $t$ is strictly monotone in $\rho$ for $\rho\le k$, so $\rho=k$ gives the limits. $|\mu|\le1+g$ gives the export bound. For imports $\mathrm{Re}\mu=\cos\theta+g\cos\varphi\ge0$, so $\tau=|t|\le\rho$, which gives the import bound and also $|w_{\rm one}(-\tau)|\ge\tau$. $\square$

The export formula in physical units is $L_+$ of the Claim. Since every vertex-ray limit is at most $e_{\rm one}$, the boxes
$$q_+=k+5.57k^2,\qquad q_-=k\qquad(k=3/s_1,\ \text{rounded up to }10^{-7})$$
contain every R16 box on an $s$-interval $[s_1,s_2]$, for every $g\le4.57$.

### 2.2 Theorem A′ with parameter-free bounds

Apply [RETURN_SPLIT](RETURN_SPLIT.md#2-theorem-a)'s Theorem A′ with $\beta=\gamma$, so $A=\zeta I$, $\alpha=I$. In its proof every constant enters only as an upper bound (and $\ell_j$, which is a lower bound, decreases when they grow), so the theorem stays true when $b$ is replaced by any upper bound on $|\beta|$ and every maximum by an upper bound. Take $b=4.57$ and use, on a box $B$ of one sign with $q_l=\max|t_l|$ and $Q=\sum q_l$:

* $\lambda_B(A_{i\cdot}\circ u)=q_i$, $\lambda_B(\hat Z_{i\cdot}\circ u)\le q_i+b\lambda_B(u)$, $\kappa_B=d^2\sum_lq_l^2$, $\eta_i\le dq_i$;
* $u_l^2=\overline{u_l}$, so $\lambda_B(u^2)=\lambda_B(u)$ and $\lambda_B(c)=\lambda_B(\zeta u^2)=\lambda_B(u)$; $|v_j|=1$; $v\circ u^2=\zeta\mathbf 1$, so $\lambda_B(v\circ u^2)=Q$;
* $\Lambda^i_B\le|1+\zeta t_i|+b\lambda_B(u)$, with $|1+\zeta t_i|\le1+q_i$ for exports and $\le\sqrt{1+q_i^2}\le1+q_i^2/2$ for imports (because $\mathrm{Re}\,\zeta\ge0$);
* $M\le1+3b$, and in (L) $\lambda_T(u),\lambda_T(u^2)\le q$ ([HEAVY_RETURN](HEAVY_RETURN.md) Lemma 2).

$\lambda_B(u)$ is computed exactly as the square root (rounded up) of the vertex maximum of $|\sum_lu_lt_l|^2=\sum t_l^2-\sum_{i<l}t_it_l$. None of these bounds depends on $\theta$, $\varphi$ or $g$.

**Lemma 2 (lower voltage bound).** In Theorem A′'s refinement step, on a box $B$ where the root has $\|z-u\|_\infty\le\rho_B$,
$$|z_i|\ \ge\ \mathrm{low}_i:=\begin{cases}1\\1-q_i\end{cases}-\,b\lambda_B(u)-d\rho_Bq_i-b\Gamma_B\qquad(\text{exports / imports}),$$
so condition (P)'s $\rho_B\le1-200/s$ may be replaced by $\mathrm{low}_i\ge200/s$.

*Proof.* $z_i=u_i+\zeta t_ip_i+\beta S_h=u_i(1+\zeta t_i)+\zeta t_i(p_i-u_i)+\beta\sum_lt_lu_l+\beta(S_h-\sum_lt_lu_l)$, and the last three terms are at most $q_id\rho_B$, $b\lambda_B(u)$ and $b\Gamma_B$ in modulus (Theorem A′'s proof). $|1+\zeta t_i|\ge1$ for $t_i\ge0$ because $\mathrm{Re}\,\zeta\ge0$, and $\ge1-|t_i|$ always. The band was the only use of $\rho_B\le1-200/s$ in Theorem A′'s proof. $\square$

**Theorem 1.** Let $|b|\le4.57|a|$, $\theta,\varphi\in[0,\pi/2]$, $220\le s\le240$ V and $0<B\le1$ V. On the export box $[0,q_+]^3$ and the import box $[-q_-,0]^3$, Theorem A′'s conclusions hold: exactly one operating point in $[200,260]$ V, the band never binds, and $|w|^2$ is strictly convex along every axis-parallel segment. Hence every same-sign box of powers is feasible exactly when its vertices satisfy $N\le B$, and the common export (import) limit is $\min(e_{\rm one},e_{\rm two})$.

*Proof.* Split $[220,240]$ V into $[220,225]$, $[225,230]$, $[230,235]$ and the five 1 V intervals up to 240 V. On $[s_1,s_2]$ use $k=3/s_1$, the upper bound $260/s_2$ and the lower bound $200/s_1$. Conditions (L), (U) and (P) with the bounds of §2.2 and Lemma 2 are checked in exact rational arithmetic, every quotient and square root rounded outward to $10^{-15}$ and $10^{-12}$, on partitions into $n^3$ equal boxes: $n=8,4,2,2,2,2,2,4$ for exports and $n\le2$ for imports (check A1). The location radius is $r=0.0937$ for exports and $0.0861$ for imports at 220 V. The corollary of [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) needs the smallest vertex-ray limit to be at most $q_\pm$, which Lemma 1 gives. $\square$

Exports need the 1 V intervals above 235 V because the proved upper voltage bound comes close to $260/s$ there.

## 3. Which phases bind (Theorems 2 and 3)

### 3.1 The third-order coefficient

**Lemma 3.** $E(t)=2\,\mathrm{Re}\,\gamma\;t^3+O(t^4)$, i.e. $E_0=E_1=E_2=0$ and $E_3=2g\cos\varphi\ge0$.

*Proof.* By Lemma 1, $\rho^2=t^2-2\mathrm{Re}\mu\,t\rho^2+|\mu|^2\rho^4$, so $|w_{\rm one}|^2=t^2-2\mathrm{Re}(\zeta+\gamma)t^3+O(t^4)$. For the pair, $p_l=1/\overline{z_l}$ gives $u_lp_l=u_l^2/(1+u_l\overline{e_l})=u_l^2-\overline{e_l}+O(t^2)$ with $e=z-u$, and $e_l=t(\zeta p_l+\gamma(p_1+p_2))$ with $p_l=u_l+O(t)$, so $e_1+e_2=t(\zeta+2\gamma)(u_1+u_2)+O(t^2)=-t(\zeta+2\gamma)\omega+O(t^2)$. The $O(t^2)$ terms change $|w_{\rm two}|^2$ only from $t^4$ on. Since $u_1^2+u_2^2=1+\omega=-\omega^2$,
$$u_1p_1+u_2p_2=-\omega^2+t(\bar\zeta+2\bar\gamma)\omega^2+O(t^2)=-\omega^2\bigl(1-t(\bar\zeta+2\bar\gamma)\bigr)+O(t^2),$$
and $w_{\rm two}=\zeta t(u_1p_1+u_2p_2)$, so $|w_{\rm two}|^2=t^2-2\mathrm{Re}(\zeta+2\gamma)t^3+O(t^4)$. Subtracting gives $E_3=2\mathrm{Re}\,\gamma$. $\square$

So for $\varphi<\pi/2$ one phase binds first for small exports and two phases for small imports, and the question is whether the higher-order terms reverse this before the limit. Floating point gives $E_4=3g^2-4g\cos(\theta+\varphi)$ (check D2); at $\varphi=\pi/2$, $E_3=0$ and $E_4>0$, which is why imports flip at a large return X/R.

### 3.2 Holomorphic extension and Cauchy bounds

**Lemma 4.** Let $R=21/50$ and, for $g\le g_1$,
$$T=\min\Bigl(\frac{R(1-R)}{1+g_1(1+R)},\ 0.999\,\frac{(1-R)^2}{1+2g_1}\Bigr),\qquad M=\frac{T^2\bigl(1+(1+R)^2\bigr)}{(1-R)^2}.$$
For complex $|t|\le T$ and one or two active phases, the system $e_i=t(\zeta\tilde p_i+\gamma\sum_l\tilde p_l)$, $\tilde e_i=t(\bar\zeta p_i+\bar\gamma\sum_lp_l)$ (sums over the active phases) with $\tilde p_l=1/(\overline{u_l}+\tilde e_l)$, $p_l=1/(u_l+e_l)$ has exactly one solution with $|e_i|,|\tilde e_i|\le R$; it is holomorphic in $t$, and $F(t)=w\tilde w$ (with $\tilde w$ built from the second family) satisfies $|F_{\rm one}-F_{\rm two}|\le M$. For real $t$ in the export or import box, $\tilde e=\bar e$ and $e$ is the physical operating point, so $F=|w|^2$ and the Taylor coefficients of $E$ satisfy $|E_n|\le M/T^n$.

*Proof.* $|\tilde p_l|\le1/(1-R)$, and $\tilde p_l=u_l-u_l x_l/(1+x_l)$ with $|x_l|\le R$, so $|\tilde p_1+\tilde p_2|\le|u_1+u_2|+2R/(1-R)=(1+R)/(1-R)$. Hence $|e_i|\le T(1+g(1+R))/(1-R)\le R$ (self-map). The derivative of $\tilde p_l$ in $\tilde e_l$ is at most $1/(1-R)^2$, so the map has Lipschitz constant at most $T(1+2g)/(1-R)^2<1$ (contraction); the fixed point is the uniform limit of holomorphic iterates. The same estimate on $|u_1^2+u_2^2|=1$ bounds $|w|\le T(1+R)/(1-R)$ for the pair and $T/(1-R)$ for one phase. For real $t$ the conjugate of a solution is a solution, so uniqueness gives $\tilde e=\bar e$. Theorem 1's location step puts the physical operating point within $r\le0.0937<R$ of $u$, so it is this fixed point. Cauchy's estimate on $|t|\le T$ gives the coefficient bound. $\square$

At $g_1=4.57$: $T=0.03253$, $M=0.00949$, $M/T^4=8476$, and the largest $|t|$ used, $3/220+5.57(3/220)^2=0.01467$, is $0.451T$ (check B1). Beyond order 20, $|\sum_{n>20}E_nt^{n-4}|\le(M/T^4)\,x^{17}/(1-x)$ with $x=|t|/T$, which is $0.0205$ at the largest $|t|$ (check B2).

### 3.3 The certificate

Write $E(t)=t^3\bigl(E_3+t\,H(t)\bigr)$ with $H(t)=\sum_{n\ge4}E_nt^{n-4}$. Parametrise $\zeta=\frac{(1-\sigma^2)+2i\sigma}{1+\sigma^2}$, $\sigma=\tan(\theta/2)\in[0,1]$, and $e^{i\varphi}$ likewise with $r=\tan(\varphi/2)$, so that boxes in $(\sigma,r,g)$ map to rational functions. On each box:

1. **Coefficients.** $E_4,\dots,E_{20}$ come from the exact recursion $p_{l,0}=u_l$, $p_{l,n}=-u_l\sum_{m=1}^n\overline{z_{l,m}}\,p_{l,n-m}$, $z_{i,n}=\sum_l\hat Z_{il}p_{l,n-1}$, $w_n=\zeta\sum_lu_lp_{l,n-1}$ over the active phases, evaluated in midpoint-radius complex disc arithmetic with outward rounding ($2^{-50}$ relative per operation). Each coefficient is enclosed by a centered form: its value at the box centre plus $\sum_k\sup|\partial_kE_n|\cdot(\text{half-width})_k$, where the derivatives in $(\sigma,r,g)$ are enclosed over the whole box by forward-mode differentiation in the same arithmetic ($\partial_\sigma\zeta=2i\zeta/(1+\sigma^2)$, $\partial_r\gamma=2i\gamma/(1+r^2)$, $\partial_g\gamma=e^{i\varphi}$), and $|\zeta(\sigma)-\zeta(\sigma_c)|\le2|\sigma-\sigma_c|$.
2. **Third order.** $E_3\ge2g_{\rm lo}\cos\varphi_{\rm hi}$ exactly (Lemma 3), never from the series.
3. **Range in $t$.** The $t$-range is cut into 8 pieces; on each, interval Horner encloses $\sum_{n=4}^{20}E_nt^{n-4}$, and the tail bound of Lemma 4 (with $g_1$ the box's upper $g$) is added.
4. **Exports** need $E_3+tH(t)>0$ on $(0,\,3/220+(1+g_1)(3/220)^2]$; **imports** need $E_3-\tau H(-\tau)>0$ on $(0,3/220]$.

A box that fails is bisected in the coordinate with the largest derivative contribution; a width below $10^{-4}$ is a failure. Exports start from $4\times8$ boxes over $\sigma,r\in[0,1]$ in each of eleven $g$-slabs of width $0.25$ from 2 to 4.57; imports do the same with $r\le\tan(\varphi_{\max}/2)$ for the slab's X/R bound.

**Theorem 2 (exports).** For $2\le g\le4.57$ and all $\theta,\varphi\in[0,\pi/2]$, $E(t)>0$ on $(0,k+(1+g)k^2]$ for every $k\le3/220$, so $e_{\rm two}>e_{\rm one}$ and one phase sets the export limit, which is $L_+$.

*Proof.* The certificate passes on 1,541 boxes (2,730 box checks, smallest margin $9.6\cdot10^{-4}$; check C1). If $|w_{\rm two}|<|w_{\rm one}|\le k$ on $(0,e_{\rm one}]$, with $e_{\rm one}\le k+(1+g)k^2$ by Lemma 1, then $|w_{\rm two}(e_{\rm one})|<k$ and $e_{\rm two}>e_{\rm one}$. Theorem 1 then makes $e_{\rm one}$ the export limit. $\square$

**Theorem 3 (imports).** For $g$ in each slab of the Claim's table, every $\theta\in[0,\pi/2]$ and return X/R up to the slab's bound, $E(-\tau)<0$ on $(0,3/220]$, so $e_{\rm two}<e_{\rm one}$ and two phases set the import limit.

*Proof.* The certificate passes on 12,025 boxes (check C2). At $\tau=e_{\rm one}\le k$ (Lemma 1), $|w_{\rm two}(-e_{\rm one})|>|w_{\rm one}(-e_{\rm one})|=k$, and $|w_{\rm two}(0)|=0$, so $e_{\rm two}<e_{\rm one}$. Theorem 1 then makes $e_{\rm two}$ the import limit. $\square$

The certificate is a sufficient condition (it asks for the sign on the whole of $(0,k]$, not only at $e_{\rm one}$), and with the X/R bound raised slightly past the true critical value it fails: with $g\in[4.5,4.57]$ and the X/R bound raised to 8.3 it gets stuck on a box with return X/R between 8.296 and 8.3, and with $g\in[2,2.25]$ at 15 it gets stuck at 14.945 (check C3).

## 4. Where the import ordering actually changes (floating point)

The critical return X/R, below which two phases bind for imports, found by bisection on $E(-e_{\rm one})$ and minimised over phase angles (the minimum is at purely reactive phases, $\theta=90°$):

| $g$ | 2 | 2.5 | 3 | 3.5 | 4 | 4.57 |
|---|---|---|---|---|---|---|
| 220 V | 14.60 | 12.68 | 11.21 | 10.04 | 9.09 | 8.20 |
| 230 V | 15.27 | 13.27 | 11.72 | 10.50 | 9.51 | 8.58 |

At $g=4.57$ and 220 V it is 10.56 for resistive phases ($\theta=0$) and 10.02 at $\theta=10°$, which is the range of real low-voltage cables. The value at $g=2$, 230 V (15.27) matches REDUCED_NEUTRAL's full-model flip of about 15.3. The certified bounds of the Claim lie below these values (check D5).

## 5. What changes in R16's conclusions

* R16's corner reduction holds on every transposed line with return coupling up to $4.57|a|$ for same-sign boxes, without HEAVY_RETURN's hypothesis that the vertices pass the neutral test, and $|w|^2$ is proved convex on the whole export and import boxes there.
* One export sets the export limit for every return angle up to $4.57|a|$, with the closed form $L_+$.
* Two imports set the import limit while the return X/R is below 8.0 to 13.3, depending on $g$; the true change in floating point is between 8.2 and 15.3.
* So every one of RETURN_XR's 319 standard configurations with $2<g\le4.57$ (return X/R at most 5.04) binds one export and two imports in the transposed model, by proof rather than floating point. BINDING_SETS certified the same pattern on the grid's transposed equivalents at 230 V; Theorems 1–3 give it for every transposed line in this range below the table's X/R bounds, at every $s$ from 220 to 240 V.

## 6. How this was checked

`python3 heavy_phase_order.py` (13/13, about 170 s on 4 cores):

* **Part A, exact (3 checks):** A1 Theorem 1's conditions for exports and imports on all eight $s$-intervals; A2 the same bounds fail at $g=5$ for exports between 235 and 240 V (the upper voltage bound).
* **Part B, exact (2 checks):** B1 Lemma 4's self-map, contraction, domain ($0.451T$) and the physical root inside the polydisc (location radius $0.0937<0.42$); B2 the Cauchy tail beyond order 20 is below 0.05 at the largest $|t|$ (it is 0.0205).
* **Part C, interval certificate (3 checks):** C1 exports and C2 imports as in §3.3, on all cores; C3 the certificate fails just past the critical value. Three roundings in Part C (a sum of radii, two products in the margin and a complex modulus in the centered form) were made directed later on 16 December 2026; the output did not change.
* **Part D, floating point (5 checks):** D1 the order-30 series against direct solves (relative error $2.7\cdot10^{-10}$); D2 $E_0=E_1=E_2=0$, $E_3=2\mathrm{Re}\gamma$ and the $E_4$ formula at 40 random lines; D3 Lemma 1's closed forms against bisection (0 mismatches); D4 the centered enclosures contain floating-point coefficients at random points (at most 0.298 of the allowed width used); D5 the critical X/R of §4 above the certified bounds.

## 7. Limitations

* Same model limits as R16: a fully transposed symmetric line, one segment, no shunt elements, no reactive power, no other loads, one customer per phase. No cable or field data were used here; the real-line statement relies on RETURN_XR's Carson model.
* Only same-sign boxes (the common export box and the common import box) are covered. HEAVY_RETURN's vertex test also covers mixed-sign boxes up to $4|a|$, under its vertex hypothesis; the signed pattern ([SIGNED_NEUTRAL](SIGNED_NEUTRAL.md)) is redone for $g>2$ in [SIGNED_HEAVY](SIGNED_HEAVY.md).
* Theorems 2 and 3 are computer-assisted: their correctness rests on the disc arithmetic, the centered forms and the bisection driver in the checker. The arithmetic rounds every operation outward, and check D4 tests the enclosures, but the code has not been independently reviewed.
* The certified import bounds are piecewise constant in $g$ and up to about 9% below the floating-point critical values at the low end of each slab. They do not prove that the ordering changes only once.
* Between $4.57|a|$ and $5|a|$ nothing is proved here. [BAND_THRESHOLD](BAND_THRESHOLD.md) has since shown that on the export and import boxes the voltage band never binds up to $5.294|a|$ and binds at $5.295|a|$; [CORNER_THRESHOLD](CORNER_THRESHOLD.md) then certified convexity on those boxes up to $5.294|a|$, so Theorem 1's corner reduction holds on R16's boxes up to $5.294|a|$ and fails at $5.295|a|$ (16 December 2026).

## Handoff

* **What changed:** new files HEAVY_PHASE_ORDER.md (this note) and heavy_phase_order.py in projects/grid-envelopes/; R16's row and the Grid envelopes row in GLOBAL.md, the R16 paragraph of README.md, NEXT.md and the next-question lists of RETURN_XR and HEAVY_RETURN point here (16 December 2026).
* **How it was checked:** §6. Theorem 1 uses exact rational arithmetic only; Theorems 2 and 3 use outward-rounded floating-point interval arithmetic.
* **What remains uncertain:** an independent review of the certificate code (§3.3) and of Lemma 2's use inside Theorem A′.
* **Next questions:** (1) the signed pattern for $2<g\le4.57$ (done for return X/R up to 1000 in [SIGNED_HEAVY](SIGNED_HEAVY.md), 16 December 2026); (2) the voltage threshold between $4.57|a|$ and $5|a|$ (answered on the export and import boxes by [BAND_THRESHOLD](BAND_THRESHOLD.md): between $5.294|a|$ and $5.295|a|$); (3) a proof that the import ordering changes only once in the return angle.
