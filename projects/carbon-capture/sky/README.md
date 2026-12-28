# Capturing CO₂ from ordinary outdoor air

**Research decision · 28 December 2026**

[12-page decision brief](output/pdf/Air-capture.pdf) · [Offline cost calculator](output/air-cost.html) · [Laboratory request](proposal/REQUEST.md) · [Measured heat screen](pinch/MATCH.md) · [Reproduction guide](office/README.md)

**Fund a measurement first. A 99% reduction in comparable cost has not been demonstrated.** The most useful next result would be a simultaneous measurement of carbon, water and uptake rate on a shaped sorbent. The proposed pressure experiment on a commercial resin can test a separate source of savings with existing equipment. Neither experiment has been performed here.

This study takes CO₂ from ordinary air, typically 400–420 ppm dry. It uses no enriched feed, industrial exhaust or donated site heat. The account ends with an allowance for compression to 15 MPa. Final drying, full equipment and operating costs, atmospheric origin, life-cycle emissions and permanent storage need their own evidence. Figures below are USD per gross atmospheric tonne unless otherwise stated.

## What one percent would mean

The [IEA removal estimate](https://www.iea.org/commentaries/driving-down-the-cost-of-carbon-removal-why-innovation-matters) spans $500–1,900/t, giving screening budgets of $5–19/t. Use $5 as the harder of those two sensitivities. A different [reference plant model](physics/README.md) at 400 ppm and $30/MWh costs $113/t at 15 MPa in its own price basis, so its 1% target is $1.13/t. The [public cost review](benchmark/COST.md) found no current audited unit cost matching the specified gas service. A subtotal below a removal price cannot establish a saving against a matched plant.

At 420 ppm, 25 °C, 1 atm and 74.5% recovery, ideal dry separation to pure gas requires 129.98 kWh/t. Reversible real-fluid compression to 15 MPa requires 61.99 more. The combined electric reference costs $5.76/t at $30/MWh before any capital. Other energy sources need their own supply and cost balances.

## What the annual models show

The proposed contactor draws air through a thin bed, clears residual inert gas, then collects the moist product under vacuum while heating. It can collect early gas at higher pressure to reduce wet pumping. Condensation, gas loss, product compression, and the heat to release water matter alongside carbon uptake. The model debits consumed starting inventory. Favorable ownership assumes a complete medium at $0.30/kg lasting five years, a $5/m² external face and cheap aluminum. These terms have no supporting vendor offer.

| Hypothetical response 7269 | $4/MWh before heat pump purchase | $4/MWh including pump | $12/MWh including pump | $30/MWh including pump |
|---|---:|---:|---:|---:|
| Thin foil, 420 ppm, fresh | $3.82 | $6.36 | $11.36 | $22.75 |
| Thin foil, 400 ppm, 70% carbon sites | $4.22 | $7.18 | $12.66 | $25.11 |
| Lighter insert, 400 ppm, 70% carbon sites | $3.86 | $6.50 | $11.28 | $22.07 |

Each cell is the **highest** annual subtotal among 16 scenarios, eight [hourly weather records](relay/sources.csv) at two hot release rates. These model sensitivities are neither an independent sample nor a forecast. The last row also changes heat-pump efficiency and compressor accounting. [Heat supply](purchase/README.md) charges $210.68 per thermal kW at 7.5% per year and grants 7,884 full-load hours. This is an illustrative supplier comparison for another duty. The contactor, fabricated rails, vacuum plant, certified conditioning, controls, labor, leakage and other costs remain incomplete. The [offline calculator](output/air-cost.html) can replace the favorable assumptions with a bid.

Three constraints guide a redesign.

1. **Buy less heat.** At $4/MWh the fresh foil allows at most $97.89/kW for a heat pump under a $5/t ceiling before other missing items. The stressed foil allows $55.54. Cheap intermittent hours do not buy continuous output. See [equipment prices](purchase/README.md) and the separate [market example](market/README.md).
2. **Measure temperature as well as quantity.** Even free access to all controlled bed cooling and compressor heat leaves all 32 lighter-insert cases above $5 at $12/MWh under [stated power and efficiency limits](purchase/REUSE.md). At $4/MWh the [temperature test](pinch/README.md) on Daejeon 2025, slower release, gives a bound of $5.0394/t with a 6 K minimum passive approach over the compressor grid. At 3 K with outlets up to 150 °C the lower bound is $4.9927/t. A lower bound under budget leaves success undecided. Different heat sources or changing the material may escape these conditions.
3. **Obtain a joint material response.** At 25 °C, 100 kPa, 420 ppm dry and 80% RH, response 7269 needs 2.511 mol CO₂/kg, at most 0.480 mol water/kg and an intrinsic half-time of 5.29 min. The more productive 218 asks for 2.361, 1.617 and 9.45 min. It becomes cheaper with higher ownership charges. These identifiers denote virtual responses. [COF-999](assay/COF.md) merits a measurement if available. Reported results at other conditions do not meet this evidence requirement.

## First two experimental decisions

- [Material and instrument check](assay/README.md). A 10 g bed at the reference flow cannot receive enough carbon to resolve the target half-times. Request separately prepared 50 mg specimens, a true blank, simultaneous species balances and measured transport response. At 50% RH the [two-time kinetic bound](assay/BOUNDS.md) motivates additional readings at 35.16 and 120 minutes under matched conditions. Use [the blank sample file](assay/samples.csv). Stop if measurement uncertainty can explain the apparent performance.
- [Paired 10 g trial](proposal/README.md) on Lewatit VP OC 1065. Against a retuned 4.5 kPa single header, 12 then 2 kPa saves $1.80–4.26/t in [one reference model](choice/README.md). The minimum falls to $0.44/t against a fourfold larger flow allowance. Require full metering, independent review, all 72 scored discharges passing quality and at least 10 of 12 matched blocks clearing $1/t conservatively. A pass would support replication. It would not establish the hypothetical material or a $5 plant.

## How the studies fit together

Earlier calculations retain their original duties and cost boundaries so that decisions are reproducible. The latest plate, foil, lighter insert and heating-purchase ledgers supersede early energy-only screens for procurement. Do not add savings from separate studies or treat $4/MWh as an offered tariff.

| Question | Evidence and methods |
|---|---|
| Are other collection or regeneration paths sufficient? | [Electrochemistry](electric/README.md), [moisture swing](moisture/README.md), [sprayed bed](field/README.md), [rotary steam](fast/README.md), [solid contact](solid/README.md), [outdoor mineral uptake](mineral/README.md), [wind](wind/README.md), [solar](solar/README.md), [weather](climate/README.md) |
| What is known about real media? | [Resin model and rights](amine/MODEL.md), [fit and cost](amine/README.md), [aging](wear/README.md), [wet experimental benchmarks](benchmark/README.md), [kinetics](kinetics/README.md) |
| How were the material targets chosen? | [Initial search](target/README.md), [limits](limits/README.md), [electric search](heatpump/README.md), [material shortlist](materials/README.md), [mechanical and heating loads](materials/WORK.md), [inlet and damage](robust/README.md) |
| How are contact and pressure modeled? | [Hourly control](dispatch/README.md), [release timing](relay/README.md), [thermal equations](thermal/README.md), [annual thermal transfer](thermal/RESULTS.md), [early extraction](early/README.md), [vacuum](compression/README.md), [shared pump](manifold/README.md), [final controls](choice/README.md) |
| What would the hardware have to do? | [Through-bed transfer](conduction/README.md), [plates](assembled/README.md), [foil](foil/README.md), [light insert](skin/README.md), [heat recovery](cascade/README.md), [thermal storage](bank/README.md), [compression](recovery/README.md), [heat purchase](purchase/README.md), [temperature matching](pinch/README.md) |

The project contains literature reconstructions, model outputs, proposed decisions and internal checks. It contains no new physical measurements, external registration, purchase commitment, approval to operate equipment or verified climate impact.
