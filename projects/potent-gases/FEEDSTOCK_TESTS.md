# Do HCFC-22 plants lose 3.6% or 0.25%? No published air test settles it: an abstract on three Chinese plants gives no HCFC-22 rate, and is far too large for 0.25% only on one reading

26 December 2026. AI reading of published papers, with a [second AI check](FEEDSTOCK_TESTS_VERIFY.md) applied, without independent review. Nothing has been sent to anyone. **[S] means read only in a search summary.**

**We found one published emission estimate for HCFC gases at Chinese fluorochemical plants. It gives no HCFC-22 loss rate. On one reading, the three plants would emit 3.5–4 times what all the world's HCFC-22 and feedstock HCFC-142b would lose at Dordrecht's 0.25%. That reading takes the abstract's shares as shares of CO₂e on 100-year values, and its two unnamed HCFCs as HCFC-22 and HCFC-142b. On other readings it shows nothing. It is a weak test: we read only a conference abstract, which gives neither the plants' output nor tonnes by gas, and no tracer gas was used.**

**Regional and world totals cannot decide, because their uncertainty is as large as the difference between the two rates.**

The two rates are the treaty panels' 3.6% of production (range 1.5–6.1%; 3.1% for making and using on site) and the 0.25% (0.16–0.32%) measured at Dordrecht, Netherlands. Both are explained in the [feedstock note](FEEDSTOCK.md). Calculations marked "ours" are in [feedstock_tests.py](feedstock_tests.py).

## The studies

| Place and year | Gas and method | Result | What it implies for the loss rate | Read |
|---|---|---|---|---|
| Dordrecht, 2022 | HCFC-22; tracer release, tower 22 km away | 62 (44–76) t a year | About 0.25%. The only tracer test | Second-hand (a campaign group's table and a conference abstract); the paper was not read ([feedstock note](FEEDSTOCK.md)) |
| Three plants in China: Shandong, Jiangsu and Zhejiang [S], November 2021 and May 2022 [S] | Two HCFCs and six HFCs; air samples up- and downwind, plume model | 56.62 Mt CO₂e a year for the three plants, 46% of it HFCs | Compatible with a few percent. Neither output nor HCFC-22 tonnes given | [Abstract](https://doi.org/10.5194/egusphere-egu25-3966) in the original; [paper](https://doi.org/10.1016/j.atmosenv.2024.120688) not obtained |
| Four plants in China, published 2023 | HFCs, PFCs, SF₆, NF₃; up- and downwind samples | Concentrations only | None. The abstract does not mention HCFC-22 | [Abstract](https://doi.org/10.3390/atmos14050817) |
| One plant in China, official test (rule drafted by January 2024) | HFC-23 only; canisters 100 m from the fence | 667 ppt upwind, about 95,000 ppt downwind | None. It proves leaks; the authors say it cannot give a rate | [Original](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202401/W020240108539765157912.pdf), Chinese, section 5.5.2 |
| Northern India, June–July 2016 | HCFC-22 and HFC-23; aircraft | HCFC-22 5.6 (4.3–7.1) thousand t a year | At most about 13% if all came from plants; single samples give no bound | [Original](https://doi.org/10.5194/acp-19-9865-2019) |
| East Asia, 2008 | HCFC-22; stations and wind model | China 65.3 ± 6.6 thousand t; most Chinese factory sites show high emissions | Emissions are high at most factory sites, which have other sources too. No rate | [Original](https://doi.org/10.5194/acp-10-3545-2010), passages |
| Eastern China, 2008–2019 | HCFC-22; Gosan station, Korea | 59 thousand t (2014), 87 (2019) | About 1–4% (ours, weak) | [Original](https://doi.org/10.5194/acp-23-9401-2023) and supplement |
| Louisville, US, 2019 | HCFC-22; the firm's own report, no air test | 652,688 lb (296 t) [S] | Unknown: output is confidential | [S], US Toxics Release Inventory |

We found no published ratio of HCFC-22 to HFC-23 in the plume of a Chinese, Indian or Russian plant, and no tracer or mobile-laboratory test of HCFC-22 there.

## The three Chinese plants

**The abstract alone gives no HCFC-22 loss rate.** Three conditional calculations, all ours:

1. **From its own comparison.** It says the three plants emit about 20–76% of national emissions estimated with the climate panel's 2019 factor, and 2–6 times those estimated with the 2006 factor. Those factors are 4% and 0.5% of production. Suppose the three plants made *all* of China's output. They would still have lost about 0.8–3.0% of it. They made only part, so the true rate would be higher. This covers all eight gases together, not HCFC-22 alone, and assumes the national estimates are simply factor times output of the same gases. It says nothing about HCFC-22 alone, and may not be like for like if the HFCs include by-product HFC-23. The abstract does not say what its range of 20–76% runs over.
2. **From tonnes.** If HFCs are 46%, the two HCFCs are 54%, or 30.6 Mt CO₂e. If all of that were HCFC-22, it would be about 16–17 thousand t a year. The largest listed plant in each of the three provinces made 400 thousand t together in 2018 ([panel report, September 2023](https://ozone.unep.org/system/files/documents/TEAP-MCTOC-response-to-decision%20XXXIV7-report-september2023.pdf), Table 3.4, p. 22). That gives about 4% (warming factors 1,760–1,960; the abstract does not say which it used). This is an upper figure for these tonnes and this output: a smaller HCFC-22 share lowers it without limit, and smaller plants would raise it.
3. **A floor on tonnes that needs no split between the two HCFCs** (added by the session's lead; the conditions matter). No HCFC has a 100-year warming value above about 2,300 (HCFC-142b; HCFC-22 is 1,960). If the abstract's 46% is a share of CO₂e on 100-year values, the two HCFCs are 30.6 Mt CO₂e, and so about 13,000 t a year or more, whatever the split.
   - **If the two gases are HCFC-22 and HCFC-142b**, that is 3.5–4 times what a 0.25% loss would give on all the HCFC-22 made in the world for every use (1.17 million t in 2023; [panel, November 2025](https://ozone.unep.org/system/files/documents/MOP37-TEAP-_HFC-23-Emissions.pdf)) plus all the HCFC-142b made for feedstock (0.31 million t in 2024): 3,700 t, or 7.6 Mt CO₂e. It is 0.9% of that whole output, which no three plants make, and 3.3% of the 400 thousand t that the three largest listed plants made in 2018. For those plants to lose 0.25%, the estimate would have to be about 13 times too high; against the impossible output, 3.6 times.
   - **If the second gas is a weaker one such as HCFC-141b**, a foam agent, most of the 30.6 Mt could be that gas, and the abstract would say nothing about HCFC-22. (That would be more than 30 thousand t of it from three plants, which looks large; we have no sourced national output to set it against.)
   - **If the 46% is a share of tonnes, or the paper used 20-year values**, the floor falls to about 3,500–5,400 t. That is close to what the same world output would lose at 0.25%, and inside Dordrecht's own range of 0.16–0.32%, so it shows nothing.

   **So the abstract tests Dordrecht's rate on one reading only**, and then only if the plume estimate is right and the gas comes from making, storing or converting the products, not from equipment or foam in use. A plume model can be wrong by a factor of several; we cannot rule out an error of 3.6 or even 13 times. The paper's table of tonnes by gas would show which reading applies.

**Limits.** The plants are not named, so the match with the largest ones is our assumption. The second HCFC and the warming factors are not stated. A few dozen samples (52 [S]) were scaled to a whole year. The method depends on assumed wind and release height. A loss of 0.25% would need HCFC-22 to be only about 3% of the 56.62 Mt, or the estimate or the assumed output to be far wrong. In the first case the other HCFC would be the one leaking (calculation 3). The same group's [2023 abstract](https://doi.org/10.3390/atmos14050817) says that gases at three of its four plants were emitted "not only during fluorinated production and by-product processes, but also during usage processes", in refrigeration, air-conditioning or foam. Whether those are the same plants is not established.

## Regions

**India: the total cannot decide.** The region flown over held more than 98% of India's HCFC-22 output, put at 55 thousand t in 2016. A 3.6% loss would be 2.0 thousand t and a 0.25% loss 0.14, inside a total of 5.6 (4.3–7.1). The authors attribute the HCFC-22 to refrigeration.

**Single Indian samples give no bound.** On flight 10 (9 July 2016) four samples show HFC-23 up by about 4–10 parts per trillion while HCFC-22 stays flat, which on its own would suggest a loss under about 1%. But on flight 8 (5 July) one sample has HCFC-22 up about 67 with HFC-23 up about 15, more than a 3.1% loss would give ([second check](FEEDSTOCK_TESTS_VERIFY.md)). Sources cannot be separated in single samples, and all these values were read off a printed figure.

**China: the answer depends on the inventory chosen.** Air-based totals for 2018–2020 were 172 ± 40, 154 ± 39 and 160 ± 22 thousand t ([Sun and others 2024](https://doi.org/10.1021/acs.est.4c02169) [S]). One bottom-up projection made in 2016, as tabulated in the 2022 science assessment (Table 1-3), gives 126, 121 and 116. The gap of 33–46 could hold a 3.6% loss. Other inventories, plotted in the Gosan paper's supplement, are near 160 and leave no gap. We do not know whether either counts plant losses.

**Eastern China: a hint only.** This area has about 35% of China's people and most of its HCFC-22 output. Emissions above 35% of a bottom-up national total were about 6 thousand t a year in 2013–2015 and 24 in 2016–2019, or 1% and 4% of output there (ours). The authors themselves call their national scaling consistent with inventories. But yearly values swing by 20 or more, and richer provinces own more air conditioners. The authors themselves find that population explains HCFC-22 well.

## The world budget

**The world total cannot tell the two rates apart.** On the 978 thousand t made for feedstock (2023), 3.6% is 35 thousand t and 0.25% is 2. The gap of 33 is smaller than the ±54 uncertainty on world emissions of 297 (2024).

- **A bank model leaves room, not proof.** Equipment and foam explain about 70% of world HCFC-22 emissions in 2020 ([Liu Heping and others 2024](https://doi.org/10.1038/s41467-024-51113-2)). The other 30%, about 100 thousand t, could include 35 from feedstock plants, but also many other sources. (The second check could not confirm the 70% in the paper.)
- **A second model returns its own assumption.** [Lickley and others 2022](https://doi.org/10.5194/acp-22-11125-2022) find 9.3 thousand t a year lost from feedstock in 2010–2019, about 1.7% of use (ours). They started from 2%.
- **The published shares are factors, not tests.** The 4–8% of world HCFC-22 emissions given in the 2022 assessment is a 2–4% loss factor times feedstock output. The panels' 2026 figure of about 35,000 t is 3.6% times feedstock output.

## Reported figures and rules

- **Louisville's report cannot be turned into a rate.** At 3.6%, 296 t would mean an output of only about 8 thousand t. The plant's reported HFC-23 (250.5 t in 2019, [our table](hfc23_us_plants.csv)) needs at least about that much. If it made several times more, its reported loss is below 1%. No air test exists at Louisville, so nothing here says whether its report is high or low. The 296 t is from a search summary that the second check could not confirm.
- **US and Chinese rules correct HCFC-22 output by 1.5% for losses inside the plant** (40 CFR 98.154(e); China's HJ 1420—2025 takes the same default, section 6.1.1.2). The US value is the middle of a 1–2% loss that one plant cited as "small losses due to fugitive emissions" ([EPA's technical document](https://www.epa.gov/sites/default/files/2015-02/documents/subparto-tsd.pdf), 2009; read by the second check and by the lead); it is a firm's statement, not an air measurement, and the lost gas need not all reach the air.
- **China's provincial inventory guide still uses 0.5%** for making HFCs and PFCs when there is no measurement ([guide](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk05/202601/W020260104720924663816.pdf), p. 91). That line does not cover HCFC-22.

## What this changes in the feedstock note

**The choice stays open.** The Chinese abstract does not contradict a few percent and does not establish it. On one reading it is far too large for 0.25% at those plants; on others it shows nothing (calculation 3). No change to the climate range is justified before the paper is read. If that one reading proves right, the range's low end, which assumes every plant matches Dordrecht, would no longer hold.

The session's lead applied this on 26 December, after re-reading the abstract: the [feedstock note](FEEDSTOCK.md) no longer says that the one plant-scale test contradicts the factor or that no other test exists, and it calls Dordrecht the one plant measured with a tracer gas. Its title, its range paragraph, two of its limits and its next step 2 were reworded, as were one sentence of the [PFC-318 note](PFC318.md) and the index rows.

**What would settle it:**

1. Read the full [2024 paper](https://doi.org/10.1016/j.atmosenv.2024.120688) for plant A, where HCFC-22 is the leading gas [S], and match it to the plant's output.
2. Compare HCFC-22 with HFC-23 in air already sampled downwind of plants, for example at Gosan or on the Indian flights. This works only where the plant's HFC-23 release is known.
3. Release a tracer beside one plant of known output, as at Dordrecht.

## The strongest argument against this reading

**The only test with a known release found 0.25%, and the only sign of higher losses at a plant is an abstract.** A plume model with a few dozen samples can be wrong by a large factor. Samples are often taken where the plume is strong, and scaling them to a year can exaggerate. The abstract's total also mixes gases, so HCFC-22 might be a small part of the excess, though the other HCFC would then be the one leaking. Calculation 3 leans on one sentence of an abstract: its 46% may be a share of tonnes, its second HCFC may be a foam agent, and on-site use of HCFCs, reported by the same group at other plants, is not a feedstock loss. The US report, weak as it is, allows lower losses. If the paper shows little HCFC-22 or very large plants, the Chinese evidence would shrink.

## How it was checked

- **Read in the original:** the two Chinese abstracts, through the Crossref record; the Indian flight paper, Tables 2 and 4, Figures 1–3 and 6, sections 3.1–3.4; the Gosan paper and supplement, Table S3; the 2008 East Asia paper, passages on HCFC-22; the 2022 assessment, Tables 1-3 and 7-1; both bank models, main text; the panels' reports of May 2024, September 2023 and September 2026 at the pages used; the US rule's loss factor (40 CFR 98.153 and 98.154); the Chinese guide and test document.
- **[S] only:** the Chinese plants' provinces, dates, sample count and leading gases; China's 2018–2020 totals; Louisville's HCFC-22.
- **Not obtained:** the full 2024 paper on three plants and the 2023 paper on four; the Chinese HCFC-22 inventories; the climate panel's own chapters (factors taken from papers and panel reports that cite them); the Indian flight data files; a US campaign group's fence-line report.
- **Calculated by us:** everything marked "ours", in the script. Values from the Indian figure, and China's output and the second inventory in the Gosan supplement, were read off graphs and are approximate.
- **Re-read by the session's lead:** the conference abstract (through Crossref), the world total of 297 ± 54 thousand tonnes (2026 summary), 40 CFR 98.154(e), and section 5.5.2 with Table 5 of the Chinese test document. The arithmetic was rerun with the script, not re-derived.
- **Calculation 3** was added later on 26 December by the session's lead; the algebra is in the script. Another AI session found the output figures and pointed out that the 46% may be a share of tonnes. A further AI session then tried to break it and found the lead's first wording too strong: it had claimed the result "whatever the split" and on every reading. The floor on tonnes held. The comparison with 0.25% holds only on the reading now stated, and the title, summary and conclusion were cut back to say so. The lead re-read the world HCFC-22 figure in the panel's presentation.
- **A second AI session** [checked this note](FEEDSTOCK_TESTS_VERIFY.md) on the day it was written. Most figures held. It found the first version's reading of the Chinese abstract too strong ("points to a few percent"), the Indian flight argument contradicted by another flight in the same figure, a Chinese "inventory" that is a 2016 projection, and three places where all output stood for feedstock output. All are corrected here. It could not check the 2024 paper, the 70% bank figure or Louisville's tonnes.
- **Not a full review.** Searches were in English, with a few in Chinese. A plant study in a Chinese journal could have been missed.
