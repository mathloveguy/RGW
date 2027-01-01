# Cutting the cost of stored fermentation CO2

> **Later findings (1 January 2027):** a search for a better fermentation-CO2 site found none; Marquis stays the cheapest at about $47-48 ([site note](../ferment_site_e20/README.md)).

AI model results from desk work; nothing measured; nobody contacted; no expert review. 1 January 2027. 2025 USD per net tonne, storage class A, no credits or revenue.

**Result (corrected by the check below): with every cost included, no examined design gets below an expected $47 (Marquis, Illinois, unbuilt, permit under appeal), and the new documents do not lower it. Extra tonnes into ADM Decatur's existing well would cost about $29 each for about 0.10 Mt a year, but only by leaving out the capital already spent; under the study's every-cost rule the same plant costs $67.**

This is **not air capture** in the study's terms: plants took the carbon from the air, fermentation gives it off nearly pure, and it would be stored for 1,000 years or more. Whether it counts toward the $20 target is the owner's rule to set.

`python3 -B biogenic_cut_e20.py` rebuilds every CSV; it imports [../hub_e20](../hub_e20/README.md). Tags: [S] source read, [D] derived, [A] assumed, [U] press or search claim not checked at origin.

## 1. The $75 and the $47, line by line

| $ per net t | ADM as built | Marquis | What documents say |
|---|---:|---:|---|
| Capital | 40.4 | 20.7 | ADM: its own filed cost report. Marquis is a model; announced projects bracket it (below), so no cut |
| Power | 9.6 | 9.6 | Utility averages only; no plant contract found. A $45 contract saves about $4 ([hub study](../hub_e20/README.md), not a finding here) |
| Upkeep and labour | 8.2 | 6.2 | Still one plant (ADM). Nothing new |
| Injection and monitoring | 4.1 | 2.6 | A contractor says fibre monitoring could cut FS's long-term cost by up to 75% [U]; not used |
| Closure and assurance | 3.0 | 1.3 | Marquis's filed amounts already used |
| Insurance and property tax | 6.3 | 2.2 | Assumed. No document found |
| Land, state fee, repairs | 1.5 | 2.4 | Assumed or excerpt |
| Registry | 2.0 | 2.0 | Assumed |
| **Total** | **75.0** | **47.1** | |

**Capital per annual tonne** ([capital_check.csv](capital_check.csv); scopes differ):

- Cardinal and Vault announce ["more than $60 million"](https://www.powersystemsdesign.com/articles/vault-44-01-to-construct-first-ccs-project-in-indiana-with-epa-class-vi-permit-approval/8/23560) [S] for a 450,000 t permit: $155 a tonne made, a lower bound.
- FS in Brazil reports [R$552 million](https://clickpetroleoegas.com.br/gigante-do-etanol-de-milho-investe-r-552-milhoes-para-capturar-co%E2%82%82-e-enterra-lo-a-1-200-metros-no-brasil-asaf04/) [U] for 423,000 t a year: $242.
- Blue Flint's grant application, $58.8 million for 200,000 t [U]: $294.
- Green Plains' capture only, $130 million [N]: $148.
- Marquis as modelled: $189. Scaling Cardinal's lower bound to Marquis's size gives the same $40.6 as the model (permit extended).

Green Plains' [10-Q](https://www.sec.gov/Archives/edgar/data/0001309402/000162828026071356/gpre-20260930.htm) shows capture equipment financed by the pipeline company over 12 years [S], but no fee per tonne or running cost.

## 2. Designs priced (E20)

Chosen before computing (script header); the author changed no input after a result, the checker changed three (below). "Sunk excluded" drops the capital charge. Unbuilt sites have nothing sunk.

| Design | All costs: floor / if it works / **expected** (10th-90th) | Sunk excluded, expected | Net Mt/y | Standing |
|---|---|---|---:|---|
| Marquis, 15% chance the appeal succeeds | 21 / 47 / **47** (37-no removal) | not sunk | 0.72 | not built; appeal pending |
| Cardinal with neighbour's CO2 (19 km) | - / 55 / **55** (50-62) | not sunk | 0.42 | paper case |
| Cardinal alone, announced capital | 30 / 56 / **56** (51-64) | not sunk | 0.29 | permitted, not built |
| ADM, spare rate filled, whole plant | - / 67 / **67** (54-84) | 32 | 0.56 | paper case |
| FS Lucas do Rio Verde | 31 / 60 / **64** (54-no removal) | 33 (floor 13) | 0.28 | built, not licensed |
| Red Trail / Blue Flint as built | - / 79, 77 / **79, 77** | 55, 48 | 0.30 | operating |

No design has any draw at or below $30 with all costs included.

**Added tonnes only** ([increments.csv](increments.csv), [sensitivity.csv](sensitivity.csv)):

- **ADM: $29 for 0.10 Mt a year** (floor $9). The compressors and well exist; power, upkeep, registry and $2-25 million of new collection piping [A] are counted. With no piping it is $18, or $16 with power at $60 or less. These are conditions nobody has shown, and the all-cost average for ADM is $67.
- **A neighbour into Cardinal's spare permit: $51** for 0.13 Mt if both owners agree; **$62 expected** once refusals and monitoring are counted ([spare_e20](../spare_e20/README.md)). A small compressor and a 23 km pipe cost about as much per tonne as a whole project.

## 3. Supply at each cost step ([supply.csv](supply.csv)), net Mt a year

| Expected at or below | All costs | Sunk capital excluded |
|---|---:|---:|
| $20 | 0 | 0 |
| $30 | 0 | 0.10 (ADM added) |
| $40 | 0 | 0.85 (plus ADM existing, FS) |
| $50 | 0.72 (Marquis) | 1.7 |
| $75 | 2.0 | 2.3 |

No design in the all-costs column is running today; the operating plants cost $75-79. These are only this note's sites.

## 4. Other places looked

- **Spare room in permitted wells.** Red Trail's permit is about 182,500 t a year [U] and it stored 173,000 t in 2025 [S, company call]: almost no spare. Gevo reports pore space for 1 Mt a year and is studying third-party CO2 by rail, which needs a terminal; storing much more would presumably need a new permit [A]. No fee or rail cost was read, so this is not priced.
- **ADM's new draft permits** (CCS#3 and #4, [comments to 24 January 2027](https://www.epa.gov/node/302016)) are for ethanol CO2 and five other sources [S].
- **Own storage, no pipeline:** FS, Marquis, Cardinal, ADM, Red Trail, Blue Flint. FS is the only new one: one well built, capture 99% complete on 1 October 2026, no operating licence or regulator authorisation then [U]. I found no report of injection since.
- **Biogas upgrading:** not repriced. The [earlier note](../biogenic/README.md) has $126-153 for a Danish model plant [N], and small streams are worse off against fixed costs. I found no US operator storing digester CO2.

## 5. What stops $20, and what would change it

- **With all costs:** at Marquis the lines other than capital already total about $26. Even free capital would not reach $20. At the best ends together Marquis is $21, or $12.5 without capital.
- **Sunk excluded:** FS ($33) and Marquis-type running costs ($26) stay above $20 at central inputs. Only added tonnes at an existing well come near.
- **Documented facts that would change it:**
  1. ADM showing that 0.1-0.2 Mt more fermentation CO2 can be collected into installed compression, with the piping cost. This settles $29 against $18.
  2. A plant publishing a year of capture and injection running cost (FS or Red Trail). Upkeep, insurance and power carry $18-24 of the ADM, Marquis and FS figures and rest on one plant and assumptions.
  3. FS receiving its licence and publishing actual spending: it would be the first fully documented on-site capital figure outside the ADM demonstration.

## Inputs that carry the result

- Upkeep scaled from ADM [N] with an assumed exponent.
- Marquis: capital is a model, and its 6-year permit is not extended with 25% chance [A]; certain extension gives $40.6.
- ADM added tonnes: that the CO2 can be collected (the rate is not reached in 50% of draws [A]) and the piping cost [A].
- FS: exchange rate 5.4 R$/$, licence 92% and reservoir success 95%, power $35-90/MWh, all [A]; capital [U]. FS upkeep is not lowered for Brazilian wages.

## Limits

- Several pages timed out or refused, including North Dakota's application and grant files with cost appendices, so no state economics appendix was read. The EPA permit tracker is a scanned image. See [sources.csv](sources.csv).
- The FS environmental report's early phase mentions sandstones 70 km from the plant; later reports put storage below the plant. If a pipeline is needed and not in the R$552 million, FS costs more.
- Much of this CO2 is already claimed as lower-carbon fuel, which would shrink countable removal.

## Independent check (1 January 2027, second AI session)

**Confirmed.** Two runs of the original script gave identical CSVs, matching the README. Re-read: ADM's final report, its August 2025 statement and January 2026 status report, EPA's notice, and Cardinal's "more than $60 million". FS, Green Plains and Gevo pages were not re-opened. $47 matches the hub study.

**Is there room at ADM?**

- *Equipment: documented.* Installed compression runs at 2,750 t a day plus a spare machine, 1.0 Mt a year ([final report](https://www.osti.gov/servlets/purl/2315702)) [S]. Pumps, drying and blowers are included.
- *Uncaptured CO2: not documented.* In 2020-2022 capture fell 0.15 Mt a year short of plan, but the cause was a fouled well, treated in January 2024 [S]. For the later stoppage ADM itself [estimated 450,000 t lost in about ten months](https://www.eenews.net/articles/carbon-storage-well-that-leaked-set-to-restart-injections/) [S], or 0.53 Mt a year [D]: no more than the model's present rate. The same article gives 2,000 t on a typical day, which is higher.
- *Planned total: mostly used.* ADM planned 6 Mt over the permitted period [S] and [3.8 Mt is in](https://www.rite.or.jp/news/events/pdf/1-2_Greenberg.pdf) [S]. Faster filling then only brings 2.2 Mt forward, unless the permit change now open for comment raises the total. I did not read the draft permit.
- *Well trouble.* Injection stopped from 26 September 2024 to 29 August 2025 and both deep monitoring wells were rebuilt [S]. No cost was published. Five points more outage adds $1.

**What "sunk" leaves out.** The plant, substation, well, past repairs and half an older compressor: about $35 a tonne. The added tonnes do pay their own power ($10), upkeep, piping, registry and small shares of insurance and storage; no renewal of worn equipment or faster well fouling is charged. The study's rule is total yearly cost over total tonnes, so the sunk-excluded figure cannot be set against $20.

**Changed.**

| | Before | After |
|---|---:|---:|
| ADM added tonnes, sunk capital excluded | $23, 0.15 Mt | **$29, 0.10 Mt** |
| ADM added, no new piping | $15.6 | $18.0 |
| ADM whole plant, every cost | $62, 0.61 Mt | **$67, 0.56 Mt** |
| Marquis | $47, 0.85 Mt | $47, **0.72 Mt** |

Chance that the higher ADM rate is not reached: 25% to 50% [A], for the reason above. Added upkeep: size exponent 0.3 to 0.6, as at the other plants here [A]; without both changes the script still returns $22.8 ([sensitivity.csv](sensitivity.csv)). Marquis: the author counted a permit under appeal as granted; the test requires weighting it.

**Which figure the summary may carry:** $47 (Marquis, unbuilt) and $67 (ADM, filled). The $29 may appear only as "the cost of the next tonne at a plant already paid for, not an average cost, and not shown to be available". This is not air capture.

**1 January 2027, Greenville CO2 into Cardinal's well: $51 or $62?** Both leave out Cardinal's own spending, so neither is an all-cost figure. The $51 in [biogenic_cut_e20](../biogenic_cut_e20/README.md) assumes both owners agree. The $62 in [spare_e20](../spare_e20/README.md) is the expected cost and the one to carry. It adds study money lost when an owner refuses (about $3), extra monitoring (about $3), a smaller stream, 0.10 instead of 0.13 Mt a year, over which to spread the equipment (about $5), and small pipe differences (about $1) [D, side calculation in this check]. The stream size is judged in both notes.
