# What could be measured first, situation by situation

> **Later findings (1 January 2027):** the $415 against which the Mount Keith tailings are set (20 % if they work, 32 % expected) is the route's modeled present practice, not a machine; against a machine at the same mine the figures are 13-14 % and 20-22 % ([red team](../redteam_t3/README.md), [small sites](../niche_t3/README.md)).
>
> **Later findings (2 January 2027):** the $83 if it works and $132 expected for tilled tailings at Mount Keith stand with a caution, since the gain per turn is unmeasured at any mine: a stricter reading of outdoor cell tests gives $101-120 (24-29 % of $415; 17-20 % of a machine at $607) if it works and $162-194 (39-47 %; 27-32 %) expected ([aeration note](../aerate_t3/README.md)).
>
> **Later finding (2 January 2027):** the tailings figures here from mineral_t3 and tailings_world_t3 (for example Mount Keith at $83-127 if it works and $132-229 expected) rest on a thinner-lift gain, since withdrawn, that needs about twice the tailings area. Corrected, Mount Keith is expected at $248-362 a tonne (41-60 % of a machine there) and no tailings design passes 20 %. The verdict on 3 % is unchanged, because the corrected figures only rise ([mine note](../mineral_s20/README.md)).

AI model results from desk work, 1 January 2027; nothing measured; nobody contacted; no expert review. Checked by a second AI session ([end](#independent-check-1-january-2027-second-ai-session)). **Every design here is a paper design, and a measurement removes no carbon.**

**No first measurement brings any design to 3 % of today's cost. Measurements do not lower the study's best expected figure, about 31 % today; they find out whether it is nearer 21 % or 36 %.** Each situation has its own first test, from $0.2 million. This is a ranking for anyone who decides to test, not a case that money will be rewarded.

2025 US dollars per net tonne from ordinary air, stored 1,000 years or more. Tags: [S] source read, [N] study note, [D] computed by [`roadmap_t3.py`](roadmap_t3.py), [A] judged, [U] search summary. Untagged figures are [N] or [D].

## 1. Design sheets

Percent of today's cost there. Full sheets, with sources, years and ranges: [sheets.csv](sheets.csv).

| Situation (place) | Today; 3 % ($) | Floor | If it works, first / mature | Expected, first / mature | Number that decides: now -> needed | Times better |
|---|---:|---:|---:|---:|---|---:|
| Geothermal basalt (Iceland) | 919; 27.6 | 3.7 | 31 / 23 | 79 / 38 | plant, $ per yearly tonne: 778 -> 97 | 8 |
| Texas and Gulf (Ector County) | 617; 18.5 | 18 | 82 / 32 | 131 / 38 | plant: 1,120 -> 43 | 26 |
| Korea (Ulsan, Pohang) | 969; 29.1 | 20 | 120 / 49 | 144 / 59 | transport and storage, $: 157 -> 9.6 | 16 |
| Cold, windy (Quebec) | 1,010; 30.3 | 5.2 | 65 / 36 | 169 / 51 | plant: 1,330 -> 151 | 9 |
| Desert (Gulf coast of Arabia) | 549; 16.5 | 7.6 | not given / 60 | 184 / 95 | bed uptake, kg per m2 a year: 15 -> none | none |
| Humid tropics (basalt, Brazil) | 420; 12.6 | 4.3 | 36 | 52 | t CO2 per t of rock: 0.12 -> 0.39 | 3.3 |
| Coast (Halifax) | 484; 14.5 | 14 | 70 | 89 | magnesia, $ per t delivered: 250 -> 12.8 | 20 |
| Rock on land (tailings, Australia) | 415; 12.4 | 6.0 | 20 | 32 | extra CO2, t per hectare a year: 15 -> 74 | 5 |
| Rock in the sea, research only (Norway) | 799; 24.0 | 1.2 | 22 / 13 | 44 / 14 | t CO2 per t of rock: 0.30 -> 1.26 | 4 |
| *No sheet:* cheap construction (Ordos) | 661; 19.8 | 4.7 | 82 / 35 | 210 / 43 | not ranked | |
| *No sheet:* peridotite on land (Oman) | 573; 17.2 | 4.7 | 28 | 40 | tested in section 2 | |
| *No sheet:* asbestos-residue heap (Quebec) | 1,010; 30.3 | 3.8 | 50 / 33 | 53 / 31 | tested in section 2 | |

One figure means a first project. Most "needed" values also require other lines at their floors, and notes draw floors differently. What to measure first is in section 2.

- **Geothermal basalt.** Nets wetted with an amino-acid solution stand in the wind; waste geothermal brine drives the CO2 off; it dissolves in water already going back into basalt. Physics allows the target, just. Who: a geothermal operator with a solvent laboratory. The heated tower in the [same place](../geo_basalt_t3/README.md) is level (26 / 36 % mature).
- **Texas and the Gulf.** Five million tonnes a year on one site: hydroxide absorbs, one gas kiln releases, shared wells bury. Physics allows it only with power near $13 per MWh all year, which no named place offers. Who: the built plant's owner and an auditor.
- **Korea.** The same complex on imported gas, with one offshore store. Physics allows it; there is no store and no tariff. Who: the state oil company.
- **Cold and windy.** (The heap in Quebec is lower, at 31 % expected if its air step works.) Amine frames in the wind, no fans, released by a smelter's waste heat. Physics allows it, just. Who: a works with spare heat and a contactor maker.
- **Desert.** Stirred magnesia beds on open ground with a daytime solar kiln. No uptake is enough: at 160, eleven times the figure used, it still costs 31 %. Who: a desert university. Moisture-swing sheets in the Atacama are level if they work (56 %).
- **Humid tropics.** Waste basalt fines spread with the farmer's liming pass. Doubtful physics: 0.39 is at or beyond what basalt holds. Who: a farm research agency. A mature hydroxide plant in Nigeria is level (51 % expected).
- **Coast.** Bulk waste magnesia in a power-station outfall. Physics allows it; freight alone costs too much. Who: the operating project.
- **Rock on land.** A light machine turns nickel tailings about 20 times a year. Not shown to be possible: the study's ceiling is 57 t. Who: a working mine and a university.
- **Rock in the sea.** Olivine ground fine and spread thin. Uptake alone cannot do it: pure olivine gives about 0.97. Commercial use is barred. Who: a marine institute with a research permit.

## 2. The first measurements on one footing

Each note's own distribution of the deciding number was cut into three equal parts, and the note's functions were re-run with the number fixed in each. Texas and the sea use the notes' cut-offs. The chance that the step fails or is refused is the notes' too, except Korea's 50 % (30-70 %), which we judged because the note gives none. After a failure, the next-best design there that does not need the step is used, or today's cost.

| First measurement | $ million; years [A] | Chance it fails or is refused | Mature, expected, % of today: good / middle / bad | Best available, before -> after (average) | Points per $ million | Points per year |
|---|---:|---:|---:|---:|---:|---:|
| Magnesia tender, Halifax | 0.2; 0.5 | in the figures | 74 / 90 / 105 | 100 -> 88 | 61 | 24 |
| Texas plant, one year audited | 0.5; 1.5 | 15 % | 34 / 38 / 44 | 53 -> 40 | 26 | 8.8 |
| Magnesia beds, Arabian Gulf | 1; 1.5 | 50 % | 56 / 85 / 134 | 100 -> 90 | 9.8 | 6.5 |
| Tailings strips | 2.5; 2 | 55 % | 25 / 29 / 36 | 100 -> 68 | 13 | 16 |
| Peridotite plots, Oman | 2; 3 | 58 % | 24 / 38 / 69 | 93 -> 73 | 10 | 6.9 |
| Two-hole air test, Quebec heap | 2; 1.25 | 61 % | 21 / 37 / 52 | 51 -> 45 | 2.9 | 4.6 |
| Basalt plots, Brazil | 3; 4 | 37 % | 38 / 49 / 68 | 79 -> 62 | 5.7 | 4.3 |
| Fine rock on the shelf, Norway | 8; 3 | 66 % | 14 / 22 / 45 | 63 -> 50 | 1.6 | 4.2 |
| Wind contactor, Quebec | 6; 2.5 | 55 % | 45 / 50 / 56 | 55 -> 53 | 0.4 | 0.9 |
| Wet nets, Iceland | 6; 2.5 | 40 % | 33 / 38 / 44 | 41 -> 39 | 0.3 | 0.8 |
| Offshore store, Korea | 70; 5 | 50 % (judged) | 54 / 59 / 65 | 100 -> 80 | 0.3 | 4.1 |

Rows are ordered by points per million dollars and year together ([programme.csv](programme.csv), [outcomes.csv](outcomes.csv)). Read them with care:

- The "fall" is mostly what the step is worth if it exists. Avoiding a dearer build gives under 6 points everywhere, and none for Texas.
- Each test is assumed to settle its number completely. None would: a 100-tonne unit shows uptake, losses and breakdowns, not the price of a mature plant.
- Machine figures are for mature plants, thousands of plants away in Texas. First plants stay at 45-200 % ([outcomes.csv](outcomes.csv)).
- All costs and durations of tests are judged [A]; ranges are in the file. Loose anchors [S]: two British pilots of 100 and 120 tonnes a year had [about GBP 3.0 million each](https://www.gov.uk/government/publications/direct-air-capture-and-greenhouse-gas-removal-innovation-programme-selected-projects/direct-air-capture-and-greenhouse-gas-removal-innovation-programme-phase-2-projects); [a Canadian tailings programme](https://news.ubc.ca/2019/07/ubc-led-project-locks-carbon-dioxide-in-mine-waste/) had about CAD 3.2 million; a Portuguese offshore pilot store is put at [EUR 98 million, 2027-2033](https://pilot-temp.webhosting.is.ed.ac.uk/sites/default/files/2026-05/PilotSTRATEGY_WP4_D4_12_%20Pre-FEED%20and%20Final%20proposal%20for%20a%20concept%20development%20by%20regions_2026.04.25.pdf).

## 3. Two ways to choose, and what each would buy

**Each situation by its own test (the rule stated before computing).** The top three per dollar and year are the Halifax magnesia tender, one audited year at the Texas plant, and magnesia beds on the Arabian Gulf: $1.7 million together (0.8-3.5), about 1.5 years. Each mostly informs its own place. Much of the desert "gain" is only avoiding a dearer build, and the study's best figure would most likely not move (82 %).

**For the study's single best figure (a rule adopted after seeing the ranking).** Of all sets of three without the sea, these lower it most ([three.csv](three.csv)): an air test between two holes in a Quebec asbestos-mine heap ($2 million, 1-4); turned strips on nickel tailings ($2.5 million, 1.5-4); crushed peridotite plots in Oman ($2 million, 1-3). Together $6.5 million (3.5-11), about three years.

The owner asked for targets that differ by situation, so a summary should carry the first rule, and give the second as an alternative.

| After the second set | Best expected figure in the study | Chance |
|---|---:|---:|
| Today, before any test ([today.csv](today.csv)) | 31 % heap (step assumed), 32 % tailings (failures counted) | |
| Good: the heap lets air through easily | 21 % (a first heap 29 %) | 13 % |
| Average over all outcomes | 31 % | |
| Bad: none beats the Iceland tower | 36 %, itself unproven | 41 % |

All three are small: one heap or mine gives some tens of thousands of tonnes a year, Mount Keith is idle, and no idle peridotite fines were found.

**Chance of 3 %.** Close to zero on the notes' judged draws. For seven of the eleven designs none of 200,000 reached it; for three (wind frames, magnesia, sea) even the cheapest draw is too dear; the Quebec heap reached it twice, before counting refusal and failure. Draws cannot foresee an invention.

## What would have to be invented

On the mature Texas design ([inventions.csv](inventions.csv)). Each factor divides that block's capital per yearly tonne by its share of the $43 whole-plant allowance of the [yardstick](../limits_t3/README.md); the shares (30, 25, 20 %) are judged [A].

1. **A release step without kiln or fuel.** $628 -> about $13 (some 49 times less). Free, it alone takes 32 % to 15 %.
2. **An air contactor that is not a building.** $375 -> $11 (35 times). Alone: 23 %.
3. **A store without a compressor.** $115 -> $9 (13 times). Alone, with storage free: 27 %.

Any two still leave 6-20 %. All three, with storage at $4.3, give 3.0 % **only if releasing the CO2 takes no energy at all**, which separating a gas cannot do. At 0.25 MWh a tonne they give 4.5 %, at 0.5 MWh 6.1 %; only with power at $12.9 and monitoring at $1 as well does 0.25 MWh give 2.7 %. So "all three together" is not shown to be enough, and no source shows any of the three.

## Limits

Distributions, failure chances and test costs are judgment. Outcomes of the three tests are treated as independent. Percentages use different current costs: tailings, basalt and Halifax use their own route's, the rest a capture machine's (31.8 % for tailings is 22 % of a machine there). "Mature" figures mostly assume the step works; tailings and peridotite count failures. [reproduce.csv](reproduce.csv) shows the notes' published figures recovered within 1 %.

**Changed after the first result:** the choice of three was moved from the ranking by situation to the best figure in the study ([design_first.txt](design_first.txt)). No design input or test cost changed.

`python3 -B roadmap_t3.py` takes about two minutes, with the sibling notes in place. [sources.csv](sources.csv), [ledger.csv](ledger.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two reruns byte-identical. The sheets match the checked notes (the desert's 95 % mature expected is computed here; its note prints none). The sibling scripts are run, not copied; fixed values come from their own distributions. The one new failure chance is Korea's 50 %, stated above. The British, Canadian and Portuguese anchors were opened.

**Changed.**
1. "The best figure falls from 36 % to 21 %": 36 % is the Iceland tower, the fallback. Today's lowest expected figures are already 31-32 %, and the average after the three tests is 31 %.
2. The choice of heap, tailings and peridotite follows a rule added after the first result; the rule stated first is now given first. "Cheap enough to do anyway" was removed.
3. All three inventions reached 3 % with no release energy; rows with energy added.
4. Rows for China, Oman peridotite and the Quebec heap added; test costs and durations tagged.
