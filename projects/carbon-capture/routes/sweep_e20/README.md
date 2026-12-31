# Second search, for an average cost of $20: 27 more routes

31 December 2026. AI desk work: nothing was measured and no expert reviewed it. A second AI session [checked it](#independent-check-31-dec-2026-second-ai-session). Costs are 2025 US dollars per net tonne of CO2 (input price years are mixed), before credits, fees or product income. Tags: [S] read in an opened source, [N] sibling note, [D] derived in [`sweep_e20.py`](sweep_e20.py), [A] assumed, [U] search summary only.

## Findings

1. **None of the 27 routes screened here passes (24 by the author, 3 added in the check).** None has an expected cost of $20 or less, so supply at that cost is zero. The four priced properly come out at an expected **$118 to $173**. (The $173, Los Angeles sludge, was replaced on 1 Jan 2027: see "Later finding".)
2. **The closest with 1,000-year storage (class A) is CO2 from ethanol fermentation, dissolved in wastewater that a Kansas city already sends down two deep wells: $118 expected, $80 central, $36 at best.** It is a **biogenic point source, not direct air capture**, and adds to no air-capture supply. Ordinary injection of such CO2 is cheaper but far above $20: about $75 expected at the best documented plant and $74 for the 2.4 Mt a year examined, with no documented supply at $50 or less ([rebuild](../replication/fermentation/README.md), [plant note](../biogenic_e20/README.md)) [N].
3. **At central monitoring costs, with a registry fee, a $20 target leaves about $2 a tonne at 100,000 t a year for everything except monitoring and registry, and about $10 at 1 Mt. At expected monitoring costs it leaves nothing and $6.6** [D on N]. Most new ideas are smaller than that at one site.
4. **Carbon that is already collected is usually too dilute.** Sending liquid down a disposal well costs about $3.8 per m³ [D on S], so $20 needs about 360 kg of CO2 per m³ at 1 Mt a year. Distillery waste holds about 95 [D on U], and Los Angeles sludge, as injected, about 60 [D].

## What an expected $20 allows

27 routes were screened: 24 by the author, 3 added in the check.

**Left for everything else, per gross tonne** ([envelope.csv](envelope.csv); net factor 0.90, 10% overhead; route stays in place):

| | At 1 Mt/y | At 100,000 t/y | Source |
|---|---:|---:|---|
| At central monitoring costs, with registry fee | $10.4 | $2.0 | [ancillary](../replication/ancillary/README.md) frozen.csv, `d_inplace_total` |
| At central monitoring costs, without fee | $12.5 | $7.5 | same, less `d_inplace_registry_fee` |
| At expected monitoring costs, with registry fee | $6.6 | nothing | [expected](../expected/README.md) results.csv, rows `inp1`, `inp01` |
| At expected monitoring costs, without fee | $8.7 | $3.3 | same, less the mean fee |

The expected note itself says $1.5 is left at 100,000 t: that is $20 - $18.5, with net factor 1 and no added overhead.

**What the central-cost remainder buys:**

Rows cannot be combined; capital at 7.5% a year. **The registry fee is included**, as in the study; envelope.csv also has every line without it.

| Line, central costs, with fee | At 1 Mt/y | At 100,000 t/y | Tag |
|---|---:|---:|---|
| Capital per tonne handled a year | $138 | $27 | D |
| Electricity at $67/MWh; at $30/MWh | 155; 345 kWh/t | 30; 67 kWh/t | D |
| CO2 handled per person-year ($100,000) | 9,650 t or more | 49,900 t or more | D on A |
| Contact surface taking up 12 kg/m² a year; 40 kg | $1.2; $4.0 per m² | $0.23; $0.76 | D on A |
| CO2 per tonne of solid moved on site | 126 kg | 654 kg | D on N |
| The same, trucked 20 km ($0.13 to $0.34 per t-km) | 381 to 775 kg | 1,970 to 4,010 kg | D on N |
| The same, trucked 100 km | 1,400 to 3,370 kg | 7,240 to 17,400 kg | D on N |
| Water lifted 2 m; 10 m | at most 21,300; 4,260 m³/t | 4,120; 823 m³/t | D on N |
| CO2 per m³ of liquid sent down a well | 364 kg or more | 1,880 kg or more | D on S |

- **Compress and inject:** the lowest rebuilt chain ($17.3 at 1 Mt) leaves at most $0.7 for capture without a registry fee, nothing with it; the central chain ($29.6) leaves nothing.
- Quicklime (under 800 kg per tonne) cannot pay for a 100 km haul. With an even chance of no effect, only $10 may be spent per tonne hoped for.

## The screen

Rough **central** costs [D on A], before any chance of refusal; the four priced below are higher as expected costs. Reasons, supply and field evidence: [candidates.csv](candidates.csv). All removal rows stay above $20 even with monitoring free (lowest $39).

| Mechanism (routes) | Rough costs, $ | Why they fail |
|---|---|---|
| Collected biogenic carbon (12) | 65 (CO2 in disposal brine) to 410 | dilute, small, or already sold |
| Wasted alkalinity (3) | 320 (denitrification); two have none | ending acid dosing, or using air for bought gas, avoids a release; not removal |
| Material swap (3) | 140-410 (slag, road grit) | under 100 kg CO2 per tonne moved |
| Existing water (3) | 180-2,800 (canal rock beds, pit lakes) | rock must be bought; lakes tiny |
| Self-reacting geology (2) | 300-600 | today's flow is baseline; water weak |
| Mineral-storing biology (1) | 160 | no gain shown at a mine |

**Reopened:** deep injection of organic slurry. The [coverage audit](../coverage/README.md) lists it as covered under class B burial, but no note prices it. A [registry method](https://registry.isometric.com/protocol/biomass-geological-storage) states storage estimated at over 1,000 years [S], so I treat it as class A.

**Later finding (1 Jan 2027):** the [slurry note](../slurry_e20/README.md) now prices this route from two operating projects and replaces my figures for it. Los Angeles paid about $22-24 per m³ of thin slurry, against the $1.9-6.3 for a well that I assumed, plus $4-20 per tonne for solids. So **my $173 expected for Los Angeles sludge is too low: $739 (enlarged site) to $1,200 (today)**, and the storage class is unproven, not A. My thick-waste paper case of $21.5-37 used a well cost for liquids only; with fees for wells and caverns that take solids it is about $85-590 before haul. The rough manure and paper-mill slurry rows in the screen rest on the same well cost and are also too low. No finding that a route passes changes, because none did.

**Not reopened:** slag on paddies, silicate for lime and beach olivine ([sweep](../sweep/README.md)); thinning slash, $25-32 at best ([biomass](../replication/biomass/README.md)); mine-clearing debris, not removal ([red team](../redteam/README.md)); sunk crop residue ([coverage](../coverage/README.md)).

## Four routes priced

200,000 draws ([inputs](inputs.csv), [results](results.csv)). "Documented-worst" takes every input's unfavorable end, permission granted.

| | CO2 in Hutchinson, Kansas, disposal water | Tequila waste down wells, Jalisco (no such project) | Los Angeles sludge, 85 to 400 short tons a day | Storm wood in existing landfills |
|---|---:|---:|---:|---:|
| Class | A | A | A | **B** |
| Documented-worst | 258 | 504 | 458 | no removal |
| Central | 80 | 105 | 137 | 68 |
| Best | 36 | 25.5 | 44 | 15 |
| **Expected** | **118** | **142** | **173** | **118** |
| Median | 142 | no removal | 194 | 136 |
| 10th-90th percentile | 96 to none | 124 to none | 134 to none | 60 to none |
| Draws with no removal | 40% | 80% | 25% | 26% |
| At or below $20 / $50 / $100 | 0 / 0 / 13% | 0 / under 1 / 6% | 0 / 0 / under 1% | 0 / 4 / 38% |
| Expected tonnes a year | 46,000 | 8,800 | 14,000 | 88,000 |
| Tonnes a year if built, central | 84,000 | 42,000 | 27,000 | 129,000 |

Storm wood's $15 is class B, stacks every favorable input and has no documented landfill.

**1. CO2 in water already going underground.** Two city wells at Hutchinson took [28.1 million m³ in ten years](https://journals.ku.edu/mg/article/download/15525/14185), 2009-2018: concentrate from a groundwater clean-up plant, about 1,780 ppm dissolved solids [S].
- *Size:* at 25-50 kg per m³ (a [published case](https://mdpi.com/2076-3263/11/3/123) gives 46 [D on S]), about 84,000 net tonnes a year. A 77-million-gallon ethanol plant at Lyons [U] makes about 230,000 t of CO2 [D]; whether it already sells it is unknown.
- *Gain and loss:* a storage well may be avoided; compression costs $21-53 per tonne at this size.
- *Law:* [federal rules](https://www.ecfr.gov/current/title-40/section-144.6) define Class VI as wells used to store CO2 underground, and [move existing wells into it](https://www.ecfr.gov/current/title-40/section-146.81) [S]. I found no ruling on dissolved CO2. These are Class I wells, and storing on purpose would probably need Class VI terms. I give 40% refusal, 15% approval without those terms, 45% with them [A].
- Farm and fuel emissions stay with the ethanol ([biogenic note](../biogenic/README.md)).

**2. Distillery waste.** The Valles region makes about [878,000 m³ a year](https://www.frontiersin.org/journals/environmental-science/articles/10.3389/fenvs.2021.682093/pdf), most within about 5 km [S]. It now goes to fields and water. No injection project was found [U].
- *Rock:* no suitable rock is shown. I give 50% for consent, then 60% for finding rock [A].
- *Warning:* organic waste injected at Belle Glade, Florida [moved upward within a few years](https://pubs.usgs.gov/of/1976/0626/report.pdf); methane and CO2 appeared in a shallower well [S].

**3. Sludge slurry.** This is real. Los Angeles hauls [85 of its 750 short tons a day](https://cityclerk.lacity.org/onlinedocs/2026/26-0784_rpt_cao_03-19-26.pdf) to a deep well [S]; an [EPA draft](https://archive.epa.gov/region09/water/archive/web/pdf/r9uic-ca5-fy11-3r-draft-city-of-la-class-v-exp-uic-permit-fact-sheet.pdf) allows 400 [S]. Only the extra 315 count.
- *Permit:* experimental Class V; the first term expired in 2011 and was continued. The project aims to recover methane [S], and recovered methane that is burned is not storage, so class A is uncertain.
- *Haul:* free under the study's rule, because it replaces a longer trip to a farm.
- *Cost:* each tonne of cake went down with about 5.5 m³ of slurry [D on S, five years assumed]. No operating cost was found at the time; a 2010 city contract has since given one (see "Later finding").
- *Yield:* a Kansas site reports about [79,000 t removed](https://ktar.com/national-news/from-oil-field-storage-to-climate-tool-the-salt-caverns-now-swallowing-sewage-sludge) from 230,000 t of waste, 0.34 t per tonne [D on S]. The article says "carbon"; I read it as CO2. A buyer paid about $382 per tonne [D on U], a price, not a cost.

**4. Storm wood.** Only wood that would be burned or mulched counts.
- *Decay:* wood dug from Australian landfills lost [0.7-9% of its carbon](https://rune.une.edu.au/web/handle/1959.11/57383), apart from one rainforest type [S, abstract]. Branches lose far more in laboratory tests [N].
- *Cost:* no usable landfill cost, so $12-40 per wet tonne is assumed.

**Unknowns.** Permission odds are judgment but do not decide the result: counting only built projects, the costs are $118, $123, $172 and $118. A refusal costs $0.5 million of study money.

## What a passing route would look like

[passing_routes.csv](passing_routes.csv) has the arithmetic. All are paper cases.

1. **Thick organic waste beside a very large disposal field:** about 335 kg of CO2 per m³ (roughly 9% carbon by weight), on trips that already end there, at about 1 Mt a year.
   - **Withdrawn (1 Jan 2027):** the 335 kg/m³ threshold and $21.5-37 at 300 kg/m³ used liquid-only well costs. With fees for solids: about $85-590 before haul (see "Later finding").
   - Cattle feedlots near western Kansas disposal wells might come closest. I found no record of manure tonnage, thickness limits and spare well capacity together.
2. **Alkaline water now destroyed, at a works far larger than any documented, with consent to discharge.** A hypothetical 200,000 t a year of alkali gives $48 expected; $20 needs about 700,000 t a year ([expected note](../expected/README.md)), or about 374,000 net t a year on the [site note](../effluent_sites/README.md) basis.
3. **A reactive solid already moved on site,** over 126 kg per tonne moved, that would not have reacted anyway, at 1 Mt a year. Waste lime meets the first condition; no idle stock of that size is documented.

Dissolving CO2 in disposal water does not join this list even at 1 Mt a year: about $30.

## Limits

Most screen costs are assumed, and even wells get field-route monitoring. The slurry cost is borrowed from salt-water wells and is probably low. Unopened sources are listed in [sources.csv](sources.csv).

Run `python3 -B sweep_e20.py`; it writes every CSV here except `sources.csv`.

## Independent check (31 Dec 2026, second AI session)

**Confirmed.** Two reruns reproduced the original CSVs byte for byte. A separate scratch calculation, kept outside the repository, gave the first four expected costs: $101, $142, $173, $118. Re-opened: the Hutchinson, Jalisco, Los Angeles, Belle Glade and registry sources. The coverage claim holds: the [row](../coverage/coverage.csv) "Biomass burial / injection" lists slurry injection as covered at class B, $10-50, but those are wood-burial estimates; only a bio-oil contract price exists for any injection. Organic slurry was never priced.

**Corrected (old to new):**
- Hutchinson: expected $101 to $118, central $73 to $80. The old compression mode ($28) lay below the rebuilt note's lowest 100,000 t figure, and storage-well terms had too little weight. Each change alone gives $107 and $112.
- Trucked solids at 20 km, 1 Mt: 474 to 381-775 kg. The $0.18 rate was in a note's text but not its script ($0.13); another note prefers $0.34.
- Compress and inject: "less than nothing" counted overhead twice; now $0.7 without a fee.
- Added: columns without the fee. Los Angeles slurry 70 to 60 kg/m³. Screen figures are central, not expected.

**Screen.** Baseline, class and arithmetic were examined (not re-sourced) for 16 rows across all six kinds (1-4, 8, 9, 13-17, 19, 21-24). None was wrongly dropped. Three were missing and are added: city tree wood to landfill (about $100, class B), biogenic CO2 into an existing acid-gas well ($110), paper-mill sludge down wells ($130).

**Weak points.** Costs for landfills, wells and solids handling are assumed. The envelope's monitoring is for field routes; an Isometric fee also buys verification. Storm wood assumes a storm supply every year; a [congressional report](https://www.everycrsreport.com/files/20080402_RL33477_3c8d5e97fff163566dd9cbbcda1226da3605b599.html) confirms such debris is ground for re-use or burned, but gives no wood tonnage. A [chart](https://journals.ku.edu/mg/article/download/15525/14185) groups three disposal wells in Rice County, where Lyons is, as "Kansas Ethanol & Compass Minerals" [S]; injecting at the plant itself, without a pipeline, was not priced.

**For the summary page:** A fourth search found no route with an expected cost of $20; the closest class A case, plant-captured (not air-captured) fermentation CO2 in disposal water at Hutchinson, Kansas, comes to about $118 a tonne.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Slurry figures superseded.** The $173 for Los Angeles sludge and the thick-waste paper case are replaced by the [slurry note](../slurry_e20/README.md): $1,120 (enlarged $699) with class unproven, and $333 for its 1 Mt paper case. Its corrected figures also replace the $739 to $1,200 quoted above.
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Another biomass candidate.** *Corrected, 1 January 2027:* char kept from boilers that already burn surplus residue (class B, not durable removal from ordinary air) is expected to cost about $134 a net tonne with a pyrolyser added beside the boiler; retuning the boiler's own grate gives no net removal in expectation ([boiler char note](../boiler_char_e20/README.md)).
- (1 Jan 2027 session) **A third sweep, by matrix.** [coverage_e20](../coverage_e20/README.md) crosses mechanisms with end points and inputs and compares a second list; it shows no mechanism meeting an expected $20 at a documented site and does not claim completeness.
