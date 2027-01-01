# The unpriced cells with low floors, priced in expectation

> **Later findings (1 January 2027):** U09, earlier savanna burning, was re-examined on gain and need and is now expected at about $46, not $37, paper case ([fire evidence note](../fire_evidence_e20/README.md)).

**These are AI model results from desk work. Nothing was measured by us, nobody was contacted, and no expert has reviewed this.**

**Result.** None of the fourteen cells reaches an expected $20 per net tonne. The lowest is earlier savanna burning, at an expected **$37** (floor $2.0, central $11), but it stores carbon only for decades, its gain has not been measured in any programme, and its chances are our judgment.

1 January 2027. Costs are 2025 US dollars per net tonne of CO2, all spending divided by all tonnes, 200,000 draws, refusals and failures included. Classes: A 1,000 years or more, B 100 to 1,000, C decades. Tags: [S] opened source, [D] derived, [A] assumed, [U] unverified. `python3 -B cells_e20.py` (1 to 2 minutes) rebuilds every CSV except [sources.csv](sources.csv). Inputs: [inputs.csv](inputs.csv).

## Table

Floor: every input at its good end, all permitted and working. Central: middle inputs, permitted and working. Each cell has its own cost lines.

| Cell | Floor | Central | Expected | Class | Removal? | Site | What carries it |
|---|---:|---:|---:|---|---|---|---|
| U09 savanna fire | 2.0 | 11 | **37** | C | yes, wood only | real programme; new land is paper | additionality, is the sink real |
| L07 salt-dried biomass | 31 | 96 | **199** | B | yes | paper | biomass price |
| L08 biomass in airless basins | 34 | 115 | **256** | unproven | yes | permit only | [note](../anoxic_e20/README.md) |
| L11 hydrochar buried | 49 | 194 | **317** | B | yes | paper | processing cost |
| L25 seawater halophytes | 41 | 232 | **653** | unproven | yes | yield trial | farm cost, yield |
| O05 air CO2 to deep ocean | 182 | 392 | **673** | B | yes | paper | capture machine, ban |
| O03 downwelling | 22 | 99 | **707** | C | only if air refills | paper | any uptake at all |
| U28 barn air over lime | 43 | 370 | **754** | A | yes | paper | no idle lime; bed size |
| Z01 iron-salt aerosol | 19 | 147 | **792** | B | only if sinking is added | paper | sinking, permission |
| M07 sorbent on LNG cold | 38 | 272 | **1,050** | A | yes | paper | capture hardware |
| N24 heated serpentine | 96 | 1,480 | **1,650-2,030** | A | yes | announced | [note](../serpentine_e20/README.md) |
| V11 grazing herds | 82 | 1,110 | **2,590** | C | soil gain only | Pleistocene Park | herd cost, methane |
| M12 light-swing sorbent | 33 | 469 | **4,910** | A | yes | paper | no field device |
| B04 clay on blooms | 198 | 2,750 | **13,300** | B | only if sinking is added | paper | tonnes per t of clay |

Avoided emissions are in no figure above. L08 and N24 come from their checked notes.

## U09: earlier, cooler savanna fires

**Design.** Aboriginal rangers light small fires early in the dry season, by helicopter and on foot, so fewer hot late fires burn. The removal is the extra carbon that then stays in dead wood, litter and trees. The avoided methane and nitrous oxide are real avoidance but **not removal**, and are left out. Priced on 1 million hectares of new land, about 44,000 t a year (money and tonnes discounted at 7.5% over 30 years).

**Site.** Arnhem Land Fire Abatement manages [over 86,000 km2](https://kkt.org.au/reports/alfa_annual_report_2023.pdf) and received 527,147 credits in 2023 [S]: 0.061 t a hectare of avoided gases [D]. Its own sink is not additional, because it burns anyway. So the priced deployment is new land, and that is a paper case.

**Inputs that carry it.**
- A [model for western Arnhem Land](https://connectsci.au/wf/article/25/12/1252/109754/Dead-organic-matter-and-the-dynamics-of-carbon-and) finds dead matter gains about 3.5 times the avoided gases each year, for about 24 years [S, D; abstract only]. This is modeled, not measured as a stock change. We use it only as the high end.
- [Field trials](https://connectsci.au/wf/article-split/35/6/WF26061/272655/Effects-of-fire-management-on-biomass-and-debris) found more woody carbon under early than late fires [S], but the sites differ and a programme's gain is not measured. Their ratios to unburned plots put the gain in dead wood and litter, from all late to all early fires, at about 0.56 t C/ha; the model implies 1.4 [D]. So the middle value is 1.4 times the avoided gases, not 3.5. The same paper cites an estimate that savannas lose carbon. We give 25% that nothing real is gained [A].
- Running cost $0.42 a hectare a year, from A$0.47 in 2012 [U]. It fits two opened documents: a charity states [about A$0.20](https://cl.globalgiving.org/pfil/54319/projdoc.pdf) over 7.5 million ha [S], and the programme's grants are A$0.56 [D].
- About 30% of the change would come anyway: in ten years late fires fell [71% in 41 projects](https://connectsci.au/wf/article/doi/10.1071/WF26030/279453/A-decade-of-change-fire-regime-shifts-following) and about 22% outside them [D on S].
- 40% that the land would have been burned early anyway, because avoidance credits can already pay more than the running cost [A]. 20% refusal [A]. Failures cost money and remove nothing.

| U09 case | Expected | Draws at $20 or less |
|---|---:|---:|
| As modeled | 37 | 24% |
| Dead-matter sink as the published model has it | 31 | 30% |
| No tree growth | 76 | 4% |
| Sink measured and found real | 27 | 33% |
| Land shown to need this money | 22 | 41% |
| Both shown | 16 | 55% |
| Sink real with chance 0.5 | 55 | 16% |
| Additional with chance 0.3 | 73 | 12% |
| Burning paid for ever | 39 | 22% |
| Running cost and payment three times | 78 | 3% |
| All adverse (also dead-matter sink halved) | 303 | 0.3% |

A test of paired plots measuring dead wood and trees over several years, perhaps $1 million [A], has a 75% chance [A] of leaving an expected $27, still above $20. The sink fills after about 24 years, and burning must go on to keep it.

## The other cells: design, and one sentence on a deeper note

- **U09** deserves a deeper note: it is the lowest here, has a running programme, and its sink and costs can be checked from published work.
- **V11** (fenced horse and bison herds, 80 km2, at the [published budget](https://pleistocenepark.de/wp-content/uploads/2020/11/Pleistocene-Arctic-megafaunal-ecological-engineering-as-a-natural-climate-solution.pdf) of US$383,000 per km2 for ten years [S]): no note for removal; the authors' claim is kept permafrost, which at their assumed rate would cost about $31 per **avoided** tonne before herd methane [D], is not removal and is unmeasured.
- **U28** (raked beds of waste lime fed by a pig house's exhaust, one house, about 350 t a year): no note; richer air does not create lime, and no idle lime [was found](../idle_lime_e20/README.md).
- **Z01** (iron salt released from stacks or ships): no note; it is [ocean iron](../expected/README.md) with less control.
- **O03** (pumping surface water down): no note until any net uptake from air is shown.
- **O05** (capture machine, CO2 to deep water): no note; the [machine](../machines_e20/README.md) sets the cost.
- **M07, M12** (sorbent cooled at a gas terminal, or switched by sunlight): no note until a device runs outdoors.
- **L11, L07** (charred or salted biomass, buried): no note; plain [slash burial](../expected/README.md) is cheaper at $85.
- **L25** (salt-tolerant crops on seawater, buried): no note; the farm is too dear for the tonnes.
- **B04** (clay spread on plankton blooms): no note until a sea trial.

## Limits

- Most inputs and all chances are judgment. Floors are rough to about a factor of two.
- Cells other than U09, V11 and U28 are short models with one line per kind of cost.
- U09's abatement rate comes from a wet, well-run area; new land may do worse. The carried running cost was not read at source.
- Several sources refused access ([sources.csv](sources.csv)).
- Changed after a first result: Z01's delivery and iron lines were first allowed to fall to $1.1-1.5, giving a floor of $14.2 (expected $737). No fact supports delivery cheaper than the iron ship line, so the lows became $3.7 and $3.3, with middles $8 and $5 (from $6 and $3): floor $18.6, expected $792. U09's test rows were added afterwards; the author changed no U09 input (the check did, below).


## Independent check (1 January 2027, second AI session)

AI check, not expert review. The figures above are the corrected ones. Time went to U09; the other cells were read for logic and not re-sourced.

**Confirmed.** Two reruns as received were byte-identical. Avoided methane and nitrous oxide are outside the tonnes: they only scale the sink. Counting is that of [standing_e20](../standing_e20/README.md): cost and growth discounted at 7.5%, carbon still standing at year 30. The modeled tree gain (6.3 t C/ha in a century, in the vegetation class that gains most) was read at source and is rightly the high end. The order of the running cost holds.

**Changed (U09 only).**

| Input | Before | After | Why |
|---|---|---|---|
| Dead-matter sink, times avoided gases | 1, 3.5, 3.5 | 0.7, 1.4, 3.5 | The model's best value was also the middle; field ratios support less than half |
| Change that would come anyway | none | 10, 30, 40% | Late fires also fell outside projects |
| Avoided gases, high end, t/ha | 0.10 | 0.078 | More would exceed the whole early-to-late gap in dead matter (1.79 t C/ha) |

Floor 1.8 -> 2.0; central 5.4 -> 11; if allowed and works 9.8 -> 16; **expected 21.8 -> 37**; tonnes 78,000 -> 44,000 a year.

**What the trials do and do not show.** The woody totals (49 t C/ha early, 8 late) cannot be read as a gain: late fire was not tried at the Tiwi sites. Early fire does not raise dead wood clearly above late fire; the ranges overlap, and the 0.56 t rests on their midpoints. Live trees do differ (0.87 against 0.38 of unburned).

**After the sink fills**, burning must go on to hold it. Paying for that without end gives $39; stopping would probably lose the dead matter within years [A].

**Additionality is still a judgment.** Projects already cover over 30 million ha, 69% of the high-rainfall zone, so unenrolled land may be unsuitable, or may enroll without this money.

**Reconciliation (1 January 2027, Z01 only).** [iron_design_e20](../iron_design_e20/README.md) gives $275 against $792 here. The main gap: this screen has no trial or stopping rule, so it pays for the whole programme when carbon does not sink; its own if-it-works figure is $236. It is an upper screen; carry $275.
