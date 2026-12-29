# Pay for the volume that actually enters the vacuum train

**Take 98 °C and 24 → 6 kPa absolute into the coupon experiment.** A short test at 112 °C and 60 → 18 kPa is worth adding if concentrated wet CO₂, thermal stability and condensate are monitored. The hotter program reduces pumping, but its advantage is sensitive to lifetime. The two higher pressures are the collection stages. They do not replace the cold air removal step.

[Design](PLAN.md) · [Block trial](challenge.csv) · [Selected controls](picks.csv) · [Annual checks](annual.csv) · [Thermal exposure](exposure.csv) · [Equipment and carbon accounts](pump.csv) · [Summary](summary.csv)

## How the decision changed

The [early plant account](../plant/METHOD.md) treats all gas as dry at the higher collection pressure when computing one vacuum capacity constraint. This is generous. A hot, wet stream at the second pressure can occupy much more volume. Even after cooling, some water remains vapor. Pressure is a design lever because a hotter amine with falling affinity can release appreciable carbon at higher pressure.

The [trial](blocks.csv) repeated the same 18-day challenge per policy. It used six successive 72 h blocks at (°C, % RH, kPa) of (25, 80, 100), (25, 20, 100), (15, 80, 100), (21, 55, 76), (40, 15, 100) and (32, 80, 100). The old arm adapts hot temperature to intake temperature and collects at 6 and 1.5 kPa. Compare with four fixed temperatures × eight pressure pairs in each of two 218 configurations. One uses compact packing. The other uses 200 µm walls at 220 kg/m³ with 250 µm slits and 0.35 kPa cold residual air. Keep hot release at 0.003/s. The 218 material itself remains unproven.

For selection extrapolate rates from the block trial to 8,760 hours. Reconcile carbon and energy in actual simulated time. Reject the entire trial if a physical or numerical guard fails, dry purity drops below 99.5% on any release, or aggregate accepted recovery falls below 74.5%. Compare each passing configuration to its own old policy. Minimize the larger of the two cost ratios for U.S. gas and electric heat pump, with [engineering equipment](../plant/README.md). Repeat with temperature caps of 98 and 112 °C. This selects 98 °C, 24 → 6 kPa for both. With the higher cap, use 112 °C, 60 → 18 kPa for compact packing and 112 °C, 48 → 12 kPa for the wall.

## What survived 2025 weather

Ten contrasting [histories](long.csv) span all six inhabited continents. Every compact run passed the simulated release and recovery tests. The wall failed in Cairo and Phoenix with all three policies. For example, the 98 °C wall in Phoenix rejected 206 releases and reached 99.299% dry at worst. Its annual recovery of 74.76% cannot excuse failing the individual test. Revisit [density and transport](../compact/README.md). This is an exploratory follow-up in previously examined climates. No new year was reserved for confirming a hardware specification.

The following comparisons are median USD per gross tonne delivered at 15 MPa across the ten compact histories. They use [regional power and heat pump](../globe/README.md), 100,000 t/y, engineering assumptions and unchanged life. The DV and DA equipment cases are **conditional prices** before qualifying seals, stackable capacity, wet service, treatment and cooling. See the [curve sources](../suction/SOURCES.md).

| Cost method | Adaptive baseline | 98 °C | 112 °C | Interpretation |
|---|---:|---:|---:|---|
| NETL transfer including suction volume | 1,912 | 1,201 | 1,052 | Steep linear cost for large flows |
| DV800 dry screws | 1,211 | 1,030 | 1,007 | Requires a solution for purge contamination |
| DA3 liquid ring | — | 1,034 | 1,005 | Low cut on original schedule outside sampled curve |

Computing changes within each site first gives median reductions of 37.8% and 45.1% under the equipment transfer, 14.3% and 16.5% with the screw package. The old transfer energy bill is $110/t at the median, rising to $120 and $131. The screw bank trades capital against higher electricity. Hence the smaller saving. Compare within a pricing method.

In the most favorable DA3 cost-down case for 112 °C, Cairo reaches **$332/t** with $40.76/t of utilities. This gives an optimistic equipment comparison. The liquid-ring curve uses seal water at 15.6 °C. The hot climate makes the additional refrigeration, recirculation and treatment load especially consequential. No cheap source of cold water is established. The corresponding engineering gate estimate is $849/t. Among the ten sites, the lowest engineering DA3 storage cost per modeled net tonne occurs in Marseille at $1,180, using [the common U.S. route scenario](../costbase/README.md). In Cairo the cost-down case leaves 0.166 modeled net tonnes per gross tonne, **$2,740 per net tonne** with the storage allowance. The engineering case has a **negative balance of −0.054 t/t**. Both exclude added refrigeration for 138–146 m³/h seal circulation. Use the [separate refrigeration calculation](../service/README.md) before quoting costs. The study establishes no nearby storage site.
The specified 98 and 112 °C are upper set points. At entry to the hold, the median fraction of cycles still at least one degree below target is 97.2% and 99.2% respectively across the ten compact cases. Each row normalizes the rate to 0.003/s at its own set point. The [fixed kinetic law comparison](../service/README.md) challenges this convention.

## Volume, energy and contamination

The [annual overlay](challenge.py) records suction after the modeled condenser at max(25 °C, intake + 5 K). The high line is open during warm-up in mode 13, with the lower pressure during the hold. A release may be flow-limited. At pressure P the residual water partial pressure is the lesser of the incoming water partial pressure and saturation. Divide dry molar flow × RT by P less the residual water pressure. Cold purge uses its own simulated volume and work. Divide each year's amounts by calendar seconds and multiply by active kg. This corresponds to sizing for production during availability, with maintenance outside that interval.

For the volume transfer take the larger of the headroom-adjusted mean and the largest UTC day-average volume. Assign the full event to the day it enters regeneration. Compare with the original vacuum sizing, retaining the more costly. The wet-volume comparator uses the [NETL 5.919 m³/s interpretation](../costbase/checks.md). For catalogue banks repeat the day and mean calculation on each pressure header separately. Interpolate [rated curves](../suction/pumps.py), apply the indicated capacity factors and installation multiplier and round duty and spare counts separately. Add a cold purge train on the NETL cost correlation using its own power and volume. Rebuild electrical, cooling, capital and operating accounts with the revised pump load. Purchased electricity is based on continuously variable equivalent units. Keep seal and coolant flows separate. The costing allows for plant-level heat rejection. Product loss into the seal fluid, further degassing, refrigeration and new purge routing are unpriced risks.

Days cannot resolve a simultaneous instantaneous peak. Sub-hour buffer, compressor transients, train staggering and electrical demand intervals need hardware scheduling. The [pump comparison](pump.csv) shows that actual seal flow can decide feasibility first. If 22 normal L/min per operating screw entered the product as inert, even an initially pure gas would reach **at most 98.99%** in the 112 °C compact engineering panel. An isolated seal return needs verification. At 98 °C the most sensitive compact case allows just **0.054 normal mL per 10 g per worst cycle** in addition to simulated inert before reaching the dry limit. Volumes here use 273.15 K and 101.325 kPa. The [operating limits](../suction/SOURCES.md) apply separately. The MM1142 inlet can exceed 40 °C in hot weather. DV800 also requires checks on vapor pressure and water per operating unit. Mean flows cannot certify continuous service, so costs for these alternatives remain diagnostic. The purity tests in annual.csv refer to the simulated contactor outlet before these possible additions.

## How fast may the resin age?

No 16,000-cycle life has been demonstrated. In [Yu et al., Table 3](https://ris.utwente.nl/ws/files/29101787/stability.pdf#page=7), a different primary amine resin held in 80% CO₂ for 72 h at 120 °C retained 1.97 mol/kg dry or 2.10 with 2 vol% water versus 2.15 fresh, tested at 40 °C in 15% CO₂. This is a severe exposure reference. It does not measure the 218 response. Treat it as a stress hypothesis for a first-order loss proxy. During each 3 s thermal step compute the equivalent seconds at that reference,

    dt × (pCO₂ / 81.06 kPa) × exp[(Eₐ/R)(1/393.15 − 1/T)].

Sum through heating, hold and cooling. Vary assumed activation energy over 40, 80 and 120 kJ/mol. Divide by the number of completed cycles. Under the hypothetical decay rate −ln(retained/fresh)/(72 × 3600), retire at 90% and cap service by the earlier calendar limit and original cycles. This ignores degradation during exposure, irreversible oxidation, changing access and gradual loss until replacement. The median predicted dose at 80 kJ/mol for compact packing is 1.75, 14.85 and 92.09 equivalent seconds per cycle for the three programs. At the middle activation energy the dry stress proxy raises the 112 °C DA3 median from $1,005/t to **$1,193/t**, against $1,034/t at 98 °C. The humid proxy gives about $1,028/t at 112 °C.

Independently find the minimum life at which each heated program still beats the old one with 16,000 cycles. At 98 °C under the screw-pump cost sensitivity, this ranges from **1,058 to 3,996 cycles** depending on site, conditional on successful seal design. A shorter test should measure decay with uncertainty before a long run. For 112 °C, the median tolerable loss in the hypothetical 72-hour reference test to keep 90% through 16,000 cycles is only about 1.84%. The proxy cannot substitute for cycling the same material in humid oxygenated air.

## Reproduce

Run `python3 assess.py blocks.csv` and `python3 rank.py long.csv` to reproduce downstream tables. To regenerate expensive trajectories, start with empty output paths outside the source tree. Use `python3 challenge.py /tmp/air-blocks.csv` and then run

```
python3 assess.py /tmp/air-blocks.csv /tmp/air-long.csv cairo_2025 mexico_2025 saopaulo_2025 jakarta_2025 oslo_2025 marseille_2025 perth_2025 phoenix_2025 nairobi_2025 daejeon_2025
```

The two commands resume from their output paths. Use fresh paths after any change to controls, solver or inputs.
