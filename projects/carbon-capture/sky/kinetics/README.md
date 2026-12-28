# Can a published release curve decide the 180-second switch?

**No matching outdoor-air trace was found.** Keep 0.001, 0.003 and 0.010 s⁻¹ as hypotheses. None of the sources below identifies a common water and CO₂ relaxation coefficient for the [10 g Lewatit VP OC 1065 cartridge](../thermal/README.md) as it cools from 110 °C into an 18 kPa absolute line. Published vacuum data do expose a denominator error that can reverse the switch.

## What the closest vacuum experiment actually constrains

[Bos, Pietersen and Brilman (2019), §§2–3](https://ris.utwente.nl/ws/portalfiles/portal/114627958/Bos_2019_Production_of_high_purity_CO2_from_air_using_solid_amine_sorbents.pdf#page=2) used **400 ppm CO₂ in nitrogen** at 20 °C to load a 30.4 g dry bed to equilibrium. Exclude their 5,000 ppm experiments. The comparison below uses no injected steam. The 116 °C figure is a spatial estimate with a hotter wall, not an isothermal 110 °C specimen. [Fig. 4](https://ris.utwente.nl/ws/portalfiles/portal/114627958/Bos_2019_Production_of_high_purity_CO2_from_air_using_solid_amine_sorbents.pdf#page=5) reaches 20 kPa on dry feed. [Fig. 6](https://ris.utwente.nl/ws/portalfiles/portal/114627958/Bos_2019_Production_of_high_purity_CO2_from_air_using_solid_amine_sorbents.pdf#page=6) includes both species on humid feed at 50 kPa. These are diagnostic analogues outside the ordinary-air comparison.

| Feed RH, gas | Remaining loading at 0 / 600 / 900 s / end, mol/kg | Apparent rate interval at 600–900 s, 10⁻³/s |
|---|---|---:|
| Dry, CO₂ | 1.045 / 0.695 / 0.612 / 0.413 | 0.42–1.16 |
| 68%, CO₂ | 1.192 / 0.877 / 0.778 / 0.731 | 0.40–3.81 |
| 69%, CO₂ | 1.132 / 0.765 / 0.657 / 0.610 | 0.51–3.99 |
| 68%, H₂O | 3.192 / 1.991 / 1.555 / 0.940 | 0.82–1.78 |
| 69%, H₂O | 3.970 / 1.758 / 1.372 / 1.294 | 0.83–5.95 |

These are approximate vector plot readings with digits retained for arithmetic. Use the vertical coordinates of the cumulative bar edges and the paper's definition of residual loading. For q′ = −k(t)(q−q*), the mean k over this interval is at least ln(q600/q900)/300 if q* ≥ 0. A **conditional upper** is ln[(q600−qend)/(q900−qend)]/300 only if q* ≤ qend throughout. This follows by integrating the log derivatives of q and q−qend. Without the second assumption there is no finite upper from the two readings alone. Time-dependent partial pressures can violate it. The measured inventory can include gas holdup and thermal lag. Desorption stopped at a diluted analyzer cutoff, and average water balance closure was only 79%. These ranges describe a surrogate on the plotted inventory. They are neither confidence intervals nor bounds on the project's intrinsic hot k.

## A concrete way to misclassify an experiment

In [Fig. 13](https://ris.utwente.nl/ws/portalfiles/portal/114627958/Bos_2019_Production_of_high_purity_CO2_from_air_using_solid_amine_sorbents.pdf#page=9), 66% RH and 50 kPa, the zero-steam CO₂ curve stays near 1.193 mol/kg through about 320 s, then falls to about 0.949 at 500 s and 0.730 at the end. **The first 180 s on the plotted clock are flat.** Even taking 320 s as a hypothetical release origin gives only 20% of the initial loading by 500 s, yet 53% of eventual withdrawn CO₂. That second percentage would cross the switch threshold. The chart does not synchronize 320 s with a known valve opening. The cyclic laboratory system must divide by the preceding **net uptake** after a measured lean state. Eventual withdrawal is unavailable at decision time.

Other primary evidence has different boundaries. [Rezo et al., §2](https://chemistry-europe.onlinelibrary.wiley.com/doi/full/10.1002/ceat.70349) use conditioned outdoor air. Their 223.8 g bed opens at 60 °C, reaches about 88 °C during 240 min of vacuum, and the reported rate fit addresses adsorption. [Schellevis and Brilman, Fig. 8](https://doi.org/10.1039/D3RE00460K) used indoor air near 476 ppm, 20% RH and steam assistance. Their hot fluid reached 110 °C, the bed about 98 °C. [Elfving et al., §2](https://lutpub.lut.fi/bitstream/handle/10024/161588/elfving_et_al_experimental_comparison_publishers_version.pdf?isAllowed=y&sequence=3#page=4) used a proprietary resin. The [solar trial](../solar/README.md) adds a silica water source and operates near atmospheric pressure.

## Resolution needed on this coupon

The [fixed split simulation](../thermal/time318.csv) releases 46.42% by 180 s after opening. It reaches 50% at 204 s if held high. The 3 kPa [control](../thermal/time315.csv) reaches half at 173.5 s. Both use k = 0.010/s at 110 °C. Fitting the outlet fractions as 1−exp(−kt) instead would give 0.00347 and 0.00401/s, straddling ln(2)/180 = 0.00385/s despite the same material input.

At 180 s the split's modeled deficit to the threshold is **17.97 mg CO₂** beside **389.26 mg H₂O** released. A water accounting error of 4.62% alone can reverse a gravimetric decision. Use synchronized species-resolved outlet integrals, include condensate, line inventory and sensor delay, and record pressure and bed temperature. If the combined uncertainty in released CO₂ minus half the measured uptake spans zero, classify the switch as unresolved. Fit each species separately against the actual thermal and pressure histories.

Run `python3 -B interval.py` here for [the calculation](interval.py). The model-only uptake proxy is total withdrawn CO₂ plus cold purge loss at approximate periodic closure. This retrospective check cannot replace the live uptake measurement.
