# CLOSED_FORM: the first-order limit $3Bs/\max_S|C_S|$ is safe for exports and optimistic for imports

[Untransposed lines](UNTRANSPOSED.md) · [Return split](RETURN_SPLIT.md) · [First-order window](FIRST_ORDER_WINDOW.md) · [Checker](closed_form.py)

16 December 2026 · AI-authored proofs and model evaluation (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used.

Status: Lemma 1, Proposition 2, Theorems 3 and 4, Proposition 5 and Corollary 6 are proved in §1–§3. Theorems 3 and 4 are **certified** in rational interval arithmetic on all 56,640 untransposed line-directions of UNTRANSPOSED's grid, for every neutral bound $B\le1$ V and every source voltage from 220 to 240 V at once (§4). The surveys of §5 are floating point and labelled as such. Checker: [closed_form.py](closed_form.py), which uses [return_split.py](return_split.py) and [first_order_window.py](first_order_window.py) from the same folder (standard library only; Parts A–C take about a minute, `--grid` certifies the whole grid in about two hours of one core and runs in shards, `--survey` repeats §5).

This is a model result about one line segment with one single-phase prosumer per phase, as in R16 and [UNTRANSPOSED](UNTRANSPOSED.md). It says nothing about deployed feeders, adoption or emissions.

## Claim

[UNTRANSPOSED §2](UNTRANSPOSED.md#2-first-order) estimates the per-phase limit as $k/\max_S|c_S|$ in hat units, that is
$$P_{\rm cf}=\frac{3Bs}{\max_S|C_S|},\qquad C_S=\sum_{j\in S}u_j\,(Z'^Tu)_j\ \ (\Omega),$$
from the segment's phase impedance matrix alone, with no power flow. Its error is $O(k^2)$. This note fixes the sign of that error and bounds its size.

1. **An exact identity (Lemma 1).** Along each vertex ray the neutral imbalance is the closed form's sum with each phase's term multiplied by $\overline{u_i/z_i}$, the conjugate of nominal over actual customer voltage. A constant-power customer draws less current at a higher voltage, so exports, which raise voltages, leave more room than the formula, and imports less.
2. **One phase, exactly (Proposition 2).** For a single customer the vertex-ray limit is $P_{\rm cf}\bigl(\sqrt{1-\varepsilon^2X_{ii}^2}\pm\varepsilon R_{ii}\bigr)$ with $\varepsilon=3B/(s|C_i|)$ and $R_{ii}+jX_{ii}=Z'_{ii}$, which is $3B|V_i|/|C_i|$ at the customer's voltage $|V_i|$ at the limit. For imports it is always below the closed form; for exports it is above it whenever $B<2sR_{ii}|C_i|/(3|Z'_{ii}|^2)$, at least 18.6 V on every line of the grid.
3. **A two-sided bracket and the sign (Theorems 3 and 4).** If $|w_S|/\lambda$ stays between explicit constants $m$ and $M$ on a box where RETURN_SPLIT's Theorem A′ holds, then $k/M\le E^*\le k/m$ for every bound up to $\Lambda m$. The closed form is a lower bound for exports when $M=\max_S|c_S|$ works and an upper bound for imports when $m=\max_S|c_S|$ works. Proposition 5 gives closed-form sufficient conditions near $\lambda=0$, and interval enclosures through Lemma 1 cover the rest.
4. **It holds for small bounds whenever the second-order coefficient is positive (Corollary 6).** If one phase set has the strictly largest $|c_S|$ and $g_{S^*}=-\operatorname{Re}(\overline{c_{S^*}}w_{2,S^*})>0$, then for all small bounds the import limit is below the closed form and the export limit above it, with $E^*_\pm=(k/W_0)\bigl(1\pm kg_{S^*}/(2W_0^3)+O(k^2)\bigr)$. For a one-phase $S^*$, $g_{S^*}=2|c_i|^2\operatorname{Re}\hat Z_{ii}>0$ automatically.
5. **The whole grid, certified (§4).** On all 28,320 lines in both directions, 56,640 line-directions, rational interval arithmetic certifies the sign and the bracket for every $B\le1$ V and every source voltage from 220 to 240 V at once. The export limit is at least the closed form and at most 1.1018 times it. The import limit is at most the closed form and at least 0.9276 times it. No line-direction fails.
6. **Size of the error (floating point, §5).** Solved at $B=1$ V on all 28,320 lines at 220, 230 and 240 V, the export limit is 1.0042–1.0917 times the closed form and the import limit 0.9278–0.9958 times it. Adding one second-order term per phase set, still with no power flow, brings every line within 1.7% of the limit, and never more than 0.05% above it.

So on these line types the no-power-flow formula is a safe export limit, never above the true one, and it overstates the import limit by up to 7.8% (floating point). A certified factor of 0.9276 turns it into a safe import limit on every grid line.

## 1. The identity

Model and notation are those of [UNTRANSPOSED_CORNERS §1](UNTRANSPOSED_CORNERS.md#1-model) and [FIRST_ORDER_WINDOW §1](FIRST_ORDER_WINDOW.md#1-what-the-source-voltage-and-the-neutral-bound-change): $V_i=su_i+\sum_jZ'_{ij}I_j$ with export current positive, hat units $\hat Z=Z'/|a_{eq}|$ and $t_i=|a_{eq}|P_i/s^2$,
$$z=u+\hat Z\hat h,\qquad \hat h_i=t_i/\overline{z_i},\qquad w=v^T\hat h,\qquad v=\hat Z^Tu,\qquad N=s|w|/3\le B,\qquad k=3B/s ,$$
$c_j=u_jv_j$, $c_S=\sum_{j\in S}c_j$, $W_0=\max_S|c_S|$, $w_S(\lambda)=w(\sigma\lambda\mathbf 1_S)$ along the vertex ray of set $S$ in direction $\sigma=+1$ (exports) or $-1$ (imports), $e_S(k)$ the largest $\lambda$ with $|w_S|\le k$ on $[0,\lambda]$, and $E^*$ the limit (the largest $\lambda$ whose box $\{\sigma t:0\le t_i\le\lambda\}$ keeps $N\le B$ and the voltage band). Since $C_S=|a_{eq}|c_S$ and $P=ts^2/|a_{eq}|$, the hat-unit closed form $k/W_0$ is $P_{\rm cf}$ above.

**Lemma 1.** Along every vertex ray, $w_S(\lambda)=\sigma\lambda\sum_{i\in S}c_i\,\overline{u_i/z_i(\lambda)}$.

*Proof.* $\hat h_i=\sigma\lambda/\overline{z_i}$ for $i\in S$ and $0$ otherwise, so $w_S=\sigma\lambda\sum_{i\in S}v_i/\overline{z_i}$. With $|u_i|=1$, $c_i\overline{u_i}=v_i|u_i|^2=v_i$. $\square$

At $z=u$ the sum is $c_S$ and the identity gives the closed form. Physically $s\hat h_i\,|a_{eq}|/s^2\cdot s=I_i$, the current $P_i/\overline{V_i}$ of a constant-power customer at unity power factor, and $\overline{u_i/z_i}=s\,\overline{u_i}/\overline{V_i}$ is the factor by which that current differs from its value at nominal voltage. Exports raise $|z_i|$ and imports lower it, which is the direction of every result below; for two- and three-phase sets the angles of $z_i$ matter as well, which is what $g_S$ measures.

## 2. One phase, exactly

**Proposition 2.** Let $S=\{i\}$, $R+jX=\hat Z_{ii}$, $\varepsilon=k/|c_i|$ and suppose $\varepsilon|\hat Z_{ii}|\le1/5$. Then
$$e_i(k)=\varepsilon\Bigl(\sqrt{1-\varepsilon^2X^2}+\sigma\varepsilon R\Bigr),\qquad\text{and}\qquad \frac{e_i(k)\,|c_i|}{k}=|z_i(e_i)| .$$
For imports the ratio is below 1. For exports it is above 1 if and only if $\varepsilon|\hat Z_{ii}|^2<2R$.

*Proof.* With only phase $i$ injecting, $\hat h_j=0$ for $j\ne i$ and $z_i=u_i+\sigma\lambda\hat Z_{ii}/\overline{z_i}$ is a scalar equation. Write $x=|z_i|^2$. From $u_i=z_i-a/\overline{z_i}$ with $a=\sigma\lambda\hat Z_{ii}$, $1=|u_i|^2=x-2\operatorname{Re}\bar a+|a|^2/x$, so
$$P(x,\lambda):=x^2-(1+2\sigma\lambda R)x+\lambda^2|\hat Z_{ii}|^2=0 .$$
The acceptable root is the branch with $x=1$ at $\lambda=0$, the larger root while the discriminant is positive. By Lemma 1, $|w_i|=\lambda|c_i|/\sqrt x$, so $|w_i|=k$ exactly when $x=\lambda^2/\varepsilon^2$. Substituting, $P(\lambda^2/\varepsilon^2,\lambda)=(\lambda^2/\varepsilon^4)\,q(\lambda)$ with
$$q(\lambda)=\lambda^2-2\sigma\varepsilon^2R\lambda-\varepsilon^2(1-\varepsilon^2|\hat Z_{ii}|^2),$$
whose roots are $\lambda_\pm=\varepsilon(\sigma\varepsilon R\pm\sqrt{1-\varepsilon^2X^2})$. Put $\eta=\varepsilon|\hat Z_{ii}|\le1/5$. Then $\lambda_-<0<\lambda_+\le\varepsilon(1+\eta)$. On $[0,\lambda_+]$ the discriminant $(1+2\sigma\lambda R)^2-4\lambda^2|\hat Z_{ii}|^2$ is positive because $2\lambda R+2\lambda|\hat Z_{ii}|\le4\eta(1+\eta)<1$, so the acceptable branch exists. At $\lambda_+$, $y=\lambda_+^2/\varepsilon^2=\rho^2$ with $\rho=\sqrt{1-\varepsilon^2X^2}+\sigma\varepsilon R\ge\sqrt{1-\eta^2}-\eta>\eta$, so $y>\lambda_+|\hat Z_{ii}|=\eta\rho$, the geometric mean of the two roots, and $y$ is the larger root: $|w_i(\lambda_+)|=k$ on the acceptable branch. For $0<\lambda<\lambda_+$, $q(\lambda)<0$, so $\lambda^2/\varepsilon^2$ is not a root and $|w_i|\ne k$; since $|w_i|<k$ near $0$, $|w_i|<k$ on $[0,\lambda_+)$. For $\lambda$ just above $\lambda_+$, $q>0$ puts $\lambda^2/\varepsilon^2$ above the larger root, so $|w_i|>k$. Hence $e_i=\lambda_+$, and $e_i|c_i|/k=\rho=\sqrt x=|z_i(e_i)|$. For $\sigma=-1$, $\rho<1$. For $\sigma=+1$ and $\varepsilon R<1$, $\rho>1$ is equivalent to $1-\varepsilon^2X^2>(1-\varepsilon R)^2$, that is $\varepsilon|\hat Z_{ii}|^2<2R$. $\square$

In ohms, $\varepsilon R=3BR_{ii}/(s|C_i|)$ and $\varepsilon X=3BX_{ii}/(s|C_i|)$ with $R_{ii}+jX_{ii}=Z'_{ii}$, so the one-phase limit is $P_{\rm cf}\cdot|V_i|/s=3B|V_i|/|C_i|$ at the customer's own voltage at the limit, and the closed form's relative error is $\pm3BR_{ii}/(s|C_i|)$ to first order. On the grid $\max_i|\hat Z_{ii}|/|c_i|=7.20$, so $\eta\le0.098$ for every $B\le1$ V and $s\ge220$ V; the export condition $\varepsilon|\hat Z_{ii}|^2<2R$ holds for every $B$ below 18.6 V at 220 V on every line (floating point).

## 3. Bracket and sign

Let $F^\pm_S$ and $D_S$ be [FIRST_ORDER_WINDOW Proposition 2](FIRST_ORDER_WINDOW.md#2-taylor-bounds-under-theorem-a)'s Taylor bounds under Theorem A′ on $T_\sigma(\Lambda)$, $C=\sigma c_S$, and write $\Phi^\pm_S(\lambda)=F^\pm_S(\lambda)/\lambda=|C+\tfrac12\lambda w_{2,S}|\pm\tfrac16\lambda^2D_S$, so that $\Phi^-_S\le|w_S|/\lambda\le\Phi^+_S$. The second derivative $w_{2,S}$ does not depend on $\sigma$.

**Theorem 3 (bracket).** Suppose RETURN_SPLIT's Theorem A′ holds on $T_\sigma(\Lambda)$ at source voltage $s$, and let $\bar k>0$.
(a) If $m>0$, $|w_{S^*}(\lambda)|\ge m\lambda$ for some set $S^*$ and all $\lambda\in(0,\Lambda]$, and $\bar k<m\Lambda$, then $E^*(k)=\min_Se_S(k)\le k/m$ for every $k\le\bar k$.
(b) If moreover $M>0$, $\bar k/M\le\Lambda$ and $|w_S(\lambda)|\le M\lambda$ for every $S$ and every $\lambda\in(0,\bar k/M]$, then $E^*(k)\ge k/M$ for every $k\le\bar k$.

*Proof.* (a) For $\lambda\in(k/m,\Lambda]$, $|w_{S^*}(\lambda)|\ge m\lambda>k$, so $e_{S^*}(k)\le k/m<\Lambda$. The corollary of Theorem A′ then gives $E^*=\min_Se_S\le k/m$. (b) For $\lambda\le k/M$, $|w_S(\lambda)|\le M\lambda\le k$, so $e_S(k)\ge k/M$ for every $S$, and $E^*=\min_Se_S\ge k/M$ by (a). $\square$

Letting $\lambda\to0$ shows $m\le|c_{S^*}|\le W_0\le M$, so the bracket $[W_0/M,\,W_0/m]$ on $E^*W_0/k$ always contains 1.

**Theorem 4 (sign).** Under Theorem 3(a):
(a) if $|w_S(\lambda)|\le W_0\lambda$ for every $S$ and $\lambda\in(0,\bar k/W_0]$, then $E^*(k)\ge k/W_0$ for every $k\le\bar k$: the closed form never exceeds the export limit;
(b) if $|c_{S^*}|=W_0$ and $m=W_0$ works in Theorem 3(a), then $E^*(k)\le k/W_0$ for every $k\le\bar k$: the closed form never falls below the import limit.

*Proof.* Theorem 3(b) with $M=W_0$, and Theorem 3(a) with $m=W_0$. $\square$

**Proposition 5 (closed-form conditions near zero).** Let $A_S=|c_S|^2$, $\rho_S=\operatorname{Re}(\bar Cw_{2,S})$, $Q_S=|w_{2,S}|^2$, so $|C+\tfrac12\lambda w_{2,S}|^2=A_S+\lambda\rho_S+\tfrac14\lambda^2Q_S$, and let $S^*$ have $A_{S^*}=W_0^2$. For $0<\lambda\le L\le\Lambda$:
(i) $\Phi^+_{S^*}(\lambda)\le W_0$ if $-\rho_{S^*}\ge L(Q_{S^*}/4+W_0D_{S^*}/3)$ and $W_0\ge L^2D_{S^*}/6$;
(ii) $\Phi^+_T(\lambda)\le W_0$ for $T\ne S^*$ if $A_{S^*}-A_T\ge L\max(0,\rho_T)+L^2(Q_T/4+W_0D_T/3)$ and $W_0\ge L^2D_T/6$;
(iii) $\Phi^-_{S^*}(\lambda)\ge W_0$ if $\rho_{S^*}\ge L\max(0,W_0D_{S^*}/3-Q_{S^*}/4)+L^3D_{S^*}^2/36$.

*Proof.* With $W_0-\lambda^2D/6\ge0$, $\Phi^+\le W_0$ is equivalent to $A+\lambda\rho+\lambda^2Q/4\le W_0^2-W_0\lambda^2D/3+\lambda^4D^2/36$, which follows from $A+\lambda\rho+\lambda^2Q/4\le W_0^2-W_0\lambda^2D/3$; dividing by $\lambda$ gives (i) for $A=W_0^2$ and (ii) after bounding $\rho\le\max(0,\rho)$. Squaring, $\Phi^-_{S^*}\ge W_0$ is equivalent to $\lambda\rho+\lambda^2Q/4\ge W_0\lambda^2D/3+\lambda^4D^2/36$, which (iii) implies. Every right-hand side is nondecreasing in $L$, so each condition at $L$ covers all $\lambda\le L$. $\square$

Because $\rho_{S^*}=\sigma\operatorname{Re}(\overline{c_{S^*}}w_{2,S^*})=-\sigma g_{S^*}$, conditions (i) and (iii) both reduce at $L\to0$ to $g_{S^*}>0$, and (ii) to $|c_{S^*}|>|c_T|$.

**Corollary 6 (small bounds).** If every $v_j\ne0$, one set $S^*$ has the strictly largest $|c_S|$ and $g_{S^*}>0$, then for each $s\in[220,240]$ V there is $B_0>0$ such that for every $0<B<B_0$ the import limit is at most $P_{\rm cf}$ and the export limit at least $P_{\rm cf}$, and $E^*_\pm=(k/W_0)\bigl(1\pm kg_{S^*}/(2W_0^3)+O(k^2)\bigr)$. If $S^*=\{i\}$ then $g_{S^*}=2|c_i|^2\operatorname{Re}\hat Z_{ii}>0$.

*Proof.* As in [FIRST_ORDER_WINDOW Corollary 4](FIRST_ORDER_WINDOW.md#3-the-window), Theorem A's hypotheses hold on $T_\sigma(\Lambda)$ for small $\Lambda$, with $D_S$ bounded. The conditions of Proposition 5 have positive left-hand sides ($g_{S^*}$, $A_{S^*}-A_T$, $W_0$), so they hold at $L=\Lambda$ for small $\Lambda$, and $m=\inf_{(0,\Lambda]}\Phi^-_{S^*}>0$. Theorem 4 then applies with $\bar k=m\Lambda/2$. The expansion follows from $|w_{S^*}|/\lambda=W_0-\sigma\lambda g_{S^*}/(2W_0)+O(\lambda^2)$ and $E^*=e_{S^*}$. For one phase, $w_{2,\{i\}}=-2v_iu_i^2\overline{\hat Z_{ii}u_i}=-2v_iu_i\overline{\hat Z_{ii}}$, so $\overline{c_i}w_{2,\{i\}}=-2|c_i|^2\overline{\hat Z_{ii}}$. $\square$

The one-phase expansion $1\pm k\operatorname{Re}\hat Z_{ii}/|c_i|$ is the first-order part of Proposition 2. On the grid, every set with $g_S\le0$ has $|c_S|\le$ 0.352 of the largest (floating point), so it is never the first-order set.

## 4. The whole grid, certified

`closed_form.py --grid` takes, for each of UNTRANSPOSED's 28,320 lines and each direction, the set $S^*$ with the largest $|c_S|$ (requiring a certified strict gap to every other set), a box $T_\sigma(\Lambda)$ with $\Lambda$ 0.3% above the floating-point vertex-ray limit of $S^*$ at $k=3/220$ (exports) or 0.3% above $\frac{3}{220}/W_0$ (imports), and certifies Theorem A′ on it with RETURN_SPLIT's checker at $s=240$ V, also requiring its location radius to be at most $1-200/220$. The source voltage enters Theorem A′ only through the band $200/s\le|z_i|\le260/s$, so this one certificate covers every $s\in[220,240]$ V, and $\bar k=3/220$ covers every $B\le1$ V at every such $s$. It then certifies Theorem 4 by Proposition 5 on $(0,\lambda_a]$, with $\lambda_a$ the largest $L$ for which the conditions hold, and by interval enclosures of $|\sum_{i\in S}v_i/\overline{z_i}|$ (Lemma 1) on $[\lambda_a,\Lambda]$, bisecting until every piece passes; and Theorem 3's other side with $m$ (exports) or $M$ (imports) taken 0.02%, failing that 0.2% or 2%, beyond its floating-point value and verified the same way.

All 56,640 line-directions pass. Theorem A′ needed one region on 56,478 of them, two on 126 and four on 36. The ratio columns are the certified extremes of $E^*W_0/k$, over every $B\le1$ V and $s\in[220,240]$ V; the medians over line-directions of the certified bounds are 1.0163 (exports) and 0.9840 (imports).

| Line type | Neutral earthed | Lines | Export limit / closed form, at most | Import limit / closed form, at least |
|---|---|---:|---:|---:|
| four-core cable | source only | 1,296 | 1.1018 | 0.9276 |
| four-core cable | along the line | 5,184 | 1.0393 | 0.9639 |
| aerial bundle | source only | 336 | 1.0420 | 0.9581 |
| aerial bundle | along the line | 1,344 | 1.0280 | 0.9718 |
| vertical rack | source only | 2,688 | 1.0683 | 0.9447 |
| vertical rack | along the line | 10,752 | 1.0222 | 0.9793 |
| square open wire | source only | 1,344 | 1.0632 | 0.9482 |
| square open wire | along the line | 5,376 | 1.0236 | 0.9780 |

The import bound 0.9276 (line 4920) is within 0.0002 of the solved value, while the export bound 1.1018 (line 4950) is looser than the largest solved ratio, 1.0917 (§5), because Theorem 3(b)'s $M$ is a bound on the whole box. Reproduce with `python3 closed_form.py --grid run_i.pkl --shard i 4` for $i=0,\dots,3$, then `python3 closed_form.py --summary run_0.pkl run_1.pkl run_2.pkl run_3.pkl`. The four shards took about half an hour together on four cores.

## 5. Showcases and surveys

**Certified showcases (Part B, rational interval arithmetic, every $B\le1$ V and 220–240 V).**

* **B1.** Cu 150/150 mm² vertical rack, neutral earthed along the line (10 Ωm), 60 Hz (grid line 27426), exports, phases 1 and 3 first-order: the export limit is between 1 and 1.0048 times the closed form (solved at 1 V and 220 V: 1.0046). The smallest export margin on the grid.
* **B2.** Al 240/50 mm² four-core cable, neutral earthed at the source, 50 Hz (line 2800), exports, phases 1 and 2: between 1 and 1.0923 (solved: 1.0917). The largest export error.
* **B3.** Line 27466 (same rack type), imports, phases 1 and 2: the import limit is between 0.9952 and 1 times the closed form (solved: 0.9954). The smallest import margin.
* **B4.** Cu 120/25 mm² four-core cable, neutral earthed at the source, 50 Hz (line 4920), imports, phases 1 and 3: between 0.9276 and 1 (solved: 0.9278). The largest import error.

**Floating-point survey (`--survey`), $E^*W_0/k$ at $B=1$ V on all 28,320 lines.**

| Source voltage | Exports: $E^*W_0/k$ | Imports: $E^*W_0/k$ | Second-order formula / limit − 1, exports | Same, imports |
|---|---|---|---|---|
| 220 V | 1.00457 (line 27426) – 1.09175 (line 2800) | 0.92779 (line 4920) – 0.99543 (line 27466) | −1.33% to +0.042% | −1.70% to +0.045% |
| 230 V | 1.00437 – 1.08704 | 0.93050 – 0.99563 | −1.21% to +0.038% | −1.51% to +0.041% |
| 240 V | 1.00419 – 1.08280 (line 2790) | 0.93302 – 0.99581 | −1.11% to +0.035% | −1.34% to +0.038% |

At 230 V by line type:

| Line type | Neutral earthed | Exports | Imports |
|---|---|---|---|
| four-core cable | source only | 1.0084–1.0870 | 0.9305–0.9917 |
| four-core cable | along the line | 1.0078–1.0361 | 0.9657–0.9923 |
| aerial bundle | source only | 1.0202–1.0399 | 0.9601–0.9798 |
| aerial bundle | along the line | 1.0151–1.0265 | 0.9732–0.9849 |
| vertical rack | source only | 1.0064–1.0609 | 0.9471–0.9931 |
| vertical rack | along the line | 1.0044–1.0209 | 0.9803–0.9956 |
| square open wire | source only | 1.0089–1.0516 | 0.9504–0.9915 |
| square open wire | along the line | 1.0059–1.0223 | 0.9792–0.9942 |

Lines with the neutral earthed only at the source, which have the larger return impedance, have the larger errors. The 1,182 phase sets with $g_S\le0$ all have $|c_S|\le0.352W_0$.

**A second-order formula.** Replacing $k/|c_S|$ by $(k/|c_S|)\bigl(1+\sigma kg_S/(2|c_S|^3)\bigr)$ and taking the minimum over the seven sets, still without a power flow, gives the limit within −1.7% to +0.05% on every line, voltage and direction (floating point, not certified). In ohms $g_S/|c_S|^3$ becomes $G_S/|C_S|^3$ with $G_S=-\operatorname{Re}(\overline{C_S}W_{2,S})$ and $W_{2,S}=-2\sum_{l\in S}(Z'^Tu)_lu_l^2\,\overline{(Z'(\mathbf 1_S\circ u))_l}$.

## 6. How this was checked

* **Part A (floating point).** A1: Lemma 1 along all seven rays of 30 random lines, both directions, three points each (largest relative difference $4.7\cdot10^{-12}$). A2: Proposition 2 against bisection on the solved model, 40 lines, all phases, both directions, $k$ from 0.002 to 0.025 (largest relative difference $8.1\cdot10^{-13}$). A3: $g_{\{i\}}=2|c_i|^2\operatorname{Re}\hat Z_{ii}$ on 40 lines ($4.2\cdot10^{-16}$). A4: on 12 random lines the solved $E^*W_0/k$ at four bounds and three voltages lies in the certified bracket, 288 of 288.
* **Part B (exact).** The four showcases of §5.
* **Part C (exact).** Theorems 3 and 4 on 400 random line-directions, all certified.
* **Grid (exact, `--grid`).** §4, run in four shards and merged with `--summary`.
* **Method.** As in FIRST_ORDER_WINDOW: $D_S$ from verified supersolutions, outward-rounded rational intervals, ratio bounds rounded outward. Certificates are for the matrix rounded to six decimals in hat units, as in RETURN_SPLIT. The checker uses the standard library only.

## 7. Limitations

* A model evaluation, not measurements, with UNTRANSPOSED's model limitations: modified Carson equations with uniform earth, round conductors, no sheaths, armour or capacitance, DC resistances at 20 °C.
* One segment, one customer per phase, unity power factor, $N\le B\le1$ V, source voltage 220–240 V. On a feeder with several segments and customers, $C_S$ would be replaced by a weighted sum and the sign would need a new proof.
* The sign rests on $g_{S^*}>0$ and on the gap between the two largest $|c_S|$. Neither is a theorem for every matrix; on the grid both are certified.
* $D_S$ is loose on heavy-return lines, where Proposition 5's part is short and the enclosures do most of the work.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `closed_form.py`, which imports `return_split.py` and `first_order_window.py`).
* **GLOBAL.md:** the R16 evidence row and the Grid envelopes row updated in the same commit. This answers, for the first-order estimate of UNTRANSPOSED §2, which way its $O(k^2)$ error goes and how large it is on the grid.
* **Next:** (1) certify the second-order formula's error, which would give a near-exact no-power-flow limit; (2) the sign on a feeder with several segments and customers; (3) the sign under a fixed non-unity power factor, where Lemma 1's factor becomes $\overline{u_i/z_i}$ times a fixed phase.
