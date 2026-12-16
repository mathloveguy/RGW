# UNTRANSPOSED_CORNERS: corner reduction and two-sided limits on untransposed lines

[Untransposed lines](UNTRANSPOSED.md) · [Reduced neutrals](REDUCED_NEUTRAL.md) · [Heavy return couplings](HEAVY_RETURN.md) · [Checker](untransposed_corners.py)

16 December 2026 · AI-authored proofs and model evaluation (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used.

Status: Theorem A and Proposition B are proved in §2 and §3 for any complex 3 × 3 phase-to-neutral matrix, with no symmetry assumed. The six lines in §4 are **certified** in rational interval arithmetic: hypotheses, two-sided limits for the line and for its transposed equivalent, and which phases bind. The grid survey in §5 evaluates the proved criteria in floating point and is labelled as such. Checker: [untransposed_corners.py](untransposed_corners.py) (standard library only, about 45 s, 37/37 checks).

This is a model result about one line segment with one single-phase prosumer per phase, as in R16 and [UNTRANSPOSED](UNTRANSPOSED.md). It says nothing about deployed feeders, adoption or emissions.

**Update, 16 December 2026:** [RETURN_SPLIT](RETURN_SPLIT.md) splits the return coupling off $\hat Z$ and proves the corner reduction under conditions that also hold on the 264 heavy-return cables excluded below. It certifies Theorem A′ and two-sided limits exactly at 230 V on all 28,320 lines and their transposed equivalents, so the grid figures of §5 now have certificates at 230 V: the untransposed limit is below the transposed one on every line-direction (ratio 0.6217–0.9895). [BINDING_SETS](BINDING_SETS.md) certifies which phases bind on every line-direction at 230 V: exports and imports bind different sets on 1,263 lines, not only on the three near-ties of §5, because the others were among §5's undecided line-directions.

## Claim

[UNTRANSPOSED](UNTRANSPOSED.md) showed that real four-wire lines are not transposed, that the transposed equivalent (what sequence line data describe) never understates the limit to first order, and that it overstated the limit on every sampled line. Its limits were one-sided: the corner reduction (the worst point of a box of powers is a vertex) was proved only for symmetric lines, so for untransposed lines only upper bounds were certified. This note closes that gap for every line whose return coupling is below about 3.4 times the phase impedance.

1. **Corner reduction for any phase impedance matrix (Theorem A, proved).** Four explicit inequalities in the entries of $\hat Z$ and the box size $q$ imply that every power vector in $[0,q]^3$ (or $[-q,0]^3$) has exactly one operating point with phase voltages in $[200,260]$ V, that this voltage band never binds, and that $N^2$ is strictly convex in each power separately. So on any box inside $[0,q]^3$ the largest $N$ is at a vertex, and the export limit is the smallest of the seven vertex-ray limits.
2. **Two-sided vertex-ray limits (Proposition B, proved).** Along each vertex ray, $w$ has first derivative $c_S$ and an exact second derivative $w_2$ at the origin, and an explicit bound $D_3$ on its third derivative. These give a lower and an upper bound for each ray's limit. Where one ray's upper bound is below every other ray's lower bound, that phase set alone binds.
3. **Six lines, certified both ways.** On the six lines of §4 (four four-core cables, one of them at 60 Hz, a four-core aerial bundle and an open-wire rack), the untransposed export and import limits are certified in brackets of width at most $7\cdot10^{-7}$ in hat units, as are their transposed equivalents'. The transposed model overstates the limit on every one, by between 9.7% (bundle, imports) and 59.8% (Cu 4 × 300 mm² cable at 60 Hz, exports). The binding phase set is certified on all 24 line-direction-voltage cases, and it is the same for exports and imports on each line.
4. **On the grid of 28,320 real geometries (floating point evaluation of 1–2).** Theorem A's hypotheses hold on 28,056 lines; the other 264 are source-earthed cables with quarter-section neutrals and return coupling between 3.45 and 4.57 times the phase impedance. Proposition B decides the binding phases on 51,054 of 56,112 line-directions, and the decided set is always the one with the largest first-order sensitivity $|c_S|$, apart from 3 first-order near-ties. Where both limits are bracketed, the untransposed limit is below the transposed one on 55,938 of 56,232 line-directions, at most 0.628 times it (an overstatement of at least 59%), and it is never shown to be above it.

So UNTRANSPOSED's upper bounds become two-sided limits. Its first-order rule "the phase set with the largest $|c_S|$ binds, for exports and imports alike" is confirmed wherever Proposition B decides, which is on 91% of the grid's line-directions and on every one whose two largest $|c_S|$ differ by more than 5.3%, with three exceptions (floating point): at first-order near-ties the second-order term can reverse the rule, as it does on three imports.

For a 300 m segment of the Cu 4 × 300 mm² cable with the neutral earthed at the source (50 Hz, 230 V, $B=1$ V), the export limit per phase is 16.19 kW, against 24.87 kW for the transposed model; for the Al 4 × 120 mm² cable the import limit is 7.53 kW against 8.40 kW.

## 1. Model

As in [UNTRANSPOSED §1](UNTRANSPOSED.md#1-model): $V_i=su_i+\sum_jZ'_{ij}I_j$ with export current positive, hat units $\hat Z=Z'/|a_{eq}|$ and $t_i=|a_{eq}|P_i/s^2$, and
$$z=u+\hat Z\hat h,\qquad \hat h_i=t_i/\overline{z_i},\qquad w=u^Tz=v^T\hat h,\qquad v=\hat Z^Tu,\qquad N=s|w|/3\le B,\qquad k=3B/s ,$$
where $w=v^T\hat h$ uses $u^Tu=0$. The export limit $E^*$ is the largest $E$ such that every $t\in[0,E]^3$ has an operating point with phase voltages in $[200,260]$ V and $N\le B$; the import limit uses $[-E,0]^3$. Here $s\in[220,240]$ V. Write $T_+=[0,q]^3$, $T_-=[-q,0]^3$, $\|x\|=\max_i|x_i|$ and

* $M=\max_i\sum_j|\hat Z_{ij}|$, $\kappa_j=\max_i|\hat Z_{ij}|$;
* $A=\max_i\max_{\sigma\in\{0,1\}^3}\bigl|\sum_j\hat Z_{ij}u_j\sigma_j\bigr|$;
* $c_j=u_jv_j$, $c_S=\sum_{j\in S}c_j$ and $W_0=\max_S|c_S|$ over the seven nonempty $S\subseteq\{1,2,3\}$.

No symmetry of $\hat Z$ is used anywhere below.

## 2. Corner reduction

**Theorem A.** Let $q>0$ and $0<r\le1/12$ satisfy
$$\text{(i)}\quad qA+\frac{Mqr}{1-r}\le r,\qquad\text{(ii)}\quad \frac{Mq}{(1-\rho)^2}<1\ \text{ with }\rho=\max(r,1.2Mq)<1,\qquad\text{(iii)}\quad \Delta=1-Mqd^2>0\ \text{ with }d=\frac1{1-r}.$$
For $j=1,2,3$ let
$$\bar\mu_j=\frac{\kappa_jd}{\Delta},\quad \hat m_i=|\hat Z_{ij}|d+qd^2M\bar\mu_j,\quad \ell_j=\frac{|v_j|}{1+r}-qd^2\sum_i|v_i|\hat m_i,$$
$$\beta_i=2\delta_{ij}d^2\hat m_j+2qd^3\hat m_i^2,\quad \eta=\frac{\max_i\beta_i}{\Delta},\quad U_j=\sum_i|v_i|\bigl(\beta_i+qd^2M\eta\bigr),\quad W_b=qW_0+qrd\sum_i|v_i| ,$$
and suppose (iv) $\ell_j>0$ and $\ell_j^2>W_bU_j$ for $j=1,2,3$. Then for every $t\in T_+\cup T_-$:

* (a) there is exactly one operating point with phase voltages in $[200,260]$ V; it satisfies $|z_i-u_i|\le r$, so its phase voltages lie in $[s(1-r),s(1+r)]\subseteq[201.6,260]$ V and the voltage band never binds;
* (b) it depends smoothly on $t$, and on every segment in $T_+$ or $T_-$ parallel to a coordinate axis, $|w|^2$ is strictly convex: $\partial^2|w|^2/\partial t_j^2\ge2(\ell_j^2-W_bU_j)>0$.

**Corollary.** On every box $\prod_j[\alpha_j,\beta_j]\subseteq T_\pm$ the maximum of $N$ is attained at a vertex. Hence, for $E\le q$, $[0,E]^3$ is feasible exactly when its seven nonzero vertices are, and $E^*=\min_Se_S$ whenever that minimum is at most $q$, where $e_S$ is the limit along the ray $\lambda\mathbf 1_S$ (the largest $\lambda$ with $N\le B$ on the whole segment $[0,\lambda]\mathbf 1_S$). The same holds for imports with $-\lambda\mathbf 1_S$. In particular, if all seven vertices of $[0,e]^3$ have $|w|\le k$, then $E^*\ge e$.

*Proof.* Write $z=u+e$ and $p_i=1/\overline{z_i}$. Since $|u_i|=1$,
$$\frac1{\overline{z_i}}=u_i-\frac{u_i^2\,\overline{e_i}}{1+u_i\overline{e_i}} ,$$
so a root is a fixed point of $\Phi(e)=\hat Z(t\circ u)-\hat Z\bigl(t\circ u^2\circ\bar e/(1+u\circ\bar e)\bigr)$.

*Location.* The $i$-th entry of $\hat Z(t\circ u)$ is linear in $t$, so its modulus is convex and on $T_\pm$ is largest at a vertex $\pm q\sigma$, where it is at most $qA$. If $\|e\|\le r$ the second term is at most $Mqr/(1-r)$ in each entry. By (i), $\Phi$ maps the closed ball $\|e\|\le r$ into itself, and it is continuous there, so by Brouwer it has a fixed point with $\|e\|\le r$.

*Uniqueness.* A root with phase voltages at least 200 V and $s\le240$ V has $|z_i|\ge5/6$, so $|\hat h_i|\le1.2q$ and $\|e\|=\|\hat Z\hat h\|\le1.2Mq$. Both that root and the one just found lie in the ball $\|e\|\le\rho$. There $|t_i/\overline{z_i}-t_i/\overline{z_i'}|\le q|e_i-e_i'|/(1-\rho)^2$, so $\Phi$ is a contraction with constant $Mq/(1-\rho)^2<1$ by (ii) and has at most one fixed point. Hence the two coincide. With $r\le1/12$ and $s\in[220,240]$ V the voltages $s|z_i|$ lie in $[220\cdot\tfrac{11}{12},\,240\cdot\tfrac{13}{12}]$, which proves (a). The contraction bound makes $I-D_e\Phi$ invertible, so the root is smooth in $t$ (implicit function theorem).

*First derivative.* Fix $j$ and write $'=\partial/\partial t_j$, $\mu=z'$, $\nu=z''$. Then $p_i'=-p_i^2\overline{\mu_i}$, $\hat h_i'=\delta_{ij}p_i-t_ip_i^2\overline{\mu_i}$ and $\mu=\hat Z\hat h'$, with $|p_i|\le d$ and $|t_i|\le q$. So $\|\mu\|\le\kappa_jd+Mqd^2\|\mu\|$, giving $\|\mu\|\le\bar\mu_j$ by (iii), and then $|\mu_i|\le|\hat Z_{ij}|d+qd^2M\bar\mu_j=\hat m_i$. Since $w=v^T\hat h$ and $|p_j|\ge1/(1+r)$,
$$|w'|\ge|v_j||p_j|-\sum_i|v_i||t_i||p_i|^2|\mu_i|\ge\ell_j .$$

*Second derivative.* $\hat h_i''=-2\delta_{ij}p_i^2\overline{\mu_i}+2t_ip_i^3\overline{\mu_i}^2-t_ip_i^2\overline{\nu_i}$, so $|\hat h_i''|\le\beta_i+qd^2|\nu_i|$. With $\nu=\hat Z\hat h''$ this gives $\|\nu\|\le M\max_i\beta_i+Mqd^2\|\nu\|$, so $\|\nu\|\le M\eta$, and $|w''|\le\sum_i|v_i||\hat h_i''|\le U_j$.

*Size of $w$.* $w=v^T(t\circ p)=\sum_ic_it_i-\sum_iv_it_iu_i^2\overline{e_i}/(1+u_i\overline{e_i})$. The first sum is linear in $t$, so its modulus is at most $qW_0$ on $T_\pm$ (vertex values are $\pm q\,c_S$), and the second is at most $qrd\sum_i|v_i|$. So $|w|\le W_b$.

*Convexity.* $(|w|^2)''=2|w'|^2+2\operatorname{Re}(\bar w\,w'')\ge2\ell_j^2-2W_bU_j>0$ by (iv), which proves (b).

*Corollary.* A function that is convex in each coordinate separately attains its maximum over a box at a vertex (fix all coordinates but one and move it to an end, one coordinate at a time). By (a) the only constraint that can bind in $T_\pm$ is $N\le B$, that is $|w|\le k$. The segments $[0,E]\mathbf 1_S$ lie in the box $[0,E]^3$, whose nonzero vertices are their end points, which gives $E^*=\min_Se_S$ when that minimum is at most $q$. $\square$

The theorem is the convexity chain of [REDUCED_NEUTRAL](REDUCED_NEUTRAL.md) Propositions 1–2 rewritten with entrywise norms, so that it needs no symmetry. Its constants are crude, and that is where it fails: $M$ grows with the return coupling, and on the grid the hypotheses fail only once the return coupling exceeds 3.45 times the phase impedance.

## 3. Two-sided vertex-ray limits

Fix a nonempty $S$, a direction $\sigma=+1$ (exports) or $-1$ (imports), and the ray $t(\lambda)=\sigma\lambda\mathbf 1_S$, $0\le\lambda\le q$, with $q,r,d$ as in Theorem A (only (i)–(ii) are used here). Write $w(\lambda)=w(t(\lambda))$ and $a_{il}=|\hat Z_{il}|$.

**Proposition B.** (a) $w(0)=0$, $w'(0)=\sigma c_S$ and
$$w''(0)=w_2:=-2\sum_{l\in S}v_l\,u_l^2\,\overline{\bigl(\hat Z(\mathbf 1_S\circ u)\bigr)_l},$$
the same for exports and imports.

(b) Let nonnegative vectors $X$, $H_2$, $H_3$ satisfy, for $i=1,2,3$ (and for $H_2,H_3$ only $i\in S$; set their other entries to 0),
$$X_i\ge d\sum_{l\in S}a_{il}+qd^2\sum_{l\in S}a_{il}X_l,\qquad H_{2,i}\ge2d^2X_i+2qd^3X_i^2+qd^2\sum_{l\in S}a_{il}H_{2,l},$$
$$H_{3,i}\ge3\bigl(2d^3X_i^2+d^2Y_i\bigr)+q\bigl(6d^4X_i^3+6d^3X_iY_i\bigr)+qd^2\sum_{l\in S}a_{il}H_{3,l},\qquad Y_i=\sum_{l\in S}a_{il}H_{2,l} .$$
Then $|w'''(\lambda)|\le D_3:=\sum_{l\in S}|v_l|H_{3,l}$ on $[0,q]$.

(c) If $\lambda_{lo}\le q$, $\lambda_{lo}|w_2|\le|c_S|$ and $\lambda_{lo}|\sigma c_S+\lambda_{lo}w_2/2|+\lambda_{lo}^3D_3/6<k$, then $|w|<k$ on all of $[0,\lambda_{lo}]$, so $e_S\ge\lambda_{lo}$. If $\lambda_{up}\le q$ and $\lambda_{up}|\sigma c_S+\lambda_{up}w_2/2|-\lambda_{up}^3D_3/6>k$, then $e_S<\lambda_{up}$.

(d) If $\lambda_{up}(S^*)<\lambda_{lo}(S)$ for every $S\ne S^*$, then with Theorem A, $E^*=e_{S^*}$, and at $E^*$ the vertex $E^*\sigma\mathbf 1_{S^*}$ is the only vertex of the box with $N=B$.

*Proof.* Along the ray $\hat h_l=\sigma\lambda p_l$ for $l\in S$ and $\hat h_l=0$ otherwise. Write $m=z'$, $n=z''$, $o=z'''$ (derivatives in $\lambda$). Then $p'=-p^2\bar m$, $p''=2p^3\bar m^2-p^2\bar n$, $p'''=-6p^4\bar m^3+6p^3\bar m\bar n-p^2\bar o$, and $\hat h_l^{(n)}=\sigma(n\,p_l^{(n-1)}+\lambda p_l^{(n)})$ for $n=1,2,3$, with $m=\hat Z\hat h'$, $n=\hat Z\hat h''$, $o=\hat Z\hat h'''$ and $w=v^T\hat h$.

(a) At $\lambda=0$, $p_l=u_l$, so $w'(0)=\sigma\sum_{l\in S}v_lu_l=\sigma c_S$, $m(0)=\sigma\hat Z(\mathbf 1_S\circ u)$ and $w''(0)=\sum_{l\in S}v_l\cdot2\sigma p_l'(0)=-2\sigma^2\sum_{l\in S}v_lu_l^2\overline{(\hat Z(\mathbf 1_S\circ u))_l}$.

(b) Theorem A's location gives $|p_l|\le d$ on the whole ray. Then $|m_i|\le\sum_{l\in S}a_{il}(d+qd^2|m_l|)$, $|\hat h_i''|\le2d^2|m_i|+q(2d^3|m_i|^2+d^2|n_i|)$ with $|n_i|\le\sum_{l\in S}a_{il}|\hat h_l''|$, and similarly for $\hat h_i'''$. Each is a system $y\le b+Gy$ with $G\ge0$, and the stated vector is a supersolution $X\ge b+GX$ with $X>0$ wherever $b>0$ (where $b_i=0$ the row of $G$ is zero too, so $y_i=0$). The supersolution dominates: if $\lambda^*=\max_iy_i/X_i>1$, then $y\le b+\lambda^*GX\le\lambda^*X-(\lambda^*-1)b<\lambda^*X$ where $b_i>0$, a contradiction. Applying this in turn gives $|m|\le X$, $|\hat h''|\le H_2$, $|n|\le Y$, $|\hat h'''|\le H_3$, and $|w'''|\le\sum_{l\in S}|v_l||\hat h_l'''|\le D_3$.

(c) Taylor's formula with integral remainder gives $\bigl|w(\lambda)-\lambda\sigma c_S-\lambda^2w_2/2\bigr|\le\lambda^3D_3/6$. The function $f(\lambda)=\lambda|\sigma c_S+\lambda w_2/2|$ has $f'\ge|c_S|-\lambda|w_2|\ge0$ while $\lambda|w_2|\le|c_S|$, so $|w|\le f(\lambda)+\lambda^3D_3/6\le f(\lambda_{lo})+\lambda_{lo}^3D_3/6<k$ on $[0,\lambda_{lo}]$. The upper statement is the reverse triangle inequality at $\lambda_{up}$.

(d) $E^*\le e_{S^*}<\lambda_{up}(S^*)<\lambda_{lo}(S)\le e_S$ for all $S\ne S^*$, so $E^*=\min_Se_S=e_{S^*}$ by the corollary, and every other vertex ray has $|w|<k$ strictly at $E^*$. $\square$

## 4. Six lines, certified

$\hat Z$ is rounded to six decimals (kept exactly symmetric) and the transposed equivalent is formed exactly from the rounded matrix, as in [UNTRANSPOSED §4](UNTRANSPOSED.md#4-three-cables-certified). Cables and the bundle are four touching round cores at the corners of a square with phase 2 opposite the neutral; the rack has the neutral at one end. $B=1$ V.

| Line | $\lvert a_{eq}\rvert$ (Ω/km) | $\lvert b_{eq}/a_{eq}\rvert$ | Theorem A: $r$, smallest $\ell_j^2-W_bU_j$ (untransposed / transposed) |
|---|---|---|---|
| C1 Cu 4 × 300 cable, neutral earthed at the source, 50 Hz | 0.0940 | 1.000 | 0.0349 / 0.0308, 0.303 / 0.717 |
| C2 Al 4 × 120 cable, neutral earthed at the source, 50 Hz | 0.2640 | 1.000 | 0.0314 / 0.0308, 0.488 / 0.717 |
| C3 Cu 4 × 300 cable, neutral earthed along the line (100 Ωm), 50 Hz | 0.0939 | 0.896 | 0.0326 / 0.0291, 0.335 / 0.739 |
| C4 Cu 4 × 300 cable, neutral earthed at the source, 60 Hz | 0.1056 | 1.000 | 0.0355 / 0.0308, 0.321 / 0.717 |
| C5 Al 4 × 95 aerial bundle, neutral earthed along the line (100 Ωm), 50 Hz | 0.3297 | 0.811 | 0.0272 / 0.0272, 0.600 / 0.760 |
| C6 Cu 4 × 95 vertical rack, 0.2 m spacing, neutral at the end, earthed at the source, 50 Hz | 0.3180 | 1.118 | 0.0355 / 0.0328, 0.545 / 0.691 |

Theorem A's hypotheses hold exactly with $q=0.0145$ for all twelve matrices. Limits at $s=230$ V in hat units (the checker repeats every certificate at 220 V, where the ratios change by at most 0.0005):

| Line | Direction | Untransposed $E^*$ | Binding phases | Transposed $E^*$ | Ratio |
|---|---|---|---|---|---|
| C1 | export | [0.0086323, 0.0086327] | 1 and 3 | [0.0132580, 0.0132586] | 0.6510–0.6512 |
| | import | [0.0084551, 0.0084555] | 1 and 3 | [0.0127292, 0.0127298] | 0.6642–0.6643 |
| C2 | export | [0.0117868, 0.0117874] | 1 | [0.0133689, 0.0133695] | 0.8816–0.8817 |
| | import | [0.0112770, 0.0112776] | 1 | [0.0125773, 0.0125779] | 0.8965–0.8967 |
| C3 | export | [0.0087696, 0.0087701] | 1 and 3 | [0.0132380, 0.0132387] | 0.6624–0.6625 |
| | import | [0.0086021, 0.0086025] | 1 and 3 | [0.0127663, 0.0127669] | 0.6737–0.6739 |
| C4 | export | [0.0082861, 0.0082865] | 1 and 3 | [0.0132339, 0.0132345] | 0.6261–0.6262 |
| | import | [0.0081449, 0.0081453] | 1 and 3 | [0.0127630, 0.0127636] | 0.6381–0.6382 |
| C5 | export | [0.0119953, 0.0119959] | 1 | [0.0133201, 0.0133207] | 0.9005–0.9006 |
| | import | [0.0115400, 0.0115406] | 1 | [0.0126665, 0.0126671] | 0.9110–0.9112 |
| C6 | export | [0.0100286, 0.0100291] | 1 and 3 | [0.0132463, 0.0132470] | 0.7570–0.7572 |
| | import | [0.0097659, 0.0097664] | 1 and 3 | [0.0127454, 0.0127460] | 0.7661–0.7663 |

All endpoints are rounded outward. In watts, $P=ts^2/(|a_{eq}|\ell)$ for a segment of length $\ell$.

**How each entry is certified.**

* *Hypotheses.* Theorem A's constants are computed with outward-rounded rational intervals ($u$ enclosed, $|\hat Z_{ij}|$ and $|v_j|$ bounded above, $|v_j|$ below for $\ell_j$), and (i)–(iv) are checked exactly.
* *Upper end.* At the binding vertex at the upper end, a rational box inside the contraction ball of Theorem A with $\Phi(X)\subseteq X$ encloses the unique acceptable root (Brouwer), and its enclosure of $|w|^2$ exceeds $k^2$. So the box at that level contains an infeasible point.
* *Lower end.* At all seven vertices at the lower end the same enclosure gives $|w|^2\le k^2$. By Theorem A's corollary the whole box is feasible.
* *Binding phases.* For every other phase set, Proposition B (c) is checked in rational arithmetic at a $\lambda_{lo}$ above the upper end: $c_S$ and $w_2$ are enclosed, $X$, $H_2$, $H_3$ are floating-point solutions of the three linear systems, inflated and then verified exactly as supersolutions. So every other vertex ray stays strictly inside $N<B$ beyond the upper end, and by Proposition B (d) the listed set alone binds.

These replace UNTRANSPOSED §4's one-sided bounds, which used REDUCED_NEUTRAL's corner reduction for the transposed side only, and they agree with them (for example C1's export ratio is now 0.6510–0.6512, against UNTRANSPOSED's "at most 0.6514"). C2's import certificate confirms, now two-sided, that one import binds there, against R16's two imports. On every one of the six lines the same phases bind for exports and imports.

## 5. The grid of real geometries (floating point)

Part B of the checker evaluates Theorem A and Proposition B in floating point on UNTRANSPOSED's 28,320 lines (RETURN_XR's 360 line types in every phase placement, 50 and 60 Hz, both earthing cases and four earth resistivities), at $s=230$ V and $B=1$ V. Where Theorem A fails at $q=0.0145$, $q$ is lowered to just above the upper bracket found there, Theorem A is checked again, and the brackets are recomputed on the smaller box (the corollary needs only $E^*\le q$). These are evaluations of proved criteria, not certificates.

* **Theorem A** holds in both directions on 28,056 lines (27,582 at $q=0.0145$). The 264 others are four-core cables with a neutral of about a quarter of the phase section, earthed at the source only, with $|b_{eq}/a_{eq}|$ between 3.45 and 4.57.
* **Binding phases.** Proposition B decides the binding set on 25,536 export and 25,518 import line-directions out of 28,056 each (one phase on 11,970 and 10,740, two phases on 13,566 and 14,778, all three never). The decided set is the one with the largest $|c_S|$ on all but three imports: three phase placements of one vertical rack with the neutral earthed along the line ($|b_{eq}/a_{eq}|=0.59$), where the two largest $|c_S|$ differ by less than 0.02%. Every line-direction whose two largest $|c_S|$ differ by more than 5.3% is decided; 2,472 of the 5,058 undecided ones differ by less than 0.5%.
* **Exports and imports.** On the 24,252 lines decided in both directions, the same set binds for both on 24,249. R16's pattern (one export with two imports) appears only on the three near-ties.
* **Size.** On 56,232 line-directions both the untransposed and the transposed limit are bracketed. The ratio's upper bound is below 1 on 55,938 of them, its lower bound is never above 1 (largest 0.981), and the medians of the bounds are 0.884 and 0.901. The smallest upper bound is 0.628, a source-earthed Cu cable at 60 Hz (overstatement at least 59%).

| Line type | Earthing | Ratio lower bounds from | Ratio upper bounds up to | Upper bound below 1 |
|---|---|---|---|---|
| four-core cable | source only | 0.605 | 1.043 | 2,064 of 2,184 |
| four-core cable | along the line | 0.632 | 0.982 | 10,368 of 10,368 |
| aerial bundle | source only | 0.836 | 1.019 | 624 of 672 |
| aerial bundle | along the line | 0.837 | 0.986 | 2,688 of 2,688 |
| vertical rack | source only | 0.715 | 0.984 | 5,376 of 5,376 |
| vertical rack | along the line | 0.730 | 0.975 | 21,504 of 21,504 |
| square open wire | source only | 0.816 | 1.021 | 2,562 of 2,688 |
| square open wire | along the line | 0.836 | 0.986 | 10,752 of 10,752 |

The 294 line-directions whose upper bound reaches 1 are all source-earthed and have wide brackets that straddle 1 (median width 0.083, against 0.011 over all line-directions); none is shown to exceed the transposed limit.

## 6. How this was checked

* **Part A (floating point, against the solved model).** A1: on 600 random points of 60 lines inside $T_+$, the numerical second difference of $|w|^2$ along each power is at least 1.11 times Theorem A's lower bound. A2: $w''(0)$ against its closed form (relative error $5.6\cdot10^{-7}$ from finite differences), and $|w'''|\le D_3$ at 2,240 ray points (largest ratio 0.948, so the bound is nearly tight for single phases). A3: 840 bisected vertex-ray limits on 60 lines all lie inside Proposition B's brackets.
* **Part B (floating point evaluation).** B1–B4 give §5's counts.
* **Part C (exact).** Six Theorem A certificates (line and transposed equivalent together) and 24 limit certificates (six lines, exports and imports, 230 and 220 V), each with the upper-end violation and the seven lower-end vertices for both matrices, and Proposition B's lower bound for the untransposed line's six other phase sets.

## 7. Limitations

* A model evaluation, not measurements, with UNTRANSPOSED's model limitations: modified Carson equations with uniform earth, round touching cores for sector-shaped cores, no sheaths, armour or capacitance, DC resistances at 20 °C.
* Theorem A's hypotheses are sufficient conditions with crude entrywise norms. They fail on the grid's 264 source-earthed cables with return coupling 3.45–4.57 times the phase impedance, which are not covered here ([HEAVY_RETURN](HEAVY_RETURN.md) covers that range only for symmetric lines; [RETURN_SPLIT](RETURN_SPLIT.md) covers them).
* Only the six lines of §4 are certified here. The grid figures are floating-point evaluations of the proved criteria ([RETURN_SPLIT](RETURN_SPLIT.md) certifies the whole grid at 230 V).
* Proposition B leaves first-order near-ties undecided, where the second-order terms that R16 analyses for symmetric lines decide. The binding set is not determined on 5,058 of 56,112 line-directions here ([BINDING_SETS](BINDING_SETS.md) certifies it on all of them at 230 V).
* One segment, one customer per phase, unity power factor, $N\le B\le1$ V, $s\in[220,240]$ V, as in R16. Feeders whose sections place the phases differently would partly average the asymmetry; that is not modelled.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `untransposed_corners.py`).
* **GLOBAL.md:** the R16 evidence row and the Grid envelopes row updated in the same commit; UNTRANSPOSED's open item on corner reduction is closed for return couplings below 3.45 times the phase impedance.
* **Next:** (1) done in [RETURN_SPLIT](RETURN_SPLIT.md) (Theorem A′ separates the return term); (2) a closed-form gap condition on the two largest $|c_S|$ (relative gap of order $k$) under which the largest one provably binds, which would make UNTRANSPOSED's first-order rule a theorem without per-line brackets; (3) certify the whole grid exactly with a resumable run (done at 230 V in RETURN_SPLIT); (4) measured phase impedance matrices of low-voltage cables, especially sector-shaped four-core cables, and feeders with several sections.
