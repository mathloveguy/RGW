# The search for new methods: everything tried, so nobody repeats it

AI desk work, 2 January 2027. Nothing was built or measured, nobody was contacted and no expert has reviewed it. Costs are per tonne of CO2 removed and stored.

## What was asked

This project studies the cost of taking CO2 out of ordinary air and storing it for at least 1,000 years. The target is an expected cost, for an established technology, of no more than 20 % of what a capture machine costs in the same place today. A first round found none. The owner then asked for completely new methods.

## How the search was run

Seven AI angles: almost free air contact, borrowing existing industrial plants, chemistry, routes without a machine, a cost budget, the market for removal, and comparing places. Two later passes and a red team looked for what they had missed. The searches were not exhaustive: the red team still found six variants with no entry, now listed. Promising ideas became full notes with scripts. [candidates.csv](candidates.csv) lists every candidate, what decides it and the cheapest test.

## Result

We stopped searching on 2 January 2027. None of the candidates listed, nor the further variants a red team added, is shown to meet the target inside the study's subject. This is not proof that none exists: most exclusions rest on today's prices or unmeasured quantities, not physics. Some routes that store carbon taken up by plants come out below 20 % on paper, but they are outside the subject. The closest capture machine is expected at $277 in Iceland, 30.1 % of today's cost against a target of 20 % ($184). An earlier partial pass at an unbuilt nickel mine is withdrawn: $523-835 against $202. The closest case without a machine, weekly turning of tailings there, is $311-335.

## Ideas written up

"Expected" allows for the risks that remain once the technology is established. Percentages are of today's machine cost in that place; the target is 20 %.

| Idea | Expected cost | Status |
|---|---|---|
| [The design below with its variables optimised](../iceland6_s20/README.md) | Iceland $277 (30.1 %); Kenya $333 (37.1 %) | Miss; checked |
| [Geothermal design with a cheaper solvent (potassium glycinate) and risks met by design](../iceland4_s20/README.md) | Iceland $281 (30.6 %); Kenya $345 (38.4 %) | Miss; checked |
| [Capture units in geothermal cooling towers, part bought as Chinese goods](../iceland3_s20/README.md) | Iceland $264 (28.7 %); Kenya $321 (35.8 %); too low* | Miss; checked |
| [Lime made with its CO2 stored, spread at sea](../limesea_s20/README.md) | Quebec $635 (63 %); Iceland $651 (71 %); Korea $1,070 (111 %) | Miss; checked |
| [CO2 that oxygen plants already strip from air](../asu_s20/README.md) | Best case $377 (57 %), in China | Miss; checked |
| [Mined brucite, a natural alkali, fed into power-station outfalls](../brucite_sea_s20/README.md) | Korea $839 (87 %); $412 even if central values hold | Miss; checked |
| [CO2 vented by seawater desalination and oxygen plants](../vented_s20/README.md) | Qatar $802 (146 %), or $470 (86 %) sharing with a neighbour; Louisiana $898 (144 %) | Miss; checked |
| [Capture on the cooling towers of steam power stations](../towers_s20/README.md) | Wyoming $458 (53 %); River Bend, Louisiana $358 (58 %); a Korean what-if $643 (66 %); too low* | Miss; checked |
| [Cheap carbonate with an enzyme, geothermal host](../iceland5_s20/README.md) | Iceland $314 (34.1 %); Kenya $1,020 (114 %); too low* | Miss; checked |
| [Nickel mines richer in brucite, a reactive mineral](../newmine2_s20/README.md) | Ontario $461-701 against $202; Sweden $634-1,063 against $160 | Miss; checked |
| [Cold from an LNG terminal to load zeolite](../lngcold_s20/README.md) | Korea $651 (67 %); $310-373 (32-38 %) on a published model's cost lines | Miss; checked |
| [Two operating alkalinity projects](../operating_s20/README.md) | Halifax outfall $532 (53 %); Nova Scotia rivers $1,450 (143 %); Norway's rivers $3,330 | Miss; checked |
| [Wollastonite, a fast-reacting mineral, on farmland](../wollastonite_s20/README.md) | Ontario $1,420 (140 %); $537 (53 %) on the seller's planned yield | Miss; checked |
| [Fermentation CO2, buried wood, char](../biogenic_s20/README.md) | e.g. fermentation at two Texas plants, planned well, $77 (12 %); wood under clay $141 (23 %) | Outside the subject; checked |

*Not re-run after the latest corrections to the geothermal design; too low by an amount that was not computed (at least the 3-4 % of the packing error, except in the fifth design, which already counted it). Still a miss.

The last row is plant carbon and does not count. Wood and char lack 1,000-year evidence.

No measured solvent loss, and no complete release-heat figure, was found for amino-acid salts on ordinary air, nor any pilot, so paper cannot settle the closest machine. See [why nothing is shown to pass yet](CLOSED.md) and [what to find out first](../firststeps/README.md).

## Ruled out by a bound or a cost estimate

Of 16, only 7 are real bounds (physics, mass balance or scale): chimneys, pumping or circulating water through rock or alkaline ground, freezing polar air, tiny dryer streams and longer plant life. Two (open ponds) rest on a measured rate and an assumed lining price. Four are cost results for one chemistry in one place:

- **Texas, sharing a host.** A hydroxide-and-kiln plant stays at 39 % of today's cost with storage free, 30 % with the air contactor free and 22 % with regeneration free. A host owning two of these parts is not excluded; none is documented.

Three do not hold as bounds: gas-turbine exhaust, a low-temperature amine (isophorone diamine) and kiln gas with limestone in seawater. All still miss on one session's rough sums; [candidates.csv](candidates.csv) marks each.

## Untested long shots: none is worth an experiment

A rough triage by two AI sessions set each one's unmeasured deciding quantity to its best credible value. None then came within the target, so no experiment among them is recommended. Rough sums for the nine still unwritten are in [candidates.csv](candidates.csv).

- **Nearest:** fan-and-fill contactor cells in Iceland, about $219 at half price and $190 even with free cells, against $184 (sums made before the latest correction, so too low).
- River limestone is no longer the weakest verdict: [a full note](../operating_s20/README.md) finds that even a yield of 0.30 tonnes of CO2 per tonne of stone leaves $684 in Nova Scotia.

## The lesson

Full write-ups were usually two to six times dearer than idea-stage sums: lime to the sea in Norway $330 became $666; brucite $270 became $839; desalination vents $137 became $802, or $104 became $470 with shared equipment; a swept oxygen-plant sieve $155 became $898.
