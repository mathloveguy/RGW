# Electrifying capture from air

**Repeat the water measurement on the conductive aerogel before making a cartridge.** A recent 400 ppm experiment could justify a 45 wt% active composite for the [218 material target](../sites/README.md) if its published water ratio holds. An integration of the accompanying sensor curves would instead reject *every* inert dilution. The difference is large enough to decide the experiment. Neither interpretation makes electrical regeneration economical at $5 per tonne.

[Trace reconciliation](DATA.md) · [Release-pressure bound](LIFT.md) · [Cartridge model and cost](CARTRIDGE.md) · [Power](power.csv) · [Electrochemical limits](redox.csv)

## What was tested

Price electricity at the [2025 US industrial mean](../energy/README.md), $85.10/MWh. Each line prices a different boundary, per tonne at that boundary. The feed, active mass basis and product all matter.

| Approach | Evidence in air or simulated air | Electricity alone |
|---|---|---:|
| Resin with electrochemical alkaline regeneration | [Shu et al., 2022, experimental conditions, Fig. 4, Table 2 and energy discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC9386902/) measured 1.04 ± 0.04 mol/kg dry resin outdoors at 412 ± 12 ppm and 84 ± 9% RH. The separate five indoor cycles gave 1.34 adsorbed and 1.17 desorbed. The process yielded >95% CO₂. Cell energy of 537 ± 33 kJ/mol is for the indoor runs. | $288/t indoor cell |
| Proton-coupled redox electrode | [Hou et al., 24 Dec 2026, abstract](https://doi.org/10.1002/aenm.72005) report benzo[c]cinnoline (BCC) plus diaminodiphenylamine, nominal 400 ppm and 21% O₂, 200 h, 6.2 mol/kg **BCC**, 94.2% Faradaic efficiency, 95.6 kJ/mol input. Product purity, retained water, inactive mass and outdoor stability are unresolved here. | $51.35/t on reported basis |
| Joule-heated amine aerogel | [Shen et al., 2026, Figs. 3–5](https://doi.org/10.1038/s41467-026-75916-7) report N5-dGA at 400 ppm **in N₂**, 25 °C and 80% RH, 6.57 mol/kg. Use 3.40 GJ/t regeneration plus 0.99 GJ/t auxiliaries from their model. Release used flowing argon. | $80.37/t regeneration, $103.77/t with auxiliaries |

Electrical heat and a reversible redox reaction are different mechanisms. At $5/t the budget for all grid energy is only **9.31 kJ/mol**. The [reversible dry electric service](../energy/README.md) to pure product at 15 MPa and 74.5% recovery already costs $16.34/t. This is a check on a complete all-electric process without outside exergy. Never add that bound to measured consumption. For the electrode option, even granting Hou's capacity in a coupon, the BCC mass fraction times retained capacity fraction must reach 0.381 or 0.405 per dry finished kilogram to meet 218 or 7269 respectively. Measure total cell mass and working fluid separately.

One apparently small number has different dimensions. [Redox-decoupled electrolysis, 2026, abstract](https://doi.org/10.1038/s44286-026-00391-2) reports 0.22 **GJ m² yr/t²** at 50 mA/cm². For capacity Y in t/(m² yr) on the same area and calendar convention, its energy is 0.22 Y GJ/t. Even if all remaining duties were free, cell energy and 7%, 25-year financing of K dollars per square metre cost

    5.2006 Y + 0.08581 K / Y   dollars per tonne.

Thus Y ≤ 0.961 with free hardware. Maximizing the allowed K gives **$14.01/m² at Y = 0.481**. This envelopes possible values at that normalized metric. It does not assert the current or throughput can be independently changed. Treating that metric as a complete pure, compressed, all-electric service would require Y ≥ 3.14 by reversible work alone. The process boundary must include air contacting, complete solution regeneration and product delivery before making that comparison.

**Even free regeneration heat may leave too much compression work.** If 60.7 kJ/mol is the release-weighted isosteric heat bound and the cold curve is concave, an 80 °C thermal swing with 95% release costs at least **$6.43/t** for variable-pressure gas collection to 100 kPa on the US tariff, before dense delivery. The [proof and isostere experiment](LIFT.md) allow heterogeneous sites and give an explicit way for a humidity or field response to change the result. This idealized replacement is separate from the Joule-heating case.

## Two experiments with a clear stopping rule

1. **Water check.** Use qualified, characterized N5-dGA or a laboratory reproduction. Repeat the authors' nitrogen dilution control with empty apparatus, matched inert packing and the active bed. Then use 420 ppm dry CO₂ in oxygenated air at 100 kPa and 25 °C, matched dry and 80% RH tests, overlapping clocks, measured in/out wet molar flow, reference dew point, pressure, gas temperature, independent CO₂ and gravimetric closure. A timing-equivalent water offset of 25 s at the original flow separates two interpretations. At 65 mg require the blank-integral uncertainty below 0.1 mol/kg, equivalent to 0.35 s of that inlet water supply. Close water recovered as condensate, vapor and retained mass. Report confidence limits including blank and lot effects.
2. **Forming check.** Clamp a 45% active coupon between weighed open, conductive supports with perimeter current collectors. Measure the support-only blank, open fraction, thickness, pressure loss and uptake under compression. Only if lower confidence limits on carbon exceed 2.361 mol/kg **and** upper limits on water stay below 1.617 mol/kg, test intrinsic half-time ≤9.45 min on a separate differential sample. Then measure reversible release, heat, pressure and aging on the same device, including an oxygen exposure challenge and a separate product port without carrier gas. Require measured quantity and purity at pressure. See the [dimensioned trial](CARTRIDGE.md).

This would test whether the material works. It would not resolve the electricity cost. The [authors' plant model](DATA.md) already gives about $948–1,012 per net tonne in 2022 dollars including capital, operating costs, transport and storage. Our conditional retrofit is a cost sensitivity, with no experimental validation or site-specific bid.

## Reproduction

From this directory, `python3 -B device.py` uses the deposited [integrals](integrals.csv) and [source checks](checks.csv) to recreate the cost and device tables. Run `python3 -B lift.py` for the pressure table. Rebuild those two inputs and the [peak diagnostics](peaks.csv) with `python3 -B traces.py /path/to/41467_2026_75916_MOESM3_ESM.xlsx` using the [original workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13500661.1/41467_2026_75916_MOESM3_ESM.xlsx). All scripts use the standard library. The reader verifies the workbook SHA-256. Source values and new integrations adapted from Y. Shen et al., *Nature Communications* (2026), [article and supplementary materials](https://doi.org/10.1038/s41467-026-75916-7), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All proposed devices, integrations, counterfactual prices and feasibility bounds here are independent calculations.
