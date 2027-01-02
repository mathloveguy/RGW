# Iceland, sixth design: the same plant, with its design variables optimised

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **A paper case.**

**No, optimising the design does not bring it to 20 %. Resting on assumed [A] inputs, the steady-state expected cost falls from $253 to $248 a net tonne in Iceland (27.0 % of today's $919; target $184) and from $324 to $312 in Kenya (34.8 % of $898; target $180).** No input distribution was changed. The [fourth design](../iceland4_s20/README.md) figures include the packing correction found here.

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits or revenue. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`iceland6_s20.py`](iceland6_s20.py), [A] assumed.

| [D] | Iceland | Kenya |
|---|---:|---:|
| Today's cost; 20 % of it [N] | 919; 184 | 898; 180 |
| (a) Floor: physics and commodity prices | 24 (2.6 %) | 32 (3.6 %) |
| (b) Steady, if it works | 157 (17.0 %) | 198 (22.1 %) |
| **(c) Steady-state expected** (80 % range) | **248 (27.0 %)** (196-320) | **312 (34.8 %)** (249-399) |
| (d) Counting the road there, 62 % never | 326 (35.5 %) | 418 (46.5 %) |
| First plant, expected (context) | 816 | 936 |
| Passes on (c) / (d) | no / no | no / no |
| Net tonnes a year, one unit | 230,000 | 216,000 |
| Plants before the stable state | 100 | 100 |

Unit sizes stay at 0.34 and 0.32 Mt, so tonnes and plant counts are the fourth design's. Whether 100 such fields exist was not checked.

## What moved ([optimum.csv](optimum.csv))

| Variable | Iceland | $ gained | Kenya | $ gained |
|---|---|---:|---|---:|
| Share of the air's CO2 taken | 0.45 to 0.47 (tower cells) | 1.2 | 0.45 to 0.47 | 2.2 |
| Air speed in the cells, m/s | outdoor 1.4 to 1.1 | 0.9 | tower 1.4 to 1.0, outdoor 1.1 | 6.0 |
| Spare packed cells | 0 to 10 % | 2.4 | 0 to 10 % | 2.7 |
| Rich-lean exchanger approach, K | 10 | 0 | 10 to 7 | 0.5 |
| **Total** | | **4.4** | | **11.4** |

Unit size, dissolving pressure, stripper temperature, steam recompression and spared machines did not move by $0.50 or more. Gains are taken in this order; another order splits them differently. The same random draws are used for every design, so the Monte Carlo error of a gain is about $0.01, against $0.1 for (c) itself. It does not cover errors in the relations.

## The relations built ([relations.csv](relations.csv), [sweep.csv](sweep.csv))

- **Share taken.** Surface per tonne grows as -ln(1-y)/y, since uptake follows the CO2 left in the air [S, [Holmes and Keith text](https://www.mail-archive.com/geoengineering@googlegroups.com/msg09290.html)]; depth and fan energy grow with it. **Capped at 0.47:** the middle of 44-50 % measured with fresh 1 M potassium sarcosinate in a laboratory contactor [S, [ORNL](https://www.osti.gov/servlets/purl/2376379)]. A peak of up to 75 % is reported for sarcosinate [S, [ORNL abstract](https://www.ornl.gov/publication/effective-air-liquid-contactor-co2-direct-air-capture-using-aqueous-solvents)]. Nothing was found for glycinate, or for any amino acid at the loading a plant runs at.
- **Speed.** Shell cost falls with speed; packing pressure drop is 9.7 Pa a metre at 1.4 m/s and grows with speed to the power 2.05 [S, [Keith 2018](https://www.jefftk.com/keith2018.pdf); read by eye]. The rest of the 100 Pa is duct. The unit's own fans carry all of it; that they leave the station's cooling towers unaffected is [A].
- **Size.** Larger units get cheaper release plant and staff [N]. Against this: fewer plants are built for the same capacity and pipes lengthen [A]. A smaller unit gets no more tower air, returned heat or brine per tonne, since those belong to the field.
- **Pressure.** Fewer wells against more compression. Not above the fourth design's 35 bar; the [draft permit](https://ust.is/library/sida/atvinnulif/starfsleyfi-og-eftirlitsskyrslur/Final-Draft%20permit%20Carbfix%20hf-%20storage%20of%20carbon%20dioxide%20at%20Hellishei%c3%b0i-%20revised%20version%20may%202024.pdf) shows about 22, where (c) is $255 and $325.
- **Exchanger, stripper.** From an [amine study](https://www.mdpi.com/1996-1073/15/2/425) and [MEA tests](https://sites.utexas.edu/rochelle/wp-content/uploads/sites/3310/2015/06/2008-Q3.pdf) [S]; one glycinate point [U].

**Left alone,** because no source ties gain to cost: solvent strength, circulation, loading swing, water per tonne, reserve wells.

## Budget and what is missing ([budget.csv](budget.csv))

| Expected, $ | Allowed, Iceland | Before | Now | Gap | Kenya now | Gap |
|---|---:|---:|---:|---:|---:|---:|
| Equipment and upkeep | 73 | 105 | 104 | 31 | 115 | 43 |
| Solvent and packing | 26 | 43 | 44 | 18 | 39 | 14 |
| Heat | 22 | 34 | 34 | 12 | 49 | 27 |
| Electricity | 15 | 22 | 20 | 5 | 53 | 38 |
| Storage and wells | 24 | 25 | 24 | 0 | 40 | 16 |
| Staff, monitoring, fee | 24 | 23 | 23 | -1 | 17 | -6 |
| **Total** | **184** | **253** | **248** | **64** | **312** | **133** |

## Labelled cases, not expectations ([tests.csv](tests.csv))

| At this design | Iceland | Kenya |
|---|---:|---:|
| Share up to 0.6 allowed, design chosen again | 240 | 302 |
| Share up to 0.745 (a hydroxide design's), chosen again | 235 | 300 |
| Solvent loss 1 kg a tonne | 223 | 287 |
| Release heat 2 MWh a tonne | 218 | 259 |
| Both | 193 (21.0 %) | 234 (26.1 %) |
| Surface as before the packing correction | 238 | 304 |
| After 10,000 units | 213 | 275 |

None brings either place to the target.

## What must be shown first

1. Loss and stripper heat of glycinate on air-loaded solution.
2. Capture share and uptake of loaded glycinate on deep packing, over two winters.
3. Wells taking water at 35 bar for ten years.
4. A station that gives its tower air, sells steam and holds new injection permits. Today's permit is far too small, so nothing is available at this cost now.

All limits of the fourth design stay.

## Independent check (2 January 2027, second AI session)

The author's note carried (c) $222 and $281.

- **Packing relation: right, and now carried in both notes.** The surface came from an uptake per square metre at the incoming air's CO2; with 45 % taken, the average driving force is a quarter lower. Added to the fourth design ($242 to $253, $313 to $324) and here.
- **Share taken: capped at 0.47, not 0.745.** The author's optimum sat on a figure from a hydroxide design.
- **Pressure: capped at 35 bar, not 40,** for the same reason.
- **Smaller units no longer gain resources.** They had each been given a full field's tower air (Iceland) and brine (Kenya). With that removed the size does not move.
- **Confirmed:** same draws for all designs; no input distribution is kinder than the fourth design's; two reruns are identical. The added relations rest on [A] and one-source values.

Run `python3 -I iceland6_s20.py` (seed 20261231, 200,000 draws). Also [air.csv](air.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [spread.csv](spread.csv), [sources.csv](sources.csv).
