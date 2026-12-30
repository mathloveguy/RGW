# Review packet: two hours to check the $5 air-removal study

31 December 2026. **An AI model wrote this packet from the notes. It may misstate them; where they differ, the notes prevail.** It adds no new cost or uptake figure. No expert has reviewed any of this and nothing was measured. Costs are 2025 US dollars per net tonne of CO2, documented / central / best. Two rebuilds, of old lime yards and of mine tailings, were still running: their figures here are marked *pending*.

## 1. What is claimed

1. No route with a known site removes CO2 from ambient air and stores it durably for $5 or less, all costs included ([summary](../README.md)).
2. Machines fail with high confidence. Capture alone costs at least [$37, or $135 without scarce waste](../roadmap/README.md). All-in, machines come to about [$250, range $165-390](../frontier/README.md).
3. Waste and biological routes fail with moderate confidence, because sites, uptake data and lawful practice are missing.
4. Only one rebuilt figure at or below $5 has the project paying its own handling: a hypothetical [wastewater site](../replication/effluent/README.md) over five times larger than any documented.
5. The next lowest, with every main input favorable, are [thin waste lime](../replication/reconcile_lime/README.md) at $12.7-20, [leachate](../replication/leachate/README.md) at $13-17, unlined [lime pools](../pools/README.md) at $13-35 (humid) and [farm microbes](../replication/microbial/README.md) at about $17, with no removal shown.

## 2. Four numbers to break

The answer now rests on these. The choice is mine.

**A. 281,000 t CO2 a year at one works.** That is the size at which wastewater no longer neutralized with acid reaches $5 at best (117,000 with no registry fee). No documented stream exceeds 50,000.
- *Ask:* does any single works spend about 400,000 t of sulfuric acid a year, or the equivalent, on dissolved hydroxide? Would a regulator let it stop?
- *Open:* the [rebuild](../replication/effluent/README.md), then a candidate works' discharge permit. For the one works found, see its [decree](https://va.mite.gov.it/File/Documento/574322), PDF p. 113.
- *If wrong:* one such site, with consent, overturns claim 1 on paper.

**B. $191 per net tonne: capture only, hydroxide and kiln machine, central.** It carries the $250. The study had [$142 and its blind rebuild $162](../replication/reconcile_machine/README.md).
- *Ask:* is the cost table read correctly, including $99.5M of $510M direct cost that the study had left out? Why does a government laboratory's design of the same process convert to about $316?
- *Open:* Table 3 of [Keith 2018](https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf), then Exhibits 5-9 to 5-13 of the [laboratory study](https://netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSolventSystem_083122.pdf).
- *If wrong:* the planning figure moves. The $5 answer does not.

**C. CO2 taken up per square metre of fresh lime surface, per working pass.** The central case uses 43.7 t per hectare a year from about [six passes](../replication/reconcile_lime/quote.csv). Nobody has measured it on damp lime cake.
- *Ask:* is that plausible outdoors, and can a 3 cm layer be re-worked at all?
- *Open:* the [reconciliation](../replication/reconcile_lime/README.md), then [Criado and Abanades](https://digital.csic.es/bitstream/10261/281328/1/Carbonation%20Rates_Criado.pdf).
- *If wrong:* half the uptake makes the $79 central $177; double makes it $40. Faster uptake alone does not reach $5 while the project pays to move the lime.

**D. 1.43 t CO2 per hectare: the best peer-reviewed gain from farm microbes, in columns.** $5 needs about [5.1 a year](../replication/microbial/README.md).
- *Ask:* is the seller's field result, 7.5 t, new carbonate from silicate, or an artefact of sampling depth and existing carbonate?
- *Open:* [Timmermann 2025](https://doi.org/10.1111/gcb.70216), then the prepared [re-analysis](../microbial/reanalysis/README.md).
- *If wrong:* a proven 5.1 t would reach $5 at best prices.

The ten-year reaction share of slag in seawater was a candidate. It is left out because even full reaction costs [$18](../replication/reconcile_slag/README.md).

## 3. Decisive inputs

[`decisive_inputs.csv`](decisive_inputs.csv) lists 33, in my order of leverage, each with its source, who wrote and checked it, what the notes say if it is wrong, **the question to ask** and who could answer it. By class of the value used: 3 read in an opened source, 9 derived, 19 assumed or a study rule, 2 unverified. The other leading ones:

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
| Compress and inject, $17-33 per tonne stored | derived | $9.1 with free power and no storage | [ancillary](../replication/ancillary/README.md) |

Withdrawn since the last version: 1.14 t/ha for microbes, $0.22 per tonne for placing lime, $1.31 for hauling slag without placing it, and effluent thresholds of 180,000 and 320,000 t.

## 4. What the checking found

One model rebuilt twelve headline figures without seeing the other's workings. Each result was then checked and corrected in a separate session. The [pools note](../pools/README.md) was written and checked separately, not rebuilt blind.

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
| [Pools](../pools/README.md) (not blind) | none / 2.7-6 | 124-295 humid / 13-35 unlined, 77-138 lined | fee, pipes, land and staff missing |

**The pattern.** Whole cost blocks were left out, sometimes by both models. Favorable cases rested on handling paid by others. Two central figures became "no honest central". Every best figure rose except cropland rock.

**What it implies.** Figures not yet rebuilt probably err the same way:
- *Pending:* [old lime yards](../inplace/README.md) (77 / 15) and [mine tailings](../minerals/deposition/README.md) (222 / 11.6).
- *The two documented-supply sites:* those tailings, at Mount Keith, and [Estonian ash](../frontier/README.md) (135 / 17.8). They are the only documented supply at $20 or less, on best values only.
- *Not started:* [slag in cooling water](../challenge/README.md), [ocean iron](../iron/README.md), and class B and C biology ([burial](../frontier/README.md), [biochar](../biochar/README.md), [forests](../bio/README.md)).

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
- **Not done:** no [discharge-records screen](../evidence/effluents/README.md), and the microbe re-analysis awaits the owner's approval of one download. Three [conflicts between notes](../consistency.csv) stay open: churning at Mount Keith, brucite reacted there at slower deposition, and carbide lime already used.
- **Reproduce:** `python3 -B ../verify_all.py` reruns every script. A match shows that the arithmetic repeats, not that an input is right. The [last recorded run](../summary.csv) predates most rebuilds.
