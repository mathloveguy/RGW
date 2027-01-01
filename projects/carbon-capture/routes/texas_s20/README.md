# West Texas and the Gulf coast: can a mature air-capture plant cost 20 % of today's?

AI model results from desk work, 2 January 2027; nothing measured by us; nobody contacted; no expert review. A second AI session checked and corrected it ([below](#independent-check-2-january-2027-second-ai-session)).

**No. A mature 5 Mt hydroxide hub is expected at $258 a net tonne at Ector County (42 % of today's $617; target $123) and $266 on the Louisiana coast (43 % of $623; target $125). It misses even if everything works ($186 and $188, 30 %). The miss is plant capital with its upkeep, and it is about twice the target.**

2025 US dollars per net tonne of CO2 from ordinary air, stored 1,000 years or more (class A), capital at 7.5 % a year, no credits or revenue. Every design is a **paper case**. Tags: [S] source read, [D] computed by `texas_s20.py`, [A] judged, [N] sibling note, [U] unverified.

## What is built and measured

One large plant: STRATOS, Ector County, 500,000 t/y design, about $1.8bn estimated construction cost [N [baseline_t3](../baseline_t3/README.md)]. Its delivered cost is not public and the sibling notes found no stored tonne reported. The $617 is what it would cost running as designed; energy, staff and sorbent in it are assumed. Louisiana's $623 is a model. The mature design below assumes an installed plant at $1,120 per yearly tonne, against about $3,600 for STRATOS.

## The budget at 20 %

| $ per net tonne, Ector [D] | Today, as designed | Design, steady expected | Room at 20 % |
|---|---:|---:|---:|
| Plant: capital, upkeep, staff | 538 | 192 | **57** |
| Gas | 13 | 16 | other lines |
| Electricity | 13 | 9 | together |
| Sorbent make-up and water | 22 | 22 | cost |
| Compression, transport, storage | 27 | 17 | $66 |
| Monitoring | 4 | 3 | |
| **Total** | **617** | **258** | **123** |

The plant line carries the whole gap.

## Design

**Stated before computing:** the [gulf_t3](../gulf_t3/README.md) hub (5 Mt a year, one gas kiln and compressor island, shared wells), with a contactor wall in the natural wind instead of fans, half the installed goods bought from Chinese factories, and the liquor piping priced. Electric calcination was to be compared.

**Changed after the first result:** the wind wall was dropped. It costs the same if everything works ($186, once its calm hours are counted; $172 before the check left them out) and more in expectation ($277 against $258): a dearer spread of contactor cost, calm hours and the piping. The carried design keeps fans, a choice made after seeing results. No input was changed.

**Element by element** (Ector, $ per net tonne [D]; [steps.csv](steps.csv)):

| Step | If it works | Steady expected |
|---|---:|---:|
| gulf_t3 hub as checked | 199 | 236 |
| add C0's separate allowance for sorbent make-up and water, plus steady-state risks | 214 | 284 |
| **add factory goods: carried design** | **186** | **258** |
| variant: wind wall with piping, factory goods | 186 | 277 |
| variant: wind wall, electric kiln on wind and solar | 250 | 368 |

- **Make-up and water, a different treatment, not an omission (corrected).** gulf_t3 and [combo_t3](../combo_t3/README.md) show zero on these lines because their upkeep rate, 3.65 % of capital a year, is defined to include them. Today's $617 carries a separate allowance ($22) on top of upkeep. This note follows today's treatment ($8 and $6 per gross tonne central [N [china_t3](../china_t3/README.md)]), which adds $15 if the plant works. Leaving them inside upkeep gives $171 and $235 expected ([check.csv](check.csv)).
- **Electric kiln:** rejected. Gas at Waha costs about $15 a tonne; the electric kiln needs about 1.5 MWh more power at a firm $45 [A].
- **Piping of the wind wall, priced here for the first time:** 38 km of wall needs about 45 m3/s of solution (0.08 mol of CO2 carried per litre, read from [Keith 2018](https://www.jefftk.com/keith2018.pdf), Figure 2 [S, A]), about $470 million of mains [A: $200,000 per inch-diameter-mile, no bid figure found], or about $11-12 a tonne if it works and $18 expected.
- **Bigger hubs, on-site storage:** already in the hub figures; nothing checked supports more than 5 Mt; cheapest storage saves $7.

## Which plant, and what must be shown first

A mature 5 Mt hub after **12-14 doublings of capacity from STRATOS: 3,500-18,000 plants of 0.5 Mt** (18,000 if the site discount is not separate from learning), at an assumed 8 % per doubling. No learning rate has been observed for air capture. Each hub yields about **3.5 Mt net a year** expected; the fleet would be 1.75-9 Gt of nameplate.

To be shown first: STRATOS at design output; installed cost falling along that path; one pellet reactor, kiln and compressor island serving 5 Mt; Chinese-made process equipment accepted and delivered to Texas at the assumed price (chance 0.3 that it is not, counted in the expected figure).

## Results [D]

| $ per net tonne (share of C0) | Ector County | Louisiana coast |
|---|---:|---:|
| Today / 20 % target | 617 / 123 | 623 / 125 |
| (a) floor, every line at its best end | 78 (13 %) | 85 (14 %) |
| (b) steady, if it works | 186 (30 %) | 188 (30 %) |
| **(c) steady expected** | **258 (42 %)** | **266 (43 %)** |
| (c) 10th to 90th percentile of draws | 199-342 | 205-351 |
| (d) with a 0.25 chance learning never arrives | 319 (52 %) | 327 (52 %) |
| First plant, if it works / expected | 522 / 894 | 525 / 914 |
| **Passes (c) / (d)** | **no / no** | **no / no** |

No draw to speak of reaches the target (none on the coast). If today's plant also bought factory goods, C0 would be about $530 and the target $106.

## Steady-state risks

Ector, each measured by switching it off ([risks.csv](risks.csv); they do not add exactly):

| Risk (distributions in the script, mostly [A]) | $ |
|---|---:|
| Mature capital overrunning its central value (0.75-1.66) | 23 |
| Factory price not appearing (0.3) | 12 |
| Spread between sites: capital, prices, output | 11 |
| Monitoring crediting 0-8 % less | 9 |
| Summer heat, storms, storage interruptions | 8 |
| Sorbent and water price tail | 7 |
| 8 % of plants at 60 % output or closing early | 6 |
| A replacement well (0.1) | 1 |

Kiln outages are inside the 80-92 % output range; gas and power swings are inside the price ranges.

## What would make it pass

**One number: the whole installed plant, compressor included, at about $334 per yearly tonne at Ector ($307 in Louisiana), before the factory discount**, with upkeep in proportion ([solve.csv](solve.csv)). The design assumes $1,120 and STRATOS is about $3,600. On the 8 % learning path this is some 29 doublings, which does not exist. So it needs a different plant, not a later copy. Upkeep and staff must fall too: at today's design level they alone ($59) use up the $57 left for the plant. With plant and upkeep free the other lines cost $66 (coast $71), so the target leaves about $57 for them.

## Limits

Risk distributions and failure chances are judgment. No site, grid, water source, pipeline or well was checked; no wind data was read. The electric-kiln variant keeps the air-separation capital, which it might not need; that would not close its $127 gap on (b). Gas is priced at Waha levels; a fleet of 1.75 Gt would burn about 9 EJ a year, and that price was not tested at such demand.

Files: `results.csv`, `ratios.csv`, `steps.csv`, `lines.csv`, `budget.csv`, `risks.csv`, `solve.csv`, `sensitivity.csv`, `piping.csv`, `maturity.csv`, `check.csv`, `ledger.csv`, `sources.csv`. Run `python3 -I texas_s20.py` from this folder beside the sibling notes (seed 20261231).

## Independent check (2 January 2027, second AI session)

**Confirmed.** Reruns byte-identical before and after the corrections. No pass at either place, on any reading. Carry (b) $186 / $188, (c) $258 / $266, (d) $319 / $327. The $334 and $307 recompute from the lines: ($123 - $66) / $192 = 0.298 of $1,120.

**Corrected: the finding against gulf_t3 and combo_t3.** They did not omit make-up and water. gulf_t3's inputs and [passive_e20](../passive_e20/README.md)'s reference plant place both inside upkeep, and [Keith 2018](https://www.jefftk.com/keith2018.pdf) says its operating cost includes water, labor and make-up chemicals [S]. Their published figures stand on that basis. What differs is that C0 adds a separate allowance. With it ([check.csv](check.csv)):

| Percent of C0, if it works / expected | As published | With C0's allowance |
|---|---:|---:|
| gulf_t3, Permian | 32 / 38 | 35 / 42 ($214 / $258) |
| gulf_t3, coast | 33 / 39 | 35 / 42 ($216 / $263) |
| combo_t3, Texas | 24 / 33 | 26 / 36 ($161 / $225) |

**Corrected: the wind wall.** Its (b) used fan-plant output although this note's own central output for the wall is 0.90 of that (coast 0.80). Permian $172 -> $186, coast $175 -> $205; electric variant $236 -> $250, coast $234 -> $265. (c) already had it. The piping price rests on no document: $200,000 per inch-mile is a judgment.

**Is (c) honest?** Two items lean toward the road rather than the steady state: the 0.3 chance that factory goods do not appear (also listed as something to show first) and the long upper tail of mature capital. Without the first, (c) is $246 (40 %); without both, $224 (36 %); with make-up and water inside upkeep as well, $201 (33 %). Output is also cut several times (range, heat, storms, storage, 8 % weak plants), to about 0.71 net of nameplate, which is cautious. In the other direction, cheap Waha gas and full factory discount on upkeep, including US labor, are kind. All the distributions are judgment, so 33-42 % is the honest spread; none is near 20 %.

**(d)** is new here, not gulf_t3's method: gulf_t3's $236 assumed learning succeeds. It gives 0.25 weight to a plant at first-plant capital.

**Pass condition.** If make-up and water sit inside upkeep, the plant may cost $465 per yearly tonne ($426 on the coast) instead of $334 ($307): still under half the design.

**Why 30 % here and 32 % in gulf_t3:** the allowance adds $15, factory goods take off $28.
