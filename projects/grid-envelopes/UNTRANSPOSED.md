# UNTRANSPOSED: R16 on lines whose phases are not transposed

[Return path](RETURN_PATH.md) · [Reduced neutrals](REDUCED_NEUTRAL.md) · [Real return paths](RETURN_XR.md) · [Corner reduction](UNTRANSPOSED_CORNERS.md) · [Checker](untransposed.py)

16 December 2026 · AI-authored proof and model evaluation (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used.

Status: Lemma 1 is exact algebra, proved in §2 and checked to $10^{-14}$. The three cable results in §4 are **certified** in rational interval arithmetic, using R16's proved corner reduction for the transposed side. The survey in §3 is floating point and is labelled as such. Checker: [untransposed.py](untransposed.py) (standard library only, about 35 s, 19/19 checks).

**Update, 16 December 2026:** [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) proves the corner reduction for any phase impedance matrix under explicit conditions, which hold on 28,056 of the 28,320 lines below (all with return coupling under 3.45 times the phase impedance). It turns the one-sided bounds of §4 into two-sided limits, certifies which phases bind on six lines, and its binding-set criterion, evaluated in floating point, decides 91% of the grid's line-directions, always for the set with the largest $|c_S|$ apart from three first-order near-ties.

This is a model result about one line segment with one single-phase prosumer per phase, as in R16. It says nothing about deployed feeders, adoption or emissions.

## Claim

R16 ([RETURN_PATH](RETURN_PATH.md) and its sequels) assumes a symmetric line, $V=su+aI+b\,\mathbf 1\mathbf 1^TI$. That is what sequence line data ($Z_1$, $Z_0$) describe. Low-voltage lines are not transposed. A four-core cable (three phases and the neutral as four cores) or a four-core aerial bundle keeps its cross-section along its length: laying up the cores rotates the whole section, which keeps every distance, so it does not swap positions the way a transposition does. In a square four-core layout one phase sits opposite the neutral and two phases sit opposite each other, and those mutual reactances differ from the adjacent ones by $X_0\ln\sqrt2=0.0218\ \Omega$/km at 50 Hz. Open-wire racks are not transposed either. Cables with three phase cores in trefoil inside a concentric neutral, and bundles twisted around a central neutral messenger, are symmetric by geometry and are not covered here. Results:

1. **Transposition never understates the limit, to first order (Lemma 1, proved).** For every symmetric phase-to-neutral impedance matrix, the first-order sensitivities of the negative-sequence voltage to the three powers average exactly to the transposed equivalent's. So the most sensitive one-phase set and the most sensitive two-phase set are each at least as sensitive as in the transposed model, with equality only in a degenerate case. In the transposed model all six one- and two-phase sets tie at first order, which is why R16's ordering is decided at second order by the return angle. Any asymmetry breaks that tie at first order.
2. **On real geometries the transposed model overstates the limit by 2–52% (floating point).** Across 28,320 untransposed lines (RETURN_XR's 360 line types in every phase placement, 50/60 Hz, both earthing cases and four earth resistivities), the largest first-order sensitivity is between 1.018 and 1.588 times the transposed one. On a stratified sample of 200 lines the full-model limit is between 0.659 and 0.984 times the transposed equivalent's, every time below it, and $1/\max_S|c_S|$ predicts the smaller of the export and import ratios within 0.0096.
3. **Which customer sets the limit is decided by the asymmetry, not the return path (floating point).** On the same sample the same set of phases binds for exports and imports on 191 of 200 lines. R16's pattern (one export, two imports) holds on only 9 of 200, against 174 of 174 for the transposed equivalents within its proved range.
4. **Three cables, certified.** For the impedance matrices rounded to six decimals, at $B=1$ V and $s=230$ V (the 220 V values are within 0.001):
   * **Cu 4 × 300 mm² cable, neutral earthed at the source only:** the untransposed export limit is at most 0.6514 times the transposed equivalent's, and the import limit at most 0.6645 times. The two phases next to the neutral set the export limit: their vertex fails at 0.0086343 (hat units), while every one-phase export stays inside $N\le1$ V all the way to that level. So R16's export statement (one export sets the export limit, which is RETURN_PATH's closed form $L_+$) fails on this cable, and $L_+$ overstates the export limit by at least 53%.
   * **Al 4 × 120 mm² cable, neutral earthed at the source only:** ratios at most 0.8820 (exports) and 0.8970 (imports). One import sets the import limit: its vertex fails at 0.0112796, while every two-phase import stays inside $N\le1$ V all the way to that level. So R16's import statement (two imports set the import limit) fails on this cable.
   * **Cu 4 × 300 mm² cable, neutral earthed along the line (100 Ωm):** ratios at most 0.6627 and 0.6741, and again every one-phase export stays inside $N\le1$ V up to the level where the two-phase vertex fails.

For a 300 m segment of the first cable this is at most 16.2 kW of export per phase where the transposed model allows at least 24.9 kW; for the second, at most 7.5 kW of import where the transposed model allows at least 8.4 kW.

## 1. Model

As in [RETURN_XR §1](RETURN_XR.md): a four-wire line with conductors at given positions, the 4 × 4 primitive impedance matrix from the modified Carson equations (Kersting, ch. 4) with IEC 60228 resistances, and no transposition. The phase-to-neutral matrix $Z'$ with $V_i=su_i+\sum_jZ'_{ij}I_j$ (export current positive) is

* neutral earthed at the source only ($I_n=-\sum I$, voltages measured phase to neutral): $Z'_{ij}=Z_{ij}-Z_{in}-Z_{nj}+Z_{nn}$;
* neutral at earth potential along the line (Kron reduction): $Z'_{ij}=Z_{ij}-Z_{in}Z_{nj}/Z_{nn}$.

Both are complex symmetric. The **transposed equivalent** replaces the diagonal by its mean $d$ and the off-diagonal entries by their mean $o$, so $a_{eq}=d-o$ and $b_{eq}=o$ (equivalently $Z_1=d-o$, $Z_0=d+2o$). This is what sequence line data and R16 use. Hat units: $\hat Z=Z'/|a_{eq}|$, $\zeta=a_{eq}/|a_{eq}|$, $t_i=|a_{eq}|P_i/s^2$ (export positive),
$$z=u+\hat Z\,\hat h,\qquad \hat h_i=t_i/\overline{z_i},\qquad w=u^Tz,\qquad N=s|w|/3\le B,\qquad k=3B/s .$$
The **export limit** $E^*$ is the largest $E$ such that every $t\in[0,E]^3$ has a root with phase voltages in $[200,260]$ V and $N\le B$; the import limit uses $[-E,0]^3$. For the transposed equivalent this is exactly R16's model.

## 2. First order

**Lemma 1.** Let $Z'$ be complex symmetric with $a_{eq}\ne0$. At $t=0$, $\partial w/\partial t_j=c_j:=u_j\,(u^T\hat Z)_j$, and
$$\frac13\sum_j\overline{\zeta u_j^2}\,c_j=1,\qquad \frac13\sum_m\overline{(-\zeta u_m^2)}\,\Bigl(\sum_jc_j-c_m\Bigr)=1 .$$
Hence $\max_j|c_j|\ge1$ and $\max_{|S|=2}|c_S|\ge1$, where $c_S=\sum_{j\in S}c_j$. Equality in either holds only if $c_j=\zeta u_j^2$ for every $j$, that is only if $\hat Zu=\zeta u$; the transposed equivalent is such a case, with all six one- and two-phase sums of modulus 1.

*Proof.* Differentiating $z=u+\hat Z\hat h$ at $t=0$, where $z=u$ and $1/\overline{u_j}=u_j$, gives $\partial z/\partial t_j=u_j\hat Ze_j$, so $\partial w/\partial t_j=u_j(u^T\hat Z)_j$. Then $\sum_j\overline{u_j^2}c_j=\sum_j\overline{u_j}(u^T\hat Z)_j=u^T\hat Z\bar u=\sum_i\hat Z_{ii}+\sum_{i\ne j}u_i\overline{u_j}\hat Z_{ij}$. For $i\ne j$, $u_i\overline{u_j}+u_j\overline{u_i}=2\cos(\pm120^\circ)=-1$, and $\hat Z$ is symmetric, so the sum is $3\hat d-3\hat o=3(d-o)/|a_{eq}|=3\zeta$. Multiplying by $\bar\zeta$ gives the first identity. For the second, $\sum_m\overline{u_m^2}=0$ removes $\sum_jc_j$ and leaves the first identity with the sign absorbed. By the triangle inequality the mean of the three moduli is at least 1, so the largest is at least 1, with equality only if every term $\overline{\zeta u_j^2}c_j$ equals 1. Finally $c_j=\zeta u_j^2$ for all $j$ means $(u^T\hat Z)_j=\zeta u_j$, i.e. $\hat Z^Tu=\hat Zu=\zeta u$. $\square$

**Consequence.** Along the vertex ray $t=\pm\lambda\mathbf 1_S$, $|w|=\lambda|c_S|+O(\lambda^2)$, so that ray reaches $N=B$ at $\lambda=k/|c_S|+O(k^2)$, the same set for exports and imports. If a vertex binds (corner reduction, proved by R16 for the transposed case and by [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) for untransposed lines with return coupling below 3.45 times the phase impedance), then $E^*=k/\max_S|c_S|+O(k^2)$ on an untransposed line against $k+O(k^2)$ on its transposed equivalent. Lemma 1 says the first is never larger. The $O(k^2)$ terms, about 1% at $k=3/230$ (EU_RETURN finds 0.4–1.2% between the two patterns' limits on the IEEE feeder), are what R16's ordering theorems resolve. So once the asymmetry raises $\max_S|c_S|$ clearly above 1.01 it, not the return angle, decides which phases bind. On the grid the smallest value of $\max_S|c_S|$ is 1.018.

**Size on real lines (floating point, Part A of the checker).** Over the 28,320 untransposed lines:

| Line type | $\max_S\lvert c_S\rvert$ | largest set has one phase | two phases | $\lvert\sum_jc_j\rvert$ at most |
|---|---|---|---|---|
| four-core cable | 1.029–1.588 | 4,374 | 2,106 | 0.504 |
| aerial bundle | 1.021–1.181 | 1,680 | 0 | 0.235 |
| vertical rack | 1.029–1.382 | 4,017 | 9,423 | 0.436 |
| square open wire | 1.018–1.213 | 2,700 | 4,020 | 0.175 |

The three-phase set is never the most sensitive. Its sensitivity $\sum_jc_j=u^T\hat Zu$ is not zero, so on an untransposed line a balanced three-phase injection also produces negative-sequence voltage. The asymmetry is largest for big copper cables, where the resistance is small and the $0.0218\ \Omega$/km reactance difference is a large share of $|a_{eq}|$.

## 3. Full model (floating point)

Part B of the checker solves the full model on 25 lines from each line type and earthing case at $s=230$ V, $B=1$ V, and finds each vertex ray's limit by bisection. Ratio = untransposed limit / transposed equivalent's limit.

| Line type | Earthing | Export ratio | Import ratio | One export and two imports bind |
|---|---|---|---|---|
| four-core cable | source only | 0.659–0.958 | 0.672–0.983 | 3 of 25 |
| four-core cable | along the line | 0.664–0.965 | 0.681–0.970 | 0 of 25 |
| aerial bundle | source only | 0.850–0.969 | 0.865–0.983 | 0 of 25 |
| aerial bundle | along the line | 0.846–0.979 | 0.858–0.982 | 0 of 25 |
| vertical rack | source only | 0.777–0.946 | 0.793–0.952 | 0 of 25 |
| vertical rack | along the line | 0.779–0.953 | 0.787–0.954 | 0 of 25 |
| square open wire | source only | 0.834–0.968 | 0.839–0.984 | 6 of 25 |
| square open wire | along the line | 0.854–0.973 | 0.857–0.976 | 0 of 25 |

Corner reduction was not proved for untransposed lines when this note was written (it now is, in [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md)). On 25 of the lines, 15,000 random points inside the box at the vertex limit never exceed the worst vertex (largest excess $-9.4\cdot10^{-4}$), so the vertex limits above are very likely the box limits.

## 4. Three cables, certified

Four touching round cores at the corners of a square (1 mm insulation), phases 1, 2, 3 at three corners and the neutral at the fourth, so phase 2 is opposite the neutral and phases 1 and 3 are opposite each other. 50 Hz, earth resistivity 100 Ωm. $\hat Z$ is rounded to six decimals and kept exactly symmetric; the transposed equivalent is formed exactly from the rounded matrix.

| Cable | Direction | Untransposed limit at most | Transposed at least | Ratio at most | Binding vertex | Also certified |
|---|---|---|---|---|---|---|
| Cu 4 × 300, neutral at source | export | 0.0086343 | 0.0132556 | 0.6514 | phases 1, 3 | all one-phase exports inside to 0.0086343 |
| | import | 0.0084570 | 0.0127269 | 0.6645 | phases 1, 3 | |
| Al 4 × 120, neutral at source | export | 0.0117895 | 0.0133664 | 0.8820 | phase 1 | |
| | import | 0.0112796 | 0.0125751 | 0.8970 | phase 1 | all two-phase imports inside to 0.0112796 |
| Cu 4 × 300, neutral along the line | export | 0.0087717 | 0.0132357 | 0.6627 | phases 1, 3 | all one-phase exports inside to 0.0087717 |
| | import | 0.0086040 | 0.0127640 | 0.6741 | phases 1, 3 | |

Values are in hat units at $s=230$ V; the checker repeats the six point certificates at $s=220$ V (ratios 0.6512, 0.6649, 0.8819, 0.8975, 0.6626, 0.6744). In watts, $P=ts^2/(|a_{eq}|\ell)$ with $|a_{eq}|=0.0940$, $0.2640$ and $0.0939\ \Omega$/km.

**How each entry is certified.**

* *Which root.* Let $M$ bound the largest row sum of $|\hat Z_{ij}|$ and $q$ the largest $|t_j|$, and set $\rho=1.2Mq$. Every root with all phase voltages at least 200 V has $|z_j|\ge200/240$, hence $|z_i-u_i|\le\rho$. The checker verifies $Mq/(1-\rho)\le\rho$ and $Mq/(1-\rho)^2<1$, so the map has exactly one root in that ball. A rational box $X$ inside the ball with $\Phi(X)\subseteq X$ contains it (Brouwer).
* *Untransposed upper bound.* At the binding vertex $e\,\mathbf 1_S$ (or $-e\,\mathbf 1_S$) the enclosure gives $|w|^2>k^2$. So no operating point at that vertex has acceptable voltages and $N\le B$, and $E^*\le e$.
* *Transposed lower bound.* At all seven vertices of the box at $e'$ the enclosure gives $|w|^2\le k^2$ and phase voltages in $[200,260]$ V. The transposed equivalent has $|b_{eq}|\le2|a_{eq}|$ (checked exactly; it is $1.000$, $1.000$ and $0.896$) and the box lies in R16's domain $|t|\le0.0145$ in its own units. [REDUCED_NEUTRAL](REDUCED_NEUTRAL.md) Propositions 1–2 then put the maximum of $|w|$ over the box at a vertex and keep the voltages in band, so $E^*_{\rm transposed}\ge e'$.
* *Rays.* For the "also certified" column the interval $[0,e]$ of each ray is split adaptively (36, 102 and 35 pieces in total). On each piece the same enclosure is taken with interval powers, so it holds for every power in the piece, with $|w|<k$ and voltages in band throughout. So each of those vertex rays is feasible on all of $[0,e]$. Since the violation at $e$ is strict and the root moves continuously with the powers, $E^*<e$, so the limit lies strictly below every one of those rays' limits, and the R16 statement that they set the limit is false for that cable.

## 5. Consequences for R16 and its evidence

* R16's theorems are about symmetric lines and stay true there. On untransposed lines their ordering statements (one export; two imports below a return X/R threshold) and RETURN_PATH's export formula $L_+$ do not describe the limit: the first-order asymmetry fixes the binding phases and lowers the limit, by 2–34% on the sampled lines and by more than a third on the certified Cu 4 × 300 cables.
* [RETURN_XR](RETURN_XR.md) found that real return paths have X/R at most 5.04, inside R16's proved range. That conclusion concerns the transposed equivalent of each line. The return angle only matters at second order, and on the same geometries the asymmetry acts at first order.
* [EU_RETURN](EU_RETURN.md) works from the IEEE European LV Test Feeder's sequence line codes, which cannot represent asymmetry. Its finding that the other pattern's limit differs by about 1% is smaller than the 2–34% effect found here for four-core cables. The feeder's cable geometry is not in the data, so this note does not recompute it.
* The rule that replaces R16's ordering, to first order, is: the phase set with the largest $|c_S|=|\sum_{j\in S}u_j(u^T\hat Z)_j|$ binds, for exports and imports alike, at about $k/|c_S|$.

## 6. How this was checked

* A1: Lemma 1's two identities on all 28,320 lines and 2,000 random complex symmetric matrices (error $\le2.1\cdot10^{-14}$).
* A2: the consequence on every line (smallest maxima 1.0121 for one phase and 1.0047 for two), the exact tie of the transposed equivalent, and the table in §2.
* A3: $c_j$ against central differences of the full model at $t=0$ on 40 lines (error $1.8\cdot10^{-10}$).
* B1–B4: the full-model ratios, binding sets and R16's pattern on the 200-line sample; random interior points against the worst vertex; first order against the full model.
* C: twelve certificates (three cables, exports and imports, 230 and 220 V), three of them with the ray checks.

## 7. Limitations

* A model evaluation, not measurements. The modified Carson equations keep only the first correction terms and assume a uniform earth. Round touching cores stand in for sector-shaped cores; sheaths, armour, screens and capacitance are not modelled; resistances are DC values at 20 °C.
* Only layouts with the neutral as one of four conductors are covered (RETURN_XR's cable, bundle, rack and square layouts in every phase placement). Concentric-neutral cables with phases in trefoil, and bundles around a central messenger, are symmetric and are not.
* One segment, one customer per phase, no other loads, unity power factor and $N\le B\le1$ V, as in R16. A feeder whose sections place the phases differently would partly average the asymmetry; that is not modelled.
* For untransposed lines only the upper bounds on the limit are proved here; the floating-point limits of §3 rest on vertex rays (supported by B3). [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) has since proved the corner reduction for return couplings below 3.45 times the phase impedance and gives two-sided limits.
* The certificates are for the matrices rounded to six decimals.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `untransposed.py`).
* **GLOBAL.md:** the R16 evidence row and the Grid envelopes row updated in the same commit.
* **Next:** (1) done in [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) (corner reduction and two-sided limits; a closed-form gap condition for the largest $|c_S|$ remains open there); (2) measured phase impedance matrices, not sequence data, of low-voltage cables, especially sector-shaped four-core cables, to test the size of the asymmetry; (3) feeders with several sections and customers.
