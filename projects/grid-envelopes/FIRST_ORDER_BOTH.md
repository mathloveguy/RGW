# FIRST_ORDER_BOTH: the first-order rule can miss for exports and imports at once

[Binding sets](BINDING_SETS.md) · [Corner reduction for untransposed lines](UNTRANSPOSED_CORNERS.md) · [Untransposed lines](UNTRANSPOSED.md) · [Checker](first_order_both.py)

16 December 2026 · AI-authored analysis (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used.

Status: answers [BINDING_SETS](BINDING_SETS.md)'s first open question ("prove that the first-order rule can fail in at most one direction") in the negative. Lemma 1 is a second-order expansion (its error is checked to be third order in floating point); Proposition 2 is exact algebra on that expansion. Theorem 3 is **certified** in rational interval arithmetic at 230 V on two four-wire racks. The surveys of §4 are floating point. Checker: [first_order_both.py](first_order_both.py), which uses [return_split.py](return_split.py) and [binding_sets.py](binding_sets.py) from the same folder (standard library only, about 4 min on 4 cores, 6/6 checks; `--fine` refines the rack survey).

This is a model result about one line segment with one single-phase prosumer per phase, as in R16 and [UNTRANSPOSED](UNTRANSPOSED.md). It says nothing about deployed feeders, adoption or emissions.

## Claim

1. **Why the rule fails in at most one direction on the grid, and why that is not a law (Lemma 1, Proposition 2).** To second order a vertex ray's export and import limits are $x_S\mp k^2\rho_S$ with $x_S=k/|c_S|$. The rule minimizes $x_S$, exports minimize $x_S-k^2\rho_S$ and imports $x_S+k^2\rho_S$. The second-order terms cancel in the sum of the two limits, so one set cannot beat the rule's set in both directions (this is BINDING_SETS's argument). Two *different* sets can: it takes three sets within the second-order window of the largest $|c_S|$, with the rule's set between the other two in $\rho_S$. Nothing in the model forbids that.
2. **Two lines where it happens, certified (Theorem 3).** On two Al 120/50 mm² four-wire racks with unequal spacing and the neutral earthed at the source, the set with the largest $|c_S|$ (a pair, ahead by at least 0.368% and 0.083%) binds neither for exports nor for imports: exports bind one phase and imports a different pair. The rule's set overstates the export limit by at least 0.40% and 0.60% and the import limit by at least 0.17% and 0.30%.
3. **Rare, small in one direction, and absent from the grid (floating point).** No line of UNTRANSPOSED's grid has three sets within 1% of the largest $|c_S|$, and the second-order rule predicts no double failure there, in line with BINDING_SETS's certified sets. Among 63,951 random four-wire lines with $|b_{eq}/a_{eq}|\le4$, all solved exactly, the rule fails both ways on 19; on racks with unequal spacing it fails both ways on 40 of 384,000 (0.05 m steps) and on 294 of 2,633,856 (0.025 m steps). On every double failure a third set lies within 4.01% of the largest $|c_S|$; the smaller of the two misses is at most 0.46% and the larger up to 2.63%. One set beating the rule's set in both directions does occur, but only as a third-order effect: $|c_S|$ gaps of at most 0.04% and misses of at most 0.06%.

So BINDING_SETS's Claim 4 ("the first-order rule fails exactly where exports and imports differ") is a property of the grid's geometries, not of the model. The second-order rule decides 74 of the 80 rack directions above correctly.

## 1. Lemma 1: the second-order limits

Model and notation are those of [UNTRANSPOSED_CORNERS §1](UNTRANSPOSED_CORNERS.md#1-model): hat units with $\hat Z=Z'/|a_{eq}|$, $v=\hat Z^Tu$, $c_j=u_jv_j$, $c_S=\sum_{j\in S}c_j$, $k=3B/s$, and $e_\sigma(S)$ the vertex-ray limit of the set $S$ for exports ($\sigma=+1$) or imports ($\sigma=-1$): the first $\lambda$ with $|w(\sigma\lambda\mathbf 1_S)|=k$. Under the corner reduction $E^*_\sigma=\min_Se_\sigma(S)$.

**Lemma 1.** With $w_2=-2\sum_{l\in S}v_lu_l^2\overline{(\hat Z(\mathbf 1_S\circ u))_l}$ (UNTRANSPOSED_CORNERS Proposition B(a)) and $\rho_S=\operatorname{Re}(\bar c_Sw_2)/(2|c_S|^4)$,
$$e_\sigma(S)=\frac{k}{|c_S|}-\sigma k^2\rho_S+O(k^3).$$

*Proof.* By Proposition B(a) and (c), $w=\sigma\lambda c_S+\lambda^2w_2/2+O(\lambda^3)$ along the ray, so $|w|^2=\lambda^2|c_S|^2+\sigma\lambda^3\operatorname{Re}(\bar c_Sw_2)+O(\lambda^4)$. Setting this equal to $k^2$ and solving for $\lambda$ gives $\lambda=(k/|c_S|)\bigl(1-\sigma\lambda\operatorname{Re}(\bar c_Sw_2)/(2|c_S|^2)\bigr)+O(k^3)$, and substituting $\lambda=k/|c_S|+O(k^2)$ on the right gives the claim. $\square$

This is BINDING_SETS's second-order rule. The constant in $O(k^3)$ depends on the line; check A1 confirms that the error is third order (halving $k$ multiplies it by at most 0.135 on 144 grid rays, against 1/8 for third order).

## 2. Proposition 2: what second order allows

Write $x_S=k/|c_S|$, let $S^*$ maximize $|c_S|$ (the first-order rule's set), and drop the $O(k^3)$ terms of Lemma 1. Exports then bind $\arg\min_S(x_S-k^2\rho_S)$ and imports $\arg\min_S(x_S+k^2\rho_S)$.

**Proposition 2.** (a) No set $T\ne S^*$ has both second-order limits below those of $S^*$.
(b) The rule fails in both directions exactly when there are sets $T_1,T_2$ with
$$x_{T_1}-x_{S^*}<k^2(\rho_{T_1}-\rho_{S^*})\quad\text{and}\quad x_{T_2}-x_{S^*}<k^2(\rho_{S^*}-\rho_{T_2}),$$
which forces $\rho_{T_1}>\rho_{S^*}>\rho_{T_2}$ (so $T_1\ne T_2$) and puts both within $k^2|\Delta\rho|$ of $x_{S^*}$.
(c) In a double failure the two misses add up to at most $k^2(\rho_{T_1}-\rho_{T_2})$, where $T_1,T_2$ are the binding sets.

*Proof.* (a) Adding $x_T-k^2\rho_T<x_{S^*}-k^2\rho_{S^*}$ and $x_T+k^2\rho_T<x_{S^*}+k^2\rho_{S^*}$ gives $x_T<x_{S^*}$, against the choice of $S^*$. (b) is the definition of the two minimizers, and the inequalities with $x_{T_i}\ge x_{S^*}$ give the order of the $\rho$'s. (c) The misses are $(x_{S^*}-k^2\rho_{S^*})-(x_{T_1}-k^2\rho_{T_1})$ and $(x_{S^*}+k^2\rho_{S^*})-(x_{T_2}+k^2\rho_{T_2})$; their sum is $2x_{S^*}-x_{T_1}-x_{T_2}+k^2(\rho_{T_1}-\rho_{T_2})\le k^2(\rho_{T_1}-\rho_{T_2})$. $\square$

Geometrically, plot each set as the point $(x_S,\rho_S)$. Exports and imports pick the points touched first by lines of slope $1/k^2$ and $-1/k^2$ moving in from the left, the rule picks the leftmost point, and the rule fails both ways when the leftmost point sits strictly between the other two on the hull. BINDING_SETS's handoff observed that the mean of the two limits is $k/|c_S|$ up to third order; that is part (a), and it rules out only the case $T_1=T_2$. At third order even that case occurs, within an $O(k^2)$ relative gap of $|c_S|$ (§4).

## 3. Theorem 3: two racks, certified

$B=1$ V, $s=230$ V, $E^*$ in hat units with endpoints rounded outward. As in BINDING_SETS, the certified object is the line's hat-unit matrix rounded to six decimals. Both racks have Al 120 mm² phases and an Al 50 mm² neutral, positions measured down the rack, the neutral earthed at the source only, 50 Hz, and the modified Carson equations of [UNTRANSPOSED](UNTRANSPOSED.md).

| | Positions (m) | $\lvert b_{eq}/a_{eq}\rvert$ | Largest $\lvert c_S\rvert$ | Exports bind | Imports bind | Rule's overstatement |
|---|---|---|---|---|---|---|
| B1 | phase 1 at 0, phase 3 at 0.20, phase 2 at 0.75, neutral at 1.30 | 2.01 | phases 1 and 2, ahead by ≥ 0.368% | phase 3, $E^*\in$ [0.01117502, 0.01117548] | phases 2 and 3, $E^*\in$ [0.01049383, 0.01049426] | ≥ 0.40% (exports), ≥ 0.17% (imports) |
| B2 | phase 1 at 0, neutral at 0.25, phase 2 at 0.85, phase 3 at 1.15 | 1.78 | phases 1 and 3, ahead by ≥ 0.083% | phase 2, $E^*\in$ [0.01091543, 0.01091588] | phases 1 and 2, $E^*\in$ [0.01031212, 0.01031255] | ≥ 0.60% (exports), ≥ 0.30% (imports) |

**Theorem 3.** On each rack the corner reduction (Theorem A′ of RETURN_SPLIT) holds on the export and import boxes, the listed sets alone bind (BINDING_SETS Lemma 1), the rule's set has the largest $|c_S|$ by the stated margin, and its vertex ray stays below $N=B$ up to the stated fraction above the upper end of $E^*$.

*Proof.* Interval arithmetic in the checker (checks B1 and B2): `binding_sets.bind_cert` for the binding sets, interval enclosures of $c_S$ for the rule's set, and RETURN_SPLIT's `theorem_split` and `ray_clear_split` on the longer segment for the overstatement. $\square$

On B1 the three sets involved, in floating point (hat units):

| Set | $\lvert c_S\rvert$ | $k/\lvert c_S\rvert$ | Exports, second order | Exports, exact | Imports, second order | Imports, exact |
|---|---|---|---|---|---|---|
| phase 3 | 1.19708 | 0.010896 | 0.011178 | 0.011175 | 0.010615 | 0.010612 |
| phases 1 and 2 | 1.20221 | 0.010850 | 0.011204 | 0.011226 | 0.010496 | 0.010515 |
| phases 2 and 3 | 1.19780 | 0.010890 | 0.011314 | 0.011347 | 0.010466 | 0.010494 |

The other four sets have $|c_S|\le0.968$. The rule's pair has the largest $|c_S|$ but a second-order shift ($k^2\rho_S=0.000354$) between the single phase's (0.000282) and the other pair's (0.000424), which is Proposition 2(b): the single phase wins exports, the other pair wins imports, and second order already gets both right. Here $|c_{123}|=0.399$, so the pairs are far from tying with their complementary single phases; the near-tie is between one single phase and two pairs.

## 4. Surveys

* **The grid (check C1).** On UNTRANSPOSED's 28,320 lines no three sets lie within 1% of the largest $|c_S|$ (699 lines have three within 2.22%), and the second-order rule predicts no double failure. BINDING_SETS's certified sets agree: the rule is right in at least one direction on every grid line.
* **Random four-wire lines (check C2).** Open wire (clearances at least 0.1 m in a 0.6 m square) or four round cores packed in a small box, Al or Cu, 25–300 mm² phases, a neutral of the phase size or half of it, either earthing, 50 Hz, $|b_{eq}/a_{eq}|\le4$; every line solved exactly in floating point. 19 double failures among 63,951 lines (one with the same set binding both ways, a $|c_S|$ gap of 0.0365% and misses of at most 0.059%). A third set is within 3.16% of the largest $|c_S|$ on each; the smaller miss is at most 0.32% and the larger at most 1.91%. The second-order rule is right on 32 of the 38 directions.
* **Racks with unequal spacing (check C3).** Four conductors in a line with gaps from 0.15 to 0.60 m in 0.05 m steps, every neutral position, Al and Cu phases of 35–150 mm² with a full or half neutral, both earthings: 384,000 lines. The 42,780 with three sets within 5% of the largest $|c_S|$ were solved exactly (the random survey never needed more than 3.16%): 40 double failures, 34 of them with the neutral earthed at the source only, two with one set binding both ways (gaps at most 0.0019%, misses at most 0.038%). The third set is within 3.90%; the smaller miss is at most 0.34% and the larger at most 2.38%. The second-order rule is right on 74 of the 80 directions. With `--fine` (0.025 m steps) the same survey covers 2,633,856 lines; §5 gives its counts.

## 5. How this was checked

* **Part A (floating point).** A1: on 12 grid lines, every set with $k/|c_S|\le0.03$ and both directions, the error of Lemma 1's limit shrinks by a factor of at least 7.4 when $k$ is halved (third order gives 8).
* **Part B (exact).** B1 and B2 of §3.
* **Part C (floating point).** C1–C3 of §4. Lines in C3 without three sets within 5% are not solved; the random survey C2, which solves every line, supports that cut.
* **Fine rack survey (`--fine`, 13 min on 4 cores, 6/6).** 2,633,856 lines; the 299,472 with three sets within 5% were solved exactly: 294 double failures, 232 of them with the neutral earthed at the source only, 10 with one set binding both ways ($|c_S|$ gaps at most 0.028%, misses at most 0.043%). The third set is within 4.01% of the largest $|c_S|$; the smaller miss is at most 0.46% and the larger at most 2.63%. The second-order rule is right on 534 of the 588 directions.

## 6. Limitations

* A model evaluation, not measurements, with UNTRANSPOSED's model limitations: modified Carson equations with uniform earth, round conductors, no sheaths, armour or capacitance, DC resistances at 20 °C.
* The two certified racks are model geometries chosen by search, not standard constructions; unequal rack spacing is plausible on old open-wire lines but I have no data on how common it is.
* Certified at $s=230$ V only. Lemma 1's constant is not bounded uniformly, so Proposition 2 is a second-order statement, not a certified test.
* One segment, one customer per phase, unity power factor, $N\le B\le1$ V, as in R16.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `first_order_both.py`, which imports `return_split.py` and `binding_sets.py`).
* **GLOBAL.md:** the R16 evidence row and the Grid envelopes row updated in the same commit; BINDING_SETS's open question (1) is answered in the negative.
* **Next:** (1) partly answered by [FIRST_ORDER_WINDOW](FIRST_ORDER_WINDOW.md), which certifies a window in the neutral bound below which the rule is right in both directions, on every grid line at 220, 230 and 240 V; the fixed-bound condition below is still open. The original item: a certified window: bound Lemma 1's remainder with Proposition B(b)–(c) so that "no third set within $\delta$ of the largest $|c_S|$, and the top two not within a third-order gap $\varepsilon$" provably keeps the rule right in at least one direction (the gap condition is needed: §4's same-set cases have only two sets near the top); (2) a third-order rule for the 6 of 80 rack directions that second order misses; (3) BINDING_SETS's grid at 220 and 240 V (done in FIRST_ORDER_WINDOW); (4) measured phase impedance matrices of low-voltage lines, to see whether three-way near-ties occur in practice.
