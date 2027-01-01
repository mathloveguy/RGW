# Do the 3 % campaign's cited figures match their sources? (batches A and B)

2 January 2027. AI audit, one session per batch. Desk work: nothing measured, nobody contacted, no expert review. It asks whether a cited figure is on the cited page with the same meaning, not whether the source, model or assumption is right.

**Result.** Of 85 figures, 67 match. Ten differ, carry another meaning or are not on the cited page; eight would not open. One difference could move a carried ratio by more than a tenth: how much of Mount Keith's brucite already reacts. Two inputs that the source check leaves open could do so too: that mine's brucite grade and Kenya's power price.

## What was audited

- **Batch A, forty figures:** [baseline](../../baseline_t3/README.md), [limits](../../limits_t3/README.md), [spec](../../spec_t3/README.md), [rock_sea](../../rock_sea_t3/README.md), [roadmap](../../roadmap_t3/README.md), [combo](../../combo_t3/README.md), [invent](../../invent_t3/README.md), [redteam](../../redteam_t3/README.md). Record: [audit_a.csv](audit_a.csv).
- **Batch B, forty-five figures:** [geo_basalt](../../geo_basalt_t3/README.md), [gulf](../../gulf_t3/README.md), [korea](../../korea_t3/README.md), [cold_wind](../../cold_wind_t3/README.md), [desert](../../desert_t3/README.md), [humid_tropics](../../humid_tropics_t3/README.md), [ocean](../../ocean_t3/README.md), [mineral](../../mineral_t3/README.md), [airstream](../../airstream_t3/README.md), [china](../../china_t3/README.md), [niche](../../niche_t3/README.md), [tailings_world](../../tailings_world_t3/README.md). Record: [audit_b.csv](audit_b.csv).

Figures were chosen for weight and weak tags, so this is not a random sample. [wider_t3](../../wider_t3/README.md) was not audited.

| Verdict | A | B | Both |
|---|---:|---:|---:|
| Matches | 32 | 35 | 67 |
| Differs | 2 | 2 | 4 |
| Used with another meaning | 0 | 3 | 3 |
| Not found in the cited source | 2 | 1 | 3 |
| Would not open, not verified | 4 | 4 | 8 |
| **Total** | **40** | **45** | **85** |

Seven of batch B's matches rest on another public page because the cited one refused, was gone or lacked the unit. A search summary repeating a figure is not counted as a check.

## Batch B: differences

Effects come from rerunning the note's script in a scratch copy with one input changed. Ratios are to current cost: if it works / expected.

| Figure | Note uses | Source says | Effect |
|---|---|---|---|
| Brucite reacting untouched at Mount Keith (tailings_world) | 24 %, derived | [about half](https://static1.squarespace.com/static/5806b872ff7c50adea9acb25/t/65e4e0cb4687304c21f951ff/1709498583960/Zeyen+et+al,+2022+-+Frontiers+in+Climate.pdf) | With the measured uptake, half implies about 1.2 % brucite, not 2.5 %: $83 / $132 to $155 / $248, 14 / 22 to 26 / 41 %. In mineral_t3, whose gains do not scale with grade, $83 / $134 |
| Kenyan geothermal power (geo_basalt) | about 7 c/kWh | [a ceiling the government wants](https://www.thinkgeoenergy.com/kenya-seeks-tax-breaks-to-keep-geothermal-power-prices-low/), not a price paid | At 7 c, none. At batch A's $180-230/MWh: $283 / $401 to $348 / $466, 32 / 45 to 39 / 52 % |
| Northern Lights storage (cold_wind) | EUR 22-27/t | [the same, after 80 % state aid on capital](https://cleantechnica.com/2025/04/12/beneath-the-fjord-inside-northern-lights-carbon-storage-core/); about double without | Norway, mature: 48 / 66 to 49 / 65 % |
| Chinese electrolyser price, low end for modules (china) | 0.36 of others' | [about 0.6 like for like](https://www.crugroup.com/en/communities/thought-leadership/2025/chinese-green-hydrogen-has-cost-benefits-but-challenges-are-emerging/) (CRU, 2025) | Ordos modules, mature: $231 / $287 to $246 / $304, 35 / 43 to 37 / 46 % |
| Olkaria brine (geo_basalt) | 156 C | 150 C | None |

**Not on the cited page:** Korean slag recycling (98.7 %; 0.11 Mt landfilled). The page totals all waste; the figure was read earlier in attached spreadsheets, not downloaded here. It limits tonnage, not cost.

**A match with a conflict.** Mount Keith's 2.5 % brucite is in the cited papers, but the [IEAGHG review](https://publications.ieaghg.org/technicalreports/2022-10%20Mineral%20Carbonation%20using%20Mine%20Tailings%20%E2%80%93%20A%20Strategic%20Overview%20of%20Potential%20and%20Opportunities.pdf) that tailings_world also cites gives 1-2.5 %. At 1 %, mineral_t3 goes from $83 / $132 to $95 / $159 and tailings_world_t3 to $186 / $298.

**Would not open:**

- Korean LNG at $9.60/MMBtu "in January 2026". A search summary dates it November. At that price Korea's mature hydroxide plant falls from 49 / 59 to 47 / 57 %.
- North Sea transport and storage at EUR 100-150/t. At about $146, Norway goes to 51 / 63 %.
- Kosovo ash free lime, 6.5 %. It sets the $15 floor.
- Crawford's 1.61 % brucite. An earlier study note reports reading it.

## Batch A: differences, as its author stated them

None moves a carried headline ratio.

| Figure | Note says | Found | Effect |
|---|---|---|---|
| Wind plant factor, Punta Arenas (limits) | about 50 % | [one farm](https://www.evwind.es/?p=82839): 43 % achieved with curtailment, "can reach up to 56 %" | Magallanes floor 0.7 to 0.9 %; mature if it works 12.3 to 12.4 %, expected 14.4 to 13.9 %. Carried 12 / 21 % stands |
| Kenyan industrial power (baseline) | $100-200/MWh (page paywalled) | [another newspaper](https://www.the-star.co.ke/business/2026-04-10-kenyas-electricity-most-expensive-among-key-african-economies-report): $180-230 average; a search summary also shows $100-200 | High case $1,350 to $1,440; carried $898 unchanged |
| Korean industrial power (baseline) | 181-186 won/kWh | not on the cited page; search summaries give 181.9 | $969 unchanged; low end $859 to $858 |
| Oman power (baseline) | solar below 2.5 c/kWh; tariff 17.4 c | neither on the cited page | None computed; the input is judged |

**Would not open:** olivine work index 11.31 kWh/t; cooling-tower fill $44-100/m3; crushed stone $18.50/t; Indian cement $86-119/t (the $86 carrying the kiln price is the lower end; the note shows $119).

**Small points:** baseline_t3 calls Mammoth's 5-6 MWh a tonne its "reported total", but the page reports an interview saying up to that much. The UltraTech cement page now refuses. The Saudi solar match rests on other pages.

## Five weakest-sourced conclusions

1. **What mature industrial prices allow** (limits_t3, 7-14 %; batch A). It borrows from asking prices, trade items and converted figures, several of which would not open.
2. **Current cost outside STRATOS and Orca** (batch A). Energy, staff and sorbent are judged, and every ratio divides by these.
3. **Tilled tailings at Mount Keith** (14 / 22 % of a machine, 20 / 32 % of its own route). Grade and reacted share conflict between cited sources, and the pass price and extra uptake are judged.
4. **"Mature" machine cases, including Ordos at 35 / 43 %.** No learning rate has been observed for air capture; the cited ones are chosen by analogy. China's building factor is one sentence in a sales brochure about coastal plants in 2016.
5. **Designs that push or let air through a heap or tailings** (spec_t3, invent_t3; batch A). No source gives the gas permeability.

Next: a measured brucite grade and reacted share for Mount Keith would settle more than any other figure here.
