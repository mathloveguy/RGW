# Fourth Icelandic design: risks met by design choices. Is it at 20 %?

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **A paper case.**

**No. Resting on assumed [A] inputs, above all a release heat of 4 MWh a tonne judged from one laboratory source and a solvent loss no page gives, the steady-state expected cost is $281 a net tonne in Iceland (30.6 % of today's $919; target $184) and $345 in the Kenyan Rift (38.4 % of $898; target $180).** The [third design](../iceland3_s20/README.md) stood at $264 and $321. This note has carried $227, $242 and $253 in Iceland before the passes recorded at the end.

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits or revenue. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`iceland4_s20.py`](iceland4_s20.py), [A] judged.

| [D] | Iceland | Kenya |
|---|---:|---:|
| Today's cost C0; 20 % of it [N] | 919; 184 | 898; 180 |
| (a) Floor: physics and commodity prices | 24 (2.6 %) | 32 (3.6 %) |
| (b) Steady, if it works | 171 (18.6 %) | 214 (23.9 %) |
| **(c) Steady-state expected** (80 % range) | **281 (30.6 %)** (221-367) | **345 (38.4 %)** (275-441) |
| (d) Counting the road there | 339 (36.9 %) | 430 (47.9 %) |
| First plant, expected (context) | 808 | 890 |
| Passes on (c) / (d) | no / no | no / no |

**Which plant:** after 30 plants of about 0.3 Mt. That is nearer to what could be hosted than the 100 used before, and is still not shown (see Supply). With 10, 100, 1,000 or 10,000 plants: $296, $268, $247, $231 in Iceland; $360, $331, $310, $294 in Kenya.

**(d)** takes a 62 % chance that this state is never reached [A, N], and $100 million for a pilot.

## The design ([design_first.txt](design_first.txt), [steps.csv](steps.csv))

Solvent on packing in the stations' tower air and in outdoor cells; release on geothermal heat; CO2 dissolved in water and put into basalt. Drift eliminators of the grade measured on a KOH pilot (under 0.6 mg per cubic metre of outflow [S, [Keith 2018](https://www.jefftk.com/keith2018.pdf)]).

| Step, in order (all with the later corrections) | Cost charged [A] | Iceland (c) | Kenya (c) |
|---|---|---:|---:|
| Third design (published $264, $321) | | 299 | 355 |
| Potassium glycinate at $2.1 a kg for sarcosinate at $4 | loss 1.5 / 5 / 25 kg instead of 1 / 4 / 20; heat 2.9 / 4 / 8.6 MWh instead of 2 / 2.8 / 6; 20 % more surface; reclaimer | 312 | 371 |
| Spared pumps, exchangers, compressor | release and compressor +15 % | 312 | 371 |
| Iceland: boiled-off steam warms district water. Kenya: reinjected brine first | $15 per yearly tonne at half the fields; returned heat worth 40-100 % of steam | 307 | 352 |
| Dissolve at 35 bar, not 21: fewer wells, half as many again in reserve | dearer compressor | 297 | 348 |
| Technology pilot | $100 million in (d); no longer selects draws in (c) | 297 | 348 |
| 0.34 / 0.32 Mt a field, about four fifths on outdoor air | twice the surface in cold air, more fan power, ice | **281** | **345** |

- The wells step also removes a double count (compression). The larger unit was added after the first result.

## Taken out by the check (kept as [tests](tests.csv))

| Published step | Why not | Alone, Iceland / Kenya |
|---|---|---:|
| Duplicate meters, crediting shortfall 0 / 1 / 5 % | no source that meters remove it | 271 / 331 |
| Power at the station's busbar | a cheaper price, no source that it may be bought; today's plant not given it | 280 / 316 |
| Only fields with a site factor up to 1.2 | (c) is for an average site | 282 / 345 |
| Spare cells sized exactly by a pilot (shown with the pilot gate) | no pilot can know ten-year uptake | 262 / 321 |

All together, as the author published them (before all later corrections): $216 and $258.

## Loss and heat: what has been measured

No amino-acid pilot on ambient air and no loss per tonne was found.

- **Loss.** With the pilot's eliminator, drift is at most about 2 kg a tonne for a 1 M salt [D on S]. With the [EPA tower factor](https://www.epa.gov/sites/default/files/2020-10/documents/13.4_wet_cooling_towers.pdf) of 0.02 % it is tens of kg [D]: then (c) is $469. Oxidation comes on top: 3 M glycinate lost 1.7 % of its amine (evaporation included) in a week of air at 55 C [S, [2024 paper](https://www.nature.com/articles/s41467-024-51908-3)], unmeasured at contactor conditions. The 5 kg central value stands; 1 kg looks optimistic.
- **Heat.** See [after the source audit](#after-the-source-audit-2-january-2027): centred on 4.0 MWh, no catalyst.

Glycine: 12,500-15,100 yuan a tonne [S, [quote](https://www.guidechem.com/price/en/56-40-6.html)]. **Glycinate no longer helps:** with sarcosinate (c) is $275 in Iceland, less, and $333 in Kenya, less.

## Budget and gap ([budget.csv](budget.csv))

Iceland's $97.7 gap, by line: equipment 32.6, sorbent and packing 21.0, heat 20.0, upkeep 13.6, electricity 9.5, monitoring and host fee 4.9, storage 1.4, less 5.4 saved on staff. Kenya's $165: electricity 59.2, equipment 35.7, heat 28.6, wells 18.6, upkeep 14.7, sorbent 13.8, monitoring 5.5, less 11.1 on staff.

## Distance to the target

**Iceland is $97 short.** Solvent loss of 1 kg gives $257, heat of 2 MWh $242, both $218: still short. A half-price release plant with 0.5 Mt and no host fee gives $248; 10,000 plants $231. Everything at its central value with no failures gives $171 and $214; every input at its best end $117 and $125. Neither is an expectation.

## Supply: what could really be hosted

Nothing is available at 20 %. At $281 and $345 one unit gives about **215,000 net t a year in Iceland and 201,000 in Kenya**. The Hellisheidi [draft permit](https://ust.is/library/sida/atvinnulif/starfsleyfi-og-eftirlitsskyrslur/Final-Draft%20permit%20Carbfix%20hf-%20storage%20of%20carbon%20dioxide%20at%20Hellishei%c3%b0i-%20revised%20version%20may%202024.pdf) allows 59,000 t a year of air capture, of which 44,000 are named for another company's two plants [S]: **about 9,000 net t a year is open today, at $445**; about 36,000 if the named room could be used, at $328.

With new permits, one unit at each of Iceland's six main stations and Olkaria's three would be about 1.9 million t a year [D]. That is an upper figure: each unit needs about 155 MW of heat, and neither heat nor wells were checked station by station. The six Icelandic stations average 125 MW electric ([list](https://en.wikipedia.org/wiki/Geothermal_power_in_Iceland)). The 30 plants behind (c) need stations elsewhere as well; 100 would match most of the world's 15.4 GW of geothermal power ([2019](https://en.wikipedia.org/wiki/Geothermal_power)).

## What must be shown first

1. Glycinate loss of 5 kg or less over two winters, and release heat of a stripper on air-loaded solution (2.8 MWh would give $263).
2. Drift at the pilot eliminator's level.
3. District water that takes the returned heat all year, at the half of fields assumed to have a network.
4. Wells taking 46 kg/s or more at 35 bar for ten years.
5. A station willing to supply steam.

## Limits

Kenyan power rests on no tariff schedule. Scale, learning and factory price act on the same judged equipment prices. Pilot accuracy and pass marks, outages and wells are judged. If today's plant bought the same factory goods, C0 would be about $847 and $281 would be 33.2 % of it. The study's C0 is the plant as built today, so the headline keeps $919. The permit's well rates are permitted maxima, not tested capacity, and it shows no pressure above 22 bar against the design's 35 bar: a best well of 60 kg/s gives $289, without the 35 bar step $291.

Run `python3 -I iceland4_s20.py` (seed 20261231). Also [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [spread.csv](spread.csv), [inputs.csv](inputs.csv), [sources.csv](sources.csv).

## Independent check (2 January 2027, second AI session)

Reruns were identical; the glycine quote and the pilot's drift figure were confirmed; four of the author's steps were taken out (above). Its figures were later moved by the two passes below.

## After the source audit (2 January 2027)

The [audit](../evidence/verification_s20/findings_c.md) found three figures that meant something else; all three findings are right.

**Heat.** Both thesis figures for glycinate are sensible heat only, from a laboratory membrane rig, and one had a catalyst the design does not buy [S]. Adding the thesis's reaction and vapour terms to the uncatalysed 7.8 GJ already gives 3.25 MWh, so the 2.8 borrowed from sarcosinate is too low. **Carried: 4.0 MWh, range 2.86 to 8.57 [A].**

| Central heat, MWh (current model) | Iceland (c) | Kenya (c) |
|---|---:|---:|
| 2.8 (before the audit) | 263 | 317 |
| 3.1 | 267 | 324 |
| **4.0 (carried)** | **281** | **345** |
| 5.1 | 299 | 370 |

**Permit.** 44,000 of the 59,000 t are named for another company. **Wells.** 46 and 132 kg/s are permitted maxima; direction unknown.

## After the red team (2 January 2027)

A fresh AI session attacked the conclusion. The pilot gate, whose pass marks (10 kg, 4.5 MWh) we assumed, was removed from (c) and its failure chance from (d); with it (c) is now $263 and $322, and with a perfect pilot $245 and $301. A second clogging loss on top of reserve wells was dropped. The baseline stayed.

## Packing correction (2 January 2027)

The [sixth design](../iceland6_s20/README.md) found, and the checker confirmed, that the surface was sized at the incoming air's CO2 content; 1.33 times more is needed. The [first](../iceland_s20/README.md) to [third](../iceland3_s20/README.md) designs carry dated lines; the [fifth](../iceland5_s20/README.md) already counted it.

## After the second red team (2 January 2027)

Another fresh AI session was asked to attack the study's conclusion; its claims were judged against the scripts.

- **Returned heat: partly right.** Release heat was raised from 2.8 to 4.0 MWh while the part that cannot be returned stayed at sarcosinate's 1.44, so all added heat was sold back. It is now scaled alike, 2.06. The thesis split, 2.73, gives $283; it rests on the rig judged a poor guide.
- **Average field: right.** Tower air was Hellisheidi's, the largest station; it is now a 125 MW station's (Olkaria: one of three). Half the Icelandic fields are assumed [A] to have a customer for the returned heat, and half the exchangers are bought.
- **Plant count: partly right.** 100 plants cannot plausibly be hosted. 30 are carried; the conventions ask for the number to be stated, and neither 30 nor 100 is shown to exist.
- **Packing error in the first three designs: right,** about 3-4 % (dated lines there).

| Only this put back | Iceland (c) | Kenya (c) |
|---|---:|---:|
| 100 plants | 268 | 331 |
| 1.44 MWh not returnable | 280 | 345 |
| Largest station's tower air | 273 | 338 |
| A heat customer at every field | 277 | 345 |
| All four (before this pass) | 253 | 324 |

(b), (c), (d) moved from $154, $253, $328 to $171, $281, $339 in Iceland and from $201, $324, $422 to $214, $345, $430 in Kenya. No change lowered the figure except half the exchanger capital.

Run `python3 -I iceland4_s20.py` (seed 20261231); two reruns are identical. The gated figures are in [tests.csv](tests.csv), [spread.csv](spread.csv) and [ledger.csv](ledger.csv).
