# Can CO2 be removed from ordinary air for $5 a tonne, everything included?

> **Update, 2 January 2027.** The owner set a first-step target, an expected cost in a stable state within 20 % of today's cost in the same situation; no design examined within the study's subject meets it (see [the 20 % page](stable20/README.md)).

> **Update, night of 31 December 2026 to 1 January 2027.** The owner changed the target to **$20 a tonne as the average expected cost**, not the cost under ideal conditions. No examined route that takes CO2 from ordinary air and stores it for at least 1,000 years meets it; at a real place, soda brine piped from Lake Magadi, Kenya, is expected to cost [about $560](magadi_e20/README.md) and an Italian soda works, whose alkali load is inferred, [about $605 (range $500-1,130)](consent_e20/README.md), too uncertain to rank and neither with a project ready, and a first large capture machine [about $920](machines_e20/README.md). Plant-captured CO2 from ethanol works, which is not air capture, costs about $75. See [the $20 page](target20/README.md). The page below answers the earlier $5 question. "Central" and "best" here are not expected costs.

**Short answer: not with anything we examined.** Nothing with a known site reaches $5 a tonne on figures rebuilt by a second AI model. The one rebuilt route below $5 that pays for its own material handling is a hypothetical [wastewater site](replication/effluent/README.md) over five times larger than any we could document. With every main input favorable, the next lowest are about $13-20 for [thin waste lime](replication/reconcile_lime/README.md), $13-17 for [leachate](replication/leachate/README.md), $13-41 for unlined [lime pools](pools/README.md) and $17 for [farm microbes](replication/microbial/README.md), whose effect is unproven; every other figure below $5, ocean iron included, is a paper case, a partial cost or not durable removal from air. Machines that need no scarce waste cost, on [middle assumptions](frontier/README.md), about $250 (hydroxide and kiln) or $370 (solid amine); $165 with every input favorable; and $390 on documented values for the cheaper design. No plant has shown any of this. It is one night of AI desk work: nothing was measured and no expert has checked it. Your decisions are under [What to do next](#what-to-do-next).

31 December 2026. Two AI models wrote the 74 notes behind this page, listed in the [index](INDEX.md) with the later ones, and cross-checked most of them. Experts should start with the [review packet](review/README.md); for what each route would need to reach $5, $10 or $20, open the [conditions note](conditions/README.md).

**How to read the costs.** They are US dollars per net tonne of CO2 taken from ambient air and stored, before subsidies, credits or product revenue. Each is an AI model result unless marked otherwise. Capital is charged at 7.5% a year, which [favors every route](ancillary/README.md). Storage class A lasts at least 1,000 years, B 100-1,000, C less. The cases are:

- **Documented:** least favorable published values.
- **Central:** middle inputs, many assumed; not a project estimate.
- **Best on paper** (or *favorable*): the lowest values a note would defend, usually all at once. Not a forecast.
- **Paper case:** a figure that holds only if someone else pays a cost, or if a condition nobody has shown is granted.

The machines are:

- **Hydroxide and kiln:** an alkaline liquid absorbs CO2 from air; a hot kiln then releases it for burial.
- **Solid amine:** a solid coated with amines takes up CO2 and releases it when warmed under vacuum.
- **Hydroxide film:** the same liquid as a thin film, renewed with waste lime, which keeps the CO2 as a solid.
- **Humidity swing:** a resin takes up CO2 when dry and releases it when wet, here into mineral waste.

**Which figures this page uses.** Where a second model rebuilt a figure, this page uses the settled one, in 2025 dollars. The original notes keep their own, mostly lower figures; [how this was checked](#how-this-was-checked-and-limits) shows the largest changes. The pool figures were restated to 2025 dollars after a check of dollar years, confirmed by the other model; the [pools note's](pools/README.md) script and ledger now carry them. For [thin lime](replication/reconcile_lime/README.md), no dated input of the headline cases needed restating; for [shore slag](replication/reconcile_slag/README.md), restating the dated inputs would move only the range ends, by $2-3. Forest regrowth was [rebuilt and settled](replication/reconcile_forest/README.md) after this page was written, and its figures here are the settled ones. Red mud and mangroves are the routes in the table still on first-pass figures.

## The answer

1. **No route with a known site removes CO2 from ambient air and stores it durably for $5 or less**, in the documented, central or best case. This does not prove that none can. A [completeness audit](coverage/README.md), a [second sweep](sweep/README.md) and three adversarial rounds ([first](redteam/README.md); second, [industrial](redteam2/industrial/README.md), [natural](redteam2/natural/README.md), [gypsum](redteam2/gypsum/README.md) and [salt marsh](redteam2/saltmarsh/README.md); third, [engineered](redteam3/engineered/README.md)) found none. No [published source](claims/README.md) found shows a measured all-in cost at or below $5. Confidence levels are AI judgment.
   - *Machines: high confidence, for the designs examined.* In our models, the lowest best case we would defend is [$37](replication/reconcile_lowest/README.md) for capture alone, before storage and monitoring, or [$135](replication/reconcile_amine/README.md) without scarce waste. Only the stack of untested levers in finding 3 goes lower.
   - *Waste and biological routes: moderate confidence.* Sites, uptake data and lawful practice are missing, and moving material is costly.
2. **Only one rebuilt route stays at or below $10 with the project paying its own handling, and it has no site.** The lowest cases, with every main input favorable, are:
   - *Alkaline wastewater no longer neutralized with acid:* [$31 at 20,000 t of CO2 a year, $10 at 100,000 and $3.6 at 500,000 (a paper case)](replication/effluent/README.md); central $68, $19 and $6.4. At best, $5 needs one site of about 281,000 t/y and consent to discharge above the permitted pH. No documented stream exceeds 50,000. The best real works found, in Italy, could yield [339 to 20,500 net t/y](effluent_sites/README.md); two alumina works found later are smaller. *Not counted:* saved acid worth an estimated $132-198 per tonne of CO2, at an assumed price, which weakens any claim that the uptake needs a carbon payment.
   - *Waste lime* (a leftover from making acetylene) spread thinly on open ground: [$12.7-14.5 in a humid climate, $17.5-19.9 in a dry one](replication/reconcile_lime/README.md). Central is $79-82 and $116-117, uncertain by about 2.5 times either way. No site is known.
   - *Farm microbes:* about [$17](replication/microbial/README.md) if the seller's column result (1.43 t CO2 per hectare) held in fields every year; $5 needs about 5.1. No independent test has shown the effect, and a [re-analysis](microbial/fieldcheck/README.md) of the seller's field data does not decide it.
   - *Recirculated leachate* of slag heaps: [$13-17](replication/leachate/README.md) at the 0.1-0.4 Mt/y it could reach. In our model, no water strength brings it to $5.
   - *Waste-lime slurry in shallow pools:* [$13-41 humid, $22-49 dry](pools/README.md) unlined, and about $113-166 (humid) with the liner Chinese rules appear to require.
   - The [table](#the-closest-routes) gives the rest, including ocean iron at $16, whose storage is not shown to last 1,000 years.
   - Where a cement kiln can take unused lime, it [should go there first](inplace/README.md): that avoids at least as much CO2, but is not removal.
3. **The lowest machine designs on paper need waste nobody has shown to be available.** A humidity-swing resin costs [$56 to $100](replication/reconcile_lowest/README.md), depending on the price of clean water in desert-dry air, and a hydroxide film on waste lime $77. With every untested lever pulled at once the film [still costs about $20](replication/reconcile_lowest/README.md), or $32 on a lined pad; with only the levers that have any published support, $54. Without such waste the best cases are [$165](replication/reconcile_amine/README.md) for solid amine, given cheap low-carbon heat ($213 with gas), and [$184](replication/reconcile_machine/README.md) for hydroxide and kiln, given a wind-driven contactor nobody has built ($202 with fans). Neither reaches $100 on inputs we can defend, and borrowing a desalination plant's water or a retired cooling tower [leaves every defensible case at $185 or more](redteam3/engineered/README.md). Spreading lime or magnesia in thin layers and re-firing it in a capturing kiln is [no cheaper](replication/looping/README.md): $421 central and $186 best for lime, $681 and $222 for magnesia. The published $46-159 omits compression, storage, monitoring and owner's costs, and assumes uptake at least 13 times the best measured.
4. **Figures at or below $5 exist on paper, and none is a pass.** The [merged ledger](ledger.csv) has 91 such rows as written, and [all are flagged](row_flags.csv). After the rebuilds [61 are still current](superseded.csv): 34 paper cases, 12 partial costs, 9 stacked best cases, 5 with non-durable carbon and 1 that is not air capture; most of the new ones are labeled paper cases from the $20 work, 21 of them counting an avoided acid purchase, which the study's rules do not allow. No current class A row at or below $10 has the project paying all its own handling at a site of documented size.
   - Thin lime falls just under $5 ([$4.98](replication/reconcile_lime/README.md), humid, 25,000 ha) and shore slag to [$4.2](replication/reconcile_slag/README.md) only if others pay for all delivery and placing. We count a haul as free only if it replaces an equal trip.
   - *Ocean iron:* the published [$3.58](iron/README.md) and our own [$1.13-4.80](replication/ocean/README.md) are paper cases. The lowest defensible figure is about $16 ($7.4 with free monitoring), on a 100-year count and if every bloom sinks like the single best experiment. Only research is currently allowed.
5. **For routes that compress and inject CO2, the costs after capture already exceed $5: about [$17-33](replication/ancillary/README.md) per tonne stored at 1 Mt/y.** Routes that store CO2 in place pay about $2-6 for monitoring and registry, so sometimes above $5, and $8-17 at 100 kt/y.
6. **What paper models allow instead, for machines at 1 Mt/y and above, is about [$250](frontier/README.md) on middle assumptions for hydroxide and kiln** and $370 for solid amine; $165 with every input favorable; and $390 on documented values for the cheaper design. [Crushed rock on cropland](replication/croprock/README.md) could lower only the best figure, to about $127, but no field trial shows the weathering this needs. Machine totals still use our older after-capture lines; the [rebuilt ones](replication/ancillary/README.md) would put the hydroxide central near $260. The average disclosed price of air-capture removal is [$516](claims/README.md).
7. **Documented supply at $20 or less is [zero](frontier/README.md), on best as well as central values.** The lowest real places (best / central) are the one [wastewater works](replication/effluent/README.md) found, $27 / $87; the [tailings](replication/tailings/README.md) of an idle mine, $33 / $350 if it reopens; and [Estonian oil-shale ash](replication/ash/README.md), $36 / $370. The first rests on an old permit, and its [expected cost](effluent_sites/README.md), counting refused applications, is [about $605](consent_e20/README.md) (earlier estimate $497); neither of the others has a measured field gain.

## The closest routes

| Route | Documented | Central | Best on paper | Possible scale, Mt/y | Class | Note |
|---|---:|---:|---:|---|---|---|
| Waste lime spread thinly, 5,000-25,000 ha | 248-257 humid; 310-322 arid | 79-82 humid; 116-117 arid | 12.7-14.5 humid; 17.5-19.9 arid | 0 shown | A | [reconciled](replication/reconcile_lime/README.md) |
| Farm microbes, if the effect is real | no removal shown | none can be given; about 224 if a gain of 0.5 t/ha/y is real | about 17 (13.8-30) | not shown | unproven | [rebuilt](replication/microbial/README.md) |
| Slag on a tidal shore | no net removal | about 130 (85 to no removal) | about 33 (18-126) | 1, assumed; about 560 km of new shore a year at best | A | [reconciled](replication/reconcile_slag/README.md) |
| Machine: humidity swing, into mineral waste | 1,518 | 365; 535 with a soaked sheet | 56; 100 with delivered desalinated water | 0.15 per site | A | [reconciled](replication/reconcile_lowest/README.md) |
| Machine: hydroxide film with waste lime | 1,068 | 219 | 77 | 0.15 per site; lime supply unknown | A | [reconciled](replication/reconcile_lowest/README.md) |
| Machine: solid amine, CO2 stored underground | 1,020 | 371 | 165; 213 with gas heat | 1,000 modeled, not shown buildable | A | [reconciled](replication/reconcile_amine/README.md) |
| Machine: hydroxide and kiln, CO2 stored underground | 390 | 249 | 184; 202 with fans | same | A | [reconciled](replication/reconcile_machine/README.md) |
| Alkaline wastewater no longer neutralized with acid, at 20,000 / 100,000 / 500,000 t/y | 290 / 189 / 163 | 68 / 19 / 6.4 | 31 / 10 / 3.6 | 0.0003-0.02 at the best works found; $27-87 if about 0.015 | A | [rebuilt](replication/effluent/README.md) |
| Recirculated leachate | no net removal | about 232 (140-340) | 13-17 | 0.1-0.4 | A | [rebuilt](replication/leachate/README.md) |
| Lime slurry in shallow pools, 5,000 ha | 1,749 or more | 124-398 humid; 268-542 dry (unlined to lined) | 13-41 humid; 22-49 dry (unlined) | at most 0.22 from lime located | A | [pools](pools/README.md) |
| Old lime heaps tilled in place | about 5,600 | about 240 | 22 humid; 26 dry | 0.01-0.1 | A | [rebuilt](replication/limeyards/README.md) |
| Tailings of one idle mine: thinner layers; tilled; enzyme or microbes | over 1,000; no useful removal; none | 350 (220-865); 420; none shown | 33 (26-66); 44; 33, paper case | 0.01-0.035 if the mine reopens | A | [rebuilt](replication/tailings/README.md) |
| Estonian oil-shale ash, worked in place | no useful removal | about 370 (200-420) | about 36 (28-67) | 0.006 central, 0.03 best; hypothetical | A | [rebuilt](replication/ash/README.md) |
| Red mud (bauxite residue) farmed where it is not now | 1,930 | 310 | 20, an unmeasured ceiling | 0.004 central, 0.04 best; 0 documented | A for calcite; not shown for dissolved soda | [checked](redteam2/industrial/README.md) |
| Ground slag in a power-station cooling outfall | none for an outfall | about 168 (122-332); about 210 in Korea | about 39 (33-83) | 0.03-0.08 per outfall | A | [reconciled](replication/reconcile_slag/README.md#the-cooling-water-variant) |
| Lime spread thinly and re-fired in a capturing kiln | 1,018 | 421 | 186 | 1, modeled | A | [rebuilt](replication/looping/README.md) |
| Quarry fines in rivers | net source | none can be given; about 470-810 | 25-43 | 0.05, assumed | A | [rebuilt](replication/riverfines/README.md) |
| Crushed rock on cropland | no net removal shown | about 417, a planning value (837 with the wait charged) | about 127 (180) | 1, assumed | A only if it reaches the sea | [rebuilt](replication/croprock/README.md) |
| Buried wood | 200-254, or no removal | 72-91; about 180 if branches decay as in landfill tests | 25-32 with free slash, 47 with bought wood | 1, hypothetical; at 0.01, central is 141 | B | [rebuilt](replication/biomass/README.md) |
| Buried straw, dry lined cell | no removal if wet | 158 | not built | 1, assumed | B | [rebuilt](replication/biomass/README.md) |
| Field-kiln biochar | 470-1,071, or no removal | 112 | 22; 26-39 with more soot or methane | 1, assumed | B | [rebuilt](replication/biomass/README.md) |
| Ocean iron, 100-year count | no removal | 161 | 16 | not established | B for the counted share, mostly C | [rebuilt](replication/ocean/README.md) |
| Ocean phosphate, if nitrogen fixers respond as assumed | none shown | 107 | 34 | not established | B in one model | [rebuilt](replication/ocean/README.md) |
| Mangroves restored for alkalinity export | no net removal | 1,150 | 49, on a modeled gain | 0.37 central, 0.24 best | unproven | [checked](redteam2/natural/README.md) |
| Forest regrowth: pasture in Acre; in Pará; cheapest modeled land (paper case) | 4,450; 6,870; 1,800 | 46; 67; 16 | 5.3; 10.6; 2.5 | no examined documented deployment at an expected $20 | C, which does not count under the test | [settled](replication/reconcile_forest/README.md) |

## Why: the cost limits

The [challenge note](challenge/README.md) lists seven limits. They are cost estimates, not proofs; physics does not forbid $5:

| Limit | What it costs or requires | Known exception |
|---|---|---|
| Gas handling | compress and inject: [$17-33](replication/ancillary/README.md) at 1 Mt/y | none found at that scale |
| Contact surface | $5 allows $2.1/m² for a hydroxide film | earth pools: [$13-41](pools/README.md) at best, unlined |
| Handling solids | $5 needs about 480 kg CO2 taken up per tonne moved; material that reacts only partly delivers less | treatment in place |
| Buying base | $196 of quicklime | none shown |
| Moving water | about 52,000 m³ per tonne; pumping it 2 m costs $27 | tides, ship wakes, existing flows |
| Fixed staff | about $4.9 at 100 kt/y | pooled programmes |
| Additionality (would the uptake have happened anyway?) | waste already absorbs CO2 or replaces limestone | an unused, unreacting stock |

**Law** is a further limit. Non-binding international resolutions confine ocean iron [to research](iron/README.md) and [ask](evidence/slag_seawater/README.md) the same of marine alkalinity work.

**What $5 would take.** The [conditions note](conditions/README.md) sets out, route by route, what $5 needs against today's evidence. In our models, 18 of the 25 rows already exceed $5 on costs such as compression, storage and monitoring, which better uptake would not remove. Only farm microbes would reach it on a single unmeasured effect, at best-case prices: 5.1 t CO2 per hectare a year, against a best published 1.43 in columns.

- *Smallest gaps:* the lowest favorable costs of thin lime, lime pools and leachate, with the project paying its own handling, are about 2.5 times $5. In our model, faster uptake alone [does not bring thin lime to $5](replication/reconcile_lime/README.md) if the project pays to move the lime, and the unused lime located so far is [at most 0.56 Mt/y](evidence/carbide_sites/README.md).
- *Machines:* 33-37 times without scarce waste. The ideal energy to separate and compress CO2 is about 200 kWh of bought energy a tonne, which costs under $5 only if power is cheaper than about $25 per MWh. With nothing else to pay, $5 allows about $67 of capital per tonne of yearly capacity, against $694 in the published plant's 2016 dollars (about $1,030 in 2025 dollars). With burial and monitoring free, the resin is still [7 to 16 times](replication/reconcile_lowest/README.md) $5, depending on water, and the waste-lime film 12 times.

**Learning at published rates does not close the gap.** From today's average price of $516, $5 needs [3,900 Gt](levers/learning/README.md) of cumulative removal if costs fall 15% per doubling. Published whole-system rates are 5-10%.

## If the target were higher

From the [roadmap](roadmap/README.md), on the reconciled figures.

| Target | Reached at best values | Reached at central values | Guessed chance that a 1 Mt/y operation runs at this cost before 2040 (two AI guesses) |
|---|---|---|---:|
| $200 | solid amine 165; hydroxide and kiln 184; lime looping 186 | no machine; thin lime, shore slag | 8%; 5% |
| $150 | cropland rock 127; waste-lime film 77; resin 56 | shore slag 130 (165 with a charge for delayed uptake); arid thin lime 116-117 | 3%; 2% |
| $100 | film and resin | humid thin lime only, 79-82 | 1.5%; 1% |
| $50 | shore slag 33; no machine | none | 0.4%; 0.2% |
| $20 | thin lime 13-20; microbes 17, removal unproven | none | 0.1%; 0.1% or less |

These are best and central costs; for expected costs see [the $20 page](target20/README.md). The chances are two models' judgments, not calculations. Wastewater, leachate, river fines and other small routes are left out, as are the lime pools; thin lime and microbes, though listed, have no known site either.

## What to do next

**Your decisions.** Nothing has been spent, and no one has been contacted.

1. **Target: decided on 31 December 2026.** The owner chose $20 as the average expected cost; what follows from that is on [the $20 page](target20/README.md#decisions-for-the-owner). The [options](roadmap/README.md) offered before that decision were:
   - *Keep $5:* nothing needs to be spent. The roadmap's first steps would be the wastewater records screen (about $5,000, 2 months; a [desk version](effluent_sites/README.md) has since found no site large enough, and a [sector-by-sector bound](alkali_bound/README.md) makes one for $20 very unlikely), then the idle-lime search ($9,000); we expect no site, and the test plan does not judge either worth its price for $5.
   - *Aim at $200 for a machine:* an engineer prices the hydroxide plant with quotes for its contactor and pellet reactor ($20,000, 1.5 months). The roadmap's stop mark is above $250, and the central figure on rebuilt after-capture lines is already about $260, so we expect the check to fail.
   - *Aim at $100 with thin lime:* search for idle waste lime in humid climates ($9,000, 1.5 months). A pass would serve only about 0.2 Mt/y, uptake is unmeasured, and the most lime located is in a dry region.
   - *Aim at $200 with cropland rock:* desk quotes and full trial data (about $15,000, 2 months, its author's guess). A pass is unlikely.
   - *Stop air capture.*
2. **Reviewer (still open):** whether to find a qualified person to check this study. No step is expected to produce a $20 route; a qualified review is the cheapest check of the study itself, and the choice is yours. The [packet](review/README.md) needs about two hours; its [second part](review/target20.md) covers the $20 target.
3. **Download: approved and done.** The [microbe re-analysis](microbial/reanalysis/README.md) was run on the one free file ([Zenodo record 15215207](https://zenodo.org/records/15215207), CC BY 4.0). It gave no registered verdict: one field holds both treatments, and the script's own check stopped it. An [exploratory analysis](microbial/fieldcheck/README.md) puts the gain at 1.5 t CO2/ha/y, with a 95% interval from -12.4 to 15.3. The effect is still unproven.

**No paid test in the [test plan](tests/README.md) is worth its price for the $5 question.** Below the plan's line, a pass cannot leave $10 or less. Costs are assumed.

| Test, in the plan's order | Cost, time | Stop mark | What a pass leaves, on paper |
|---|---|---|---|
| 1. Wastewater records screen ([on hold](evidence/effluents/README.md); [desk version done](effluent_sites/README.md), no site) | $5k, 2 months | no site of about 100,000 t CO2/y | about $10 at that size; $5 at 281,000 |
| 2. A year of field titration, only if test 1 finds a site | $150k, 14 months | same | same |
| 3. [Microbe re-analysis](microbial/reanalysis/README.md) (below the plan's line): **run, no registered verdict** | free, done | upper bound of the gain below 4.8 t/ha/y | nothing settled; a pass would have left about $12 |
| 4. Paper trail for idle waste lime (below the line; partly done) | $9k, 1.5 months | none above 0.4 Mt/y and 500 ha | thin lime $12.7-20; the waste-lime film with every lever, about $20 |
| 5. Dissolution of river fines (below the line) | $25k, 4 months | under half dissolves | $25-43 |

The project's amine graft test ranks low for $5: the plant it was designed for already exceeds $5 before equipment.

## If the rules were different

- **Storage for a century (class B).** [Buried wood or field biochar](replication/biomass/README.md) might cost about $70-180 per net tonne centrally, and $22-32 on favorable inputs at 1 Mt/y; neither reaches $5 or $20. If buried wood decays as slowly as tree stems, the central figure is [$72-91, not about $130 (assumed scales) or $249 (none assumed)](frontier/README.md). No source supports it at 10 Mt/y. Under a 1,000-year test no buried wood is demonstrated and about 17% of biochar's carbon counts.
- **Ocean nutrients.** On a 100-year count (class B in part), [iron, phosphate and urea](replication/ocean/README.md) cost $161, $107 and $270 centrally and $16, $34 and $110 at best. Counted for 1,000 years, iron removes nothing centrally; its best, $25, is not shown to be class A. No defensible ocean case reaches $5 in any class.
- **Storage for decades (class C).** An earlier version said forest regrowth "would pass" $5. That [does not hold](replication/reconcile_forest/README.md): only the floor with every input favorable on modeled land with no site reaches $5 or less. Central figures are about $46 and $67 on priced Brazilian pasture and $16 on modeled land with no site. Expected costs are about [$77 (range $51-114), $117 and $29](standing_e20/README.md), with re-clearing of paid land inferred from satellite studies, not measured. The [best programme design](forest_design/README.md), with [survival of regrowth since inferred](standing_e20/README.md), is expected to cost about $58 in Acre ($42-82), up from $48 at its assumed loss rate. Real programmes report $11-31 of partial costs; rebuilt with all costs and only the carbon still standing at 30 years, they come to about $77-92 per tonne still standing at 30 years if payment stops when their records end (each uncertain by about a factor of two; $45-83 at the older assumed loss).
- **Avoided emissions.** Waste lime in cement [would pass on one company's account, not rechecked](frontier/README.md), though it removes nothing.

## Relation to the project's earlier work

The earlier [air-capture studies](../AIR.md) set $5-class targets for a plant that delivers CO2 at 15 MPa, and [counted costs only up to the plant gate](../README.md). Their lowest modeled cost per net tonne stored was $639-1,271. Designs and boundaries differ, so the two sets are not comparable.

## How this was checked, and limits

Each note was written by one Claude model and attacked by the other, unless the index says otherwise. Then a second model rebuilt eighteen headline figures without seeing the study's workings: four machines, costs after capture and thirteen other routes. Each was then checked. The [lime pools](pools/README.md) and the [cooling-water slag](replication/reconcile_slag/README.md#the-cooling-water-variant) were costed and checked but not rebuilt blind.

| Figure | What the rebuild found |
|---|---|
| [Hydroxide and kiln](replication/reconcile_machine/README.md) | The study left out about a fifth of the plant's direct cost; the rebuild left out tax, insurance and construction interest. |
| [Solid amine](replication/reconcile_amine/README.md) | Both left out electrical, water, site and building costs; sorbent was too cheap. |
| [Humidity-swing resin and waste-lime film](replication/reconcile_lowest/README.md) | Slag haulage was free in the resin's best case; buildings and other equipment were missing from the film. |
| [Thin lime](replication/reconcile_lime/README.md) | Moving the lime was undercharged; the gain from mixing was too high. |
| [Shore slag](replication/reconcile_slag/README.md) | Hauling was too cheap; placing and crushing were missing. |
| [Farm microbes](replication/microbial/README.md) | The central gain has no independent support. |
| [Costs after capture](replication/ancillary/README.md) | Compression and storage were too low; in-place monitoring held at 1 Mt/y. |
| [Wastewater](replication/effluent/README.md) | Monitoring and closure were too low, so the site must be larger. |
| [Leachate](replication/leachate/README.md) | Measured water is weaker than assumed; the fee was for a larger scale. |
| [Old lime heaps](replication/limeyards/README.md) | Uptake and the registry fee were too favorable. |
| [River fines](replication/riverfines/README.md) | Milling, fees, permits and strong-acid losses were missing. |
| [Cropland rock](replication/croprock/README.md) | The central case had no losses after weathering. |
| [Mine tailings](replication/tailings/README.md) | The assumed gain was too large and is unmeasured at any mine. |
| [Lime and magnesia looping](replication/looping/README.md) | The published low cost omits storage; measured uptake is far slower. |
| [Estonian ash](replication/ash/README.md) | Depth and area were too large, passes too few. |
| [Buried biomass and biochar](replication/biomass/README.md) | Burial ignored methane; biochar held. |
| [Ocean nutrients](replication/ocean/README.md) | Low figures stacked every best input. |

**The pattern matters most.** Models left out whole cost blocks, and favorable cases rested on free handling. The best figure rose in every case except cropland rock and field biochar, which stayed about the same. No central figure fell. No honest central cost remains for farm microbes, river fines, enzymes on tailings, or ocean iron on a 1,000-year count.

**Not rebuilt**, and why each matters little: [soil carbon](bio/README.md) (class C does not count; forest regrowth has since been [rebuilt](replication/reconcile_forest/README.md)); the [sweep's](sweep/README.md) first-pass screens (none passes $5); soda-lake brine and demolition-concrete fines in [hybrids](hybrids/README.md) and [korea](korea/README.md) (their notes put the credible figures at about $30 and $115); [tilled steel slag](inplace/README.md) ($220 central, $24 favorable); and tilling of other mine wastes (the rebuilt case costs $44 at best).

An audit logs [936 comparisons](consistency.csv) between notes: 293 agree, 290 differ for a stated reason, 353 are stale, and none is left in conflict. The second and third adversarial rounds priced ten unexamined routes, each checked by the other model; none reached $20 or less on evidence (red mud's $20 is an unmeasured ceiling), and no engineered one reached $100. A [harness](verify_all.py) reruns every script. The statuses in [summary.csv](summary.csv) come from a full run on the evening of 2 January 2027 (begun about 18:24 KST) with later reruns of only the notes that had changed; they read 177 of 178 note folders reproduced and one, the microbe re-analysis, [stops by design](known_stops.csv). A later full run in a clean copy (ended 22:34 KST) found 175 reproduced, two needing a field-data file that is not redistributed, and one different, [iceland5_s20](iceland5_s20/README.md): a note it reads had been corrected after it was last run. It has since been re-run by its author, checked, and reproduced here. The [index](INDEX.md) lists 183 rows; folders with no script (the four `evidence/` notes on slag, waste lime, tailings and ash, `evidence/verification_t3`, `evidence/verification_s20`, the review packet and the catalogue pages) have nothing to rerun. The merged ledger has 2863 rows from 150 notes, of which [363](superseded.csv) are marked as replaced by a later rebuild. `standing_s20/ratios.csv` still reads yes for thin layers at Dumont; that figure is withdrawn, and the merged listing marks the row as replaced by [newmine_s20](newmine_s20/README.md), which does not pass. In the 3 % notes (`_t3`), the current-cost, floor and if-it-works rows stay in the ledger but are [flagged](row_flags.csv) as baseline, floor or paper design, not cost estimates, and are left out of the threshold listing, the at-or-below counts and the summary's cost columns.

- **This is weak verification.** Two models from one developer may share blind spots, and most uptake figures are assumed.
- **The corrections were large.** At best, solid amine went from $90 to $165 and thin lime from $5.1 to $12.7. The [review packet](review/README.md) lists every change.
- **Important sources would not open:** the US National Academies reports (2019, 2022), IPCC AR6 WGIII chapter 12 and Wilson 2014 on Mount Keith.
- **Price years are only partly settled:** some machine inputs state [no year](basis/README.md).

## Reproduce

`python3 -B verify_all.py`
