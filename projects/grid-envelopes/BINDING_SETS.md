# BINDING_SETS: which phases bind, certified on every real line geometry

[Return split](RETURN_SPLIT.md) · [Corner reduction for untransposed lines](UNTRANSPOSED_CORNERS.md) · [Untransposed lines](UNTRANSPOSED.md) · [Checker](binding_sets.py)

16 December 2026 · AI-authored proofs and model evaluation (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used.

Status: Lemmas 1 and 2 are proved in §1 and §2. The binding phase set is **certified** in rational interval arithmetic at 230 V for every one of UNTRANSPOSED's 28,320 lines, exports and imports, and the binding cyclic class for each line's transposed equivalent (§4). Comparisons with the first- and second-order rules use floating-point sensitivities against the certified sets and are labelled as such. Checker: [binding_sets.py](binding_sets.py), which uses [return_split.py](return_split.py) from the same folder (standard library only, about 45 s for Parts A–C, 9/9 checks; `--grid` certifies the whole grid in about 1 h on one core and can run in shards).

This is a model result about one line segment with one single-phase prosumer per phase, as in R16 and [UNTRANSPOSED](UNTRANSPOSED.md). It says nothing about deployed feeders, adoption or emissions.

## Claim

1. **A short piece of each vertex ray certifies the binding phases (Lemma 1, proved).** Once Theorem A′ holds and $E^*$ is bracketed in $[e_{lo},e_{up}]$, a phase set $S^*$ is the only one with $N=B$ on the limit box as soon as every other vertex ray has $N<B$ on $[e_{lo},e_{up}]$. [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) and [RETURN_SPLIT](RETURN_SPLIT.md) certified binding sets by keeping every other vertex ray below $B$ on the whole segment $[0,e_{up}]$, with Proposition B's brackets (which need a clear first-order gap) or with interval boxes along the ray (hundreds per ray on heavy-return lines). The short piece needs one box.
2. **On a transposed line the three single phases tie, and so do the three pairs (Lemma 2, proved).** Relabeling the phases cyclically maps every operating point to an operating point and multiplies $w$ by $\omega^2$. So on a transposed line the only question is whether single phases or pairs bind.
3. **Certified on the whole grid at 230 V.** All 56,640 untransposed line-directions get a certified binding set and all 56,640 transposed equivalents a certified binding class.
   * *Transposed equivalents:* one export with two imports (R16's pattern) on all 28,320 lines, including the 1,914 with $|b_{eq}/a_{eq}|>2$, the range where R16 proved nothing about which vertex binds. This is a certificate on these geometries at 230 V, not a proof for all lines in that range.
   * *Untransposed lines:* exports and imports bind the same phase set on 27,057 of the 28,320 lines (95.5%). On 1,176 lines one phase binds for exports and a pair containing it for imports, which is R16's pattern; on 87 lines, all vertical racks with the neutral earthed along the line, two different pairs bind. Exports bind one phase on 13,383 lines and two on 14,937; imports one on 12,207 and two on 16,113; all three phases never bind.
4. **The first-order rule fails exactly where exports and imports differ (floating-point comparison).** UNTRANSPOSED's rule (the set with the largest first-order sensitivity $|c_S|$ binds) is right in both directions on all 27,057 lines where the two directions agree, and right in exactly one direction on each of the other 1,263. On those 1,263 line-directions it misses by $|c_S|$ gaps of up to 2.22% (a source-earthed Al 35/16 mm² vertical rack at 50 Hz), and its set's vertex-ray limit lies up to 3.46% above the certified $E^*$ (150 line-directions above 1%). Most failures are not heavy-return lines: 813 have $|b_{eq}/a_{eq}|\le1$. The second-order expansion of [UNTRANSPOSED_CORNERS Proposition B](UNTRANSPOSED_CORNERS.md#3-two-sided-vertex-ray-limits) still misses 414.

Claim 4 is a property of the grid's geometries: [FIRST_ORDER_BOTH](FIRST_ORDER_BOTH.md) certifies two racks with unequal spacing where the rule fails in both directions.

This sharpens two earlier statements. UNTRANSPOSED's "the same phases bind for exports and imports" holds on 95.5% of the grid, and its first-order rule needs a gap above 2.22% to be safe at 230 V. UNTRANSPOSED_CORNERS's floating-point survey saw only three reversals because the others were among its 5,058 undecided line-directions.

## 1. Lemma 1: the short piece of a vertex ray

Model and notation are those of [UNTRANSPOSED_CORNERS §1](UNTRANSPOSED_CORNERS.md#1-model) and [RETURN_SPLIT §2](RETURN_SPLIT.md#2-theorem-a): $T_\sigma(q)$ is the export ($\sigma=+1$) or import ($\sigma=-1$) box of side $q$, its vertices are $q\sigma\mathbf 1_S$, and $E^*$ is the largest side for which every point of the box has $N\le B$.

**Lemma 1.** Suppose Theorem A′ holds on $T_\sigma(q)$. Let $0<e_{lo}<e_{up}\le q$, let $\mathcal C$ be a set of nonempty phase sets, and suppose

1. $N>B$ at some vertex $e_{up}\sigma\mathbf 1_S$ with $S\in\mathcal C$;
2. $N\le B$ at all seven vertices $e_{lo}\sigma\mathbf 1_S$;
3. for every nonempty $S\notin\mathcal C$, $N<B$ at every point $\lambda\sigma\mathbf 1_S$ with $e_{lo}\le\lambda\le e_{up}$.

Then $e_{lo}\le E^*<e_{up}$, and on $T_\sigma(E^*)$ the bound $N=B$ is reached at some vertex $E^*\sigma\mathbf 1_S$ with $S\in\mathcal C$ and at no other point of the box.

*Proof.* By Theorem A′'s corollary a box $T_\sigma(q')$ with $q'\le q$ satisfies $N\le B$ everywhere exactly when its seven vertices do. By (2) this holds for $q'=e_{lo}$, so $E^*\ge e_{lo}$; by (1) it fails for $e_{up}$, so $E^*<e_{up}\le q$. The acceptable root depends continuously on $t$, so $m(q')=\max_{T_\sigma(q')}N$ is continuous and nondecreasing. Hence $m(E^*)\le B$, and $m(E^*)<B$ would make a slightly larger box admissible, so $m(E^*)=B$. Theorem A′ makes $N^2$ strictly convex in each coordinate, so a maximum over the box is attained only at vertices: at a point with a coordinate strictly inside its range, moving that coordinate one way would increase $N^2$. The vertex $0$ has $N=0$, and every vertex $E^*\sigma\mathbf 1_S$ with $S\notin\mathcal C$ has $N<B$ by (3), since $E^*\in[e_{lo},e_{up}]$. So the maximum $B$ is attained only at vertices with $S\in\mathcal C$. $\square$

With $\mathcal C=\{S^*\}$ this certifies that $S^*$ alone binds. In rational arithmetic, (1)–(3) are the root enclosures of RETURN_SPLIT §3 at the two vertices and over the segment, one interval box each. The segment is short (relative width $4\cdot10^{-5}$), so the interval evaluation loses almost nothing. Where two vertex-ray limits are closer than the bracket, the checker narrows it to $4\cdot10^{-7}$ and then $4\cdot10^{-9}$.

## 2. Lemma 2: cyclic symmetry of transposed lines

Let $P$ be the cyclic shift $(Px)_i=x_{i+1}$ (indices mod 3), so that $P$ maps the vertex $\lambda\sigma\mathbf 1_S$ to $\lambda\sigma\mathbf 1_{S-1}$.

**Lemma 2.** Let $\hat Z$ be circulant, $P\hat Z=\hat ZP$, as for the transposed equivalent $a_{eq}I+b_{eq}\mathbf 1\mathbf 1^T$ in hat units. If $z$ is the acceptable root for the powers $t$, then $z'=\omega Pz$ is the acceptable root for $Pt$, and $w(Pt)=\omega^2w(t)$. So $N$ is unchanged by relabeling the phases cyclically, and the three single phases have equal vertex-ray limits, as do the three pairs.

*Proof.* For $u=(1,\omega^2,\omega)$, $u_{i+1}=\omega^2u_i$, so $Pu=\omega^2u$ and $P^{-1}u=\omega u$. Write $\hat h=t/\bar z$. Then
$$z'=\omega Pu+\omega P\hat Z\hat h=u+\hat Z(\omega P\hat h),$$
and $(Pt)_i/\overline{z'_i}=t_{i+1}/(\bar\omega\,\overline{z_{i+1}})=\omega\hat h_{i+1}$, so $\omega P\hat h$ is exactly the scaled current of $z'$ under $Pt$, and $z'$ solves the equation for $Pt$. Its distance from $u$ is the same as for $z$, $|z'_i-u_i|=|\omega z_{i+1}-u_i|=|z_{i+1}-\omega^2u_i|=|z_{i+1}-u_{i+1}|$, so $z'$ lies in the uniqueness ball and is the acceptable root. Finally $w(Pt)=u^Tz'=\omega\sum_iu_iz_{i+1}=\omega\sum_ju_{j-1}z_j=\omega^2w(t)$. $\square$

The checker forms each transposed equivalent exactly circulant from the rounded matrix, so the lemma applies to the certified model, and it certifies the class with $\mathcal C$ the cyclic orbit of the binding set. Untransposed lines have no such symmetry; their sets are certified individually.

## 3. Four line-directions, certified

$B=1$ V, $s=230$ V, $E^*$ in hat units with endpoints rounded outward.

| | Line | Direction | $E^*$ | Binds | Largest $\lvert c_S\rvert$ | Second-order rule |
|---|---|---|---|---|---|---|
| B1 | Al 25 mm² vertical rack, neutral earthed along the line, $\rho=10$ Ω·m, 50 Hz | imports | [0.012486207, 0.012486213] | phases 2 and 3 | phase 2, by 0.12% | phases 2 and 3 |
| B2 | Al 4-core 185/50 mm² cable, neutral earthed at the source, 60 Hz (H5 of RETURN_SPLIT) | exports | [0.011362500, 0.011362970] | phase 1 | phases 1 and 3, by 1.76% | phases 1 and 3 |
| B3 | Al 4-core 150/150 mm² cable, neutral earthed at the source, 60 Hz | exports | [0.011383720, 0.011384190] | phase 1 | phase 1 | phase 1 |
| | | imports | [0.010927790, 0.010928230] | phases 1 and 3 | phase 1, by 0.38% | phases 1 and 3 |
| B4 | transposed equivalent of RETURN_SPLIT's H1 ($\lvert b_{eq}/a_{eq}\rvert=4.57$) | exports | [0.013978850, 0.013979410] | every single phase, no pair | (tie) | |
| | | imports | [0.011676130, 0.011676610] | every pair, no single phase | (tie) | |

B1 is the grid's closest call: the next vertex-ray limit is only $5.5\cdot10^{-6}$ (relative) above $E^*$, and the certificate needs the $4\cdot10^{-7}$ bracket. The same rack binds phase 2 alone for exports. B3 shows R16's pattern, one export with two imports, on an untransposed cable.

**Why the second order is not enough.** On B2 the vertex-ray limits (floating point, hat units) are

| Set | $k/\lvert c_S\rvert$ | Second order, exports | Exact, exports | Second order, imports | Exact, imports |
|---|---|---|---|---|---|
| phase 1 | 0.010855 | 0.011364 | 0.011363 | 0.010346 | 0.010345 |
| phases 1 and 3 | 0.010667 | 0.011332 | 0.011423 | 0.010003 | 0.010073 |

The second-order term of Proposition B moves the limits by 5–6%, up for exports and down for imports. For the single phase the expansion is then accurate to $10^{-4}$, but for the pair the third-order term adds another 0.8% for exports (0.7% for imports), enough to put the pair behind the single phase for exports.

## 4. The whole grid, certified

`binding_sets.py --grid` certifies, for each of the 28,320 lines at $s=230$ V and $B=1$ V, Theorem A′ on $T_\sigma(q)$ and conditions (1)–(3) of Lemma 1 for the line (with $\mathcal C$ the binding set) and for its transposed equivalent (with $\mathcal C$ the binding cyclic class), exports and imports. All 113,280 pass: 113,113 with the first bracket and 167 with the second.

| Line type | Earthing | Lines | Exports bind one phase | Imports bind one phase | Exports and imports differ | Largest $\lvert c_S\rvert$ gap where the first-order rule fails | Its overstatement of $E^*$ |
|---|---|---|---|---|---|---|---|
| four-core cable | source only | 1,296 | 780 | 666 | 114 | 1.76% | 3.46% |
| four-core cable | along the line | 5,184 | 3,702 | 3,636 | 66 | 0.41% | 0.40% |
| aerial bundle | source only | 336 | 336 | 330 | 6 | 0.56% | 0.36% |
| aerial bundle | along the line | 1,344 | 1,344 | 1,344 | 0 | | |
| vertical rack | source only | 2,688 | 1,392 | 1,344 | 48 | 2.22% | 1.34% |
| vertical rack | along the line | 10,752 | 2,877 | 2,553 | 411 (87 with two pairs) | 0.42% | 0.43% |
| square open wire | source only | 1,344 | 504 | 96 | 408 | 1.66% | 2.23% |
| square open wire | along the line | 5,376 | 2,448 | 2,238 | 210 | 0.30% | 0.40% |

Where they differ, the first-order rule fails for exports on 657 lines and for imports on 606. By return coupling, the 1,263 failures split into 813 with $|b_{eq}/a_{eq}|\le1$, 282 in $(1,2]$, 108 in $(2,3.4)$ and 60 at $3.4$ or above (RETURN_SPLIT's H4 and H5 among them). The overstatement column compares the floating-point vertex-ray limit of the rule's set with $E^*$.

## 5. How this was checked

* **Part A (floating point).** A1: on 20 random transposed equivalents, $|w|$ at 200 random points is unchanged by the cyclic relabeling to $10^{-12}$ (the solver's tolerance). A2: on 12 random lines, all six vertex rays and both directions, the remainder of the second-order expansion divided by $\lambda^3$ changes by at most 2.3% between $\lambda=0.004$, 0.002 and 0.001, which checks the coefficient $w_2$ used for the second-order rule.
* **Part B (exact).** The six certificates of §3.
* **Part C (exact).** All 288 lines with $|b_{eq}/a_{eq}|\ge3.4$: every binding set and class certified; one export with two imports on 60 of the untransposed lines and on all 288 transposed equivalents.
* **Grid (exact, `--grid`).** All 28,320 lines (§4), run here in three shards and merged with `--summary`. A sample of 25 lines rerun with the final script gave identical certificates.

## 6. Limitations

* A model evaluation, not measurements, with UNTRANSPOSED's model limitations: modified Carson equations with uniform earth, round touching cores for sector-shaped cores, no sheaths, armour or capacitance, DC resistances at 20 °C.
* Certified at $s=230$ V only. The binding set can change with $s$ only through $k=3B/s$, and the near-ties (167 line-directions needed the narrower bracket) may change at 220 or 240 V. [FIRST_ORDER_WINDOW](FIRST_ORDER_WINDOW.md) certifies the binding sets at 220 and 240 V: they differ between the two on 135 line-directions.
* The comparisons with the first- and second-order rules use floating-point $|c_S|$ and vertex-ray limits; the binding sets they are compared with are certified.
* One segment, one customer per phase, unity power factor, $N\le B\le1$ V, as in R16.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `binding_sets.py`, which imports `return_split.py`).
* **GLOBAL.md:** the R16 evidence row and the Grid envelopes row updated in the same commit. UNTRANSPOSED_CORNERS's open question of which vertex binds at first-order near-ties is settled on the grid at 230 V, and R16's question for $2|a|<|b|\le4.57|a|$ is settled on the grid's transposed equivalents at 230 V.
* **Next:** (1) answered in the negative by [FIRST_ORDER_BOTH](FIRST_ORDER_BOTH.md): off the grid the rule can fail in both directions (certified on two racks), because two different sets can win the two directions; the argument below only excludes one set winning both. The original note: to second order the export and import limits move by $\mp k^2\operatorname{Re}(\bar c_Sw_2)/(2|c_S|^4)$, so their mean is $k/|c_S|$ up to third order, but the third-order term is large for pairs on heavy-return lines; (2) done in [FIRST_ORDER_WINDOW](FIRST_ORDER_WINDOW.md) (binding sets certified at 220 and 240 V too); (3) a gap condition on $|c_S|$ that is safe at 230 V must allow at least 2.22%; [FIRST_ORDER_WINDOW](FIRST_ORDER_WINDOW.md) gives one in terms of $c_S$, $w_2$ and a third-order bound together, as a window in the neutral bound; (4) measured phase impedance matrices of low-voltage cables and feeders with several sections.
