# SIGNED_THRESHOLD: R16's signed corner rule holds up to 5.912 times the phase impedance

[Signed corner for heavy returns](SIGNED_HEAVY.md) · [Band threshold](BAND_THRESHOLD.md) · [Corner threshold](CORNER_THRESHOLD.md) · [Checker](signed_threshold.py)

16 December 2026 · AI-authored proof and a computer-assisted certificate (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used. Builds on [SIGNED_HEAVY](SIGNED_HEAVY.md) (Theorem 1 up to $4.57|a|$; RETURN_SPLIT's Theorem A′ on the signed cube), [BAND_THRESHOLD](BAND_THRESHOLD.md) (its enclosures and its voltage-band test with the reduction to faces), [CORNER_THRESHOLD](CORNER_THRESHOLD.md) (its convexity test), [RETURN_SPLIT](RETURN_SPLIT.md) (Theorem A′) and [SIGNED_RETURN](SIGNED_RETURN.md) (§2, the two classes of mixed vertices).

Status: Theorem 1 (the band and convexity on the signed cap cube up to $5.912|a|$) is **certified** by interval branch and bound with outward rounding over every phase angle, return angle, coupling ratio and power, on top of exact-rational location conditions. Corollary 2 (the signed corner rule up to $5.912|a|$) is **proved** from Theorem 1 and SIGNED_HEAVY. Theorem 2 (the rule fails at $5.9122|a|$) is **certified** by interval arithmetic at one rational parameter point. The crossing value and the grid values in §5 are floating point. Checker: [signed_threshold.py](signed_threshold.py) (standard library only, 11 checks, about 6 min on 4 cores).

This is a model result about one source, one transposed line segment and three single-phase prosumers, as in R16. It says nothing about deployed feeders, adoption or emissions.

## Claim

Notation as in [SIGNED_HEAVY](SIGNED_HEAVY.md#claim): a symmetric (transposed) line $V=su+aI+b\,\mathbf 1\mathbf 1^TI$ with phase angle $\theta=\arg a$ and return angle $\varphi=\arg b$ in $[0,\pi/2]$, coupling ratio $g=|b|/|a|$, $220\le s\le240$ V and $0<B\le1$ V. On R16's symmetric signed box $[-L,L]^3$ of per-phase powers, with $\tau=|a|L/s^2$, $G(\tau)$ is $|w|$ at the vertex with one export and two imports (EII) and $G(-\tau)$ at the vertex with two exports and one import (EEI). R16's **signed limit** $\tau^*$ is the largest $\tau$ such that $\max(G(\sigma),G(-\sigma))\le k=3B/s$ for every $\sigma\le\tau$ (scan the vertex test upward until it first fails). A box of powers is **feasible** when at every point of it there is an operating point in the voltage band $[200,260]$ V with neutral voltage $N\le B$.

1. **Band and convexity up to $g=5.912$ (Theorem 1, certified).** For every line with $4.5\le g\le5.912$, every $\theta,\varphi\in[0,\pi/2]$, $220\le s\le240$ V and $0<B\le1$ V, the signed limit satisfies $\tau^*<0.0075$, and at every point of the cube $[-\tau^*,\tau^*]^3$ there is exactly one operating point whose phase voltages are all at least 200 V, all its phase voltages lie strictly between 200 and 260 V, and $\partial^2|w|^2/\partial t_j^2>1/2$ for $j=1,2,3$ (hat units).
2. **The signed corner rule holds up to $g=5.912$ (Corollary 2, proved).** With SIGNED_HEAVY's Theorem 1 for $g\le4.57$: for every line with $g\le5.912$, every $s$ and every $B$, a box of powers inside $[-\tau^*,\tau^*]^3$ is feasible exactly when its vertices pass the neutral test, and $[-\tau^*,\tau^*]^3$ is the largest feasible symmetric signed box. So R16's signed limit is exact, and it is decided at two vertices. This extends SIGNED_HEAVY's Theorem 1 from $4.57|a|$ to $5.912|a|$.
3. **It fails at $g=5.9122$ (Theorem 2 and Corollary 3, certified).** Take resistive phases and a resistive return ($\theta=\varphi=0$), $g=5.9122$, $s=220$ V, $B=1$ V and $\tau=0.006543182795$, just below the floating signed limit 0.006543182895. All eight vertices of $[-\tau,\tau]^3$ pass the neutral test ($G(\tau)$ and $G(-\tau)$ are below $k$), but at the vertex $\tau(1,-1,1)$ no operating point has all its phase voltages at least 200 V: the one near the no-load point has $|V_2|\in[199.999738011347,\,199.999738011349]$ V on the importing phase. R16's upward scan reaches this $\tau$ ($G(\sigma)$ and $G(-\sigma)$ stay below $k$ for every $\sigma\le\tau$), so the cube it reports as feasible contains that vertex: R16's signed limit is too large there.
4. **Threshold.** Over all angles, all $s\in[220,240]$ V and all $B\le1$ V, the signed corner rule holds up to $5.912|a|$ and fails at $5.9122|a|$; in floating point the band first binds on the signed limit's cube at $g=5.912119$ (§5). It binds on its lower side, at 220 V, on the importing phase of a two-export vertex, for resistive phases and return. The upper side is far away there (highest voltage at 240 V about 259.60 V at $g=5.91$, floating point).
5. **Same-sign and signed thresholds differ.** For same-sign boxes the corner rule stops between $5.294|a|$ and $5.295|a|$, on the upper side of the band at 240 V ([BAND_THRESHOLD](BAND_THRESHOLD.md), [CORNER_THRESHOLD](CORNER_THRESHOLD.md)). The signed limit is about half the one-phase limit ($G(\tau)\approx2\tau$, while one export alone gives $|w|\approx\tau$), so the band reaches the signed cube later. Between $5.295|a|$ and $5.912|a|$, R16's signed rule still holds and its same-sign rule does not.

For real lines this changes nothing that was in doubt: every standard configuration in [RETURN_XR](RETURN_XR.md) has $g\le4.57$, where SIGNED_HEAVY already proved the signed corner rule. What it settles is where that rule stops on transposed lines, and why.

## 1. Model and notation

Hat units as in [SIGNED_HEAVY §1](SIGNED_HEAVY.md#1-model-and-notation): $z=V/s=u+\hat Z\hat h$ with $\hat h_l=t_l/\overline{z_l}$, $t_l=|a|P_l/s^2$ (export positive), $u=(1,\omega^2,\omega)$, $\hat Z=\zeta I+\gamma\mathbf 1\mathbf 1^T$, $\zeta=e^{i\theta}$, $\gamma=g\,e^{i\varphi}$, and $w=u^Tz=\zeta W$ with $W=\sum_lu_l\hat h_l$, so $|w|=|W|$. The neutral test is $|w|\le k=3B/s$ and the band is $200/s\le|z_l|\le260/s$. Write $v=(1,-1,-1)$, so $G(\tau)=|w(\tau v)|$, and $M(\tau)=\max(G(\tau),G(-\tau))$. Write $x=\tan(\theta/2)$ and $y=\tan(\varphi/2)$, both in $[0,1]$.

## 2. Reductions (proved)

**Lemma 1 (one voltage interval at a time).** For $s\in[s_1,s_2]$ and $B\le1$ V, $k\le k_1=3/s_1$ and the band $[200/s,260/s]$ contains $[200/s_1,260/s_2]$. So a bound on the signed limit proved at $k_1$ holds for every $s$ and $B$ in the interval, and it suffices to prove $200/s_1<|z_l|<260/s_2$. The intervals are BAND_THRESHOLD's, with endpoints 220, 230, 236, 238.5, 239.5, 239.9, 239.99 and 240 V.

**Lemma 2 (location and uniqueness).** By [SIGNED_HEAVY §2](SIGNED_HEAVY.md#2-corner-reduction-on-the-signed-cube-theorem-1), RETURN_SPLIT's Theorem A′ holds word for word on the cube $[-q,q]^3$, with $\lambda_T(u)=2q$ in condition (L). Take $q=0.0075$ and $b=g_1$ (any upper bound on $|\gamma|$). Then (L) at every point of the cube there is a root with $|z_l-u_l|\le r$, and (U) any root whose phase voltages are all at least 200 V ($s\le240$) is that root. The worst slab top, $g_1=5.912$, has $r=0.1089$, $\rho_u=0.1686$ and contraction ratio $Mq/(1-\rho_u)^2=0.2033$ with $M=1+3g_1$ (check A1, exact rationals). Call this root $z(t)$.

**Lemma 3 (a cube that contains the signed limit).** Let $P$ be a set of lines, $s_1\le s\le s_2$, $B\le1$ V, and $0<L\le0.0075$. Suppose that for every line in $P$, $z(t)$ is in the band at every point of $[-L,L]^3$, and $|w(z(Lv))|>k_1$ or $|w(z(-Lv))|>k_1$. Then for every line in $P$, $\tau^*<L$.

*Proof.* By Lemma 2 and the band, $z(t)$ is the operating point at every point of $[-L,L]^3$, so $G(\pm L)=|w(z(\pm Lv))|$, and $M(L)>k_1\ge k$. By the definition of $\tau^*$, $\tau^*<L$. $\square$

The band test and the convexity test certify their own cubes, $[-L_b,L_b]^3$ and $[-L_c,L_c]^3$; Lemma 3 applies to the first. The cap cube also lies in the second: if $L_c\le L_b$, then $z(L_cv)$ is the operating point and $M(L_c)>k$, so $\tau^*<L_c$; otherwise $\tau^*<L_b<L_c$.

**Lemma 4 (corner reduction on the cap cube).** Suppose that $\tau^*<L$, that at every point of $[-L,L]^3$ the root $z(t)$ is the only operating point in the band, and that $|w|^2$ is convex along every segment parallel to an axis inside $[-\tau^*,\tau^*]^3$. Then a box inside $[-\tau^*,\tau^*]^3$ is feasible exactly when its vertices pass the neutral test, and $[-\tau^*,\tau^*]^3$ is the largest feasible symmetric signed box.

*Proof.* As in [CORNER_THRESHOLD Corollary 2](CORNER_THRESHOLD.md#4-the-corner-reduction-and-where-it-stops): convexity along each axis puts the largest $|w|$ over a box at a vertex, so a box inside the cap cube is feasible exactly when its vertices pass. On $[-\sigma,\sigma]^3$, $w=0$ at $\pm\sigma(1,1,1)$ (the operating point there is a multiple of $u$), and the cyclic relabeling of the phases makes the other six vertices two classes, with $|w|=G(\sigma)$ and $|w|=G(-\sigma)$ ([SIGNED_RETURN §2](SIGNED_RETURN.md)). So $[-\tau^*,\tau^*]^3$ is feasible. If $\sigma>\tau^*$, the definition of $\tau^*$ gives $\sigma'\in(\tau^*,\min(\sigma,L)]$ with $M(\sigma')>k$, and $\pm\sigma'v$ lies in $[-\sigma,\sigma]^3\cap[-L,L]^3$, where the only operating point in the band has $N>B$. So no larger symmetric box is feasible. $\square$

## 3. The certificate (Theorem 1)

**Theorem 1.** For every line with $4.5\le g\le5.912$ and $\theta,\varphi\in[0,\pi/2]$, every $s\in[220,240]$ V and every $B\in(0,1]$ V: $\tau^*<0.0075$, and at every $t\in[-\tau^*,\tau^*]^3$ the root $z(t)$ is the only operating point with all phase voltages at least 200 V, its voltages lie strictly between 200 and 260 V, and $\partial_j^2|w|^2(t)>1/2$ for $j=1,2,3$.

*Proof (computer-assisted).* The parameter box $P=[x_0,x_1]\times[y_0,y_1]\times[g_0,g_1]$ and its discs for $\zeta$ and $\gamma$ are those of [BAND_THRESHOLD §3](BAND_THRESHOLD.md#3-the-certificate-for-theorem-1). For each voltage interval (band) or for $k_1=3/220$ (convexity), and each parameter box, the checker does three things.

* **A cube bound.** It finds the floating signed limit $c$ at the centre of $P$ (secant iteration on $M(\tau)=k_1$) and tries $L=c+a\,(2\Delta x+2g_1\Delta y+\Delta g)$ for $a=10^{-4},3\cdot10^{-4},10^{-3},3\cdot10^{-3}$, rounded up, never above $0.0075$ and never above the bound already accepted for a larger box containing $P$. It accepts the first $L$ for which the disc enclosure of $z(Lv)$ (or of $z(-Lv)$) over all of $P$, started from the polydisc of radius $r$ of Lemma 2, gives $|W|>k_1$ after outward rounding. If none passes, $P$ is split.
* **The test on the whole cube.** With $t=L\,\tau$, $\tau\in[-1,1]^3$, it runs BAND_THRESHOLD's band test (enclosure of $z$, then reduction to faces wherever $\partial_j|z_i|$ has one sign) or CORNER_THRESHOLD's convexity test (enclosures of $W$, $\partial_jW$ and $\partial_j^2W$, and a lower bound of $2|\partial_jW|^2+2\,\mathrm{Re}(\overline W\partial_j^2W)$ above $1/2$), splitting $\tau$ where those tests ask.
* **Restart on refinement.** If any power node asks for a smaller parameter box, $P$ is split and both halves start over on their whole cube with their own $L$. So every accepted pair $(P,L)$ has been checked on all of $L\,[-1,1]^3$. (Keeping finished power pieces across a change of $L$ would mix cubes of two sizes, which need not cover either.)

Every parameter box is accepted (checks B1, B2). The band, over seven voltage intervals and 13 coupling slabs from $[4.5,5]$ to $[5.9115,5.912]$ (ends rounded outward to doubles), needs 168,824 parameter boxes and 303,218 power leaves; the slowest piece takes about 330 s at 220–230 V, $g\in[5.9115,5.912]$, near $\theta=\varphi=0$. Convexity needs 30,556 parameter boxes and 356,539 leaves. Lemma 3 (with the remark after it) puts $[-\tau^*,\tau^*]^3$ inside both certified cubes of every line. $\square$

**How sharp the certificate is.** On the box $x,y\in[0,0.002]$, $g\in[5.9123,5.9125]$, just above the floating crossing, the band test gets stuck at once at 220–230 V (check B3): the lowest voltage there is below 200 V.

## 4. The signed corner rule and where it stops

**Corollary 2 (the signed corner rule up to $5.912|a|$).** For every line with $g\le5.912$, $\theta,\varphi\in[0,\pi/2]$, $220\le s\le240$ V and $0<B\le1$ V, a box inside $[-\tau^*,\tau^*]^3$ is feasible exactly when its vertices pass the neutral test, and $[-\tau^*,\tau^*]^3$ is the largest feasible symmetric signed box.

*Proof.* For $g\le4.57$, [SIGNED_HEAVY](SIGNED_HEAVY.md)'s Theorem 1 gives the band, uniqueness and convexity on its cube $[-q,q]^3$, and its Lemma 2 gives $M(q)>k$, so $\tau^*<q$; Lemma 4 applies with $L=q$. For $4.5\le g\le5.912$, Theorem 1 and Lemma 3 give $\tau^*<L_b$, uniqueness on $[-L_b,L_b]^3$ and convexity on the cap cube, and Lemma 4 applies with $L=L_b$. $\square$

**Theorem 2 (a line at $5.9122|a|$).** Take $\theta=\varphi=0$, so $\zeta=1$ and $\gamma=g=5.9122$ are real, $s=220$ V, $B=1$ V, $k=3/220$, and the double $\tau=0.006543182795$, $10^{-10}$ below the floating signed limit 0.006543182895. Then:

* (L) and (U) hold on the cube $[-0.0075,0.0075]^3$ at $g=5.9122$, with $r=0.1089$ and $\rho_u=0.1686$ (check C1).
* The disc enclosures at the point give $G(\tau)\le 0.013636363419$ and $G(-\tau)\le 0.012661690470$, both below $k=0.013636363636$ (check C2). At $\pm\tau(1,1,1)$, $w=0$. So all eight vertices of $[-\tau,\tau]^3$ pass the neutral test.
* At the vertex $\tau(1,-1,1)$ (exports on phases 1 and 3, import on phase 2), $z(t)$ has $199.999738011347\le|V_2|\le 199.999738011349$ V, and the exporting phases are at 231.1328 and 231.1328 V (check C3).
* R16's scan reaches $\tau$. For $c=\pm v$ and $\sigma\ge0$, $W(\sigma c)=\sigma S(\sigma)$ with $S=\sum_lu_lc_l/\overline{z_l}$. On each of 26 pieces $[\sigma_0,\sigma_1]$ of $[0,\tau]$ (both classes together), the disc enclosure of $z$ over the box spanned by the piece gives $\sigma_1\max|S|\le k$, so $G(\sigma)\le k$ and $G(-\sigma)\le k$ for every $\sigma\in[0,\tau]$ (check C4, smallest margin $8.5\cdot10^{-11}$). So $\tau^*\ge\tau$. The same test fails at once $10^{-9}$ above the floating signed limit.

By Lemma 2 (U), every operating point at that vertex whose voltages are all at least 200 V equals $z(t)$, which has $|V_2|<200$ V. So no operating point there is in the band. $\square$

**Corollary 3 (the rule fails at $5.9122|a|$).** On Theorem 2's line, R16's signed vertex test with the neutral bound alone accepts $[-\tau,\tau]^3$, but the box is infeasible. Since $\tau^*\ge\tau$, the cube $[-\tau^*,\tau^*]^3$ that R16 reports as the largest feasible symmetric signed box contains the vertex $\tau(1,-1,1)$ and is infeasible too. So R16's signed limit is not exact there.

**Threshold.** Corollaries 2 and 3 bracket the signed corner rule's threshold on symmetric lines between $5.912|a|$ and $5.9122|a|$. In floating point the band first reaches the cap cube at $g=5.912119$ (§5).

## 5. Floating point

* **The crossing.** At $\theta=\varphi=0$ and 220 V, with the signed limit at $B=1$ V, the lowest phase voltage on the cap cube falls to 200 V at $g=5.912119$ (bisection, check D1). The lowest value is at a vertex: grids of $3^3$ and $7^3$ points of the cube give the same 200.000000000 V.
* **The angles.** Near the corner of the angle square the lowest voltage grows quadratically: at the crossing, 200.00006 V at $\theta=0.5°$ and 200.00024 V at $\theta=1°$ (with $\varphi=0$), 200.00067 V at $\varphi=0.5°$ and 200.00269 V at $\varphi=1°$ (with $\theta=0$). These are floating-point values computed outside the checker; check D2 confirms the minimum at $\theta=\varphi=0$ on a grid of 0, 0.5° and 2°.
* **The rest of the band.** At $g=5.91$, over a 15° grid of both angles, the lowest voltage at 220 V is 200.0069 V (at $\theta=\varphi=0$) and the highest at 240 V is 259.60 V (at $\theta=0$, $\varphi=60°$); a 5° grid gave 259.26 V at $g=5.8$ and 259.89 V at $g=6$, so, extrapolating linearly from those two values, the upper side would bind only near $6.03|a|$ (check D3 covers the 15° grid at $g=5.91$ only).
* **Convexity.** At $g=5.91$ the smallest $\partial_1^2|w|^2$ over the same angle grid and a $5^3$ grid of the 220 V cap cube is 1.5278, at $\theta=\varphi=0$ and the vertex $\tau^*(1,1,1)$ (check D3), far above the certified 1/2.
* **The cap.** At the threshold the signed limit at 220 V is $\tau^*=0.006543$ at $\theta=\varphi=0$ and at most 0.00672 over the angles (return angle near 60°), well inside SIGNED_HEAVY's cube half-width 0.0075.

Which of the two mixed classes sets the signed limit is not part of these statements: [SIGNED_HEAVY](SIGNED_HEAVY.md)'s Theorem 5 (one export with two imports binds) is proved only up to $4.57|a|$.

## 6. What changes in R16's conclusions

* For the symmetric signed box on symmetric lines, R16's signed limit is exact, and decided at two vertices, for every return coupling up to $5.912|a|$, not just $4.57|a|$.
* At $5.9122|a|$ it fails, because the band binds at a vertex; convexity still has a wide margin there. As for same-sign boxes, the corner rule stops where the band starts to bind.
* R16's three patterns (exports, imports, and the signed box) are now settled on transposed lines in this sense: all of them up to $5.294|a|$ and the signed box alone up to $5.912|a|$. Beyond that, each rule has one certified line where it fails: the same-sign rule at $5.295|a|$, the signed rule at $5.9122|a|$.
* For RETURN_XR's standard configurations nothing changes: they all have $g\le4.57$.

## 7. How this was checked

`python3 signed_threshold.py` (11 checks, about 6 min on 4 cores; `--quick` stops at $g=5.5$ and skips check B3; `ST_PROCS` sets the number of processes):

* **Part A, exact (1 check):** A1 RETURN_SPLIT's (L) and (U) on the cube $[-0.0075,0.0075]^3$ for every slab top.
* **Part B, interval branch and bound (3 checks):** B1 the band and B2 convexity on the certified cubes for $4.5\le g\le5.912$; B3 the band test gets stuck just above the crossing.
* **Part C, interval arithmetic on one line (4 checks):** C1 (L) and (U) at $g=5.9122$; C2 both mixed vertex classes pass the neutral test; C3 the importing phase is below 200 V; C4 R16's scan reaches the box.
* **Part D, floating point (3 checks):** D1 the crossing and the interior grid; D2 the angle neighbourhood of the corner; D3 the 15° grid at $g=5.91$.

The enclosures of $z$, $\partial z$ and the band test come from [band_threshold.py](band_threshold.py), the convexity test from [corner_threshold.py](corner_threshold.py), condition (L) on the cube from [signed_heavy.py](signed_heavy.py), and the disc arithmetic from [heavy_phase_order.py](heavy_phase_order.py). The band and convexity tests of band_threshold.py and corner_threshold.py now take the scale of the power box as an optional argument; without it they behave as before, and both checkers still pass 9/9 with the same leaf counts as before (313,386 and 12,345 band leaves; 284,216 and 58,382 convexity leaves).

## 8. Limitations

* Same model limits as R16: a fully transposed symmetric line, one segment, no shunt elements, no reactive power, no other loads, one customer per phase.
* Theorem 1 is computer-assisted. Its correctness rests on the disc arithmetic, the enclosures, the cube bound and the branch-and-bound driver, none of which has been independently reviewed.
* Corollary 2 is about boxes inside the cap cube $[-\tau^*,\tau^*]^3$, which is where R16's signed limit is taken; asymmetric signed boxes that reach past it are not covered.
* Which mixed class sets the signed limit above $4.57|a|$ is not proved (§5).
* Between $5.912|a|$ and $5.9122|a|$ nothing is proved; the floating-point crossing is 5.912119.

## Handoff

* **What changed:** new files SIGNED_THRESHOLD.md (this note) and signed_threshold.py in projects/grid-envelopes/; an optional scale argument in the band test of band_threshold.py and the convexity test of corner_threshold.py; R16's row and the Grid envelopes row in GLOBAL.md, the R16 paragraph of README.md, NEXT.md and the handoffs of SIGNED_HEAVY and CORNER_THRESHOLD point here (16 December 2026).
* **How it was checked:** §7. Part A uses exact rational arithmetic; Parts B and C use outward-rounded floating-point interval arithmetic.
* **What remains uncertain:** an independent review of the certificate code (shared with BAND_THRESHOLD, CORNER_THRESHOLD, HEAVY_PHASE_ORDER and SIGNED_HEAVY).
* **Next questions:** (1) SIGNED_HEAVY's Theorem 5 (which mixed class binds) above $4.57|a|$; (2) the threshold for single operating points with $N\le B$ in HEAVY_RETURN's domain, between $4|a|$ and $5|a|$; (3) whether above the two thresholds the extreme phase voltages over a box are at its vertices, so that a vertex test that also checks the voltages stays exact.
