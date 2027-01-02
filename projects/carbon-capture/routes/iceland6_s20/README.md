# Iceland, sixth design: the same plant, with its design variables optimised

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **A paper case.**

**No, optimising the design does not bring it to 20 %. Resting on assumed [A] inputs, the steady-state expected cost falls from $281 to $277 a net tonne in Iceland (30.1 % of today's $919; target $184) and from $345 to $333 in Kenya (37.1 % of $898; target $180).** No input distribution was changed. Before [the second red team](#after-the-second-red-team-2-january-2027) this note said $248 and $312.

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits or revenue. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`iceland6_s20.py`](iceland6_s20.py), [A] assumed.

| [D] | Iceland | Kenya |
|---|---:|---:|
| Today's cost; 20 % of it [N] | 919; 184 | 898; 180 |
| (a) Floor: physics and commodity prices | 24 (2.6 %) | 32 (3.6 %) |
| (b) Steady, if it works | 174 (18.9 %) | 207 (23.0 %) |
| **(c) Steady-state expected** (80 % range) | **277 (30.1 %)** (220-356) | **333 (37.1 %)** (266-426) |
| (d) Counting the road there, 62 % never | 338 (36.8 %) | 426 (47.4 %) |
| First plant, expected (context) | 840 | 894 |
| Passes on (c) / (d) | no / no | no / no |
| Net tonnes a year, one unit | 228,000 | 205,000 |
| Plants before the stable state | 30 | 30 |

Unit sizes stay at 0.34 and 0.32 Mt. One unit at each of Iceland's six main stations and Olkaria's three would be about 2 million t a year with new permits, an upper figure (heat and wells not checked); today's permit leaves about 9,000 net t. See the [fourth design](../iceland4_s20/README.md).

## What moved ([optimum.csv](optimum.csv))

| Variable | Iceland | $ gained | Kenya | $ gained |
|---|---|---:|---|---:|
| Share of the air's CO2 taken | 0.45 to 0.47 | 0.9 | 0.45 to 0.47 | 2.4 |
| Air speed in the cells, m/s | outdoor 1.4 to 1.2 | 1.5 | 1.4 to 1.1 | 4.7 |
| Spare packed cells | 0 to 10 % | 2.1 | 0 to 10 % | 2.7 |
| Stripper temperature, C | 110 | 0 | 110 to 100 | 0.8 |
| Spared machines | kept | 0 | dropped | 0.6 |
| **Total** | | **4.5** | | **11.3** |

Unit size, dissolving pressure, exchanger approach and steam recompression did not move. No unit larger than the fourth design's was allowed: nothing shows that an average field can heat one. Gains are taken in this order. The same random draws serve every design, so the Monte Carlo error of a gain is about $0.03, against $0.1 for (c) itself.

## The relations built ([relations.csv](relations.csv), [sweep.csv](sweep.csv))

- **Share taken.** Surface per tonne grows as -ln(1-y)/y, since uptake follows the CO2 left in the air [S, [Holmes and Keith text](https://www.mail-archive.com/geoengineering@googlegroups.com/msg09290.html)]; depth and fan energy grow with it. **Capped at 0.47:** the middle of 44-50 % measured with fresh 1 M potassium sarcosinate in a laboratory contactor [S, [ORNL](https://www.osti.gov/servlets/purl/2376379)]. A peak of up to 75 % is reported for sarcosinate [S, [ORNL abstract](https://www.ornl.gov/publication/effective-air-liquid-contactor-co2-direct-air-capture-using-aqueous-solvents)]. Nothing was found for glycinate, or for any amino acid at the loading a plant runs at.
- **Speed.** Shell cost falls with speed; packing pressure drop is 9.7 Pa a metre at 1.4 m/s and grows with speed to the power 2.05 [S, [Keith 2018](https://www.jefftk.com/keith2018.pdf); read by eye]. The rest of the 100 Pa is duct. The unit's own fans carry all of it; that they leave the station's cooling towers unaffected is [A].
- **Size.** Larger units get cheaper release plant and staff [N]. Against this: fewer plants are built for the same capacity and pipes lengthen [A]. A smaller unit gets no more tower air, returned heat or brine per tonne, since those belong to the field.
- **Pressure.** Fewer wells against more compression. Not above the fourth design's 35 bar; the [draft permit](https://ust.is/library/sida/atvinnulif/starfsleyfi-og-eftirlitsskyrslur/Final-Draft%20permit%20Carbfix%20hf-%20storage%20of%20carbon%20dioxide%20at%20Hellishei%c3%b0i-%20revised%20version%20may%202024.pdf) shows about 22, where (c) is $284 and $347.
- **Exchanger, stripper.** From an [amine study](https://www.mdpi.com/1996-1073/15/2/425) and [MEA tests](https://sites.utexas.edu/rochelle/wp-content/uploads/sites/3310/2015/06/2008-Q3.pdf) [S]; one glycinate point [U].

**Left alone,** because no source ties gain to cost: solvent strength, circulation, loading swing, water per tonne, reserve wells.

## Budget and what is missing ([budget.csv](budget.csv))

| Expected, $ | Allowed, Iceland | Before | Now | Gap | Kenya now | Gap |
|---|---:|---:|---:|---:|---:|---:|
| Equipment and upkeep | 73 | 120 | 119 | 45 | 124 | 52 |
| Solvent and packing | 26 | 47 | 48 | 22 | 39 | 14 |
| Heat | 22 | 42 | 42 | 20 | 48 | 26 |
| Electricity | 15 | 24 | 21 | 7 | 64 | 50 |
| Storage and wells | 24 | 25 | 24 | 0 | 41 | 18 |
| Staff, monitoring, fee | 24 | 23 | 23 | -1 | 18 | -6 |
| **Total** | **184** | **281** | **277** | **93** | **333** | **154** |

## Labelled cases, not expectations ([tests.csv](tests.csv))

| At this design | Iceland | Kenya |
|---|---:|---:|
| Share up to 0.6 allowed, design chosen again | 273 | 321 |
| Share up to 0.745 (a hydroxide design's), chosen again | 270 | 317 |
| Solvent loss 1 kg a tonne | 252 | 308 |
| Release heat 2 MWh a tonne | 239 | 277 |
| Both | 214 (23.3 %) | 252 (28.1 %) |
| Surface as before the packing correction | 264 | 324 |
| After 10,000 units | 227 | 282 |

None brings either place to the target.

## What must be shown first

1. Loss and stripper heat of glycinate on air-loaded solution.
2. Capture share and uptake of loaded glycinate on deep packing, over two winters.
3. Wells taking water at 35 bar for ten years.
4. A station that gives its tower air, sells steam and holds new injection permits. Today's permit is far too small, so nothing is available at this cost now.

All limits of the fourth design stay.

## Independent check (2 January 2027, second AI session)

The author's note carried (c) $222 and $281.

- **Packing relation: right, and now carried in both notes.** The surface came from an uptake per square metre at the incoming air's CO2; with 45 % taken, the average driving force is a quarter lower. Added to the fourth design ($242 to $253, $313 to $324 then) and here.
- **The figures in this section are from before the second red team.**
- **Share taken: capped at 0.47, not 0.745.** The author's optimum sat on a figure from a hydroxide design.
- **Pressure: capped at 35 bar, not 40,** for the same reason.
- **Smaller units no longer gain resources.** They had each been given a full field's tower air (Iceland) and brine (Kenya). With that removed the size does not move.
- **Confirmed:** same draws for all designs; no input distribution is kinder than the fourth design's; two reruns are identical. The added relations rest on [A] and one-source values.

## After the second red team (2 January 2027)

A fresh AI session attacked the study's conclusion; its claims were judged against the scripts, as set out in the [fourth design](../iceland4_s20/README.md#after-the-second-red-team-2-january-2027). Applied there and so here: the returned heat (partly right), tower air and heat customer of an average field (right), 30 plants instead of 100 (partly right). The optimiser then chose a 1 Mt unit, which nothing shows an average field can heat; sizes above the fourth design's are now barred. (b), (c), (d) moved from $157, $248, $326 to $174, $277, $338 in Iceland and from $198, $312, $418 to $207, $333, $426 in Kenya. Two reruns are identical.

Run `python3 -I iceland6_s20.py` (seed 20261231, 200,000 draws). Also [air.csv](air.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [spread.csv](spread.csv), [sources.csv](sources.csv).
