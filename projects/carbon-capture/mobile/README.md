# Free gas per kilogram of formed sorbent

[Carbon capture](../README.md) · [Nine-bed budget](../pressure/PULSE.md) · [Distribution and changing the gap](SLOTS.md)

**The reported CALF-20 packing has about 1.17 L/kg between particles alone.** Grant a cold loading of 2.95 mol CO₂/kg and complete release. Only 0.60 mol/kg would be available for withdrawal against the project's wet 66 bar gas. The nine-bed target is 2.293 mol/kg before drying. This comparison pairs voidage and wet loading from one study. It cannot establish the change in absolute loading of one specimen over the required cycle.

A separate [bound on distribution volume](SLOTS.md) challenges the proposed 0.020 L/kg laminate even with no gas inside the solid. With the priced openings, 1 mm contact paths and a 35 m/s speed ceiling throughout, the two distribution networks alone need at least **0.01045 L/kg**, more than twice the 0.005 allocation tested in the [access example](../pressure/ACCESS.md). Prioritize a measurement of the entire isolated volume and pressure loss before endurance testing.

## What the experiment supplies

[Nguyen et al. (2024)](https://doi.org/10.1021/acs.iecr.3c04266) report structured CALF-20 with 20 wt% polysulfone. All figures here are per kilogram of extrudate including binder. [Supporting Table S3](https://ndownloader.figshare.com/files/44429604#page=7) lists a 16.7 g charge in a 78.6 mm long, 28.2 mm ID column. The table marks bed voidage 0.40 and particle density 570 kg/m³ as measured, while the text describes density as estimated. Particle void fraction 0.35 is an assumption. The calculation omits internal gas and all connected pipework.

Use the [authors' preprint](https://doi.org/10.26434/chemrxiv-2023-f3rzv), §§2.1–2.3, 3.2 and 6, Table 4. The high loading comes from **0.97 bar total at 22.2 °C, 13% relative humidity, with CO₂ as carrier**. Water uptake was 0.137 mol/kg. At 32% RH the corresponding values are 2.51 CO₂ and 1.07 water at 22.7 °C. They inferred CO₂ by combining total uptake on about 70 mg by thermogravimetry and water uptake from the column balance. Thus the two observations refer to the same formulation under similar conditions. They involve different specimens and neither measures release at 145 °C and 66 bar. A new experiment would need free-gas, dead-volume and buoyancy corrections on one basis at both endpoints.

## Let the entire loading leave

Use the [project gas table](../pressure/results/wet.csv) at 145 °C, 66 bar absolute and 0.0352 mol water per mol CO₂. The forced-vapor HEOS concentration is 2.04739 mol CO₂/L. Credit every cold gas molecule as CO₂, or 0.03950 mol/L by the ideal gas law at the experimental conditions. For external volume V in L/kg the inventory ceiling in this scenario is

    delivered ≤ 2.95 − (2.04739 − 0.03950) V.

It presumes unchanging accessible volume, no compression or gas transfer from outside the bed, no hot residual loading and no losses. **V must be at most 0.327 L/kg** to reach the nine-bed delivery. Vary how the external space is inferred and repeat with an ideal hot gas (1.83381 mol CO₂/L).

| External space basis | L/kg | Swing needed, HEOS | Deliverable, HEOS | Deliverable, ideal |
|---|---:|---:|---:|---:|
| Voidage divided by solid fraction and particle density | 1.170 | 4.642 | 0.602 | 0.851 |
| Voidage times cylindrical volume divided by mass | 1.176 | 4.654 | 0.589 | 0.840 |
| Cylindrical volume less particle volume, per mass | 1.185 | 4.673 | 0.570 | 0.823 |
| Nominal 40 mL less particle volume, per mass | 0.641 | 3.580 | 1.663 | 1.800 |

Amounts are mol CO₂/kg. The dimensions give 49.09 mL while the text calls the column 40 mL. The dimensions, voidage and density predict 16.79 g, close to 16.7 g. The last row deliberately favors the smaller nominal volume and drops the stated voidage. The first row requires at least **3.81 times** as much material at unchanged cycle time. Just scaling the [first fill and replacement bill](../pressure/results/ledger.csv) at the same assumed price per formed kilogram and life would move it from $0.483 to $1.84/t. This is a sensitivity, with no CALF-20 price or heat budget inferred.

There is also a cold-end problem. [Table S2](https://ndownloader.figshare.com/files/44429604#page=6) gives the dry dual-site Langmuir fit. Using the kiln model's maximum 0.32279 bar CO₂ at 34 °C gives **2.235 mol/kg** before allowing for water, nitrogen, the concentration decline or any hot retention. This dry fit is a separate comparison, not a wet upper bound. Reranking the material would require better matched evidence or a different cycle. No vendor cost, independent expert review, qualified hardware or emissions result follows.

Run `python3 -B inventory.py` here with Python 3.10+. The [calculation](inventory.py) prints the table, checks the original pressure-shell cost and regenerates [ports.csv](ports.csv) and [gaps.csv](gaps.csv) using the adjacent pressure study. No optional property library is needed.
