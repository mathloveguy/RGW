# EU_UNTRANSPOSED: uneven cable cores on the IEEE European feeder

[European feeder limits](EU_RETURN.md) · [Cable matrices](CABLE_MATRICES.md) · [Untransposed lines](UNTRANSPOSED.md) · [Checker](eu_untransposed.py) · [Independent check](#independent-check-24-december-2026)

**Replacing only the feeder's 95, 185 and 300 mm² class cables changes almost nothing, because little of the feeder uses them: the 55-home cap does not move and the median single-site limit does not move. If every four-core main is given the uneven part of the published 95 to 300 mm² matrices, the feeder's transposed data overstate the single-site limits by up to 8.3% (export) and 7.2% (import), and the 55-home cap by 0.6–7.5%, depending on which phase faces the neutral. The caps come from a search, not a proof.**

24 December 2026. This is an AI model calculation. A second AI recomputed the main numbers with separate code; no human expert has reviewed it. It uses a test feeder with assumed cable matrices, not a measured network. It says nothing about adoption or emissions.

The second result is an assumption, not a data match. No published matrix was available for the sizes that carry most of the feeder's current.

## 1. Mapping

| Feeder code | Matrix used | Length (m) | Homes fed through it | Mean length on a home's path (m) |
|---|---|---:|---:|---:|
| 4c_95_SAC_XC | four-core 95 | 2.8 | 2 | 0.1 |
| 4c_185 | four-core 185 | 38.4 | **0** | 0 |
| 4c_.35 | four-core 300 (nearest) | 97.4 | 11 | 5.9 |
| 4c_70 | none of this size | 79.1 | 55 | 72.4 |
| 4c_.1 | none of this size | 122.0 | 38 | 52.0 |
| 4c_.06 | none of this size | 349.7 | 23 | 24.1 |

Sequence impedances in Ω/km. "Core n" returns all current in the fourth core. "Bonded" also uses the concentric earth conductor.

| Code | Source | R1 | X1 | R0 | X0 |
|---|---|---:|---:|---:|---:|
| 4c_95_SAC_XC | feeder | 0.322 | 0.074 | 0.804 | 0.093 |
| | matrix, core n | 0.322 | 0.069 | 1.286 | 0.275 |
| | matrix, bonded | 0.322 | 0.069 | 0.807 | 0.129 |
| 4c_185 | feeder | 0.166 | 0.068 | 0.580 | 0.078 |
| | matrix, core n | 0.167 | 0.069 | 0.669 | 0.276 |
| | matrix, bonded | 0.168 | 0.069 | 0.422 | 0.129 |
| 4c_.35 | feeder | 0.089 | 0.0675 | 0.319 | 0.076 |
| | matrix, core n | 0.105 | 0.067 | 0.421 | 0.267 |
| | matrix, bonded | 0.106 | 0.066 | 0.312 | 0.142 |

* **Positive sequence matches** at 95 and 185 mm² (R1 within 1%, X1 within 7%). At 4c_.35 the matrix R1 is 18–19% too high. That code appears to be a 0.35 square inch copper cable, so 300 mm² aluminium is only the nearest size.
* **Zero sequence does not match with core n alone.** R0 is 15–60% too high and X0 is about three to three and a half times the feeder's value.
* **Bonding helps R0 but not X0.** R0 then agrees within 2% for 95 and 300 mm², but is 27% low for 185 mm². X0 is still 39–87% too high.

So the feeder's codes are not these cables with a fourth-core return. Both returns are reported.

## 2. Scenarios

1. **Matched sizes, whole matrix.** The three mapped codes take the published matrix. This also changes their average impedance.
2. **Matched sizes, uneven part only.** The three codes keep the feeder's own sequence values. Only the difference between the published matrix and its transposed equivalent is added.
3. **All four-core codes, uneven part only.** As 2, and 4c_70, 4c_.1 and 4c_.06 also take the uneven part of the 95 mm² matrix. This is an extrapolation to smaller cables, some apparently copper with inch sizes. Using the 185 mm² part instead changes the overstatements by at most 0.4 percentage points.

Service cables (2c codes) and the short 35_SAC_XSC section are unchanged in every scenario.

## 3. Reproduction check

No untransposed number is computed until these pass.

| Quantity | Published | Reproduced |
|---|---:|---:|
| Bus 34, export / import (W per phase) | 30,741 / 29,559 | 30,741.2 / 29,559.3 |
| Bus 406 | 9,274 / 8,833 | 9,273.8 / 8,833.0 |
| Bus 899 | 5,449 / 5,183 | 5,448.8 / 5,183.1 |
| R12 multiplier, 0.95 floor | 1.5266–1.5269 | 1.52676 |
| R12 multiplier, 0.90 floor | 2.1800–2.1810 | 2.18029 |

The first three rows are from [EU_RETURN](EU_RETURN.md) section 3, the last two from [EUROPEAN](EUROPEAN.md).

The project had **no published 55-home cap under a negative-sequence bound** for this feeder. The transposed value in section 5 is therefore new. Its impedance data are the ones that reproduce the R12 brackets, but the cap itself had nothing to be checked against.

## 4. One three-phase site at a time

Same convention as EU_RETURN: lines only, 230 V, 1 V bound, unity power factor, all other homes idle. Overstatement is the feeder's own transposed limit divided by the untransposed limit, minus one. Ranges run over the 55 load buses.

| Scenario and return | Export: range (median) | Import: range (median) |
|---|---:|---:|
| 1, core n | 0–4.2% (0.0%) | 0–3.5% (0.0%) |
| 1, bonded | 0–3.6% (0.0%) | 0–2.8% (0.0%) |
| 2, core n | 0–2.9% (0.0%) | 0–2.2% (0.0%) |
| 2, bonded | 0–2.2% (0.0%) | 0–1.5% (0.0%) |
| **3, core n** | **3.3–8.3% (7.0%)** | **2.8–7.2% (6.0%)** |
| **3, bonded** | **2.5–6.2% (5.2%)** | **2.0–5.2% (4.3%)** |

In scenario 1 up to 1.4% comes from the changed average impedance, not from unevenness.

Limits for scenario 3, in W per phase. The brackets behind them are certified for the rounded path matrix (section 8):

| Bus | Return | Export, transposed → untransposed | Import, transposed → untransposed | Overstatement |
|---|---|---:|---:|---:|
| 34 | core n | 30,741 → 29,686 | 29,559 → 28,701 | 3.6% / 3.0% |
| 34 | bonded | 30,741 → 29,949 | 29,559 → 28,947 | 2.6% / 2.1% |
| 406 | core n | 9,274 → 8,683 | 8,833 → 8,352 | 6.8% / 5.8% |
| 406 | bonded | 9,274 → 8,825 | 8,833 → 8,484 | 5.1% / 4.1% |
| 899 | core n | 5,449 → 5,056 | 5,183 → 4,861 | 7.8% / 6.6% |
| 899 | bonded | 5,449 → 5,150 | 5,183 → 4,948 | 5.8% / 4.8% |

* **Rotation sense does not matter.** Reversing the cores changes these limits by less than 0.01% and moves the binding phase from a to c.
* **The binding pattern changes.** Under the transposed model two phases bind imports. In scenario 3 one phase, next to the neutral, binds both directions at every home.
* The effect is smaller than the 11–34% for a single cable in [CABLE_MATRICES](CABLE_MATRICES.md). The feeder's small mains have more resistance, and its two-core service cables add none of this unevenness.

## 5. All 55 homes at one cap

Each home is single-phase on its IEEE phase and may use anything from zero to the cap at unity power factor. All homes export or all import. The caps do not cover some homes exporting while others import. The bound is 1 V of negative-sequence voltage at all 906 buses. The transformer and the 1.05 pu source are included.

| Case | Export cap (W per home) | Import cap (W per home) |
|---|---:|---:|
| Feeder's own data, transposed | 660.7 | 638.7 |
| Scenarios 1 and 2, any assignment | 660.7 | 638.7 |
| Scenario 3, core n: B faces the neutral | 614.7 (7.5%) | 595.6 (7.2%) |
| Scenario 3, core n: C faces the neutral | 635.3 (4.0%) | 609.4 (4.8%) |
| Scenario 3, core n: A faces the neutral | 651.2 (1.5%) | 629.9 (1.4%) |
| Scenario 3, bonded: B / C / A faces the neutral | 624.9 / 642.1 / 656.8 (5.7 / 2.9 / 0.6%) | 605.2 / 615.5 / 635.1 (5.5 / 3.8 / 0.6%) |

Brackets give the overstatement. **The feeder data imply no core assignment**, so the result is a range. It covers one common assignment along the whole feeder. Both rotation senses give the same caps to 0.1 W. What matters is which phase sits opposite the neutral.

In the transposed case the worst pattern is all 21 homes on phase A at the cap and the rest off.

## 6. Joints

Core rotation at joints is unknown. The feeder files do not mark joints. Two cases were tried, both for scenario 3. They are examples, not bounds on every possible sequence of joints:

* **No rotation.** The numbers above. For one site, no mixture of assignments can raise the first-order voltage by more than 0.7% over one common assignment. That is a first-order floating-point estimate, not a proof. For 55 homes, no mixture was shown to be harmless; none of the random draws exceeded the common-assignment worst case.
* **Random rotation.** Each cable run between branches or code changes gets a random assignment.

| Random rotation | Export overstatement | Import overstatement |
|---|---:|---:|
| One site, core n: mean over draws and homes (largest) | 2.0% (6.2%) | 1.3% (5.2%) |
| One site, bonded | 1.4% (4.2%) | 0.8% (3.3%) |
| 55-home cap, core n: mean (range) | 0.2% (−1.6 to 3.7%) | 0.7% (−0.6 to 3.6%) |
| 55-home cap, bonded | 0.3% (−1.7 to 2.3%) | 0.5% (−0.8 to 2.2%) |

There are 60 draws for one site and 40 for the cap. A negative value means the transposed data understate the cap. Homes sit on fixed phases, so an assignment can favour the phase that binds.

## 7. Effect on the R12 voltage bands

Using R12's seven phase patterns only, scenario 3 with core n moves the multiplier from 1.527 to 1.508–1.537 (0.95 floor) and from 2.180 to 2.121–2.194 (0.90 floor). Bonded, the ranges are 1.515–1.533 and 2.160–2.189. Scenario 1 changes both by about 0.0001 or less. The proof that seven patterns suffice was made for the feeder's own data. It was not redone here.

## 8. Certified and floating point

* **Certified:** the section 4 table for buses 34, 406 and 899, both returns and both rotation senses, using rational interval arithmetic from [geis_limits.py](geis_limits.py). Theorem A of [UNTRANSPOSED_CORNERS](UNTRANSPOSED_CORNERS.md) holds in each case. The path matrix is formed in floating point, scaled and rounded to six decimals before certification. The certificate covers that rounded matrix only. The rounding error is not included in the brackets, and the conversion to watts is floating point. A floating-point estimate puts the effect of the rounding at about 0.06 W at bus 34 and below 0.02 W at buses 406 and 899, less than the bracket widths.
* **Floating point:** everything else. The section 4 ranges use the seven on/off corners.
* **Searched, not proved:** the 55-home caps. The search tries the first-order worst patterns in 72 directions at each load bus, and all whole-phase patterns. Switching any one home to the other end or to one half never raised the voltage above 1 V.

## 9. Limits

* The result that matters rests on scenario 3, which extends 95 mm² data to cables of other sizes and probably other insulation and metal.
* The matrices are finite-element values from one group, not measurements.
* X0 does not match for any mapped cable, so the real return path differs from both returns used here.
* Real joints, core order, earthing and cable temperature are unknown.
* The 1 V bound is the project's illustrative value. These are not hosting capacities. Reactive power, thermal limits and background load are left out of sections 4 to 6.

## 10. Reproduce

~~~sh
python3 projects/grid-envelopes/eu_untransposed.py European_LV_Test_Feeder_v2.zip
~~~

Needs numpy. One process, about 25 s and 110 MB, 3/3 checks. The archive is the pinned IEEE file described in [EUROPEAN](EUROPEAN.md#reproduce). The cable values are from Urquhart and Thomson, [Cable impedance data](https://repository.lboro.ac.uk/articles/dataset/Cable_impedance_data/9513170), CC BY-NC 3.0, read from [cable_matrices.py](cable_matrices.py).

## Independent check, 24 December 2026

A second AI wrote [eu_untransposed_check.py](eu_untransposed_check.py) with its own reader, a nodal-admittance model, exact voltage sensitivities and its own pattern search. It imports only the transcribed cable data. This is an AI check in floating point, not a proof or an expert review.

| Quantity | Note | Check |
|---|---:|---:|
| Transposed cap, export / import (W) | 660.7 / 638.7 | 660.66 / 638.71 |
| Scenarios 1 and 2, all assignments | 660.7 / 638.7 | same within 0.02 |
| Scenario 3, core n, export, B / C / A faces the neutral | 614.7 / 635.3 / 651.2 | 614.7 / 635.3 / 651.2 |
| Scenario 3, core n, import | 595.6 / 609.4 / 629.9 | 595.6 / 609.4 / 629.9 |
| Scenario 3, bonded, export | 624.9 / 642.1 / 656.8 | 624.9 / 642.1 / 656.8 |
| Scenario 3, bonded, import | 605.2 / 615.5 / 635.1 | 605.2 / 615.5 / 635.1 |
| One site, scenario 3, core n, export / import (%) | 3.3–8.3 / 2.8–7.2 | 3.32–8.32 / 2.80–7.16 |
| One site, scenario 3, bonded, export / import (%) | 2.5–6.2 / 2.0–5.2 | 2.47–6.23 / 1.98–5.16 |

* **No counterexample was found.** At each transposed cap, 25 random ascents with single-home changes and 4,000 random partial-power patterns gave no voltage above 1 V. The worst pattern is again the 21 homes on phase A, at bus 906.
* **Joints.** Choosing the core assignment of each cable run separately, to raise the first-order voltage at buses 906 and 899, led back to one common assignment and the same lowest caps. This is a local search.
* **Random rotation.** New draws (20 for the cap, 30 for one site) gave these mean overstatements for export / import: 0.9 / 1.1% for the cap with core n, 0.5 / 0.8% for the cap bonded, 1.8 / 1.1% for one site with core n and 1.3 / 0.8% for one site bonded. The means for the cap move by several tenths of a point between sets of draws, so section 6 gives them too precisely.
* **"Uneven part only"** leaves Z1 and Z0 of every code unchanged to rounding. If each whole matrix is instead scaled to the code's own R1, the cap overstatement is 1.2–9.4% rather than 0.6–7.5%.
* **Mixed directions are a different and tighter case.** If some homes may export while others import, the transposed cap is about 353 W, with the A homes exporting and the B and C homes importing. This too is a search result.
* **Reading the percentages.** An overstatement of 8.3% means the limit itself falls by 7.7%, and 7.5% means a fall of 7.0%.

**Corrected in the text:** the joint cases were said to "bracket" the unknown rotation; the assignment range is now limited to one common assignment; the caps are marked as searched in the summary and as one-direction only; and the certificate is stated not to include the rounding error or the conversion to watts. No number changed.

**Not checked:** the interval certificates themselves (only their values, in floating point), section 7, the 185 mm² variant, the transcription of the cable data against its source, and the shared model choices such as the source X/R of 4.
