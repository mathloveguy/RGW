# CORNER_THRESHOLD: R16's corner reduction on same-sign boxes holds up to the voltage threshold

[Band threshold](BAND_THRESHOLD.md) · [Phase order for heavy returns](HEAVY_PHASE_ORDER.md) · [Heavy return couplings](HEAVY_RETURN.md) · [Checker](corner_threshold.py)

16 December 2026 · AI-authored proof and a computer-assisted certificate (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used. Builds on [BAND_THRESHOLD](BAND_THRESHOLD.md) (Theorem 1, the voltage band and uniqueness on R16's boxes; Theorem 2, the line at $5.295|a|$; its enclosures), [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md) (Lemma 1, the one-phase limits; Theorem 1, the corner reduction up to $4.57|a|$; its outward-rounded disc arithmetic), [RETURN_SPLIT](RETURN_SPLIT.md) (Theorem A′) and [BINDING_SETS](BINDING_SETS.md) (Lemma 2, cyclic symmetry).

Status: Theorem 1 (convexity up to $5.294|a|$) is **certified** by interval branch and bound with outward rounding over every phase angle, return angle, coupling ratio and power, on top of exact-rational location conditions. Corollary 2 (the corner reduction up to $5.294|a|$) is **proved** from Theorem 1 and BAND_THRESHOLD's Theorem 1. Corollary 3 (it fails at $5.295|a|$) is BAND_THRESHOLD's certified Theorem 2 read as a statement about the corner reduction. The minima in §5 are floating point. Checker: [corner_threshold.py](corner_threshold.py) (standard library only, 9/9 checks, about 2.5 min on 4 cores).

This is a model result about one source, one transposed line segment and three single-phase prosumers, as in R16. It says nothing about deployed feeders, adoption or emissions.

## Claim

Notation as in [BAND_THRESHOLD](BAND_THRESHOLD.md#claim): a symmetric (transposed) line $V=su+aI+b\,\mathbf 1\mathbf 1^TI$ with phase angle $\theta=\arg a$ and return angle $\varphi=\arg b$ in $[0,\pi/2]$, coupling ratio $g=|b|/|a|$, $220\le s\le240$ V, $0<B\le1$ V, and R16's **export box** $[0,e_{\rm one}^{\rm exp}]^3$ and **import box** $[-e_{\rm one}^{\rm imp},0]^3$, which contain every box R16's export and import limits are taken over.

1. **Convexity up to $g=5.294$ (Theorem 1, certified).** For every line with $g\le5.294$ and every $\theta,\varphi\in[0,\pi/2]$, at every point of the export and import boxes at $k=3/220$ (the largest, so every $s$ and $B$ is covered), the physical operating point is twice differentiable in the powers and $\partial^2|w|^2/\partial t_j^2\ge1/4$ for $j=1,2,3$ (hat units). In floating point the smallest value is 1.12 (§5).
2. **The corner reduction holds up to $g=5.294$ (Corollary 2, proved).** For every such line, $220\le s\le240$ V and $0<B\le1$ V, a box of export powers inside the export box (of import powers inside the import box) is feasible, that is, has an operating point in the voltage band with $N\le B$ at every point, exactly when its vertices satisfy $N\le B$. The common export (import) limit is $\min(e_{\rm one},e_{\rm two})$, the smaller of the one-phase and two-phase vertex-ray limits. This extends [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md)'s Theorem 1 from $4.57|a|$ to $5.294|a|$ on R16's boxes.
3. **It fails at $g=5.295$ (Corollary 3).** On BAND_THRESHOLD's certified line at $g=5.295$ (nearly resistive phases, return angle 56°, 240 V, $B=1$ V), the cube $[0,\tau]^3$ lies inside the export box and all eight of its vertices satisfy $N\le B$, but at the vertex $(\tau,\tau,0)$ no operating point is in the band. So the vertex test accepts an infeasible box. Convexity is not what fails: $|w|^2$ is still convex on that line's export box (smallest second derivative 1.52, floating point).
4. **Threshold.** In the transposed model, R16's corner rule for same-sign boxes holds for every return coupling up to $5.294|a|$ and fails at $5.295|a|$. Its threshold is the voltage threshold of BAND_THRESHOLD; in floating point the second derivative stays above 1.12 up to there, more than four times the certified bound (§5).

For real lines this changes nothing that was in doubt: every standard configuration in [RETURN_XR](RETURN_XR.md) has $g\le4.57$, where HEAVY_PHASE_ORDER already proved the corner reduction. What it settles is where the corner rule stops for same-sign boxes on transposed lines, and why.

## 1. Model and notation

Hat units as in [BAND_THRESHOLD §1](BAND_THRESHOLD.md#1-model-and-notation): $z=V/s=u+\hat Z\hat h$ with $\hat h_l=t_l/\overline{z_l}$, $u=(1,\omega^2,\omega)$, $\hat Z=\zeta I+\gamma\mathbf 1\mathbf 1^T$, $\zeta=e^{i\theta}$, $\gamma=g\,e^{i\varphi}$, and $w=u^Tz$; the neutral test is $|w|\le k=3B/s$ and the band is $200/s\le|z_l|\le260/s$. Write $p_l=1/\overline{z_l}$, $M=1+3g$, $x=\tan(\theta/2)$ and $y=\tan(\varphi/2)$.

Because $\sum_lu_l=0$ and $\sum_lu_l^2=0$,
$$w=u^Tz=\zeta\,W,\qquad W=\sum_lu_l\hat h_l,\qquad |w|=|W| .$$

By BAND_THRESHOLD's Lemma 2 (RETURN_SPLIT's Theorem A′ at 220 V with $b=g_1$ and $q=k+(1+g_1)k^2$, $k=3/220$), at every point of both boxes there is a root $z(t)$ with $|z_l-u_l|\le r$. By BAND_THRESHOLD's Theorem 1 and Lemma 1, for every $s\in[220,240]$ V and $B\le1$ V this root is the only operating point with all voltages at least 200 V, and its voltages lie strictly inside the band. So $z(t)$ is the physical operating point, the same function of $t$ for every $s$ and $B$; only the box depends on them.

## 2. Derivatives (proved)

**Lemma 1 (smoothness and the derivative equations).** On a set of $t$ where $|t_l|\le q$, $|z_l(t)|\ge1/d$ and $Mqd^2<1$, the root $z(t)$ is real-analytic. Fix $j$ and write $a=\partial_j\hat h$ and $b=\partial_j^2\hat h$. Then $\partial_jz=\hat Za$, $\partial_j^2z=\hat Zb$, and
$$a_l=\delta_{lj}\,p_l-t_l\,p_l^2\,\overline{\partial_jz_l},\qquad b_l=2\delta_{lj}\,\partial_jp_l+t_l\bigl(2p_l^3\,\overline{\partial_jz_l}^{\,2}-p_l^2\,\overline{\partial_j^2z_l}\bigr),\qquad \partial_jp_l=-p_l^2\,\overline{\partial_jz_l}.$$
Each of the two systems, read as linear equations in $\partial_jz$ and then in $\partial_j^2z$, has exactly one solution.

*Proof.* The map $z\mapsto\hat Z(t\circ\bar z^{-1})$ is real-analytic in $(z,\bar z,t)$, and its real derivative in $z$ has $\infty$-norm at most $\|\hat Z\|_\infty\,q\,d^2\le Mqd^2<1$, since $\|\hat Zv\|_\infty\le(|\zeta|+3|\gamma|)\|v\|_\infty$ ([BAND_THRESHOLD Lemma 3 (b)](BAND_THRESHOLD.md#2-reductions-proved)). The implicit function theorem gives a real-analytic $z(t)$. Differentiating $\hat h_l=t_lp_l$ once and twice gives the formulas, and each system has the form $x=c+Lx$ with $\|L\|_\infty\le Mqd^2<1$. $\square$

**Lemma 2 (a priori bounds).** Under Lemma 1's hypotheses, if $\|\partial_jz\|_\infty\le D_1$ (BAND_THRESHOLD Lemma 3 (b) gives $D_1=Md/(1-Mqd^2)$), then
$$\|\partial_j^2z\|_\infty\le\frac{M\,(2d^2D_1+2qd^3D_1^2)}{1-Mqd^2}.$$

*Proof.* $|\partial_jp_l|\le d^2D_1$, so $|b_l|\le2d^2D_1+q\,(2d^3D_1^2+d^2\|\partial_j^2z\|_\infty)$, and $\|\partial_j^2z\|_\infty\le M\|b\|_\infty$. Solve for $\|\partial_j^2z\|_\infty$. $\square$

**Lemma 3 (enclosures).** Let discs contain $\zeta$, $\gamma$, every $t_l$ and every $z_l$ over a node of parameters and powers. If discs contain the true $a$ at every point of the node, so does the outward-rounded disc image of the right-hand side of Lemma 1 (with $\partial_jz=\hat Za$), because disc arithmetic is inclusion-monotone and the true values are a fixed point. The same holds for $b$. So iterating from discs that contain the true values, and keeping the smaller disc componentwise, encloses $a$ and $b$ over the whole node. The checker starts $a$ from the enclosure of $\partial_jz$ (BAND_THRESHOLD Lemma 3 (b)) and $b$ from the ball of Lemma 2.

**The second derivative.** Since $|w|^2=|W|^2$,
$$\partial_j^2|w|^2=2\,|\partial_jW|^2+2\,\mathrm{Re}\bigl(\overline W\,\partial_j^2W\bigr),\qquad \partial_jW=\sum_lu_la_l,\quad\partial_j^2W=\sum_lu_lb_l .$$
Working with $W$ rather than $w$ removes the factor $\zeta$, whose disc is as wide as the phase-angle box. That matters: on the node $x,y\in[0,0.125]$, $g\in[5.28,5.294]$, powers in $[0.75,1]^3\,\bar e$, the lower bound is about $-0.06$ with $\zeta$ kept and $0.29$ without it. (Working with $\hat h$ rather than $z$, so that $\gamma$ enters $a$ and $b$ only multiplied by a power, made little difference.)

## 3. The certificate (Theorem 1)

**Theorem 1.** For every $g\le5.294$, every $\theta,\varphi\in[0,\pi/2]$ and every $t$ in the export box $[0,e_{\rm one}^{\rm exp}]^3$ or the import box $[-e_{\rm one}^{\rm imp},0]^3$ at $k=3/220$, $\partial_j^2|w|^2(t)\ge1/4$ for $j=1,2,3$.

*Proof (computer-assisted).* The parameter box $P=[x_0,x_1]\times[y_0,y_1]\times[g_0,g_1]$, the discs for $\zeta$ and $\gamma$, the exact rational bound $\bar e(P)\ge e_{\rm one}$ and the power box $t=\pm\bar e(P)\,\tau$, $\tau\in[0,1]^3$, are those of [BAND_THRESHOLD §3](BAND_THRESHOLD.md#3-the-certificate-for-theorem-1), with $k=3/220$; $\bar e(P)\le q$ is checked at every node. At a node the checker encloses $z$ (BAND_THRESHOLD Lemma 3 (a), from the polydisc of radius $r$ given by Part A), then $\partial_jz$, $a$, $b$, $W$, $\partial_jW$ and $\partial_j^2W$ for $j=1,2,3$ (Lemmas 1–3), and a lower bound of $2|\partial_jW|^2+2\,\mathrm{Re}(\overline W\partial_j^2W)$ for each $j$. A node passes when all three bounds exceed $1/4$. Otherwise the checker splits the widest power range when 40 times its width (in hat units) exceeds the parameter box's spread $2\Delta x+2g_1\Delta y+\Delta g$ or the parameter box is narrower than $10^{-6}$, and otherwise splits the parameter of largest spread; a power range narrower than $10^{-6}$ that still fails is a failure of the certificate. There is no reduction to faces here, since convexity has to hold at every point.

The coupling slabs are BAND_THRESHOLD's twelve, from $[0,2]$ to $[5.293,5.294]$, with their ends rounded outward to doubles; slabs from $g=4.5$ up are split into four return-angle pieces to spread the work over the cores. Every node passes (checks B1, B2): 284,216 leaves for the export boxes and 58,382 for the import boxes, about 100 s on 4 cores, the slowest piece 35 s at $g\in[4.5,5]$. $\square$

**How sharp the certificate is.** On the small box $x,y\in[0,0.01]$, $g\in[5.29,5.294]$ of exports, where the floating-point minimum is about 1.12 (§5), the same code proves the bound 1.0 with 1,718 leaves (check B3) and gets stuck when asked for 1.15 (check B4). So it resolves the true minimum to within about 10% there. With the bound $1/4$ it also re-proves, by a different method, the convexity in HEAVY_PHASE_ORDER's Theorem 1 on R16's boxes for $g\le4.57$.

## 4. The corner reduction and where it stops

**Corollary 2 (corner reduction up to $5.294|a|$).** Let $g\le5.294$, $\theta,\varphi\in[0,\pi/2]$, $220\le s\le240$ V and $0<B\le1$ V. A box of powers inside the export box (or inside the import box) is feasible exactly when its vertices satisfy $N\le B$, and the export (import) limit is $\min(e_{\rm one},e_{\rm two})$.

*Proof.* By BAND_THRESHOLD's Lemma 1 the boxes for $s$ and $B$ lie inside those at $k=3/220$. By §1, at every point of them the only operating point with all voltages at least 200 V is $z(t)$, and it is in the band. So a box inside is feasible exactly when $|w(t)|\le k=3B/s$ at all its points. By Theorem 1, $|w|^2$ is convex along every segment parallel to an axis. Fixing two powers, the maximum of $|w|$ on such a segment is at one of its ends; repeating on a face and then on an edge, the maximum over the box is at a vertex. So the box is feasible exactly when its vertices satisfy $N\le B$. For the limit, $[0,L]^3$ with $L\le e_{\rm one}$ is feasible exactly when its vertices are; $w=0$ at $L(1,1,1)$, and by cyclic symmetry (BINDING_SETS Lemma 2) the one-phase vertices share one value of $|w|$ and the two-phase vertices another. So every $[0,L']^3$ with $L'\le L$ is feasible exactly when the one-phase and two-phase rays keep $|w|\le k$ up to $L$, and the largest such $L$ is $\min(e_{\rm one},e_{\rm two})$, as in HEAVY_PHASE_ORDER's Theorem 1. Imports are the same. $\square$

**Corollary 3 (the corner reduction fails at $5.295|a|$).** Take BAND_THRESHOLD's Theorem 2 line: $g=5.295$, $\tan(\theta/2)=0.0065$, $\tan(\varphi/2)=0.5317$, $s=240$ V, $B=1$ V and $\tau=0.013099946738<e_{\rm one}$. The cube $[0,\tau]^3$ lies inside the export box and every vertex ray of it keeps $N\le B$, so all eight vertices pass the neutral test. At the vertex $(\tau,\tau,0)$ the only operating point with all voltages at least 200 V has $260.000533726615\le|V_1|\le260.000533726619$ V. So no operating point at that vertex is in the band, the cube is infeasible, and the vertex test with the neutral bound accepts it. $\square$

At that line $|w|^2$ is still convex on the export box: the smallest $\partial_1^2|w|^2$ over a $7^3$ grid of $[0,e_{\rm one}]^3$ is 1.518 (check C4, floating point). What breaks the corner rule at $5.295|a|$ is the band at a vertex, not the shape of $|w|$.

**Threshold.** Corollaries 2 and 3 bracket the corner rule's threshold for same-sign boxes on symmetric lines between $5.294|a|$ and $5.295|a|$, the same bracket as BAND_THRESHOLD's voltage threshold. In floating point the crossing at Corollary 3's angles is at $g=5.2948458$ (BAND_THRESHOLD check D1).

## 5. Floating point: how much convexity is left

* **At $g=5.294$**, over a 15° grid of both angles and a $5^3$ grid of each box (check C3; by cyclic symmetry $j=1$ covers the other two on these grids), the smallest $\partial_1^2|w|^2$ is 1.1217 on the export box at 220 V and 1.1868 at 240 V, both at $\theta=\varphi=0$ and the triple vertex $e_{\rm one}(1,1,1)$, and 1.7030 and 1.7484 on the import boxes, at $\theta=45°$, $\varphi=90°$ and the pair vertex $-e_{\rm one}(0,1,1)$. A 10° grid gave the same minima to within 0.01.
* **Across the range**, the smallest export value on the 220 V box falls slowly: 1.221 at $g=4.57$, 1.162 at $g=5$ and 1.122 at $g=5.294$ (imports 1.766, 1.730 and 1.703).
* **Beyond the threshold**, convexity persists in floating point (see the table below), so above $5.295|a|$ the question is no longer convexity but whether the voltages are largest at a vertex.

| $g$ | 4.57 | 6 | 8 |
|---|---|---|---|
| smallest $\partial_1^2|w|^2$, export box, $k=3/220$ | 1.221 | 1.027 | 0.775 |
| smallest $\partial_1^2|w|^2$, import box, $k=3/220$ | 1.766 | 1.632 | 1.375 |

(15° angle grid, $5^3$ power grid, the branch through $u$ found by fixed-point iteration; above $5.294|a|$ that branch may leave the band, and at 6 and 8 its uniqueness is not checked.)

## 6. What changes in R16's conclusions

* For same-sign boxes on symmetric lines, R16's corner reduction and its export and import limits $\min(e_{\rm one},e_{\rm two})$ hold for every return coupling up to $5.294|a|$, not just $4.57|a|$. With BAND_THRESHOLD, the neutral bound alone sets R16's same-sign limits up to that ratio, and they are decided at the vertices.
* At $5.295|a|$ the corner rule fails, because the band binds at a vertex. So for same-sign boxes the corner rule stops exactly where the band starts to bind; convexity of $|w|^2$ is not the limiting property.
* For RETURN_XR's standard configurations nothing changes: they all have $g\le4.57$.
* Still open: the signed cube above $4.57|a|$ (SIGNED_HEAVY), single operating points between $4|a|$ and $5|a|$ (HEAVY_RETURN's domain), and whether above $5.295|a|$ a vertex test that also checks the voltages stays exact.

## 7. How this was checked

`python3 corner_threshold.py` (9/9, about 2.5 min on 4 cores; `--quick` stops at $g=5.2$; `CT_PROCS` sets the number of processes):

* **Part A, exact (1 check):** A1 RETURN_SPLIT's (L) and (U) at 220 V for every slab top; at $g=5.294$, $q=0.0148068$, $r=0.1095$, $\rho_u=0.3000$.
* **Part B, interval branch and bound (4 checks):** B1 the export boxes and B2 the import boxes for $g\le5.294$; B3 the bound 1.0 near the export minimum; B4 the same box gets stuck at 1.15.
* **Part C, floating point (4 checks):** C1 the second-derivative formula against central differences of $|w|^2$ (relative difference $2\cdot10^{-8}$); C2 the certified enclosure on a point box contains the floating value (width $2\cdot10^{-13}$); C3 the grid minima at $g=5.294$; C4 convexity on Corollary 3's line.

The enclosures of $z$ and $\partial_jz$ come from [band_threshold.py](band_threshold.py), and the disc arithmetic (midpoint-radius complex discs, every operation rounded outward) from [heavy_phase_order.py](heavy_phase_order.py). The table in §5 and the values at $g=4.57$ and 5 come from the checker's floating-point functions run outside the checker.

While writing this, two rounding details in band_threshold.py were tightened: the coupling slab ends are now rounded outward to doubles (5.294 is not a double, and the old top end was $4\cdot10^{-16}$ below it), and $1+3g_1$ is rounded up after each operation. BAND_THRESHOLD's checker gives the same 9/9 with the same leaf counts.

## 8. Limitations

* Same model limits as R16: a fully transposed symmetric line, one segment, no shunt elements, no reactive power, no other loads, one customer per phase.
* Theorem 1 is computer-assisted. Its correctness rests on the disc arithmetic, the enclosures of $z$, $\partial z$ and $\partial^2z$, and the branch-and-bound driver, none of which has been independently reviewed.
* Corollary 2 covers boxes inside R16's export and import boxes, which is where R16's limits are taken. Same-sign boxes that reach past $e_{\rm one}$ in some power are not covered; the signed cube above $4.57|a|$ is covered by [SIGNED_THRESHOLD](SIGNED_THRESHOLD.md).
* Between $5.294|a|$ and $5.295|a|$ nothing is proved; the floating-point crossing is 5.29485.

## Handoff

* **What changed:** new files CORNER_THRESHOLD.md (this note) and corner_threshold.py in projects/grid-envelopes/; band_threshold.py's slab ends and one rounding step (§7); R16's row and the Grid envelopes row in GLOBAL.md, the R16 paragraph of README.md, NEXT.md and the handoffs of BAND_THRESHOLD and HEAVY_PHASE_ORDER point here (16 December 2026).
* **How it was checked:** §7. Part A uses exact rational arithmetic; Theorem 1 uses outward-rounded floating-point interval arithmetic.
* **What remains uncertain:** an independent review of the certificate code (shared with BAND_THRESHOLD, HEAVY_PHASE_ORDER and SIGNED_HEAVY).
* **Next questions:** (1) the signed cube above $4.57|a|$ (answered by [SIGNED_THRESHOLD](SIGNED_THRESHOLD.md): a certified cube for the signed cap, then both certificates on it; the signed corner rule holds up to $5.912|a|$ and fails at $5.9122|a|$); (2) the threshold for single operating points with $N\le B$ in HEAVY_RETURN's domain, between $4|a|$ and $5|a|$; (3) whether above $5.295|a|$ the largest phase voltage over a same-sign box is at a vertex, so that a vertex test that also checks the voltages stays exact.
