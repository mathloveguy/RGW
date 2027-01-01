# How long paid regrowth stands (desk check D8)

> **Later findings (1 January 2027):** the far-western Acre zone now has a published pasture area, and paid regrowth there is carried at $45 a net tonne (range $31-78), paper case with no parcel ([far-west note](../jurua_area_e20/README.md)).
>
> **Later findings (1 January 2027):** buying the pasture instead of paying its owner is dearer, about $135 a net tonne in Acre and $45 even with free land, paper case ([purchase note](../purchase_e20/README.md)).

AI model results from desk work. Nothing was measured by us, nobody was contacted and no expert has reviewed this. Forest regrowth is class C storage (decades only). It is **not durable removal** and does not count toward the study's verdict on removal from air.

## Findings

1. **No opened source measures how much paid natural regrowth is still standing in the Amazon or any similar place.** Unpaid regrowth is well measured. Paid land has to be inferred.
2. **The forest price goes up.** Documented land in Acre, Brazil: **$58** per net tonne (was $48). The far-western Juruá zone, whose area is only derived: **$45** (was $37). Size, and even direction, rest on a transferred ratio: changing it gives $42 to $82 in Acre.
3. **Unpaid Amazon regrowth mostly goes:** about 43% stands at 10 years and 20% at 20.
4. **If payments stop at year 30**, the same money buys much less later storage: $156 per tonne still standing at year 50 (Juruá $120).
5. **No documented design is at or below $20.** With no loss, failure or refusal at all, Acre is $30.

## Survival

Share of regrowth still standing after 10, 20 and 30 years.

| Land | 10 | 20 | 30 | Basis |
|---|---:|---:|---:|---|
| **Unpaid**, Brazilian Amazon, 1985-2017 | 43% | 20% | 10-20% (oldest groups, 21-32 years) | [Nunes](https://iopscience.iop.org/article/10.1088/1748-9326/ab76db), satellite maps |
| Unpaid, Peruvian Amazon landscape | 27% | 17% | - | [Schwartz](https://uriartelab.e3b.columbia.edu/sites/uriartelab.e3b.columbia.edu/files/content/Research%20Publications/2017/Schwartz_2017_Environ._Res._Lett._12_074023.pdf), curve read by eye |
| Unpaid, southern Costa Rica | - | 50% | 15% at 54 | [Reid](https://datadryad.org/dataset/doi:10.5061/dryad.31vb2c3), air photos |
| US paid tree planting: effect left, relative to years 5-8 | 84% | 78% | - | [working paper](https://ageconsearch.umn.edu/nanna/record/360765/files/75199_103891_105300_75199_103891_105300_CRP_trees_AAEA_041425.pdf); most contracts ended |
| China, cropland turned to forest | - | 37% at 18 | - | [Grain for Green study](https://storage.pardot.com/153411/17218463816omlwrIw/Zhang_WP24PZ1.pdf), coarse satellite, weak |
| **Modeled:** unpaid, Acre | 45% | 20% | 9% | carried here |
| **Modeled:** paid, while paid | 76% (66-87) | 60% (43-75) | 47% (28-65) | **not a measurement** |
| **Modeled:** 10, 20, 30 years after payments end | 61% | 37% | 23% | share of what stood when they ended |

Also: 60.6% of mapped Amazon secondary forest had been cleared again by 2017 ([Smith](https://www.alice.cnptia.embrapa.br/alice/bitstream/doc/1126687/1/gcb.15352-2020.pdf)). No survival curve for Acre was found (Nunes' 18% for Acre is the share of deforested land under regrowth, not a re-clearing rate), and none usable for Mexico, Colombia, Africa or Asia. Atlantic Forest and other rows are in `survival.csv`.

## Rates carried (per year)

| Input | Value (low, mode, high) | Kind |
|---|---|---|
| Unpaid re-clearing | 7, 8, 9% | Amazon satellite studies, not Acre alone |
| Paid ÷ unpaid | 0.10, 0.25, 0.50 | **transferred** from protecting old forest: Ecuador 0.22, Costa Rica 0.13 (sibling note); Uganda 0.47 is an upper bound, because only 32% of owners in the paid villages enrolled |
| Chance payment does nothing | 10% | assumed; never measured on paid regrowth |
| Fire | not added | the growth rate already carries it; adding 0, 0.4, 1% a year is a sensitivity |
| After payments ÷ unpaid | 0.25, 0.65, 1.0 | Uganda 0.89 for whole villages, about 0.66 for enrolled land; Ecuador 0.41 |

Paid land averages 2.8% a year. The old design's assumption (median 1.5%) works like a single rate of 1.7%.

In [Uganda](https://documents1.worldbank.org/curated/en/867301589223292444/pdf/Evaluating-the-permanence-of-forest-conservation-following-the-end-of-payments-for-environmental-services-in-Uganda.pdf), yearly loss was 2.8% paid against 6.0% unpaid, then 7.4% against 8.3% after payments ended. In [Ecuador](https://pmc.ncbi.nlm.nih.gov/articles/PMC7431125/), clearing on enrolled land nearly tripled when payments were suspended. In [India](https://conservancy.umn.edu/server/api/core/bitstreams/ebef74c7-2559-47d1-b26d-e8a1d1632a22/content), 430 plantations added no canopy. A brief search found no verified reversal record for a paid assisted-regrowth carbon project.

## Cost

Expected 2025 dollars per net tonne; carbon counted only while standing. All other inputs are [forest_design](../forest_design/README.md)'s, and the script first returns its $48.2 and $36.7.

| Case | Acre | 10th-90th | Juruá | 10th-90th |
|---|---:|---|---:|---|
| Old assumption | 48 | 31 to almost nothing left | 37 | 22 to same |
| **Measured unpaid rate, transferred to paid land** | **58** | 38 to same | **45** | 28 to same |
| No chance of no effect | 55 | 37 | 42 | 27 |
| Fire added on top (as first published) | 66 | 43 | 51 | 31 |
| Ratio 0.13 / 0.47 (no chance of no effect) | 42 / 82 | | 31 / 63 | |
| Payment does nothing | 259 | | 210 | |
| No clearing on paid land (US-like) | 33 | | 24 | |
| Payments end after year 10; counted at 30 | 74 | | 60 | |
| Stop at 30; counted at year 40 | 96 | | 74 | |
| Stop at 30; counted at year 50 | 156 | | 120 | |
| Stop at 30; counted at year 100 | 1,400 | | 1,070 | |

The 90th percentile is over $3,000 ("almost nothing left") because one draw in ten is land refused after preparation. The 80th percentiles are $225 and $178. The later-year rows add no new growth or cost.

Supply: Acre's $58 applies to about 0.09 Mt a year if 100,000 ha enrolled (assumed). At $50 or less, supply on land with a documented area is now none; Juruá, with a derived area, would give about 0.005 Mt a year at $45.

## Additionality

The floor is (r + k/(1-s))/(g(1-l)): rent, other cost, growth, leakage, and s, the share that would exist anyway. Since only 9% of unpaid regrowth lasts 30 years, s for standing carbon is small: even if all enrolled land would have started regrowing, the Acre floor is $16, as before. Land keeps re-entering regrowth; even counting the whole 18% as full-grown forest gives $16. The earlier stress case of s = 0.75 ($31) does not fit these figures for land in demand. Putting the measured baseline into the full model gives $51.5 (Acre) and $36 (Juruá); the headline keeps the old, less favorable share.

## Ruling

- **$48 moves up by about $10 and $37 by about $8.** Not proven: nobody has measured the paid rate.
- **$20:** no documented design, at any rate tried. The study's "no" stands.
- **D8:** the desk check is spent. Its pass mark, a measured standing share for this kind of land, was **not met**. Chance from reading more: set to 0 [A].
- **Replacement test:** follow paid parcels in the satellite record beside matched unpaid ones. It needs parcel boundaries and a data download the owner must approve. Chance of finding enough old paid regrowth parcels for a 10-year share: 0.1 [A]. It cannot produce a $20 or durable result.

## What a buyer or registry should require

Public satellite maps already give, free for each 30 m pixel: cleared or not each year, regrowth age and fire scars. With published parcel boundaries and matched unpaid land they measure the paid rate, the unpaid rate and the baseline. They do not give tonnes of carbon (field plots), damage under an intact canopy, or why land was cleared.

## Limits

The unpaid rates include short farm fallows, which enrolled land may not resemble. Juruá may differ from the Amazon average in either direction. The real programmes ($45-83 in forest_design) and the other forest figures are re-priced in the last section. Programme collapse (10% chance) is kept and may partly repeat the no-effect case.

Reproduce: `python3 standing.py` (standard library, under a minute). It writes `survival.csv`, `results.csv` and `ledger.csv`; `sources.csv` lists what was opened and what would not open.

## Independent check (1 Jan 2027, second AI session)

This is an AI check by the author of the challenged note, not expert review. The figures above are the corrected ones.

**Confirmed**
- As received, the script ran twice and reproduced its CSVs byte for byte. The README's headline and case figures matched them, and it returned forest_design's $48.2 and $36.7.
- *Survival, re-read in Nunes et al.:* 35%, 57% and "nearly 80%" re-cleared within 5, 10 and 20 years, and 10-20% left in cohorts aged 21-32 years. This covers the whole Brazilian Amazon, 1985-2017, not Acre, and includes farm fallows. The "30-year" share is really 21-32 years.
- *Loss is replaced, not stacked.* The new paid rate overwrites forest_design's 1.5% median. The count is unchanged: tonnes still standing at year 30, with growth and cost discounted at 7.5%. It is not tonne-years.
- *Expected cost* is total cost over total tonnes, refused land included. The 90th percentile does not drive it.

**Corrected**

| Item | Old | New | Why |
|---|---|---|---|
| Fire | 0-1% a year on top | sensitivity only | Double counted. The design uses growth of 2.3 t C/ha/y, not the 2.61 of unburnt stands. That 12% cut equals 0.4% a year over 30 years. |
| Uganda ratio 0.47 | "paid land" | upper bound | It compares whole villages, where 32% of eligible owners enrolled. Enrolled land did better. |
| Rate after payments, mode | 0.90 | 0.65 | Same dilution: 1 - (0.9/0.32)/8.3 = 0.66 |
| Acre, Juruá | 66, 51 | 58, 45 | fire removed |
| Standing at year 50 | 217, 168 | 156, 120 | both changes |

**Is 0.25 a fair transfer?** It is a reasonable guess, not evidence. Ecuador's matched comparison gives 0.23, and that alone would give $50 in Acre.
- *Reasons it may be too low:* regrowth is young and easy to clear, stands on land already proven useful, and is often a fallow due to be cleared. The payment studies covered standing forest that owners had so far kept.
- *Reasons it may be too high:* this design pays full pasture rent plus a premium, and guards the land. The studied programmes paid about $28-30/ha a year.
- I judge the first group stronger, so I kept the wide range up to 0.50 and the 10% chance of no effect.

**Weak points that remain**
- The 10% chance of no effect overlaps the 10% chance of programme collapse. Dropping either gives $55 in Acre.
- The note uses the measured loss for paid land but keeps the old share that would regrow anyway. Using the measured baseline too gives $51.5 and $36.

**Ruling.** Carry **$58 for documented Acre land (range $42-82)** and **$45 for Juruá (range $31-63, area derived)**. These replace $48 and $37, whose loss rate was a plain assumption. The ranges reflect the paid-to-unpaid ratio only.

**For the summary page:** Forest regrowth, which stores carbon for decades and is not durable removal, has an expected cost of about $58 per net tonne on documented Acre land ($42-82 depending on how well payment stops re-clearing, which nobody has measured), and no documented design reaches $20.

**What would settle it:** the yearly re-clearing rate on paid regrowth parcels beside matched unpaid ones, from satellite maps. That needs parcel boundaries and a data download the owner has not approved. It could narrow the range, but could not bring Acre to $20: with no clearing at all it still costs $33.

## The rest of the forest family with measured survival (1 Jan 2027)

**Checked and corrected; the [check below](#independent-check-of-the-family-part-1-jan-2027-second-ai-session) says which figures to carry.** "Measured" describes unpaid regrowth only; the paid rate is inferred.

AI desk calculation; nothing measured by us; no expert review. Everything here is class C (decades), not durable removal. `family.py` writes `family.csv` (about two minutes). The loss inputs come from one function that calls `standing.py`'s own draws; the other models are read from their scripts, and every "before" figure is recomputed. Dollars are expected cost per net tonne (central where marked). "Range" is the paid-to-unpaid ratio held at 0.10 and 0.50, with the figure at 0.13 and 0.47 (the convention behind $42-82) in brackets. Ranges are computed on 40,000 draws and scaled.

| Note and cell | Before | After | Range 0.10-0.50 [0.13-0.47] |
|---|---|---|---|
| reconcile_forest: Acre, central | 40.9 | 46 | 35-77 [37-72] |
| reconcile_forest: Acre, expected | 63 | 77 | 51-114 [54-107] |
| reconcile_forest: Pará, central; expected | 59; 96 | 67; 117 | expected 78-173 [83-162] |
| reconcile_forest: modeled land (paper), central; expected | 13.9; 24 | 15.7; 29 | expected 20-44 [21-41] |
| reconcile_forest: Acre zones 01-02; western Amazonas | 48; 37 | 58; 45 | 38-88; 29-69 |
| forest_design: Humbo, no later loss (two readings) | 19; 33 | unchanged | stock measured at 2017 |
| forest_design: COOPEAGRI, no later loss | 55 | unchanged | verified stock change to 2012 |
| forest_design: Khasi Hills, no later loss (two readings) | 19; 31 | unchanged | plot measurements |
| forest_design: Humbo, standing at 30 years | 47 | 84 (54 if still paid) | after-payment rate 0.25-1.0: 48-150; paid: 38-71 |
| forest_design: COOPEAGRI, standing at 30 years | 83 | **92** with Costa Rica's own unpaid rate; 176 with the Amazon rate (100 if still paid) | 67-126; Amazon rate 88-369; paid: 66-142 |
| forest_design: Khasi Hills, 20 more years | 45 | 77 (48 if still paid) | 43-142; paid: 34-64 |
| forest_design: Humbo, forecast for all 30 years (paid) | 47 | 59 | 36-94 [39-87] |
| renewal method: far-western design, 1,000 years | 56-77 | **67**-105 | 44-175 [48-162] |
| renewal method: Acre design, lost forest regrows | 71-101 | **84**-136 | 55-224 [60-208] |
| renewal method: Acre design, losses moved to stored CO2 | 71-94 | **81**-113 | 59-153 [64-147] |
| renewal method: modeled land, design (paper) | 38-46 | **44**-62 | 30-104 [32-96] |
| renewal method: modeled land, reconcile_forest (paper) | 41-51 | **47**-69 | 32-115 [35-107] |
| renewal method: ordinary Acre programme, lost forest regrows | 89-132 | **106**-178 | 69-294 [75-272] |
| classc_e20: trees among crops, Uganda (test; **carry 79**) | 79 | 69 | 44-105 [47-98]; 339 if payment does nothing |
| classc_e20: farmer-managed regeneration, Sahel (test; **carry 90**) | 90 | 98 | 66-144 [70-136]; 424 |
| classc_e20: trees in pasture; Kenya; Imperata grassland (test; **carry the old figures**) | 97; 133; 147 | 107; 118; 127 | 66-196; 505-642 if payment does nothing |
| classc_e20: trees among crops, 1,000 years, buy land (test; carry the old) | 109-166 | 113-160 | 61-272 |
| classc_e20: farmer-managed, 1,000 years, buy land (test; carry the old) | 123-188 | 154-226 | 86-372 |
| classc_e20: soil, grazing, mangroves | 350; 54; 104 | not re-priced | soil carbon or mangrove, not this evidence |
| agenda_e20: Acre forest without the four design choices | 77 | 77, unchanged | 51-114 [54-107]; it already used this loss |

**Why some rows do not move.** The no-later-loss programme rows count tonnes observed standing when they were reported, so survival to that date is already in them. That is not survival to year 30. agenda_e20's $77 and reconcile_forest's expected Acre case are the same case: $63 is its old-loss value and $77 its new one.

**Read with these limits.**
- The "standing at 30 years" programme rows count no cost after the reporting year, so the after-payment rate is the consistent one. The "still paid" figures leave that payment unpriced and are favorable.
- For Ethiopia, India, Costa Rica and all classc_e20 rows, the loss rate is borrowed from Amazon secondary forest. For trees that farmers plant or keep on working land this is a weak transfer, and none of those classc_e20 designs pays for keeping trees. Agroforestry's fall from $79 to $69 comes from replacing one assumption with a borrowed one; it is not evidence that the route got cheaper.
- A 1,000-year count needs payment and replanting to continue for all of it. If payments stop at year 30 and nobody renews, about 37% of the year-30 stand is left in year 50, 4% in year 100 and 0.1% in year 200 (expected values).
- The paper case falls to $17-20 only at a ratio of 0.10, on land that is modeled and has no site.
- Not re-priced: renewal/'s own $26-28 (already superseded), classc_e20's rented-land renewal rows and paper variants. (The grassland estimate is taken up in the next subsection.)

**Renewal rows.** The low end re-prices only the first cost and keeps the fund's own loss (median 1.2% a year) on land it owns and guards. The high end also applies the contract loss for 1,000 years. The range columns use the contract loss.

**One-line replacements for summary sentences** (as settled by the check; this note edits no other page).

| Page | Replacement |
|---|---|
| routes/README.md, table row and storage-for-decades bullet; INDEX.md, reconcile_forest row | Central figures are about $46 and $67 on priced Brazilian pasture and $16 on modeled land with no site. Expected costs are about $77 (range $51-114), $117 and $29, with re-clearing of paid land inferred from satellite studies, not measured. |
| INDEX.md, forest_design row; target20, real programmes | Real programmes, rebuilt with all costs, come to about $77-92 per tonne still standing at 30 years if payment stops when their records end (each uncertain by about a factor of two; $45-83 at the older assumed loss). |
| target20, renewal fund; INDEX.md and later-finding lines quoting $38-46 and $71 | A fund renewing the forest for 1,000 years needs at least about $81 a tonne with the best documented Acre design, $67-105 in the far-western zone and $44-62 on modeled land, at 3% real interest and with a steward that never fails. |
| INDEX.md, classc_e20 row; target20, working land | Keep: no documented working-land route is below about $79 ($90 at programme scale), against $58 for the best forest design. Add: loss of trees on working land has not been measured. |
| agenda_e20 | No change. |

## Independent check of the family part (1 Jan 2027, second AI session)

By the session that wrote reconcile_forest. AI check of arithmetic and method; no new source was opened.

1. **Reruns: pass.** Two runs of the original gave an identical family.csv and left the other CSVs untouched. So did two runs of the corrected script.
2. **"Before" figures: pass.** Every cell with a published figure reproduces it before the loss is changed (largest gap $0.2, on $97).
3. **Replaced or stacked: replaced, with one double count fixed.** Each note's yearly loss is overwritten. reconcile_forest never had a buffer. Khasi Hills took off the credit buffer and then charged the later loss as well; that row falls from $83 to $77. Collapse and refusal (10% each) are kept, as in the first part. Collapse may partly repeat the 10% "payment does nothing" draw; removing it takes about $4 off the best Acre design. Tonnes observed standing are left alone.
4. **COOPEAGRI: corrected.** The Amazon rate was used although this note already holds a Costa Rican one (half of unpaid regrowth gone in 20 years, 3.5% a year). With it the row is $92, not $176.
5. **Renewal: the time count is right.** The hazard is a yearly loss running for 1,000 years, as the renewal note defines it, not a loss per renewal period. But the borrowed rate describes land under contract, and these variants buy and guard the land. No evidence says owned land loses that much, so the low end now moves only the first cost.
6. **Agroforestry, $79 to $69: do not carry.** The borrowed loss is the lower one: 2.8% a year on average, against 3.7% in classc_e20 (its median is 3%, with a long upper tail). Mean survival to year 30 rises from 40% to 47%. Scaled to the old average, the borrowed loss gives $82, so the fall is only the lower rate. The same holds for Kenya and Imperata. An Amazon rate for paid natural regrowth says little about trees on farms where nobody is paid to keep them. All classc_e20 figures stay; the new ones are tests.

**Carried (all class C):** ordinary Acre programme $77 (51-114), Pará $117, paper case $29; real programmes $77-92 after payments end; renewal as in the table above; working land $79 and $90. The "still paid" programme figures are not carried, because that payment is not priced. Humbo with 30 years of costs and growth is $59 (36-94). `family.csv` has a `carry` column. **Still open:** nobody has measured loss on paid regrowth, on fund-owned forest or on farm trees. Nothing here is at or below $20.

7. **Second batch (below): confirmed, with two corrections.** A separate rewrite of the hectare model gives the same worst, floor, expected and draw-share figures.
   - *Worst and floor* follow reconcile_forest's definitions, with every input at one end and no refusal or collapse. Only the loss changes: 8% to 9% a year for the worst, 0.4% to 0.7% for the floor. Old and new losses are not mixed. The Acre floor also uses rent of $24, the cheapest zone, as it did before.
   - *Shares fit the mean.* For Acre the median draw is $82, and draws at or below $100 hold about 88% of the tonnes. $4,450 is not a ceiling: 10% of draws store nothing (refusal), and collapsed stands can cost more.
   - *Packet items 8 and 9* reproduce by hand from the average shares (17% regrowing anyway, 28% displaced).
   - *Corrected:* two rounding slips in the shares (Pará 32%; paper 71 and 78%), and the grassland range, which paired $73 on the borrowed loss with $107 on the old one. Carry **$59-107** unchanged, for the reason in item 6. Carry every other value in the table below.

### The cells still on the old loss (1 January 2027, second batch)

AI desk calculation, checked and corrected by the second AI session (item 7 above). Class C, not durable removal. `family.py` appends these rows to `family.csv`; earlier rows are unchanged. Same shared loss function: the inferred paid loss (a quarter of the unpaid rate, spread as above). Dollars are per net tonne.

| Cell | Before | After | Where quoted |
|---|---|---|---|
| Ordinary programme, documented-worst: Acre; Pará; modeled land | 3,310; 5,140; 1,340 | 4,450; 6,870; 1,800 | reconcile_forest; routes page |
| Best-defensible floor: Acre; Pará; modeled land | 5.0; 9.9; 2.3 | 5.3; 10.6; 2.5 | reconcile_forest; routes page |
| Draws at or below $20 / 50 / 100: Acre | 0.01 / 26 / 68% | 0 / 12 / 63% | reconcile_forest |
| Same: Pará | 0 / 4 / 46% | 0 / 1 / 32% | reconcile_forest |
| Same: modeled land (paper) | 30 / 75 / 82% | 16 / 71 / 78% | reconcile_forest |
| Net t per enrolled ha a year: Acre; Pará; modeled land | 2.7; 2.0; 2.9 | 2.1; 1.6; 2.3 | reconcile_forest |
| Expected Mt a year: Acre (0.1 Mha); Pará (1 Mha) | 0.27; 2.0 | 0.21; 1.6 | reconcile_forest; routes page |
| Share regrowing anyway 0, 40, 60% (best design) | 40, 66, 99 | 48, 80, 120 (base 58) | target20 packet, item 8 |
| Displaced clearing 0, 50% (best design) | 35, 69 | 42, 84 (base 58) | target20 packet, item 8 |
| Best design at 3% interest | 41 | 49 (already quoted) | target20 packet, item 9 |
| Ordinary programme, nothing discounted | 48 (against 63) | 56 (against 77) | target20 packet, item 9 |
| Imperata grassland, central | 47 | 47, unchanged | target20 page, item 7 |
| Imperata grassland, expected | 59-107 | **carry 59-107**; 73 (47-111 across the ratio) is a test | target20 page, item 7 |

- The worst case now takes "payment does nothing" with the highest unpaid rate (9% a year), the best case a ratio of 0.10 with the lowest (7%). At a ratio of 0.50 the worst Acre case would be about $1,250.
- The grassland figure was never a note: it is the reviewing model's quick estimate, and its inputs are restated in `family.py` from that session's scratch script. It depends on trees standing. Its central loss (2% a year) already equals the inferred paid rate. Its $77 and $107 cases raised the loss to allow for fire; with the borrowed Amazon rate in place of that allowance they become $76 and $78, which says nothing about fire on grassland. So the old range stays.

**One-line replacements.**

| Page | Replacement |
|---|---|
| routes/README.md, forest table row and storage-for-decades bullet | Cells: documented-worst 4,450; 6,870; 1,800; central 46; 67; 16; floor 5.3; 10.6; 2.5 (only the modeled-land floor still reaches $5). Expected $77, $117, $29, with 0.21 Mt a year on 0.1 Mha in Acre and 1.6 Mt on 1 Mha in Pará. |
| target20 packet, item 8 | With the inferred loss (base $58): share regrowing anyway 0, 40% or 60% gives $48, $80, $120; displaced clearing 0 or 50% gives $42 or $84. |
| target20 packet, item 9 | At 3% interest forest is $49; with nothing discounted the ordinary programme is $56 instead of $77. |
| target20 page, item 7 | Regrowth on Philippine or Indonesian grassland (decades): no change: central $47, expected $59-107 (a quick estimate, not a note; loss on grassland not measured). |

