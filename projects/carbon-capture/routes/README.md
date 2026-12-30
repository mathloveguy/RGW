# Can CO2 be removed from ordinary air for $5 a tonne, everything included?

**Short answer: not with anything we examined.** Nothing with a known site reaches $5 a tonne on figures rebuilt by a second AI model. The one rebuilt route below $5 that pays for its own material handling is a hypothetical [wastewater site](replication/effluent/README.md) over five times larger than any we could document. With every main input favorable, the next lowest are about $13-20 for [thin waste lime](replication/reconcile_lime/README.md), $13-17 for [leachate](replication/leachate/README.md), $13-35 for unlined [lime pools](pools/README.md) and $17 for [farm microbes](replication/microbial/README.md), whose effect is unproven. Machines that need no scarce waste cost, on [middle assumptions](frontier/README.md), about $250 (hydroxide and kiln) or $370 (solid amine); $165 with every input favorable; and $390 on documented values for the cheaper design. No plant has shown any of this. It is one night of AI desk work: nothing was measured and no expert has checked it. Your decisions are under [What to do next](#what-to-do-next).

31 December 2026. Two AI models wrote the 65 notes listed in the [index](INDEX.md), and cross-checked most of them. Experts should start with the [review packet](review/README.md).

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

**Which figures this page uses.** Where a second model rebuilt a figure, this page uses the settled one, in 2025 dollars. The original notes keep their own, mostly lower figures; [basis](basis/README.md) lists the earlier machine totals, and [how this was checked](#how-this-was-checked-and-limits) shows the largest changes. Routes not rebuilt are marked; expect them to be too low.

## The answer

1. **No route with a known site removes CO2 from ambient air and stores it durably for $5 or less**, in the documented, central or best case. This does not prove that none can. A [completeness audit](coverage/README.md), a [second sweep](sweep/README.md) and a [last adversarial attempt](redteam/README.md) found none. No [published source](claims/README.md) found shows a measured all-in cost at or below $5.
   - *Machines: high confidence, for the designs examined.* Even on the most favorable inputs, our models give [$37](replication/reconcile_lowest/README.md) for capture alone, before storage and monitoring, or [$135](replication/reconcile_amine/README.md) without scarce waste. These are model results, not floors.
   - *Waste and biological routes: moderate confidence.* Sites, uptake data and lawful practice are missing, and moving material is costly.
2. **Only one rebuilt route stays at or below $10 with the project paying its own handling, and it has no site.** The lowest cases, with every main input favorable, are:
   - *Alkaline wastewater no longer neutralized with acid:* [$31 at 20,000 t of CO2 a year, $10 at 100,000 and $3.6 at 500,000](replication/effluent/README.md); central $68, $19 and $6.4. At best, $5 needs one site of about 281,000 t/y. That includes the fee a carbon registry charges to certify each tonne. It also needs consent to discharge above the permitted pH. No documented stream exceeds 50,000. The one real works found, in Italy, would cost $27-87 for an estimated 15,000-24,000 t/y; its tonnage may be far smaller. *Not counted in the $5 test:* a works would save acid worth an estimated $132-198 per tonne of CO2, at an assumed acid price. That is why a works might act if its permit allowed, and it weakens any claim that the uptake needs a carbon payment.
   - *Waste lime* (a leftover from making acetylene) spread thinly on open ground: [$12.7-14.5 in a humid climate, $17.5-19.9 in a dry one](replication/reconcile_lime/README.md). Central is $79-82 and $116-117, uncertain by about 2.5 times either way. Only if the lime plant delivers to the field edge at its own cost is favorable $9.6-12.3 humid and $13.5-17.7 dry. No site is known.
   - *Farm microbes:* about [$17](replication/microbial/README.md) if the seller's column result (1.43 t CO2 per hectare) held in fields every year; $5 needs about 5.1. No independent test has shown the effect, so there is no honest central cost.
   - *Steel slag on a tidal shore:* about [$33](replication/reconcile_slag/README.md) if half of it reacts in ten years, a judgment.
   - *Recirculated leachate* of slag heaps: [$13-17](replication/leachate/README.md) at the 0.1-0.4 Mt/y it could reach. No water strength brings it to $5.
   - *Waste-lime slurry in shallow pools:* [$13-35 humid, $22-44 dry](pools/README.md) unlined, by the price of earthworks, and about $50-140 with the liner Chinese rules appear to require. $5 would need over four times the uptake of flat lime water.
   - *Old lime heaps, tilled where they lie:* [$22-26](replication/limeyards/README.md), about $240 central, on perhaps 0.01-0.1 Mt/y. The registry fee alone is about $8 at that scale. $5 needs about 620 t CO2 per hectare a year, against 92 in the best model; nobody has measured a worked yard.
   - *Quarry fines in rivers:* [$25-43](replication/riverfines/README.md), but most of the effect is CO2 kept from leaving the river, which counts for nothing if only CO2 entering from the air is counted.
   - Where a cement kiln can take unused lime, it [should go there first](inplace/README.md): that avoids at least as much CO2, but is not removal.
3. **The lowest machine designs on paper need waste nobody has shown to be available.** A humidity-swing resin costs [$56 to $100](replication/reconcile_lowest/README.md), depending on the price of clean water in desert-dry air, and a hydroxide film on waste lime $77. Without such waste the best cases are [$165](replication/reconcile_amine/README.md) for solid amine, given cheap low-carbon heat ($213 with gas), and [$184](replication/reconcile_machine/README.md) for hydroxide and kiln, given a wind-driven contactor nobody has built ($202 with fans). Neither reaches $100 on inputs we can defend. [Magnesia looping](replication/looping/README.md), a kiln design with a lower published model cost, was rebuilt tonight, check pending.
4. **Figures at or below $5 exist on paper, and none is a pass.** The [merged ledger](ledger.csv) has 46 such rows as written, and [all are flagged](row_flags.csv). After the rebuilds [26 are still current](superseded.csv): 11 partial costs, 8 paper cases, 4 with non-durable carbon, 2 that stack every best input and 1 that is not air capture.
   - Thin lime falls just under $5 ([$4.98](replication/reconcile_lime/README.md), humid, 25,000 ha) and shore slag to [$4.2](replication/reconcile_slag/README.md) only if others pay for all delivery and placing. We count a haul as free only if it replaces an equal trip.
   - A published [$3.58](iron/README.md) claim for ocean iron omits logistics and monitoring. With them it is $11 or more.
5. **At 1 Mt/y, the costs after capture alone exceed $5 for routes that compress and inject CO2: about [$17-33](replication/ancillary/README.md) per tonne stored.** Routes that store CO2 in place pay about $2-6 for monitoring and registry, so sometimes above $5, and $8-17 at 100 kt/y.
6. **What paper models allow instead, for machines at 1 Mt/y and above, is about [$250](frontier/README.md) on middle assumptions for hydroxide and kiln** and $370 for solid amine; $165 with every input favorable; and $390 on documented values for the cheaper design. Admitting [crushed rock on cropland](replication/croprock/README.md) would lower only the best figure, to about $127; we leave it out because no field trial shows the weathering this needs. Machine totals still use our older after-capture lines; the [rebuilt ones](replication/ancillary/README.md) would put the hydroxide central near $260. The average disclosed price of air-capture removal is [$516](claims/README.md). Published forecasts for air-capture machines at 1 Gt/y have median costs of [$372-408](basis/README.md), with $124 the lowest. *Documented* supply at up to $20 is about [0.09 Mt/y](frontier/README.md), on best values only: tailings at one idle mine ($11.6 best, $222 central) and ash at one site ($17.8, $135). Both are under review.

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
| Alkaline wastewater no longer neutralized with acid, at 20,000 / 100,000 / 500,000 t/y | 290 / 189 / 163 | 68 / 19 / 6.4 | 31 / 10 / 3.6 | 0.015-0.024 at the one works found, at $27-87 | A | [rebuilt](replication/effluent/README.md) |
| Recirculated leachate | no net removal | about 232 (140-340) | 13-17 | 0.1-0.4 | A | [rebuilt](replication/leachate/README.md) |
| Lime slurry in shallow pools, 5,000 ha | 1,580 or more | 295 humid; 439 dry (lined) | 13-35 humid; 22-44 dry (unlined) | at most 0.22 from lime located | A | [pools](pools/README.md) |
| Old lime heaps tilled in place | about 5,600 | about 240 | 22 humid; 26 dry | 0.01-0.1 | A | [rebuilt](replication/limeyards/README.md) |
| Mine tailings in thinner layers, one idle mine | over 1,000 | 222 | 11.6 | 0.01-0.06 | A | [under review](replication/tailings/README.md); rebuilt tonight, check pending |
| Quarry fines in rivers | net source | none can be given; about 470-810 | 25-43 | 0.05, assumed | A | [rebuilt](replication/riverfines/README.md) |
| Crushed rock on cropland | no net removal shown | about 417, a planning value (837 with the wait charged) | about 127 (180) | 1, assumed | A only if it reaches the sea | [rebuilt](replication/croprock/README.md) |
| Buried crop or wood residue, without monitoring (adds about 12) | 200 | 55 | 39 | 1,000 from one review's phrase | B | [under review](frontier/README.md) |
| Field-kiln biochar | 1,071 | 100 | 23 | 0.2 | B | [under review](biochar/README.md) |
| Forest regrowth | one project 10.7-11.8 | none given | 5 or less in a model | 40-70 modeled | C, which does not count under the test | [not rebuilt](bio/README.md) |

## Why: the cost limits

The [challenge note](challenge/README.md) lists seven limits:

| Limit | What it costs or requires | Known exception |
|---|---|---|
| Gas handling | compress and inject: [$17-33](replication/ancillary/README.md) at 1 Mt/y | none found at that scale |
| Contact surface | $5 allows $2.1/m² for a hydroxide film | earth pools: [$13-35](pools/README.md) at best, unlined |
| Handling solids | about 480 kg CO2 per tonne moved, less if it reacts partly | treatment in place |
| Buying base | $196 of quicklime | none shown |
| Moving water | about 52,000 m³ per tonne; pumping it 2 m costs $27 | tides, ship wakes, existing flows |
| Fixed staff | about $4.9 at 100 kt/y | pooled programmes |
| Additionality (would the uptake have happened anyway?) | waste already absorbs CO2 or replaces limestone | an unused, unreacting stock |

**Law** is a further limit. Non-binding international resolutions confine ocean iron [to research](iron/README.md) and [ask](evidence/slag_seawater/README.md) the same of marine alkalinity work. One unlined store of waste lime in China was [ordered removed](evidence/carbide_sites/README.md).

**What $5 would take.** Even with burial and monitoring free, the lowest designs are far above $5: the resin [7 to 16 times](replication/reconcile_lowest/README.md), depending on water, and the waste-lime film 12 times. Thin lime cannot reach $5 through faster uptake alone; [someone else must pay](replication/reconcile_lime/README.md) for moving the lime. The unused lime located so far is [at most 0.56 Mt/y](evidence/carbide_sites/README.md).

**Learning does not close the gap.** From today's average price of $516, $5 needs [3,900 Gt](levers/learning/README.md) of cumulative removal if costs fall 15% per doubling. Published whole-system rates are 5-10%.

## If the target were higher

From the [roadmap](roadmap/README.md), on the reconciled figures.

| Target | Reached at best values | Reached at central values | Guessed chance that a 1 Mt/y operation runs at this cost before 2040 (two AI guesses) |
|---|---|---|---:|
| $200 | solid amine 165; hydroxide 184 | no machine; thin lime, shore slag | 8%; 5% |
| $150 | cropland rock 127; waste-lime film 77; resin 56 | shore slag 130 (165 with a charge for delayed uptake); arid thin lime 116-117 | 3%; 2% |
| $100 | film and resin | humid thin lime only, 79-82 | 1.5%; 1% |
| $50 | shore slag 33; no machine | none | 0.4%; 0.2% |
| $20 | thin lime 13-20; microbes 17, removal unproven | none | 0.1%; 0.1% or less |

The chances are two models' judgments, not calculations. Routes too small or without a site, such as wastewater and leachate, are left out. A "$5 for capture only" target would mean about $23-29 all-in with burial; no machine is near it.

## What to do next

**Your decisions.** Nothing has been spent, and no one has been contacted.

1. **Target** ([options](roadmap/README.md); none is recommended there).
   - *Keep $5:* nothing needs to be spent. If you keep it anyway, the one step left is the wastewater records screen (about $5,000, 2 months). We expect it to find no site, and the test plan does not judge it worth its price.
   - *Aim at $200 for a machine:* an engineer prices the hydroxide plant with quotes for its contactor and pellet reactor ($20,000, 1.5 months). The roadmap's stop mark is above $250, and the central figure on rebuilt after-capture lines is already about $260, so we expect the check to fail.
   - *Aim at $100 with thin lime:* search for idle waste lime in humid climates ($9,000, 1.5 months). A pass would serve only about 0.2 Mt/y, uptake is unmeasured, and the most lime located is in a dry region.
   - *Aim at $200 with cropland rock:* desk quotes and full trial data (about $15,000, 2 months, its author's guess). The evidence is the weakest here; a pass is unlikely.
   - *Stop air capture.*
2. **Reviewer:** whether to find a qualified person to check this study. We recommend this first, before any test. The packet needs about two hours.
3. **Download:** whether to approve one free file, `Field trial dataset.xlsx` (36.5 kB, [Zenodo record 15215207](https://zenodo.org/records/15215207), CC BY 4.0), for the [microbe re-analysis](microbial/reanalysis/README.md). The re-analysis is free and ready. It could close the microbe case (about a 40% chance if the true gain is zero), but the likeliest verdict is "hold", and none can show removal at $5.

**No paid test in the [test plan](tests/README.md) is worth its price for the $5 question.** Costs are assumed.

| Test | Cost, time | Stop mark | What a pass leaves, on paper |
|---|---|---|---|
| 1. Paper trail for idle waste lime (partly done) | $9k, 1.5 months | none above 0.4 Mt/y and 500 ha | thin lime $12.7-20; $7.3 only through an old waste-lime machine stack, not rebuilt |
| 2. Wastewater records screen ([on hold](evidence/effluents/README.md)) | $5k, 2 months | no site of about 100,000 t CO2/y | about $10 at that size; $5 at 281,000 |
| 3. Contactor sheets and lime lagoon | $35k, 4 months | either fails | the same $7.3, only if every other untested step also works |
| 4. Enzymes on mine tailings | $30k, 6 months | no gain | $8.8 on an assumed effect; rebuilt tonight, check pending |
| 5. Ocean carbon gained per unit of phosphate | $1.5M, 12 months | below 333 carbon atoms sunk per phosphorus atom | $4.7 on a stacked, unverified ratio; class B, not rebuilt |

The project's amine graft test ranks low for $5: the plant it was designed for already exceeds $5 before equipment.

## If the rules were different

The [frontier note](frontier/README.md) relaxed one rule at a time, but not on the rebuilt figures. Two results should survive the rebuilds. If storage for decades counted, forest regrowth would pass, at 40-70 Mt/y in a model. If avoided emissions counted, waste lime in cement would pass, though it removes nothing. No other single change admitted durable removal at a documented scale.

## Relation to the project's earlier work

The earlier [air-capture studies](../AIR.md) set $5-class targets for a plant that delivers CO2 at 15 MPa, and [counted costs only up to the plant gate](../README.md). Their lowest modeled cost per net tonne stored was $639-1,271. The designs and boundaries differ, so the two sets are not a before and after.

## How this was checked, and limits

Each note was written by one Claude model and attacked by the other, unless the index says otherwise. Then a second model rebuilt thirteen headline figures without seeing the study's workings: four machines, costs after capture and eight other routes. Each was then checked. A separate note costed the [lime pools](pools/README.md).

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
| [Old lime heaps](replication/limeyards/README.md) | Uptake and the registry fee were too favorable; 43 central and 5.7-9.8 best are withdrawn. |
| [River fines](replication/riverfines/README.md) | Milling, fees, permits and strong-acid losses were missing. |
| [Cropland rock](replication/croprock/README.md) | The central case had no losses after weathering. |

**The pattern matters most.** Models left out whole cost blocks and favorable cases rested on free handling. The favorable figure rose for every route except cropland rock (130 to 127), and two routes now have no honest central figure. Expect the same of figures still open: [mine tailings](replication/tailings/README.md) and [magnesia looping](replication/looping/README.md) (rebuilt tonight, check pending); the ash site, slag in cooling water, buried residue and biochar (being rebuilt); ocean iron and forests (not rebuilt).

An audit compared notes [191 times](consistency.csv). Three conflicts remain open: two about mine tailings at Mount Keith and one about how much carbide lime is already used. A [harness](verify_all.py) reruns every script: [56 of 57](summary.csv) reproduce their files, and the other writes nothing until its data file is supplied. The merged ledger has 547 rows from 47 notes.

- **This is weak verification.** Two models from one developer may share blind spots, and most uptake figures are assumed.
- **The corrections were large.** At best, shore slag went from $12 to $33, solid amine from $90 to $165 and thin lime from $5.1 to $12.7; centrally, shore slag went from $34 to about $130 and leachate from $102 to $232.
- **Important sources would not open:** the US National Academies reports (2019, 2022), IPCC AR6 WGIII chapter 12 and Wilson 2014 on Mount Keith.
- **Price years are only partly settled:** some machine inputs state [no year](basis/README.md).

## Reproduce

`python3 -B verify_all.py`
