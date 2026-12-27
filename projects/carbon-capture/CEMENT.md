# Can high-pressure release replace part of the compressor?

[Project](README.md) · [Model](screen.py) · [Energy results](energy.csv) · [Heat exchanger limits](exchanger.csv) · [Wet-cycle costs](humid/COST.md)

At 75% sensible heat recovery the best single release pressure on the tested grid is **3 bar**. Two outlets at **5 then 2 bar** save a modeled **$0.75/t**. At the assumed throughput this allows up to **$8.12 million** of extra overnight investment if the second outlet has no additional running cost. More than this erases the saving. Neither case approaches one twentieth of total cost.

## Same kiln, two denominators

Source throughout this section is Hughes and Cvetic, [DOE/NETL-2023/3856](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf), 31 March 2023. Class 4 estimates in November 2022 USD. Use the coal/coke preheater and precalciner kiln, 1.5 million tonnes/year of cement nameplate, 91.4% clinker, operating 85% of the year. Compare retrofits before incentives, transport and storage.

* [Exhibits 5-3 and 5-11](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=51). The kiln emits 9,966 kmol/h of wet gas at 160 °C and 0.10 MPa, 30.75 mol% CO₂ and 5.95% water. In CM95-B a gas boiler adds exhaust, diluting CO₂ to 19.96%. CANSOLV captures nominally 95% of the combined CO₂. The cooled product is 99.95 mol% CO₂ at 15.27 MPa absolute and 30 °C, with 500 ppmv water. A replacement must retain at least 95% kiln recovery through all vents, preserve product quality and also account for any emissions from new utilities.
* [Exhibits 5-13 to 5-16](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=58). CM95-B costs $48.1 capital, $13.7 fixed, $9.3 variable and $27.7 purchased energy per gross tonne captured. Total **$98.80**, target **$4.94**. Even a modeled 50% reboiler duty cut leaves $89/t (§8.3). Changing only the solvent cannot remove the downstream cost.
* [Exhibit 8-11](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=158). Removing the boiler changes the mass denominator. Hold original kiln service fixed at 0.95 × 1,181,467 = 1,122,394 t/year at full load, or **954,035 t/year** at 85%. This is 128.13 t/h, also obtained from the inlet mole balance. The exhibit's annual figures correspond to 8,760 hours, as confirmed by the product flow. Apply utilization once to every flow.
* [Exhibits 5-53 to 5-58](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=87). CM95-B6 gets 30% of required heat from the host. For a project with this opportunity, compare annual cost at fixed kiln service against B6. Its gross cost is slightly higher, yet it spends less overall because it treats less boiler exhaust.

| Reference | Full-load gross t/year | $/gross t | $/original kiln t captured | One twentieth per kiln t |
|---|---:|---:|---:|---:|
| B | 1,426,677 | 98.80 | 125.58 | 6.28 |
| B6 | 1,325,543 | 98.90 | 116.80 | **5.84** |

Divide annualized spend by the common kiln service above, assuming uniform nominal recovery of the mixed streams. Require the **$4.94** test as well for a claim about gross unit cost. [Exhibit 5-84](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=112) reports $127.4 and $118.0 per tonne of direct emissions avoided, deducting all boiler CO₂. That third metric excludes grid and lifecycle emissions.

### Rebuild the compressor bill

NETL [§8.2 and Exhibit 8-8](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=153) allocate purchased electricity separately. Use the share of compression, drying and aftercooling in total plant cost, then add glycol consumption and disposal. The common retrofit multiplier cancels.

    (52,889 + 470) / 518,453 × (48.10 + 2.87 + 0.94 + 8.98 + 4.31) + 0.59 + 0.03
    = $7.33/t, consistent with the plotted $7.3/t.

Compressor electricity adds at least 12,490 kW / 162.862 t/h × $0.06728/kWh = **$5.16/t**, counting even the water in the product as CO₂. At the chart's precision the total is about $12.46/t. The 8.84% annual capital charge in Exhibit 2-3 applies to overnight investment. Even with every other cost zero, the gross budget would allow about $67.8 million against B's $659.34 million.

## Heat available to a new process

Use a fixed amount of free heat from B6, without claiming this heat exists at any particular kiln. B6's boiler covers 70%, so the assumed remaining 30% equals 3/7 of the boiler duty. Dividing by 128.13 t/h puts this on the new boiler-free service basis.

| Heat assumption | Calculation | MW | GJ/t |
|---|---|---:|---:|
| Steam equivalent | 327,628 lb/h × (1,190 − 28) Btu/lb × 3/7 | 47.82 | 1.344 |
| Generous fuel equivalent | 133.472 MW higher heating value × 3/7 | 57.20 | 1.607 |

[Exhibit A-15](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=186) has an inconsistent summary box labeling B6 wet and unintegrated. Use §5.8.1, Exhibits 5-53 and A-16 and the diagram's flows. The implied boiler efficiency of 83.59% agrees with [A-3](https://www.netl.doe.gov/projects/files/AnalysisofCarbonCaptureRetrofitsforCementPlants_033123.pdf#page=174) using 490,805 lb/h and 199.949 MW. The figure shows gross steam enthalpy rise, an optimistic proxy for useful heat. The gas reduction from B to B6 also reflects less exhaust to treat.

Charge excess heat at $4.61/MMBtu, or $4.37/GJ delivered with zero conversion loss. This is an optimistic price proxy. B6's 71 psia steam would condense near 151 °C, barely above the 150 °C case. Verify temperature, flow, hours, heat exchanger approach and alternative uses. More lower-grade heat might be available at another site.

**Direct emissions matter.** B6 avoids 1,325,543 − 213,678 = 1,111,865 t/year at full load. The candidate's 95% kiln collection leaves 9.38 kg of allowable new site CO₂ per tonne collected to match that. B6's boiler gives about 50.76 kg/GJ of fuel. The best nine-outlet steam case still needs 0.680 GJ/t. Uncaptured gas heat would emit 34.53 kg/t even with perfect conversion. Low-emission heat or additional capture and a new cost balance are necessary. Check power and upstream emissions separately.

## Pressure search

[Veneman et al. (2013), pp. 2102–2105, Figure 2](https://ris.utwente.nl/ws/portalfiles/portal/519019935/1-s2.0-S1876610213003329-main.pdf#page=4) tested a supported amine, TEPA on HP-2MG, at 40 °C with 6.7% CO₂ in nitrogen, then regenerated at 140 or 150 °C. [Readings](release.csv) approximate plotted marker centers at 1–9 bar. At 140 °C and 5 bar the plot gives 0.62 mol/kg, consistent with the text's roughly 0.6. [Veneman's later stability study, chapter 2 §3.3](https://ris.utwente.nl/ws/portalfiles/portal/6052413/thesis_R_Veneman.pdf#page=66) reports degradation risks for TEPA materials at these temperatures.

Treat each reading q(p) as cumulative release in an ideal sequence of decreasing pressures. For 5 then 2 bar at 150 °C, collect 0.89 mol/kg at 5 bar and another 1.50 − 0.89 = 0.61 at 2 bar. Keep the outlets separate to enter different compression stages. All 2 × (2⁹ − 1) subsets were evaluated. This extrapolates separate lab readings to sequential operation and a different feed. Actual intermediate yields, dry purity, pressure retention, gas trapped in the bed, capacity on a wet kiln stream, cycle time and recovery remain unknown. Equipment is implicitly resized to deliver the same tonnes. Nothing here proves that it can.

* [Pure CO₂ properties](https://coolprop.org/fluid_properties/fluids/CarbonDioxide.html) give the reversible isothermal work from p to 15.27 MPa at 30 °C as the difference in specific Gibbs energy divided by 3,600 for J/kg to kWh/t. [Check](properties.py) against ∫v dp split at saturation using the same equation of state. Weight [each value](work.csv) by incremental release. Divide by 0.69836, the reversible 2 bar work divided by B's actual specific electricity. This transfers an effective ratio across pressures, with 1.0 as an ideal sensitivity. Ignore water and interstage penalties.
* Retain the paper's model values for reaction heat (1.5 GJ/t), heat capacity (1.5 kJ/kg/K) and sensible heat recovery r (75%). Use the actual test temperature swing. For final working capacity q in mol/kg, unrecovered heating adds `(1 − r) × 1.5 × (T − 40) / (44.0095 q)` GJ/t. Add the paid heat and compression bills. Omit all capital, other electricity, water cycling, gas cleanup, sorbent loss and operation costs to favor the candidate.

| Maximum outlets | Best release, bar absolute | kWh/t | Total heat GJ/t | Steam basis $/t | Generous fuel basis $/t |
|---:|---|---:|---:|---:|---:|
| 1 | 3 | 67.56 | 2.250 | 8.51 | 7.35 |
| 2 | 5 → 2 | 64.50 | 2.125 | 7.75 | 6.60 |
| 3 | 7 → 4 → 2 | 60.88 | 2.125 | 7.51 | 6.36 |
| 9 | 9 down to 1 | 62.66 | 2.024 | 7.19 | 6.04 |

All winners above use 150 °C. At 140 °C the best nine-outlet steam case costs $7.46/t. With the transferred compression ratio, a ±0.02 mol/kg reading stress bounds the steam minimum between $7.14 and $7.23/t (rounded outward). At fixed final q, increasing any earlier q shifts more output to higher pressure. With purchased heat positive throughout, cost is affine in 1/q at fixed earlier readings. Testing the endpoint combinations therefore encloses the optimum. This does not cover errors from changing feed or equipment.

Perfect compression and the generous fuel allowance together reach **$4.76/t for energy alone**. This leaves just $0.18/t against the gross target. Perfect compression with the steam estimate gives $5.92/t. These close comparisons depend on assumptions. A separate AI calculation reproduced all 16 [energy minima](energy.csv) and checked two-outlet exchanger limits by numerical search.

## What can the heat exchanger cost?

Allow recovery to vary. For an ideal balanced counterflow exchanger with constant heat capacities and no simultaneous reaction, both end differences equal (1 − r) times the inlet temperature difference. Thus `UA = C r/(1 − r)`, where C is sorbent heat capacity flow in kW/K. This assumption becomes fragile if CO₂ starts desorbing in the exchanger.

Let s = 1 − r, H be full sensible duty, F free heat, P heat price, and B the budget per tonne after electricity and a specified reserve for everything except heat and its exchanger. The affordable overnight price per kW/K is

    [B − P max(0, 1.5 + sH − F)] × annual tonnes / (0.0884 × UA).

Set y = (B/P + F − 1.5)/H. For positive B and 0 < y < 1, maximizing s(y − s)/(1 − s) gives s = 1 − √(1 − y), raised to (F − 1.5)/H if purchased heat would vanish. Optimize this price over the pressure grid. This objective differs from minimizing the energy bill alone.

| Two outlets or fewer, steam basis | Reserve $/t | Best bar | Recovery | Max $ per kW/K | Max $/m² at 10.5 W/m²/K |
|---|---:|---|---:|---:|---:|
| $4.94 gross goal | 0 | 9 → 6 | 97.73% | 74.86 | 0.79 |
| $5.84 B6 service goal | 0 | 7 → 4 | 95.02% | 361.81 | 3.80 |
| $5.84 B6 service goal | 1 | 9 → 6 | 97.96% | 60.58 | 0.64 |

[Kim et al. (2020)](https://www.sciencedirect.com/science/article/abs/pii/S1750583620305661) measured 8–10.5 W/m²/K in a different solid-to-solid exchanger at bench scale. Use the high value only as a transfer scenario. At $5.84 and zero reserve the best two-outlet point needs **2.08 million m²** for at most **$7.90 million** overnight. That spends every remaining dollar, leaving the compressor and capture plant free. Compare measured overall conductance with fully installed prices using [all cases](exchanger.csv). A one-sided film coefficient cannot establish overall conductance.
