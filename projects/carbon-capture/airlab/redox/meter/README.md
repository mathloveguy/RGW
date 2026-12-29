# One sampling interval changes the humid carbon result

**Check the clocks before ordering material.** A single gain and common apparatus delay cannot explain the dry carbon, wet carbon and water numbers under the published integration convention. A specific alternative reproduces all 38 nonzero cumulative carbon entries to their printed precision. At each timestamp use the current CO₂ reading for dry uptake and the **preceding reading for humid uptake**. The cause is unresolved. The workbook could combine distinct runs, normalization masses or time origins.

[Shen et al.](https://doi.org/10.1038/s41467-026-75916-7) · [Original workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13500661.1/41467_2026_75916_MOESM3_ESM.xlsx) · [Methods, pp. 3–5](https://pmc-oa-opendata.s3.amazonaws.com/PMC13500661.1/41467_2026_75916_MOESM1_ESM.pdf#page=3) · [Earlier mass balance](../DATA.md)

## Carbon clock and conservation

**Time conversion.** The first 16 dry and humid ordinates in Fig. 3A agree within 0.00005 with [Fig. S10](https://pmc-oa-opendata.s3.amazonaws.com/PMC13500661.1/41467_2026_75916_MOESM1_ESM.pdf#page=19). Fig. S10 uses seconds and Fig. 3 uses min/g. Matching their times as seconds = 60 × mass in g × min/g implies **37.40 mg** at every nonzero knot within display rounding. The last shared point is 2,254.6 s versus 3,918.4 s at the specified **65 mg**. Fig. 3D has the same [time conversion](clock.csv) through its first 20 points. This is an inferred scale, not a weighing. Retain both possibilities until a run identifier and measured mass connect the curves.

**Interval replay.** Use Fig. S10 B and G for dry and humid normalized CO₂ readings z, Fig. 3D Y for time t, and Z and AA for cumulative load q. For rows 4 to 23, begin at zero, hold the first z backward, and compute

    Δqᵢ = K (tᵢ−tᵢ₋₁) [1 − (zᵢ₋ₗ + zᵢ₋₁₋ₗ)/2].

Here K = 1,000 × 0.0004 / Vₘ in mmol/min. For 1 actual L/min at 25 °C and 1 atm, Vₘ = 24.4654 L/mol. The [replay](carbon.csv) compares cumulative values against the printed columns, separately from the replicate means of 2.93 and 6.57 mol/kg.

| With this volume basis | Lag l, records | Final computed / displayed, mol/kg | Within 0.005 mol/kg | RMS difference |
|---|---:|---:|---:|---:|
| Dry | 0 | 2.910 / 2.91 | 19 of 19 | 0.0031 |
| Dry | 1 | 4.007 / 2.91 | 0 of 19 | 0.9853 |
| Humid | 0 | 5.476 / 6.57 | 2 of 19 | 0.9010 |
| Humid | 1 | 6.574 / 6.57 | 19 of 19 | 0.0025 |

The wet difference is **1.10 mol/kg**, about 151 seconds of inlet carbon at 37.4 mg or 262 seconds at 65 mg. For example, over 264.63–331.92 min/g the displayed wet loading rises by 0.84. If the unshifted concentration stays between its endpoint values, the maximum possible increase is 0.677, or 0.738 even for 1 standard L/min at 0 °C. Interpolation alone cannot close that interval. On the separate release branch, integrating Fig. 3C P and R against Fig. 3D Y from row 24 at 10 actual mL/min gives RMS differences 0.0024 dry and 0.0084 humid with zero lag. Applying the same one-record shift to humid release worsens it to 0.412. These are post hoc alignments. Neither the flow reference nor a physical sensor delay is identified by the fit.

**Common blank test.** Write D, H and W for dry CO₂, humid CO₂ and water. To the first 95% crossings the normalized deficit areas d, h and w are 175.60, 323.58 and 8.33 min/g. Grant a common blank area b and any positive gain K. If D = K(d−b), H = K(h−b), W = K(xW/xC)(w−b), nonnegative water requires b ≤ w. Thus H/D ≤ (h−w)/(d−w) = **1.885**. The reported ratio is 2.242, or 2.029 even shifting both means favorably by one reported SD. Extending each plotted trace to its last point raises the ceiling to 1.907. This test assumes the same removable area at each cutoff. A species-dependent detector or different run can break that assumption.

Conversely, allow an extra area only in h. At W = 2.086 mol/kg from the authors' mass ratio of 0.13, [solving the three balances](common.csv) gives b = 6.40 min/g, K = 0.01732 mmol/min and an extra 62.22 min/g on humid CO₂. The size is close to one interval. This algebraic reconciliation does not validate the instrumentation.

## Virtual water detector

Treat the Fig. 3F normalized reading y as the output of τ dy/dt = u−y with t in min/g and u the true normalized outlet. Use 80% RH at 25 °C and 1 atm, 1 actual L/min, and Kᵂ = 1.023 mmol/min. The [two witnesses](water.csv) deliberately fit very different water inventories.

* With an instantaneous detector, piecewise linear u clipped above one yields **8.784 mol/kg** and maximum absolute discrepancy 0.0041.
* With τ = 6.5 min/g, let u equal 0.438 until 3.06 min/g, then 0.991217 until 39.48 min/g, then 1. These steps describe parallel paths saturating at different times. Set the middle level by Kᵂ ∫(1−u)dt = **2.086 mol/kg**. Exact exponential propagation gives maximum error 0.0267, equivalent to 2.13 RH percentage points on an 80% reference. The time constant is 25.35 s or 14.59 s on the two mass scales. This is a constructed response. The published sensor time constant is unknown.

The [Testo 625 sheet](https://static.testo.com/image/upload/HQ/testo-625-data-sheet#page=2) lists 0.1 RH point resolution and nominal ±2.5 points plus one digit over 5–95% RH. A [quantization check](grid.csv) finds all 264 plotted water readings within 0.000055 of integer multiples of 1/740, against 68 for 1/800. If the units were tenths of RH points this would suggest a 74.0% reference. The release peak would then correspond to 99.4% RH instead of 107.5%. Instrument scaling, temperature and the actual humidity denominator need verification. The ±2.5-point exercise below is a sensitivity, especially outside the specified range.

**Pressure on the low-water interpretation.** For release, assume the outlet starts wet at y = 1, ignoring the plot's zero marker at switching, then a plug delay d and a first-order meter with nonnegative input. Let A be the integral of y. With ±2.5 RH points at the 80% reference, the first increase above the error band limits d to 18.27 min/g. The fastest observed decline limits τ to 10.07 min/g since y₂ ≥ y₁ exp(−Δt/τ). Taking the smaller adjusted endpoint in each interval, assuming no hidden downward excursions, gives A ≥ 251.55 min/g. Integrating the detector equation therefore requires at least A−d−τ of input area after the delay. At 10 actual mL/min, water from the bed alone would require **≥2.283 mol/kg**. This exceeds the proposed inventory by just 0.23 mg on 65 mg of bed. Line condensate, unequal temperature or a different zero can matter. [At a 74% reference](release.csv) the floor drops to 2.099 mol/kg, too close to decide from rounded inputs.

## Smallest useful confirmation

First inspect the existing sample weights, timestamps, GC injection versus reporting times, flow standard and unnormalized humidity readings. If those records do not settle it, use **one weighed 65 mg specimen and one matched nonadsorbing blank**. Run identical dry and humid steps at the published 400 wet ppm in N₂ and a measured actual flow, with regeneration between steps. Hold past the plateau, log inlet and outlet molar flows and CO₂ on the same clock, and integrate release independently. Synchronize a bypass step to distinguish plumbing from analyzer delay. Preserve absolute time. This diagnoses the literature result. A subsequent oxygenated 420 dry ppm test is essential for the [actual targets](../../sites/README.md).

Measure humid net gain Δm independently with buoyancy, empty fixture and volatile loss corrections. For carbon n in mmol, use (Δm − 44.0095 n)/18.01528 for water in mmol with Δm in mg. Verify that other mass changes are negligible. Bound dry mass and corrected gain errors each by 0.10 mg and total integrated carbon error by 5.5 µmol. For C ≤ 7 and W ≤ 10 mol/kg these give worst-case errors **0.096 CO₂ and 0.308 water mol/kg** at 65 mg. The [precision ledger](precision.csv) gives a 62.1 mg minimum at these error limits for ±0.10 and ±0.35 mol/kg, plus a tighter 37.4 mg alternative. The entire 5.5 µmol allowance equals a constant 1.63 ppm offset over 82.8 min. Allocate it across bias, timing, mass flow, leakage and interpolation together. A single trial distinguishes the large competing balances. It cannot establish batch reproducibility.

Run `python3 -B inverse.py /path/to/41467_2026_75916_MOESM3_ESM.xlsx` with the standard library. Uses the [adjacent reader and source digest](../traces.py). All tables are new analyses of Y. Shen et al., *Nature Communications* (2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
