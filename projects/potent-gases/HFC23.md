# China's HFC-23 standard counts vented gas, but its formula can also count unburnt gas as destroyed

25 December 2026. AI check of public sources, without independent review. Nothing has been sent to anyone.

HFC-23 is a by-product of making the refrigerant and plastics feedstock HCFC-22. One tonne warms about as much as 14,600 tonnes of CO₂ over 100 years (IPCC AR6; the ozone panel uses [14,700](https://ozone.unep.org/system/files/documents/SAP_Report_on_HFC23_September2024.pdf)).

[HJ 1420—2025](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/dqhjbh/dqgdwrywrwpfbz/202512/W020251212386499402390.pdf), in force since 1 March 2026, defines emissions as gas generated minus gas disposed of. Gas vented before the disposal meters therefore counts, if generation is measured correctly. **Destroyed gas, however, is what entered the burner multiplied by a destruction rate that may be the design value.** Read literally, gas that passes the inlet meter while the burner is idle or underperforming is credited as destroyed. Outlet tests are required weekly and at every start and stop, but enter no formula.

**This does not show that any plant misreports or credits an idle burner, and it did not cause the gap below.** The gap appeared in 2015, long before the standard. The standard also demands actual monitored values (6.2.2.1) and a destruction rate of at least 99.99% (6.2.2.3), and a [2021 notice](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202109/t20210915_943345.html) says production must stop when the recovery, storage and destruction equipment cannot run normally.

## Reported against measured, 2023

| Place | Reported to the ozone treaty, t | Measured from the air, thousand t |
|---|---|---|
| World | 959 (reporting parties) | 14.2 ± 0.7 |
| China | 902 (whole country) | 5.6 ± 0.7 (nine eastern provinces) |
| South Korea | 0 | 0.23 ± 0.02 |
| North-west Europe | 5 (EU, which excludes the UK) | 0.15 ± 0.04 |
| Japan | 0.04 | 0.10 ± 0.07 (west only) |
| United States, Russia, India, Mexico, Argentina | 43.5, 0, 0, 0.004, 0 | no recent estimate |

Sources: [secretariat table](https://ozone.unep.org/hfc-23-emissions); [science panel 2025](https://ozone.unep.org/system/files/documents/SAP_Report_on_HFC_23.pdf); regions from [Adam et al. 2024](https://doi.org/10.1038/s43247-024-01946-y) (read via PubMed), which gives 14.1 ± 0.9 for the world. All years are in [hfc23_reported.csv](hfc23_reported.csv).

- **Eastern China explains 40 ± 10% of the world gap:** 4.7 ± 0.7 thousand tonnes, or 69 ± 10 Mt CO₂e a year.
- **The gap is smaller than in 2019.** Eastern China's emissions were 8.0 ± 1.1 thousand tonnes in 2019, 6.0 ± 0.7 in 2020, 4.6 ± 0.5 in 2021, 4.9 ± 0.7 in 2022 and 5.6 ± 0.7 in 2023, about 30% below the peak (science panel 2025, section on the Gosan station; an earlier inversion gave 9.5 ± 1.0 for 2019). The world gap fell "from a high of 15" to "11 – 12.5" thousand tonnes in 2023 (same report). World emissions fell from 16 ± 1 thousand tonnes in 2020 to 14 ± 1 in 2024 "despite an increase in HCFC-22 production" (2026 assessment summary). So the 69 is a 2023 figure: well below 2019, but not falling since 2021. The panel says of eastern China that "this decreasing trend did not continue after 2021".
- **About 8 thousand tonnes, more than half of world emissions, fall outside the regional estimates.** This includes the rest of China. Yet the estimated regions hold 93% of reported generation. The measurements cannot name a plant, process or cause.
- **Other known sources are too small.** The [technology panel](https://ozone.unep.org/system/files/documents/TEAP-reponse-to-decision-XXXVII-2.pdf) puts reported and known sources together at 1,500–3,500 t. Formation in the atmosphere is small: a [2026 model study](https://doi.org/10.5194/acp-26-10979-2026) gets 13–35 t.
- **Generation is not published by country.** China's 19,200 t for 2023 comes from the science panel. Its reported 902 t is 4.7% of that.

**Russia's two reports disagree.** Its climate inventory gave 1,174 t for 2020 and 1,105 t for 2021 ([2023 panel report](https://ozone.unep.org/system/files/documents/TEAP-MCTOC-response-to-decision%20XXXIV7-report-september2023.pdf)); its ozone reports give zero for 2021–2023. [EIA](https://ozone.unep.org/system/files/documents/EIA%20Briefing%20to%20MOP37%20October%202025.pdf) quotes a later inventory with 760 t for 2021 and 818 t for 2022. Adam et al. had already noted the mismatch. All inventory figures here are second-hand, because unfccc.int served a bot challenge. The cause is unknown.

**One US plant shows how far reported emissions can fall after a limit arrives.** Chemours' Louisville plant reported 141–348 t of HFC-23 a year in 2014–2022 and 31 t in 2023, in EPA's public plant file ([saved extract](hfc23_us_plants.csv), written by `python3 -I pfc318.py us-save`). That was 2–5 Mt CO₂e a year from one plant in a developed country until 2022. A new rule is the likely reason, by our reading. From 1 October 2022 a US line may emit HFC-23 equal to at most 0.1% of the chemical it is meant to make ([40 CFR 84.27](https://www.govinfo.gov/link/cfr/40/84?sectionnum=27)). EPA gave this plant until 1 April 2023, on the firm's statement that its capture equipment was on site and would run from October 2022 ([EPA letter, 13 September 2022](https://www.epa.gov/system/files/documents/2022-09/HFC-23-extension-request-letter_v2%20signed_1.pdf)). So 2023 still holds three months before the limit applied. We did not check whether the 31 t is within the limit, and nothing here says the plant broke any rule. Reporting under this programme may end ([PFC-318 note](PFC318.md)).

## What the standard says

| Clause | Chinese | English |
|---|---|---|
| 5 | 核算边界为 HCFC-22 生产企业内所有 HCFC-22 生产设施…不包括企业内其他产品生产线 | All HCFC-22 units and HFC-23 disposal units; not other product lines |
| 6.1.1.1 | 含量比值的当年算术平均值 | Annual **arithmetic** mean of the daily ratios, times annual output (plus 1.5% losses) |
| 6.1.1.2 b | 应取每套生产设施分析检测值的算术平均值…每日至少检测 1 个 | Average the units equally; test at least one reactor per unit a day |
| 6.1.1.2 e | 企业应说明缺失原因 | For missing data, explain why and what quality steps were taken (no substitute value) |
| 6.1.3 | 若未开展日常检测，可采用 6.1.2 物料衡算法 | Without daily tests, a mass balance may be used (a fallback, not a cross-check) |
| 6.2.1 | 销毁率，可以销毁装置设计值计算 | The destruction rate **may** be the unit's design value |
| 6.3 | E23 = G23 − GC23 | Emission = generation − (net storage + converted + sold + destroyed) |
| 9.3 b | 相对偏差应≤25% | Duplicate analyses may differ by 25% |
| 9.3 c | 相对误差应≤20% | A half-yearly test on a reference material may be 20% off |
| 10 c | 保存期限不少于 3 年 | Keep records for at least 3 years |

The standard has no clause on third-party verification or publication, and no rule for a negative result. Clause 1 says it may serve as a basis for official checks. The 9.3 limits are not the whole analytical rule: the standard also calls for the national method GB/T 7375 and a half-yearly response factor. We did not read GB/T 7375, which may be tighter.

## What a plant could miss

Tonnes per 100,000 t of HCFC-22 at a 2.4% by-product rate (2,436 t generated). China's output is uncertain: 778,000 t in 2024 (industry figure, search result only) or 928,000 t in 2023 (our inference). **These are ceilings or examples, not estimates, and must not be added.**

| Path | Per 100,000 t | China, thousand t | Change |
|---|---|---|---|
| Vented gas hidden by a generation reading 20% low, disposal reads right | 487 | 3.8–4.5 | 9.3: tighten, e.g. to 5% |
| Equal averaging: 80% of output at 2.6%, 20% at 1.6% (error can have either sign) | 304 | 2.4–2.8 | 6.1.1: weight by output |
| Mass balance with 1% error in chloroform | 833 | 6.5–7.7 | 6.1.3: require daily tests |
| HCFC-22 turned into fluoropolymer feedstocks, at 0.04–0.15% | 40–150 | 0.2–0.9 | 5: widen the boundary |
| Burner idle but fed for 1% of the time, or at 99% all year (both breach the standard) | 24 | 0.2 | 6.2.1: subtract measured outlet gas |
| Gas sold: counts as disposed, later fate untracked | all of it | quota above 2.3 | restore the draft's sales form |

Losses inside storage stay "stored", because storage is computed from flows in and out. We could not size that.

The first path assumes that the same analyser error matters on the 2% reactor stream but hardly on the concentrated disposal stream; that is our inference. A low reading hides only gas that actually leaves. If all of it were destroyed, the result would turn negative and show the error. To hide the eastern China excess, generation would have to read 17–22% low, the same way, at most plants. For the burner path, about a quarter of all gas China counts as disposed would have to leave unburnt. **Neither is a finding.**

China's [2015 fluorochemical guideline](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202401/W020240108539765157912.pdf), as quoted in the draft's explanation, subtracted HFC-23 leaving the burner or a bypass from what entered. The explanation also lists incomplete destruction and unplanned burner stops as emission sources. HJ 1420's formula does not subtract either.

**The drafters themselves found large leaks at one plant, and could not turn them into tonnes.** For the standard they sampled air at two pilot plants in Jiangsu and Shandong. At the second, in single grab samples, HFC-23 was 667 parts per trillion 100 m upwind of the boundary and 95,417 downwind (duplicate 94,145). Beside the process units it ran from 1,153 to 53,137, with two samples at one reactor a factor of 27 apart, and 3,045 at the waste-gas burner ([explanation](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202401/W020240108539765157912.pdf), section 5.5.2, Table 5). They concluded that the process "会产生大量的 HFC-23 无组织排放" (gives rise to large fugitive HFC-23 emissions) which spread to the surrounding air, that many steps and joints can leak, and that no measurement method yet gives a stable figure. So the standard counts leaks by formula. HCFC-22 was not reported from the same samples, though the method covers it ([measurement note](FEEDSTOCK_CN_STANDARDS.md)).

## What changed between draft and final

We found no published comparison. Against the [January 2024 draft](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202401/W020240108539764487469.pdf), the final text:

| Draft | Final |
|---|---|
| 6.1.1: daily output × daily ratio, summed | 6.1.1.1: annual output × unweighted annual mean |
| 6.1.1.1 b: at least two reactors a day | 6.1.1.2 b: at least one |
| Table 2: yearly correction with a certified gas; two runs of a sample within 1% | 9.3: duplicates within 25%; reference within 20%, half-yearly |
| 9 c: outside testing labs must be accredited (CMA or CNAS) | dropped |
| 9 g: check generation and disposal against by-product ratio and burner fuel | 10 a: describe your own cross-checks (fuel use and stops still listed in appendix C.3.4) |
| 9 i: keep records five years | 10 c: three years |
| 8: report within one month after each period | 8: "as required" |
| 6.2.2.3: burner must also meet the hazardous waste incineration standard GB 18484 | dropped |
| Appendix table C.1: annual balance, sales split into domestic or export and feedstock or controlled use | dropped |

The draft also used the design destruction rate (6.2.1). The final text added a preference for daily tests, explanations for missing data, continuous flow monitoring, blanks, duplicates, outside laboratory comparison and measured (not assumed) conversion.

[US rules](https://www.govinfo.gov/link/cfr/40/98?sectionnum=154) require 5% analytical accuracy, 1% flow meters, monthly calibration of gas chromatographs, at least weekly measurement and substitute values for missing data. They make producers account for start-ups, shutdowns and malfunctions, and [cap emissions](https://www.govinfo.gov/link/cfr/40/84?sectionnum=27) at 0.1%.

## Duty and penalties

- The [ozone regulation](https://www.mee.gov.cn/zcwj/gwywj/202610/t20261010_1175970.shtml), which covers HFCs through China's controlled list and was last amended in August 2026, bans direct release (Article 19). Fines are 100,000–500,000 yuan (Article 36), regardless of tonnage. False or concealed data cost 5,000–20,000 yuan (Article 37). Missing or faulty automatic monitoring costs 20,000–200,000 yuan (Article 38).
- Large by-product generators must install networked automatic monitoring (Article 20). The [February 2026 notice](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202602/t20260212_1144083.html) orders leak detection at HFC-23 plants, but its networking paragraph names only carbon tetrachloride units.
- The same 2026 notice requires producers to report controlled-substance data within 15 working days of each quarter.
- The ministry has organised on-site verification of every producer each year since 2021. The [technology panel](https://ozone.unep.org/system/files/documents/TEAP-reponse-to-decision-XXXVII-2.pdf) reports that experts adjust generation using "personal technical experience", and that there was then no technical specification.

## The 2027 opening is for governments

[Decision XXXVIII/3](https://ozone.unep.org/system/files/documents/MOP-38-9-Add-1E.pdf) encourages parties to share nationally acknowledged data from observations, and related analysis, by 1 March 2027. It asks the science panel for an update at the 49th working group, which meets in Bangkok from 29 June to 2 July 2027 ([secretariat page](https://ozone.unep.org/meetings/49th-meeting-open-ended-working-group-parties)). Sharing is voluntary, and we found no route for public submissions.

## Is this worth doing?

**Already known:** the gap, China's share, Russia's mismatch and doubts about completeness. AGAGE scientists, the treaty panels, EIA and IGSD work on these. **Apparently new:** the reading of 6.2.1, the clause arithmetic and the draft comparison. Our searches in English and Chinese found no analysis of the text, but did not cover paywalled or unindexed work.

**Strongest counter-arguments**
- A verifier would not credit an idle burner: actual values, 99.99% and the stop-production rule all forbid it. Figure 3 also marks furnace temperature, although no table or formula uses it. The formula leaves room; we have no evidence anyone uses it.
- Random errors cancel over thousands of samples. Hiding 4.7 thousand tonnes needs a shared bias.
- If the analyser reads low at both reactor and burner, both sides shrink, and a true 5% emission is reported as about 4%.
- Equal averaging barely moved the total for 11 plants in 2018: 2.36% against 2.32%.
- The cause may be illegal venting or an unknown source, which better wording would not fix.

**Best next step:** a two-page note asking to subtract measured burner outlet gas and give no credit when the burner is off, to tighten the analysis limits, to weight by output, and to publish generation and disposal by plant. It would go to people already working on this. Contact needs the owner's approval. No emission reduction can be claimed.

## How it was checked

- **Read in full:** HJ 1420, the draft, the 2021 notice, the [2026 science panel slides](https://ozone.unep.org/system/files/documents/HFC23_SAP_MOP2026.pdf) and Adam et al. Page images were used for key clauses.
- **Read in part:** the [draft's explanation](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202401/W020240108539765157912.pdf), the regulation, the 2026 notice, the decision, the panel reports, the in-atmosphere study, US rules and EIA's briefing.
- **Read only in search results:** China's 778,000 t output and its controlled-use quota (used for the feedstock share).
- **Calculated:** the path table and gap figures, by [hfc23.py](hfc23.py).
- **Second check:** a second AI session rechecked it on 25 December 2026. It replaced the headline and the claim that downtime gaps do not exist on paper, added four missed draft-to-final differences (laboratory accreditation, reporting deadline, GB 18484, sales form), corrected the drafts' 1% comparison, added the Article 38 fine and removed two unverified remarks about Russia.
- **Added on 26 December, read in the original:** the HCFC-22 sheet of EPA's plant file and EPA's letter of 13 September 2022 to the Louisville plant. Whether the plant met the limit in 2023 was not checked.
- **Unknown:** GB/T 7375; Russian, Chinese and Indian climate reports at first hand; how verifiers treat burner stops; any plant's HFC-23 flows. Months in which named burners were on or off in 2026 are public: see [HFC23_PERMITS.md](HFC23_PERMITS.md).
