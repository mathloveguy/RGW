# Air tests of what European plants report losing: at the one plant measured with a tracer, the air estimate was about a quarter of one percent, some three times the firm's reported tonnes and a twelfth of the treaty panels' factor for the same steps

26 December 2026. AI reading of published papers, checked by a [second AI session](FEEDSTOCK_EU_VERIFY.md), without independent review. Nothing has been sent to anyone. **[S] means read only in a search summary or in another document's account of it.** This note tests one line of [FEEDSTOCK.md](FEEDSTOCK.md): that EU firms report losing 0.03% of ozone-depleting gases used as feedstock, while the panels assume about 3.6% of production.

**For HCFC-22 the one plant measured with a tracer gas lost about a quarter of one percent as a whole site. That is far below the panels' factor, and it is not a test of the 0.03% that firms report for the use step alone.** In 2022 researchers released a tracer near the HCFC-22 and fluoropolymer plant at Dordrecht (Netherlands) and measured the plume at the Cabauw tower. The whole site was found to emit 62 (44–76) t of HCFC-22 a year, 0.25% (0.16–0.32%) as an emission factor. The firm had reported 22 t of all HCFCs for 2021 and 19 t for 2022 [S: the campaign group EIA's table, citing the study and the Dutch register]. We could not open the paper. Its [air data](https://doi.org/10.5281/zenodo.11208168) are public, and ratio calculations on them give about 50–64 t of HCFC-22 a year across the methods tried (`python3 -I feedstock_eu.py tracer data_subset.csv`; [second check](FEEDSTOCK_EU_VERIFY.md)).

**For carbon tetrachloride and methyl chloroform the gap is with the EU's release register, not with any firm's feedstock report.** Air-based emissions were 4 to 35 times the register, and those studies cannot separate feedstock plants from chlorine plants, waste sites and landfills.

## The two rates do not measure the same thing

**The 0.03% appears to cover only the use step.** The EU's [March 2025 letter](https://ozone.unep.org/system/files/documents/EU-250325_Letter_DecXXXVI_5_feedstocks.pdf) to the ozone secretariat says neither "make-up" nor "emissions" is defined in the regulation. By common practice, emissions are gas "exiting the feedstock chamber through leakages", divided by the quantity fed in (PDF p. 7). Losses in making the gas are outside it. The panel's matching figure is 0.6% for conversion, not 3.6%, which also has 2.5% for production and 0.5% for supply ([2024 report](https://ozone.unep.org/system/files/documents/TEAP-May2024-Progress-Report.pdf), Table 5-9, p. 63). So like for like the gap is about 20-fold, not 120-fold.

**The average also hides a wide spread.** From the same letter (PDF pp. 7–11):

- HCFC-22 made into tetrafluoroethylene, 2023: about 55,000 t used and 17 t reported lost, 0.03%; the highest user reported 0.05%. (The letter prints ozone-weighted tonnes; we divided by 0.055.)
- About half of all reporters in 2012–2023 stated losses above 0.1%, and about a quarter below 0.01%. In 2023 the highest was 9.9%, for a small pharmaceutical use.
- Reported HCFC-22 losses fell from about 165 t in 2012 to 3–4 t in 2019, were about 30 t in 2022 and 17 t in 2023, on use that ranged from about 55,000 to 82,000 t (read from charts, apart from 2023). The letter credits the fall to 2015 to some companies. It does not say whether plants or methods of estimate changed.

The European Environment Agency gives 0.04% for 2022, 0.03% for 2024 and 0.02% for 2025 [S].

## Published tests

"Air" is the estimate from measurements, for all sources in the area unless stated.

| Gas | Region, years | Air | Reported | Ratio | Source | Read |
|---|---|---:|---:|---:|---|---|
| HCFC-22 | Dordrecht site, 2022 | 62 (44–76) t/yr | 22.1 t (2021), 18.7 t (2022), all HCFCs | 3 (2–4) | [EIA 2024](https://ozone.unep.org/system/files/documents/EIA_HFC-23_Oct%202024%20Spreads_0.pdf), Table 3, p. 11, citing [Rust 2024](https://doi.org/10.1038/s41586-024-07833-y) | [S] |
| HFC-23, by-product | Dordrecht site, 2022 | 47 (36–55) t/yr; 0.19% (0.13–0.24%) of HCFC-22 | 17.4 t (2021), 10.4 t (2022) | 3–5 | Same; the 0.19% is in the paper's abstract | Abstract; tonnes [S] |
| HFC-23 | NW Europe, 2023 | 1.3 ± 0.5 or 1.1 ± 0.4 Mt CO₂e (two models) | 0.1 | 11–13 | [De Longueville 2026](https://doi.org/10.5194/acp-26-7647-2026), Table 2 | Passages |
| HFC-23 | Italy, 2008–2010 | "10 to 20 times" the report | almost none | 10–20 | [Keller 2011](https://doi.org/10.1029/2011GL047976) | [S] |
| HFC-23 | Six European regions, 2009–2016 | 300 ± 50 t (2013), 170 ± 30 t (2016) | "in general, larger than reported" | not given | [Simmonds 2018](https://doi.org/10.5194/acp-18-4153-2018), pp. 4162–4163 | Passages |
| Carbon tetrachloride | Europe, 2006–2014 | 2,200 ± 800 t/yr; 1,538 ± 485 t in 2014 | EU register | 35 on average | [Graziosi 2016](https://doi.org/10.5194/acp-16-12849-2016), pp. 12853–12854 | Results |
| Carbon tetrachloride | Hot spots: S France, central England; Benelux | grid cells near sites | EU register | about 10; 5 | Same, p. 12854 | Results |
| Carbon tetrachloride | United States, 2008–2012 | 4,000 (2,000–6,500) t/yr | 60 t, toxics inventory | about 67 | [Hu 2016](https://doi.org/10.1073/pnas.1522284113) | Abstract |
| Methyl chloroform | SE France, 2002–2012 | 490 ± 50 t (2002), 200 ± 60 t (2012) | 44–84 t in 2007–2009 and 2011; 5 t in 2010 | about 4 | [Maione 2014](https://doi.org/10.5194/acp-14-9755-2014), Table 2 | Results |
| HCFC-142b | Central and western Europe, Dec 2012–Aug 2013 | 530 (360–700) t/yr | not given | none | [Schoenenberger 2018](https://doi.org/10.5194/acp-18-4069-2018), Table 3, pp. 4081–4083 | Passages |
| HCFC-22 | Same | 3,100 (1,700–4,500) t/yr | not given | none | Same | Passages |
| HCFC-22 | NW Europe, 2020 | 400 ± 207 t/yr (column labels uncertain) | not given | none | UK government monitoring report, 2021 | [S] |
| PFC-318, by-product | NW Europe, 2013–2017 | 26 ± 13 t/yr | not given | none | [Mühle 2019](https://doi.org/10.5194/acp-19-10335-2019), section 5.3.2 | Passages |
| HCFC-133a, HCFC-132b, intermediates | Near Lyon, to early 2017 | "strong" and "weaker"; tonnes not derived | not given | none | [Vollmer 2021](https://doi.org/10.1073/pnas.2010914118), p. 4 | Passages |
| HFC-23 | Japan, 2008 | 200 ± 30 t | 19 t (2007) | over 10 | [Stohl 2010](https://doi.org/10.5194/acp-10-3545-2010), p. 3556 | Passages |
| HCFC-142b | Japan, 2008 | 600 ± 100 t | 690 t (2007, all uses) | about 1, but not a test: the 690 t was the calculation's starting estimate | Same, Table 6 | Passages |

What the authors say about sources:

- **Carbon tetrachloride, Europe:** under-reporting, sources outside the register, chlorine plants or old landfills. **United States:** the pattern matches reporting industrial sites better than landfills or population. The authors point to chlorine production and processing.
- **Methyl chloroform:** the French area has landfills, waste disposal and halogen chemical plants. The study does not choose between them.
- **HCFC-133a and HCFC-132b:** the events ceased in early 2017. The authors give the end of HFC-134a production at Pierre-Bénite that quarter as a possible explanation. A weaker HCFC-133a source remains at the German HFC-134a site near Frankfurt.
- **HFC-23, 2023:** some countries report it inside a mixed category, and the models handle point sources poorly, so the 11–13 is not a clean ratio.

**Not found:** a test for Europe, the US, Japan or Korea of HCFC-124, HCFC-31, CFC-113, CFC-113a, CFC-114a, CFC-115 or CFC-13; any European carbon tetrachloride estimate after 2014; any US or Korean test of HCFC-22 from a feedstock plant. Air sampled at Tacolneston (England) in 2015–2017 showed no enhancement of CFC-113a, so no source nearby ([Adcock 2018](https://doi.org/10.5194/acp-18-4737-2018), section 3.2.1).

## Worked cases

[`feedstock_eu.py`](feedstock_eu.py) reproduces these (`python3 -I feedstock_eu.py`).

**1. HCFC-22 at Dordrecht: the panels' factor is ruled out for this plant.** The published tonnes and factors for both gases imply about 25,000 t of HCFC-22 a year. The site makes the gas and converts it, so the matching factor is production plus conversion, without the 0.5% for shipping: 3.1% (1.2–4.9%; 2024 report, Table 5-9). That would be about 770 t, or about 300 t at the low end. The air showed 62 t, covering production and use together. At 0.03% use would lose 7 t; the study cannot split the two steps, so it does not refute that figure. Two limits: periods when the gas destruction unit failed were left out, and seven weeks were scaled up to a year. In 2023 the site vented about 4.5 t in one tank inspection [S].

**2. HCFC-142b in the EU: 3.6% looks too high, but is not excluded.** From the letter's charts, feedstock use in 2013 was about 31,000 t, if nearly all HCFC other than HCFC-22 was this gas. At 3.6% that is 1,130 t, above the 530 (360–700) t seen in the air for all sources, foam included. The air total is 1.7% (1.2–2.2%) of use. The catch: we do not know how much was made in the EU. If only the roughly 13,000 t that reported methyl chloroform could yield was made there, the panel's factors give about 670 t, inside the range.

**3. PFC-318 across north-western Europe: the region's plants emit far less than the world rate.** The world factor of 0.3% would give about 230 t a year for EU use of 75,000 t. North-western Europe showed 26 ± 13 t, about 0.035% (0.02–0.05%) of that use. The region had an estimated 14% of world PTFE output in 2015 and about 1% of the world's PFC-318 emissions (Mühle 2019, section 5.3.2). The denominator is rough: Italy is not in the air total, and the UK is.

**4. Carbon tetrachloride: the air sets no useful ceiling.** EU feedstock use was about 30,000 t in 2012 and 2014, with about 7–10 t reported lost. European emissions from all sources were 5–8% of that use, so 3.6% would fit, and so would a much lower rate with large other sources.

## How typical is Dordrecht?

**Far cleaner than the world average on two by-products, but not shown to be unusual for north-western Europe.**

| By-product | Dordrecht, 2022 | World average | Ratio |
|---|---|---|---:|
| PFC-318, from converting HCFC-22 | 3–8 t a year, 0.012–0.03% of the HCFC-22 made (our calculations on the study's public data; the low end is the tracer method in normal running, the high end scales by HFC-23 and includes one large event on 24 June, when the tracer was off; [PFC-318 note](PFC318.md)) | 0.31% of HCFC-22 made for feedstock; 2,320 t in 2020, 24 Mt CO₂e ([Mühle 2022](https://doi.org/10.5194/acp-22-3371-2022), abstract and pp. 3373–3376) | 9–27 at the published central output; about 4–40 with its error and the unknown share cracked on site |
| HFC-23, from making HCFC-22 | 0.19% (0.13–0.24%) of the HCFC-22 made | 14,200 ± 700 t in 2023, about 1.2% of the 1,175 kt of HCFC-22 reported for all uses that year (science panel's [September 2025 report](https://ozone.unep.org/system/files/documents/SAP_Report_on_HFC_23.pdf), p. 1); 14,000 ± 1,000 t in 2024 ([2026 assessment summary](https://ozone.unep.org/sites/default/files/2026-12/OA2026%20Exec%20Summary_26Oct2026_highres.pdf), p. 14). Some HFC-23 has other sources | about 6 (5–9) |

The 2022 study could not tell whether plants in developed and developing countries emit PFC-318 at similar rates, and asked for measurements "covering individual countries and facilities" (p. 3376). Dordrecht is one such measurement. By our calculation its rate is roughly 4 to 40 times below the world's, so most of the world's PFC-318 must come from plants that emit far more per tonne.

**For scale only: a later US limit is lower than the rate measured.** US law, which does not apply in the Netherlands, has from 1 October 2022 capped a US line's HFC-23 emissions at 0.1% of the chemical it is meant to make ([40 CFR 84.27](https://www.govinfo.gov/link/cfr/40/84?sectionnum=27)). The 0.19% (0.13–0.24%) estimated from air at Dordrecht for June–August 2022, before that date, is higher, with failure periods left out. This is a comparison, not a finding about compliance with any rule. The EU's condition names no number: by-product HFC-23 must be "destroyed or recovered for subsequent use, using best available techniques" (Regulation 2024/573, Article 4(6)). The plant's rate may be below the US figure now. The firm told the technology panel that a new abatement system, in place since the end of 2023, cuts its fluorinated organic emissions by a further 80% and ends releases when the thermal oxidiser fails (September 2026 report, p. 36, footnote 78). No air measurement since then has been published that we found.

**North-western Europe as a whole is also low.** Its PFC-318 is about 0.035% of EU use (case 3), one to three times Dordrecht's rate and a ninth of the world's. Dordrecht's 47 t of HFC-23 in 2022 is about half of what the air showed for the whole region in 2023. So the evidence reads: European plants emit far less per tonne than the world average, and Dordrecht may be ordinary among them.

**The comparison is not quite like for like.** The published Dordrecht figures leave out periods when the destruction unit failed, and the world average includes everything. Our method also gives HFC-23 about 20% below the published figure, so our PFC-318 may be low by a similar share.

**This gives no world rate for HCFC-22 leaks.** By-products escape through vents that a plant either burns or does not; leaks of the main gas depend on seals, tanks and transfers. But a plant that is roughly 6 and 10–25 times below the world average on the two gases the air can check should not be assumed average on the third. The comparison also rests on our own calculation for PFC-318 and on a plant output inferred from the published HFC-23 figures.

## What this means for the Commission's assessment

**The evidence supports neither side's headline.** The strongest reading against our own note is this: the only plant-level test in the EU, on the gas with the largest share of our climate estimate, found a loss about 12 times below the panels' factor for production and use (3.1%) and below its low end (1.2%). The site destroys its waste gases by burning. The panels' factor is a general one, not a measurement of any plant. A claim that EU use of HCFC-22 "loses 3–5%" is therefore not supported by present evidence. That evidence is one plant, seven weeks, with failures left out.

**The case for measurement survives.** At the same plant the published air estimate was about three times the reported tonnes for HCFC-22 (all HCFCs reported) and three to five times for HFC-23 [S for the tonnes]. The study's scaling from seven weeks and the firm's own method are not known to us, and this does not show a reporting breach. The gaps for carbon tetrachloride and for HFC-23 across north-western Europe are larger. The reported rate leaves out production losses and rests on terms the regulation does not define. One plant with abatement says nothing certain about the others. The useful request is narrower than in FEEDSTOCK.md: define the boundary (production, storage, use), and check reported tonnes with a tracer release at each large site, a method already shown to work.

## How it was checked

- **Added on 26 December, read in the original by the lead:** the US rule's paragraph (a) and the panel report's p. 36 with footnotes 77 and 78.
- **Read in the original:** the EU letter in full, including its charts; the results sections of Graziosi 2016 and the source passages, tables and abstracts of the other open papers as marked "Passages" or "Results"; EIA's Table 3 and the text around it. Hu 2016 and Rust 2024 were available only as PubMed abstracts.
- **The key number is second-hand, with one check of our own.** The 62 t of HCFC-22 comes from EIA, a campaign group that argues for tighter control. The journal's page could not be opened. EIA's HFC-23 factor matches the paper's abstract, and its two gases imply the same plant output, which supports the transcription. The session's lead then read EIA's table in the original and ran a ratio calculation on the study's public data file (186 air samples at the tower, 17 June–3 August 2022, with the tracer's release rate): 51–59 t of HCFC-22 a year against the published 62 (44–76), and 37–39 t of HFC-23 against 47 (36–55). The second check tried seven other methods and got 50–64 t and 36–39 t. HFC-23 comes out about 20% low by every method, so the paper does something we have not reproduced. The paper's own method is not known to us, and the plant's output (about 25,000 t) is inferred from its HFC-23 figures. The data file asks users to acknowledge its providers, and to offer co-authorship for substantial use; it is not stored here. **Read the paper before relying on the figure.**
- **Read from charts by pixel count,** scaled to the letter's printed 2023 figure: all EU use and loss figures for years before 2023. Good to about 1,000 t of use. For HCFC-22 a second chart gives the same 2013 use. Loss bars read against the axis by the second check and by eye are about 4% lower than our first scaling, and the text now uses them.
- **Conflict between studies:** Graziosi 2015 put European HCFC-22 at 12,100 ± 2,000 t for 2012 ([2022 assessment](https://ozone.unep.org/system/files/documents/Scientific-Assessment-of-Ozone-Depletion-2022.pdf), Table 1-3, p. 77), four times Schoenenberger's 3,100 t a year later. Areas and methods differ. If the lower study is biased low, case 2 weakens.
- **Read only in search results:** the agency's yearly rates, Keller 2011, the UK report's HCFC-22 table, the 2023 venting.
- **Unknown:** HCFC-22 output and loss at the other EU fluoropolymer sites; plant capacities for HCFC-142b; whether the letter's emissions include storage and transfer, which the 2024 regulation now requires.
- **Second check:** a second AI session [checked this note](FEEDSTOCK_EU_VERIFY.md) at the cited places. The table's figures matched, apart from seven points: an opening sentence that contradicted case 1, a wrong range of use, a loss scale about 4% high, a comparison with 3.6% where 3.1% is like for like, two rounded or over-firm statements, and a world HFC-23 share that the saved panel material makes 1.2%. All are corrected here. The lead confirmed in the sources the chart's bars, the factor's three components, the 14% of PTFE output, the 1,175 kt of HCFC-22 and, earlier, the letter's definitions and Table 1, EIA's Table 3 and the 35-fold and hot-spot figures.
- **Still unchecked:** Hu 2016's 60 t, Keller 2011, the UK report's table, the 2023 venting and the agency's yearly rates.
