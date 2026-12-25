# Do the industrial-heat "laws" hold?

Checked 25 December 2026 by an AI reviewer. No human expert has reviewed it. All results are modeled, use no metered site data and show no realized emissions reductions.

**Short answer.** The arithmetic is mostly right, but the headlines claim more than it supports.

- A heat pump using 40 °C waste heat (COP 3.5) cuts CO₂ on coal-heavy grids only if the extra electricity comes from an average coal-and-gas mix or from surplus wind and solar. When a coal plant supplies it, emissions rise 13–44%.
- The 6.62 Mt/yr "trap" for six euro-area countries is only the part that gets worse. The same portfolio cuts 5.54 Mt/yr overall in the same model.
- "Load shifting beats heat storage beats batteries" follows from the model's assumptions.
- The carbon-price backfire appears only together with the project's own proposed grid tariff. Under existing tariffs the same carbon price increases the cut.

## Verdicts

| Claim in plain words | Verdict | Why |
|---|---|---|
| A COP 3.5 waste-heat pump cuts CO₂ today on all five coal-heavy grids | **Holds only under stated assumption.** MISO is the firmest and Poland is a tie | The pump breaks even when its electricity emits 765–802 kg CO₂/MWh. The study uses each hour's average fossil mix, not a coal plant (864–1,150), and counts zero-price hours as emission-free. Poland's cut is 2.4%. Another report here finds +2.9% to +11.0% for the same pump in Poland ([PL_DK](PL_DK.md)) |
| 40 °C waste heat removes *every* trap below 100 °C | **Wrong** | The same pump raises emissions 17.1% in Czechia ([MED_CEE](MED_CEE.md)) |
| It clears 12 of 12 traps in North America, Australia and Japan | **Wrong as worded** | All 12 grids show a cut, but only 5 had a trap to clear: MISO, Victoria, New South Wales, Queensland and Shikoku. Only food and paper were run. Victoria's cut is 4.0% here and 18.2% in the coal report, partly because the coal report treats every zero-price hour as fully surplus |
| So deploy it now on all five grids | **Not supported on cost** | The project's own table has it costing more than gas in MISO (USD 331–347 per tonne avoided) and Victoria (AUD 905–1,111). Pipework to the waste heat is excluded |
| Electrification adds 6.62 Mt/yr in six euro-area countries | **Holds only under stated assumption**, and is misleading alone | It sums only the segments that rise. Others fall about 12.2 Mt, a net cut of 5.54 Mt. Under existing tariffs the rise is 1.36 Mt, so the proposed tariff creates most of it |
| Electric steam boilers raise emissions in MISO, eastern Australia and Germany | **Holds in direction** for the 2025 power mix | They also rise with average-grid factors. The size (16.58 Mt for four US grids and 4.58 Mt for Australia, all technologies) depends on the factor and on fixed 2025 prices |
| Free ±4 h shifting beats a heat tank in 64 of 64 runs | **True by construction** | For a constant load, ±4 h shifting is mathematically an 8 MWh tank with no losses and no cost. It was compared with an 8 MWh tank that has both |
| A heat tank beats a battery everywhere | **Largely by construction** | The two store the same heat, with 95% and 88% efficiency. The count is 24 of 24, not 64 of 64. In each grid's worst supply week the tank lost in 12 of 16 cases, mostly because the plant ran on gas and the tank only lost heat ([DUNKELFLAUTE](DUNKELFLAUTE_TURNDOWN.md)). Other battery revenue is not modeled |
| The proposed tariff has a 14–29 times smaller one-hour spike than monthly peak charges | **True by construction** | The ratio only compares how many hours the same charge is spread over |
| The proposed tariff beats coincident-peak charges (4CP, 5CP and similar) | **Wrong on bill savings, right on risk** | Coincident-peak charges saved customers more in all four tests (for example 151% against 123.5% in Ontario), if peaks are predicted perfectly. The proposed tariff's gain is a smaller penalty for a missed peak |
| It beats monthly peak charges | **Holds for customer savings, mixed for CO₂** | CO₂ was better on 4 of 7 grids and slightly worse on Kyushu, Ontario and New York. A flexible all-electric customer pays 50–65% of the grid-fee target, against 102–148% under monthly peaks. Others must cover the gap unless grid costs also fall |
| It stops hybrid gas-and-electric sites from paying nothing toward the grid | **True by construction** | Half the fee is fixed, so they pay at least half |
| A €120/t gas carbon price shrinks the net cut from 5.19 to 1.13 Mt/yr | **Holds only under stated assumptions** | It needs the proposed tariff. Under existing tariffs the cut *grows* from 6.88 to 8.90 Mt. At €65/t it falls to 4.39 Mt |

## What decides the sign of the heat-pump result

A 90%-efficient gas boiler emits 219–229 kg CO₂ per MWh of heat. A COP 3.5 pump beats it only if its electricity stays below about 3.5 times that.

| Grid | Published | Pump runs constantly | Hours with price above zero | Coal plant supplies it | COP needed against coal |
|---|---:|---:|---:|---:|---:|
| Germany | −15.0% | −9.0% | −1.4% | +31.6% | 4.6 |
| Poland | −2.4% | +1.1% | +5.4% | +23.9% | 4.3 |
| Victoria | −18.2% | +7.4% | +40.7% | +43.5% | 5.0 |
| MISO | −26.1% | −22.6% | −16.9% | +21.4% | 4.3 |
| Shikoku | −10.7% | −4.5% | +4.4% | +12.9% | 4.0 |

- **Storage and timing:** without them, Poland and Victoria rise. The published cuts need the pump and its tank to find the surplus hours, with prices known in advance.
- **Boiler and grid losses:** a 95%-efficient boiler, or 5% grid losses (none are counted), turns Poland positive. The other four remain cuts.
- **Heat-pump efficiency:** COP 3.5 is 57% of the ideal limit. The study uses 42–50% for its other pumps. At 50% (COP 3.07), Poland and Shikoku rise.
- **Upstream methane:** the study counts stack CO₂ only. A 1.5% gas leak adds about 36 kg CO₂e per MWh of heat to the boiler. Against a coal plant the pump still loses on four grids, before counting coal-mine methane.

## Why the 6.62 Mt figure should not guide policy

- **Wrong kind of factor.** The study applies 2025 hour-to-hour emission factors to 272 TWh/yr of heat, as if this permanent load would never change which plants are built or closed. A decision needs a long-run factor, which the study does not compute.
- **Germany is 94% of it, and the result depends on the factor.** For steam boilers the size changes: the three largest German segments rise 4.46 Mt as published, but 1.39 Mt with the grid average. For heat pumps the sign changes. For a 90 °C air-source pump, the [Germany report](DE_STROMNEV.md) gives +42.1% on the domestic fossil mix, −50.7% on the response to net load, −38.8% on the grid average and −26.2% on gas plants. The total scores Germany with the first, but France, the Netherlands and Italy with the second.
- **Prices would not stay fixed.** Germany's full heat load would draw on average 5.6% of its peak demand. The [fleet report](FLEET_MERIT_ORDER_FEEDBACK.md) lets prices respond and uses the net-load factor. At 5%, the German electric boiler's increase falls from 33.1% to 3.4%, and it no longer beats gas on running cost.

## Limits on the carbon-price result

It assumes fixed power prices and plant mix, and applies the new carbon price to all 272 TWh. The report itself says large chemical and paper sites fall under the existing EU carbon market. Those two sectors are at least 63% of the 6.62 Mt. Power plants are also under that market's cap, so extra power emissions may be offset elsewhere. The mechanism is sound: the extra boiler hours in Germany carry about 796 kg CO₂/MWh.

## How this was checked

[claims_check.py](claims_check.py) recomputes the break-even table, the variants, the shifting-equals-tank result (five made-up price series, matching to 0.00001) and the spike ratios. For MISO it rebuilds the 2025 fossil mix from public EIA-930 data: 648 kg/MWh on average and 601 for hour-to-hour changes. That supports the MISO cut (−17% to −23% with constant running). Plant-level data quoted in the [MISO report](US_SPP_NYISO.md) gives a thinner −2% to −15%.

The full simulations were **not rerun**. Their price and generation files are not in the repository and the source sites were blocked. Portfolio totals are therefore checked for consistency with the code and tables, not reproduced. The existing `synthesis_check.py` mainly tests that numbers appear in the reports, not that the conclusions follow.

## What would change these verdicts

- Long-run emission factors for Germany, Poland and MISO that include new plants and closures.
- Measured COP at a real 40 °C to 90 °C site, with the cost of reaching the waste heat.
- The six-country total rerun with one factor method for all countries, under existing and proposed tariffs.
- Real scheduling limits and costs for shifting production.

[Synthesis](SYNTHESIS.md) · [Industrial heat](../README.md)
