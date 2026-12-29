# A hotter solar cassette with a controlled outlet

[Design equation](AFFINITY.md) · [Model](plate.py) · [Equipment budget](cassette.csv) · [Structure sensitivity](structure.csv)

**Build a small thermodynamic test first.** A hotter cycle could drive enough compression directly to get below $5/t for electricity plus replacement medium. In the favorable Arizona weather comparison at $85.10/MWh, even an improved hypothetical cassette could spend only **$11.30/m²** on all installed equipment if its annual charge including maintenance is 9.5% and every other expense is ignored. Pricing just an illustrative support at $24/m² puts the best partial cost at **$7.05/t**. The gap is valuable information before designing a pressure enclosure.

## Design hypothesis and a falsifiable chemical target

Use a shallow contactor with a solar-absorbing rear plate. Expose the front to untreated outdoor air at a reference 420 ppm dry, then isolate it, remove residual air and heat the loaded film. Release CO₂ through a single backpressure outlet. Cool while isolated so the remaining gas re-adsorbs. Alternate cassettes to test transfer of sensible heat. This is a thermal swing with passive solar heating, a low-pressure air path and purchased residual compression. It uses no concentrated carbon inlet.

Instead of demanding the large ordering penalty found at 95 °C, **set** an illustrative entropy magnitude of 223 J/(mol K), the order measured at one loading for a [tetraamine framework](https://escholarship.org/content/qt4720551p/qt4720551p_noSplash_aa1684a90b7a0b34bc45ae8ede8fee81.pdf#page=6). Impose Hill exponent n = 4, complete supported capacity Q = 3 mol/kg and equilibrium cold uptake q_c = 2.361345 mol/kg at p₀ = 40.935 Pa and 25 °C. The [affinity equations](AFFINITY.md) require half-pressure 29.520 Pa and binding magnitude **86.636 kJ/mol**. This defines a proposed response to screen. It does not identify a compound. The quoted framework has different binding and pressure properties. No assumption of a $0.30/kg framework follows from that paper.

A synthesis team could first bracket the required cold step with [e-2 and i-2 appended Mg₂(dobpdc) controls](https://pmc.ncbi.nlm.nih.gov/articles/PMC8224824/), then test whether immobilized primary/secondary pairs on a lower-cost scaffold retain any cooperative response. Retention of the same transition after changing the scaffold is an open question. A putative coating with 80% active mass would need **3.75 mol/kg of active material** to yield 3 mol/kg of cassette fill. Test this on formed media with a full dry-mass accounting. A powder isotherm alone cannot establish the claim.

## A finite inventory and a finite number of hours

This is an optimistic process calculation with explicit prices. The cost terms cover power, the replaceable bed and a structure sensitivity. Read any positive margin as a budget for all omitted items.

1. Keep the prior [218 depth and face speed](../../sky/materials/joint.csv) of 6.498 mm and 0.09423 m/s. The [earlier void model](../../sky/amine/bed.hpp) assigns 476 kg/m³ bulk density and 1,123.1 kg/m³ solid density. Thus M = 3.093 kg/m² and V = 1/476 − 1/1123.1 = 1.210 L/kg open gas volume. No extra header volume is included.
2. Take S = 0.95 q_c as the preheated carbon loading. Test hot residual loadings q = j S/200 for j = 1,…,199. At hot temperature t the single outlet is set to p = P₅₀(t) [q/(Q−q)]^(1/4). This assumes one ideal equilibrium, no water suppression and no pressure drop on release. Retain pV/(Rt) mol/kg as gas. Net yield Y = S − q − pV/(Rt) must be positive. Re-adsorption leaves q + pV/(Rt) before the next cold charge.
3. Grant pumpdown of residual air from P = 100 kPa to sP = 1 kPa at 25 °C, with no carbon or water lost. The ideal work to send gas back to atmosphere at successively lower inlet pressure is P V (1−s+s ln s) J/kg. Charge twice that work. Require a dry fraction Y/[Y+s P V/(RT₀)] ≥ 0.995, treating all remaining air as contamination. This is only a bookkeeping condition. Actual nonselective evacuation can desorb carbon, and hot leaks, dissolved gas, oxygen and dry product moisture must be measured.
4. For illumination charge the following energy in kJ/kg per heating event. Use assumed heat capacities of 1.4 kJ/(kg K) dry fill and 2.4 kJ/(m² K) walls, net water swing w mol/kg, 45 kJ/mol incremental water duty and sensible recovery ρ.

       D = 86.636 (S−q) + 45 w + (1−ρ)(1.4 + 2.4/M)(t−T₀).

   No heat of reaction is recovered. Water binding or decomposition may be more expensive. Discarding excess moisture at no power or gas loss is favorable.
5. Set solar absorptance 0.9, thermal emittance 0.1 and front convection coefficient 2 W/(m² K). Useful heat per m² in each hot hour is 3.6 max(0, 0.9 I − L(t)) kJ, using the [loss model and hourly inputs](SOLAR.md). Take T₀ = 298.15 K on the cold side regardless of weather and charge no conditioning. The weather data vary solar input and front loss only. No optical degradation, shading, pressure-window losses or rear losses are imposed.
6. The cold time per cycle is at least the larger of M Y R T₀/(p₀ r v) seconds for r = 0.745 air-side capture and face speed v, or (9.453 min/ln 2) ln[1 + Y/(q_c−S)] for an assumed first-order uptake. Give the entire bed the inlet chemical potential. This neglects the effects of axial depletion, heat release and transport resistance. A real bed would have to satisfy the recovery and uptake tests together.
7. Sort available hourly heat from greatest to least and take a cumulative sum F(h) for h hot hours with fractional last hour. For n_c cycles the requirements are n_c M D ≤ F(h) and n_c t_cold ≤ 8,784−h in hours. Intersect the increasing heat limit and decreasing cold-time limit. This relaxation permits arbitrarily divided hours, no sequencing, instantaneous cooling and switching, full availability and no downtime. It bounds that scheduling problem with the prescribed duty and hourly inputs. Some design assumptions are optimistic and others, such as costing heat-up at the full hot loss rate, can be conservative. An operating schedule and a field yield remain unestablished.
8. Annual production is n_c M Y M_C kg/m². Price medium at $0.30/kg, replaced at five years or 25,000 strokes, whichever comes first. Purchase residual compression using K [U* − ln(p/p₀)]/η kWh/t with η the ratio of reversible work to electrical demand. Also charge pumpdown and a fan at 65% efficiency. At MPa pressures ideal gas ratios, ideal void inventory and the 25 °C reference require replacement with actual mixture fugacities and phase behavior. Do not rely on small cost differences. Only the final pure 1 atm to 15 MPa increment uses [real-fluid data](../../sky/physics/fluids.csv).

| Case | Sensible recovery | Net water, mol/kg | Fan pressure, Pa | Compression efficiency |
|---|---:|---:|---:|---:|
| Plain | 0 | 1.617 | 5 | 0.80 |
| Improved | 0.80 | 0.20 | 2 | 0.80 |
| Reversible gas | 0.80 | 0.20 | 0 | 1.00 |

These are stress cases. The last retains the pumpdown charge. The improved combination of low pressure drop, pressure containment, rapid transfer, recuperation and very low moving water is unverified. Chosen temperatures are 95, 125, 135, 145, 155, 165 and 175 °C. Temperature stability under humid oxygen and the feasibility of the thermal and pressure boundaries must be established independently.

## What could be bought?

At each temperature and tariff choose the feasible discrete cut that maximizes annual dollars remaining per m² at $5/t. Divide by **7.5% capital recovery + 2% annual maintenance** to get the equipment allowance. These rates are favorable planning assumptions. A negative margin fails even with no charged structure. Then take the greatest allowance across the test temperatures.

| Irradiance grid | Electricity, $/MWh | Case | Hot °C | kg/m²/y | Power plus medium, $/t | All remaining equipment ceiling, $/m² |
|---|---:|---|---:|---:|---:|---:|
| Phoenix | 58.50 | Improved | 155 | 702 | 2.70 | 17.02 |
| Phoenix | 85.10 | Plain | 175 | 191 | 3.33 | 3.34 |
| Phoenix | 85.10 | Improved | 165 | 529 | 2.97 | 11.30 |
| Phoenix | 85.10 | Reversible gas | 165 | 562 | 2.47 | 14.94 |
| Daejeon | 127.60 | Improved | 175 | 109 | 4.42 | 0.67 |
| Singapore | 85.10 | Improved | 165 | 252 | 3.36 | 4.37 |

This crosses weather and tariff sensitivities deliberately. The $58.50/MWh series is from New Mexico. For example, the Phoenix $85.10 improved point needs **1.257 MPa CO₂ partial pressure**, 0.418 mol/kg gas retained, 1.478 mol/kg usable stroke, about 2,631 annual cycles and 1,000 kWh thermal per tonne. It spends $2.62/t electricity and $0.35/t replacement medium. Only $1.074/m²-year remains. Its $2.97 subtotal excludes the cassette itself.

As a scale check, the [NREL Q1 2022 PV cost benchmark, commercial structural balance of system](https://www.nrel.gov/docs/fy22osti/83586.pdf#page=39) lists $24 and $35 per module m² for fixed-tilt ground-mount racking in its two estimates, in 2021 real dollars. These are PV material benchmarks. No DAC price or universal minimum is implied. Use flat sensitivities of $0, $5 and $24/m² **without escalating historical data**. Reoptimize each cut and temperature for lowest $/t at the given structural cost. This objective differs from maximizing the equipment allowance above.

| $24/m² structure sensitivity | Best partial $/t at $58.50/MWh | At $85.10 | At $127.60 |
|---|---:|---:|---:|
| Phoenix plain | 8.86 | 10.76 | 13.24 |
| Phoenix improved | 5.91 | **7.05** | 8.57 |
| Phoenix reversible gas | 5.24 | 6.25 | 7.60 |
| Daejeon improved | 9.31 | 11.32 | **14.10** |
| Singapore improved | 7.80 | 9.51 | 11.82 |

The Phoenix $7.05 result occurs at 155 °C and 728 kPa with about 699 kg/m²-year. Electricity is $3.52/t, replacement medium $0.27/t and structure $3.26/t. No additional pressure enclosure, valves, collector coating, heat exchanger, grid service, compression capital, buffer storage, conditioning, drying, labor, land, certification, insurance, tax, end-of-life expense or downstream storage has been charged. A realistic quote must cover those costs. None of the positive margins represents a delivered offer.

## How long would the bed have to last?

At the selected 165 °C Phoenix point above, fix geometry and stroke. If L is product revenue less electricity and structure charge in $/t, the maximum initial media price is L M_C Y min(25,000, 5 n_c)/1000 per kg. For L ≤ 0 no positive price fits. Inverting the same equation gives the [minimum number of paid strokes](calendar.csv).

* With no structure expense a $0.30/kg medium needs at least **1,939 strokes** and can cost at most $2.04/kg at the five-year limit. With only 1,000 strokes the electricity and replacement subtotal rises to $7.23/t.
* With $5/m² of structure it needs at least **3,113 strokes**. The maximum price is $1.27/kg at the calendar limit. At $24/m² no positive media price fits this particular stroke.

A useful distinction is that [Kim et al., Fig. 4B](https://escholarship.org/content/qt4720551p/qt4720551p_noSplash_aa1684a90b7a0b34bc45ae8ede8fee81.pdf) studied 1,000 humid cycles on an appended tetraamine using 4% CO₂ in nitrogen at 100 °C and a humid CO₂ purge at 180 °C. That is evidence of high-temperature cycling in a **different** environment. It establishes neither the maximum life of that material nor any life of the proposed cassette. The authors also flag volatility of diamine systems. Monitor retained nitrogen, off-gas amines, crystallinity, mass and full recovery after thermal cycling.

## A 10 g experiment that distinguishes uptake from usable product

For the 165 °C improved point, 10 g of complete fill starts with **22.433 mmol** of CO₂. At the target partial pressure, 3.477 mmol remain on the solid and 4.176 mmol occupy the nominal 12.10 mL pore volume. That leaves **14.780 mmol**, or 0.650 g, to collect. The modeled heat per event is 2.342 kJ. Repeat the inventory calculation with the separately calibrated valve, sample loop and header volumes. [Computed sensitivity](coupon.csv) holds the hot cut, bed sample, chemistry and water duty fixed. The area and cost columns assume the same added gas volume per kg at scale.

| Extra hot volume per 10 g | Usable g if pressure is attained | Dry fraction with all residual air | Maximum equipment $/m² |
|---|---:|---:|---:|
| 0 mL | 0.650 | 0.99967 | 11.30 |
| 10 mL | 0.499 | 0.99921 | 7.72 |
| 20 mL | 0.347 | 0.99836 | 4.13 |
| 30 mL | 0.195 | 0.99618 | 0.55 |
| 35 mL | 0.119 | 0.99302 | Fails purity |

At 54.95 mL **total** hot volume the ideal gas inventory alone consumes the whole nominal release, leaving zero at the specified pressure. A 45 mL external connection would exceed that threshold. Subtracting a gas blank after an experiment cannot recover pressure never attained. For a colder manifold use the sum of Vᵢ/Tᵢ over distinct volumes and the gas mixture equation of state. The predicted ideal slope is −0.345 mmol per mL of additional hot space.

Use an independently calibrated inert blank with the same displaced volume and a second known external volume to test this slope. Record dry CO₂, moisture, inerts, pressure, temperature and integrated gas leaving every connection, including the vacuum line. Compare the solid and gas inventory before and after recooling. A known-volume pressure reading alone does not measure recovered product. For a first check, require the carbon balance residual with its uncertainty to be smaller than the expected 3.45 mmol difference between volumes 10 mL apart. Re-evaluate the pressure model if the interval for the measured slope excludes the fitted real-gas prediction. Reject the proposed design point if even the upper credible delivered quantity and lower credible electrical draw cannot cover a documented area quote.

## Test conditions that would change the decision

* **Chemistry.** Check whether the complete formed medium has q_c ≥ 2.36 mol/kg, the required transition pressure and a step steep enough to maintain loading through the dry and wet conditions. Measure the water that actually leaves in a closed thermal stroke. The improved case needs no more than 0.20 mol/kg moving through the assumed 45 kJ/mol duty. Any greater water duty must be substituted in the model.
* **Pressure.** Compare integrated delivery against the pressure and headspace equation at more than one residual fraction. Account for CO₂ released during pumpdown and carbon still in the external header. A falling-pressure curve tests the equilibrium model even if no practical control valve can track it. The modeled temperatures and pressures are equilibrium targets only. Hardware requires qualified pressure, thermal, chemical and oxygen-compatibility review.
* **Economics.** Ask for a total installed area quote that includes pressure cycling, recuperation, dry air service, shielding, controls and compression. Compare annualized totals to at most $1.074/m²-year for the cited Phoenix point. A $24/m² rack alone draws $2.28/m²-year on the assumed charge. A new support concept or a different optical geometry could change the result, but it would also change the capture area, duty or timing.
