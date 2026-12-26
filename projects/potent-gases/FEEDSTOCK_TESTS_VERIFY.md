# Check of the published air tests note: the figures mostly hold, but the Chinese abstract gives no HCFC-22 loss rate, and "points to a few percent" is too strong

26 December 2026. Second AI check of FEEDSTOCK_TESTS.md, without independent review. Nothing has been sent to anyone. **[S] means read only in search results.**

**The abstract on three Chinese plants is compatible with a loss of a few percent. It does not show one.** It gives no tonnes of HCFC-22, no output and no HCFC-22 share. The note's two routes are conditional arithmetic. The second caps HCFC-22 tonnes (at the stated total) and puts no floor under them. **The Indian flight hint also fails as a bound:** another flight in the same figure has a sample with HCFC-22 and HFC-23 raised together, far above what a 3.1% loss would give.

The proposed replacements were already in [FEEDSTOCK.md](FEEDSTOCK.md), [PFC318.md](PFC318.md), [README.md](README.md) and [GLOBAL.md](../GLOBAL.md) when this check ran, so the corrections below cover those files too.

## Verdicts

| Claim | Verdict | Evidence |
|---|---|---|
| The abstract "points to a few percent"; "well above 0.25%" (title) | **Not supported** as a statement about HCFC-22 | [Abstract](https://doi.org/10.5194/egusphere-egu25-3966): "The total emissions of HCFCs and HFCs from the three plants are 56.62 Mt". No figure for HCFC-22. At 400 thousand t of output, 0.25% is 1.0 thousand t, or 3.1–3.5% of the 56.62 Mt (ours). Nothing read excludes that, although it would mean the other HCFC is nearly all of the HCFC part |
| The plume measures production losses | **Not supported** | The same group's [2023 abstract](https://doi.org/10.3390/atmos14050817), on chemical plants in China: gases at three of its four plants "were emitted not only during fluorinated production and by-product processes, but also during usage processes, with respect to refrigeration and air-conditioning or foam insulation materials". Whether these are the 2024 plants is not established |
| Default factors 4% (2019) and 0.5% (2006) | 4% confirmed; 0.5% consistent, original not read | [2022 assessment](https://ozone.unep.org/system/files/documents/Scientific-Assessment-of-Ozone-Depletion-2022.pdf), Box 7-2: "the Tier 1 default emissions factor of 4% for fluorochemical production (IPCC, 2019)". The abstract's two ranges differ by about 8 times, as 4% and 0.5% do |
| The factors apply to HCFCs | Could not check | National inventories cover HFCs and other gases outside the Montreal Protocol. The assessment borrows the 4% for ozone-depleting feedstocks; the abstract's authors apply "IPCC" factors to "HCFCs and HFCs" without saying how. The [US inventory](https://www.epa.gov/system/files/documents/2024-04/us-ghg-inventory-2024-chapter-4-industrial-processes-and-product-use_04-18-2024.pdf) treats by-product HFC-23 from HCFC-22 plants separately from the default for other fluorochemicals. If the six HFCs include HFC-23, route 1 may not compare like with like |
| "20–76%" | Meaning unknown | The abstract says "approximately 20–76% of the bottom-up national emissions" and does not say what the range is over. The note does not claim to know |
| Route 1: "They would still have lost about 0.8–3.0%" | **Not supported** as written | Holds only for all eight gases together, if the national figure is factor times output of the same gases. It gives nothing for HCFC-22 alone |
| 207.0435, 101.4699, 91.298 thousand t | Confirmed, with limits | [Panel report, September 2023](https://ozone.unep.org/system/files/documents/TEAP-MCTOC-response-to-decision%20XXXIV7-report-september2023.pdf), Table 3.4, p. 22: output (not capacity) in 2018, of 11 plants "that applied for government subsidies". Each is the largest listed in its province. The air samples are later, and the sampled plants are not named |
| 30.6 Mt is 15.6–17.4 thousand t of HCFC-22 | Confirmed as arithmetic | Uses warming factors 1,960 and 1,760, which the note should name. The abstract does not say which the authors used |
| Second HCFC could be HCFC-142b | Could not check | 142b has a higher warming factor than HCFC-22 (2,070 against 1,780 in [Say and others](https://doi.org/10.5194/acp-19-9865-2019), Table 1). Any 142b lowers the HCFC-22 tonnes |
| "about 16 times too high" | **Corrected** | True only if the whole HCFC part is HCFC-22 and the output is 400 thousand t. A small HCFC-22 share would do the same |
| Published abstract or highlights of the 2024 paper | Could not check | archive.org's availability service returned no snapshot for the DOI or the ScienceDirect page. Provinces, dates and sample count stay [S]; the provinces I saw [S] were in a summary of the 2023 paper |
| India: 5.6 (4.3–7.1), 55 thousand t, "over 98 %" | Confirmed | p. 9870 and p. 9879; Table 4. The 55 is extrapolated from 2006–2015 statistics. "At most about 10%" uses the central value; the top of the range gives 13% (ours) |
| "The authors attribute the HCFC-22 to refrigeration" | Confirmed, but it is partly an assumption | The enhancements suggest "usage of these substances as a refrigerant is widespread"; for the inversion "we assume population to be a reasonable proxy" |
| Flight 10: HFC-23 up, HCFC-22 flat | Confirmed | Read from the figure's 2067-pixel image; Table 2 gives 9 July, NE India |
| Flight 10 shows a loss under 0.8–1.4% | **Not supported** | In Figure 2, flight 8 (5 July, NW India) has a sample with HFC-23 about 15 ppt and HCFC-22 about 67 ppt above background, at the same position in both panels (chloroform is raised too). If all from one plant releasing 2.2% HFC-23, that is a loss near 12% (ours). Flight 7 has HCFC-22 up about 75 ppt with HFC-23 up only a few. Other sources may explain both, but then single samples bound nothing in either direction |
| Eastern China 61.07, 59.43, 58.80; 88.13, 87.23, 64.89, 86.89 | Confirmed | [Supplement](https://acp.copernicus.org/articles/23/9401/2023/acp-23-9401-2023-supplement.pdf), Table S3 |
| "population explains HCFC-22 well" | Confirmed | Supplement p. 6: "population density still serves as good proxy for HCFC-22 emissions" |
| "Emissions above that share were about 6 ... and 24" | **Corrected** | It is 35% of a bottom-up national total read off Figure S6b, which the note must say. The authors read the same figure as agreement: results are consistent "with the inventory-based HCFC-22 emissions" |
| China 65.3 ± 6.6 thousand t, 2008 | Confirmed | [Stohl and others 2010](https://doi.org/10.5194/acp-10-3545-2010), abstract |
| "Plants do leak visibly" | Too strong | Same paper: "While loss during manufacture is only one source of HCFC-22, most of the factory locations ... are associated with high a posteriori emissions" |
| 297 ± 54 (2024); 1,180 (2023) | Confirmed | [2026 assessment summary](https://ozone.unep.org/sites/default/files/2026-12/OA2026%20Exec%20Summary_26Oct2026_highres.pdf); science panel's [HFC-23 report](https://ozone.unep.org/sites/default/files/2026-08/SAP_Report_on_HFC_23.pdf) (not the panels' September 2026 report) |
| The panels' 35,000 t and the assessment's 4–8% are "times output" | **Corrected** | Times **feedstock** output: 990,395 t in [2024](https://ozone.unep.org/system/files/documents/TEAP-reponse-to-decision-XXXVII-2.pdf) (p. 14); 713 thousand t in 2019 (Table 7-1) |
| China 126, 121, 116 "one inventory" | **Corrected** | 2022 assessment, Table 1-3, series marked "Bottom-up", from Li and others 2016, a [projection to 2050](https://doi.org/10.1016/j.atmosenv.2016.02.038). These are forecasts made before the years measured |
| China 172 ± 40, 154 ± 39, 160 ± 22 | [S] confirmed | A second search summary gives the same values for [Sun and others 2024](https://doi.org/10.1021/acs.est.4c02169) |
| Lickley: 9.3 thousand t; 2% prior; about 1.7% of use | Confirmed | [Table 3 and section 2.1](https://doi.org/10.5194/acp-22-11125-2022): "A prior mean leakage rate of 2 % was assumed"; 1.7% follows from the script |
| Liu Heping: "about 70%" | Could not check | nature.com answered 503; search summaries did not give the figure |
| 40 CFR 98.154(e): 1.5% | Confirmed | Loss factor 1.015 "or another value that can be demonstrated", "to account for losses of HCFC-22 between the reactor and the point of measurement". [EPA's technical document](https://www.epa.gov/sites/default/files/2015-02/documents/subparto-tsd.pdf) says it is "the midpoint of the one-to-two-percent range of product loss rates cited by the affected facility" |
| "the Chinese test document above follows the same method" (1.5%) | **Corrected** | The [test document](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202401/W020240108539765157912.pdf) names a loss factor but I found no value in it. The 1.5% is in [HJ 1420—2025](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/dqhjbh/dqgdwrywrwpfbz/202512/W020251212386499402390.pdf) |
| Guide's 0.5%, p. 91; section 5.5.2, 667 and about 95,000 ppt | Confirmed, one wording point | Two firms were tested (A and B); the fence values are for B. [Guide](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk05/202601/W020260104720924663816.pdf) |
| Louisville 652,688 lb | Could not check | One aggregator summary [S] gives 315,373 lb with no year. 296 t is not impossible beside 250.5 t of emitted HFC-23. "At least about 8 thousand t" assumes HFC-23 at 3% of output |
| "'nearer Dordrecht' is now the less likely end for China" | **Not supported** | Rests on the two items above |

## Corrections to make

### FEEDSTOCK_TESTS.md

1. Title. "Air sampling at three Chinese plants points well above 0.25%, but no published measurement settles the rate" → "No published air test settles it: an abstract on three Chinese plants gives emissions but no HCFC-22 rate"
2. "**We found one published emission estimate for HCFC gases at Chinese fluorochemical plants, and it points to losses of a few percent rather than 0.25%.**" → "**We found one published emission estimate for HCFC gases at Chinese fluorochemical plants. It is compatible with losses of a few percent, but gives no HCFC-22 loss rate.**"
3. Table. "**Points to a few percent.** Output not given" → "Compatible with a few percent. Neither output nor HCFC-22 tonnes given"
4. Table. "At most about 10%. One flight hints at under about 1.4% (ours, weak)" → "At most about 13% if all came from plants; single samples give no bound"
5. Table. "Plants do leak visibly. No rate" → "Emissions are high at most factory sites, which have other sources too. No rate"
6. "**The abstract alone puts the loss well above 0.25%, if its emissions are right.** Two routes, both ours:" → "**The abstract alone gives no HCFC-22 loss rate.** Two conditional calculations, both ours:"
7. "This covers all eight gases together, not HCFC-22 alone, and assumes the national estimates are simply factor times output of the same gases." → add "It says nothing about HCFC-22 alone, and may not be like for like if the HFCs include by-product HFC-23."
8. "That gives about 4%. If only half were HCFC-22, about 2%." → "That gives about 4% (warming factors 1,760–1,960). This is an upper figure for these tonnes and this output: a smaller HCFC-22 share lowers it without limit. Smaller plants would raise it."
9. "To bring the second route down to 0.25%, the estimate would have to be about 16 times too high." → "A loss of 0.25% would need HCFC-22 to be only about 3% of the 56.62 Mt, or the estimate or assumed output to be far wrong. The same group's 2023 abstract says plumes at such plants also carry refrigerant and foam use."
10. "**One Indian flight hints at a low loss.**" (whole paragraph) → "**Single Indian samples give no bound.** On flight 10 (9 July 2016) HFC-23 rises by 4–10 ppt while HCFC-22 stays flat. On flight 8 (5 July) one sample has HCFC-22 up about 67 ppt with HFC-23 up about 15, more than a 3.1% loss would give. Sources cannot be separated." In the strongest-argument section, "The Indian flight and the US report, weak as they are, point to lower losses." → "The US report, weak as it is, allows lower losses."
11. "Emissions above that share were about 6 thousand t a year in 2013–2015 and 24 in 2016–2019, or 1% and 4% of output there (ours)." → "Emissions above 35% of a bottom-up national total were about 6 thousand t a year in 2013–2015 and 24 in 2016–2019, or 1% and 4% of output there (ours). The authors themselves call their national scaling consistent with inventories."
12. "One inventory, as tabulated in the 2022 science assessment, gives 126, 121 and 116." → "One bottom-up projection made in 2016, as tabulated in the 2022 science assessment, gives 126, 121 and 116."
13. "At 1,180 thousand t of output (2023), 3.6% is 42 thousand t and 0.25% is 3. The gap of 40 is smaller" → "On the 978 thousand t made for feedstock (2023), 3.6% is 35 thousand t and 0.25% is 2. The gap of 33 is smaller" (change "42" in the next bullet to "35").
14. "The 4–8% of world HCFC-22 emissions given in the 2022 assessment is a 2–4% loss factor times output. The panels' 2026 figure of about 35,000 t is 3.6% times output." → "... times feedstock output. ... 3.6% times feedstock output."
15. "(40 CFR 98.154(e); the Chinese test document above follows the same method). This is a default, not a measurement" → "(40 CFR 98.154(e); China's HJ 1420—2025 takes the same default). The US value is the middle of a 1–2% loss that one plant reported; it is not an air measurement"
16. "**The choice stays open, but "nearer Dordrecht" is now the less likely end for China, which makes most of the world's HCFC-22.**" → "**The choice stays open.** The Chinese abstract does not contradict a few percent and does not establish it."
17. "How it was checked": add the 2026 assessment summary and the science panel's HFC-23 report.

### FEEDSTOCK.md

1. Title. "a weaker estimate at three Chinese plants points to a few percent" → "a weaker estimate at three Chinese plants gives no rate"
2. "Dordrecht is probably cleaner than most, and air samples at three Chinese plants point to a few percent there, on weak evidence" → "Dordrecht is probably cleaner than most (by-product measurements); air samples at three Chinese plants do not contradict a few percent, but give no rate"
3. "a weaker estimate at three Chinese plants points to a few percent.**" (next-to-"The one tracer test" heading) → "a plume estimate at three Chinese plants gives no HCFC-22 rate.**"
4. "the loss would be about 4% (ours; [published tests](FEEDSTOCK_TESTS.md))." → "the loss would be about 4%, and lower if only part were HCFC-22 (ours; [published tests](FEEDSTOCK_TESTS.md))."

### README.md and GLOBAL.md

1. README: "an abstract on three Chinese plants points to a few percent, on weak evidence" → "an abstract on three Chinese plants gives emissions but no HCFC-22 loss rate"
2. GLOBAL: "Air samples at three Chinese plants (2024 paper, read only as an abstract) point to a few percent there, by a much weaker method" → "Air samples at three Chinese plants (2024 paper, read only as an abstract) give emissions but no HCFC-22 loss rate"

PFC318.md's new sentence ("one estimate at three plants, without a loss rate in what we could read") holds. So does FEEDSTOCK.md's next step 2, and "measured with a tracer gas" wherever used.

**Strongest argument against this check:** the abstract's 30.6 Mt for two HCFCs is large, HCFC-22 is very likely much of it, and a loss near 0.25% would need an unusual mix or a large error. A reader may fairly call it a lean towards more than 0.25%. It is still not a rate, and use-phase gas may be in the plume.

## Counter-examples looked for

**No second published air test of HCFC-22 losses at a plant was found.** Searches were in English and Chinese, including mobile-laboratory and satellite work; they were short and not a full review.

- **A US plant's own figure, not from air:** EPA's technical document says one plant recovers "on the order of 98 to 99 percent" of the HCFC-22 it generates, a 1–2% loss inside the plant.
- **Older figures [S]:** a summary of a [UNFCCC background paper](https://cdm.unfccc.int/methodologies/Background_240305.pdf) says HCFC-22 lost "in this way" was under 0.1% in two measured plants, and that plants stated under 1–2%. The paper sits behind a bot check and was not read; "in this way" may mean one vent stream only.
- **Regional work [S]:** ground-based estimates for the Yangtze River Delta (flask samples; infrared spectra at Hefei) give no plant rate. A campaign group's US fence-line report measures concentrations.
- **Satellite:** nothing found that resolves a plant.

## How this was checked

- **Read in the original:** the two Chinese abstracts (Crossref); the panel report of September 2023, Table 3.4; the Indian paper (Tables 1, 2, 4, Figures 1, 2, 6 and passages); the Gosan paper passages and supplement (Table S3, Figures S2, S3, S6); passages of the 2008 East Asia paper, the 2022 assessment, the 2026 summary, the two 2026 reports used and Lickley; 40 CFR 98.153 and 98.154; EPA's technical document; the three Chinese documents at the passages cited; parts of the US inventory chapter.
- **[S] only:** Sun and others' values; the older plant figures; the regional and fence-line work.
- **Calculated:** `python3 -I feedstock_tests.py` was rerun and its arithmetic matches the note. The 0.25% share, the 13%, the flight 8 ratio and the feedstock-only world figures are ours. Flight values are read from a figure and approximate.
- **Not obtained:** the 2024 paper, the 2006 and 2019 IPCC chapters, Liu Heping's model paper, the Indian flight data.
