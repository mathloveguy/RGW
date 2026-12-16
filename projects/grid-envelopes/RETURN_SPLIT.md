# RETURN_SPLIT: corner reduction on heavy-return lines

[Corner reduction for untransposed lines](UNTRANSPOSED_CORNERS.md) · [Heavy return couplings](HEAVY_RETURN.md) · [Untransposed lines](UNTRANSPOSED.md) · [Checker](return_split.py)

16 December 2026 · AI-authored proofs and model evaluation (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used. Builds on [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) (Theorem A and its corollary) and [HEAVY_RETURN](HEAVY_RETURN.md) (Lemma 2).

Status: Theorem A′ is proved in §2 for any complex 3 × 3 phase-to-neutral matrix. Its hypotheses and two-sided limits are **certified** in rational interval arithmetic for five heavy-return lines at 220, 230 and 240 V with their binding phase sets (§3), and for every one of UNTRANSPOSED's 28,320 lines and its transposed equivalent, exports and imports, at 230 V (§4). Checker: [return_split.py](return_split.py) (standard library only, about 1 min for Parts A–C, 27/27 checks; `--grid` adds the whole grid in about 45 min and can resume from its checkpoint).

This is a model result about one line segment with one single-phase prosumer per phase, as in R16 and [UNTRANSPOSED](UNTRANSPOSED.md). It says nothing about deployed feeders, adoption or emissions.

## Claim

1. **Corner reduction with the return coupling split off (Theorem A′, proved).** Write $\hat Z=A+\beta\mathbf 1\mathbf 1^T$ for any $\beta\in\mathbb C$. The return term never reaches $w$, because $\mathbf 1^Tu=0$, and it reaches the voltages only through the return sum $S_h=\sum_l\hat h_l$, whose leading part $\sum_lt_lu_l$ is at most $q$ in modulus on the whole box. Bounds that keep this sum apart, evaluated on the boxes of a partition, give Theorem A's conclusions under hypotheses that hold for heavy return couplings: one operating point in the voltage band, the band never binds, $N^2$ is strictly convex in each power, and the limit is the smallest of the seven vertex-ray limits.
2. **The 264 lines that Theorem A missed are covered (certified).** With $\beta$ the mean mutual entry, Theorem A′ holds exactly at 230 V on every grid line with $|b_{eq}/a_{eq}|\ge3.4$ (288 lines, which contain the 264), for the line and its transposed equivalent, exports and imports, with partitions of at most $2^3$ boxes. Five of them are certified in full at 220, 230 and 240 V (§3).
3. **The whole grid is certified (exact).** Theorem A′ holds and $E^*$ is certified from both sides at 230 V on all 113,280 line-directions of UNTRANSPOSED's grid: each of the 28,320 lines and its transposed equivalent, exports and imports. One box suffices on 113,166 of them and eight on the other 114 (exports of heavy-return cables). The untransposed limit is certified below the transposed equivalent's on all 56,640 line-directions, with ratios between 0.6217 and 0.9895, so the transposed model overstates the limit of every real geometry in the grid, by at least 1.06% on every line-direction and by 60.8% on a source-earthed Cu 4 × 300/70 mm² cable at 60 Hz.
4. **The first-order rule can fail by more than a near-tie (certified).** UNTRANSPOSED's rule says the phase set with the largest first-order sensitivity $|c_S|$ binds. On two heavy-return cables a single phase binds although a pair has the larger $|c_S|$, by 0.27% (H4, where the pair's vertex-ray limit is 3.5% larger) and by 1.76% (H5). UNTRANSPOSED_CORNERS's floating-point survey had found reversals only at near-ties below 0.02%. [BINDING_SETS](BINDING_SETS.md) certifies the binding phases on the whole grid and finds the rule failing on 1,263 line-directions, at gaps up to 2.22%.

So UNTRANSPOSED_CORNERS's corner reduction now covers every real geometry of the grid, and its two-sided limits become certificates for all of them. This closes its handoff items (1) and, at 230 V, (3).

## 1. Why Theorem A fails on heavy-return lines

Theorem A bounds $\hat Z\hat h$ entrywise with $M=\max_i\sum_j|\hat Z_{ij}|$. On a line with return coupling $b$ every entry of $\hat Z$ carries $b$, so $M\approx1+3|b|$ in hat units: about 14.7 for $|b_{eq}/a_{eq}|=4.57$, and $Mq\approx0.2$ on $[0,0.0145]^3$. That inflates the location radius and the second-derivative bound $U_j$ through the terms $qd^2M$, and on the grid the hypotheses fail once $|b_{eq}/a_{eq}|$ exceeds 3.45.

The entrywise bound throws away a cancellation. The part $\beta\mathbf 1\mathbf 1^T$ acts on $\hat h$ only through the scalar $S_h=\sum_l\hat h_l$, and to first order $\hat h_l\approx t_lu_l$. At a vertex $q\mathbf 1_S$ of the box, $\sum_{l\in S}u_l$ is a single $u_l$, a pair sum $-u_m$, or zero, so $|\sum_lt_lu_l|\le q$ on the whole box, not $3q$, and the same holds for $\sum_lt_lu_l^2$, which governs how $S_h$ moves ([HEAVY_RETURN](HEAVY_RETURN.md) Lemma 2). Theorem A′ tracks $S_h$ as a separate unknown, so the return coupling costs $|\beta|$ times these small sums. It also evaluates every constant on small boxes, where the linear forms are smaller still.

## 2. Theorem A′

Model and notation are those of [UNTRANSPOSED_CORNERS §1](UNTRANSPOSED_CORNERS.md#1-model): $z=u+\hat Z\hat h$, $\hat h_i=t_i/\overline{z_i}$, $w=u^Tz=v^T\hat h$ with $v=\hat Z^Tu$, $c_j=u_jv_j$, $N=s|w|/3\le B$, $k=3B/s$, $s\in[220,240]$ V, $T_\pm$ the export and import boxes, $M$ the largest row sum of $|\hat Z|$.

Fix $\beta\in\mathbb C$ and put $A=\hat Z-\beta\mathbf 1\mathbf 1^T$, $\alpha_{il}=|A_{il}|$, $b=|\beta|$. Since $\mathbf 1^Tu=0$, $v=A^Tu$. For a box $B=\prod_l[\underline t_l,\overline t_l]\subseteq T_\sigma$ ($\sigma=\pm1$) write $q_l=\max_{t\in B}|t_l|$, $Q=\sum_lq_l$, and for $a\in\mathbb C^3$
$$\lambda_B(a)=\max_{t\in B}\Bigl|\sum_la_lt_l\Bigr|,\qquad \Lambda^i_B=\max_{t\in B}\Bigl|u_i+\sum_l\hat Z_{il}u_lt_l\Bigr| .$$
Both are maxima of convex functions, so they are attained at vertices of $B$ and are computed exactly. $x\circ y$ is the entrywise product and $\hat Z_{i\cdot}$ the $i$-th row.

**Local constants.** For a box $B$ and $0<\rho<1$, with $d=1/(1-\rho)$, let
$$\tau_B=\lambda_B(u^2)+d\rho Q,\quad \kappa_B=d^2\sum_lq_l\sum_m\alpha_{lm}q_m,\quad H_B=\frac{\lambda_B(u)+\kappa_B}{1-b\tau_B},\quad \Gamma_B=\kappa_B+b\tau_BH_B,$$
$$R_B(\rho)=\max_i\Bigl(\lambda_B(\hat Z_{i\cdot}\circ u)+d\rho\sum_l\alpha_{il}q_l\Bigr)+b\Gamma_B,\qquad Z^B_i=\Lambda^i_B+d\rho\sum_l\alpha_{il}q_l+b\Gamma_B ,$$
whenever $b\tau_B<1$. Let $\rho_B$ be any value reached from a valid starting radius by iterating $\rho\mapsto R_B(\rho)$ (the checker iterates while it decreases), and from now on take $d=1/(1-\rho_B)$ and $H_B,\Gamma_B,Z^B_i$ at $\rho_B$. Put $\varepsilon_i=q_id^2$,
$$s_2=\lambda_B(u^2)+d\rho_B(1+d)Q,\qquad \sigma_v=\lambda_B(v\circ u^2)+d\rho_B(1+d)\sum_i|v_i|q_i,$$
$$W_B=\lambda_B(c)+bH_B\Bigl(\lambda_B(v\circ u^2)+d\rho_B\sum_i|v_i|q_i\Bigr)+d\sum_i|v_i|q_i\,\eta_i,\qquad \eta_i=\min\Bigl(d\sum_l\alpha_{il}q_l,\ \lambda_B(A_{i\cdot}\circ u)+d\rho_B\sum_l\alpha_{il}q_l\Bigr).$$
For $j=1,2,3$ the two linear systems, with $\delta_{ij}$ the Kronecker delta and $bs_2<1$, are
$$\text{(S1}_j)\quad \gamma_i\ge\delta_{ij}d+\varepsilon_i\Bigl(\sum_l\alpha_{il}\gamma_l+bS\Bigr),\qquad S\ge\frac{d+\sum_i\varepsilon_i\sum_l\alpha_{il}\gamma_l}{1-bs_2},$$
$$\text{(S2}_j)\quad \varphi_i\ge f_i+\varepsilon_i\Bigl(\sum_l\alpha_{il}\varphi_l+bS_2\Bigr),\qquad S_2\ge\frac{\sum_if_i+\sum_i\varepsilon_i\sum_l\alpha_{il}\varphi_l}{1-bs_2},$$
where $m_i=\sum_l\alpha_{il}\gamma_l+bS$ and $f_i=2\delta_{ij}d^2m_j+2q_id^3m_i^2$. From strict solutions of both (every inequality strict) define
$$\ell_j=\frac{|v_j|}{Z^B_j}-\sum_i|v_i|\varepsilon_i\sum_l\alpha_{il}\gamma_l-bS\sigma_v,\qquad U_j=\sum_i|v_i|f_i+\sum_i|v_i|\varepsilon_i\sum_l\alpha_{il}\varphi_l+bS_2\sigma_v .$$

**Theorem A′.** Let $q>0$, $\sigma=\pm1$, $T=T_\sigma$ with side $q$, and $s\in[220,240]$ V. Suppose

* (L) there are $r_a,H>0$ with $r=r_a+bH<1$, $d=1/(1-r)$ and $\tau=\lambda_T(u^2)+3dqr$ such that $\lambda_T(A_{i\cdot}\circ u)+dqr\sum_l\alpha_{il}\le r_a$ for each $i$ and $\lambda_T(u)+bH\tau+3dqr_a\le H$;
* (U) $\rho_u=\max(r,1.2Mq)<1$ and $Mq/(1-\rho_u)^2<1$;
* (P) $T$ is a union of boxes $B$ on each of which, starting the iteration from $r$: $b\tau_B<1$, $bs_2<1$, $Z^B_i\le260/s$, $\rho_B\le1-200/s$, and for each $j$ strict solutions of (S1$_j$) and (S2$_j$) exist with $\ell_j>0$ and $\ell_j^2>W_BU_j$.

Then for every $t\in T$: (a) there is exactly one operating point with phase voltages in $[200,260]$ V; on each box $B$ it has $|z_i-u_i|\le\rho_B$ and $|z_i|\le Z^B_i$, so the voltage band never binds; (b) it depends smoothly on $t$, and on every segment in $T$ parallel to a coordinate axis, $|w|^2$ is strictly convex, with $\partial^2|w|^2/\partial t_j^2\ge2(\ell_j^2-W_BU_j)>0$ on $B$. Hence UNTRANSPOSED_CORNERS's corollary holds word for word: on every box inside $T$ the maximum of $N$ is at a vertex, and $E^*=\min_Se_S$ whenever that minimum is at most $q$.

*Proof.* Write $z=u+e$, $p_i=1/\overline{z_i}$ and $S_h=\sum_lt_lp_l$. Then $e=\hat Z\hat h=A\hat h+\beta S_h\mathbf 1$. Since $|u_i|=1$, $p_i-u_i=-u_ip_i\overline{e_i}$, so $|e_i|\le\rho<1$ gives $|p_i|\le d$, $|p_i-u_i|\le d\rho$ and $|p_i^2-u_i^2|\le d\rho(1+d)$.

*Location.* On the compact convex set $\Omega=\{(a,n)\in\mathbb C^3\times\mathbb C:\ |a_i|\le r_a,\ |n|\le H\}$ put $e=a+\beta n\mathbf 1$ (so $|e_i|\le r$), $z=u+e$, and $\Psi(a,n)=\bigl(A(t\circ p),\ \sum_lt_lp_l\bigr)$. A fixed point of $\Psi$ is a root, because then $e=A\hat h+\beta S_h\mathbf 1=\hat Z\hat h$. For $(a,n)\in\Omega$, $|(A(t\circ p))_i|\le|\sum_lA_{il}u_lt_l|+\sum_l\alpha_{il}q\,dr\le r_a$. For the sum, $\overline{e_l}=\overline{a_l}+\bar\beta\bar n$ gives
$$\sum_lt_lp_l=\sum_lt_lu_l-\sum_lt_lu_lp_l\overline{a_l}-\bar\beta\bar n\sum_lt_lu_lp_l ,$$
and $u_lp_l=u_l^2+u_l(p_l-u_l)$ gives $|\sum_lt_lu_lp_l|\le\tau$, so the modulus is at most $\lambda_T(u)+3dqr_a+bH\tau\le H$. $\Psi$ is continuous on $\Omega$, so by Brouwer it has a fixed point: for every $t\in T$ there is a root with $|e_i|\le r$.

*Uniqueness.* As in Theorem A: a root with phase voltages at least 200 V has $|z_i|\ge200/s\ge5/6$, so $|e_i|\le1.2Mq$; both roots lie in the ball $\|e\|\le\rho_u$, where (U) makes the fixed-point map a contraction. So the root just found is the only candidate, and the contraction bound makes it smooth in $t$.

*Refinement.* Fix $B$ and suppose the root has $\|e\|\le\rho$ on $B$. Substituting $\overline{e_l}=\overline{(A\hat h)_l}+\bar\beta\overline{S_h}$, with $|(A\hat h)_l|\le d\sum_m\alpha_{lm}q_m$,
$$\Bigl|S_h-\sum_lt_lu_l\Bigr|=\Bigl|\sum_lt_lu_lp_l\overline{(A\hat h)_l}+\bar\beta\,\overline{S_h}\sum_lt_lu_lp_l\Bigr|\le\kappa_B+b\tau_B|S_h| ,$$
so $|S_h|\le H_B$ and $|S_h-\sum_lt_lu_l|\le\Gamma_B$. Then
$$e_i=\sum_l\hat Z_{il}u_lt_l+\sum_lA_{il}t_l(p_l-u_l)+\beta\Bigl(S_h-\sum_lt_lu_l\Bigr)$$
gives $\|e\|\le R_B(\rho)$ and $|z_i|\le Z^B_i$. Starting from $\rho=r$ (location), every iterate is a valid radius. Now $|z_i|\ge1-\rho_B\ge200/s$ and $|z_i|\le Z^B_i\le260/s$, so the root is in the band, which proves (a).

*Domination.* If $G\ge0$, $X>b+GX$ componentwise with $b\ge0$, and a finite $y\ge0$ satisfies $y\le b+Gy$, then $y\le X$: otherwise let $\lambda^*=\max_ky_k/X_k>1$ be attained at $k$; then $y_k\le b_k+\lambda^*(GX)_k<b_k+\lambda^*(X_k-b_k)\le\lambda^*X_k$, a contradiction.

*First derivative.* Fix $j$, write $'=\partial/\partial t_j$, $\zeta=z'$ and $\eta=\hat h'$. Then $\eta_i=\delta_{ij}p_j-t_ip_i^2\overline{\zeta_i}$ and $\zeta=\hat Z\eta=A\eta+\beta(\sum_l\eta_l)\mathbf 1$, so $|\zeta_i|\le\sum_l\alpha_{il}|\eta_l|+b|\sum_l\eta_l|$ and $|\eta_i|\le\delta_{ij}d+\varepsilon_i|\zeta_i|$. Summing,
$$\sum_l\eta_l=p_j-\sum_lt_lp_l^2\overline{(A\eta)_l}-\bar\beta\,\overline{\textstyle\sum_l\eta_l}\sum_lt_lp_l^2,\qquad \Bigl|\sum_lt_lp_l^2\Bigr|\le s_2 .$$
So $y=(|\eta_1|,|\eta_2|,|\eta_3|,|\sum_l\eta_l|)$ satisfies (S1$_j$) with the inequalities reversed, and by domination $|\eta_i|\le\gamma_i$, $|\sum_l\eta_l|\le S$ and $|\zeta_i|\le m_i$. Since $w'=v^T\eta=v_jp_j-\sum_iv_it_ip_i^2\overline{\zeta_i}$ with $\overline{\zeta_i}=\overline{(A\eta)_i}+\bar\beta\,\overline{\textstyle\sum_l\eta_l}$, $|p_j|\ge1/Z^B_j$ and $|\sum_iv_it_ip_i^2|\le\sigma_v$, we get $|w'|\ge\ell_j$.

*Second derivative.* $\eta_i'=-2\delta_{ij}p_j^2\overline{\zeta_j}+2t_ip_i^3\overline{\zeta_i}^2-t_ip_i^2\overline{\zeta_i'}$ and $\zeta'=\hat Z\eta'$. The first two terms are at most $f_i$ in modulus, and the same steps give (S2$_j$) for $(|\eta'_i|,|\sum_l\eta'_l|)$, so $|w''|=|v^T\eta'|\le U_j$.

*Size of $w$.* $w=\sum_iv_it_ip_i=\sum_ic_it_i-\sum_iv_it_iu_ip_i\overline{e_i}$ with $\overline{e_i}=\overline{(A\hat h)_i}+\bar\beta\overline{S_h}$, $|(A\hat h)_i|\le\eta_i$ and $|S_h|\le H_B$, so $|w|\le W_B$.

*Convexity.* $(|w|^2)''=2|w'|^2+2\operatorname{Re}(\bar ww'')\ge2(\ell_j^2-W_BU_j)>0$ on each $B$. Every point of an axis-parallel segment in $T$ lies in some box, so the second derivative is positive along the whole segment, which proves (b). The corollary follows as in UNTRANSPOSED_CORNERS. $\square$

*Remarks.* $\beta$ is free. With $\beta=0$ and one box, Theorem A′ is a componentwise sharpening of Theorem A. With $\beta$ the mean mutual entry, $A$ keeps only the self impedance and the unequal parts of the mutual impedances, and the return coupling enters only through $b$ times $\lambda_B(u)$, $\lambda_B(u^2)$ and second-order terms. The checker partitions $T$ into $n^3$ equal boxes with $n\in\{1,2,4,8\}$ and takes the first $n$ that works; on the grid $n\le2$ always suffices at 230 V, and $n=4$ is needed for two exports at 220 V in §3.

## 3. Five heavy-return lines, certified

$\hat Z$ is rounded to six decimals and kept exactly symmetric, and the transposed equivalent is formed exactly from the rounded matrix, as in [UNTRANSPOSED_CORNERS §4](UNTRANSPOSED_CORNERS.md#4-six-lines-certified). All five are four-core cables with a quarter-section neutral earthed at the source only (touching round cores at the corners of a square, phase 2 opposite the neutral). $B=1$ V.

| Line | $\lvert b_{eq}/a_{eq}\rvert$ | Partition $n$ at 230 V, export / import (line; transposed) | Smallest $\ell_j^2-W_BU_j$ at 230 V, export / import |
|---|---|---|---|
| H1 Al 120/25 mm², phases in order 3-2-1, 50 Hz | 4.57 | 2 / 1; 2 / 1 | 0.044 / 0.075; 0.039 / 0.173 |
| H2 Al 240/50 mm², phases in order 1-3-2, 60 Hz | 4.31 | 2 / 1; 2 / 1 | 0.062 / 0.087; 0.116 / 0.227 |
| H3 Cu 150/35 mm², 2 mm insulation, 60 Hz | 3.45 | 1 / 1; 1 / 1 | 0.147 / 0.203; 0.252 / 0.394 |

Limits at $s=230$ V in hat units (the checker repeats every certificate at 220 and 240 V, where the ratios change by at most 0.0013 and the binding sets are the same):

| Line | Direction | Untransposed $E^*$ | Binding phases | Transposed $E^*$ | Ratio |
|---|---|---|---|---|---|
| H1 | export | [0.0122637, 0.0122643] | 1 | [0.0139788, 0.0139795] | 0.8772–0.8774 |
| | import | [0.0107998, 0.0108004] | 1 | [0.0116761, 0.0116767] | 0.9249–0.9250 |
| H2 | export | [0.0106195, 0.0106200] | 1 and 2 | [0.0138944, 0.0138950] | 0.7642–0.7644 |
| | import | [0.0093614, 0.0093619] | 1 and 2 | [0.0117721, 0.0117727] | 0.7951–0.7953 |
| H3 | export | [0.0104362, 0.0104367] | 1 and 3 | [0.0137376, 0.0137382] | 0.7596–0.7598 |
| | import | [0.0094338, 0.0094343] | 1 and 3 | [0.0119791, 0.0119796] | 0.7874–0.7876 |

Two more cables show the first-order rule reversed (exports, certified at 220, 230 and 240 V):

| Line | $\lvert b_{eq}/a_{eq}\rvert$ | $E^*$ at 230 V | Binds | Larger $\lvert c_S\rvert$ | $\lvert c_S\rvert$ gap | Its vertex-ray limit (floating point) |
|---|---|---|---|---|---|---|
| H4 Cu 120/25 mm², 50 Hz | 4.32 | [0.0116079, 0.0116085] | phase 1 alone | phases 1 and 3 | 0.27% | 3.5% higher |
| H5 Al 185/50 mm², 60 Hz | 3.52 | [0.0113625, 0.0113630] | phase 1 alone | phases 1 and 3 | 1.76% | 0.5% higher |

So for H4 the first-order rule would put the limit on phases 1 and 3 and overstate it by 3.5%. All endpoints are rounded outward. In watts, $P=ts^2/(|a_{eq}|\ell)$ for a segment of length $\ell$.

**How each entry is certified.**

* *Hypotheses.* Every constant of Theorem A′ is computed in rational interval arithmetic with outward rounding: $u$ enclosed, $|A_{il}|$, $|\beta|$, $|v_j|$ and every $\lambda_B$, $\Lambda_B^i$ bounded above (by evaluating the linear forms at the rational vertices), $|v_j|$ below. (L) is checked with $r_a,H$ from a floating-point fixed-point iteration, inflated by $10^{-6}$. The solutions of (S1$_j$) and (S2$_j$) are floating-point solutions with the right-hand side raised by $10^{-7}$ of its largest entry, rounded up, and then verified exactly to be strict.
* *Domain.* Each certificate uses $T$ with side $q=e_{up}$, the upper end of the limit, so $E^*\le q$ and the corollary applies.
* *Upper end.* At the binding vertex at $e_{up}$, a rational box $X$ with $\Phi(X)\subseteq X$ inside the uniqueness ball $|z_i-u_i|<\rho_u$ encloses the unique acceptable root (Brouwer), and its enclosure of $|w|^2$ exceeds $k^2$.
* *Lower end.* At all seven vertices at $e_{lo}$ the same enclosure gives $|w|^2\le k^2$, so by the corollary the whole box $[0,e_{lo}]^3$ is feasible.
* *Binding phases.* For every other phase set the segment $[0,e_{up}]\sigma\mathbf 1_S$ is covered by interval boxes, each with an enclosure as above and $|w|^2<k^2$. So at $E^*$ only the listed vertex has $N=B$. Interval evaluation of $\Phi$ over a segment loses the cancellation in $\sum_l\hat Z_{il}p_lt_l$, so the enclosing box is grown by inflation (each step the hull of $X$ and $\Phi(X)$ plus 10%) instead of being taken from the floating-point roots alone.
* *Reversals.* $|c_S|$ for the binding set and for the pair are enclosed exactly, and the pair's lower bound exceeds the binding set's upper bound.

## 4. The whole grid, certified

`return_split.py --grid` runs Part C's check on all 28,320 lines of UNTRANSPOSED's grid (RETURN_XR's 360 line types in every phase placement, 50 and 60 Hz, both earthing cases and four earth resistivities) at $s=230$ V and $B=1$ V, for each line and for its transposed equivalent, exports and imports. Each line-direction gets Theorem A′ on $T_\sigma(e_{up})$ and the two-sided bracket $[e_{lo},e_{up}]$, of relative width $4\cdot10^{-5}$ around the smallest floating-point vertex-ray limit, in rational interval arithmetic (about 45 min on one core, resumable). All 113,280 pass.

| Line type | Earthing | Lines | Largest $\lvert b_{eq}/a_{eq}\rvert$ | Certified ratio, untransposed / transposed $E^*$ | Smallest $\min_j(\ell_j^2-W_BU_j)$, line / transposed |
|---|---|---|---|---|---|
| four-core cable | source only | 1,296 | 4.57 | 0.6217–0.9830 | 0.0075 / 0.0007 |
| four-core cable | along the line | 5,184 | 3.17 | 0.6346–0.9756 | 0.2001 / 0.3312 |
| aerial bundle | source only | 336 | 2.45 | 0.8478–0.9881 | 0.3309 / 0.4848 |
| aerial bundle | along the line | 1,344 | 1.82 | 0.8430–0.9823 | 0.4486 / 0.6196 |
| vertical rack | source only | 2,688 | 2.13 | 0.7223–0.9656 | 0.3729 / 0.5540 |
| vertical rack | along the line | 10,752 | 1.16 | 0.7341–0.9728 | 0.5066 / 0.7428 |
| square open wire | source only | 1,344 | 2.12 | 0.8243–0.9895 | 0.4878 / 0.5546 |
| square open wire | along the line | 5,376 | 1.15 | 0.8398–0.9833 | 0.6495 / 0.7436 |

The ratio column gives the smallest lower end and the largest upper end of the certified ratio over each group, exports and imports together, rounded outward. The largest $Z^B_i$ anywhere is 1.0853 against the cap $260/230=1.1304$, and the largest refined radius 0.0860 against $1-200/230=0.1304$, so the band never binds with room. The tightest margins are on the source-earthed cables with quarter-section neutrals, where eight boxes are needed for 114 export certificates.

So the floating-point survey of [UNTRANSPOSED_CORNERS §5](UNTRANSPOSED_CORNERS.md#5-the-grid-of-real-geometries-floating-point) becomes a certificate at 230 V: on no line of the grid does the transposed (sequence) model understate the limit, and the 294 line-directions whose brackets there straddle 1 are all below 1. Which phases bind is certified separately in [BINDING_SETS](BINDING_SETS.md).

## 5. How this was checked

* **Part A (floating point, against the solved model).** At 156 random points in boxes of the partitions (12 lines with $|b_{eq}/a_{eq}|\ge3.4$, line and transposed equivalent, exports and imports), every bound of Theorem A′ holds against the solved model with room: largest ratios $|e|/\rho_B$ 0.855, $|S_h|/H_B$ 0.867, $|z_i|/Z^B_i$ 0.9913, $|w|/W_B$ 0.848, $\ell_j/|w'|$ 0.938 and $|w''|/U_j$ 0.840. The numerical second difference of $|w|^2$ is at least 1.28 times the convexity bound.
* **Part B (exact).** 18 limit certificates for H1–H3 (230, 220 and 240 V, exports and imports, line and transposed equivalent, with the line's binding set) and 6 for the reversals H4–H5.
* **Part C (exact).** Theorem A′ and two-sided limits at 230 V on all 288 grid lines with $|b_{eq}/a_{eq}|\ge3.4$, for the line and its transposed equivalent in both directions (1,152 line-directions).
* **Grid (exact, `--grid`).** The same check on all 28,320 lines (§4).

## 6. Limitations

* A model evaluation, not measurements, with UNTRANSPOSED's model limitations: modified Carson equations with uniform earth, round touching cores for sector-shaped cores, no sheaths, armour or capacitance, DC resistances at 20 °C.
* Theorem A′'s hypotheses are checked numerically line by line. There is no closed-form condition on $|b_{eq}/a_{eq}|$; the grid's largest is 4.57, and HEAVY_RETURN shows that the voltage band itself binds for symmetric lines near $5|a|$.
* The grid is certified at $s=230$ V only. The five lines of §3 are certified at 220, 230 and 240 V.
* Binding phase sets are certified here only for H1–H5; [BINDING_SETS](BINDING_SETS.md) certifies them on the whole grid at 230 V.
* One segment, one customer per phase, unity power factor, $N\le B\le1$ V, as in R16.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `return_split.py`).
* **GLOBAL.md:** the R16 evidence row and the Grid envelopes row updated in the same commit. UNTRANSPOSED_CORNERS's handoff items (1) and, at 230 V, (3) are closed.
* **Next:** (1) done in [BINDING_SETS](BINDING_SETS.md) (binding phases on the whole grid); (2) the grid at 220 and 240 V ([FIRST_ORDER_WINDOW](FIRST_ORDER_WINDOW.md) certifies Theorem A′ there on a box containing each limit box at $B=1$ V, with the binding sets; two-sided brackets at those voltages only where it ran BINDING_SETS's certificate); (3) a closed-form condition on $|b_{eq}/a_{eq}|$, or on the row sums of $A$, under which Theorem A′'s hypotheses hold without a per-line check; (4) measured phase impedance matrices of low-voltage cables, especially sector-shaped four-core cables, and feeders with several sections.
