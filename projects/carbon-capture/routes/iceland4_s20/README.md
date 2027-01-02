# Fourth Icelandic design: risks met by design choices. Is it at 20 %?

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **A paper case.**

**No. Resting on assumed [A] inputs, above all a release heat of 4 MWh a tonne judged from one laboratory source and a solvent loss no page gives, the steady-state expected cost is $227 a net tonne in Iceland (24.7 % of today's $919; target $184) and $294 in the Kenyan Rift (32.7 % of $898; target $180).** The [third design](../iceland3_s20/README.md) stood at $264 and $321.

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits or revenue. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`iceland4_s20.py`](iceland4_s20.py), [A] judged.

| [D] | Iceland | Kenya |
|---|---:|---:|
| Today's cost C0; 20 % of it [N] | 919; 184 | 898; 180 |
| (a) Floor: physics and commodity prices | 24 (2.6 %) | 32 (3.6 %) |
| (b) Steady, if it works | 147 (16.0 %) | 194 (21.6 %) |
| **(c) Steady-state expected** (80 % range) | **227 (24.7 %)** (179-299) | **294 (32.7 %)** (234-381) |
| (d) Counting the road there | 357 (38.8 %) | 460 (51.2 %) |
| First plant, expected (context) | 754 | 865 |
| Passes on (c) / (d) | no / no | no / no |

**Which plant:** after 100 plants of about 0.3 Mt. Most would stand elsewhere; whether 100 such fields exist was not checked.

**(d)** takes an 88 % chance that this state is never reached: 1 less 0.38 (the earlier chance of getting there [A, N]) times 0.31 (that the technology pilot lets the program go on [D on A]). The two may count the same failures; if the pilot adds nothing, (d) is $318 and $410.

## The design ([design_first.txt](design_first.txt), [steps.csv](steps.csv))

Solvent on packing in the stations' tower air and in outdoor cells; release on geothermal heat; CO2 dissolved in water and put into basalt. Drift eliminators of the grade measured on a KOH pilot (under 0.6 mg per cubic metre of outflow [S, [Keith 2018](https://www.jefftk.com/keith2018.pdf)]).

| Step, in order | Cost charged [A] | Iceland (c) | Kenya (c) |
|---|---|---:|---:|
| Third design, reproduced | | 264 | 321 |
| Potassium glycinate at $2.1 a kg for sarcosinate at $4 | loss 1.5 / 5 / 25 kg instead of 1 / 4 / 20; heat 2.9 / 4 / 8.6 MWh instead of 2 / 2.8 / 6; 20 % more surface; reclaimer | 273 | 335 |
| Spared pumps, exchangers, compressor | release and compressor +15 % | 273 | 335 |
| Iceland: boiled-off steam warms district water. Kenya: reinjected brine first | $15 per yearly tonne; returned heat worth 40-100 % of steam | 261 | 317 |
| Dissolve at 35 bar, not 21: fewer wells | dearer compressor; half as many wells again in reserve | 253 | 315 |
| Technology pilot: build only if loss is at most 10 kg and heat 4.5 MWh | one pilot in seven misleads; $100 million in (d) | 236 | 292 |
| 0.34 / 0.32 Mt a field, part on outdoor air | twice the surface in cold air, more fan power, ice | **227** | **294** |

- The pilot step is allowed in (c), which leaves out the chance the technology never works; without it (c) is $244 and $315. Other notes' figures have no such gate.
- The wells step also removes a double count (compression). The larger unit was added after the first result.

## Taken out by the check (kept as [tests](tests.csv))

| Published step | Why not | Alone, Iceland / Kenya |
|---|---|---:|
| Duplicate meters, crediting shortfall 0 / 1 / 5 % | no source that meters remove it | 219 / 282 |
| Power at the station's busbar | a cheaper price, no source that it may be bought; today's plant not given it | 226 / 270 |
| Only fields with a site factor up to 1.2 | (c) is for an average site | 228 / 295 |
| Spare cells sized exactly by a pilot | no pilot can know ten-year uptake | 225 / 291 |

All together, as published: $216 and $258. Spared machines earn almost nothing ($228 without).

## Loss and heat: what has been measured

No amino-acid pilot on ambient air and no loss per tonne was found.

- **Loss.** With the pilot's eliminator, drift is at most about 2 kg a tonne for a 1 M salt [D on S]. With the [EPA tower factor](https://www.epa.gov/sites/default/files/2020-10/documents/13.4_wet_cooling_towers.pdf) of 0.02 % it is tens of kg [D]: then (c) is $422. Oxidation comes on top: 3 M glycinate lost 1.7 % of its amine (evaporation included) in a week of air at 55 C [S, [2024 paper](https://www.nature.com/articles/s41467-024-51908-3)], unmeasured at contactor conditions. The 5 kg central value stands; 1 kg looks optimistic.
- **Heat.** See [after the source audit](#after-the-source-audit-2-january-2027): centred on 4.0 MWh, no catalyst.

Glycine: 12,500-15,100 yuan a tonne [S, [quote](https://www.guidechem.com/price/en/56-40-6.html)]. **Glycinate no longer helps:** with sarcosinate (c) is $227 in Iceland, the same, and $288 in Kenya, less.

## Budget and gap ([budget.csv](budget.csv))

Iceland's gap, by line: equipment 15, upkeep 7, solvent 8, heat 8, electricity 6, monitoring 5, storage 1, less 6 saved on staff. Kenya's $114: electricity 46, equipment 21, heat 20, wells 18.

## Distance to the target

**Iceland is $43 short.** Solvent loss of 1 kg gives $211, heat of 2 MWh $199, both $188: still short. A half-price release plant with 0.5 Mt and no host fee gives $200; 10,000 plants $196. Everything at its central value with no failures gives $147 and $194; every input at its best end $94 and $109. Neither is an expectation.

## Supply

Nothing is available at 20 %. At $227 and $294 one unit gives **218,000 net t a year in Iceland and 204,000 in Kenya**, only with new permits and 330-390 kg/s of water [D]. The Hellisheidi [draft permit](https://ust.is/library/sida/atvinnulif/starfsleyfi-og-eftirlitsskyrslur/Final-Draft%20permit%20Carbfix%20hf-%20storage%20of%20carbon%20dioxide%20at%20Hellishei%c3%b0i-%20revised%20version%20may%202024.pdf) allows 59,000 t a year of air capture, of which 44,000 are named for Climeworks' two plants [S]. **A unit in the remaining 15,000 t costs $383** (about 9,000 net t); one using all 59,000, if the Climeworks allocation could be used, $278.

## What must be shown first

1. Glycinate loss of 5 kg or less over two winters, and release heat of a stripper on air-loaded solution (2.8 MWh would give $213).
2. Drift at the pilot eliminator's level.
3. District water that takes the returned heat all year.
4. Wells taking 46 kg/s or more at 35 bar for ten years.
5. A station willing to supply steam.

## Limits

Kenyan power rests on no tariff schedule. Scale, learning and factory price act on the same judged equipment prices. Pilot accuracy and pass marks, outages and wells are judged. If today's plant bought the same factory goods, C0 would be about $847 and Iceland's share higher. The permit's well rates are permitted maxima, not tested capacity, and it shows no pressure above 22 bar against the design's 35 bar: a best well of 60 kg/s gives $234, without the 35 bar step $235.

**Changed after the author's first result** ($211, $264): larger unit, pilot-sized spare cells, station power (lower cost); dearer compressor, less for returned heat, pilot cost (higher); giving $201 and $235.

Run `python3 -I iceland4_s20.py` (seed 20261231). Also [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [spread.csv](spread.csv), [inputs.csv](inputs.csv), [sources.csv](sources.csv).

## Independent check (2 January 2027, second AI session)

**Confirmed:** identical reruns; the glycine quote; the pilot's drift figure; (d)'s arithmetic; technology selection applied once in (c). **Changed:** the four steps above taken out: (b), (c), (d) from $140, $201, $340 to $139, $213, $343 (Iceland) and $167, $235, $434 to $179, $271, $441 (Kenya). The technology pilot stays by judgment. The source audit below then moved these again.

## After the source audit (2 January 2027)

The [audit](../evidence/verification_s20/findings_c.md) found three figures that meant something else. All three findings are right; the heat one needed judging.

**Heat.** Both thesis figures are for 3 M glycinate in a laboratory membrane vacuum rig and are **sensible heat only**, worked out from that rig's CO2 flux [S]. Chapter 5's 11.2 GJ is with 6 wt% catalyst and 90 % heat recovery assumed; without catalyst it implies about 18 GJ. Chapter 6 gives 7.8 GJ without catalyst. That spread shows how poor a guide the rig is to a stripping column. But adding the thesis's own reaction and water-vapour terms (2.0 and 1.9 GJ, taken from another solvent, with a heat pump the design does not buy) to 7.8 GJ already gives 3.25 MWh. So the 2.8 borrowed from sarcosinate is too low. **Carried: 4.0 MWh, range 2.86 to 8.57 [A].** The design buys no catalyst: its price and life on air are unknown.

| Central heat, MWh | Iceland (c) | Kenya (c) |
|---|---:|---:|
| 2.8 (before the audit) | 213 | 271 |
| 3.1 | 216 | 276 |
| **4.0 (carried)** | **227** | **294** |
| 5.1 | 250 | 330 |

The pilot's 4.5 MWh gate hides part of the effect: only 19 % of technology draws now pass it and the loss gate, which is why (d) rose. At 5.1 without the gate, (c) is $257 and $340.

**Permit.** 44,000 of the 59,000 t are named for another company; corrected above. **Wells.** 46 and 132 kg/s are permitted maxima; direction unknown.

Script, CSVs and text above were updated; two reruns are identical.

