# Crushed rock on cropland: blind rebuild, then checked

> **Later findings (1 January 2027):** a coarse expected cost now exists for basalt on the Illinois fields, $685 a net tonne, possibly several times too low ([pruned_e20](../../pruned_e20/README.md)).

**Desk work by two AI sessions. Nothing here is a measurement or an expert review.** The rebuild was frozen ([frozen.csv](frozen.csv)) before the study's notes on this route were opened. A second session corrected it; the lead figures are the corrected ones. Run `python3 -B replication.py` to rebuild all tables. How sources were opened: [sources.csv](sources.csv). Tags: [S] read in a source, [D] derived, [A] assumed, [U] unverified.

## Answer

2025 US dollars per net tonne, 1 Mt/y, before co-benefits. "Undiscounted" counts 30 years of removal equally and is the figure to compare with the study's other slow routes. "Time-charged" discounts each later tonne at 7.5 %.

| Case [D on A] | Undiscounted | Time-charged | First rebuild (undiscounted / charged) | Study |
|---|---:|---:|---:|---:|
| Documented | no net removal shown | same | same | 455 |
| Central | **about 420** | 840 | 598 / 1,206 | 187 |
| Best | **about 127** | 180 | 138 / 196 | 130 |

- **$5 and $50 are not reached in any case.** Spreading alone costs $6-16 per tonne of rock, and a tonne of rock removes a net 0.12 (central) to 0.22 t (best).
- **The central figure is a planning value, not an estimate with evidence behind it.** One change at a time moves it from $240 (free fines, no grinding) to $830 (half the weathering done by other acids), and to $3,200 with the published 100 µm basalt rate in the [minerals note](../../minerals/README.md) (6 % in 10 years; 17 % at 30 interpolated).
- **Storage: class A only if the bicarbonate reaches the sea.** No trial has followed it there.
- **The deciding input** is the share of rock that weathers and can be proven.

## Share that weathers

The case shares after 1, 10 and 30 years are 10, 45 and 70 % (central) and 35, 70 and 85 % (best) [A]. No trial runs 10 years.

- **Best-documented positive trial, Illinois.** 16 ± 6 % of the calcium and magnesium was lost over four yearly doses, 80 % of grains under 267 µm [S, [Beerling 2024](https://doi.org/10.1073/pnas.2319436121)]. The mean age was about 2.25 years. Extended, that gives 34-54 % at 10 years and 58-90 % at 30 [D; slowing or constant rate]. The central shares sit inside this, so they already assume the good trial is typical.
- **Scotland:** 1.1-1.7 % after about 1.5 years, grains about 1 mm, one plot per treatment [S, [McBride 2025](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1606574/full)].
- **Tropical Australia:** 0.026 t CO2/ha/y from 50 t/ha/y, not significant; other acids did most of the weathering [S, [Holden 2024](https://researchonline.jcu.edu.au/84066/1/84066.pdf)].
- **Minnesota:** no basalt signal in three years, coarse rock [S, [Maxbauer 2026](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2025.1657058/full)]. **Belfast, urban grass:** none in 550 days [S, [Vienne 2026](https://bg.copernicus.org/articles/23/1681/2026/)].
- **Developer claim:** Lithos was credited 0.15 net t per tonne of rock in one year. CarbonPlan calculates that this needs about 64 % to weather, and says the rate exceeds about 90 % of published ones [S, [CarbonPlan](https://carbonplan.org/blog/lithos-first-issuance)].

## Losses after weathering

| Loss | Central / best factor | Basis |
|---|---|---|
| Acids other than carbonic | 0.90 / 0.95 | [A]; 5.2 % lost in Illinois [S]; most of it in Australia |
| Kept in new soil minerals | 0.85 / 0.95 | [A]; a preliminary river study finds 60-90 % finally leaves the soil [S, [abstract](https://goldschmidtabstracts.info/2024/23948.pdf)] |
| Rivers and ocean together | 0.90 / 0.95 | [A]; 5 % ocean backflow [S, model, [Beerling 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11821523/)] |

None is measured from field to sea. **Soil delay is extra.** Released calcium first sits on soil particles. A model of US cropland puts 25, 50 and 75 % of the removal 5, 8 and 22 years after release [S, [Kanzaki 2025](https://reinhard.gatech.edu/uploads/5/4/1/0/54106417/kanzaki_2025_environ._res._lett._20_074055.pdf)]. Charging that wait as well gives about $255 at best and about $3,000 centrally [D; tail assumed].

## Costs

| USD per t of rock | Central | Best | Basis |
|---|---:|---:|---|
| Rock at gate | 14 | 6 | [U]/[A]; federal screening study uses 25, US mining cost 6.99 [S] |
| Grinding | 5 | 3 | [A]; power alone 1-6 [S, [Li 2024](https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1380651/full)] |
| Transport | 10 (100 km) | 4 (50 km) | [D]; $35 for 250 miles is 0.087 per t-km [S, [NETL](https://netl.doe.gov/projects/files/Screeninganalysisenhancedweatheringofigneousrocksandindustrialwastematerials_010625.pdf)] |
| Spreading | 12 | 9 | [A]; 6 (NETL) and 15.18 ([Beerling 2020](https://eprints.whiterose.ac.uk/163140/44/Supplementary%20Information%2018%20June%202020_final.pdf)) [S] |
| Farmer payment, overhead | 7 | 2 | [A] |
| **Total** | **48** | **24** | [D] |
| Monitoring and registry, per net t | 30 | 17 | [A]; survey mean about 55, lowest answer 5.3 ([ancillary note](../../ancillary/README.md)) |

**Published models** give $45-472 per net tonne for the Midwest ([Zhang 2023](https://doi.org/10.1021/acs.est.3c01658), abstract) and $100-150 by 2050 (Beerling 2025). NETL's figures run from under $100 to thousands, depending almost only on weathering rate and rock type, before process emissions.

**Price against cost.** Suppliers sell at $362 on average, range $270-500 [S, [Frontier](https://frontierclimate.com/pathway/enhanced-weathering)]. That does not cap the cost of a proven tonne. At the 0.15 t credited to Lithos, the central rock cost gives $351, about the market price [D]. The price therefore fits the claimed yield; if less weathers, each real tonne costs more. No supplier's cost breakdown was found.

**Scale.** 1 Mt/y needs 5-8 Mt of rock a year on 0.11-0.20 million ha at 40 t/ha [D].

## The best case

About $127 needs all of these: rock at $6, a 50 km haul, 85 % weathered in 30 years, about 14 % total losses and $17 monitoring. The study's $130 agrees, though from a midpoint of national models. Free fines with no grinding and $6 spreading give $67 [D]. I found no survey showing 5 Mt/y of such fines in one haul area, so I would not defend that at 1 Mt/y.

## Ruling on the plain reading

**Keep "about $250, range $165-390", labelled as machines only.** Cropland rock should not enter, because the best basalt field trial found here shows 16 % of the rock's calcium and magnesium released, while its $127 needs 85 % and delivery to the sea.

If it were admitted, the calcium loop would still set the middle ($250) and the top ($390); cropland rock would only lower the bottom from $165 (solid amine) to about $127. Time-charged, its $180 changes nothing. So the study's line that cropland rock "would now undercut the machines" is wrong centrally ($420 against $250) and true only at best.

> "Crushed rock on cropland costs about $420 per net tonne on central assumptions and about $127 if everything goes well ($840 and $180 with the wait charged). It is left out of the $250 reading because no field trial we found shows the weathering this needs, or follows the carbon to the sea."

## Independent check (31 Dec 2026, second AI session)

**Held.** All CSVs reproduced byte for byte and the ledger header matches. The field results, the $5 and $50 verdicts, the conditional class A and the criticism of $187 as a loss-free midpoint stand.

**Corrected** (central undiscounted 598 -> 417; best 138 -> 127):

- *Ocean loss overcharged.* The rebuild's 15 % came from a 10-25 % ocean rebound that its source says applies to all removal methods. The study charges no other route for it.
- *River and ocean losses multiplied.* The source says they are not necessarily additive. Merged: 0.78 -> 0.90 central, 0.87 -> 0.95 best.
- *Transport* $13 -> 10, *spreading* $16 -> 12, *monitoring* $65 -> 30 per net tonne.
- *Lead figure* time-charged -> undiscounted, as in the [slag reconciliation](../reconcile_slag/README.md) and [challenge note](../../challenge/README.md).
- *Soil delay* was missing; now shown separately.
- The "Belgian" urban trial was in Belfast.

**Not settled.** Rock price, mill cost, metal limits, fines supply and monitoring cost at scale. Several trials were read only as page summaries.
