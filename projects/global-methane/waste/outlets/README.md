# How much additional gas could existing US landfill engines use?

**Start with the power outlet.** At 107 US plant–landfill pairs, 55 have room under the assumed operating conditions once existing flared gas gets first call on spare engines. At an illustrative $75 per net MWh, 39 cover the assumed incremental costs. They could take **25,486 metric tonnes of additional CH₄ per year**, equivalent to 0.157% of the 16.27 million tonne global target **even if every tonne avoided an emission**. No such credit is established. This historical US sample cannot be extrapolated to global 2050 supply.

[Results](results.csv) · [Reproduction code](outlets.py) · [Stricter monthly test and utility contract checks](SHORTLIST.md)

| One change from the first row | Sites with room | Sites with positive margin | Additional intake at positive-margin sites, t CH₄/yr |
|---|---:|---:|---:|
| 10% more collected gas, 93% uptime, $75/MWh, $50,000 annual charge | 55 | 39 | 25,486 |
| Give no priority to old flare gas | 93 | 72 | 63,710 |
| Use higher of 2022 and 2025 net output as committed | 45 | 30 | 18,203 |
| Reduce gas gain to 5% | 55 | 26 | 11,078 |
| Reduce uptime to 80% | 36 | 22 | 14,518 |
| Reduce power value to $50/MWh | 55 | 14 | 13,534 |
| Increase annual fixed charge to $100,000 | 55 | 21 | 18,161 |
| Combine 5% gain, 80% uptime and $50/MWh | 36 | 0 | 0 |

## Initial examples before the [stricter screen](SHORTLIST.md)

- **JED, Florida.** The [operator](https://www.wasteconnections.com/jed-landfill/) describes existing gas recovery. EIA plant 60701 and EPA landfill 11621 are 79 m apart. LMOP reports 3.884 million scf/day collected, 44.9% methane and 0.597 million scf/day flared for 2022. With 37,070 MWh generated in 2025, capacity assumptions leave room for the entire hypothetical 10% increment. This would add 5,325 MWh/year and break even at **$44.39/MWh**, or yield about $163,005/year at $75. Both assume an incremental paid outlet, no larger equipment bill and gas above the existing recovery obligation. The calculation does not establish that a 10% gain exists or that a contract pays that price.
- **Marina, California.** EIA plant 10748 and EPA landfill 217 are 174 m apart. Annual generation fell from 33,695 MWh to 9,535 MWh between the two years. A 2025 snapshot leaves an apparent 3,007 t CH₄/year of room after flares. Reserving the 2022 output eliminates this margin. The [operator](https://regenmonterey.org/landfill-gas-to-energy/) describes existing power use. Check downtime, operating restrictions and gas allocation before interpreting any production drop as accessible headroom.

**Buyer test.** At a $40/MWh net spread and $50,000 incremental annual expense including capital, require **more than 1,250 additional paid MWh/year**, about 287 t CH₄/year at the assumed conversion. Request contemporaneous interval data on current and committed gas routing, generator availability, export cap, avoided imports and payments. Rebuild the alternative using existing controls, cheap repairs and available flare diversion. Count only the increment above the best alternative. Deduct downtime, lost value elsewhere, extra slip, leaks, oxidation and any already required recovery. Measure net site emissions independently. Selling gas previously burned in a flare can pay without adding methane abatement.

## Calculation

1. [EIA-860 2025](https://www.eia.gov/electricity/data/eia860/) identifies 235 US plants with 1,064 operating reciprocating engines whose primary fuel is landfill gas, totaling 1,068.1 MW nameplate. Match the plant code and state to [EIA-923](https://www.eia.gov/electricity/data/eia923/) annual data. Require all operating IC units at the plant to use landfill gas as primary fuel, predate 2025, have no 2025 uprate or derate flagged, and exclude combined heat and power. Keep one IC fuel row with positive 2025 output within the annualized lower capacity rating. This leaves 195 plants and 4.379 TWh net generation. Annual filers dominate, so no monthly coincidence is inferred.
2. Match a single [EPA LMOP](https://www.epa.gov/lmop/landfill-technical-data) landfill in the same state within 2 km, with no other sampled active plant inside 2 km. Require active collection, 2022 collection and flare data, a methane fraction and a 2022 single-fuel non-CHP IC record. Of 127 matches, keep 107 where 2022 engine fuel plus flared methane comes within 20% of methane collected. This is a consistency check on possible links. It may exclude valid sites that sell gas elsewhere. Distances do not prove physical connection. Some reports are estimates.
3. [EPA LFGcost-Web v3.6, printed pp. 22–23 and 33](https://www.epa.gov/system/files/documents/2023-09/lfgcost_web_v3.6_usersmanual_sep2023.pdf#page=38) supplies 0.0423 lb CH₄/scf, 1,012 Btu/scf, 11,250 Btu/gross kWh, 93% electrical delivery after parasitics and separate 93% availability. This gives 4.360 net MWh/t CH₄. Use total EIA fuel MMBtu to estimate 2022 engine intake. Multiply both collected and flared volume by the recorded methane fraction.
4. Limit net MW to the lesser of 93% of nameplate or the sum of each engine's lowest summer, winter and nameplate rating. Multiply by 8,760 hours and assumed uptime. Subtract 2025 net MWh, floor at zero and convert to methane intake. Give all reported 2022 flare gas first claim on that room as a competing use. This stress may over-reserve backup gas during outages. Conversely, annual capacity can overstate coincident demand. The trial increment is the smaller of remaining room and a hypothetical fraction of 2022 collected methane. A 10% gain is relative to collected volume, not a ten-point change in capture efficiency.
5. Apply illustrative $35/net MWh variable expenses and an annual fixed charge that must include all incremental recovery equipment, capital recovery, measurement, permits and service. EPA's older engine model gives $25/gross MWh in 2013 dollars. No price, cost, capture uplift, counterparty or firm sale is observed here. No credits, grants or new subsidies enter the model.

## Reproduce

Run from this directory with Python 3.10+ and its standard library. Input digests and dimensional checks are embedded. Repeated extraction reproduced the aggregate CSV. The JED test also computes added power directly from reported volume. The Marina check verifies that changing the year can reverse the result.

```sh
work=$(mktemp -d)
curl -fsSL https://www.eia.gov/electricity/data/eia860/xls/eia8602025.zip -o "$work/eia8602025.zip"
curl -fsSL https://www.eia.gov/electricity/data/eia923/xls/f923_2025.zip -o "$work/f923_2025.zip"
curl -fsSL https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2022.zip -o "$work/f923_2022.zip"
curl -fsSL https://www.epa.gov/system/files/documents/2024-09/landfilllmopdata.xlsx -o "$work/landfilllmopdata.xlsx"
python3 outlets.py "$work" "$work/check.csv"
cmp results.csv "$work/check.csv"
```
