# CABLE_MATRICES: published mutual resistances barely move the 14.7% / 12.7% overstatement

[Measured cable](GEIS_SCHROER.md#9-certified-limits-for-the-measured-cable) · [Untransposed lines](UNTRANSPOSED.md) · [Checker](cable_matrices.py) · [One phase exporting while others import](CABLE_MIXED.md)

24 December 2026. AI reading of published matrices. The session that commissioned it recomputed the six four-core limits with a separate solver and reran the transcription check against the dataset files; no person has reviewed it. These are model limits for a single segment, not measured feeder behaviour.

**Computed mutual resistances are almost even between adjacent and opposite cores, so they hardly change the result: added to the measured 4×150 cable, the unevenness expected at that size lowers the overstatement from 14.7% / 12.7% (export / import) to 14.3% / 12.3%.** Conductor size and cable layout matter far more: across published four-core cables the overstatement runs from 7% to 34%, and it is zero for three cores inside a concentric neutral.

The mutual resistances here are computed by finite elements, not measured. The only field-fitted matrices found are too coarse to test them.

## 1. Sources

| Source | What it gives | Licence |
|---|---|---|
| Urquhart and Thomson, [Cable impedance data](https://repository.lboro.ac.uk/articles/dataset/Cable_impedance_data/9513170), v1.2, 4 June 2015, Loughborough University | Full complex matrices for six UK Waveform cables, 50 Hz to 3.15 kHz | CC BY-NC 3.0 |
| Urquhart and Thomson, IET Gener. Transm. Distrib. 9(16), 2015, 2679–2685, [doi:10.1049/iet-gtd.2015.0546](https://doi.org/10.1049/iet-gtd.2015.0546) ([open copy](https://repository.lboro.ac.uk/articles/journal_contribution/Series_impedance_of_distribution_cables_with_sector-shaped_conductors/9563330)) | Method behind the dataset | CC BY 3.0 |
| Urquhart, [PhD thesis](https://repository.lboro.ac.uk/articles/thesis/Accuracy_of_low_voltage_electricity_distribution_network_modelling/9517922), Loughborough University, 2016 | Finite-element matrix for a BS 5467 4×95 mm² copper cable (Table 4-8), and matrices fitted to measurements on an in-service 126.7 m feeder of that type (Tables 5-5, 6-8) | CC BY-NC-ND 4.0 |

The files are not stored in this repository. The transcribed dataset values stay under the dataset's non-commercial licence, and the thesis table values are reproduced unchanged under the thesis licence. Both are credited to their authors and are not relicensed here.

**The Waveform matrices** come from the sheet "50 Hz", block "Conductor impedances", of each `Waveform … finite element.xlsx`.

* Conductor resistances are the 20 °C standard values: 0.32, 0.164 and 0.1 Ω/km for 95, 185 and 300 mm² aluminium (thesis Table 4-1).
* The matrix includes a ground conductor (100 Ωm, cable 1 m deep, 3 km boundary). The main results below ignore it: all return current stays in the cable.
* The four-core type has four equal sector cores, one of them the neutral, plus a separate copper concentric earth. The three-core type uses the concentric conductor as neutral.
* The authors average over the cable lay, so the concentric strands have no fixed position relative to the cores.

Two examples, upper triangle, Ω/km, exactly as published. All 183 entries are in [cable_matrices.py](cable_matrices.py) and match the files.

Four-core 185 mm² (1 to 4 are cores in ring order, C is the concentric conductor, g is ground):

| | 1 | 2 | 3 | 4 | C | g |
|---|---|---|---|---|---|---|
| 1 | 0.222563+0.751601j | 0.055921+0.689984j | 0.054304+0.668247j | 0.055917+0.689925j | 0.054834+0.668505j | 0.011184+0.014193j |
| 2 | | 0.222569+0.75169j | 0.055923+0.689993j | 0.054304+0.668259j | 0.054837+0.668548j | 0.011184+0.014193j |
| 3 | | | 0.222567+0.751624j | 0.055919+0.689934j | 0.054835+0.668515j | 0.011184+0.014194j |
| 4 | | | | 0.222561+0.751561j | 0.054833+0.668486j | 0.011184+0.014193j |
| C | | | | | 0.219041+0.668082j | 0.011184+0.014193j |
| g | | | | | | 0.014141+0.013545j |

Three-core 95 mm²:

| | 1 | 2 | 3 | C | g |
|---|---|---|---|---|---|
| 1 | 0.376507+0.772324j | 0.054866+0.712051j | 0.054867+0.712074j | 0.054768+0.698491j | 0.011182+0.014193j |
| 2 | | 0.376508+0.77229j | 0.054867+0.712053j | 0.054768+0.698473j | 0.011182+0.014193j |
| 3 | | | 0.376509+0.772323j | 0.054769+0.698491j | 0.011182+0.014193j |
| C | | | | 0.375173+0.697945j | 0.011182+0.014193j |
| g | | | | | 0.014141+0.013545j |

## 2. Mutual resistances

The raw mutual resistances look large: 0.054–0.057 Ω/km, or 14–35% of the matrix's self resistance. Almost all of that is one common term from the ground and the outer boundary. It sits in every entry between cable conductors, self terms included, and cancels when the return current stays in the cable. Only differences between pairs matter.

| Cable | Self | Adjacent cores | Opposite cores | Core to concentric | Adjacent minus opposite | Share of DC core resistance |
|---|---:|---:|---:|---:|---:|---:|
| Four-core 95 | 0.3766 | 0.05540 (14.7%) | 0.05454 (14.5%) | 0.05482 (14.6%) | 0.00086 | 0.27% |
| Four-core 185 | 0.2226 | 0.05592 (25.1%) | 0.05430 (24.4%) | 0.05484 (24.6%) | 0.00162 | 0.99% |
| Four-core 300 | 0.1608 | 0.05659 (35.2%) | 0.05394 (33.5%) | 0.05482 (34.1%) | 0.00265 | 2.65% |
| Three-core 95 | 0.3765 | 0.05487 (14.6%) | none | 0.05477 (14.5%) | – | – |
| Three-core 185 | 0.2217 | 0.05500 (24.8%) | none | 0.05481 (24.7%) | – | – |
| Three-core 300 | 0.1594 | 0.05511 (34.6%) | none | 0.05477 (34.4%) | – | – |
| BS 5467 4×95 Cu | – | – | – | – | 0.0015 ± 0.0005 | 0.8% of 0.193 |

Values are in Ω/km, with raw shares of the self resistance in brackets. The BS 5467 table prints only phase-to-neutral values, so only the difference can be recovered, and only to the printed digits.

So the mutual resistance is uneven in the direction that §9 of [GEIS_SCHROER](GEIS_SCHROER.md) warned about, with adjacent cores higher. But it is 0.3–2.7% of core resistance, not the 5–10% assumed there. In Ω/km it grows roughly in line with core area.

## 3. Limits at 230 V with a 1 V bound

Same convention as §9: one segment, unity power factor, any power from zero to the limit on each phase, voltage band 200–260 V, no earth path. Sequence a-b-c, with cores a, b, c, n in ring order. The reverse sequence changes limits by less than 0.01% for these cables and swaps the roles of a and c.

| Cable and return | $g$ | Return X/R | Export / import (kW·km per phase) | Binding cores, export / import | Transposed export / import | Overstatement |
|---|---:|---:|---:|---|---:|---:|
| **Geis-Schroer, Al 4×150, measured** (§9) | 1.015 | 0.336 | 2.617 / 2.505 | a / a | 3.001 / 2.824 | **14.7% / 12.7%** |
| Four-core Al 95, core n | 1.000 | 0.214 | 1.939 / 1.851 | a / a | 2.152 / 2.022 | 11.0% / 9.2% |
| Four-core Al 185, core n | 1.000 | 0.412 | 3.312 / 3.156 | a / a+c | 3.908 / 3.684 | 18.0% / 16.7% |
| Four-core Al 300, core n | 1.000 | 0.634 | 4.214 / 4.066 | a+c / a+c | 5.664 / 5.367 | 34.4% / 32.0% |
| BS 5467 4×95 Cu, core n | 0.997 | 0.401 | 2.838 / 2.723 | a / a | 3.337 / 3.146 | 17.6% / 15.5% |
| Four-core Al 95, n bonded to concentric | 0.495 | 0.125 | 1.975 / 1.907 | a / a | 2.137 / 2.045 | 8.2% / 7.2% |
| Four-core Al 185, n bonded to concentric | 0.482 | 0.235 | 3.398 / 3.268 | a+c / a+c | 3.878 / 3.718 | 14.1% / 13.8% |
| Four-core Al 300, n bonded to concentric | 0.587 | 0.368 | 4.360 / 4.220 | a+c / a+c | 5.632 / 5.394 | 29.2% / 27.8% |
| Three-core Al 95, concentric neutral | 0.980 | 0.041 | 2.163 / 2.032 | one core / two cores | 2.162 / 2.032 | 0.0% / 0.0% |
| Three-core Al 185, concentric neutral | 0.929 | 0.065 | 3.985 / 3.755 | one core / two cores | 3.985 / 3.755 | 0.0% / 0.0% |
| Three-core Al 300, concentric neutral | 1.378 | 0.057 | 5.939 / 5.516 | one core / two cores | 5.939 / 5.516 | 0.0% / 0.0% |

The measured 4×150 result falls between the four-core 95 and 185 mm² results, as its size suggests. Larger cores have less resistance but the same reactance asymmetry, so the overstatement grows. In the three-core cables the three phases are equivalent by symmetry and the transposed model is right to within 0.01%. Which core binds there is mesh noise.

### What the mutual resistance itself does

Taking the uneven part out of the same cables (every core pair set to the opposite-core value):

| Four-core cable, return in core n | As published | Even mutual resistance |
|---|---:|---:|
| Al 95 | 11.0% / 9.2% | 11.2% / 9.4% |
| Al 185 | 18.0% / 16.7% | 18.6% / 16.5% |
| Al 300 | 34.4% / 32.0% | 29.9% / 27.8% |

Adding uneven mutual resistance to the adjacent pairs of the measured Geis-Schroer cable:

| Added to adjacent pairs (Ω/km) | Basis | Export / import (kW·km) | Binding cores | Overstatement |
|---|---|---:|---|---:|
| 0 | §9 | 2.617 / 2.505 | a / a | 14.7% / 12.7% |
| 0.00132 | interpolated to 150 mm² | 2.635 / 2.522 | a / a | 14.3% / 12.3% |
| 0.00265 | the 300 mm² value | 2.653 / 2.526 | a / a+c | 13.9% / 12.6% |
| 0.00396 | three times the interpolated value | 2.649 / 2.506 | a+c / a+c | 14.5% / 13.9% |
| 0.00605 | 2.7% of core resistance | 2.611 / 2.475 | a+c / a+c | 16.8% / 16.0% |

The effect is not monotonic. A small amount helps core a, which binds first. Once the pair a+c binds, more unevenness raises the overstatement. The threefold row is there because the paper's measured rise from DC to 50 Hz resistance (0.013 Ω/km) is about three times the finite-element rise for the 185 mm² four-core cable (0.004 Ω/km). That suggests the real cable may have stronger eddy effects than this model.

## 4. The field-fitted matrices do not settle it

The thesis fitted 3×3 matrices to voltages and currents on the in-service BS 5467 feeder. The same analysis on them gives overstatements of 14–26% (Table 5-5) and 21–39% (Table 6-8), depending on the phase sequence. The matching finite-element matrix gives 15–18%. All point the same way, but they are weak evidence:

* Values are printed to 1 mΩ on terms of about 6 to 53 mΩ. Rounding alone spreads the results over 9–31% and 15–47%.
* The fits include fuses, cabinet wiring and an underground repair. The author reports current-sensor errors, and results that varied widely between test cases.
* The implied adjacent-minus-opposite mutual resistance is negative in one fit and positive in the other.

## 5. How these cables differ from the Geis-Schroer cable

| | Geis-Schroer NAYY-J 4×150 | Waveform | BS 5467 |
|---|---|---|---|
| Basis | laboratory measurement, 24 °C | finite element, 20 °C values | finite element, 20 °C values; field fit |
| Mutual resistance | not reported | included | included |
| Cores | 4 aluminium sectors | 3 or 4 aluminium sectors | 4 stranded copper sectors |
| Around the cores | nothing metallic | copper concentric conductor | steel wire armour |

## 6. Limits

* No measured mutual resistance was found for any low-voltage sector cable. The conclusion rests on one group's finite-element model. The authors report agreement within 1–2% with analytical sequence impedances at 50 Hz, which does not test the small adjacent-minus-opposite difference directly.
* No 150 mm² matrix was found. The value used for it is a linear interpolation between 95 and 185 mm².
* A mutual resistance common to all cores of the Geis-Schroer cable is still unknown. §9 shows that 10% on every pair moves the overstatement by about 1 percentage point.
* Warmer conductors have more resistance, which should lower the overstatement. That was not computed.
* One segment, no earth path, no load elsewhere. These are not hosting capacities, and nothing here concerns adoption or emissions.

**Not obtained.** The Aalborg University page for "Series impedance of four-wire distribution cable with sector-shaped conductors", a UWE Bristol record on sector-shaped cable parameters and a Southampton sequence-impedance paper all returned an automated-access block. Someone opening them in a browser could check whether they print full matrices.

## 7. What is certified

* **Certified** (rational interval arithmetic, as in §9): every limit, transposed limit and overstatement in the tables of section 3. Brackets are at most 0.0002 kW·km wide. Binding cores are certified for the four-core cables. Theorem A holds for each matrix and its transposed equivalent. The certificates take the published digits as exact, after rounding the scaled matrix to six decimals.
* **Floating point:** conversion to kW·km, everything in section 4 and the power flows. For the BS 5467 cable, rounding of the printed digits spreads the overstatement over 16.9–18.2% (export) and 14.8–16.7% (import) in 2,000 random draws.
* **Direct check:** a separate power flow over 300 m gives 0.99998–1.00000 V at every certified limit of the ten published-matrix rows and about 1.0010 V at 1.001 times it. It uses explicit conductors for the Waveform cables. For BS 5467 only the 3×3 phase matrix is published, so there the check is of the solver, not of the reduction.

## 8. Reproduce

`python3 cable_matrices.py` (standard library, single process, about 6 s and 76 MB, 5/5 checks). To compare the transcription with the source files, unzip the dataset and pass its folder as the argument. That needs `openpyxl` and adds a sixth check.

SHA-256 of the files read:

* Dataset zip, `Cable impedance data 4 June 2015 v1.2.zip`, [download](https://ndownloader.figshare.com/files/17140322): `8bd75c6103a50f13c585b46021615eef39b37a8a595aade101b1b1496658dabd`
* Paper, [download](https://ndownloader.figshare.com/files/17195648): `fb3e34c71125844c3f88585d7dd89ab9cdd24a0ce06a09b61cd0f0f1df74e180`
* Thesis, [download](https://ndownloader.figshare.com/files/17145515): `e9a304937d9360faf510e8a4230d3340d3fb6316fb68e40a879f54bbe441f8ea`
