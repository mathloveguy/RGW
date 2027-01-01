# Would a regulator let Rosignano stop neutralizing?

> **Later findings (1 January 2027):** a red team found Rosignano ($605) cannot be called the clear cheapest real site, since Magadi brine is expected at about $560 ([Magadi note](../magadi_e20/README.md)); works sharing costs under undocumented rules would still each need at least 216,000 t CO2-eq a year for an expected $20 (63,000 t only at unusually low site costs), against 48,400 t documented ([red team](../redteam_e20/README.md)).

1 January 2027, corrected the same day after an [independent check](#independent-check-1-jan-2027-second-ai-session). AI desk work; no legal review, measurement or contact. Tags: **[S]** read in an opened source, **[N]** sibling note, **[D]** derived by [`consent_e20.py`](consent_e20.py), **[A]** assumed or judged, **[U]** unverified. All sources, including failures: [`sources.csv`](sources.csv).

Corrected after the source audit (1 Jan 2027): the Winnington 20,000 m³ a day limit is on the whole outfall, not the liquor alone; comment deadline added under Findings. No figure changed.

## Findings

1. **The record makes consent less likely than the [site note](../effluent_sites/README.md) assumed, but less clearly than this note first said.** Settled chances: **2 % full, 10 % lasting partial, 88 % none**, against the site note's 3 / 17 / 80 and this note's first 1 / 4 / 95 [A]. This is judgment: precedents give a direction, not a number.
2. **No lasting permission was found for any works to stop neutralizing an alkaline discharge.** But one ammonia-soda works in England held a **standing permit with an upper limit of pH 11**, after pH adjustment [S]. The search was not exhaustive.
3. **Under strict rules the expected cost at Rosignano is about $605 per net tonne** (range $500-1,130), for about 410 expected net tonnes a year [D on A]. The site note has $497; this note first had $924. In about 90 % of draws nothing is removed. No consent odds bring it below $100.
4. **The rules note's conditional pass weakens.** Counting the acid no longer bought, $20 needs 33 % acid worth about **$108 a tonne** ($89-204 over the range; site weights $88). The [rules note](../rules_e20/README.md) took $150 as its high case [D].
5. **A review of the works' permit was filed on 15 December 2026** and open to public comment [S, [portal](https://va.mite.gov.it/it-IT/Oggetti/Info/1941)]. Its content was not read. Commenting is the owner's decision.

Re-read 1 Jan 2027: the portal page gives the public comment deadline for procedure 127/19595 as "14/01/2026", apparently a misprint for **14 January 2027** (filed 15 December 2026). The documents remain unread because downloading them needs the owner's approval.

## The rule at Rosignano

- **Permit.** State integrated permit DM 38 of 20 January 2022. The final outfall ditch must meet Italy's standard surface-water table, pH 5.5-9.5 as a three-hour mean [S, [commission opinion](https://va.mite.gov.it/File/Documento/574322), prescription 28; [operator study](https://va.mite.gov.it/File/Documento/679794)]. The soda unit's own partial discharge is not. Prescription 28 cites the table and lists exceptions for solids, *E. coli*, chlorates and boron, but none for pH. The opinion does not print the pH figures; the operator's study does.
- **Where it applies.** In the ditch, before the sea. **"No mixing zone" is an inference, not wording in the permit:** pH is measured at the final discharge point (operator's study), sampling is just before entry to the sea (art. 101(3)), and dilution water may not be drawn to meet limits (art. 101(5)). The process's own seawater already dilutes the ditch: the opinion puts it at 95 % or more of the flow [S, [D.Lgs. 152/2006](https://www.bosettiegatti.eu/info/norme/statali/2006_0152.htm)].
- **Reason for 9.5.** None specific to this site was found. It is the national default.
- **Direction of travel.** The 2022 decree ordered a study on controlling outfall pH better [S]. Solids are capped at 250,000 t a year, to be progressively reduced [S]. Undissolved alkali would add at most about 16,000 t [D].
- **The sea off the works** did not reach good chemical status, and bathing is banned near the outfall [S, same opinion].
- **But the state has bent before.** The solids cap rests on a 2014 law that ties such limits to output, and the permit has its own boron and chlorate allowances [S].
- **Litigation.** A 2022 court appeal against DM 38 over solids: no ruling found [U]. No pH enforcement found; the environment agency's site did not connect.

**What the works would have to do** [my reading of the law, not legal advice]:

1. Get a non-standard pH value. A permit may not be looser than the norms in force (art. 29-sexies(3)). Regions may set different values for substances outside a protected list, and pH is not on that list (art. 101(2), Annex 5 Table 5) [S]. So Tuscany, or national law, would have to act. Art. 101(1) also lets a permit set "specific derogations" in a sentence about start-ups and faults; whether it reaches further needs a lawyer.
2. Apply to the Environment Ministry to change the permit, with the institutes and local authorities taking part. If the change is judged to have significant harmful effects it needs a full new application (art. 29-nonies).
3. No sea-dumping permit: the London Protocol covers disposal from vessels and structures at sea, not a land outfall [S, [text](https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/PROTOCOLAmended2006.pdf), art. 1]. Its parties have said non-research alkalinity enhancement should be deferred [S, [2023 statement](https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/LC_LP/2023%20STATEMENT%20ON%20MARINE%20GEOENGINEERING.pdf)]. A regulator could weigh that if the works claimed carbon removal [A].

Raising the set point **within** 5.5-9.5 needs no new limit (site note: about $657, 355 t a year [N]).

## Precedents

| Case | Asked | Outcome | Time | Likeness | Tag |
|---|---|---|---|---|---|
| Gardanne alumina, France, 2014-18 | 6-year derogation, pH to 12.4 | granted; [court](https://marseille.tribunal-administratif.fr/content/download/195977/file/b34f0db7c5e394b1748150473f841d35.pdf) cut it to 4 years; CO2 treatment planned | 19 months to grant | close, but temporary | S |
| **Winnington soda works, England, 2007-14** | distiller liquor to a river; outfall flow limit 20,000 m³ a day, which includes the liquor | [standing permit](https://assets.publishing.service.gov.uk/media/5a80743ae5274a2e8ab503c5/Partial_Surrender_and_Consolidation_Notice.pdf), **pH 5-11**, after settling and pH adjustment | 17 months | closest: same process, lasting; but still adjusted | S |
| Yarwun alumina, Australia, in force 2022 | effluent and seawater return | [standing](https://storagesolutiondocsprod.blob.core.windows.net/register-documents-ea/EPPR00926513.pdf), pH 6.5-9.5, 1:54 dilution within 100 m | not read | mixing zone, but no looser than Rosignano | S |
| Port Angeles, USA, 2024 | alkaline seawater into a mixing zone | [granted](https://ecology.wa.gov/blog/july-2024/proposed-port-angeles-pilot-project-seeks-to-test-technology-to-pull-harmful-carbon-dioxide-out-of-t), 2-year pilot, pH [below 9.8](https://doi.org/10.3389/fenve.2025.1641277) | 3 months from draft | partial | S |
| Lukavac soda works, Bosnia, 2024 | overflow at pH 11.5 | permit requires flue-gas neutralizing | renewal | close | N |
| Rheinberg soda works, Germany, 1999 | no application read | [pH 9.5-11.3 to the river](https://www.umweltbundesamt.de/system/files/medien/publikation/long/3233.pdf), no acid; the table shows no pH limit | standing | partial | S |
| LOC-NESS, USA, 2024-25 | research release of NaOH from a ship | [granted](https://www.epa.gov/marine-protection-permitting/mprsa-research-permit-loc-ness-wilkinson-basin-study); a second study withdrawn | 11 months | far | S |
| Halifax, Canada, 2023-24 | Mg(OH)2 into a cooling outfall, pH 6.5-9 | [two-year approval, amended](https://storage.googleapis.com/isometric--production--eu--public-documents/spl_1H4RJ0NBR1S0JKNR/prj_1H502CZZH1S0VMYW/pjd_1K5EZPEM31S0KEH1/pdd.pdf) | months | stays within 9 | S, developer's file |
| St Ives, England, 2022-25 | up to 450 t Mg(OH)2 by sewer outfall | [never decided, dropped](https://www.hellorayo.co.uk/hits-radio/cornwall/news/magnesium-hydroxide-plans-abandoned-st-ives) amid opposition; company cited cost | 3 years | partial | U, press |
| Hvalfjörður, Iceland, 2025-26 | research release of about 16 t NaOH | [refused (no legal basis), later granted](https://www.dailynorthern.com/34550/leaseholder-says-hvalfjord-permit-relies-on-unpassed-bill/); disputed | 1 year | far | U, press |
| Liming, Sweden | lime into acidified waters | [accepted practice](https://www.havochvatten.se/download/18.7b3c5e1618cf60211e36e03e/1705328473649/rapport-kalkaret-2022.pdf), peak over 200,000 t a year, since halved | standing | far | S |

- Port Angeles: a [field framework](https://www.carbontosea.org/oae-field-research-environmental-impact-monitoring-framework/1-0-0/) gives instead pH 7-12 at the pipe, 7.0-8.5 at the zone edge; the permit would not open.
- Carbon-removal grants are all research, pilots or time-limited; a trial is not permanent consent. Only Winnington and Rheinberg show lasting industrial discharge above pH 9.5.
- Of the grants first counted, only Gardanne concerned waste water from a comparable works. LOC-NESS and Hvalfjörður are releases to open water and say little about an outfall.
- Where pH far above 9 is tolerated with no neutralizing, there is no acid to stop buying.

[`precedents.csv`](precedents.csv) adds Sequim, Quebec river liming (pending), Germany's 2026 research-only dumping law and Rosignano's own solids cap.

## My chances, time and cost

- **Full consent** (most acid left out, lastingly): **2 %** (0.3-5); site note 3 %. It apparently needs a norm change, and no precedent was found.
- **Lasting partial consent** (a raised or seasonal limit, 6-60 % left out): **10 %** (3-20); site note 17 %. England accepted pH 11 for the same process, and the Italian state has bent on other limits. Against that, Italy's limit is national law, Lukavac went the other way, and a court shortened Gardanne's exemption.
- **No lasting consent: 88 %** (75-96.7); site note 80 %. This includes a trial only, put at 10 % (3-20).

These are the second session's weights. The first version's 1 / 4 / 95 was overconfident: only four or five cases are close, none was an application to stop neutralizing for good, and works that never asked leave no record. Four or five cases cannot separate 1 % from 10 %.

A lasting decision: about **3 years (2-5)**; procedures here ran 3 to 34 months [S]. Cost of applying: none published, so the site note's **$0.5-2-5 million** stands [A]. A limit of 9.8 would spare only 6-17 % of the acid, 10.0 only 10-29 % [N].

## Effect on expected cost

The script restates `effluent_sites.py` and the rules note's acid values; at their weights it returns $496 and 762 t. USD per expected net tonne [D on A]; negative means the acid saved exceeds all costs. The acid columns are **not the study's rule**; at $0 they equal the strict one.

| Weights | Strict | Acid at $18/t | $87.5/t | $150/t |
|---|---:|---:|---:|---:|
| Site note, 3/17/80 (published 497) | 496 | 398 | 21 | -318 |
| **Settled, 2/10/88** | **605** | 507 | 130 | -209 |
| Settled, low end 0.3/3/96.7 | 1,130 | 1,030 | 652 | 313 |
| Settled, high end 5/20/75 | 500 | 403 | 26 | -313 |
| First version, 1/4/95 | 924 | 827 | 450 | 110 |
| Paper 200,000 t/y works, site weights | 48 | -49 | -425 | -763 |
| Paper works, settled | 56 | -42 | -418 | -756 |

Part of the first version's rise came from a smaller share left out (6-40 % against the site note's 20-60 %): with the site note's share, 1/4/95 gives $687. The settled 6-60 % spans both.

**Chance of any lasting consent needed** for $100 / $50 / $20 (a sixth of it full). All in [`expected.csv`](expected.csv).

- **Rosignano, strict or acid at $18:** never, even with consent certain ($176 with full consent).
- **Rosignano, $87.5:** 15 / 27 / 49 %. With the site note's split and share: 10 / 15 / 20 %.
- **Rosignano, $150:** 4 / 4 / 5 %.
- **Paper works, strict:** 2 % / 27 % / never. If all consent were full: 1 / 2 / 84 %.
- **Paper works, with a saving of $18 or more:** about 2 % or less meets all three.

## Other places

**No better documented place was found.** Washington State looks friendlier, but no stream in [alkali_bound](../alkali_bound/README.md) with an acid purchase sits there [N]. Acidified water is where adding alkali is accepted, yet no industrial stream with acid to spare was found beside it.

## Verdict

**No.** The record does not support consent odds that change the conclusion. With the saving counted, the case needs acid worth about $108 a tonne, or better odds.

**The document that would move the chance most:** a written Ministry or Tuscany Region position on whether art. 101(1) or (2) can lawfully give this outfall a higher pH, and on what evidence. None was found. Obtaining one needs contact: **the owner's decision**. The nearest public reading is the 15 December 2026 review filing (a ministry [zip archive](https://va.mite.gov.it/File/Documento/1464618); opening it needs the owner's approval for the download). It was fetched once by mistake and deleted unopened.

**Limits.** No lawyer checked the reading, the law text is unofficial, and the weights were set by one AI after reading the site note's.

Reproduce: `python3 -B consent_e20.py` (about 15 s) writes `precedents.csv`, [`chances.csv`](chances.csv), `expected.csv`, [`ledger.csv`](ledger.csv) and `sources.csv`.

## Independent check (1 Jan 2027, second AI session)

**Confirmed.** The first version ran twice with identical files, and gives $496 at the site note's weights (published $497; other random draws). DM 38's prescription 28, the 5.5-9.5 three-hour mean and the dilution ban match the source. Gardanne's court ruling, the Halifax limits, LOC-NESS, the Port Angeles pilot and the Icelandic refusal (press report quoting an opponent) were re-opened and match. Lukavac and Rheinberg were read earlier tonight and match.

**Corrected.**

| Item | Old | New | Why |
|---|---|---|---|
| Consent chances | 1 / 4 / 95 | 2 / 10 / 88 | too confident for the evidence; missed precedent |
| Rosignano, strict | $924 (655-2,360) | $605 (500-1,130) | chances, and share left out 6-60 % |
| Acid value for $20 | $167 | $108 (89-204) | same |
| Lasting permits above pH 9.5 | none reported | Winnington, pH 11 | missed |
| "No mixing zone" | stated as fact | inference from sampling point and dilution ban | not in the permit text |
| Halifax | approval | two-year chemical-storage approval with outfall limits | developer's document |

**Weak points.** The Italian law site refused the re-check, so the reading that Tuscany or national law must act rests on the first session. The Port Angeles permit was not read, and two sources give different limits. Lime-softening outfalls are an open lead: two Omaha plants reportedly have pH mixing-zone conditions, but the page would not open. Winnington's liquor was still pH-adjusted; how, and with how much acid, was not found. The settled weights were fixed before their cost was computed, but after seeing $497 and $924.

**What the study should carry:** the settled weights and **$605, range $500-1,130**. The site note's $497 sits at the favorable edge.

**For the summary page, best documented site:** The best documented site for durable removal from air is the Rosignano soda works in Italy, at an expected cost of about $600 per net tonne (range $500-1,130) for about 400 expected tonnes a year, because permission to stop neutralizing is unlikely.

**For the conditional pass:** If avoided acid purchases counted, Rosignano would reach $20 only if its 33 % acid were worth about $108 a tonne (about $89-204 across the range of consent odds; $88 at the earlier odds); what the works pays is unknown.

## Size thresholds at the settled consent weights (1 Jan 2027)

[`thresholds_e20.py`](thresholds_e20.py) writes [`thresholds.csv`](thresholds.csv) with this note's cost model [D on A]. Earlier weights are 3/17/80, recomputed here (within 1% of the figures published elsewhere). Settled weights are 2/10/88. The range runs from the high chances (5/20/75) to the low ones (0.3/3/96.7). All sizes are paper cases; CO2-eq means one CO2 per equivalent of alkali destroyed.

| Figure | Earlier weights | Settled | Range |
|---|---:|---:|---:|
| Paper works 20,000 t/y, USD per net t | 359 | 436 | 362-801 |
| Paper works 100,000 t/y | 86 | 101 | 86-175 |
| Paper works 200,000 t/y | 48 | 56 | 48-94 |
| One works, size for $20, t CO2-eq/y | 903,000 | 1,060,000 | 898,000-1,800,000 |
| for $50 | 289,000 | 342,000 | 286,000-610,000 |
| for $100 | 126,000 | 152,000 | 126,000-279,000 |
| for $20, full consent held (not E20) | 299,000 | 299,000 | does not depend on the weights |
| Unlimited pool, size per works for $20 | 475,000 | 595,000 | 475,000-1,210,000 |
| Pool, for $50 | 175,000 | 219,000 | 175,000-445,000 |
| Pool, for $20, consent held (not E20) | 145,000 | 145,000 | does not depend on the weights |
| Rosignano, sites that proceed, USD (not E20) | 432 | 476 | 450-546 |
| Rosignano, capital at 3% over 30 years, USD | 421 | 504 | 428-872 |

**For [alkali_bound](../alkali_bound/README.md):** its verdict gets stronger, since one works now needs about 1.06 million t against sector ceilings of 576,000, 377,000 and 317,000, and even an unlimited pool needs 595,000 a works, which is above the alumina ceiling too (at the high end of the chances, 475,000, that ceiling would still exceed the pooled size).
