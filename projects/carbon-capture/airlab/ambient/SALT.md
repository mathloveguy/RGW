# What a supported potassium salt can buy

[Overview](README.md) · [Mass screen](salt_mass.csv) · [Pressure](salt_pressure.csv) · [Warm contactor](hot_face.csv) · [Crystallizer](crystallizer.csv) · [Calculations](salt.py)

**Decision.** Use potassium carbonate as a humidity-sensitive control. Its stoichiometry and the observed loss of uptake in wet air disqualify a simple substitution for either low-water thermal target. Bulk solid phases give a second, independent warning about attainable pressure. Heating only the exposed surface to suppress deliquescence still heats the passing air. Passive capture into KOH crystals has a different, large regeneration bill.

## How much salt would fit?

[de Groot et al., sections 4.3–4.5, Figs. 4–10](https://www.sciencedirect.com/science/article/pii/S2212982026003355) report functional capacity after 90 minutes on carbon nanofiber supports at 30 °C and atmospheric CO₂ concentration. Uptake is about **0.5 mol CO₂ per mol K₂CO₃** up to roughly 40% RH, falling to about **0.15** at the wet end. Capture can continue beyond 90 minutes. Raising humidity can also release previously captured carbon. The bulk deliquescence threshold near 43% RH for pure carbonate and the predicted transition near 51% RH with CO₂ are different. Support polarity and history affect the crossover. Changing the support did not eliminate the wet loss. The [journal record](https://doi.org/10.1016/j.jcou.2026.103646) assigns the study to the January 2027 issue.

For conversion f and q mol CO₂/kg dry complete medium, mass conservation requires at least 0.138205 q/f kg of anhydrous salt per kg of medium.

| Conversion | Minimum salt for 7269 | Minimum salt for 218 | Maximum at 70 wt% salt, mol/kg |
|---|---:|---:|---:|
| 1.00 | 34.7% | 32.6% | 5.065 |
| 0.50 | 69.4% | 65.3% | 2.532 |
| 0.15 | 231.4% | 217.6% | 0.760 |

Carrying fractional conversion over to such thick deposits is an unverified extrapolation. In particular the 70% RH observation cannot establish an 80% RH rate. [Rodríguez-Mosqueda et al., R1–R3 and Fig. 16](https://ris.utwente.nl/ws/files/76358091/Rodriguez_Mosqueda2018parametrical.pdf#page=2) give the following approximate heats at 300 K.

| Adsorption reaction | ΔH, kJ per mol of reaction |
|---|---:|
| K₂CO₃ + 1.5 H₂O(g) → K₂CO₃·1.5 H₂O | −101.0 |
| K₂CO₃ + CO₂ + H₂O(g) → 2 KHCO₃ | −141.7 |
| K₂CO₃·1.5 H₂O + CO₂ → 2 KHCO₃ + 0.5 H₂O(g) | −40.7 |

On the anhydrous baseline even pure bicarbonate formation uses one water equivalent per CO₂. That alone exceeds the [water targets](../../sky/materials/README.md) by factors of 5.23 and 1.46. Starting with hydrate changes the **incremental** water swing and mass denominator. Report pre-existing water and any transient solution separately from desorbed vapor. A hydrate cycle can have a small or negative incremental uptake while still carrying a large absolute inventory.

## Test the pressure before developing a cartridge

Let carbon pressure in the cold step be p₀ = 40.935 Pa and water pressures be w_c and w_h. For a two-solid plateau with unit solid activities, constant reaction enthalpy and ideal gases, the cold equilibrium carbon pressure may be **at most** p₀ to permit adsorption. Set D = (1/T_c − 1/T_h)/R. The integrated van ’t Hoff relation gives separate ceilings for unchanged solid pairs.

* Hydrate to bicarbonate gives ln(p_h/p₀) ≤ 40700 D + 0.5 ln(w_h/w_c). Grant saturated steam at T_h to maximize p_h.
* Dry carbonate to bicarbonate gives ln(p_h/p₀) ≤ 141700 D − ln(w_h/w_c). For a dry, initially evacuated vessel retaining the two equimolar gas products with no water separation, w_h = p_h. Thus ln(p_h/p₀) ≤ [141700 D + ln(w_c/p₀)]/2. Reject any calculated state with w_h above saturation.

The [pressure table](salt_pressure.csv) uses [IAPWS saturation pressure, Eq. 1](https://iapws.org/public/documents/6dGkr/Supp-sat.pdf#page=3). It charges only subsequent ideal compression at $58.50/MWh and uses the same [pure 15 MPa reference](HUMIDITY.md). At 25 → 95 °C the results are

| Cold RH | Hydrate p_h, kPa | Power, $/t | Dry p_h, kPa | Power, $/t |
|---|---:|---:|---:|---:|
| 15% | 12.39 | 5.55 | 31.97 | 4.68 |
| 40% | 7.59 | 6.00 | 52.20 | 4.23 |
| 80% | 5.36 | 6.32 | 73.82 | 3.92 |

The dry branch assumes away rehydration and deliquescence. The hydrate branch grants steam at no energetic penalty. Neither branch establishes that both solids coexist at the endpoints. Solutions, switching the solid pair, product condensation and water-selective membranes require their own chemical potentials and work balance. For scale, merely replacing reaction heat once with [the least expensive Madrid heat case](SOLAR.md) would cost $6.95/t for the hydrated reaction and $24.19/t for the dry one. Actual regeneration requires a heat and phase balance. A collector-integrated cycle would face an aperture bill instead. Do not add this indicative heat cost to a model that already charges for collectors.

In the [honeycomb experiment](https://ris.utwente.nl/ws/files/76358091/Rodriguez_Mosqueda2018parametrical.pdf#page=9) the highest reported capacity was 0.249 mol/kg adsorbent. A separate 65 °C air flush with 75 mbar water and 400 ppm inlet CO₂ produced a peak below 5,000 ppm and released half the carbon. That peak belongs to a diluted transient. It cannot be substituted for constant delivery of pure gas.

## Can sunlight keep only the sorbent dry?

Consider a different **proposed** device. The absorbing back of a thin carbon support warms the salt during capture. Air enters at 25 °C, 80% RH. At the original vapor pressure, lowering local RH to 40% requires **37.17 °C** at the surface. This does not guarantee high chemical conversion at that temperature. It isolates a heat-transfer issue that a bulk preheat calculation can miss.

Suppose the surface is a perfect CO₂ sink, with plug flow through a channel and uniform surface temperature. For 74.5% removal r the number of mass-transfer units is −ln(1−r). Let the ratio of thermal to mass transfer units be j. This is an explicit uncertainty, varied from 0.5 to 1.2. The fractional approach to surface temperature is z = 1−(1−r)^j. An equal-capacity counterflow recuperator preheats the inlet from the exiting air. Set effectiveness ε = N/(1+N) for exchanger NTU N. With temperature rises relative to ambient, the hot end has

    ΔT_out = z ΔT_surface + (1−z) ε ΔT_out
    ΔT_stack = (1−ε) ΔT_out = z ΔT_surface / (1+Nz)
    Q_gross = 29.1 ΔT_stack / (420×10⁻⁶ r)      J/mol CO₂.

This omits moist-air heat capacity, radiation, wall and latent losses. Credit local reaction heat only once. No regeneration duty enters this screen. A 15 m ideal stack has draft ≈ ρ g 15 ΔT_stack / (298.15 + ΔT_stack) for ambient density 1.18 kg/m³. Actual system resistance, wind and buoyancy from humidity also matter.

At j = 1 without recuperation the air gains 9.06 K. Gross heat is 19.15 GJ/t. Even crediting **all** 141.7 kJ/mol locally, 15.93 GJ/t remain. At $27.05/MWh-thermal that is $119.73/t. The required temperature is much lower than 95 °C here, so this price is illustrative. Even dedicating the entire $5/t to that duty requires a source below **$1.13/MWh-thermal**. A 1,000 W/m² aperture matched one-to-one to the flow face would allow at most 0.116 m/s with perfect absorption and no other heat loss. At the prior 0.078 and 0.094 m/s design velocities that means roughly 673 and 811 W/m² **while adsorbing**. Any separate regeneration aperture is additional.

At the same reference heat rate, reserving only reversible 1 atm compression at $58.50/MWh leaves $1.374/t. Required N is at least 6.21 with the dry reaction credit, 21.87 for hydrate credit, or 139.3 without local heat credit. At N = 6, even the dry reaction case still requires $2.12/t of heating. Stack draft falls from 5.12 Pa to **0.96 Pa** across that change. Heat recovery and natural flow cannot be designed independently. [Earlier wind data](../../sky/wind/README.md) treat contact area and hydraulic resistance. The [computed scenarios](hot_face.csv) include ideal fan pressure allowance for a 65% fan after purchased heat and reversible compression.

**Low-cost falsification coupon.** Compare an untreated carbon honeycomb and otherwise identical salt-loaded coupons at a low published-scale loading, 35% and nominal 70% dry mass fraction. Use aqueous impregnation with intermediate drying and weigh each increment, recording blocked channels and collected salt. Stop increasing loading if the support sheds or plugs. Determine actual anhydrous fraction from potassium assay and water analysis. On each intact coupon compare isothermal 25 °C uptake, surface-warmed uptake at the same vapor pressure and directly humidity-controlled uptake at the same surface RH. Use 420 ppm dry feed, matched residence time, a blank channel, spatial surface thermometry and dry outlet flow. Integrate both carbon and water over 90 minutes and through recovery. Verify phase identity under humidity control before and after the swing. Record pressure drop, heat flux and salt loss. A 70 wt% coupon must convert at least 46.6% for the 218 carbon target or 49.6% for 7269. Even passing that carbon test leaves the absolute hydration issue. This comparison could falsify a proposed humidity workaround cheaply. It does not justify buying a large bed.

## Passive KOH crystallization with active regeneration

[Kim et al., Nature Chemical Engineering](https://www.nature.com/articles/s44286-025-00308-5) use evaporative crystallization to collect potassium carbonate. Their [supplement, Fig. 56 and Discussions 4b, 4c and 5](https://static-content.springer-cdn.net/esm/art%3A10.1038%2Fs44286-025-00308-5/MediaObjects/44286_2025_308_MOESM1_ESM.pdf) describes an integrated loop with electrochemical regeneration. Fig. 56 specifies 3% RH, 0.5 m/s airflow and 50 mA/cm² in that trial. It reports regenerated KOH near 3.3 M. The following independent unit check uses the indexed supplement text. Confirm its typesetting and version at the publisher before relying on any discrepancy.

1. Hydroxide formation at 0.05 A and 4.20×10⁻⁷ mol/s implies about 81% charge efficiency. With two hydroxide ions per CO₂, 1.30 V and Faraday constant 96,485 C/mol, the cell takes about 1,955 kWh/t or **7.04 GJ/t**. This agrees with the stated cell duty.
2. The indexed supplementary calculation appears to use **227.78 kWh/GJ** for the cell and compressor. One kWh is 3.6 MJ, giving **277.78 kWh/GJ**. At $30/MWh, 7.04 and 0.475 GJ/t imply $58.67 and $3.96/t, versus about $48.1 and $3.25/t in Table 7. The very small pumping entry of 0.000530 GJ/t contributes $0.00442/t under the standard conversion.
3. Keep the reported $776 per annual tonne, 7.5% charge, 90% utilization and $18.1/t nonpower total from Tables 7 and 9 fixed. Table 7 includes $12.9/t water, $1.79 chemicals and $3.37 labor. These rows sum to $18.06, which supports the tabular $18.1 over a lower narrative subtotal. Reprice electricity only. The [calculation](crystallizer.csv) gives **$145.40/t** at $30/MWh, **$204.89/t** at $58.50 and **$260.43/t** at $85.10. The source's levelized value is about $134/t.

This is a sensitivity to the printed duties. The gas composition, product pressure, other dollar years and water availability have not been reconciled with the present specification. Fig. 72 also notes hydrogen crossover. The decision to reject this particular regeneration route at $5 is insensitive to the arithmetic question. Even the reported water expense alone is larger than the target.
