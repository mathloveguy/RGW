# FIRST_ORDER_WINDOW: below a certified neutral bound, the most sensitive phases bind

[Binding sets](BINDING_SETS.md) · [First-order rule in both directions](FIRST_ORDER_BOTH.md) · [Return split](RETURN_SPLIT.md) · [Corner reduction for untransposed lines](UNTRANSPOSED_CORNERS.md) · [Checker](first_order_window.py)

16 December 2026 · AI-authored proofs and model evaluation (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used.

Status: Lemma 1, Proposition 2, Theorem 3 and Corollary 4 are proved in §1–§3. Theorem 3's hypotheses are **certified** in rational interval arithmetic on all 56,640 untransposed line-directions of UNTRANSPOSED's grid at 220, 230 and 240 V, and wherever its window ends below 1 V the binding set at $B=1$ V is certified with BINDING_SETS's Lemma 1 (§4). The surveys of §5 are floating point and labelled as such. Checker: [first_order_window.py](first_order_window.py), which uses [return_split.py](return_split.py) and [binding_sets.py](binding_sets.py) from the same folder (standard library only, about 25 s for Parts A–C, 9/9 checks; `--grid` certifies the whole grid at the three voltages in about 87 min on one core and can run in shards (four shards took about 22 min each)).

This is a model result about one line segment with one single-phase prosumer per phase, as in R16 and [UNTRANSPOSED](UNTRANSPOSED.md). It says nothing about deployed feeders, adoption or emissions.

## Claim

1. **Source voltage and neutral bound are one parameter (Lemma 1).** Wherever RETURN_SPLIT's Theorem A′ holds, the phases that bind depend on the source voltage $s$ and the bound $B$ only through $k=3B/s$: 220 V at $B=1$ V is 230 V at $B\approx1.045$ V, and 240 V at 1 V is 230 V at about 0.958 V.
2. **A certified window for the first-order rule (Theorem 3).** If the set $S^*$ with the largest first-order sensitivity $|c_S|$ beats every other set by a gap $G_T(\lambda)$ that involves $c_S$, the second derivative $w_{2,S}$ and a certified third-order bound $D_S$ together, then $S^*$ alone binds for every bound below an explicit $B_0$. The gap can only hold for the largest $|c_S|$, so below the smaller of the export and import windows both directions bind the same set.
3. **The rule is exact for small bounds (Corollary 4).** On every line with a unique largest $|c_S|$ (and every $v_j\ne0$) the window is nonempty at every source voltage from 220 to 240 V and in both directions. Every failure of the rule, BINDING_SETS's 1,263 on the grid and FIRST_ORDER_BOTH's racks off it, is an effect of a finite bound.
4. **The whole grid at 220, 230 and 240 V, certified (§4).** The window is certified on all 56,640 line-directions at each voltage, and covers every $B\le1$ V on 50,322, 51,192 and 51,798 of them. Elsewhere the binding set at $B=1$ V is certified with BINDING_SETS's Lemma 1, so it is now certified at all three voltages. The rule fails at $B=1$ V on 1,320, 1,263 and 1,185 line-directions, always in exactly one direction; at 230 V these are exactly BINDING_SETS's 1,263.
5. **Changing the source voltage changes the binding set only at near-ties.** The certified set at $B=1$ V differs between 220 and 240 V on 135 line-directions (57 between 220 and 230 V, 78 between 230 and 240 V). On each, using the other voltage's set overstates the limit by at most 0.22% (floating point).

The window can be very narrow where two sets almost tie: its smallest end is 0.0009 V, on a rack whose top two $|c_S|$ differ by 0.00028%, and there the binding set does change at about 0.0012 V (floating point).

## 1. What the source voltage and the neutral bound change

Model and notation are those of [UNTRANSPOSED_CORNERS §1](UNTRANSPOSED_CORNERS.md#1-model) and [RETURN_SPLIT §2](RETURN_SPLIT.md#2-theorem-a): hat units $z=u+\hat Z\hat h$, $\hat h_i=t_i/\overline{z_i}$, $w=v^T\hat h$ with $v=\hat Z^Tu$, $c_j=u_jv_j$, $c_S=\sum_{j\in S}c_j$, $N=s|w|/3\le B$, $k=3B/s$. For a phase set $S$ and $\sigma=\pm1$ write $w_S(\lambda)=w(\sigma\lambda\mathbf 1_S)$ along the vertex ray, and $e_S(k)$ for the vertex-ray limit, the largest $\lambda$ with $|w_S|\le k$ on all of $[0,\lambda]$. A set $S$ *binds* if the vertex $E^*\sigma\mathbf 1_S$ of the limit box has $N=B$; it binds *alone* if that vertex is the only point of the box with $N=B$.

**Lemma 1.** The hat-unit operating point, and so $w_S(\lambda)$ and $e_S(k)$, do not involve $s$ or $B$. If Theorem A′ holds at source voltage $s$ on $T_\sigma(q)$ with $q\ge E^*$, then $E^*=\min_Se_S(k)$ and the binding sets are the minimizers, so they depend on $(B,s)$ only through $k=3B/s$.

*Proof.* $s$ enters the hat-unit model only through the voltage band $200/s\le|z_i|\le260/s$, and $B$ only through $k$. Theorem A′ (a) says the band never binds on $T_\sigma(q)$, and its corollary gives $E^*=\min_Se_S(k)$. $\square$

So, wherever Theorem A′ holds at both voltages, the binding set at 220 V and $B=1$ V is the one at 230 V and $B=230/220\approx1.045$ V, and the one at 240 V is the one at 230 V and $B\approx0.958$ V. Changing the source voltage and changing the neutral bound are the same question.

## 2. Taylor bounds under Theorem A′

**Proposition 2.** Suppose Theorem A′ holds on $T_\sigma(\Lambda)$ at some $s$, and let $r$ be the radius of its location condition (L), $d=1/(1-r)$. Let $a_{il}=|\hat Z_{il}|$ and let $X,H_2,H_3$ satisfy the inequalities of [UNTRANSPOSED_CORNERS Proposition B(b)](UNTRANSPOSED_CORNERS.md#3-two-sided-vertex-ray-limits) with this $d$ and $q=\Lambda$, and $D_S=\sum_{l\in S}|v_l|H_{3,l}$. Then on $[0,\Lambda]$
$$F^-_S(\lambda)\le|w_S(\lambda)|\le F^+_S(\lambda),\qquad F^\pm_S(\lambda)=\lambda\bigl|\sigma c_S+\tfrac12\lambda w_{2,S}\bigr|\pm\tfrac16\lambda^3D_S ,$$
with $w_{2,S}$ the second derivative of Proposition B(a).

*Proof.* Proposition B(b) uses Theorem A only for two facts on the ray: the root is smooth in $\lambda$, and $|p_l|=1/|z_l|\le d$. Theorem A′ gives both on $T_\sigma(\Lambda)$, which contains the segment $\{\sigma\lambda\mathbf 1_S:0\le\lambda\le\Lambda\}$: (a) and (b) give the smooth acceptable root, and (L) gives $|z_l-u_l|\le r$. The factor $q$ in Proposition B(b) bounds $\lambda$, so $q=\Lambda$. Taylor's formula with integral remainder and $w_S(0)=0$, $w_S'(0)=\sigma c_S$, $w_S''(0)=w_{2,S}$ give $|w_S(\lambda)-\lambda\sigma c_S-\lambda^2w_{2,S}/2|\le\lambda^3D_S/6$, and the two bounds are the triangle inequality. $\square$

## 3. The window

**Theorem 3.** Suppose Theorem A′ holds on $T_\sigma(\Lambda)$ at source voltage $s$, take $D_S$ from Proposition 2, and let $S^*$ be a phase set and $0<\lambda_k\le\Lambda$ such that for every $T\ne S^*$
$$G_T(\lambda)=\bigl|\sigma c_{S^*}+\tfrac12\lambda w_{2,S^*}\bigr|-\bigl|\sigma c_T+\tfrac12\lambda w_{2,T}\bigr|-\tfrac16\lambda^2(D_{S^*}+D_T)>0\qquad\text{for all }\lambda\in(0,\lambda_k].$$
Put $k_0=F^-_{S^*}(\lambda_k)$ and $B_0=sk_0/3$. Then for every neutral bound $0<B<B_0$ at this $s$, $E^*=e_{S^*}<\lambda_k$ and $S^*$ binds alone.

*Proof.* Fix $k=3B/s<k_0$. By Proposition 2, $|w_{S^*}(\lambda_k)|\ge F^-_{S^*}(\lambda_k)=k_0>k$, so $e=e_{S^*}(k)<\lambda_k$, and $|w_{S^*}|\le k$ on $[0,e]$ with $|w_{S^*}(e)|=k$. For $T\ne S^*$ and $\lambda\in(0,e]$, the identity $F^-_{S^*}-F^+_T=\lambda G_T$ and Proposition 2 give
$$|w_T(\lambda)|\le F^+_T(\lambda)=F^-_{S^*}(\lambda)-\lambda G_T(\lambda)<F^-_{S^*}(\lambda)\le|w_{S^*}(\lambda)|\le k .$$
With $w_T(0)=0$, $|w_T|<k$ on the compact interval $[0,e]$, hence on $[0,e+\delta]$ for some $\delta>0$, so $e_T>e$. So $\min_Se_S=e\le\Lambda$, and the corollary of Theorem A′ gives $E^*=e$. At $E^*$ every vertex $E^*\sigma\mathbf 1_T$ with $T\ne S^*$ has $N<B$ and the vertex $0$ has $N=0$; strict convexity of $N^2$ in each coordinate puts every maximum of $N$ on the box at a vertex ([BINDING_SETS Lemma 1](BINDING_SETS.md#1-lemma-1-the-short-piece-of-a-vertex-ray)), so $E^*\sigma\mathbf 1_{S^*}$ is the only point with $N=B$. $\square$

The gap condition can only hold if $|c_{S^*}|>|c_T|$ for every $T\ne S^*$ (take $\lambda\to0$), so $S^*$ is the first-order rule's set, and it is the same set for exports and imports. Below $\min(B_0^+,B_0^-)$ exports and imports therefore bind the same phases. $G_T$ involves $c_S$, $w_{2,S}$ and $D_S$ together: the second-order term enters with its phase, not only through $\operatorname{Re}(\bar c_Sw_2)$, and the third-order term only through the explicit $D_S$.

**Corollary 4 (the rule is exact for small bounds).** If every $v_j\ne0$ and one phase set has the strictly largest $|c_S|$, then for each $s\in[220,240]$ V and each direction there is $B_0>0$ such that this set binds alone for every $B<B_0$.

*Proof.* As $q\to0$, Theorem A's hypotheses hold: (i) with $r=2qA$ for small $q$, (ii) and (iii) because $Mq\to0$, and (iv) because $\ell_j\to|v_j|>0$ while $W_b\to0$ and $U_j$ stays bounded. Theorem A is the case $\beta=0$ with one box of Theorem A′ up to a componentwise sharpening ([RETURN_SPLIT §2](RETURN_SPLIT.md#2-theorem-a), remarks); in any case it supplies exactly what Proposition 2 and Theorem 3 use: the corner reduction, a smooth acceptable root and $|z_l-u_l|\le r$. Each $G_T$ is continuous with $G_T(0)=|c_{S^*}|-|c_T|>0$, so it is positive on some $(0,\lambda_k]$, and $F^-_{S^*}(\lambda_k)=\lambda_k|c_{S^*}|+O(\lambda_k^2)>0$ for small $\lambda_k$. $\square$

So UNTRANSPOSED's first-order rule is right in the limit of small neutral bounds on every line with a unique largest $|c_S|$, for exports and imports alike. Every failure of it, BINDING_SETS's 1,263 on the grid and FIRST_ORDER_BOTH's double failures off it, is an effect of a finite bound, and Theorem 3 says how small the bound must be.

## 4. The whole grid, certified

`first_order_window.py --grid` takes, for each of UNTRANSPOSED's 28,320 lines, each direction and each $s\in\{220,230,240\}$ V, a box $T_\sigma(\Lambda)$ with $\Lambda$ just above the floating-point limit at $B=1$ V (1.02, 1.005 or 1.0001 times it), certifies Theorem A′ on it with RETURN_SPLIT's checker, builds $D_S$ for all seven sets, and certifies the gap condition of Theorem 3 on $(0,\lambda_k]$ by interval bisection. Where the certified $B_0$ is at most 1 V it also runs BINDING_SETS's certificate for the binding set at $B=1$ V. Every certificate passed.

| Source voltage | Windows certified | Window covers every $B\le1$ V | Window ends below 1 V, rule's set still binds at 1 V | Rule fails at 1 V (exports + imports) | Lines with the same set for exports and imports at 1 V |
|---|---|---|---|---|---|
| 220 V | 56,640 / 56,640 | 50,322 | 4,998 | 1,320 (699 + 621) | 27,000 |
| 230 V | 56,640 / 56,640 | 51,192 | 4,185 | 1,263 (657 + 606) | 27,057 |
| 240 V | 56,640 / 56,640 | 51,798 | 3,657 | 1,185 (615 + 570) | 27,135 |

The 230 V row reproduces BINDING_SETS: the rule fails on the same 1,263 line-directions. Failures fall and windows widen as $s$ rises because $k=3B/s$ falls (Lemma 1). $B_0$ is capped near 1.02 V by the choice of $\Lambda$; its 1%, 5% and 10% quantiles are 0.275, 0.692 and 0.985 V at 220 V, 0.288, 0.729 and 1.002 V at 230 V, and 0.303, 0.767 and 1.007 V at 240 V. The smallest is 0.00092, 0.00096 and 0.00101 V, all on grid line 8254's imports (Al 25/25 mm² vertical rack, neutral earthed along the line at 10,000 Ωm, 50 Hz), where the window's set is phase 1 and phases 1 and 3 bind at 1 V.

By line type at 230 V (line-directions are twice the lines):

| Line type | Earthing | Lines | Window covers every $B\le1$ V | Rule fails at 1 V | Set at 1 V differs between 220 and 240 V |
|---|---|---|---|---|---|
| four-core cable | source only | 1,296 | 1,614 | 114 | 6 |
| four-core cable | along the line | 5,184 | 9,474 | 66 | 6 |
| aerial bundle | source only | 336 | 540 | 6 | 0 |
| aerial bundle | along the line | 1,344 | 2,658 | 0 | 0 |
| vertical rack | source only | 2,688 | 5,118 | 48 | 6 |
| vertical rack | along the line | 10,752 | 19,944 | 411 | 33 |
| square open wire | source only | 1,344 | 1,950 | 408 | 48 |
| square open wire | along the line | 5,376 | 9,894 | 210 | 36 |

Each of the 135 line-directions whose set differs between 220 and 240 V differs either between 220 and 230 V (57) or between 230 and 240 V (78), never both, so among the three voltages each changes once.

## 5. Showcases and surveys

**Certified showcases (Part B, rational interval arithmetic).**

* **B1.** Al 25/16 mm² square open wire, neutral earthed at the source, 50 Hz (grid line 9540), imports, 230 V: phase 1 alone binds for $B<0.4801$ V; phases 1 and 3 bind at $B=1$ V. The gap is certified on 20 pieces up to $\lambda_k=0.006010$; $E^*(1\text{ V})\in[0.012257670,0.012258170]$.
* **B2.** Another Al 25/16 mm² square open wire, neutral earthed at the source, 50 Hz (line 9380), imports, 230 V: phase 3 alone for $B<0.5107$ V; phases 2 and 3 at 1 V; $E^*(1\text{ V})\in[0.012262930,0.012263430]$.
* **B3.** Line 9540, exports, 230 V: phase 1 alone for every $B\le1$ V ($\lambda_k=0.013359$, 14 pieces); $E^*(1\text{ V})\in[0.013096390,0.013096920]$. With B1, the two directions of one line bind the same set below 0.4801 V and different sets at 1 V.
* **B4.** Al 120/25 mm² four-core cable, neutral earthed at the source (line 1730, return coupling 4.57 times the phase impedance), exports, 230 V: the window ends at $B_0=0.5602$ V, yet phase 1 still binds at 1 V. The window is loose here, which I attribute to the third-order bound $D_S$, large on heavy-return lines.
* **B5.** Cu 120/50 mm² four-core cable, neutral earthed at the source, 50 Hz (line 4860), exports: at $B=1$ V phase 1 binds at 220 V and phases 1 and 3 at 230 and 240 V.
* **B6.** Al 25/16 mm² square open wire, neutral earthed at the source, 60 Hz (line 9005), imports: at $B=1$ V phases 1 and 3 bind at 220 and 230 V and phase 1 at 240 V.

In both, the rule's set (phases 1 and 3 in B5, phase 1 in B6) binds at the higher voltages and loses at the lower ones, as Lemma 1 predicts: a lower source voltage acts like a larger bound.

**Floating-point surveys.**

* **Where the rule's set stops binding.** On the 1,263 line-directions where it fails at 230 V, the bound at which the binding set first changes (bisection over all seven vertex-ray limits) ranges from 0.0012 V (line 8254's imports) to 0.996 V, median 0.538 V. The certified $B_0$ is 35% to 98% of it, median 66%. On a 25-point scan of $B$ up to 1 V, each of these changes set exactly once and none returns to the rule's set.
* **Cost of using the wrong voltage's set.** On the 135 line-directions whose set differs between 220 and 240 V, using the 240 V set at 220 V overstates the limit by at most 0.092%, and the 220 V set at 240 V by at most 0.213%.
* **Cost of the rule where it fails.** The largest overstatement of the limit by the rule's set at $B=1$ V is on line 4920's exports (Cu 120/25 mm² four-core cable, neutral earthed at the source, 50 Hz): 3.70% at 220 V, 3.46% at 230 V (BINDING_SETS's figure) and 3.24% at 240 V.

## 6. How this was checked

* **Part A (floating point).** A1: on 24 random grid lines, all seven vertex rays, both directions, 1,344 points up to $\Lambda$, Proposition 2's bounds hold around the solved $|w_S|$ (largest $F^-/|w|$ 0.999962, largest $|w|/F^+$ 0.999977). A2: at $B=0.3$, 0.7 and 0.99 times the certified $B_0$, the smallest of the seven solved vertex-ray limits belongs to $S^*$ on 144 of 144 line-direction-bounds.
* **Part B (exact).** The six showcases of §5. B5 and B6 certify the binding set at three voltages with BINDING_SETS's Lemma 1.
* **Part C (exact).** The window on 800 random line-directions at 230 V: all certified, 729 cover every $B\le1$ V, smallest $B_0$ 0.0253 V.
* **Grid (exact, `--grid`).** §4, run in four shards and merged with `--summary` (3/3 checks). Theorem A′ needed one box on almost every line-direction and at most 8 pieces (at 220 V: 2 pieces on 96, 4 on 36, 8 on 6; at 230 V: 2 on 78, 4 on 6; at 240 V: 2 on 42). The gap condition needed a median of 6 bisection pieces and at most 230.
* **Method.** $D_S$ comes from supersolutions $X,H_2,H_3$ found in floating point, inflated by $10^{-6}$ to $10^{-4}$ and then verified in exact rational arithmetic. $G_T$ is evaluated with outward-rounded rational intervals. $k_0$ and $B_0$ are rounded down. The checker uses the standard library only.

## 7. Limitations

* A model evaluation, not measurements, with UNTRANSPOSED's model limitations: modified Carson equations with uniform earth, round conductors, no sheaths, armour or capacitance, DC resistances at 20 °C.
* $B_0$ is a sufficient bound. Between $B_0$ and 1 V, on the line-directions where the window ends below 1 V, only $B=1$ V is certified; that the set changes at most once in between is a floating-point scan.
* At 220 and 240 V, two-sided brackets on $E^*$ are certified only where BINDING_SETS's certificate ran; the window gives the binding set and $E^*<\lambda_k$.
* The window says nothing at a fixed bound beyond $B_0$: a condition that keeps the rule right in at least one direction at $B=1$ V, which FIRST_ORDER_BOTH asked for, is still open.
* One segment, one customer per phase, unity power factor, $N\le B\le1$ V, as in R16.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `first_order_window.py`, which imports `return_split.py` and `binding_sets.py`).
* **GLOBAL.md:** the R16 evidence row and the Grid envelopes row updated in the same commit. Answered: BINDING_SETS's open items (2) (the grid at 220 and 240 V) and (3) (Theorem 3's $G_T$ is a gap condition in $c_S$, $w_{2,S}$ and $D_S$ together); FIRST_ORDER_BOTH's (3), and its (1) in the form of a window in $B$ (both directions right below $\min(B_0^+,B_0^-)$); RETURN_SPLIT's (2) for the corner reduction and binding sets.
* **Next:** (1) a condition at a fixed bound under which the rule is provably right in at least one direction (FIRST_ORDER_BOTH (1) in its original form); (2) prove that the binding set changes at most once as $k$ grows, which the floating-point scan suggests on the grid; (3) a sharper $D_S$ for heavy-return lines using RETURN_SPLIT's $\beta$ split, which would widen the window where it is loosest (B4); (4) measured phase impedance matrices of low-voltage lines, to see how often real lines sit near the ties that make the window small. Since then [CLOSED_FORM](CLOSED_FORM.md) has fixed the sign and size of the first-order value's error.
