# LOOP_MEASUREMENTS: what installed-network measurements say about R16's return path

[Return path](RETURN_PATH.md) · [Return X/R of real lines](RETURN_XR.md) · [Measured German cables](GEIS_SCHROER.md) · [Literature check](LV_IMPEDANCE_LITERATURE.md)

24 December 2026. AI reading of public documents, without independent review. The values were transcribed from published work. We measured nothing. This says nothing about adoption or emissions.

**For one installed feeder, the transposed equivalent of an impedance matrix fitted to measurements sits far inside the proved range (g about 0.9–1.0, return X/R about 0.47). This does not bound the untransposed cable, and the feeder's neutral is earthed only at the substation.** We found no measurement that gives g or return X/R for a multi-earthed PEN feeder, so that case is still open.

## Definitions

[RETURN_PATH](RETURN_PATH.md) writes a line as $V_i=su_i+aI_i+b\sum_jI_j$ with complex $a,b$. A transposed four-wire line with the neutral eliminated has $a=Z_s-Z_m$ and $b=Z_m+Z_n-2Z_{pn}$. Then $g=|b|/|a|$ and return X/R $=\mathrm{Im}\,b/\mathrm{Re}\,b$.

For a measured 3×3 phase-to-neutral matrix we take $b$ as the mean off-diagonal entry and $a$ as the mean diagonal entry minus $b$. For sequence values, $a=Z_{11}$ and $b=(Z_{00}-Z_{11})/3$. Both give the transposed equivalent only.

Proved import bounds on return X/R at 220 V are 19.79 for $g\le1$, 15.78 for $g\le1.5$ and 13.29 for $g\le2$ ([RETURN_XR](RETURN_XR.md)). The corner argument is proved for larger $g$, up to about 5.3.

## The installed-feeder measurement

Source: A. J. Urquhart, *Accuracy of Low Voltage Electricity Distribution Network Modelling*, PhD thesis, Loughborough University, 2016 ([record](https://dspace.lboro.ac.uk/2134/21799), [PDF](https://ndownloader.figshare.com/files/17145515); SHA-256 starts `e9a30493`). The thesis is © the author; only numbers are copied here. Chapters 5 and 6 and related passages were read as extracted text. The whole thesis was not read.

* **Network.** An in-service feeder on the university campus, from a secondary substation to a building cabinet. It is a 126.7 m, 4-core 95 mm² copper cable to BS 5467 with steel wire armour and no branches (p. 117). There is one buried repair joint.
* **Earthing.** TN-S as wired: neutral and armour are both bonded at the substation. At the cabinet only the armour is bonded (p. 118). So earth and armour are not in parallel with the neutral through a second bond. **This is not a multi-earthed PEN.**
* **Method.** Two Fluke 435-II power quality analysers, one at each end, with building load plus added heaters and capacitors. The 3×3 matrix was fitted to the measured voltages and currents (chapters 5 and 6). It is a fit, not a direct injection test.

Values are in ohms for the whole 126.7 m at 50 Hz. $g$ and X/R are computed here.

| Matrix | Where | $a$ (Ω) | $b$ (Ω) | $g$ | Return X/R |
|---|---|---|---|---:|---:|
| Measured, RMS data | Table 5-5, p. 139 | 0.0257 + 0.0113j | 0.0253 + 0.0117j | 0.99 | 0.46 |
| Measured, waveform data, all tests | Table 6-8, p. 185 | 0.0277 + 0.0120j | 0.0250 + 0.0117j | 0.92 | 0.47 |
| Finite-element prediction, same cable (for comparison) | Table 5-6, p. 139 | 0.0260 + 0.0100j | 0.0247 + 0.0103j | 0.96 | 0.42 |

The source values behind the two measured rows are as follows (entries 11, 22, 33, then 12, 13, 23; the matrices are printed symmetric).

* Table 5-5: 0.050+0.018j, 0.051+0.028j, 0.052+0.023j; 0.024+0.014j, 0.027+0.007j, 0.025+0.014j.
* Table 6-8: 0.053+0.022j, 0.051+0.028j, 0.054+0.021j; 0.026+0.014j, 0.024+0.006j, 0.025+0.015j.

**Spread.** Moving $a$ and $b$ by the printed rounding gives X/R 0.43–0.50 and $g$ 0.86–1.07. This is not a measurement error budget. Fitting each of the eight waveform tests separately (Table 6-7, p. 182) gives X/R 0.37–0.62 and $g$ 0.75–2.40. The two values above 1.5 are tests 7 ($g=2.40$) and 8 ($g=1.73$). The author warns that tests 4–8 varied little and are noise-sensitive (pp. 183–184). In tests 7 and 8, $b$ stays near its usual size and the fitted $a$ collapses. Even so, all are inside the largest $g$ with proofs. A value above 2 is outside the range of the $g\le2$ import bound.

**Model check.** The author found measured reactance above the finite-element prediction, by 17% in the zero sequence on the waveform data (p. 184). An error analysis says current-sensor tolerance does not explain the zero-sequence part (p. 190). Resistance agreed to within a few percent for the zero sequence. In our terms the effect on return X/R is small: 0.42 predicted against 0.46–0.47 measured.

## How much return current leaves the neutral

These bound nothing by themselves. They are current magnitudes without phase angles, so they give no $b$.

| Source | What was measured | Result | Opened |
|---|---|---|---|
| [Geis-Schroer et al. 2021](https://doi.org/10.3390/en14051265), Table 1, p. 4 ([KIT copy](https://publikationen.bibliothek.kit.edu/1000130071/108536494)) | German TN-C-S. Three phase currents and the PEN current on 18 feeders. Earth current $I_G$ is the residual. Oscilloscope with Hall clamps. | $I_G/I_{PEN}$ 0.06–0.66 (true RMS). At the fundamental 0.06–0.93, median about 0.28 (our median). | full text |
| same, Table 3, p. 6 | Same quantity summed at seven substation PEN busbars | 0.01–0.21 (true RMS) | full text |
| [HPA-RPD-005](https://assets.publishing.service.gov.uk/media/5a7e35f940f0b62302689e1a/HpaRpd005.pdf), p. 28, citing Cook et al. 1997 | UK underground distribution circuits, many with PME. 48 h average net current in 21 circuits. | 3.6 A average; typical range 0.1–10 A | relevant pages; Cook et al. not opened |
| [emfs.info](https://www.emfs.info/sources/distribution/) (industry information site) | The same kind of UK sample | 3.6 A, said to be 15% of neutral current on average | **search snippet only** (page returned 403) |
| Werda et al. 2008, as reported in Urquhart p. 49 | Australian LV network with neutral bonded to water pipes | metal pipes carried about 20% of the current returning to the substation | **secondary report only**; original not found |

A ratio $I_G/I_{PEN}$ cannot be turned into an earth share without the angle between the two currents. The large German ratios show that on some PEN feeders the phase and PEN currents do not sum to zero. The authors compute this residual as if each feeder were alone. From the much lower ratios at the substation busbars (their Table 3) they infer ground currents circulating between feeders. So the residual is not necessarily the share of that feeder's own return. So a cable-only matrix, like the one above, does not settle the PEN case.

## Other material that gives no g or return X/R

| Source | What it holds | Why it cannot be used | Opened |
|---|---|---|---|
| [IEC TR 60725:2012](https://cdn.standards.iteh.ai/samples/17630/71a23e96e72f4bee95c811b9402ea428/IEC-TR-60725-2012.pdf), Table 1 (p. 8) and Table 8 | National surveys of phase-to-neutral supply impedance at homes, 50 Hz. Reference values for testing: phase 0.24+j0.15 Ω, neutral 0.16+j0.10 Ω. | The surveys give loop percentiles that include the transformer. The reference split is a test convention. It would give $g=0.67$, X/R 0.63, but it is not a measured feeder. | free 15-page sample |
| [Neamt et al. 2021](https://doi.org/10.3390/en14010205), *Energies* 14, 205 | Earth-fault loop tester study in a TN network | The tester gives magnitudes. The R+jX pairs are reference values for a transformer-plus-cable loop, not a feeder's sequence data. | page summary by a fetch tool; tables not checked by us |
| [Zenodo 17366415](https://zenodo.org/records/17366415), CC BY 4.0 | Field grid impedance, 2–150 kHz, differential mode | No 50 Hz value and no return path | read-me and spreadsheet |
| [Urquhart and Thomson 2015](https://repository.lboro.ac.uk/articles/Series_impedance_of_distribution_cables_with_sector-shaped_conductors/9563330/files/17195648.pdf), IET GTD | Modelled cable impedances. It questions the perfect multi-grounded neutral for short LV cables. | calculation | searched, not read through |
| [Urquhart, CIRED loss paper](https://ndownloader.figshare.com/files/17186135) | Feeder loss measurement set-up | no impedance measurement reported in the lines checked | searched, not read through |

## What was searched and not found

Web searches in English and German covered: measured zero-sequence impedance with multi-earthed neutral; earth-fault loop impedance field surveys for TN-C-S; PEN/earth current split; Australian and New Zealand MEN neutral studies; German and Swiss *Netzimpedanz* and stray-current work; TU Dresden and Eindhoven grid impedance campaigns; UK Low Carbon Networks Fund reports; Loughborough work; net current in UK cables; and Zenodo datasets.

* No measured $Z_0$ or R+jX earth loop, paired with a positive-sequence or phase-neutral value, for any multi-earthed PEN feeder.
* No open 50 Hz dataset of installed LV feeder sequence impedances.
* The grid impedance campaigns that surfaced report harmonic or supraharmonic bands.
* North American multigrounded-neutral work was hardly searched.

**Not opened or blocked. Contents are not guessed.**

* Cook, Renew and Swanson 1997 (UK net currents).
* Werda, Chan and Freeman 2008.
* Czapp's study of loop impedance measurement under load ([record](https://www.osti.gov/etdeweb/biblio/21369030)).
* The BFH Swiss impedance reports (`arbor.bfh.ch` returned a web page instead of the PDF).
* A Korean 60 Hz impedance survey (server sent no reply).
* [Zenodo 17288691](https://zenodo.org/records/17288691) (live LV impedance measurement system design).
* The emfs.info and ENA EMF pages (403).

## Limits

* One feeder, one cable type, about 127 m, not multi-earthed.
* The effects of the fuses, protection gear and repair joint on reactance are not fully known (author, p. 199).
* The transposed $a,b$ drop the asymmetry. The full matrix differs by phase, as the source shows.
* Search tools return summaries. Rows marked as snippet or secondary are weaker than the rest.

## Next step

1. Nothing more to compute for this feeder. [CABLE_MATRICES](CABLE_MATRICES.md) already gives the single-phase limits for Table 5-5 and Table 6-8: the transposed model overstates them by 14–26% and 21–39%, depending on the phase sequence. A separate floating-point search in the session that commissioned this note reproduced those figures and the certified brackets (2.763 and 2.630 kW·km export and import for Table 5-5 in the printed order). Sampling the printed rounding of 0.0005 Ω moves the Table 5-5 figures to between 9% and 31%. The two phase sequences differ far more than a symmetric cable allows, so part of the asymmetry is probably fitting error.
2. For the PEN case, find a feeder test that records voltages with current phasors on a TN-C-S feeder. Cook et al. 1997 and Werda et al. 2008 are the unopened leads on current split. Neither is known to give impedance.

## Independent check, 24 December 2026

A second AI session compared this note with the local copies of its sources. This is an AI check, not expert review. It confirmed the German ratios (0.06–0.66 and 0.06–0.93, median 0.275, 18 feeders; 0.01–0.21 at substations), the thesis tables and the values of g and X/R drawn from them, and the figures quoted from the cable-matrix note. It corrected four statements: the headline now says the matrix is fitted and that only its transposed equivalent was placed in the proved range; the German residual currents are not read as each feeder's own earth share; the fitted-test remark is limited to tests 7 and 8; and one page number. The commissioning session re-read the two source passages behind the first two corrections. Not rechecked: the 15% figure from emfs.info (seen as a snippet), the Romanian paper, and the web links.
