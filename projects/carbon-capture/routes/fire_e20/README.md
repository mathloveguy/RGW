# Early, cooler savanna fires: removal only, the deeper note

**AI model results from desk work. Nothing was measured by us, nobody was contacted, and no expert has reviewed this.**

**Result.** On new high-rainfall savanna in northern Australia the expected cost is about **$38 per net tonne** removed (about $14 if allowed and working, floor $2.0), well above $20 and in line with the [$37 of the broader note](../cells_e20/README.md). It is removal from the air, but only for **decades** (class C), it lasts only while the burning goes on, and no project has measured it.

*Checked and corrected by the second AI model (first version: $26.5); see [the check](#independent-check-1-january-2027-second-ai-session).*

1 January 2027. 2025 US dollars, all spending divided by all tonnes, 200,000 draws, refusals and failures included. Only extra carbon in dead wood, litter and live trees counts, standing at year 30 and discounted by the year gained. Avoided methane and nitrous oxide are **not removal** and earn nothing. Soil and charcoal carbon are left out. Tags: [S] opened source, [D] derived, [A] assumed, [U] unverified. Rebuild: `python3 -B fire_e20.py` (about a minute); [inputs.csv](inputs.csv), [results.csv](results.csv), [sensitivity.csv](sensitivity.csv).

## Design

Rangers burn savanna not yet in any project early in the dry season, by helicopter and on foot, for 30 years, about 1 million hectares at a time. All are **paper cases**: operations are real, the new project is not.

| Region | Floor | Central | Allowed and working | Expected | 10th percentile | Draws at $20 or less |
|---|---:|---:|---:|---:|---:|---:|
| Northern Australia, over 1,000 mm rain, in no project (15.7 Mha) | 2.02 | 11.8 | 14.1 | **37.7** | 12.2 | 23% |
| Northern Australia, 600-1,000 mm (about 70 Mha, rough) | 2.65 | 27.6 | 31.8 | **71.1** | 26.2 | 4% |
| Southern African savanna and miombo (area not established) | 1.92 | 14.9 | 17.4 | **46.1** | 16.8 | 13% |

At least 68% of draws remove nothing. The floor, every input at its good end, is not reachable in practice.

**Supply** in the wet zone: about 2.3 Mt a year if all worked, 0.7 Mt with failures [D on A]; none at an expected $20.

## What the sources say

- **Dead wood and litter.** A [model](https://connectsci.au/wf/article/25/12/1252/109754/Dead-organic-matter-and-the-dynamics-of-carbon-and) (abstract only) gains 85 times the yearly abatement, about 5 t CO2 a hectare [S, D]. [Long trials](https://connectsci.au/wf/article-split/35/6/WF26061/272655/Effects-of-fire-management-on-biomass-and-debris) hold 2.34 t C a hectare of dead wood and litter under early burning and 0.55 under late [S], but at different sites. Their ratios to unburned plots, which allow for that, give a gap of only about 0.56 t C, or 2 t CO2 [D]. We use 0.7 to 5.2, middle 2.
- **Live trees.** A [demographic model](https://ris.cdu.edu.au/ws/portalfiles/portal/69835732/Ecological_Monographs_2023_Murphy_Using_a_demographic_model_to_project_the_long_term_effects_of_fire_management_on.pdf) fitted to field plots gives 5.4 t C a hectare over a century in the main woodland, 0.20 t CO2 a year, with a 95% interval of -0.6 to 10.2 t C; open woodland gains 1.2 [S]. We use -0.02 to 0.37, middle 0.16.
- **Trials are not a programme.** Early against late fire every time is a far larger contrast (49 against 8 t C of woody carbon) than a real shift in the mix, and site differences dominate [S]. The trials do not show a yearly rate.
- **Critique.** A [2024 paper](https://doi.org/10.1071/rj23049) finds project land burning earlier and hotter than other land [U, search summary]. We give 25% that no real gain results [A].
- **Change that would come anyway.** A [2026 study of 41 projects](https://connectsci.au/wf/article/doi/10.1071/WF26030/279453/A-decade-of-change-fire-regime-shifts-following) finds late-season fire area down 71%, and about 23% on land in no project [D on S]. So we take 30% (10-40%) off the gain.
- **Rules.** Australia's [2026 method](https://www.legislation.gov.au/F2026L00431/asmade/2026-04-10/text/original/epub/OEBPS/document_1/document_1.html) now credits trees and dead matter, holds back 25% (25-year promise) or 5% (100-year), and needs land with no earlier project, or a transfer [S].

## Costs

The Arnhem Land company [ALFA's accounts](https://kkt.org.au/reports/alfa_annual_report_2023.pdf) show spending on subcontractors, staff and other items of A$4.2 million (year to June 2022) and A$9.6 million (2023, without A$2.76 million of one-time contract exit fees), on about 8.6 million hectares: **A$0.48-1.12 a hectare a year** [D on S]. We add a factor of 1 to 2 (middle 1.5) for ranger costs met from grants or other programmes, and a landholder payment of $0-0.6 [A]. Sales prices of credits are not used as cost. A public budget for new land supports the total: [Central Cape York](https://www.qld.gov.au/environment/climate/climate-change/land-restoration-fund/funded-projects/project-details?project=158946), A$28.85 million for 15 years on almost 1 million hectares, or about A$1.9 a hectare a year [D on S].

Enrolled projects already burn for their avoided gases, so a tree sink they gain is **not additional**, even if the new method credits it. Only new burning counts. Avoidance credits alone earn about A$1.74 a hectare [S, Murphy], more than the running cost, so we give only an even chance that new land would not have been enrolled anyway [A].

## What carries the wet-zone figure

Expected cost with one change:

| Change | Expected |
|---|---:|
| As modeled | 37.7 |
| Gain shown real | 28.3 |
| Land shown to need this money | 18.8 |
| Both shown | 14.2 |
| Gain real with chance 0.5 | 56.6 |
| Would not happen anyway with chance 0.3 | 62.7 |
| Would not happen anyway with chance 0.6 | 31.4 |
| No live-tree gain | 97 |
| No dead-matter gain | 58.2 |
| Both gains halved | 72.6 |
| Running cost and payment doubled | 59.5 |
| Cape York budget as the running cost | 41.4 |
| Every ALFA dollar of 2023, all grants, counted as cost | 54.4 |

Three things carry it: **whether it would have happened anyway** (judged); **live trees**, the larger part (3.4 of the central 4.57 t CO2 a hectare at year 30 [D], from a model whose interval includes zero); and **running cost**.

## Shape in time

Dead matter fills within about 25 years; trees keep gaining for one to two centuries, slowly. The burning must go on to hold either. If it stops at year 30 [A: dead matter falls back over about 10 years, extra trees over about 50], 70% of the gain is left at year 40, 53% at year 50 and 18% at year 100. Per tonne still standing then, the expected cost is $54, $71 and $208. So this is **not durable removal**. Keeping it means paying for burning without end.

## Other savannas

- **Southern Africa.** Early burning is proposed as a carbon method, but we read no paired carbon-stock trial and no fire-project cost. People already burn early in places. We give a 45% chance that the gain transfers [A]; the figure is a guess.
- **Brazil (Cerrado).** Not priced. We found modeled emission effects and no measured woody-carbon gain per hectare; higher early-season emission factors may offset part of the avoidance [U].

## How sure is the removal

That less severe fire leaves more dead wood and trees is measured on plots. That a programme adds the assumed amount across a landscape is **not measured anywhere we read**: both sink figures are models. Our 75% that it is real is judgment.

**Measurement that would settle it:** plots on new project land and matched land outside, with satellite fire histories, for ten years or more. Dead matter should show within about five; a tree gain of 0.05 t C a year is likely too small to see that soon [A]. A perfect early test with a $1 million price [A] and building only if it passes gives $30.4, still above $20. Showing why the land is not yet enrolled matters as much and is cheaper.

## Changed after a first result

- The ranger-cost factor's middle went from 1.3 to 1.5, on ALFA's grant breakdown: wet zone expected 26.0 to 26.5.
- The check then moved it to 37.7 (below).

## Limits

- Chances and most spreads are judgment. Floors are rough to a factor of two.
- The tree gain is taken as even over the century.
- The dead-matter model and the 2024 critique were not read in full; the Australian environment department's site refused access; the method guide needs a download ([sources.csv](sources.csv)).
- Smoke from early burning harms health ([authors' account](https://theconversation.com/unacceptable-costs-savanna-burning-under-australias-carbon-credit-scheme-is-harming-human-health-186778)); not priced.

## Independent check (1 January 2027, second AI session)

AI check, not expert review. The figures above are the corrected ones.

**Confirmed.** As received, two reruns were byte-identical. Counting follows [standing_e20](../standing_e20/README.md): cost and growth discounted at 7.5%, carbon still standing at year 30, refusals and failures paid for. Avoided gases earn nothing. Murphy's tree figures, intervals and near-straight early growth were re-read at source; so were ALFA's accounts. The accounts are **only part of the cost**: grants also pay rangers, and government ranger wages are not visible there. The factor of 1.5 covers the ranger share of the grants; the Cape York budget, found in this check, agrees with the total. Costs were not changed.

| Input (wet zone) | Before | After | Why |
|---|---|---|---|
| Dead matter, t CO2/ha | 1, 3, 5.2 | 0.7, 2, 5.2 | The trials' raw gap mixes different sites; their ratios give about 2 |
| Change that would come anyway | none | 10, 30, 40% | Late fires also fell on land in no project |
| Tree gain, low end | 0 | -0.02 | The source's interval includes a loss |
| Land in no project, Mha | 13.5 | 15.7 | Mapped figure read; 9.2 of it is in Queensland |

Wet zone: floor 1.92 -> 2.02; central 7.53 -> 11.8; allowed and working 9.87 -> 14.1; **expected 26.5 -> 37.7**. Dry zone 49.2 -> 71.1; southern Africa 38.2 -> 46.1 (same changes, judged there). The change that would come anyway does most: without it, $28.5.

**Why this note and cells_e20 agree ($38 and $37).** Both now use the same field evidence on dead matter and the same share that would come anyway. Three differences remain and nearly cancel. Trees are higher here, from the full paper (with the other note's range, $47 here). Running cost is higher here, from accounts. The chance that the land needs this money is 50% here, 60% there ($31.4 here at 60%). I keep 50%: projects now hold about two thirds of the zone, and the 2026 method pays for the carbon as well, so more land may enroll without this money. No source read says why the rest has not. The agreement is partly luck, not independent proof.

**How sure is the removal?** That milder fire leaves more trees and dead wood on plots: fairly sure. The size on a managed landscape: not known. It has never been measured, trees are about three quarters of it, and their modeled gain could be zero. Projects mainly shift fires earlier rather than prevent them: their drop in total burnt area against other land was 8%, not statistically clear.

**What could double or halve it.** Half: showing both that the gain is real and that the land needs the money ($14.2). Double: gains half as large ($72.6), or a 30% chance that the land needs the money ($62.7).

**For the summary page:** Early, cooler savanna burning on new land in northern Australia is a paper case with an expected cost of about $38 per net tonne, stores carbon only for decades and only while the burning continues, and its gain has never been measured on a managed landscape.

*1 January 2027, later:* a [re-examination of the two judged inputs](../fire_evidence_e20/README.md), checked by the second AI model, moves the wet-zone expected cost from $37.7 to about **$40-55 per net tonne** (carried: $46); the figures above are not revised.
