# Grid envelopes: the return-path rule on the IEEE European LV Test Feeder

Status: **checked on benchmark data.** The hypotheses of the [RETURN_PATH.md](RETURN_PATH.md) ordering theorem are verified in exact rational arithmetic at every bus of the [IEEE European LV Test Feeder v2](https://cmte.ieee.org/pes-testfeeders/wp-content/uploads/sites/167/2017/08/European_LV_Test_Feeder_v2.zip) (lines only), plus a small extension of that theorem and floating-point solves at all 905 buses. Checker: [eu_return.py](eu_return.py) (standard library only, about 3 s, 11/11 checks; it pins the archive's sha256, as [eu_case.py](eu_case.py) does).

This is a model result about **one** three-phase prosumer at one bus of the benchmark with every other load idle, under the R1 assumptions of [THEOREM.md](THEOREM.md) (no reactive power, no other loads, no thermal limits, $N\le B\le1$ V). It says nothing about deployed feeders, adoption or emissions.

## Summary

1. **Exact reduction.** With one prosumer at bus $k$ and all other loads idle, the benchmark is exactly the RETURN_PATH model $V_i=su_i+aI_i+b\sum_jI_j$ with $a=Z_1(k)$ and $b=(Z_0(k)-Z_1(k))/3$, the path sums of the sequence impedances from the source to $k$. The reason is that all ten line codes are symmetric sequence impedances with $C_1=C_0=0$ and the line graph is a tree, so the series matrices along the path simply add.
2. **The benchmark's return paths are almost purely resistive.** For the four-core codes $b\approx(R_0-R_1)/3$ with return $X/R\le0.039$. At the 55 load buses the return $X/R$ is at most 0.0146 and $|b|/|a|\in[0.324,0.674]$.
3. **Small extension of the ordering theorem.** The sign condition $\mathrm{Im}\,b\ge0$ can be dropped: for any sign of $\mathrm{Im}\,b$, two phases give the worst import corner when $\cos\arg b\ge0.31$, and one phase gives the worst export corner when $\cos\arg b\ge0.35$ (§2).
4. **Consequence for the benchmark.** With the source at the 416 V busbar, all 905 non-source buses satisfy the theorem with $\cos\arg b\ge0.99989$. So at every bus one phase sets the export limit, which is the exact closed form $L_+$ of RETURN_PATH §4, and two phases set the import limit, for every $s\in[220,240]$ V and $B\le1$ V. Adding the 800 kVA delta–wye transformer and the 11 kV source keeps this at 900 of 905 buses, including all 55 load buses; the five buses outside the proof lie within 1.6 m of the transformer.
5. **REACTANCE's import flip cannot occur on this benchmark.** It needs a return-path $X/R$ above about 21 (RETURN_PATH §8). The largest value at a load bus is 0.0146 without and 0.116 with the transformer.
6. **The ordering matters by about 1 %.** In floating point at $s=230$ V, $B=1$ V, the two-phase import limit is 0.39–0.93 % below the one-phase import limit, and the two-phase export limit is 0.44–1.15 % above the one-phase export limit, across all 905 buses (lines only).
7. **The transformer terminals reverse the ordering, negligibly.** At bus 1 itself the delta–wye transformer gives $b=-Z_{\rm src}/3$ with $\mathrm{Re}\,b<0$. There one phase binds imports and two phases bind exports, by 0.02–0.03 %. No load is connected there.

## 1. Line codes and path sums

Per-kilometre values from `LineCodes.csv` ($\Omega$/km), with $a=R_1+iX_1$ and $b=((R_0-R_1)+i(X_0-X_1))/3$:

| code | $R_1$ | $X_1$ | $R_0$ | $X_0$ | $\mathrm{Re}\,b$ | $\mathrm{Im}\,b$ | $\lvert b\rvert/\lvert a\rvert$ | return $X/R$ |
|---|---|---|---|---|---|---|---|---|
| 2c_.007 | 3.970 | 0.0990 | 3.970 | 0.0990 | 0 | 0 | 0 | – |
| 2c_.0225 | 1.257 | 0.0850 | 1.257 | 0.0850 | 0 | 0 | 0 | – |
| 2c_16 | 1.150 | 0.0880 | 1.200 | 0.0880 | 0.0167 | 0 | 0.014 | 0 |
| 35_SAC_XSC | 0.868 | 0.0920 | 0.760 | 0.0920 | −0.0360 | 0 | 0.041 | 0 |
| 4c_.06 | 0.469 | 0.0750 | 1.581 | 0.0910 | 0.3707 | 0.0053 | 0.780 | 0.014 |
| 4c_.1 | 0.274 | 0.0730 | 0.959 | 0.0790 | 0.2283 | 0.0020 | 0.805 | 0.009 |
| 4c_.35 | 0.089 | 0.0675 | 0.319 | 0.0760 | 0.0767 | 0.0028 | 0.687 | 0.037 |
| 4c_185 | 0.166 | 0.0680 | 0.580 | 0.0780 | 0.1380 | 0.0033 | 0.770 | 0.024 |
| 4c_70 | 0.446 | 0.0710 | 1.505 | 0.0830 | 0.3530 | 0.0040 | 0.782 | 0.011 |
| 4c_95_SAC_XC | 0.322 | 0.0740 | 0.804 | 0.0930 | 0.1607 | 0.0063 | 0.487 | 0.039 |

Two codes have $Z_0=Z_1$ ($b=0$). On such a segment the phases decouple, $z_i=u_i\,y(\hat t_i)$ with $y=1+\zeta\hat t/\bar y$, and one or two active phases give exactly the same $|w|=|y(\hat t)-1|$, so neither corner is worse. One code has $R_0<R_1$, so $\mathrm{Re}\,b<0$; as a lone segment it would reverse both orderings at leading order (RETURN_PATH item 5). Neither matters at a bus, because every path from the source begins with four-core cable: the path sums satisfy $\mathrm{Re}\,a>0$, $\mathrm{Re}\,b>0$, $\mathrm{Im}\,b\ge0$, $0<|b|\le|a|$ and $\cos\arg b\ge0.999891$ (smallest at bus 234) at all 905 buses, and $|b|/|a|\le0.7943$. At the load buses $|a|$ ranges from 0.0228 $\Omega$ (bus 34) to 0.1293 $\Omega$ (bus 899).

**Idealisation.** The IEEE files give Kron-reduced sequence codes and connect loads phase to ground, so the zero-sequence data already contain the neutral and earth return. This note uses the data exactly as published, as [eu_dss.py](eu_dss.py) does; it does not model the neutral conductor or its grounding separately.

**With the transformer.** Following [eu_dss.py](eu_dss.py) (800 kVA, 11/0.416 kV, delta–wye, $X=4\%$, $R=0.4\%$; source $I_{sc3}=3$ kA with $X/R=4$), the transformer adds $0.000865+0.008653i$ $\Omega$ to both sequences, while the source ($0.000734+0.002937i$ $\Omega$ referred to 416 V) appears only in $Z_1$, because the delta winding blocks zero sequence. So $b$ gains $-Z_{\rm src}/3=-0.000245-0.000979i$ $\Omega$. Then 875 buses have $\mathrm{Im}\,b<0$ (53 of the 55 load buses), which is why §2 is needed. All buses beyond 1.6 m of cable have $\cos\arg b\ge0.972$ and $|b|/|a|\le0.7565$; buses 2–6 (1.10–1.56 m from the transformer) have $\cos\arg b$ between 0.145 and 0.301.

## 2. The ordering theorem for either sign of $\mathrm{Im}\,b$

Keep RETURN_PATH §1 except the sign of $\mathrm{Im}\,b$: $\mathrm{Re}\,a>0$, $0<|b|\le|a|$, $0<|\hat t|\le q$, $\varphi_b=\arg b$.

**Proposition.** If $\cos\varphi_b\ge0.31$ (return $|X|/R\le3.067$), the two-phase import corner has strictly larger $|w|$ than the one-phase import corner. If $\cos\varphi_b\ge0.35$, the one-phase export corner has strictly larger $|w|$ than the two-phase export corner.

*Proof.* Only one step of the RETURN_PATH §6 proof used $\mathrm{Im}\,b\ge0$: the sign of $(\mathrm{Im}\,\Gamma_2)^2-(\mathrm{Im}\,\Gamma_1)^2=\mathrm{Im}\,\gamma\,(2\,\mathrm{Im}\,\zeta+3\,\mathrm{Im}\,\gamma)$. For either sign its modulus is at most $|\beta|\,|\sin\varphi_b|(2+3|\beta|)\le5|\beta||\sin\varphi_b|$. As in the export half of that proof, the square-root bracket is then at least $-\sigma|\beta||\sin\varphi_b|m^2$ with $\sigma=5m_{\max}/(2c_0)=0.03804$, for imports and exports alike. The import step becomes $m_{\Gamma_2}(\tau)-m_{\Gamma_1}(\tau)\ge|\beta|\tau^2(\cos\varphi_b-\sigma|\sin\varphi_b|)$; it still uses $0<\nu_{\Gamma_2}'\le1$ and $\nu_{\Gamma_1}(m)\le m$, which need only $\mathrm{Re}\,\Gamma_1,\mathrm{Re}\,\Gamma_2>0$, true because $\mathrm{Re}\,b>0$. The checker gives $0.31-\sigma\sqrt{1-0.31^2}=0.2738>K_eq=0.2659$ and, for exports, $0.35-\sigma\sqrt{1-0.35^2}=0.3144>0.3084$ in exact rationals. All other constants ($K_e=18.860$, the location radius, the one-phase branches) used only $|\beta|\le1$ and $|\Gamma|\le3$. $\square$

This replaces the by-hand remark after RETURN_PATH §6. For $\mathrm{Im}\,b\ge0$ the sharper import threshold 0.27 of RETURN_PATH still applies. A floating-point test of 800 random lines with $\mathrm{Im}\,b<0$ inside these thresholds found no violation.

## 3. Limits at the load buses

Per-phase limits at $s=230$ V, $B=1$ V, lines only (floating point; the export value is the exact closed form):

| bus | $\lvert a\rvert$ ($\Omega$) | export limit (one phase) | import limit (two phases) | one-phase import limit |
|---|---|---|---|---|
| 34 (nearest) | 0.02284 | 30 741 W | 29 559 W | 29 685 W |
| 406 (median) | 0.07595 | 9 274 W | 8 833 W | 8 897 W |
| 899 (farthest) | 0.12932 | 5 449 W | 5 183 W | 5 223 W |

These are imbalance limits only. They are not hosting capacities: the model has no thermal limits, no other customers and no voltage control, and $B=1$ V is R1's illustrative bound.

## 4. How it was checked

* **Exact rationals (Part A, Part B):** the two thresholds of §2, and at every bus (lines only) the hypotheses $\mathrm{Re}\,a>0$, $\mathrm{Re}\,b>0$, $\mathrm{Im}\,b\ge0$, $0<|b|^2\le|a|^2$ and $(\mathrm{Re}\,b)^2\ge0.35^2|b|^2$, computed from the CSV decimals as fractions; also that the 905 lines form a tree spanning all 906 buses and that every code has zero capacitance.
* **Floating point (Part C):** the same hypotheses with the transformer and source, whose impedances involve $\sqrt3$ and $\sqrt{17}$.
* **Floating point (Part D):** at all 905 buses, for both variants, the two-phase limits by bisection on the full three-phase fixed point and the one-phase limits from the closed form; and the reversed ordering at bus 1.

## 5. Limitations

* One prosumer at a time. With several prosumers on different buses the shared upstream impedance couples them, and the single-bus reduction no longer applies.
* The theorem's model is R1's: real power only, $N=|u^TV|/3\le B\le1$ V, voltages in [200, 260] V, no thermal limits.
* The data are the benchmark's published Kron-reduced codes. Whether field cables or overhead lines elsewhere have strongly reactive or larger-than-phase return paths ($|b|>|a|$) was not checked; for $|b|>|a|$ the constants would need to be redone (RETURN_PATH §11).
* The line codes are sequence impedances, so they describe transposed lines. [UNTRANSPOSED](UNTRANSPOSED.md) finds that the asymmetry of real four-core cables lowers these imbalance limits by 2–34% and changes which phases bind, which the benchmark data cannot represent.
* The transformer model follows eu_dss.py; the 11 kV source's $X/R=4$ is an assumption there, not a value in the benchmark files.

## Handoff

* **Changed:** new files EU_RETURN.md and eu_return.py in grid-envelopes. Nothing else edited.
* **GLOBAL.md (done 16 December 2026: recorded as R16; the suggestion below is kept for reference):** an agent with edit rights could add under the grid-envelopes row, after the RETURN_PATH entry: "EU_RETURN: on the IEEE European LV Test Feeder every bus (one prosumer, others idle) reduces exactly to RETURN_PATH's model; the return paths are almost resistive (return X/R ≤ 0.0146 at load buses), so the ordering theorem (extended to either sign of Im b) proves one phase binds exports and two phases bind imports at all 905 buses (900 with the transformer); the REACTANCE import flip cannot occur there; the ordering changes the limits by about 1 %."
* **Uncertain:** the transformer variant's floating-point checks; real return-path data beyond this benchmark.
* **Next questions:** several prosumers on one radial feeder (which joint corners are worst); the $|b|\le2|a|$ constants for reduced neutrals; field data on LV return-path impedance.
