# The search for new methods: everything tried, so nobody repeats it

AI desk work, 2 January 2027. Nothing was built or measured, nobody was contacted and no expert has reviewed it. Costs are per tonne of CO2 removed and stored.

## What was asked

This project studies the cost of taking CO2 out of ordinary air and storing it for at least 1,000 years. The target is an expected cost, for an established technology, of no more than 20 % of what a capture machine costs in the same place today. A first round of designs found none that met it. The owner then asked for completely new methods that would reach 20 % or lower.

## How the search was run

Seven AI sessions took these angles: almost free air contact, borrowing existing industrial plants, chemistry, routes without a machine, designing to a cost budget, the market for removal, and comparing places. Two later passes looked for what they had missed. The most promising ideas were then written up as full notes with scripts. [candidates.csv](candidates.csv) lists every candidate, what decides it and the cheapest test.

## Result

Nothing inside the subject meets the target as the notes carry their figures. Some routes that store carbon taken up by plants come out below 20 % on paper, but they are outside the subject. The closest capture machine is expected at $277 in Iceland, 30.1 % of today's cost against a target of 20 % ($184). An earlier partial pass at an unbuilt nickel mine is withdrawn: $523-835 against $202. The closest case without a machine, weekly turning of tailings there, is $311-335.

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
| [Fermentation CO2, buried wood, char](../biogenic_s20/README.md) | e.g. fermentation at two Texas plants, planned well, $77 (12 %); wood under clay $141 (23 %) | Outside the subject; checked |

*Not re-run after the latest corrections to the geothermal design; too low by an amount that was not computed (at least the 3-4 % of the packing error, except in the fifth design, which already counted it). Still a miss.

The last row is carbon that plants took from the air, so none of its figures counts as meeting the target. Wood and char lack 1,000-year evidence.

No measured solvent loss, and no complete release-heat figure, was found for amino-acid salts on ordinary air, nor any pilot, so paper cannot settle the closest machine. See [why the space looks closed today](CLOSED.md) and [what to find out first](../firststeps/README.md).

## Ruled out by a bound

- **Texas, sharing a host.** For the chemistry that uses a hydroxide solution and a kiln, a Texas plant cannot get there with one part given free: the plant stays at 39 % of today's cost with storage free, 30 % with the air contactor free and 22 % with regeneration (heating to release the CO2) free. Hosts that only move air or store CO2 cannot pass.
- **Oxygen-plant vent gas** averages only 0.31 % CO2, and in the full note every site misses even with all equipment free.
- **Idled pulp-mill kilns** do not escape the Texas bound: one is about a hundredth of the size it assumes.
- **Open ponds, nets and sprays** absorb too slowly; lining costs about as much as packing, and water loss is large.
- **Chimneys** need about 31 GJ of heat per tonne.
- **Pumping water** through rock, or to meet limestone or alkaline ground, means thousands to tens of thousands of cubic metres per tonne.
- **A low-temperature amine** (isophorone diamine) would lose about 13 kg per tonne at 1 part per million in the leaving air.
- **Longer plant life or cheap-hours running** does not help.

## Untested long shots: none is worth an experiment

A rough triage by two AI sessions set each one's unmeasured deciding quantity to its best credible value. None then came within the target, so no experiment among them is recommended. Rough sums for the nine still unwritten are in [candidates.csv](candidates.csv).

- **Nearest:** fan-and-fill contactor cells in Iceland, about $219 at half price and $190 even with free cells, against $184 (sums made before the latest correction, so too low).
- **Weakest verdict:** limestone dosed into acid rivers. It would need a measured yield of 0.30 tonnes of CO2 per tonne of stone or more, and cheap delivery and verification. A full note on two operating projects is being written.

## The lesson

Distrust idea-stage sums. Where a note records both figures for a new method, the full write-up was usually two to six times dearer: lime to the sea in Norway $330 became $666; brucite $270 became $839; desalination vents $137 became $802, or $104 became $470 with shared equipment; a swept oxygen-plant sieve $155 became $898.
