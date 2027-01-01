# Can CO2 be captured from air for 3 % of what it costs today?

**The target**, set by the owner on 1 January 2027 (translated): "The $5 and the $20 were somewhat naive conditions. Keep cost reduction as the goal, but because efficiency differs with the environment and the circumstances, design for 3 % or less of the current cost. The amount can then differ from situation to situation."

**How the study reads it** (assumptions the owner can change):

- CO2 is taken from ordinary air and stored for 1,000 years or more.
- "Current cost" is what a real plant in that kind of place costs when it works as designed. Where there is none, it is the study's estimate for a first plant there.
- A design passes only if its *expected* cost, with failures counted, is 3 % or less.
- Each design is compared with today's cost in the same place.

**Answer.** No examined design meets 3 % in any situation, either expected or if it works. Only floors go below it (2.6 % for a machine in Iceland), and a floor is not a cost. The closest machines are two paper designs for Iceland (wet nets in the wind, and a heated tower). As first plants they would cost 31-46 % of today's cost if they work and 79-126 % expected; once mature, 23-26 % and 36-38 %. A Quebec design that blows air through a heap of mine waste (listed under other routes) is higher if it works (50 % and 33 %) but lower expected (53 % and 31 %). Of all first projects, turning over nickel-mine waste in Australia has the lowest expected cost: 32 %, or 20 % if it works, but it is untested and small. Fine rock spread on the sea bed off Norway would be lower still once mature (13 % if it works, 14 % expected; 22 % and 44 % as a first operation), but it is research only and not counted as a candidate: it assumes the rock dissolves 4-8 times faster than tanks have shown, monitoring in open water is unproven, permits cover research only, and no trial has reported a tonne removed. What stops 3 % in the machines is mainly the price of building and maintaining the plant, then energy and handling the CO2; in the other routes it is mostly the rock, alkali or electricity itself. The four words used here:

- **Floor:** physics and lowest prices, with everything at its limit at once. A test of what is conceivable, not a cost.
- **If it works:** the design built and running as intended.
- **Expected:** all spending divided by all tonnes, with failed and underperforming plants counted.
- **Mature:** after many plants have been built and costs have fallen.

Each row is the best examined design for that place. The first two money columns are dollars per tonne; the rest are percent of today's cost there.

| Situation | Today's cost, as designed ($) | 3 % of it ($) | If it works, first plant | If it works, mature | Expected, first / mature |
|---|---:|---:|---:|---:|---:|
| **Capture machines** | | | | | |
| West Texas; Louisiana coast | 617; 623 | 18.5; 18.7 | 82 % | 32-33 % | 131 % / 38-39 % |
| Iceland, volcanic heat, storage in volcanic rock (wet nets; heated tower) | 919 | 27.6 | 31-46 % | 23-26 % | 79-126 % / 36-38 % |
| Kenya, the same, heated tower | 898 | 26.9 | 53 % | 32 % | 140 % / 45 % |
| South Korea, south-east coast (Ulsan, Pohang, Gwangyang) | 969 | 29.1 | 120 % | 49 % | 144 % / 59 % |
| Cold and windy (Norway, Quebec, Alberta, Wyoming, Patagonia) | 689-1,010 | 20.7-30.3 | 65-87 % | 36-50 % | 169-190 % / 50-63 % |
| Hot and humid (Singapore, Johor, Nigeria, Ghana, Bahia, Java) | 566-686 | 17.0-20.6 | 100 % | 44-50 % | 160 % / 51-56 % |
| Hot desert (Oman, Arabian Gulf, Chile, Australia) | 549-648 | 16.5-19.4 | not given | 56-60 %* | 184-227 % / not given |
| Air already blown by others (data centre, Wyoming; cooling tower, Germany) | 558; 659 | 16.7; 19.8 | 96 %; 109 % | not given | 160 %; 182 % / not given |
| **Other routes** | | | | | |
| Nickel-mine waste, Australia | 415 | 12.4 | 20 % | not given | 32 % / not given |
| Crushed rock on land, Oman | 573 | 17.2 | 28 % | not given | 40 % / not given |
| Crushed rock on farmland, Brazil | 420 | 12.6 | 36 % | not given | 52 % / not given |
| Air blown through a heap of asbestos-mine waste, Quebec | 1,010 | 30.3 | 50 % | 33 %* | 53 % / 31 %* |
| Alkali into the sea, Halifax, Canada | 484 | 14.5 | 70 % | not given | 89 % / not given |
| Seawater and electricity, Singapore | 1,590 | 47.7 | not given | 63 %* | 134 % / not given |

\* A later plant; how many must come before it was not estimated. The same applies to the mature figures of the wet nets in Iceland (31 % first and 23 % mature if they work; 79 % and 38 % expected). The mature expected figures of the nets and the heap assume that their untested step works. "Not given" means no note has that figure. For rock and alkali, "first plant" means a first project (at Halifax, a second one).

Percentages are of today's cost in that place. Money is 2025 US dollars per net tonne: a tonne of CO2 stored, less what the project itself emits. No subsidies or sales are counted. [situations.csv](situations.csv) has every place, with floors, dollars and sources.

**Read the nickel-mine row with care.** The mine is idle, and even the floor case covers only [about 47,000 tonnes a year](../mineral_t3/README.md). Most of the saving rests on a judged $25 for each pass over the ground, which no operator has quoted. The chance that the mine never restarts raises the expected cost from $132 a tonne to $135-141.

**South Korea.** Transport and offshore storage alone cost [about $157 a tonne](../korea_t3/README.md) in the best mature design, over five times the whole $29 target, and no usable store exists there yet. In dollars that design ($473) costs more than the best mature machine in any other place here; as a share of today's cost it ranks behind Iceland, Kenya and Texas and ahead of the deserts. Using steel-works waste heat instead is similar: [92 % as a first plant and 52 % mature if it works, 158 % and 67 % expected](../korea_t3/README.md), with no confirmed heat source. Steel slag put in a water outfall is 17 % if it works but 62 % expected, a coarse figure, and almost all Korean slag is already reused.

## What "today's cost" means

- **As designed:** the plant runs as planned. This is the lowest and so the strictest, and it is used here. Machines come to [$549-1,470](../baseline_t3/README.md) across the situations. The other routes come to $363-1,590 and are not pooled with machines.
- **As delivered so far:** roughly [$3,900-4,900 for Orca](../baseline_t3/README.md), the first Icelandic plant a tonne (from one audited winter quarter; staff numbers are our judgment), and $11,000-28,000 for Mammoth, the second Icelandic plant, which is mostly unbuilt. STRATOS, the large Texas plant, has nothing reported stored.
- **Not used:** the study's standard first capture plant, with failures counted, is about [$916](../baseline_t3/README.md) a tonne, against roughly $550-650 for the same plant as designed at most sites.

Even for STRATOS and Orca, only building cost and size are published; energy, staff and chemical use are assumed. Most other places rest on the study's model. If today's cost is at the low end of its range, every target shrinks: Iceland's from $27.6 to $18.8. The expected columns count failures and today's cost does not, which makes the test harder.

## What physics allows, and what industry's prices allow

**Physics allows 3 %.** The least energy that could separate and compress the CO2 costs about [$3-6 a tonne](../limits_t3/README.md).

**Borrowed industrial prices do not.** One note priced each part of one type of capture plant at the best price a mature industry pays for the same job. A mature plant would still cost [$70-85 a tonne](../limits_t3/ratios.csv), or 8-14 % of today's cost, if it works; a first plant would cost 21-30 %. This is a yardstick, not a design. Its prices are favourable, but it is not a lower limit: other designs could cost less.

**A machine at 3 % in Texas, in one sentence:** the whole plant, compressor included, would cost about [$43 per tonne of yearly capacity](../limits_t3/spec.csv) (STRATOS: about $3,600), use about 470 kWh a tonne at $13 per megawatt-hour in every hour of the year, and spend about $4 on storage and $3 on staff, water and chemicals. The same whole-plant budget is $31 per tonne of yearly capacity in Oman and $126 in Iceland. No named place offers that power price all year; at local prices for constant power, [no plant price is low enough](../limits_t3/spec.csv) in Texas or Oman.

## What would a design at 3 % need?

One note [started from the 3 % budget and worked backwards](../spec_t3/README.md). It screened fifteen designs and costed three. None passes. For each, one number decides:

| Design | If it works, first / mature | Expected, first / mature | Number that decides | Improvement still needed | First measurement |
|---|---:|---:|---|---:|---|
| Wet nets in the wind, volcanic heat, Iceland | 31 % / 23 % | 79 % / 38 % | Plant price: $778 per tonne of yearly capacity | 8 times cheaper | A unit of 100 tonnes a year |
| Air blown through a mine-waste heap, Quebec | 50 % / 33 % | 53 % / 31 % | How easily air passes through the heap | 6 times easier | An air test between two drilled holes |
| **Research only:** rock dust in a warm sea, Oman | 21 % / 15 % | 49 % / 27 % | CO2 taken up per tonne of rock: 0.24 tonnes | 4.8 times more | What the dust releases in flowing seawater and on the seabed |
| **Research only:** fine rock on the sea bed, Norway ([separate study](../rock_sea_t3/README.md)) | 22 % / 13 % | 44 % / 14 % | How fast the rock dissolves | 4-8 times faster than in tanks, only to reach these figures; 3 % needs more | A trial on a sea-bed site, not yet priced |

The improvement shown is what is still missing after some or all other costs are cut to their floors. The two research-only rows are not candidates. For Oman, the uptake is unmeasured, and the parties to the sea-dumping treaty say such work [beyond research should be deferred](../spec_t3/README.md). The improvement it needs is more than the rock can give, so handling would have to get cheaper too. If the one laboratory test is right (about a third of that uptake), the mature figure if it works is 28 %, not 15 %. The separate study, which also charges for the years the rock takes to dissolve, puts Oman at [27 % if it works and 31 % expected](../rock_sea_t3/README.md) when mature. For Norway, the speed seen in tanks would give about 33 %, not 13 %.

## Where the money goes

| Dollars per net tonne | STRATOS, [as designed](../baseline_t3/README.md) | If all lines fell alike to 3 % | Best Texas design, [mature, if it works](../gulf_t3/README.md) |
|---|---:|---:|---:|
| Building the plant (yearly charge) | 368 | 11 | 112 |
| Upkeep, tax, staff, chemicals, water | 192 | 5.8 | 49 |
| Gas and electricity | 26 | 0.8 | 22 |
| Transport, storage, monitoring | 31 | 0.9 | 16 |
| **Total** | **617** | **18.5** | **199** |

Every line would have to fall about 33-fold, and cutting one line is not enough: with building, upkeep and staff all free, the rest still costs [about $79](../baseline_t3/README.md), over four times the target. The largest single item, [$195](../baseline_t3/trees.csv), is the equipment that releases the CO2 so the chemical can be used again.

## What "mature" assumes

Nobody building now can have the mature figures. They assume the process works and costs keep falling as plants are added. No such rate has been observed for air capture.

- [Texas and Louisiana](../gulf_t3/README.md); [South Korea](../korea_t3/README.md): about 3,500-18,000 plants of 0.5 million tonnes a year.
- [Hot and humid places](../humid_tropics_t3/README.md): about 2,900 large plants.
- [Cold and windy places](../cold_wind_t3/README.md): about 1,100-13,800 plants of 0.5 million tonnes a year.
- [The heated tower in Iceland and Kenya](../geo_basalt_t3/README.md): about 7,100 and 2,300 plants of 0.1 million tonnes a year.

For Iceland's tower, that path means about [$4.7 trillion of spending](../geo_basalt_t3/README.md) in all, and far more plants than the site could hold.

## Borrowed air, and the other routes

- **Air that is already moving.** A data centre or cooling tower that lends its airstream can save [at most 21-25 % of today's cost](../airstream_t3/README.md), because most of the cost is getting the CO2 back out of the chemical. The designs examined cost from 4 % less to 9 % more than a stand-alone plant.
- **Rock.** Some crushed rock takes up CO2 by itself, but slowly and in limited amounts, so [spreading, hauling and monitoring](../mineral_t3/README.md) uses up the target. Floors are 4-6 % of today's cost. No stock of ready-crushed rock was found in Oman. The Oman rock figures are percentages of a capture machine's cost there; against the note's own [$433 rock estimate](../mineral_t3/README.md) it is 37 % if it works and 53 % expected. In Brazil, storage lasts 1,000 years only if the dissolved carbon reaches the sea.
- **Rock in the sea: research only.** It has the lowest figures here if it worked, but they rest on [conditions nobody has met](../rock_sea_t3/README.md). The assumed speed of dissolving is 4-8 times what tanks have shown. Monitoring in open water is unproven. Coarser sand in the surf would exceed a published nickel guideline about 100 times or more. Permits cover research only, and no trial has reported a tonne removed.
- **Alkali in seawater.** At Halifax, a mineral alkali (magnesia) is added to a power station's outflow so the sea absorbs more CO2. About [1.13 tonnes must be bought per net tonne](../ocean_t3/README.md), and freight alone exceeds the target.
- **Electricity instead of bought alkali.** The electricity and the equipment cost too much. In Abu Dhabi this costs [more than a capture machine does today](../ocean_t3/README.md), even if it works.

**Some design floors fall below 3 %, and none is a pass:** Iceland's tower (2.6 %, or [3.9 % against the low estimate](../geo_basalt_t3/README.md) of today's cost), the large Texas design [with its equipment counted as free](../gulf_t3/README.md) (2.7 %), the research-only rock in the sea (1.2 % off Norway, or [2.4 % counting the wait](../rock_sea_t3/README.md) for it to dissolve; 2.1-2.3 % off Oman), and an English seawater case (2.8 %) that [leaves out equipment](../ocean_t3/README.md) and is compared with a developer's own estimate. Notes draw floors differently, so they should not be ranked against each other.

## What has not been examined

- Designs for four places that have a current cost: East Mesa (California), Inner Mongolia, the US Midwest and Chhattisgarh (India).
- A design for a plant built where equipment is cheapest is in progress.
- Real sites: no permits, land, weather records or supplier quotations.

## How this was made and checked

AI sessions did this as desk work on 1 January 2027, and each note used here was checked by a second AI session. Every design is a paper case. Nothing was measured, no expert has reviewed it, and nobody was contacted. Equipment prices, failure chances and learning rates are largely judgment.

[build_table.py](build_table.py) builds [situations.csv](situations.csv) from the notes and recomputes every percentage on [one common list of current costs](../baseline_t3/common_c0.csv), so some differ from those printed in a note. The hot and humid places are not in that list and use [their own note's estimate](../humid_tropics_t3/README.md). "Best" means the lowest expected cost when mature or, where no note gives that, the lowest cost if it works; another design can be lower in a single column. The earlier work against a fixed $20 is [kept as a record](../target20/README.md).

## Independent check (1 January 2027, second AI session)

Checked: the script, run twice, reproduces [situations.csv](situations.csv); the first-screen and other figures were traced to it or to the linked notes; links resolve.
Changed: one more floor below 3 % added (Texas, equipment free, 2.7 %); the Quebec heap's lower expected figures added to the answer; unclear sentences and terms rewritten. No figure in the tables changed.
Weak: most current costs, prices, failure chances and learning rates are judgment; floors are drawn differently between notes; the 2.7 % floor is in its note's check section, not in situations.csv.

Added after this check (1 January 2027): South Korea and the separate study of rock in the sea, in the answer, tables, text and situations.csv; the list of what has not been examined. These additions have not had the cold read.
