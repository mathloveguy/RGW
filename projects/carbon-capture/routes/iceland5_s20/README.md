# Fifth Icelandic design: cheap carbonate and an enzyme instead of an amino acid

> **Later finding (2 January 2027), re-run:** the corrections made to the [fourth design](../iceland4_s20/README.md) by its second red team are now in this note, and the text and tables were updated to the re-run. Design D in Iceland, figure (c), moved from $314 to $346 and in Kenya from $1,020 to $1,070; (b) in Iceland moved from $177, under the $184 target, to $195, above it. The verdict, a miss, stands. [Old and new figures](#after-the-second-red-team-2-january-2027).

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **A paper case.**

**It misses. Resting on derived [D] and assumed [A] inputs, the best version costs $346 a net tonne expected in the stable state in Iceland (37.6 % of today's $919; target $184) and $1,070 in the Kenyan Rift (120 % of $898; target $180).** The amino-acid design it was meant to beat ([iceland4_s20](../iceland4_s20/README.md)) stands at $281 and $345; the closest machine is its optimised form, [iceland6_s20](../iceland6_s20/README.md), at $277 (30.1 %). Steam rules out the design as first assigned; in the better variant, steam-handling plant and extra wet surface both keep it above target.

An enzyme may make potassium carbonate nearly as fast as an amino acid (a patent's figure). But carbonate loaded from air holds so little CO2 pressure that boiling it out at 50 °C takes at least 50 to 110 molecules of steam for each CO2.

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits or revenue. Tags: [M] measured in the field, [S] page opened, [D] computed by [`iceland5_s20.py`](iceland5_s20.py), [A] assumed, [N] sibling note.

| [D] | C, Iceland | D, Iceland | C, Kenya | D, Kenya |
|---|---:|---:|---:|---:|
| (a) Floor of the family [N] | 24 | 24 (2.6 %) | 32 | 32 (3.6 %) |
| (b) Steady, if it works | 835 (91 %) | 195 (21.2 %) | 2,040 (227 %) | 612 (68 %) |
| **(c) Steady-state expected** | **1,580 (172 %)** | **346 (37.6 %)** | **4,250 (474 %)** | **1,070 (120 %)** |
| (c), 80 % range | 1,080-2,250 | 265-460 | 2,720-6,790 | 784-1,500 |
| (d) Counting the road there | 838 (91 %) | 365 (39.7 %) | 1,930 (215 %) | 712 (79 %) |
| First plant, expected | 3,630 | 1,040 | 8,950 | 2,500 |
| Passes on (c) / (d) | no / no | no / no | no / no | no / no |
| Net tonnes a year, one unit | none | 74,500 | none | 33,000 |

Stable state: after 30 plants. (d) takes a 62 % chance that it is never reached, so it can fall below (c) where the fallback is cheaper. (c) averages all draws; with the pilot gate (a reading, not carried) D is $338 and $1,030.

## The designs ([design_first.txt](design_first.txt))

Both use 20 % potassium carbonate with carbonic anhydrase fixed on the packing, away from the hot end. Storage, output, prices, learning and risks come from iceland4_s20.

- **C, as assigned:** loaded in the towers' warm exhaust, boiled at 50 °C under vacuum on brine or turbine steam.
- **D, chosen after a hand check of C's steam need:** loaded in cold outdoor air, boiled at 26 °C (Kenya 33 °C) with the station's rejected condenser heat. The turbine loses some power; no heat is bought.

## 1. Speed: on a patent figure, the promoter closes the gap ([rate.csv](rate.csv))

A [patent](https://patents.google.com/patent/US8871008B2/en) gives CO2 uptake into plain carbonate at pH 11 as 0.06 mm/s, 1.15 with 1 g of enzyme a litre and 1.51 with 2 g; glycine without enzyme 1.63 [S]. So plain carbonate is 27 times slower than glycine, and the enzyme cuts that to 1.4. The patent states no apparatus, gas strength, temperature or loading for these figures, uses 0.5 M carbonate against 1.7 M here, and its pH series falls to 0.32. At a lower enzyme dose, DOE tests found carbonate 4-9 times slower than fresh MEA [S, [report](https://www.osti.gov/servlets/purl/1083750), PDF page 80].

At 45 % capture, D needs 139 m2 of wet surface per yearly tonne against 79 for the amino acid [D]; both count the fall in driving force as the air is depleted (here through the log-mean difference). Without the enzyme (c) is $2,060.

## 2. Capacity: 3 kg of CO2 per cubic metre

At 50 °C and 10 % conversion, 20 % carbonate holds 0.023 psia of CO2 [S, same report, figure 2-4, read by eye]. With its heat of absorption of 27 kJ/mol [S, [Novozymes report](https://www.osti.gov/servlets/purl/1222645), PDF page 172], air can convert only **8 % of the carbonate at 25 °C and 12 % at 5 °C** [D]; flue gas reaches 67 % [S]. Check: the formula gives 0.041 psia at 70 °C, the report measured about 0.038. Each tonne then moves about 290-460 m3 of solution [D].

## 3. Heat ([steam_limit.csv](steam_limit.csv))

Least steam is water pressure divided by CO2 pressure over the loaded solution:

| Loaded at / boiled at | Steam per CO2, least | Heat, least, MWh/t |
|---|---:|---:|
| 25 °C / 50 °C | 112 | 31 |
| 25 °C / 100 °C | 244 | 67 |
| 5 °C / 50 °C | 51 | 14 |
| 5 °C / 30 °C | 34 | 9 |

CO2 needs 27 kJ/mol to leave and water about 43, so heating raises water pressure faster. No promoter changes this limit. For flue gas the DOE design needs only about 3.

With margins C needs 52 MWh a tonne in Iceland and 77 in Kenya, D 20 and 36 [D]; iceland4_s20 carries 4. The station is an average one (528 and 542 MW in its condensers) [A]. C's small tower-air unit would take 414 and 641 MW of hotter heat than those condensers give, and turbine steam would stop most of the station, so C is given no tonnes [A]. D uses at most half the condenser heat, which sets its unit at 0.118 and 0.066 Mt a year.

## 4. Enzyme

Free enzyme lost 15 % in six months at 40 °C; fixing it gave up to three times the stability [S, DOE report]; price $120-1,920 a kg [S]. Used here: 0.3 g per m2, 1.5 years, $350 [A]. It costs $36 of D's (c); no figure for life outdoors was found.

## 5. Which lines fall and rise ([budget.csv](budget.csv), (c))

| Line | Allowed | iceland4, Iceland | D, Iceland | iceland4, Kenya | D, Kenya |
|---|---:|---:|---:|---:|---:|
| Equipment and upkeep | 73 | 120 | 146 | 122 | 283 |
| Sorbent, enzyme, packing | 26 | 47 | 69 | 39 | 144 |
| Electricity | 15 | 24 | 54 | 74 | 295 |
| Heat | 22 | 42 | 17 | 50 | 264 |
| Staff, storage, monitoring | 48 | 49 | 61 | 60 | 88 |
| **Total** | **184** | **281** | **346** | **345** | **1,070** |

In Iceland only heat falls. Enzyme and extra packing cost more than the amino acid saved.

## Could it be rescued? ([tests.csv](tests.csv))

Iceland, D: as fast as glycine $301; ten times faster $250; enzyme free and everlasting $310; condensers, vacuum column and pumps free $274; those, heat and enzyme all free $222. **Each still misses.** Every new input at its best end, with no failures, gives $141; (b) at $195 is now above the target. Neither is an expectation.

**What this says about solvents.** With steam stripping from air, the solution should hold CO2 with clearly more than water's 43 kJ/mol, as amino acids do. Carbonate would need release without steam, such as electricity; not priced here.

## What must be shown first

Enzyme on packing holding 1.15 mm/s for 1.5 years outdoors; a vacuum column passing 1.2 million m3 of steam a tonne at about 3 kPa; a station that lets its condensers be rebuilt; new injection permits.

## Limits

The equilibrium point was read off a log chart and carried to 5-25 °C with one heat value; a 20-25 % error moves (c) by $2 at most. Column size, turbine loss, pump prices and temperatures are assumed. Fan power is scaled with surface from the uncorrected 59 m2, which if anything overstates it (with no scaling, D is $331 in Iceland and $896 in Kenya; referred to the corrected 79 m2, $340 and $1,020). Condenser prices come from [NETL](https://www.netl.doe.gov/projects/files/CostandPerformanceBaselineforFossilEnergyPlantsVolume1aBitCoalPCandNaturalGastoElectRev3_070615.pdf) [D on S].

**Changed after the first result** (D $295 and $968; C $1,410 and $3,720): a scaling error had made the vacuum pumps almost free. Corrected, D rose to $306 and $981. Tests were added. Nothing was eased. The red-team corrections below came later.

Run `python3 -I iceland5_s20.py` (seed 20261231, 200,000 draws, about two minutes). Other tables are beside it.

## Independent check

A second AI session, 2 January 2027; no expert review. Two reruns reproduced every generated table.

- **Equilibrium holds.** Pure-water constants from a [NOAA page](https://www.ncei.noaa.gov/access/ocean-carbon-data-system/oceans/glodap/cther.html) (salinity 0 and 35; Henry constant [A]) give about 5-10 % conversion at 25 and 5 °C. Minimum steam: 95-210 for 25/50 °C (above: 112), 41-80 for 5/50 (51), 30-31 for 5/30 (34). The DOE chart does show 0.023 psia.
- **No better steam point found.** D boils near its cold limit. At 1.0 or 3.0 M: $317 or $311 (labelled cases, water activity held). Another sweep gas would need separating, at far larger volume.
- **Corrected: "steam, not speed".** Labelled cases, Iceland D: no steam cost at all (no condensers, column, vacuum pumps or their power; heat free) $217, still a miss; ten times faster uptake $221; both $126. Heat itself is only $17 of D's (c).
- **Rate:** a patent's stated value with no test conditions; its use here is an assumption [A].
- **Pump correction:** nearly free pumps give about $304; the fix raised cost, as recorded.

The route is closed as designed. It would reopen on a measured release of CO2 from about 10 %-converted carbonate without steam, at little energy, together with much faster or much cheaper wet surface; either alone misses.

*Correction, 2 January 2027 (after the second red team):* the dollar figures in this section are the earlier ones. The same labelled cases now give, for Iceland D: strength 1.0 or 3.0 M, $350 or $343; no steam cost, $240; ten times faster, $250; both, $146 (under the target: a labelled case, not an expectation); nearly free pumps, $335. Kenya D: no steam cost $551, both $238.

*Second check, 2 January 2027:* another AI session, with no expert review, re-derived the three input changes below and reproduced every table; no cost figure changed, and the Kenyan effect of the fan-energy scaling, left out before, was added to the text.

## After the red team (2 January 2027)

The corrections made to iceland4_s20 are applied here, so both notes are computed alike. The pilot gate, whose pass marks we assumed, is removed from (c), and its failure chance from (d). The 5 % output cut for clogging is dropped, as reserve wells and re-drilling are already paid. D's (c) moved from $306 to $314 in Iceland and $981 to $1,020 in Kenya; (b) did not move. The labelled cases barely moved. The miss holds.

## After the second red team (2 January 2027)

This section first read "not re-run". The [fourth design](../iceland4_s20/README.md) was corrected again and this note has now been re-run. Importing its script changed only the comparison columns and the listed inputs: this note set its own plant count, tower-air unit and station heat. These were changed after the results above (post hoc; each raises cost):

| Input | Old | New | Why |
|---|---|---|---|
| Plants before the stable state | 100 | 30 | 100 cannot plausibly be hosted |
| Tower-air unit of design C, Iceland / Kenya, Mt/y | 0.17 / 0.22 | 0.070 / 0.073 | an average station, not the largest |
| Condenser heat per station, Iceland / Kenya, MW | 1,280 / 1,630 | 528 / 542 | the same rule; this note's own counterpart of the tower air |

The station rule for condenser heat is our extension [A]. The search for D's operating point was repeated; Kenya's approach to equilibrium moved from 0.85 to 0.9. Not applied: the heat customer and the unreturnable heat (2.06 MWh), because neither design returns heat. The packing correction was already counted. Fan energy is still scaled from the uncorrected 59 m2, which may overstate (c) by about $6 in Iceland and $57 in Kenya ([Limits](#limits)).

| Design, place | (b) old to new | (c) old to new | (d) old to new |
|---|---:|---:|---:|
| D, Iceland ($919; target $184) | 177 (19.2 %) to 195 (21.2 %) | 314 (34.1 %) to 346 (37.6 %) | 351 (38.2 %) to 365 (39.7 %) |
| D, Kenya ($898; target $180) | 584 (65 %) to 612 (68 %) | 1,020 (114 %) to 1,070 (120 %) | 690 (77 %) to 712 (79 %) |
| C, Iceland | 792 (86 %) to 835 (91 %) | 1,500 (163 %) to 1,580 (172 %) | 805 (88 %) to 838 (91 %) |
| C, Kenya | 1,970 (220 %) to 2,040 (227 %) | 4,100 (457 %) to 4,250 (474 %) | 1,870 (208 %) to 1,930 (215 %) |

For D's (c), putting back only 100 plants gives $328 and $1,040, only the largest station $332 and $1,060, and both return the old $314 and $1,020 ([tests.csv](tests.csv)). A unit of D now gives 74,500 t a year in Iceland and 33,000 in Kenya (before: 181,000 and 87,800).

**Verdict: still a clear miss, on (c) and (d), in both places and both designs.**
