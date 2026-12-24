# GEIS_SCHROER: measured German low-voltage cables sit well inside the proved return-path region

[Return X/R of real lines](RETURN_XR.md) · [Literature check](LV_IMPEDANCE_LITERATURE.md) · [Return path](RETURN_PATH.md) · [Untransposed lines](UNTRANSPOSED.md) · [Checker](geis_schroer.py)

24 December 2026. AI check of public data, without independent review.

**A laboratory-measured NAYY-J 4×150 cable has coupling ratio $g=|b|/|a|=1.015$ and return X/R $=0.336$ at 50 Hz (at most 0.375 with every error bar at its worst). The proved bound for "two imports bind" there is 15.78.** The other four cable types in the paper, from calculated parameters, have $g\le1.48$ and return X/R $\le0.13$ when the return current stays in the cable. Adding an earth path through a model raises the largest X/R to 2.4, still far inside.

Two limits matter most. Only one cable is measured completely enough to give both $a$ and $b$. And the paper did not measure a ground-return impedance, so the earth results below are part model.

## 1. What the paper's numbers are

Source: Geis-Schroer et al., "Modeling of German Low Voltage Cables with Ground Return Path", *Energies* 2021, 14(5), 1265, [doi:10.3390/en14051265](https://doi.org/10.3390/en14051265), CC BY 4.0. The PDF was opened from `https://www.mdpi.com/1996-1073/14/5/1265/pdf` on 24 December 2026 (34 pages).

* They are **conductor resistances and self and mutual inductances**, entries of a 4×4 or 5×5 primitive matrix. They are not sequence or loop impedances, so $b=(Z_0-Z_1)/3$ cannot be applied to them directly.
* **Table A1 (p. 32) is calculated**, at 20 °C. Resistances come from a handbook, inductances from geometric mean distances. It is not finite-element output.
* **The measurements are in Figures 13, 15 and 16.** One conductor carried about 30 A, and the voltages on it and on a second, unloaded conductor were recorded (§4.3.1, Eqs. 25–27). No earth current was involved.
* The inductances use a 1 m reference distance, $L=\frac{\mu_0}{2\pi}\ln\frac1D$. Only differences have physical meaning unless an earth model is added.

| Cable | Self R and L | Mutual L | $a$ and $b$ fully measured? |
|---|---|---|---|
| A: NAYY-J 4×150, about 100 m | measured, Figs. 13, 16 | measured, Fig. 15a | yes, except mutual resistance |
| B: NAYY-J 4×50, about 25 m | not shown | described as very similar to C | no |
| C: NAYCWY 4×50 SE/25, about 25 m | not shown | measured, Fig. 15b | no |
| D: NAYCWY 3×50 SE/50, about 25 m | not shown | measured, Fig. 15c | no |

## 2. Transcribed parameters

**Calculated (Table A1, p. 32; 20 °C, 50 Hz).** Ranges are the paper's insulation tolerances. C is a sector core, S the concentric copper conductor, HV adjacent cores, Diag opposite cores.

| Cable | $R_{CC}$ (Ω/km) | $R_{SS}$ (Ω/km) | $L_{CC}$ (mH/km) | $L_{SS}$ (mH/km) | $L_{HV}$ (mH/km) | $L_{Diag}$ (mH/km) | $L_{CS}$ (mH/km) |
|---|---:|---:|---:|---:|---:|---:|---:|
| NAYY-J 4×50 SE | 0.641 | – | 1.168 | – | 0.940–0.951 | 0.871–0.882 | – |
| NAYY-J 4×150 SE | 0.207 | – | 1.058 | – | 0.848–0.856 | 0.779–0.787 | – |
| NAYCWY 3×50 SE/50 | 0.641 | 0.641 | 1.168 | 0.909–0.919 | 0.940–0.951 | – | 0.909–0.919 |
| NAYCWY 3×150 SE/95 | 0.207 | 0.320 | 1.058 | 0.819–0.827 | 0.847–0.855 | – | 0.819–0.827 |
| NAYCWY 4×50 SE/25 | 0.641 | 1.20 | 1.168 | 0.882–0.892 | 0.940–0.951 | 0.871–0.882 | 0.882–0.892 |

**Measured, 50 Hz.** The paper prints no numbers for these. The figures are vector graphics, so the values are marker centres converted with the axis ticks.

| Cable | Quantity | Values | Error bar | Source |
|---|---|---|---:|---|
| A (24 ± 2 °C) | R of a, b, c, n (Ω/km) | 0.2229, 0.2239, 0.2221, 0.2269 | ±0.0023 | Fig. 13, p. 19 |
| A | self L of a, b, c, n (mH/km) | 1.1655, 1.1662, 1.1677, 1.1709 | ±0.011 | Fig. 16, p. 22 |
| A | mutual L of ab, bc, an, cn (mH/km) | 0.9468, 0.9477, 0.9498, 0.9486 | ±0.005 | Fig. 15a, p. 21 |
| A | mutual L of ac, bn (mH/km) | 0.8767, 0.8802 | ±0.005 | Fig. 15a, p. 21 |
| C | mutual L of ab, bc, an, cn (mH/km) | 0.9681, 0.9727, 0.9750, 0.9755 | ±0.011 | Fig. 15b, p. 21 |
| C | mutual L of ac, bn (mH/km) | 0.9015, 0.9024 | ±0.010 | Fig. 15b, p. 21 |
| C | mutual L of aS, bS, cS, nS (mH/km) | 0.9163, 0.9177, 0.9201, 0.9201 | ±0.010 | Fig. 15b, p. 21 |
| D | mutual L of ab, bc, ac (mH/km) | 0.9172, 0.9145, 0.9145 | ±0.010 | Fig. 15c, p. 21 |
| D | mutual L of aS, bS, cS (mH/km) | 0.8890, 0.8889, 0.8843 | ±0.010 | Fig. 15c, p. 21 |

The readings reproduce the paper's own text: measured resistance up to 8% above calculated (7.8% here), about 2% between conductors c and n (2.1%), and mutual inductances 3–4% above calculated for cable C (2.9%). One sentence in the paper assigns the largest offset, about 10%, to cable D and then says D's deviation is negative. In Figure 15 the large offset is cable A's (+11.3%) and D's is −3.2%.

## 3. From conductor values to $a$ and $b$

With the return current in the cable's neutral n, $I_n=-\sum_jI_j$, and the phase-to-neutral voltage changes by $\sum_jZ'_{ij}I_j$ with $Z'_{ij}=Z_{ij}-Z_{in}-Z_{nj}+Z_{nn}$. Averaging over the phases (the transposed equivalent) gives
$$a=R_p+j\omega(L_p-L_{pp}),\qquad b=R_n+j\omega(L_{pp}+L_n-2L_{pn}),$$
where $L_{pp}$ and $L_{pn}$ are mean phase-phase and phase-neutral mutual inductances. An offset common to every inductance cancels in both. For a concentric return, n is S. For core n bonded to S at both ends, the script solves for the current split. With earth in parallel it uses RETURN_XR's electrode formula, which check A1 reproduces.

## 4. Results

**Return current in the cable only** (two values are the low and high tolerance ends):

| Cable and return | Basis | $a$ (Ω/km) | $b$ (Ω/km) | $g$ | Return X/R |
|---|---|---|---|---:|---:|
| NAYY-J 4×150, core n | **measured** (A) | 0.2230 + 0.0762j | 0.2269 + 0.0761j | 1.015 | 0.336 |
| NAYY-J 4×150, core n | calculated | 0.2070 + 0.0707j to 0.0732j | same as $a$ | 1.000 | 0.341–0.354 |
| NAYY-J 4×50, core n | calculated | 0.6410 + 0.0754j to 0.0789j | same as $a$ | 1.000 | 0.118–0.123 |
| NAYCWY 4×50 SE/25, core n | calculated | 0.6410 + 0.0754j to 0.0789j | same as $a$ | 1.000 | 0.118–0.123 |
| NAYCWY 4×50 SE/25, core n bonded to S | calculated | 0.6411 + 0.0754j to 0.0788j | 0.419 + 0.0334j to 0.0348j | 0.651 | 0.080–0.083 |
| NAYCWY 3×50 SE/50, concentric | calculated | 0.6410 + 0.0682j to 0.0716j | 0.6410 + 0.0097j to 0.0101j | 0.994–0.995 | 0.015–0.016 |
| NAYCWY 3×50 SE/50, concentric | hybrid (D): measured mutuals, Table A1 for the rest, $L_{SS}=L_{CS}$ | 0.6410 + 0.0682j | 0.6410 + 0.0088j | 0.994 | 0.014 |
| NAYCWY 3×150 SE/95, concentric | calculated | 0.2070 + 0.0638j to 0.0663j | 0.3200 + 0.0088j | 1.473–1.478 | 0.027 |

For cable A, moving every quantity independently to the ends of its error bar gives $g$ 0.980–1.053 and X/R 0.297–0.375. Between 47 and 57 Hz, X/R rescaled to 50 Hz stays within 0.332–0.338.

**With earth in parallel (hybrid: cable data plus an earth model).** Electrode resistance runs from zero to effectively open. "Carson" uses 10 to $10^4$ Ωm. "Point ground" treats earth as one node with no impedance of its own, which is the paper's preferred model (§3.3).

| Cable | $g$, Carson | X/R, Carson | $g$, point ground | X/R, point ground |
|---|---:|---:|---:|---:|
| NAYY-J 4×150 (measured matrix) | 0.81–1.02 | 0.33–0.70 | 0.63–1.02 | 0.31–1.20 |
| NAYY-J 4×150 (calculated) | 0.80–1.00 | 0.33–0.71 | 0.61–1.00 | 0.32–1.25 |
| NAYY-J 4×50, and NAYCWY 4×50 SE/25 with S unused | 0.60–1.00 | 0.11–1.05 | 0.37–1.00 | 0.11–2.38 |
| NAYCWY 4×50 SE/25, n bonded to S | 0.47–0.65 | 0.08–0.71 | 0.33–0.65 | 0.08–1.59 |
| NAYCWY 3×50 SE/50 | 0.62–1.00 | 0.02–0.95 | 0.39–1.00 | 0.02–2.34 |
| NAYCWY 3×150 SE/95 | 1.15–1.48 | 0.03–0.53 | 0.84–1.48 | 0.03–1.31 |

The largest X/R always occurs with zero electrode resistance. With the paper's 2 Ω substation and 6 Ω building electrodes on a 130 m run, cable A moves only to $g=1.012$ and X/R 0.334.

## 5. Against the proved region and RETURN_XR

* **Proved region.** Every row has $g\le1.48$, below 4.57, 5.294 and 5.912. For $g\le2$ the proved return X/R bounds are 19.79, 15.78 and 13.29 (for $g$ up to 1, 1.5 and 2, at 220 V). The largest value here is 2.38, at $g=0.39$, where the bound is 19.79.
* **Same cable, Carson model.** RETURN_XR's round-core geometry gives $g=1.000$ for Al 4×150 and return X/R 0.362 (1 mm insulation) or 0.397 (2 mm), against 0.336 measured. The model is 8–18% high, for two reasons. The measured AC resistance is higher, and at 2 mm the round-core reactance is too (0.0818 against 0.0761 Ω/km; 0.0746 at 1 mm). For Al 4×50 it gives 0.125–0.142 against the paper's calculated 0.118–0.123. So here RETURN_XR errs on the side it intended.
* **A layout RETURN_XR did not cover.** Three cores inside a concentric return have X/R 0.014–0.027, below RETURN_XR's smallest value (0.054). The concentric conductor surrounds the phases, so its loop reactance nearly vanishes. This is similar in size to the IEEE European feeder's 0.009–0.039 ([EU_RETURN](EU_RETURN.md)).

## 6. Phase asymmetry

Cable A gives a full untransposed inductance matrix. The measured difference between adjacent and opposite mutual inductance is 0.0698 mH/km (0.0709 for cable C). [UNTRANSPOSED](UNTRANSPOSED.md)'s square geometry assumes $0.2\ln\sqrt2=0.0693$. The largest first-order sensitivity $|c_S|$ is 1.143–1.144 for the two phase sequences, against 1.150 for the Carson cable, so to first order the transposed model overstates this cable's limit by about 14%.

The most sensitive set is one phase, the one that leads the phase opposite the neutral by 120°, and it leads the next set by 3.1–3.8%. It stayed in front in all but 2 of 8,000 random draws inside the error bars. This one cable is therefore not a near-tie of the kind that narrows [FIRST_ORDER_WINDOW](FIRST_ORDER_WINDOW.md)'s window; §9 computes the window and the certified limits.

## 7. Limits

* One complete measured cable, in a U-bend, with one conductor loaded at a time. The authors attribute the raised AC resistance partly to eddy currents in the idle conductors.
* Mutual resistances are not reported and are set to zero here. If eddy currents contribute to them, $\mathrm{Re}\,b$ and $\mathrm{Re}\,a$ shift. Reaching X/R 15.78 would need $\mathrm{Re}\,b$ to fall from 0.227 to about 0.005 Ω/km.
* Cable D's row assumes the concentric conductor's self inductance equals its mutual inductance to the cores (the paper's Eq. 21). It was not measured. The measured difference $L_{pp}-L_{pS}$ is 0.028 mH/km against 0.031–0.032 calculated, less than one error bar.
* No ground-return impedance was measured. The paper's field data (§2) are currents: the residual, theoretical ground current was 6–93% of the PEN current on single feeders. That shows the earth path matters but gives no $b$.
* Bonded water pipes, armour and neighbouring feeders are not represented, so RETURN_XR's open case of many parallel metallic paths is still open.
* This concerns line parameters only. It says nothing about adoption or emissions.

## 8. Reproduce

`python3 geis_schroer.py` (standard library, under 1 s, 9/9 checks). It holds the transcribed numbers with their table or figure, rebuilds every derived value above and asserts the headline claims.

To repeat the figure readings, run `pdftocairo -svg` on PDF pages 19, 21 and 22, take the centre of each filled marker, and scale it with the axis tick lines. The PDF used has SHA-256 `d318200230e67f893dd8c8408d9db7903f2128b2e3584b4b269ab81b576e3481` (`energies-14-01265-v2.pdf` from `mdpi-res.com`). The article page now serves a later file (SHA-256 starting `8d93d163`) whose extracted text differs only by a corrected typo in reference 34.

## 9. Certified limits for the measured cable

**At 230 V and a 1 V negative-sequence bound, the measured cable allows 2.617 kW·km of export and 2.505 kW·km of import per phase. Its transposed equivalent would allow 3.001 and 2.824, which is 14.7% and 12.7% too much.** One core sets both limits alone. Moving every measured value to the ends of its error bar keeps the overstatement between 8.9% and 19.2%.

**Convention.** One segment, unity power factor, one customer per phase, each phase free to take any power from zero to the limit, source voltage $s$, $B=1$ V, voltage band 200–260 V, return current in core n only (no earth path). As in [UNTRANSPOSED §1](UNTRANSPOSED.md#1-model), the model fixes no line length. The project's 28,320-line grid is in length-free units, and only power times length matters, so limits are given in kW·km per phase. Divide by 0.3 for the project's 300 m example segment: 8.72 kW export and 8.35 kW import.

**Phase sequence.** The six core-to-phase assignments give only two cases, the two rotation senses. Below, "a-b-c" puts source phases 1, 2, 3 on cores a, b, c. The sequence c-b-a moves the measured cable's limits by less than 0.1%, and core c then takes the role of core a.

### Comparison at 230 V, sequence a-b-c

| Matrix | Export limit (kW·km) | Import limit (kW·km) | Binding core, both directions | Transposed export / import | Overstatement, export / import | $\max_S\lvert c_S\rvert$ |
|---|---:|---:|---|---:|---:|---:|
| **Measured** | **2.617** | **2.505** | a alone | 3.001 / 2.824 | **14.7% / 12.7%** | 1.143 |
| Calculated (Table A1), low to high tolerance | 2.782–2.789 | 2.666–2.673 | a alone | 3.220–3.232 / 3.032–3.043 | 15.7–15.9% / 13.7–13.9% | 1.154–1.155 |
| Carson, Al 4×150, 1 mm insulation | 2.787 | 2.671 | a alone | 3.227 / 3.039 | 15.8% / 13.8% | 1.154 |
| Carson, Al 4×150, 2 mm insulation | 2.764 | 2.650 | a alone | 3.189 / 3.005 | 15.3% / 13.4% | 1.150 |

Each limit is certified in a bracket at most 0.0003 kW·km wide. The measured cable's limits are 5–6% below the calculated and Carson ones, mainly because its AC resistance at 24 °C (0.223 Ω/km) is higher than the 0.206–0.207 Ω/km used there at 20 °C. The asymmetry itself is almost the same.

Measured cable at the other voltages (sequence a-b-c):

| $s$ | Export (kW·km) | Import (kW·km) | Overstatement, export / import |
|---:|---:|---:|---:|
| 220 V | 2.506 | 2.394 | 14.7% / 12.6% |
| 230 V | 2.617 | 2.505 | 14.7% / 12.7% |
| 240 V | 2.728 | 2.617 | 14.7% / 12.8% |

### Which certificates pass

No hypothesis fails. For all five matrices, both sequences, three voltages and both directions:

* **Corner reduction.** Theorem A of [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) and Theorem A′ of [RETURN_SPLIT](RETURN_SPLIT.md) (one box) hold for the matrix and its transposed equivalent. The smallest convexity margins are 0.496 and 0.507.
* **Binding set** ([BINDING_SETS](BINDING_SETS.md) Lemma 1). The core that leads the core opposite the neutral by 120° binds alone, for exports and for imports. The transposed equivalents follow R16 instead: one export, two imports. So R16's import pattern fails on this measured cable.
* **First-order rule** ([FIRST_ORDER_WINDOW](FIRST_ORDER_WINDOW.md)). The window is certified for every bound up to 1.0168 V, so "the largest sensitivity binds" is exact here at 1 V. The next set, a+c, has $|c_S|$ 1.108 against 1.143. The 1.0168 V comes from the box on which the certificate was run, not from a known change of binding set.
* **Closed form** ([CLOSED_FORM](CLOSED_FORM.md)). $3Bs/\max_S|C_S|$ gives 2.561 kW·km, 2.1% below the export limit and 2.2% above the import limit. Certified for 220–240 V and every $B\le1$ V: the export limit is 1 to 1.0231 times the closed form, the import limit 0.9770 to 1 times it.

§6's first-order 14% lies between the two certified overstatements.

### Error bars and mutual resistance

**Error bars (floating point, 230 V).** All 14 measured values were moved independently to both ends of their bars (16,384 corners), plus 4,000 uniform random draws (seed fixed). Ranges cover both sequences.

| | Export limit (kW·km) | Import limit (kW·km) | Overstatement, export | Overstatement, import |
|---|---:|---:|---:|---:|
| Corners | 2.53–2.71 | 2.42–2.59 | 10.4–19.2% | 8.9–17.0% |
| Random draws | 2.55–2.69 | 2.44–2.58 | 11.8–17.6% | 9.9–15.4% |

The binding set can change. The pair of cores a and c replaces the single core at 0–3% of corners for exports and 6–10% for imports, but in none of the random draws for exports and at most 0.9% for imports. The limits at the corners that give these extremes were certified one by one. That no interior point does worse is supported by the draws, not proved.

**Mutual resistance (certified limits, 230 V, sequence a-b-c).** The paper does not report it, and it matters more than the error bars if it is uneven:

| Mutual resistance, as a share of conductor resistance | Export / import (kW·km) | Binding set | Overstatement |
|---|---:|---|---:|
| None (as above) | 2.617 / 2.505 | a | 14.7% / 12.7% |
| 5%, every pair | 2.726 / 2.611 | a | 15.2% / 13.3% |
| 10%, every pair | 2.844 / 2.725 | a | 15.9% / 13.8% |
| 5%, adjacent cores only | 2.522 / 2.401 | a and c | 22.7% / 21.2% |
| 10%, adjacent cores only | 2.345 / 2.252 | a and c | 36.1% / 33.4% |
| −5%, every pair | 2.516 / 2.408 | a | 14.1% / 12.2% |
| −5%, adjacent cores only | 2.468 / 2.364 | a | 18.1% / 16.0% |

For scale, 5% is 0.011 Ω/km, and the measured rise from DC to 50 Hz resistance is 0.013 Ω/km. These cases are assumptions, not estimates. Finite-element matrices for similar cables put the adjacent-minus-opposite mutual resistance at only 0.3–2.7% of core resistance, which would move this cable's overstatement to about 14.3% / 12.3% ([CABLE_MATRICES](CABLE_MATRICES.md)). That the transposed model overstates the limit holds in all of them. The size of the overstatement and the binding set are robust to an even mutual resistance but not to an uneven one.

### What is certified and what is not

* **Certified** (rational interval arithmetic): limits, ratios, binding sets, window and closed-form bracket, for each matrix in hat units rounded to six decimals. The conversion to kW·km is floating point. The certificates take the transcribed values as exact and do not cover the error box as a whole.
* **Direct check** (floating point): a separate Newton power flow in volts with four explicit conductors over 300 m gives 0.99998 V at the certified lower end and 1.0010 V at 1.001 times it, for all 12 measured cases. No other phase set reaches 1 V, and 1,800 random points inside the boxes stay at or below it. The exact one-phase formula (CLOSED_FORM Proposition 2) gives the same limits.
* **Limits.** One cable in one laboratory, in a synthetic single-segment circuit with no earth path, no load on other segments and constant line temperature. These are not hosting capacities of any network, and nothing here concerns adoption or emissions.

Reproduce: `python3 geis_limits.py` (standard library, single process, about 20 s of processor time and 70 MB, 18/18 checks). It imports `geis_schroer.py`, `return_split.py`, `binding_sets.py`, `first_order_window.py` and `closed_form.py` unmodified. Theorem A's checker is copied from `untransposed_corners.py`, which cannot be imported without running its whole survey.
