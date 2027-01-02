# Air capture on the cooling towers of steam power stations: dearer than beside geothermal wells

> **Later finding (2 January 2027):** this note's script lacks two corrections since made to the fourth design: the packed surface (about 1.33 times more is needed; $11 on its figure (c)) and 30 plants before the stable state instead of 100 (about $13). It was not re-run: its figures are too low, and its verdict, a miss, is unaffected ([fourth design](../iceland4_s20/README.md)).

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. Every design here is a paper case.

**No station passes, and none is near.** Resting mostly on judged [A] inputs, the steady-state expected cost is $458 a net tonne in southwest Wyoming (53 % of today's $872), $358 at a Louisiana nuclear station (58 % of a borrowed $623) and $643 for a Korean coal station that was assumed (66 % of $969). The [geothermal design](../iceland3_s20/README.md) it copies is at 29 % in Iceland. The targets are 20 %. These figures assume bought low-carbon power; on today's grid carbon they are $806, $525 and $939 (corrected by the check at the end).

2025 US dollars per net tonne from air; class A (saline rock; Korea's store does not exist); capital at 7.5 %; no credits or revenue. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`towers_s20.py`](towers_s20.py), [A] judged.

## The figures [D]

| | Wyoming | River Bend | Korea |
|---|---:|---:|---:|
| Today's cost C0 [N]; 20 % of it | 872; 174 | 623; 125 | 969; 194 |
| (a) Floor | 80 | 79 | 106 |
| (b) Steady, if it works | 288 (33 %) | 229 (37 %) | 385 (40 %) |
| **(c) Steady-state expected** | **458 (53 %)** | **358 (58 %)** | **643 (66 %)** |
| 80 % range | 360-608 | 289-456 | 497-881 |
| (d) Counting the road | 714 | 522 | 844 |
| First plant, expected (context) | 1,610 | 1,060 | 2,010 |
| Net t a year per station, expected | 90,000 | 191,000 | 71,000 |
| Passes (c) / (d) | no / no | no / no | no / no |

(d) assumes that if the stable state never comes (chance 0.62 [N]), today's machine is bought [A].

- **Wyoming:** Jim Bridger, its two coal units, 1,060 MW [U]. Closure dates in summaries run from early 2042 to 2043, and a 2026 plan update keeps the units past its horizon; older plans said 2039 [U]. No page with a date opened.
- **River Bend:** a 967 MW nuclear station near Baton Rouge with mechanical-draft towers [U]; 3,091 MW of heat, licensed to 29 August 2045 [S, [NRC](https://www.nrc.gov/info-finder/reactors/rbs1.html)]. There is no chimney. The machine cost is borrowed from the Gulf coast model.
- **Korea:** wet-tower stations do exist inland, but small ones: gas-fired heat-and-power plants such as [Bundang](https://www.kihoilbo.co.kr/news/articleView.html?idxno=630859) (925 MW, ten towers, 403 t of water a day each) and [Sejong](https://www.ajunews.com/view/20140123091545677) (530 MW) [S]. Bundang's evaporation means about 114 MW of tower heat, enough for only about 18,000 t captured a year [D]. Reactors cool with seawater [S, [2008 article](https://www.electimes.com/news/articleView.html?idxno=58272)]. The column is a what-if for a 1,000 MW coal station, which was not found.

## The design, stated before computing ([design_first.txt](design_first.txt))

The iceland3_s20 machine, with its equipment prices, Chinese-goods factor and risks [N, mostly A], in 0.25 Mt trains. Changes:

1. **Heat is steam from the station's turbine**, at about 120 C. Each MWh of heat costs 0.13-0.20 MWh of power [D on N], replaced with bought power. Wyoming and River Bend contract low-carbon power at 0.01-0.04-0.12 t per MWh [A, N gulf_t3, texas_s20] and $86-107-120 per MWh: the first two are geothermal contracts [S, [CTVC](https://www.ctvc.co/the-783m-ppa-that-keeps-on-drilling-260/)], the last is judged, and so is the transfer to these places. Korea keeps korea_t3's carbon (0.05-0.15-0.42) and tariff.
2. **Capture runs only when the station does** [A]: 72 % of hours at Wyoming, 92 % River Bend, 70 % Korea.
3. **The host's remaining life sets the capital charge** [A]: 13, 20 and 14 years.
4. CO2 is compressed to pipeline pressure for a saline store [A].
5. At coal stations 3 % (0.5-10 %) of the catch is taken to be chimney gas drawn back in, and subtracted [A]. This is not measured.

## Why it is dearer ([tests.csv](tests.csv), 50,000 draws)

| (c), one change at a time | Wyoming | River Bend | Korea |
|---|---:|---:|---:|
| Design | 458 | 358 | 643 |
| Low-carbon power at the local industrial price | 429 | 313 | 643 |
| Carbon of power as in today's Louisiana cost (0.02-0.10-0.37) | 516 | 404 | 610 |
| Today's grid carbon and local price (first basis) | 806 | 525 | 939 |
| Lost power free | 369 | 277 | 468 |
| No closure limit on capital | 400 | 338 | 577 |
| Station always running | 382 | 344 | 551 |
| Storage free | 426 | 329 | 526 |
| No chimney CO2 | 437 | 358 | 614 |
| Solvent loss 1 kg | 421 | 323 | 599 |

**Power is the largest difference from Iceland.** The design uses about 0.4 MWh itself and gives up about 0.6 MWh through steam per tonne captured: together about $120 a net tonne. On today's grids that power would also release about half of what is caught. Then come the station's idle hours and its remaining life, which spread the equipment over fewer tonnes.

**An earlier rough sum put Wyoming near 31 %.** It already used low-carbon power, as other notes do, at $60. It left out the carbon of steam taken at a coal station, closure, idle hours and chimney CO2. Near that basis this model gives $283 (32 %).

Even with every favorable end stacked (no closure, full hours, 1 kg of solvent, 1.5 MWh of heat, no shortfalls) the figures are $218 (25 %), $207 (33 %) and $321 (33 %), all above target.

## Tonnes: not millions from these hosts

At 57 kJ of heat per kg of tower air [A] and 45 % capture [A], a station's towers carry enough CO2 for about 220,000 t (Wyoming), 340,000 t (River Bend) and 210,000 t (Korea) a year at full load [D]; net, 71,000-191,000 t. A [German study](https://www.tugraz.at/fileadmin/user_upload/Events/Eninnov/EnInnov2026/files/lf/165_LF_Sager.pdf) of refitting the towers themselves with hydroxide finds 2.3 Mt a year across 20 coal stations [S], the same order per station. National totals were not computed: no list of tower-cooled stations near stores was read. The stable state is after 100 plants [N]; coal stations that close around 2040 will be gone before then.

## What to show first

Nothing here is worth building on these figures. Before tower hosts are reconsidered: a firm clean-power offer at a host; a measured capture share in tower exhaust; chimney gas in a coal station's tower intake; solvent loss.

## Limits

- Lost power per unit of heat comes from a geothermal turbine [N]; a coal or nuclear turbine's extraction figure was not read. Ideal-engine arithmetic for 120 C steam gives about 0.18 [D], so 0.15 may be slightly low.
- No document gave tower air flow for these stations; it is inferred from heat rejected. Station size, cooling type and dates rest on search summaries.
- Wyoming winter icing, water rights and drift are not priced beyond the solvent-loss range. The exhaust is already saturated, so no added evaporation is counted [A].
- Korea's power price is the industrial tariff [N]; a wholesale price would lower (c) somewhat ($583 at $75).

Run `python3 -I towers_s20.py` (seed 20261231, 200,000 draws). Files: [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [budget.csv](budget.csv), [tests.csv](tests.csv), [spread.csv](spread.csv), [supply.csv](supply.csv), [inputs.csv](inputs.csv), [sources.csv](sources.csv).

**Changed after the first result:** no input and no design. One comparison row (the earlier rough sum) was added and two tags reworded.

## Independent check (2 January 2027, second AI session)

This checker also made the earlier rough Wyoming sum, so it is not neutral on that point.

**Verdict: the miss stands, but the first figures were too high.** Two runs of the original were identical.

**Changed** ((b) / (c) / (d), before to after):

| | Before | After |
|---|---|---|
| Wyoming | 418 / 805 / 846 | 288 / 458 / 714 |
| River Bend | 291 / 525 / 585 | 229 / 358 / 522 |
| Korea | 509 / 939 / 957 | 385 / 643 / 844 |

- **Carbon of power.** The first version charged today's grid, and its eGRID figures are correct [S]. The Iceland note charges its site's geothermal power; the Texas and cold-place notes contract low-carbon power; today's cost (C0) uses about 0.02-0.15 in Wyoming and 0.02-0.37 in Louisiana. Comparing a grid-powered design with those was not like for like. No study rule settles it, so both bases are shown. The written rules ask only that net tonnes be stated.
- **Nuclear steam.** It carries no carbon, but taking it cuts the station's output, which must be replaced. Charging the replacement is right. Its carbon depends on what is bought.
- **Price.** Clean power is now charged at prices read in an article, not at the local average. This raises Wyoming by $29 and River Bend by $45.
- **River Bend heat to towers** now follows its licensed 3,091 MW: more tonnes, no change in cost.
- **Korea.** "No wet-tower station found" was wrong; see above.

**Possible overlap, left in.** The output range (55-94 %) was set near two flue-gas plants whose outages partly came from their hosts; station hours are charged again on top. Without station hours (c) is $382, $344 and $551. Early closure is also both a chance and a limit on life (small).

**Under 40 % of today's cost?** Only Wyoming, and only if the station ran all year and never closed ($342, 39 %; $305 with 1 kg of solvent loss). River Bend stays at 47 % even then.

**Not confirmed:** closure dates, tower type at either US station, tower air flow, chimney share, capture share.
