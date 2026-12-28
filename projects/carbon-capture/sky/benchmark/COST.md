# How much does a working DAC plant pay per atmospheric tonne?

**No defensible current figure for the specified service emerged from the public records checked on 28 December 2026.** The missing link is a plant's annualized capture cost paired with actual atmospheric CO₂ delivered at 15 MPa, with matching purity and moisture limits. Keep the [air study](../../AIR.md) as an explicit model comparison. A percentage of present plant cost remains unverified.

## Operating evidence

- **Mammoth, Iceland.** [Puro registry, MP7](https://registry.puro.earth/projects/417791) and [350Solutions' November 2026 audit, pp. 7–10 and Tables 5–6, p. 15](https://my.puro.earth/documents/content/WxMbw-CRQCOaRqYql3Ubrwo330a#page=15) verify atmospheric origin and storage during April–September 2026. Stored carbon excluding natural dissolved carbon was 1,101.70 t CO₂e. Deducting 267.97 t project emissions gives 833.73 net certificates before rounding. The same expenditure divided by net tonnes would appear **32.1% higher** than per stored tonne. Neither denominator measures dry 15 MPa output. The plant dissolves compressed CO₂ into water for injection. [Climeworks' operating update, cost section](https://climeworks.com/blog/mammoth-direct-air-capture-performance-update) reports a greater than 50% drop in operating cost per ton, without absolute cost, capital charge or currency basis.
- **SMART-DAC, Northern Ireland.** The [pilot report, Tables 2–3](https://assets.publishing.service.gov.uk/media/695cf1e134c664251c38a0ee/CO2CirculAir-B-V-final-report.pdf#page=24) distinguishes 9,697 kg taken up and 3,681 kg produced in October–December 2024. The regeneration table reports 4.8 kWh/kg CO₂. Applying the study's assumed £0.05/kWh gives an illustrative £240/t electricity component. [Tables 6–7 and accompanying assumptions](https://assets.publishing.service.gov.uk/media/695cf1e134c664251c38a0ee/CO2CirculAir-B-V-final-report.pdf#page=35) put the developer's £390/t estimate on a future 10,000 t/y installation. No corresponding pilot spending or 15 MPa delivery is established.

## Numbers that answer different questions

[Climeworks' 2024 overview, p. 6](https://climeworks.com/uploads/documents/2024_climeworks_pioneering_the_race_to_zero.pdf#page=6) calls $1,000/ton a then-current cost. The chart separates capture (roughly $800 by visual reading), project and overhead. It gives no plant reconciliation, explicit dollar base year or outlet specification. Its [April 2025 sales sheet](https://climeworks.com/uploads/documents/overview-factsheet-climeworks-online-services-as-of-april-8th-2025.pdf#page=1) lists a $500/ton technology portfolio and quotes DAC with storage separately on request.

[Keith et al., Table 2, row C and notes a–c](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=10) model $113–124 per atmospheric tonne to 15 MPa at $30–60/MWh, $3.50/GJ gas, 90% utilization and 7.5% capital recovery. [Table 3](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf#page=18) explicitly uses 2016 USD for capital. The model's 1% thresholds are $1.13–1.24/t on its own basis. Do not transfer those thresholds to current dollars without repricing both systems.

## How to decide the one-percent claim when a bid arrives

Select the comparator and service **before** opening bids. Require both bids on the same reference air, annual output, weather or supply year, recovery, capacity factor, electricity and heat delivery terms, site, product specification, currency year, financing and replacement policy. Require an audited annual cost and accepted annual tonnes together. Include commissioning downtime, carbon source attribution, rejected batches, waste, standby and ventilation loads. Remove credit trading, subsidies and co-product revenue from both. Include any displaced use of a shared resource. Reprice both systems on the identical service if configurations or inputs differ.

Let B be the current full reference cost per unit of service, C the candidate's modeled subtotal per gross tonne, X all omitted charges per gross tonne and r the verified units of service delivered per gross tonne. For a plant-gate comparison r must reflect all product losses through the specified outlet. For permanent net removal also include upstream emissions, actual storage losses, monitoring and verified permanence on both sides. Each verified unit needs the same duration and accounting convention. With r positive, the goal is equivalent to

    (C + X) / r ≤ 0.01 B
    X ≤ 0.01 B r − C
    B ≥ 100 (C + X) / r.

These are three ways to ask the same question. Never select a more expensive reference just because it clears the last inequality. If an omitted component would change operation, recalculate both C and r with that component present.

The following table sets X = 0 and r = 1 to expose a necessary reference threshold for each priced configuration at unchanged duty. It uses maxima over [the sixteen scenarios per row](../purchase/envelope.csv), the lower illustrative pump equipment input, and unrounded subtotals. Amounts are **minimum comparable reference prices** in USD/t for a single common budget to cover all scenarios. They are not forecasts or measured costs. If the reference also varies by site, compare the ratio within each matched pair.

| Response 7269 | $4/MWh | $12/MWh | $30/MWh |
|---|---:|---:|---:|
| Foil, 420 ppm fresh | 636.38 | 1,136.25 | 2,274.80 |
| Foil, 400 ppm with 70% sites | 717.67 | 1,266.12 | 2,510.78 |
| Lighter insert, 400 ppm with 70% sites | 650.14 | 1,128.04 | 2,207.39 |

For example, at $12/MWh the fresh foil subtotal alone needs a reference above $1,136/t. If a matched reference were $1,500/t and 0.80 equivalent units per gross tonne were delivered, only 15 × 0.80 − 11.3625 ≈ **$0.64/gross t** could remain for every unpriced charge. The example values are hypothetical. The IEA endpoints cannot substitute for that matched reference.

For interval estimates use simultaneous bounds with positive denominators. A claim is supported by the bounds only if the **upper** candidate cost divided by the **lower** delivered fraction is at most 1% of the **lower** reference price. A lower candidate cost divided by the upper fraction exceeding 1% of the upper reference price excludes the claim for that design. All intermediate cases require more evidence. Correlated price changes should be compared on the same observations before taking extremes. No reference interval with the required coverage was obtained here.
