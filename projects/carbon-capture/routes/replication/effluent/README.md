# Alkaline effluent left un-acidified: rebuild and check

**Desk work by two AI sessions.** No measurement, expert review or site contact. The first session froze its model ([`frozen.csv`](frozen.csv)) before opening the study's notes. The second checked it and corrected this note (last section). Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified. Sources: [`sources.csv`](sources.csv).

## Result

**No real site passes.** A figure at or below $5 survives only as a paper case: a hypothetical site of about 280,000 net t CO2 a year or more, with consent to discharge un-neutralized water and with every cost assumed. That site would now be using about 400,000 t of sulfuric acid a year for neutralization alone. The largest use we could document is equivalent to 54,000 t.

**Sentence for the summary:** "Letting alkaline wastewater take up CO2 instead of acid reaches $5 per net tonne only on paper, at a site of about 280,000 t a year or more (120,000 without a registry fee) that has consent to discharge; no such site is known, and the one real works found is worth an estimated 15,000-24,000 t a year at roughly $27-87."

## Reconciled cost, $ per net tonne [D on A]

| Site, net t/y | Worst (consent refused, contactor) | Worst (consent granted) | Central | Best | Best, no registry |
|---|---:|---:|---:|---:|---:|
| 20,000 | 290 | 141 | 68 | 31 | 23 |
| 100,000 | 189 | 40 | 19 | 10 | 5.7 |
| 500,000 | 163 | 14 | 6.4 | 3.6 (paper case) | 1.6 (paper case) |

Central and best use Puro's fee and assume consent. Central without a registry fee at 500,000 t is $4.5, also a paper case. The blind model gave 345 / 60 / 14.5, 197 / 15.6 / 3.24 and 167 / 4.99 / 0.99 (worst / central / best).

| Site size for $5, net t/y | Study | Blind best; central | Reconciled best; central |
|---|---|---|---|
| No registry fee | 61,000 | 57,000; 251,000 | **117,000; 424,000** |
| Puro fee | 180,000 | 176,000; 497,000 | **281,000; 701,000** |
| Isometric fee | 320,000 | never | **500,000; 2.2 million** |

## Is it removal from outdoor air?

Per equivalent of alkalinity no longer destroyed, at full sea-surface equilibrium [D]:

| Alkalinity | CO2 taken from air, mol | CO2 release avoided, mol | Removal share |
|---|---:|---:|---:|
| Hydroxide (and aluminate) | 0.85 | 0 | all |
| Hydroxide that ends as CaCO3 | 0.5 | 0 | all, but smaller |
| Carbonate | 0.35 | 0.5 | 41 % |
| Bicarbonate | -0.15 | 1.0 | none |
| Carbonate solids now dissolved in acid | 0 | 0.5 | none |

- **Where and when.** Nearly all uptake would occur in the sea after discharge, reaching 0.6-0.8 mol per equivalent after 3-4 years at most coasts and about 0.4 near Iceland [S, [He and Tyka](https://bg.copernicus.org/articles/20/27/2023/)]. They give no efficiency for the Mediterranean.
- **Loss at the outfall.** Runaway CaCO3 precipitation can cut uptake from about 0.8 to 0.1 [S, [Moras](https://bg.copernicus.org/articles/19/3537/2022/)]. Calcium-rich soda-works liquor is exposed to this. Brucite that settles adds nothing until it redissolves.
- **A basin first.** Strong liquor (0.05-0.1 mol/L) needs about 1.6-2.2 km2 for 20,000 t a year and at least $75-107/t for a lined pond [D on A]. The blind 8-50 km2 applies to diluted water at pH 9-11.
- **Baseline.** Alkalinity already discharged takes up CO2 anyway and earns nothing. Streams neutralized with flue or process CO2 offer no air removal.
- **Acid saved** ($132-198/t [D on A]) is in no headline figure. If the spared acid is a by-product that must then go to limestone, the study's net factor falls to 0.41 [D].

## Do sites this large exist?

| Stream | Acid used | CO2 equivalent | Evidence |
|---|---|---|---|
| Rosignano soda works, all uses, 2017 | 110,219.5 t of 36 % and 1,279.9 t of 33 % HCl | 48 kt/y at one-to-one; 41 at 0.85 | S ([decree](https://va.mite.gov.it/File/Documento/574322), PDF p.113), D |
| Rosignano, after sludge acid | 500-700 million equivalents | 15-24 kt/y net | D on A |
| Aughinish alumina | about 19 kt/y H2SO4 | at most 15 kt/y net | tonnage U; practice S |
| Gardanne alumina | none: CO2 since about 2019 | 8-10.6 kt/y | S, D ([screen](../../evidence/effluents/README.md)) |
| Cranston textile works | about 1.2 kt/y H2SO4, ended | about 1 kt/y | U |

**No documented stream exceeds 50,000 t CO2 a year.** We found no acid tonnage for Alunorte, the Australian refineries, chlor-alkali, pulp or steel. No discharge-records screen has been done.

**Rosignano may be far smaller.** The operator says the outfall is dosed with *33 %* HCl [S, [study](https://va.mite.gov.it/File/Documento/679794)]. The 2017 table lists only 1,279.9 t at 33 %, worth about 400 t CO2 a year. The rest is listed at 36 % with no stated use; dissolving carbonate sludge is one large user. The strengths may just be reported differently, so 15-24 kt is an inference and 400 t a possible reading [D].

**Aughinish.** Its 2021 impact assessment confirms that "concentrated sulphuric acid is employed to neutralise the process effluent" and says the residue-area effluent holds traces of sodium aluminate and carbonate [S, [p. 11-17](https://www.pleanala.ie/publicaccess/EIAR-NIS/312146/EIAR/EIAR%20Main%20Text/EIAR%20(All%20Chapters).pdf)]. The tonnage stays unverified: the regulator's pages refused access. The carbonate part is mostly avoided emission.

A qualifying site is unlikely. At Rosignano's total acid use per tonne of product, 281,000 t would need a soda works of roughly 5 million t a year even if every tonne of acid counted [D].

## Law

- Rosignano's outfall must stay at pH 5.5-9.5 [S]. Stopping the acid breaks this unless the permit changes.
- US permits with continuous monitoring allow only *unintentional* pH excursions, at most 60 minutes each and 7 h 26 min a month [S, [40 CFR 401.17](https://www.law.cornell.edu/cfr/text/40/401.17)].
- **Closest precedents.** Gardanne discharged at about pH 12-12.4 in 2016; its permit renewal was expected to require below 9.5, and it chose CO2 injection [S, [ICSOBA paper](https://icsoba.org/assets/files/publications/2021/Papers/BR16%20-%20Improvement%20of%20Discharged%20Water%20Quality%20by%20Alteo%20Gardanne.pdf)]. Washington State permitted a two-year alkaline-discharge pilot, removing up to 1,000 t in all [S, [news report](https://carbonherald.com/ebb-carbon-secures-historic-first-npdes-permit-for-its-macoma-mcdr-project/)], after cutting the allowed volume and strengthening monitoring [S, [Ecology](https://ecology.wa.gov/blog/july-2024/proposed-port-angeles-pilot-project-seeks-to-test-technology-to-pull-harmful-carbon-dioxide-out-of-t)]. Its pH limit was not read.
- We found no works permitted to stop neutralizing in order to remove CO2.
- A regulator would probably want a mixing-zone model, metals and toxicity tests, baseline ecology and continuous pH [A]. If it refuses, the cheap answer for the works is flue gas, which removes nothing from air.

## Independent check (31 Dec 2026, second AI session)

**Confirmed.** All four generated or frozen tables reproduced byte for byte before edits, and `results.csv` still equals `frozen.csv`. The chemistry factors, Puro's tiers, Rosignano's acid figures and pH band, and the exclusion of acid savings also hold.

**Corrected.**

- **The best case left out real costs.** Its $3.24 and $0.99 used $120,000 a year for monitoring at every size, a $0.23 Verra levy although no usable Verra method was shown, and no closure cost. The checked [ancillary rebuild](../ancillary/README.md) has $0.3-1 million a year at 100,000 t and $8.3-17 in total. With those lines the best case is $10 and $3.6.
- **Central** at 500,000 t: $4.99 to $6.4.
- **Fees.** Isometric uses the study's tiers ($6 at 100,000 t, $3 from 500,000 t) instead of a flat $8. I could re-read only the $8 band. Its fee includes the verifier, so its rows may double count some audit cost.
- **Uptake:** best 0.85 to 0.80, central 0.75 to 0.70, plus a small storage buffer.
- **Rosignano:** 16-26 kt at $19-72 becomes 15-24 kt at $27-87, or $19-79 without a registry fee.
- **Ledger:** every row at or below $5, in either cost column, now says PAPER CASE and names what is missing.

**Which lines fall with size.** Capital, permit, staff and most monitoring; registry fees in steps. Per-tonne sampling does not.

**The study's statements.**

1. *"$5 needs 61,000 / 180,000 / 320,000 t."* The arithmetic holds, but only with $100,000 a year of verification. Restate as about 120,000 / 280,000 / 500,000 at best.
2. *"Rosignano, 19-26 kt, $17-69."* "Too small" holds. The range is somewhat low, and the tonnage is not established.
3. *"No qualifying site is shown."* Holds.

**Weak points.** Every cost line except registry fees is assumed. The monitoring range was built for storage on land; open-water alkalinity needs a validated ocean model [S, [Isometric protocol](https://registry.isometric.com/protocol/ocean-alkalinity-enhancement/1.0)] and may cost more. No registry method was found that clearly covers leaving acid out.

Reproduce: `python3 -B replication.py` writes `results.csv`, [`check.csv`](check.csv), [`comparison.csv`](comparison.csv) and [`ledger.csv`](ledger.csv).

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Expected cost at real sites.** Rosignano is expected to cost $497 per net tonne ($27 only at best with consent), for about 760 expected net t a year; no documented site passes $20 ([site note](../../effluent_sites/README.md)). The $27-87 here assumes consent and is not an expected cost.
- (1 Jan 2027 session) A $20 expected cost needs about 374,000 net t a year at one works at the judged consent odds; the largest documented stream is worth 32,200 net t ([site note](../../effluent_sites/README.md)). Its 'about 280,000 t' remains the best-value size for $5.
- (1 Jan 2027 session) **Size of a passing wastewater works, one conversion.** The sizes quoted for $20 are on three bases: 905,000 t CO2-eq a year of alkali destroyed, about 602,000 net-equivalent, and about 356,000 net at full grant (374,000 in the site note). The search for such a works has been done: the largest documented is 48,400 t CO2-eq and no sector reaches it, which makes it very unlikely, not proven absent ([size of the alkali resource](../../alkali_bound/README.md)). *Corrected, 1 January 2027:* 905,000 t is at the earlier consent odds; at the settled odds an expected $20 needs about 1.06 million t CO2-eq a year (0.90-1.8 million; [consent note](../../consent_e20/README.md)).
- (1 Jan 2027 session) **Consent odds settled; wastewater figures moved.** Rosignano is now about $605 per expected net tonne (500-1,130), about 400-410 t a year, not $497 and 760. An expected $20 needs about 1.06 million t CO2-eq a year of alkali at one works (0.90-1.8 million), not 905,000; paper works of 100,000 and 200,000 t a year come to $101 and $56 ([consent note](../../consent_e20/README.md)).
