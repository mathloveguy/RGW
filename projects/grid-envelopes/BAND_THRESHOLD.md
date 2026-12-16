# BAND_THRESHOLD: where the voltage band first binds on R16's boxes for transposed lines

[Phase order for heavy returns](HEAVY_PHASE_ORDER.md) · [Heavy return couplings](HEAVY_RETURN.md) · [Return split](RETURN_SPLIT.md) · [Checker](band_threshold.py)

16 December 2026 · AI-authored proof and a computer-assisted certificate (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used. Builds on [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md) (Lemma 1, the one-phase limits, and its outward-rounded disc arithmetic), [RETURN_SPLIT](RETURN_SPLIT.md) (Theorem A′, conditions (L) and (U)) and [BINDING_SETS](BINDING_SETS.md) (Lemma 2, cyclic symmetry).

Status: Theorem 1 (the band never binds up to $5.294|a|$) is **certified** by interval branch and bound with outward rounding over every phase angle, return angle and coupling ratio, on top of exact-rational location and uniqueness conditions. Theorem 2 (it binds at $5.295|a|$) is **certified** by interval arithmetic at one rational parameter point. The crossing value in §5 is floating point. Checker: [band_threshold.py](band_threshold.py) (standard library only, 9/9 checks, about 2.5 min on 4 cores).

This is a model result about one source, one transposed line segment and three single-phase prosumers, as in R16. It says nothing about deployed feeders, adoption or emissions.

## Claim

Write the symmetric (transposed) line as $V=su+aI+b\,\mathbf 1\mathbf 1^TI$ ([RETURN_PATH §1](RETURN_PATH.md)), with phase angle $\theta=\arg a$ and return angle $\varphi=\arg b$ both in $[0,\pi/2]$, coupling ratio $g=|b|/|a|$, $220\le s\le240$ V and $0<B\le1$ V. The **export box** $[0,e_{\rm one}^{\rm exp}]^3$ and the **import box** $[-e_{\rm one}^{\rm imp},0]^3$ use the one-phase vertex-ray limits of [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md) Lemma 1. Every vertex-ray limit is at most $e_{\rm one}$, so these boxes contain every box that R16's export and import limits are taken over.

1. **The band never binds up to $g=5.294$ (Theorem 1, certified).** For every line with $g\le5.294$, every $\theta,\varphi\in[0,\pi/2]$, $220\le s\le240$ V and $0<B\le1$ V, at every point of the export box and of the import box there is exactly one operating point whose phase voltages are all at least 200 V, and all its phase voltages lie strictly between 200 and 260 V. On the boxes R16 uses, this extends the voltage part of HEAVY_PHASE_ORDER's Theorem 1 (stated there on the larger cubes $[0,q_+]^3$ and $[-q_-,0]^3$) from $4.57|a|$ to $5.294|a|$. By itself it does not extend the corner reduction; [CORNER_THRESHOLD](CORNER_THRESHOLD.md) does (§6).
2. **The band binds at $g=5.295$ (Theorem 2, certified).** Take $g=5.295$, $\tan(\theta/2)=0.0065$ ($\theta=0.745°$, nearly resistive phases), $\tan(\varphi/2)=0.5317$ ($\varphi=56.0°$, return X/R 1.48), $s=240$ V and $B=1$ V, and $\tau=0.013099946738$, just below the one-phase limit $e_{\rm one}\ge0.013099947738$. Every vertex ray of the cube $[0,\tau]^3$ keeps $N\le B$, so all eight vertices pass the neutral test and the cube lies inside R16's export box. But at the vertex $(\tau,\tau,0)$ the only operating point with all voltages at least 200 V has $|V_1|\in[260.000533726615,\,260.000533726619]$ V (the other phases are at 236.862 and 230.181 V). So no operating point at that vertex is in the band, and a vertex test with the neutral bound alone accepts an infeasible box.
3. **Threshold.** Over all angles, all $s\in[220,240]$ V and all $B\le1$ V, the voltage band first binds on R16's boxes at a coupling ratio between 5.294 and 5.295: never at or below 5.294, and already at 5.295. In floating point the crossing at Theorem 2's angles is at $g=5.294846$ (§5). The band binds first on its upper bound, at 240 V, at a two-export vertex of the export box, for nearly resistive phases and a return angle near 56°. The other three sides of the band are far away at $g=5.294$ (lowest voltage about 201.8 V, highest import voltage about 255.6 V, floating point).
4. **Relation to HEAVY_RETURN's point at $5|a|$.** [HEAVY_RETURN](HEAVY_RETURN.md) certified an operating point at $g=5$ that passes the neutral test and has $|V_3|\ge260.293$ V. That point, $t=(0.0148,0.0009,0.0148)$, lies outside the export box ($e_{\rm one}=0.01311$ on that line), so R16's limits never reach it. On the boxes R16 uses, the band holds well past $5|a|$. For single operating points anywhere in HEAVY_RETURN's domain $|t_i|\le0.0146$, the threshold is still only known to lie between $4|a|$ (HEAVY_RETURN's theorem) and $5|a|$.

For real lines this changes nothing that was in doubt: [RETURN_XR](RETURN_XR.md)'s largest standard coupling is $4.57|a|$, 16% below the threshold.

## 1. Model and notation

Hat units as in [HEAVY_PHASE_ORDER §1](HEAVY_PHASE_ORDER.md#1-model-and-notation): $z=V/s=u+\hat Z\hat h$ with $\hat h_i=t_i/\overline{z_i}$, $t_i=|a|P_i/s^2$ (export positive), $u=(1,\omega^2,\omega)$, $\hat Z=\zeta I+\gamma\mathbf 1\mathbf 1^T$, $\zeta=e^{i\theta}$, $\gamma=g\,e^{i\varphi}$, $\mu=\zeta+\gamma$, $w=u^Tz$. The neutral test $N\le B$ is $|w|\le k=3B/s$, and the band is $200/s\le|z_i|\le260/s$. The one-phase limits are
$$e_{\rm one}^{\rm exp}=\mathrm{Re}\,\mu\,k^2+k\sqrt{1-k^2(\mathrm{Im}\,\mu)^2},\qquad e_{\rm one}^{\rm imp}=k\sqrt{1-k^2(\mathrm{Im}\,\mu)^2}-\mathrm{Re}\,\mu\,k^2 .$$
Write $x=\tan(\theta/2)$ and $y=\tan(\varphi/2)$, both in $[0,1]$. Then $\cos\theta=(1-x^2)/(1+x^2)$ and $\sin\theta=2x/(1+x^2)$ are rational in $x$, decreasing and increasing on $[0,1]$, and $|d\theta/dx|=2/(1+x^2)$.

## 2. Reductions (proved)

**Lemma 1 (one voltage interval at a time).** For $k\le3/220$ and $g\le5.3$ both one-phase limits increase with $k$. So for $s\in[s_1,s_2]$ and $B\le1$ V the export and import boxes lie inside those at $k=3/s_1$, and the band $[200/s,260/s]$ contains $[200/s_1,260/s_2]$.

*Proof.* With $c=\mathrm{Im}\,\mu\le1+g\le6.3$, $kc\le0.0863$ and $\frac{d}{dk}\,k\sqrt{1-k^2c^2}=(1-2k^2c^2)/\sqrt{1-k^2c^2}\ge0.985$. The term $\pm\mathrm{Re}\,\mu\,k^2$ has derivative at least $-2\cdot6.3\cdot3/220\ge-0.172$, so both derivatives are positive. The operating point depends on $s$ and $B$ only through the box. $\square$

So it suffices to prove $200/s_1<|z_i|<260/s_2$ on the boxes at $k=3/s_1$, for the $s$-intervals with endpoints 220, 230, 236, 238.5, 239.5, 239.9, 239.99 and 240 V.

**Lemma 2 (location and uniqueness).** For each $s_1$ above and each coupling slab $[g_0,g_1]$ with $g_1\le5.294$, put $q=k+(1+g_1)k^2$ with $k=3/s_1$, rounded up to $10^{-7}$. By HEAVY_PHASE_ORDER Lemma 1, $q$ bounds every $|t_l|$ on both boxes. RETURN_SPLIT's Theorem A′ with $b=g_1$ (it stays true when $b$ is any upper bound on $|\gamma|$, [HEAVY_PHASE_ORDER §2.2](HEAVY_PHASE_ORDER.md#22-theorem-a-with-parameter-free-bounds)) gives (L) a root with $|z_l-u_l|\le r$ at every point of both boxes, and (U) any root with every $|z_l|\ge200/s$ is unique ($s\le240$). The worst case, $s_1=220$ and $g_1=5.294$, has $r=0.1095$, $\rho_u=\max(r,1.2Mq)=0.3000$ and $Mq/(1-\rho_u)^2=0.5101<1$ with $M=1+3g_1$ (check A1, exact rationals).

**Lemma 3 (enclosures).** Let $\Phi(z)=u+\hat Z(t/\bar z)$.

(a) If a fixed point of $\Phi$ lies in a product of discs, it lies in the outward-rounded disc image of that product, and so in every iterate and in the componentwise smaller of two successive iterates. Starting from the discs $D(u_l,r)$ this encloses every root in that polydisc, in particular the (L) root, uniformly over discs of $\zeta$, $\gamma$ and $t$.

(b) If on such an enclosure $|z_l|\ge1/d$ and $Mqd^2<1$, then $\|\Phi(z)-\Phi(z')\|_\infty\le Mqd^2\|z-z'\|_\infty$ there, so the root in $D(u,r)$ is unique and depends $C^1$ on $t$. Its derivative is the unique solution of $\partial_jz=\hat Z(e_jp_j-t\circ p^2\circ\overline{\partial_jz})$ with $p_l=1/\overline{z_l}$, and $\|\partial_jz\|_\infty\le Md/(1-Mqd^2)$, so the same disc iteration started from that ball encloses it.

**Lemma 4 (faces).** If $\mathrm{Re}(\overline{z_i}\,\partial_jz_i)=\tfrac12\partial_j|z_i|^2$ has one sign on a box of $t$ (for every parameter in the current parameter box), the maximum and the minimum of $|z_i|$ over the box are attained on the two faces where $t_j$ is at an end, one each. Applying this to every coordinate with a determined sign, one after another, reduces the bound on $|z_i|$ to a lower-dimensional face, on which the enclosure of Lemma 3 (a) is recomputed.

**Conclusion at a leaf.** If every $|z_l|$ is shown to lie strictly between $200/s_1$ and $260/s_2$ over a box (directly or on the faces of Lemma 4), then the (L) root has all voltages at least 200 V, so by (U) it is the only such root, and it is in the band. Theorem 1 follows once every box is covered.

## 3. The certificate for Theorem 1

The parameter box $P=[x_0,x_1]\times[y_0,y_1]\times[g_0,g_1]$ gives a disc for $\zeta$ (centre $e^{i\theta(x_c)}$, radius $(x_1-x_0)/(1+x_0^2)$ plus rounding) and a disc for $\gamma$. An exact rational upper bound $\bar e(P)$ of the one-phase limit over $P$ uses the monotonicity of cosine and sine in $x$ and $y$. The box of powers is $t=\pm\bar e(P)\,\tau$ with $\tau\in[0,1]^3$, which contains the export or import box of every line in $P$, and $\bar e(P)\le q$ is checked at every node.

At a node $(P,T)$ the checker encloses $z$ over the whole node (Lemma 3 (a)). For each phase and side of the band that is not yet proved, it encloses the derivatives (Lemma 3 (b)), fixes every power whose sign of $\partial_j|z_i|$ is determined, and encloses $|z_i|$ again on that face (Lemma 4). If a side is still open, it splits the undetermined power with the widest range when that range moves $z$ more than the parameter box does, and otherwise splits the parameter whose range moves $z$ most. Collapsing to faces this way cut the work by more than two orders of magnitude against splitting the powers down to a fixed width. Slabs with $g_0\ge5$ are split into four return-angle pieces so that the work spreads over the cores, and the slab ends are rounded outward to doubles (5.294 is not a double).

Coupling slabs: $[0,2],[2,3],[3,4],[4,4.5],[4.5,5],[5,5.1],[5.1,5.2],[5.2,5.25],[5.25,5.28],[5.28,5.29],[5.29,5.293],[5.293,5.294]$. Results (checks B1, B2): the export boxes need 313,386 leaves and the import boxes 12,345, in about 150 s on 4 cores. The slowest piece takes 115 s at 239.99–240 V and $g\in[5.293,5.294]$, as expected: that is where the upper bound is nearly reached. As a test that the certificate is not vacuous, check B3 runs the same code on a small box around Theorem 2's angles at $g\in[5.2955,5.296]$, 239.99–240 V, and it gets stuck (a parameter box narrower than $10^{-7}$ fails).

## 4. The line at $5.295|a|$ (Theorem 2)

All parameters are rational: $\cos\theta,\sin\theta,\cos\varphi,\sin\varphi$ come from $x=0.0065$ and $y=0.5317$, $g=5.295$, $k=1/80$. A rational lower bound on $\sqrt{\cdot}$ gives $e_{\rm one}\ge0.013099947738$, and $\tau$ is a double at least $10^{-9}$ below it. (L) and (U) hold at $g=5.295$, $s=240$ V with $r=0.0978$ and $\rho_u=0.2732$ (check C1).

* **One-phase rays.** By HEAVY_PHASE_ORDER Lemma 1, $|w|$ increases along the physical branch of a one-phase ray and reaches $k$ only at $e_{\rm one}>\tau$. As a consistency check, the disc enclosure at $(\tau,0,0)$ gives $|w|/k\le0.9999999269$.
* **Two-phase rays.** The ray $(\tau',\tau',0)$, $0\le\tau'\le\tau$, is covered by 94 intervals on each of which the enclosure gives $|w|/k\le0.9982$ and every $|z_l|>200/240$, so the (L) root is the operating point along the whole ray and $e_{\rm two}\ge\tau$.
* **The triple** has $w\equiv0$, and the other single phases and pairs have the same limits by cyclic symmetry (BINDING_SETS Lemma 2). So every vertex ray of $[0,\tau]^3$ passes (check C2), and R16's export limit on this line is at least $\tau$.
* **The vertex $(\tau,\tau,0)$.** The enclosure gives $260.000533726615\le|V_1|\le260.000533726619$ V and $|V_2|,|V_3|>230$ V (check C3). By (U) this is the only root with all voltages at least 200 V, so no operating point at this vertex is in the band.

The margin is half a millivolt, but the enclosure is about $4\cdot10^{-12}$ V wide, so the certificate has eight orders of magnitude to spare.

## 5. Floating point: where and how the band binds

* **Crossing.** At Theorem 2's angles the vertex voltage at $(e_{\rm one},e_{\rm one},0)$, 240 V, $B=1$ V reaches 260 V at $g=5.2948458$ (check D1). One export binds there ($e_{\rm two}=0.013848>e_{\rm one}=0.013100$), so R16's export box is $[0,e_{\rm one}]^3$ and its two-export vertex is the hottest point.
* **Worst angles.** At $g=5.294$, on a grid of $\theta\in[0°,2°]$ and $\varphi\in[54°,58°]$ in steps of 0.25°, the largest two-export vertex voltage is 259.99706 V, at $\theta=0.75°$, $\varphi=56°$ (check D2). An earlier bisection over a coarser angle grid gave the same crossing, between 5.294836 and 5.294873.
* **The other sides of the band** at $g=5.294$ (R16's cubes, $\theta,\varphi$ in steps of 10°, vertices and midpoints): exports at 220 V go down to 201.79 V ($\theta=90°$, $\varphi=0$), imports at 220 V to 201.92 V ($\theta=\varphi=0$), and imports at 240 V up to 255.61 V. Only the upper bound on exports at the top of the voltage range is close.
* **Signed cube.** On SIGNED_HEAVY's signed cube $[-\tau^*,\tau^*]^3$ the band binds later in floating point: at $g=5.3$ the voltages stay in 201.98–257.67 V, and at $g=6$ the lowest is 199.71 V at 220 V. This is not certified.

## 6. What changes in R16's conclusions

* For same-sign boxes on symmetric lines, the voltage band never binds on the boxes R16's limits use for return couplings up to $5.294|a|$, not just $4.57|a|$. Up to that ratio R16's export and import limits are set by the neutral bound alone.
* At $5.295|a|$ the band does bind on R16's own export box, at a vertex. Above that ratio a vertex test must check the voltages as well as the neutral bound.
* HEAVY_RETURN's point at $5|a|$ is outside R16's boxes, so it does not make R16's limits wrong at $5|a|$.
* The corner reduction itself (that $N\le B$ on a box is decided at its vertices) was, when this note was written, proved only up to $4.57|a|$ (HEAVY_PHASE_ORDER Theorem 1). HEAVY_PHASE_ORDER's parameter-free convexity chain fails at $g=5$ for exports at 220 V, so between $4.57|a|$ and $5.294|a|$ this note settles the band but not convexity. [CORNER_THRESHOLD](CORNER_THRESHOLD.md) has since certified convexity on these boxes up to $5.294|a|$ with a branch and bound on the second derivatives, so the corner reduction holds up to $5.294|a|$ and, by Theorem 2, fails at $5.295|a|$ (16 December 2026).

## 7. How this was checked

`python3 band_threshold.py` (9/9, about 2.5 min on 4 cores; `--quick` stops at $g=5.29$; `BT_PROCS` sets the number of processes):

* **Part A, exact (1 check):** A1 Lemma 2's (L) and (U) for every $s$-interval and every slab top.
* **Part B, interval branch and bound (3 checks):** B1 the export boxes and B2 the import boxes for $g\le5.294$; B3 the certificate gets stuck just above the threshold.
* **Part C, interval arithmetic at one point (3 checks):** C1 (L) and (U) at $g=5.295$; C2 every vertex ray of $[0,\tau]^3$; C3 the vertex $(\tau,\tau,0)$ above 260 V.
* **Part D, floating point (2 checks):** D1 the crossing at Theorem 2's angles; D2 the angle grid at $g=5.294$.

The disc arithmetic (midpoint-radius complex discs, every operation rounded outward) and the location bound are reused from [heavy_phase_order.py](heavy_phase_order.py). The other floating-point figures of §5 come from exploratory scripts that are not part of the checker. On 16 December 2026, while writing [CORNER_THRESHOLD](CORNER_THRESHOLD.md), two rounding details were tightened: the slab ends were the nearest doubles, and the top end $5.294$ was $4\cdot10^{-16}$ below the true value, so they are now rounded outward; and $1+3g_1$ is now rounded up after each operation. The rerun gives the same 9/9 with the same leaf counts.

## 8. Limitations

* Same model limits as R16: a fully transposed symmetric line, one segment, no shunt elements, no reactive power, no other loads, one customer per phase.
* Theorems 1 and 2 are computer-assisted. Their correctness rests on the disc arithmetic, the derivative enclosures and the branch-and-bound driver, which have not been independently reviewed.
* Theorem 1 covers the same-sign boxes only. The signed cube above $4.57|a|$ is floating point (§5).
* Points outside R16's boxes, such as HEAVY_RETURN's point at $5|a|$, are not covered; there the threshold for single operating points with $N\le B$ is only known to lie between $4|a|$ and $5|a|$.
* The corner reduction between $4.57|a|$ and $5.294|a|$ is not proved here; [CORNER_THRESHOLD](CORNER_THRESHOLD.md) proves it (§6).
* The worst angles and the crossing value 5.294846 are floating point; the certified bracket is 5.294 to 5.295.

## Handoff

* **What changed:** new files BAND_THRESHOLD.md (this note) and band_threshold.py in projects/grid-envelopes/; R16's row and the Grid envelopes row in GLOBAL.md, the R16 paragraph of README.md, NEXT.md and the next-question lists of HEAVY_RETURN, HEAVY_PHASE_ORDER and SIGNED_HEAVY point here (16 December 2026).
* **How it was checked:** §7. Lemmas 1 and 2 use exact rational arithmetic; Theorems 1 and 2 use outward-rounded floating-point interval arithmetic.
* **What remains uncertain:** an independent review of the certificate code (shared with HEAVY_PHASE_ORDER and SIGNED_HEAVY).
* **Next questions:** (1) the corner reduction (convexity of $|w|^2$ in each power) between $4.57|a|$ and $5.294|a|$ (answered by [CORNER_THRESHOLD](CORNER_THRESHOLD.md), 16 December 2026: it holds up to $5.294|a|$ and fails at $5.295|a|$); (2) the band on the signed cube above $4.57|a|$ (floating point: it binds between $5.3|a|$ and $6|a|$, on the lower bound at 220 V); (3) the threshold for single operating points with $N\le B$ in HEAVY_RETURN's domain, between $4|a|$ and $5|a|$.
