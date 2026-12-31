# Review packet: two hours to check the $5 air-removal study

31 December 2026. **An AI model wrote this packet from the notes. It may misstate them; where they differ, the notes prevail.** It adds no new cost or uptake figure. No expert has reviewed any of this and nothing was measured. Costs are 2025 US dollars per net tonne of CO2, documented / central / best. Every rebuild is finished and checked.

**Fastest way in:** the [conditions note](../conditions/README.md) shows, one row per route, which input decides it and what $5, $10 and $20 would need. Its thresholds are AI arithmetic on the study's own models: attack them like everything else.

## 1. What is claimed

1. No route with a known site removes CO2 from ambient air and stores it durably for $5 or less, all costs included ([summary](../README.md)).
2. Machines fail with high confidence. Capture alone costs at least [$37, or $135 without scarce waste](../roadmap/README.md). All-in, machines without scarce waste cost about [$250](../frontier/README.md) centrally for hydroxide and kiln and $370 for solid amine; $165 at best; $390 on documented values for the cheaper design.
3. Waste and biological routes fail with moderate confidence, because sites, uptake data and lawful practice are missing.
4. Only one rebuilt figure at or below $5 has the project paying its own handling: a hypothetical [wastewater site](../replication/effluent/README.md) over five times larger than any documented. Documented supply at $20 or less is now [zero](../replication/ash/README.md). The lowest real places, best / central, are the one [wastewater works](../replication/effluent/README.md) (27 / 87), an idle mine's [tailings](../replication/tailings/README.md) (33 / 350) and [Estonian ash](../replication/ash/README.md) (36 / 370).
5. The next lowest, with every main input favorable, are [thin waste lime](../replication/reconcile_lime/README.md) at $12.7-20, [leachate](../replication/leachate/README.md) at $13-17, unlined [lime pools](../pools/README.md) at $13-41 (humid) and [farm microbes](../replication/microbial/README.md) at about $17, with no removal shown.

## 2. Four numbers to break

The answer rests on these. The choice is mine, and the last rebuilds did not change it.

**A. 281,000 t CO2 a year at one works.** That is the size at which wastewater no longer neutralized with acid reaches $5 at best (117,000 with no registry fee). No documented stream exceeds 50,000.
- *Ask:* does any single works spend about 400,000 t of sulfuric acid a year, or the equivalent, on dissolved hydroxide? Would a regulator let it stop?
- *Open:* the [rebuild](../replication/effluent/README.md), then a candidate works' discharge permit. For the one works found, see its [decree](https://va.mite.gov.it/File/Documento/574322), PDF p. 113.
- *If wrong:* one such site, with consent, overturns claim 1 on paper.

**B. $191 per net tonne: capture only, hydroxide and kiln machine, central.** It carries the $250. The study had [$142 and its blind rebuild $162](../replication/reconcile_machine/README.md).
- *Ask:* is the cost table read correctly, including $99.5M of $510M direct cost that the study had left out? Why does a government laboratory's design of the same process convert to about $316?
- *Open:* Table 3 of [Keith 2018](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf), then Exhibits 5-9 to 5-13 of the [laboratory study](https://netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSolventSystem_083122.pdf).
- *If wrong:* the planning figure moves. The $5 answer does not.

**C. CO2 taken up per square metre of fresh lime surface, per working pass.** The central case uses 43.7 t per hectare a year from about [six passes](../replication/reconcile_lime/quote.csv). Nobody has measured it on damp lime cake. The same physics sets [old lime heaps](../replication/limeyards/README.md) and [lime looping](../replication/looping/README.md).
- *Ask:* is that plausible outdoors, and can a 3 cm layer be re-worked at all?
- *Open:* the [reconciliation](../replication/reconcile_lime/README.md), then [Criado and Abanades](https://digital.csic.es/bitstream/10261/281328/1/Carbonation%20Rates_Criado.pdf).
- *If wrong:* half the uptake makes the $79 central $177; double makes it $40. Faster uptake alone does not reach $5 while the project pays to move the lime.

**D. 1.43 t CO2 per hectare: the best peer-reviewed gain from farm microbes, in columns.** $5 needs about [5.1 a year](../replication/microbial/README.md).
- *Ask:* is the seller's field result, 7.5 t, new carbonate from silicate, or an artefact of sampling depth and existing carbonate?
- *Open:* [Timmermann 2025](https://doi.org/10.1111/gcb.70216), then the prepared [re-analysis](../microbial/reanalysis/README.md).
- *If wrong:* a proven 5.1 t would reach $5 at best prices.

The ten-year reaction share of slag in seawater was a candidate. It is left out because even full reaction costs [$18](../replication/reconcile_slag/README.md). [Ocean iron](../replication/ocean/README.md) is left out because none of it is shown to last 1,000 years.

## 3. Decisive inputs

[`decisive_inputs.csv`](decisive_inputs.csv) lists 38, in my order of leverage, each with its source, who wrote and checked it, what the notes say if it is wrong, **the question to ask** and who could answer it. By class of the value used: 4 read in an opened source, 10 derived, 22 assumed or a study rule, 2 unverified. The other leading ones:

| Input and value used | Class | If it is wrong, the notes say | Note |
|---|---|---|---|
| Consent to discharge above the permitted pH: assumed | assumed | refused, worst case: $163-290 | [effluent](../replication/effluent/README.md) |
| Moving wet lime: project pays | assumed | $12.7 becomes $9.6 if dropped at the field edge, $4.98 if all free | [lime](../replication/reconcile_lime/README.md) |
| Flat lime-water uptake, 117 t/ha/y | derived | $10 needs 163; $5 needs 511 | [pools](../pools/README.md) |
| Registry fee at the scale a route can reach | opened | wastewater needs 117,000 t/y with none, 500,000 with the dearer one | [ancillary](../replication/ancillary/README.md) |
| Amine sorbent, 3 kg/t at $15/kg, best | assumed | $165 becomes $104 if free | [amine](../replication/reconcile_amine/README.md) |
| Resin water, 9 t per tonne of CO2 | derived | a soaked sheet needs about 40: $365 becomes $535 | [resin](../replication/reconcile_lowest/README.md) |
| Leachate alkalinity, not calcium: 2.4 mmol/L used per pass | assumed | $232 becomes $338 at 1.4 | [leachate](../replication/leachate/README.md) |
| River fines: share that is real air-to-water uptake | assumed | zero on a strict count | [river fines](../replication/riverfines/README.md) |
| Cropland rock weathered in 30 years, 70% central | assumed | best field trial: 16% over four yearly doses | [cropland](../replication/croprock/README.md) |
| Tilling old lime heaps: 83 t/ha/y net at best | derived | $5 needs about 620 gross | [lime heaps](../replication/limeyards/README.md) |
| Extra uptake from re-laying mine tailings: doubled at best | assumed | never measured at a mine; $33 best, $350 central | [tailings](../replication/tailings/README.md) |
| Compress and inject, $17-33 per tonne stored | derived | $9.1 with free power and no storage | [ancillary](../replication/ancillary/README.md) |

Withdrawn since the last version: 1.14 t/ha for microbes, $0.22 per tonne for placing lime, $1.31 for hauling slag without placing it, and effluent thresholds of 180,000 and 320,000 t.

## 4. What the checking found

Eighteen headline figures were rebuilt blind, without sight of the study's workings, then checked and corrected in a separate session. Two more, marked *, were costed and checked but not rebuilt blind.

| Figure | Before (central / best) | Now | What the rebuild found |
|---|---:|---:|---|
| [Hydroxide and kiln](../replication/reconcile_machine/README.md) | 198 / 150 | 249 / 184 | a fifth of direct cost missing from the study; tax, insurance and interest missing from the rebuild |
| [Solid amine](../replication/reconcile_amine/README.md) | 279 / 90 | 371 / 165 | both left out electrical, water, site and building costs |
| [Humidity-swing resin](../replication/reconcile_lowest/README.md) | 211 / 39 | 365 / 56 (100 at delivered water) | slag haulage was free |
| [Waste-lime film](../replication/reconcile_lowest/README.md) | 143 / 67 | 219 / 77 | buildings and equipment missing |
| [After capture](../replication/ancillary/README.md), 1 Mt/y | 10-20 | 17-33 injected; 2-6 in place | compression and storage too low |
| [Thin lime](../replication/reconcile_lime/README.md) | 52 / 5.1 | 79-82 humid, 116-117 arid / 12.7-20 | moving lime undercharged; mixing gain too high |
| [Shore slag](../replication/reconcile_slag/README.md) | 34 / 12 | 130 / 33 | placing and crushing missing |
| [Farm microbes](../replication/microbial/README.md) | 62 / 8.3 | none / about 17 | no independent support for the gain |
| [Wastewater](../replication/effluent/README.md) | $5 at 180,000 t/y | at 281,000 | monitoring and closure too low |
| [Leachate](../replication/leachate/README.md) | 102 / 7.3 | 232 / 13-17 | water weaker; fee for a larger scale |
| [River fines](../replication/riverfines/README.md) | none / 10 | none / 25-43 | milling, fees and strong-acid losses missing |
| [Cropland rock](../replication/croprock/README.md) | 187 / 130 | 417 / 127 | no losses after weathering in the central case |
| [Old lime heaps](../replication/limeyards/README.md) | 43 or 77 / 5.7-15 | 236 / 21.5 humid, 25.6 dry | uptake and registry fee too favorable |
| [Mine tailings](../replication/tailings/README.md): thinner lifts | 222 / 11.6 | 350 / 33 | gain and fee too favorable |
| Same, tilled | 400 / 41 | 420 / 44 | nearly held |
| Same, enzyme or microbes | 288 / 8.8 | none shown / 33, paper only | gain never shown at a mine |
| [Ash fields](../replication/ash/README.md) | 135 / 17.8 | 370 / 36 | too deep, too large an area, too few passes |
| [Looping](../replication/looping/README.md), calcium; magnesia | published 46-159 | 421 / 186; 681 / 222 | compression, storage, monitoring and owner's costs left out; rate 13 or more times the best measured |
| [Buried wood](../replication/biomass/README.md), class B | 55 / 39 | 72-91, or 181 for branches / 47 bought, 25-32 free | decay methane and monitoring missing |
| [Field biochar](../replication/biomass/README.md), class B | 100 / 23 | 112 / 22, or 26-39 with soot or more methane | held before soot |
| [Ocean iron](../replication/ocean/README.md), 100-year count | 51 / 4.80 | 161 / 16 | low figures stacked every best input |
| [Ocean phosphate; urea](../replication/ocean/README.md) | 100 / 25; 226 / 37 | 107 / 34; 270 / 110 | long-term uptake too favorable |
| [Cooling-water slag](../replication/reconcile_slag/README.md)* | 86 / 32 | 168 / 39 | baseline, haul and monitoring at true scale missing |
| [Pools](../pools/README.md)* | none / 2.7-6 | 124-398 humid / 13-41 unlined, 113-166 lined | fee, pipes, land and staff missing |

**The pattern.** Whole cost blocks were left out, sometimes by both models, and favorable cases rested on handling paid by others or on a registry fee for a far larger scale. Best figures rose everywhere except cropland rock (130 to 127) and biochar before soot (23 to 22). No central figure fell, and in-place monitoring at 1 Mt/y held. Two became "none can be given": farm microbes, and enzymes or microbes on tailings. River fines never had one. Ocean iron removes nothing centrally on a 1,000-year count.

**Still not rebuilt.** Expect these to be too low:
- forest and soil carbon, [class C](../bio/README.md);
- the first-pass screens in the [second sweep](../sweep/README.md);
- soda-lake brine and demolition concrete in [hybrids](../hybrids/README.md) and [korea](../korea/README.md): low ends of 8 and 9, but 34 and 115 upward on documented data (one lake is [30, or 49 with arsenic treated](../evidence/soda_lakes/README.md));
- [steel slag tilled on land](../inplace/README.md) (220 / 24).

**This is weak verification.** Two models from one developer checked each other. They share sources and probably blind spots; for amine, waste-lime film and thin lime, their early agreement proved to be luck or offsetting errors. There was no measurement and no expert.

## 5. Where your two hours go furthest

| Order | Minutes | Task | Open first |
|---:|---:|---|---|
| 1 | 25 | Number A: name a works, or say none exists; judge consent | [effluent](../replication/effluent/README.md) |
| 2 | 30 | Number B: check the bridge line by line against Table 3 | [bridge.csv](../replication/reconcile_machine/bridge.csv) |
| 3 | 25 | Number C: judge uptake per pass and the 3 cm layer | [thin lime](../replication/reconcile_lime/README.md) |
| 4 | 15 | Number D: judge the field evidence | [microbes](../replication/microbial/README.md) |
| 5 | 15 | Amine sorbent use, price and missing plant cost | [amine](../replication/reconcile_amine/README.md) |
| 6 | 10 | Compression and storage at 1 Mt/y | [ancillary](../replication/ancillary/README.md) |

With one field only, do its row and stop. "I cannot tell from this" is a useful answer.

## 6. Gaps, and how to reproduce

- **Would not open:** US National Academies 2019 and 2022, IPCC AR6 WGIII chapter 12 ([coverage](../coverage/README.md)), Wilson 2014 on Mount Keith ([inplace](../inplace/README.md)), and the [2024 plant-cost index](../basis/README.md), which is assumed. A copy of any would help.
- **Not done:** no [discharge-records screen](../evidence/effluents/README.md), and the microbe re-analysis awaits the owner's approval of one download. *Updated 1 January 2027:* no [conflict between notes](../consistency.csv) is left. The three once open (churning at Mount Keith, brucite reacted there at slower deposition, carbide lime already used) were settled as differences of basis; the underlying uncertainties have not been measured.
- **Reproduce:** `python3 -B ../verify_all.py` reruns every script. A match shows that the arithmetic repeats, not that an input is right. The [last recorded run](../summary.csv) may predate the final edits.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit.

- **Lime pools, restated in 2025 dollars.** The body of this packet now carries the restated figures; the earlier ones mixed dollar years in their pond prices. Favorable unlined: $13-41 humid, $22-49 dry (was 13-35, 22-44). Favorable lined, humid: $113-166 (was 77-138). Central, unlined to lined: $124-398 humid, $268-542 dry (was 124-295, 268-439). The uptake needed for $10 and $5 stays at 163 and 511 t CO2/ha/y ([pools, later finding](../pools/README.md#later-finding-dollar-basis-31-dec-2026)).
- (1 Jan 2027 session) **Test M1 has been run, with no registered verdict.** The script stopped on its own design check because one field, QT-PV, holds both treatments ([re-analysis](../microbial/reanalysis/README.md)).
- (1 Jan 2027 session) **The data do not decide.** Exploratory field-level analyses of the same file give a gain of 1.46 t CO2/ha (95% -12.4 to 15.3), against the article's point-level 7.4, and the route does not pass the $20 expected test ([field check](../microbial/fieldcheck/README.md): about $1,030 per net tonne, a paper case resting on priors).
- (1 Jan 2027 session) "The prepared re-analysis" and "the microbe re-analysis awaits the owner's approval of one download" are out of date. For number D, the seller's 7.5 t depends on counting points as independent; the file's balances neither support nor rule out silicate weathering.
- (1 Jan 2027 session) **Expected cost at real sites.** Rosignano is expected to cost $497 per net tonne ($27 only at best with consent), for about 760 expected net t a year; no documented site passes $20 ([site note](../effluent_sites/README.md)).
- (1 Jan 2027 session) A $20 expected cost needs about 374,000 net t a year at one works at the judged consent odds; the largest documented stream is worth 32,200 net t ([site note](../effluent_sites/README.md)).
- (1 Jan 2027 session) The target is now a $20 average expected cost, not $5; see the [expected-cost note](../expected/README.md).
- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../consent_e20/README.md)).

**1 January 2027, new target.** The owner now asks for an average expected cost of $20 per net tonne. Everything above concerns the $5 study only. For the $20 work (ten assumptions to attack, questions by specialty and a reply form), see [review packet, part 2](target20.md).
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Capture machines now have an expected cost.** With failures counted, a first large plant today is about $916 per net tonne (checker's variants $750-1,070), a mature plant on paper about $289, and by 2035 about $820 ($600-910). Earlier machine figures here are modeled costs without failures, or coarse ([machine note](../machines_e20/README.md)).
