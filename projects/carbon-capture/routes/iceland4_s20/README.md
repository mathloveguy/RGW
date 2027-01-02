# Fourth Icelandic design: risks met by design choices. Is it at 20 %?

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **A paper case.**

**No. Resting on assumed [A] inputs, above all a release heat of 4 MWh a tonne judged from one laboratory source and a solvent loss no page gives, the steady-state expected cost is $253 a net tonne in Iceland (27.5 % of today's $919; target $184) and $324 in the Kenyan Rift (36.0 % of $898; target $180).** The [third design](../iceland3_s20/README.md) stood at $264 and $321. This note first carried $227 and $294, then ([red team](#after-the-red-team-2-january-2027)) $242 and $313, before the [packing correction](#packing-correction-2-january-2027).

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits or revenue. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`iceland4_s20.py`](iceland4_s20.py), [A] judged.

| [D] | Iceland | Kenya |
|---|---:|---:|
| Today's cost C0; 20 % of it [N] | 919; 184 | 898; 180 |
| (a) Floor: physics and commodity prices | 24 (2.6 %) | 32 (3.6 %) |
| (b) Steady, if it works | 154 (16.8 %) | 201 (22.4 %) |
| **(c) Steady-state expected** (80 % range) | **253 (27.5 %)** (198-329) | **324 (36.0 %)** (257-415) |
| (d) Counting the road there | 328 (35.7 %) | 422 (47.0 %) |
| First plant, expected (context) | 784 | 888 |
| Passes on (c) / (d) | no / no | no / no |

**Which plant:** after 100 plants of about 0.3 Mt. Most would stand elsewhere; whether 100 such fields exist was not checked. The [Texas design](../texas_s20/README.md) counts 3,500-18,000 plants from a different starting plant, so the two counts are not alike; with 1,000 or 10,000 plants this one gives $233 or $218 in Iceland, $303 or $287 in Kenya.

**(d)** takes a 62 % chance that this state is never reached [A, N], and $100 million for a pilot.

## The design ([design_first.txt](design_first.txt), [steps.csv](steps.csv))

Solvent on packing in the stations' tower air and in outdoor cells; release on geothermal heat; CO2 dissolved in water and put into basalt. Drift eliminators of the grade measured on a KOH pilot (under 0.6 mg per cubic metre of outflow [S, [Keith 2018](https://www.jefftk.com/keith2018.pdf)]).

| Step, in order | Cost charged [A] | Iceland (c) | Kenya (c) |
|---|---|---:|---:|
| Third design, with the packing correction (published $264, $321) | | 272 | 333 |
| Potassium glycinate at $2.1 a kg for sarcosinate at $4 | loss 1.5 / 5 / 25 kg instead of 1 / 4 / 20; heat 2.9 / 4 / 8.6 MWh instead of 2 / 2.8 / 6; 20 % more surface; reclaimer | 281 | 346 |
| Spared pumps, exchangers, compressor | release and compressor +15 % | 281 | 346 |
| Iceland: boiled-off steam warms district water. Kenya: reinjected brine first | $15 per yearly tonne; returned heat worth 40-100 % of steam | 268 | 328 |
| Dissolve at 35 bar, not 21: fewer wells, half as many again in reserve | dearer compressor | 259 | 323 |
| Technology pilot | $100 million in (d); no longer selects draws in (c) | 259 | 323 |
| 0.34 / 0.32 Mt a field, part on outdoor air | twice the surface in cold air, more fan power, ice | **253** | **324** |

- The wells step also removes a double count (compression). The larger unit was added after the first result; in Kenya it now earns nothing.

## Taken out by the check (kept as [tests](tests.csv))

| Published step | Why not | Alone, Iceland / Kenya |
|---|---|---:|
| Duplicate meters, crediting shortfall 0 / 1 / 5 % | no source that meters remove it | 243 / 311 |
| Power at the station's busbar | a cheaper price, no source that it may be bought; today's plant not given it | 251 / 299 |
| Only fields with a site factor up to 1.2 | (c) is for an average site | 253 / 324 |
| Spare cells sized exactly by a pilot (shown with the pilot gate) | no pilot can know ten-year uptake | 234 / 300 |

All together, as published (before the packing correction): $216 and $258. Spared machines earn nothing in (c).

## Loss and heat: what has been measured

No amino-acid pilot on ambient air and no loss per tonne was found.

- **Loss.** With the pilot's eliminator, drift is at most about 2 kg a tonne for a 1 M salt [D on S]. With the [EPA tower factor](https://www.epa.gov/sites/default/files/2020-10/documents/13.4_wet_cooling_towers.pdf) of 0.02 % it is tens of kg [D]: then (c) is $440. Oxidation comes on top: 3 M glycinate lost 1.7 % of its amine (evaporation included) in a week of air at 55 C [S, [2024 paper](https://www.nature.com/articles/s41467-024-51908-3)], unmeasured at contactor conditions. The 5 kg central value stands; 1 kg looks optimistic.
- **Heat.** See [after the source audit](#after-the-source-audit-2-january-2027): centred on 4.0 MWh, no catalyst.

Glycine: 12,500-15,100 yuan a tonne [S, [quote](https://www.guidechem.com/price/en/56-40-6.html)]. **Glycinate no longer helps:** with sarcosinate (c) is $252 in Iceland, about the same, and $314 in Kenya, less.

## Budget and gap ([budget.csv](budget.csv))

Iceland's $68.8 gap, by line: equipment 21.9, sorbent and packing 17.6, heat 11.7, upkeep 9.7, electricity 7.2, monitoring and host fee 4.9, storage 1.2, less 5.5 saved on staff. Kenya's $144: electricity 48.9, equipment 28.6, heat 28.3, wells 18.3, sorbent 13.5, upkeep 12.1, monitoring 5.4, less 11.1 on staff.

## Distance to the target

**Iceland is $69 short.** Solvent loss of 1 kg gives $228, heat of 2 MWh $222, both $197: still short. A half-price release plant with 0.5 Mt and no host fee gives $225; 10,000 plants $218. Everything at its central value with no failures gives $154 and $201; every input at its best end $103 and $116. Neither is an expectation.

## Supply

Nothing is available at 20 %. At $253 and $324 one unit gives **217,000 net t a year in Iceland and 202,000 in Kenya**, only with new permits and 330-390 kg/s of water [D]. The Hellisheidi [draft permit](https://ust.is/library/sida/atvinnulif/starfsleyfi-og-eftirlitsskyrslur/Final-Draft%20permit%20Carbfix%20hf-%20storage%20of%20carbon%20dioxide%20at%20Hellishei%c3%b0i-%20revised%20version%20may%202024.pdf) allows 59,000 t a year of air capture, of which 44,000 are named for Climeworks' two plants [S]. **A unit in the remaining 15,000 t costs $412** (about 9,000 net t); one using all 59,000, if the Climeworks allocation could be used, $303.

## What must be shown first

1. Glycinate loss of 5 kg or less over two winters, and release heat of a stripper on air-loaded solution (2.8 MWh would give $238).
2. Drift at the pilot eliminator's level.
3. District water that takes the returned heat all year.
4. Wells taking 46 kg/s or more at 35 bar for ten years.
5. A station willing to supply steam.

## Limits

Kenyan power rests on no tariff schedule. Scale, learning and factory price act on the same judged equipment prices. Pilot accuracy and pass marks, outages and wells are judged. If today's plant bought the same factory goods, C0 would be about $847 and $253 would be 29.9 % of it. The study's C0 is the plant as built today, so the headline keeps $919. The permit's well rates are permitted maxima, not tested capacity, and it shows no pressure above 22 bar against the design's 35 bar: a best well of 60 kg/s gives $260, without the 35 bar step $262.

**Changed after the author's first result** ($211, $264): larger unit, pilot-sized spare cells, station power (lower cost); dearer compressor, less for returned heat, pilot cost (higher); giving $201 and $235.

Run `python3 -I iceland4_s20.py` (seed 20261231). Also [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [spread.csv](spread.csv), [inputs.csv](inputs.csv), [sources.csv](sources.csv).

## Independent check (2 January 2027, second AI session)

Reruns were identical; the glycine quote and the pilot's drift figure were confirmed; four of the author's steps were taken out (above). Its figures were later moved by the two passes below.

## After the source audit (2 January 2027)

The [audit](../evidence/verification_s20/findings_c.md) found three figures that meant something else; all three findings are right.

**Heat.** Both thesis figures are for 3 M glycinate in a laboratory membrane vacuum rig and are **sensible heat only**, worked out from that rig's CO2 flux [S]. Chapter 5's 11.2 GJ is with 6 wt% catalyst and 90 % heat recovery assumed; without catalyst it implies about 18 GJ. Chapter 6 gives 7.8 GJ without catalyst. That spread shows how poor a guide the rig is to a stripping column. But adding the thesis's own reaction and water-vapour terms (2.0 and 1.9 GJ, taken from another solvent, with a heat pump the design does not buy) to 7.8 GJ already gives 3.25 MWh. So the 2.8 borrowed from sarcosinate is too low. **Carried: 4.0 MWh, range 2.86 to 8.57 [A].** The design buys no catalyst: its price and life on air are unknown.

| Central heat, MWh (current model) | Iceland (c) | Kenya (c) |
|---|---:|---:|
| 2.8 (before the audit) | 238 | 297 |
| 3.1 | 242 | 304 |
| **4.0 (carried)** | **253** | **324** |
| 5.1 | 266 | 348 |

**Permit.** 44,000 of the 59,000 t are named for another company. **Wells.** 46 and 132 kg/s are permitted maxima; direction unknown.

## After the red team (2 January 2027)

A fresh AI session was asked to attack the study's conclusion; its claims were judged against the script. No figure passes, before or after.

- **Pilot gate: removed from (c).** It kept only draws with loss at most 10 kg and heat 4.5 MWh (19 % of them), pass marks we assumed, and no other note does this. A tighter mark would lower (c) further. This raises (c); with the gate it is $236 and $302 (current model).
- **Misread pilots.** The objection to the gate as built is fair: a plant after 100 others would know its loss and heat. Without the gate the question lapses; a gate with a perfect pilot gives $221 and $282.
- **Clogging: counted once.** Reserve wells are bought and output was also cut 5 %. The cut is dropped; re-drilling is still paid. Lowers (c) by about $2.
- **Plant count:** kept at 100, as in the earlier Icelandic notes; larger counts are shown above.
- **Baseline:** kept; the equal-goods reading is under Limits.
- **(d)** fell from $357 and $460 to $324 and $418 then: the gate's assumed failure chance is no longer added to the 62 %. With it, (d) is now $358 and $461.

## Packing correction (2 January 2027)

The [sixth design](../iceland6_s20/README.md) found, and the checker confirms from the script, that the wet surface was sized from an uptake per square metre at the CO2 content of the incoming air. Taking 45 % of it on the way through lowers the average driving force by a quarter, so 1.33 times the surface is needed. Now charged: packing and its replacement, solvent on it, its depth's fan energy and fan capital. (b), (c), (d) moved from $147, $242, $324 to $154, $253, $328 in Iceland and from $194, $313, $418 to $201, $324, $422 in Kenya. The [first](../iceland_s20/README.md) to [third](../iceland3_s20/README.md) designs size their surface the same way and were not re-run. The [fifth](../iceland5_s20/README.md) already counts it.

Run `python3 -I iceland4_s20.py` (seed 20261231); two reruns are identical. The gated figures are in [tests.csv](tests.csv), [spread.csv](spread.csv) and [ledger.csv](ledger.csv).
