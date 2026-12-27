# Saturation per gram is only half the specification

[Material comparison](../pressure/MATERIAL.md) · [Volume conversion and replay](packing.py) · [Results](packing.csv) · [Formed material](../mobile/)

**3.8 mol/kg at 1 kg/L would exceed the cited volumetric estimate.** In [Siegelman et al., p. 14](https://escholarship.org/content/qt924957dz/qt924957dz_noSplash_ecb16894f35e298ccfdecd03699ebc8f.pdf#page=14) a family of diamine-appended materials has about 3.5–4.0 mmol/g total capacity and a corresponding estimate of 79–84 volumes of CO₂ per crystal volume. [Note 53, p. 20](https://escholarship.org/content/qt924957dz/qt924957dz_noSplash_ecb16894f35e298ccfdecd03699ebc8f.pdf#page=20) defines STP as 273.15 K and 1 atm and uses approximate crystal densities from zinc analogues at 100 K. The volumetric numbers have real uncertainty. They cannot certify a particular wet magnesium adsorbent or set a universal ceiling.

Use the paper's STP and ideal molar volume 8.314462618 × 273.15 / 101.325 = 22.414 L/mol. A 1 L/kg material envelope with 0.0047 L/kg mobile pores leaves at most 0.9953 L/kg for crystals before binder. Do not independently grant the group's most favorable gravimetric and volumetric numbers. To reach 3.8 mol/kg the crystals would need 85.58 standard volumes per volume, or 90.10 with 5% of the envelope reserved for inactive binder.

| Assumed crystal volumes | Inactive fraction of envelope | Capacity, mol/kg | Fixed-bed uptake, mol/kg | Resized bed, t | Conditional $/t |
|---:|---:|---:|---:|---:|---:|
| 84 | 0 | 3.730 | 3.047 | 414 | 5.414 |
| 79 | 0 | 3.508 | 2.970 | 436 | 5.533 |
| 84 | 0.05 | 3.543 | 2.984 | 433 | 5.510 |

The original [high-capacity model](rich.csv) requires **3.06145 mol/kg** before final conditioning and uses 408 t. The fixed-bed check solves the one-zone-per-cut balances at negligible cross-zone diffusion, with the unchanged inlet dose. None of the three cases reaches the required uptake on that inventory. The resized estimates recompute the dose, installed equipment, cooling, two-film return and mixing on the same clock. They assume that inert volume displaces active crystal but does not otherwise change density, thermal properties, kinetics or cost per kg. The actual material and the [gas interfaces](FACES.md) remain unverified. The costing change is small compared with the effect of losing gas isolation or summer cooling.

For a real candidate record net moles per **formed litre** alongside mol/kg, separating pressure-dependent free gas, crystal uptake, binder, connected macrovoids and external channels. Do not subtract the entire gas sorption pore volume as mobile space without an excess-versus-absolute adsorption balance. Test high-pressure working capacity, vapor release and retained loading across the same conditioned samples.
