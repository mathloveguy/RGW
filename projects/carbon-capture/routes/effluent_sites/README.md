# Leaving acid out of alkaline wastewater: real sites and expected cost

> **1 January 2027, later finding:** consent odds have since been settled: Rosignano is about $605 (500-1,130) per expected net tonne, not $497, and an expected $20 needs about 1.06 million t CO2-eq of alkali a year at one works ([consent note](../consent_e20/README.md)). Details are in dated lines at the end of this note.
>
> **Later findings (1 January 2027):** 35 soda and similar works were searched: none is documented to destroy more than 48,400 t of alkali a year with bought acid; one new acid-dosing soda works, Porbandar in India, has no published acid tonnage (typical reading 5,100 t CO2-eq a year, about $2,480 a net tonne) ([soda works note](../soda_works_e20/README.md)).

31 December 2026, corrected the same day after an [independent check](#independent-check-31-dec-2026-second-ai-session). AI desk work from public documents. No measurement, expert review or contact with any company or agency. Tags: **[S]** read in an opened source, **[N]** from a sibling note, **[D]** derived by [`effluent_sites.py`](effluent_sites.py), **[A]** assumed, **[U]** unverified. Sources, including pages that would not open: [`sources.csv`](sources.csv). Test: an average expected cost of $20 per net tonne.

## Findings

1. **No documented site or pool of sites passes.** The expected cost is **$497** per net tonne for the best site (Rosignano) and **$622** for three sites sharing one programme. This counts applications that fail. No draw is at or below $20 [D on A]. **Supply at E20: none.**
2. **Kinder consent weights do not rescue it.** Rosignano costs $432 with the first author's weights, $309 with generous ones and $176 with consent certain (not an E20 case).
3. **Even the best case misses.** With consent granted and every input at its best, Rosignano is $27, Aughinish $40, Alunorte $41 and the three pooled $30. If all the acid in Rosignano's soda-unit table went to the outfall, it would still be $20.5 [D on A].
4. **Acid tonnage was read for one works only** (Rosignano). For Aughinish and Alunorte the load is estimated from opened flow and composition data.
5. **At the alumina works the acid also removes aluminium.** At Alunorte, untreated samples held 55-77 mg/L of aluminium and the discharge sample 0.33 mg/L [S, [SGW report](https://www.hydro.com/globalassets/07-media/brasil-situation/documents/pj1333c5330_-sgw-environmental-review-report-updated-april-14.pdf), Table 4]. Leaving the acid out would discharge it unless something else removes it.

## Streams

Net tonnes use 0.70 mol CO2 per equivalent of hydroxide and a 0.95 buffer, before calcium carbonate losses and consent [D]. All rows and columns: [`sites.csv`](sites.csv).

| Plant, water | Acid, t/y | Net t CO2/y | pH band | What stands in the way |
|---|---|---|---|---|
| Solvay Rosignano soda works, Mediterranean | HCl: 110,219.5 of 36 % + 1,279.9 of 33 %, 2017 [S, [decree](https://va.mite.gov.it/File/Documento/574322), PDF p. 113] | 339 to 20,500 [D on S, A] | 5.5-9.5 [S, [study](https://va.mite.gov.it/File/Documento/679794)] | share of the acid reaching the outfall unknown; calcium-rich liquor |
| Aughinish alumina, Shannon estuary | sulfuric, 5,000-19,700 [**U**]; soda load equals 14,200-18,800 [D on S] | 2,930-11,100 [D on S, A] | 6-9 [S] | aluminium; acid tonnage never opened |
| Hydro Alunorte alumina, Pará river (tidal) | sulfuric, not found; load implies about 4,000 [D] | 1,490-11,300, central 2,380 [D on S, A] | 5-9 national, 6-9 cited; treated to 7.5-8 [S] | aluminium; dilute stream |
| Gardanne alumina, Mediterranean | none: CO2 since about 2019 [N] | 0 | 9.5 in the rules, 12.4 under a six-year exemption [S, [minutes](https://www.ecologie.gouv.fr/sites/default/files/5_CR_CSPRT_20180213_approuv_membres_avis.pdf)] | nothing left to add |
| Şişecam Lukavac soda works (Bosnia) | none | 0 | 6.5-9; overflow at 11.5 [S, [permit](https://fmoit.gov.ba/wp-content/uploads/dokumenti/DOZVOLA-SSL-09.04.-NAJNOVIJA-FINAL.docx)] | regulator ordered neutralizing with flue gas |

**Rosignano.** The operator doses 33 % acid to the outfall ditch [S], but the 2017 table lists little acid at that strength. No split by use was found. An Indian environmental manual gives distiller waste 7-20-80 kg CaO of alkalinity per tonne of soda ash [S, [Table 3-4](https://environmentclearance.nic.in/writereaddata/Form-1A/HomeLinks/TGM_Soda%20Ash_160910_NK.pdf)]. At this works' output, that is 171-488-1,950 million equivalents a year [D]. The model uses 400-700 at 70 %, 150-400 at 25 %, and only the 33 % line (12) at 5 % [A]. The mean is 454 [D].

**Aughinish.** The planning file reports 4.65 million m³ of treated effluent in 2018 carrying 15,338 t of "soda", from streams at pH 11-13 [S, [PDF pp. 318-319](https://www.pleanala.ie/publicaccess/EIAR-NIS/312146/Planning/Planning%20Documents/Reports%20in%20Support%20of%20the%20Appropriate%20Assessment%20Process.pdf)]. That is 289 million equivalents if soda means Na2CO3 and 383 if it means NaOH [D]. The basis is not stated, and some sodium may not be paired with acid. These are upper readings. The model uses 100-380 (mode 250) [A].

**Alunorte.** An audit says sulfuric acid takes pH from "about 8 to 14" to 7.5-8, on 2,327-2,938 m³/h [S, [UFCG report](https://hydro.com/globalassets/07-media/brasil-situation/documents/ufcg_auditoria_hydro-relatorio_assinado_en.pdf)]. Multiplying by 2.5-15 equivalents per m³ gives 51-386 million a year [D, A]. A few samples are not a titration.

**Largest documented stream.** Rosignano's whole soda-unit acid is 1,100 million equivalents: 48,400 t CO2 at one-to-one, about 32,200 t net [D]. Some of it is used elsewhere in the works. **No documented stream above about 50,000 t CO2 a year was found.**

## The acid no longer bought

If the spared acid is an unavoidable by-product that must then be neutralized with limestone, the net factor falls to 0.41 [N]. In 2017 Rosignano made about 30 kt of by-product HCl from chloromethanes and 47 kt on purpose [S, D]. The on-purpose part could be cut. But the decree says the by-product is made at 33 %, the strength dosed to the outfall. Weight on leakage: **15 %** at Rosignano, **10 %** at the alumina works, where the acid's origin was not found [A]. If acid always leaked, Rosignano would cost $1,080.

## How the expected cost was built

Cost lines follow the [settled model](../replication/effluent/README.md). 200,000 draws; cost is total expected yearly cost over total expected net tonnes.

**Chosen (staging):**

1. Titrate for a year and ask the regulator ($0.1-0.4M). Stop if the load is worth under 5,000 t a year.
2. If the answer is not a plain no, pay for studies and an application ($0.5-5M).
3. Only once consent is granted, pay for method work ($0.3-3M), equipment and monitoring.

**Averaged:**

| Unknown | Treatment [A unless tagged] |
|---|---|
| Consent, soda works | granted 3 %, with costly conditions 17 %, refused 80 % |
| Consent, alumina | granted 1 %, costly conditions 9 %, refused 90 % |
| Refusals already plain at step 1 | 75 % |
| Under costly conditions | 20-60 % of the acid left out; monitoring 1.2-2.5 times; capital 1.5 times |
| Hydroxide or aluminate share | Rosignano 75-100 %, alumina 50-95 %; carbonate counts 41 % [N] |
| Uptake, mol/eq | 0.5-0.8 (mode 0.7); Amazon outflow 0.4-0.8 |
| Calcium carbonate at the outfall | soda works: 35 % chance of 0.6 of uptake, 10 % of 0.15; alumina: 15 % of 0.6 |
| No extra uptake at all | 5 % |
| Fixed costs per site | capital $1-6M, monitoring $0.3-1M a year [N ranges] |

**Evidence behind the consent weights.**

- *For:* a Washington State permit lets a pilot discharge alkaline seawater **below pH 9.8** into a mixing zone [S, [paper](https://doi.org/10.3389/fenve.2025.1641277)]. So a regulator has gone above 9 for a climate purpose, at pilot scale and for a limited time.
- *Against:* Gardanne's pH 12.4 exemption was for six years, and the works then chose CO2 treatment. Bosnia ordered flue gas. Common limits are 9-9.5. Flue gas or bought CO2 is a cheap alternative that removes nothing from air.
- No works was found with permission to stop neutralizing. A partial step is therefore likelier than a full grant. Raising Rosignano's limit from 9.5 to 9.8 would spare only 6-17 % of the acid, and to 10.0 only 10-29 %, in a simple seawater calculation without solids [D on A]. The 20-60 % above also assumes some allowance for mixing, so it is not harsh.

## Results

USD per net tonne [D on A]. "Programme" counts failed applications and is the E20 figure. "Sites that proceed" counts only draws that get consent and are built. Every scenario: [`expected.csv`](expected.csv).

| Case | Programme (E20) | Sites that proceed | No removal | Expected net t/y |
|---|---:|---:|---:|---:|
| **Rosignano** | **497** | 433 | 83 % | 761 |
| **Three sites pooled** | **622** | 516 | 77 % | 999 |
| Rosignano, first author's consent weights (5/15/80) | 432 | 376 | 83 % | 852 |
| Rosignano, generous (30/40/30) | 309 | 304 | 39 % | 3,580 |
| Pool, first author's / generous | 543 / 366 | 448 / 362 | 77 / 21 % | 1,120 / 5,910 |
| Rosignano, consent certain (not E20) | 176 | 176 | 13 % | 7,760 |
| Rosignano, low site costs | 196 | 168 | 83 % | 761 |
| Rosignano, 40-80 % left out under conditions | 376 | 328 | 83 % | 1,020 |
| Aughinish alone / Alunorte alone | 992 / 1,310 | | 93 / 98 % | 180 / 58 |

**Why the programme figure is the headline.** Whoever pays must fund the refusals before knowing the answer. The other figure assumes the answer.

**Why the pool is dearer than one site.** Mostly a real effect: it adds two sites with half the chance of consent and smaller loads. Sharing saves little, because sensors, permit, ecology study and ocean model are needed at each outfall. A rational programme would pursue Rosignano alone.

**A consent-free variant** is small. Rosignano could raise its dosing set point inside 5.5-9.5. Assuming this saves 0-10 % of the acid, it yields about 355 t a year at $657. Meeting the band by pumping extra seawater is barred in Italy for water drawn only to dilute [U, [art. 101(5)](https://brocardi.it/codice-dell-ambiente/parte-terza/sezione-ii/titolo-iii/capo-iii/art101.html)].

## Why the study had both $175 and $615 for Rosignano

The [expected-cost note](../expected/README.md) gave $175; this note's first version gave $615. A separate scratch calculation, kept outside the repository, walks from one to the other. Steps depend on their order.

| Change, applied in turn | USD/net t |
|---|---:|
| First version of this note, as rebuilt (published 615) | 610 |
| Consent: 15 % granted in full, instead of 5 % full and 15 % partial with extra cost | 453 |
| No method-development cost; a refusal loses only the permit cost | 349 |
| Load: 75 % chance of 500-700 million equivalents, otherwise dropped, instead of building small sites | 278 |
| No acid leakage or carbonate share; milder calcium carbonate and no-uptake odds | 188 |
| Cost levels that move together; that note's registry mix and fees | 175 |

Neither stands. $615 paid for full studies and method work before asking the regulator, and built sites a titration would have ruled out. $175 leaves out acid leakage, carbonate, method work and costly conditions, and treats consent as all or nothing.

**Figure to carry: $497 per net tonne, Rosignano, about 760 expected net t a year.** Definition: expected yearly cost of the whole staged programme, including failed applications, divided by expected net tonnes, acid saving not credited. Consent weights from generous to harsh (0/5/95) move it between $309 and $922.

## What size would pass

A **paper case**: one soda-works-like site with central costs [D on A].

| Target | Site size if consent is granted | Site size at the consent weights above |
|---|---:|---:|
| $20 | 123,000 net t/y | 374,000 net t/y |
| $50 | 39,000 | 119,000 |

**Named test.** Step 1 would settle the load and much of the consent question. **For the documented sites, the chance that it leaves an expected cost of $20 or less is nil on this model.**

## World ceiling

A ceiling on chemistry, **never a supply** [D on S, N, A]:

- **Soda ash:** 52 Mt of synthetic output [S, USGS] at 7-20-80 kg CaO per tonne gives 0.4-1.1-4.3 Mt CO2 a year.
- **Alumina:** 150 Mt [S, USGS] gives 0.7 Mt at Aughinish's soda rate, or 1.8 Mt if all residue liquor were lost to the sea.
- **Together about 1-6 Mt a year.** It assumes every works neutralizes with bought acid and discharges to sea; most were not shown to do either.
- A 2026 paper's abstract puts all alkaline industrial wastewater at 11-32 Mt a year [S, abstract only, [Thomas et al.](https://doi.org/10.1021/acs.estlett.6c00081)]. It covers more sectors, and the full text would not open.

## Where nothing was found, and limits

- **Searched in two rounds, no usable acid figure:** seawater magnesia, soda ash outside Italy (Spain, Bulgaria, Germany, France, UK, India), other alumina works, pulp, textiles, chlor-alkali, propylene oxide, titanium dioxide, silica and zeolites, lithium and brine, tunnels, steel and acetylene slag, ash ponds. The [first screen](../evidence/effluents/README.md) sized some on assumed values. Absence from this search does not prove absence.
- **Best unopened leads:** Solvay's Torrelavega environmental statements; Aughinish's annual reports, which a person may be able to open.
- Consent, leakage and load weights are judgment; cost lines other than registry fees are assumed; uptake is unmeasured. Whether any registry method covers leaving acid out is not shown [N].

Reproduce: `python3 -B effluent_sites.py` (about 40 s) writes `sites.csv`, `derived.csv`, `expected.csv`, `thresholds.csv`, [`ledger.csv`](ledger.csv) and `sources.csv`.

## Independent check (31 Dec 2026, second AI session)

**Confirmed.** The first version ran twice with identical files, and the current script still reproduces its $615 and $878 as a named scenario. The Rosignano acid cells, HCl balance, dosing statement and pH band match the source, as do the Alunorte flow, pH and aluminium. Refused sites are not charged for monitoring. A separately written script gives $498 for the settled case.

**Corrected.**

| Item | Old | New | Why |
|---|---|---|---|
| Rosignano, expected | 615 | 497 | staged spending, revised load, smaller partial grants, lower chance of a full grant |
| Three sites pooled | 878 | 622 | same; and the pool may now run sites separately when that is cheaper |
| Consent certain, Rosignano / pool | 211 / 256 | 176 / 202 | revised load and stop rule |
| Aughinish load | acid tonnage [U] only | bracketed by an opened soda load | planning file |
| Aughinish pH band | not read | 6-9 | same file |
| Alunorte pH band | 6-9 | 5-9 national | SGW reference column |
| "No documented site above about 20,000 t" | net, 700 million equivalents | about 50,000 t at one-to-one, 32,200 t net | counts all soda-unit acid |
| World ceiling | 1-2 Mt from US water-treatment acid | 1-6 Mt from two sectors | that US figure covers the water sector, not works treating their own effluent |

**Weak points.** The consent weights are still judgment, and the share left out under conditions matters as much: 40-80 % gives $376. Stopping below 10,000 t instead of 5,000 gives $455. These choices were made by the checker after seeing the first result; none tested brings the figure near $20. The Aughinish "soda" basis is unknown.

**For the summary page:** Leaving acid out of alkaline wastewater is expected to cost about $500 per net tonne at the best documented site (Rosignano, about 760 expected tonnes a year, failed applications included), and even its best case stays above $20.

Later finding (1 Jan 2027): the 374,000 and 123,000 net t a year needed for $20 above are net tonnes after all losses; on the basis of one CO2 per equivalent of alkali destroyed they are about 905,000 and 299,000 t a year (602,000 and 199,000 net-equivalent), and no sector examined reaches the first even on its chemical ceiling ([alkali bound](../alkali_bound/README.md)).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../consent_e20/README.md)).

**Later finding (1 Jan 2027):** [Consent precedents](../consent_e20/README.md) put full consent at 2%, lasting partial at 10% and none at 88% (here 3, 17 and 80%). Rosignano is then about $600 per net tonne (range $500-1,130) for about 400 expected t a year; $497 and about 760 t are the earlier estimate.
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../consent_e20/README.md)).
- (1 Jan 2027 session) **Chinese acid use searched.** No Chinese works reaches even the $100 size. The largest acid buyer found (Jiangbin, Keqiao) appears to use its acid as a treatment reagent, so no removal is counted there; the Keqiao and soda ceilings from production figures are not acid purchases ([acid check](../china_acid_e20/README.md)).
