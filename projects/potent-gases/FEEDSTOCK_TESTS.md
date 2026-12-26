# Do HCFC-22 plants lose 3.6% or 0.25%? Air sampling at three Chinese plants points well above 0.25%, but no published measurement settles the rate

26 December 2026. AI reading of published papers, without independent review. Nothing has been sent to anyone. **[S] means read only in a search summary.**

**We found one published emission estimate for HCFC gases at Chinese fluorochemical plants, and it points to losses of a few percent rather than 0.25%. It is a weak test: we read only a conference abstract, which gives neither the plants' output nor tonnes of HCFC-22, and no tracer gas was used. Regional and world totals cannot decide, because their uncertainty is as large as the difference between the two rates.**

The two rates are the treaty panels' 3.6% of production (range 1.5–6.1%; 3.1% for making and using on site) and the 0.25% (0.16–0.32%) measured at Dordrecht, Netherlands. Both are explained in the [feedstock note](FEEDSTOCK.md). Calculations marked "ours" are in [feedstock_tests.py](feedstock_tests.py).

## The studies

| Place and year | Gas and method | Result | What it implies for the loss rate | Read |
|---|---|---|---|---|
| Dordrecht, 2022 | HCFC-22; tracer release, tower 22 km away | 62 (44–76) t a year | About 0.25%. The only tracer test | Original, for the [feedstock note](FEEDSTOCK.md) |
| Three plants in China: Shandong, Jiangsu and Zhejiang [S], November 2021 and May 2022 [S] | Two HCFCs and six HFCs; air samples up- and downwind, plume model | 56.62 Mt CO₂e a year for the three plants, 46% of it HFCs | **Points to a few percent.** Output not given | [Abstract](https://doi.org/10.5194/egusphere-egu25-3966) in the original; [paper](https://doi.org/10.1016/j.atmosenv.2024.120688) not obtained |
| Four plants in China, published 2023 | HFCs, PFCs, SF₆, NF₃; up- and downwind samples | Concentrations only | None. The abstract does not mention HCFC-22 | [Abstract](https://doi.org/10.3390/atmos14050817) |
| One plant in China, official test (rule drafted by January 2024) | HFC-23 only; canisters 100 m from the fence | 667 ppt upwind, about 95,000 ppt downwind | None. It proves leaks; the authors say it cannot give a rate | [Original](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202401/W020240108539765157912.pdf), Chinese, section 5.5.2 |
| Northern India, June–July 2016 | HCFC-22 and HFC-23; aircraft | HCFC-22 5.6 (4.3–7.1) thousand t a year | At most about 10%. One flight hints at under about 1.4% (ours, weak) | [Original](https://doi.org/10.5194/acp-19-9865-2019) |
| East Asia, 2008 | HCFC-22; stations and wind model | China 65.3 ± 6.6 thousand t; most Chinese factory sites show high emissions | Plants do leak visibly. No rate | [Original](https://doi.org/10.5194/acp-10-3545-2010), passages |
| Eastern China, 2008–2019 | HCFC-22; Gosan station, Korea | 59 thousand t (2014), 87 (2019) | About 1–4% (ours, weak) | [Original](https://doi.org/10.5194/acp-23-9401-2023) and supplement |
| Louisville, US, 2019 | HCFC-22; the firm's own report, no air test | 652,688 lb (296 t) [S] | Unknown: output is confidential | [S], US Toxics Release Inventory |

We found no published ratio of HCFC-22 to HFC-23 in the plume of a Chinese, Indian or Russian plant, and no tracer or mobile-laboratory test of HCFC-22 there.

## The three Chinese plants

**The abstract alone puts the loss well above 0.25%, if its emissions are right.** Two routes, both ours:

1. **From its own comparison.** It says the three plants emit about 20–76% of national emissions estimated with the climate panel's 2019 factor, and 2–6 times those estimated with the 2006 factor. Those factors are 4% and 0.5% of production. Suppose the three plants made *all* of China's output. They would still have lost about 0.8–3.0% of it. They made only part, so the true rate would be higher. This covers all eight gases together, not HCFC-22 alone, and assumes the national estimates are simply factor times output of the same gases.
2. **From tonnes.** If HFCs are 46%, the two HCFCs are 54%, or 30.6 Mt CO₂e. If all of that were HCFC-22, it would be about 16–17 thousand t a year. The largest listed plant in each of the three provinces made 400 thousand t together in 2018 ([panel report, September 2023](https://ozone.unep.org/system/files/documents/TEAP-MCTOC-response-to-decision%20XXXIV7-report-september2023.pdf), Table 3.4, p. 22). That gives about 4%. If only half were HCFC-22, about 2%.

**Limits.** The plants are not named, so the match with the largest ones is our assumption. The second HCFC and the warming factors are not stated. A few dozen samples (52 [S]) were scaled to a whole year. The method depends on assumed wind and release height. To bring the second route down to 0.25%, the estimate would have to be about 16 times too high.

## Regions

**India: the total cannot decide.** The region flown over held more than 98% of India's HCFC-22 output, put at 55 thousand t in 2016. A 3.6% loss would be 2.0 thousand t and a 0.25% loss 0.14, inside a total of 5.6 (4.3–7.1). The authors attribute the HCFC-22 to refrigeration.

**One Indian flight hints at a low loss.** On flight 10 (9 July 2016) four samples show HFC-23 up by about 4–10 parts per trillion while HCFC-22 stays flat. If these came from plants losing 3.1%, HCFC-22 should have risen by about 12 in the largest and 32 over all four. We see at most about 8 over all four. That suggests a loss under about 0.8%, or 1.4% if the plants release more HFC-23 than average. **This is weak:** we read the values off a printed figure, the flight passed far from the mapped plants, and HFC-23 can be vented separately in bursts.

**China: the answer depends on the inventory chosen.** Air-based totals for 2018–2020 were 172 ± 40, 154 ± 39 and 160 ± 22 thousand t ([Sun and others 2024](https://doi.org/10.1021/acs.est.4c02169) [S]). One inventory, as tabulated in the 2022 science assessment, gives 126, 121 and 116. The gap of 33–46 could hold a 3.6% loss. Other inventories, plotted in the Gosan paper's supplement, are near 160 and leave no gap. We do not know whether either counts plant losses.

**Eastern China: a hint only.** This area has about 35% of China's people and most of its HCFC-22 output. Emissions above that share were about 6 thousand t a year in 2013–2015 and 24 in 2016–2019, or 1% and 4% of output there (ours). But yearly values swing by 20 or more, and richer provinces own more air conditioners. The authors themselves find that population explains HCFC-22 well.

## The world budget

**The world total cannot tell the two rates apart.** At 1,180 thousand t of output (2023), 3.6% is 42 thousand t and 0.25% is 3. The gap of 40 is smaller than the ±54 uncertainty on world emissions of 297 (2024).

- **A bank model leaves room, not proof.** Equipment and foam explain about 70% of world HCFC-22 emissions in 2020 ([Liu Heping and others 2024](https://doi.org/10.1038/s41467-024-51113-2)). The other 30%, about 100 thousand t, could include 42 from plants, but also many other sources.
- **A second model returns its own assumption.** [Lickley and others 2022](https://doi.org/10.5194/acp-22-11125-2022) find 9.3 thousand t a year lost from feedstock in 2010–2019, about 1.7% of use (ours). They started from 2%.
- **The published shares are factors, not tests.** The 4–8% of world HCFC-22 emissions given in the 2022 assessment is a 2–4% loss factor times output. The panels' 2026 figure of about 35,000 t is 3.6% times output.

## Reported figures and rules

- **Louisville's report cannot be turned into a rate.** At 3.6%, 296 t would mean an output of only about 8 thousand t. The plant's reported HFC-23 (250.5 t in 2019, [our table](hfc23_us_plants.csv)) needs at least about that much. If it made several times more, its reported loss is below 1%. Dordrecht's air showed three times what it reported.
- **US and Chinese rules correct HCFC-22 output by 1.5% for losses inside the plant** (40 CFR 98.154(e); the Chinese test document above follows the same method). This is a default, not a measurement, and the lost gas need not all reach the air.
- **China's provincial inventory guide still uses 0.5%** for making HFCs and PFCs when there is no measurement ([guide](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk05/202601/W020260104720924663816.pdf), p. 91). That line does not cover HCFC-22.

## What this changes in the feedstock note

**The choice stays open, but "nearer Dordrecht" is now the less likely end for China, which makes most of the world's HCFC-22.** No change to the climate range is justified yet.

The session's lead applied this on 26 December, after re-reading the abstract: the [feedstock note](FEEDSTOCK.md) no longer says that the one plant-scale test contradicts the factor or that no other test exists, and it calls Dordrecht the one plant measured with a tracer gas. Its title, its range paragraph, two of its limits and its next step 2 were reworded, as were one sentence of the [PFC-318 note](PFC318.md) and the index rows.

**What would settle it:**

1. Read the full [2024 paper](https://doi.org/10.1016/j.atmosenv.2024.120688) for plant A, where HCFC-22 is the leading gas [S], and match it to the plant's output.
2. Compare HCFC-22 with HFC-23 in air already sampled downwind of plants, for example at Gosan or on the Indian flights. This works only where the plant's HFC-23 release is known.
3. Release a tracer beside one plant of known output, as at Dordrecht.

## The strongest argument against this reading

**The only test with a known release found 0.25%, and we lean towards higher losses on the strength of an abstract.** A plume model with a few dozen samples can be wrong by a large factor. Samples are often taken where the plume is strong, and scaling them to a year can exaggerate. The abstract's total also mixes gases, so HCFC-22 might be a small part of the excess. The Indian flight and the US report, weak as they are, point to lower losses. If the paper shows little HCFC-22 or very large plants, the Chinese evidence would shrink.

## How it was checked

- **Read in the original:** the two Chinese abstracts, through the Crossref record; the Indian flight paper, Tables 2 and 4, Figures 1–3 and 6, sections 3.1–3.4; the Gosan paper and supplement, Table S3; the 2008 East Asia paper, passages on HCFC-22; the 2022 assessment, Tables 1-3 and 7-1; both bank models, main text; the panels' reports of May 2024, September 2023 and September 2026 at the pages used; the US rule's loss factor (40 CFR 98.153 and 98.154); the Chinese guide and test document.
- **[S] only:** the Chinese plants' provinces, dates, sample count and leading gases; China's 2018–2020 totals; Louisville's HCFC-22.
- **Not obtained:** the full 2024 paper on three plants and the 2023 paper on four; the Chinese HCFC-22 inventories; the climate panel's own chapters (factors taken from papers and panel reports that cite them); the Indian flight data files; a US campaign group's fence-line report.
- **Calculated by us:** everything marked "ours", in the script. Values from the Indian figure, and China's output and the second inventory in the Gosan supplement, were read off graphs and are approximate.
- **Re-read by the session's lead:** the conference abstract (through Crossref), the world total of 297 ± 54 thousand tonnes (2026 summary), 40 CFR 98.154(e), and section 5.5.2 with Table 5 of the Chinese test document. The arithmetic was rerun with the script, not re-derived.
- **Not a full review.** Searches were in English, with a few in Chinese. A plant study in a Chinese journal could have been missed.
