# Savanna burning: is the gain real, and does the land need the money?

> **Later findings (1 January 2027):** waiting four years before paying might lower the expected cost to about $38 (30-50), only if others join the government scheme unpaid; $46 stands without that gate ([gate note](../fire_gate_e20/README.md)).

**AI model results from desk work. Nothing was measured by us, nobody was contacted, and no expert has reviewed this.**

**Result.** The expected cost of early, cooler burning on new northern Australian land is about **$40-55 per net tonne** (figure carried: $46; was $38), with wider ends of $35-115. It is still a **paper case**, storing carbon only for **decades** (class C) and only while burning goes on, and we found no measurement of the gain on a managed landscape.

*Corrected by the second AI model (first version: $55); see [the check](#independent-check-1-january-2027-second-ai-session).*

1 January 2027. 2025 US dollars, 200,000 draws, functions and all other inputs from [fire_e20](../fire_e20/README.md). Tags: [S] opened source, [D] derived, [A] assumed, [U] search summary only. Rebuild: `python3 -B fire_evidence_e20.py` (about a minute).

| Wet zone, $ per net tonne | Before | After |
|---|---:|---:|
| Floor | 2.02 | 2.02 |
| Central | 11.8 | 13.7 |
| Allowed and working | 14.1 | 14.9 |
| **Expected** | **37.7** | **46.4** |
| Good end (need 0.5, gain real 0.85) | | 35.2 |
| Need 0.5 to need 0.36 | | 40-55 |
| Bad end (need 0.2, gain real 0.65) | | 115 |

Only the need change: $43.8. Only the dead-wood change: $40.

## (a) The gain

**What is now well measured is the fire, not the carbon.** On [41 projects](https://connectsci.au/wf/article/doi/10.1071/WF26030/279453/A-decade-of-change-fire-regime-shifts-following) late-season burnt area fell 71% over ten years, in all 41 [S]. With the published severity shares, that cuts moderate fire by 47% and severe fire by 61% [D]. The [tree model](https://ris.cdu.edu.au/ws/portalfiles/portal/69835732/Ecological_Monographs_2023_Murphy_Using_a_demographic_model_to_project_the_long_term_effects_of_fire_management_on.pdf) assumed 44% and 53%, so its scenario is realistic. Other land made 25-37% of that change anyway [D], which supports the 30% already deducted.

| Evidence | Span | Trees | Dead wood |
|---|---|---|---|
| Model fitted to 236 Australian plots [S] | 3-24 years | +0.20 t CO2/ha/y; interval includes zero | not covered |
| 136 park plots, partly the same [U] | 10 years | about stable; worse with severe fire | - |
| Kakadu air photos, 50 sites [U] | 40 years | cover +5%; less where burned more | - |
| [Three trials](https://connectsci.au/wf/article-split/35/6/WF26061/272655/Effects-of-fire-management-on-biomass-and-debris) [S] | 17-30 years | early fire 0.87 of unburned, late 0.38 | fallen wood: late 0.68; early 0.54-1.15 |
| [Darwin lidar](https://bg.copernicus.org/articles/16/1493/2019/) [S] | 9 years | about 30 t C/ha early, 18 late; no survey before | - |
| [110 drier plots](https://connectsci.au/wf/article/33/10/WF24081/22184/Dynamics-of-standing-dead-wood-and-severe-fire-in) [S] | up to 12 years | growth 1.41 mm/y, below the 2.0 used earlier | standing dead wood unlikely to gain |
| [Niassa, Mozambique](https://connectsci.au/wf/article/34/5/WF24060/199835/Insights-on-the-dynamics-of-Miombo-woody), 50 plots [S] | 14 years | few fires: 0.7 t CO2/ha/y more than many fires | - |
| [Kruger](https://par.nsf.gov/servlets/purl/10343731), no fire at all [S] | 60+ years | 1.3 t CO2/ha/y, whole ecosystem | included |
| [Kruger, season](https://datadryad.org/dataset/doi:10.5061/dryad.wwpzgmsq7) [S] | since 1954 [U] | mid- and late-dry-season fire about equally bad (-44%, -45%) | - |

**Reading.** Most sources agree that milder and rarer fire leaves more trees; the size under a real programme is unmeasured. Niassa comes nearest, but it compares places with few and many fires and ignores elephants and farming, and projects barely cut total burning against other land (8%, not clear). Against the gain: [satellite work](https://connectsci.au/rj/article/46/1/RJ23049/73383/Climate-change-must-be-factored-into-savanna) finds fires on project land growing more intense after 2012 [S]. For it: on one Western Australian project severely burnt area fell from [28% to 9.8%](https://connectsci.au/wf/article/31/2/97/88896/The-sum-of-small-parts-changing-landscape-fire) a year [S]. We found no survey of trees or dead wood before and after any project.

**What we changed.** The dead-wood middle came from trials where *every* fire is late or *every* fire is early. Projects moved the late share of burning from about 79% to 27% [D], half that contrast. So the middle falls from 2.05 to 1.06 t CO2/ha and the low end from 0.7 to 0.35; the modeled high, 5.2, stays. **Trees and the 75% chance that the gain is real are unchanged**: no source measures them better.

## (b) The need

- **Who holds it.** The 15.7 Mha is all high-rainfall land in no project: Queensland 9.2, Northern Territory 5.5, Western Australia 1.0 [S]. It is **not all eligible**; some vegetation is excluded. So earlier supply figures are ceilings. We found no published split by holder, and nothing on defence land.
- **Parks** can hold projects [S] and some do: two inside Kakadu since 2016 [U]. Queensland has almost 1.8 Mha of jointly managed Cape York parks [U].
- **Pastoral leases** need state consent in Queensland [U]; in the Northern Territory projects cover 5% of lease area [U].
- **How it burns.** Late fire recurred less often on 44% of this land and more often on 25%, comparing 2000-2009 with 2015-2024 [S]. Some early burning is already paid by governments: [46,000 ha](https://www.capeyorknrm.com.au/post/wildfire-resilience) on 12 Cape York properties [S].
- **Why it is not enrolled: no source read says.**

**For need.** Enrollment stalled: 69% of the zone was in projects in a text drafted in 2019, about 67% in 2025 [S, D; definitions may differ]. Avoidance credits alone did not draw the rest. In three national parks, fire [mostly did not improve](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0143426) while the neighboring carbon project did (to 2014) [S].

**Against need.** Since April 2026 the government scheme pays for this same carbon. CSIRO modeling, as a news article reports it, of [180 Mt more over 25 years](https://nit.com.au/10-04-2026/23654/indigenous-led-fire-projects-set-for-major-carbon-credit-boost) is at most about 0.21 t a hectare a year if all of it fell on today's 34.9 Mha of projects (the article does not say which land): A$6 at A$29 a credit, on top of A$1.74, against a running cost near A$1.1 [D on S]. Within eight months [Fish River Gorge Block](https://cer.gov.au/schemes/australian-carbon-credit-unit-scheme/accu-project-and-contract-register/project/ERF212746) registered under the new carbon method, with no note of an earlier project [S]. Three other entries only replace older projects; one more chose avoidance credits alone.

**What we carry.** The first version gave 65% that the new rules draw the land (then a 15% chance that it still needs this money) and 35% that they do not (then 75%): 0.36. The old 0.5 **already counted the 2026 method**, all these weights are judgment, and one new registration in eight months is no sign of a rush. Neither value is supported over the other. We carry **0.43**, halfway, and the range **0.36-0.5** ($55-40) [A]. If the rules certainly draw the land: $133. If they certainly do not: $26.6.

## Cheapest campaign

1. **Need: about US$0.3 million, two years** [A]. Divide the 15.7 Mha into blocks by holder and eligibility. Follow the public register and published fire scars, and ask holders why they have not enrolled. Few registrations by 2028 means need; many means stop.
2. **Gain, first stage: about US$1.1 million, two years** [A]. Use old projects instead of waiting: along the borders of projects running 10-20 years, compare matched land inside and out. Twelve drone-lidar sites (A$0.91 million, sized on a [CSIRO project](https://gisera.csiro.au/wp-content/uploads/2023/08/GISERA-NT_B9_UAV-LiDAR-and-spaceborne-remote-sensing.pdf) of A$454,491 for at least six [S]), 400 dead-wood transects (A$0.4 million [A]), and the 126 tagged park plots measured again (A$0.29 million [A]).
3. **Trees: repeat after 10 years, about US$1 million more** [A].

**What it can and cannot show** [D on assumed spreads]. About 32 plots a side would show the modeled dead-wood gain; the trials' smaller gain needs about 750, so 400 transects can rule out the model but not confirm the smaller gain. Trees should gain only 0.3 t C/ha in ten years; seeing that takes about 1,500 tagged plots a side. So plots cannot settle the middle tree gain in ten years; only wide repeat lidar might.

| Outcome, expected $ per net tonne | Need shown | Need still unknown |
|---|---:|---:|
| Gain as modeled | 15.0 | 34.8 |
| Gain half | 28.9 | 67.1 |
| Trees only | 21.8 | 50.9 |
| Dead wood only | 43.2 | 100 |
| Gain not measured | 20.0 | 46.4 |

These leave out the test's cost. With it paid by one 1 Mha project, the need test alone gives $27.4 if right 8 times in 10 ($29.8 to $25.6 across the need range); both tests give $26.3. **The 8 in 10 is assumed**: at 7 in 10 the need test gives $32.1, at 6 in 10 $38.3, and watching registrations and asking holders may do no better. Perfect tests would give $20.7 and $18.1, but **perfect tests do not exist**: no one can observe what a holder would have done. The need test does nearly all the work, at under a third of the price. **Do it first.**

## Limits

- The need figure is judgment; $27 to $133 turns on it alone.
- Few blocks would pass the need test, so supply shrinks too.
- Many papers were read through a page reader that summarizes, some only in part; [U] items only as search summaries. Reports that might give fire by holder refused access ([sources.csv](sources.csv)).
- The 2020 tree dieback [U] and cyclones are only in the old "still standing" factor.
- The authors changed no design or input after their first result; the check changed the need value. One label was corrected (24 drone sites to 12); no figure moved.

## Independent check (1 January 2027, second AI session)

AI check, not expert review. The figures above are the corrected ones.

**Confirmed.** As received, a rerun reproduced every CSV. The script imports fire_e20's draws, project and simulation; its one new routine (test first) reproduces them when the test is switched off. **Dead wood:** the [trial paper](https://connectsci.au/wf/article-split/35/6/WF26061/272655/Effects-of-fire-management-on-biomass-and-debris) (Table 3) gives unburned stocks of 1.85 t C/ha dead wood and 1.39 litter; times its response ratios, the early-late gap is 0.56 t C = 2.05 t CO2, and 2.05 x 0.518 = 1.06. This uses interval midpoints, and the site means in the same table give a gap three times larger, which mixes different sites. Other ways move the result little: older ratios only (middle 0.84) $47; scaling by severe fire avoided, which also counts the smaller burnt area (middle 1.23), $45.9. The value stays. **2026 method:** it credits tree and dead-matter gains against a 20-year baseline, banks half of each year's gain and holds back 25% or 5%; [Fish River Gorge Block](https://cer.gov.au/schemes/australian-carbon-credit-unit-scheme/accu-project-and-contract-register/project/ERF212746) is registered under it. Extra income makes enrollment without our money **more** likely, so it can only lower the need; by how much is not known, and the A$6 a hectare is an upper-side estimate.

| Input or statement | Before | After | Why |
|---|---|---|---|
| Chance the land needs the money | 0.36 | 0.43 (0.36-0.5) | fire_e20's 0.5 already counted the 2026 method; no source fixes either |
| Expected, $ per net tonne | 55.4 | **46.4 (40-55)** | follows |
| Need test first, right 8 in 10 | 29.8 | 27.4 (32.1 at 7 in 10) | follows; accuracy is assumed |
| Source of the 180 Mt | "officials" | CSIRO, via a news article | as read |

**For the summary page:** Early, cooler savanna burning on new land in northern Australia is a paper case with an expected cost of about $40-55 per net tonne, stores carbon only for decades and only while burning continues, and its gain has never been measured on a managed landscape.

**Lowest decades-only figure?** At $46 it is still below forest regrowth ($58) and liana cutting (about $50-62), but **not clearly**: the upper end of its range overlaps them.
