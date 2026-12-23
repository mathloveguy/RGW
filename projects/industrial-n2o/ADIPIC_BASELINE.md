# A Florida plant's 22 million carbon credits: a real cut, a generous baseline and a missing quarter

23 December 2026. AI check of public documents, without independent review. Nothing has been sent to the company, the registry or any buyer.

Ascend's plant near Pensacola, Florida makes adipic acid, a nylon ingredient, and N₂O forms as a by-product. For 2021–2025 it earned 22.3 million carbon credits by destroying more of it, under project [CAR1480](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=1480) at the Climate Action Reserve. It is the largest industrial N₂O project we found in the US registries.

**1. The cut is real.** Emissions fell from an average of 6.3 million tonnes of CO₂-equivalent a year in 2016–2020 to 0.03 million in 2025. The project's figures match the plant's separate reports to EPA within 5% in 2022 and 2023. The registry gives a plausible reason. To meet its air permit for another pollutant, NOx, the plant used to send much of its exhaust to a unit that does not destroy N₂O. The project added equipment that removed that conflict.

**2. The baseline is generous.** Credits are counted from a baseline of about 80% destroyed, our estimate of an unpublished figure. The plant had destroyed 91% in 2015, without credits. Measured from 91%, it would have earned 28–40% as many.

**3. One bad quarter is missing.** The plant asked for no credits for July–September 2021. EPA's yearly total implies that it then emitted about 1.3 million tonnes more than its baseline (range 0.9 to 2.0). The rest of 2021 earned 2.1 million credits. The registry's rules require a check for exactly this, and we found no public result.

## The missing quarter

| 2021 | Baseline, million tonnes CO₂e | Emitted | Credits |
|---|---:|---:|---:|
| 20 January–March | 1.37 | 0.44 | 0.93 |
| April–June | 1.76 | 1.42 | 0.34 |
| **July–September** | **about 1.9** | **about 3.2** | **None requested** |
| October–December | 1.98 | 1.16 | 0.82 |

The bold row is our estimate. The others come from the verification reports.

- **How we got it.** The plant reported 22,741 tonnes of N₂O to EPA for 2021. The three verified periods account for 10,139. The other 12,602 must fall in July–September or in the first 19 days of January, before the project began.
- **How sure we are.** The quarter would only have matched its baseline if the plant had destroyed almost no N₂O in those 19 days. The main doubt is that EPA and registry figures may be measured differently. They agreed within 5% in 2022 and 2023, but we cannot compare them for 2021.
- **What the rule says.** A project may skip credits for a period. But the next verifier must confirm that emissions stayed below the baseline during it. If that cannot be confirmed, the Reserve decides what to do case by case ([Program Manual, March 2021, section 3.4.6](https://www.climateactionreserve.org/wp-content/uploads/2021/03/Reserve_Offset_Program_Manual_March_2021.pdf)).
- **What the public file shows.** The Reserve [approved the skipped quarter](https://thereserve2.apx.com/mymodule/reg/TabDocuments.asp?r=111&ad=Prpt&act=update&type=PRO&aProj=pub&tablename=doc&id1=1480) in March 2022. The next verification report, dated 27 April 2022, says only that the new equipment's power use in that quarter was deducted. It does not mention the N₂O check. The verifier's list of findings is not public, so the matter may have been settled there.
- **How another project was handled.** At a nitric acid plant in East Dubuque, Illinois, the same verification company [wrote in its next report](https://thereserve2.apx.com/mymodule/reg/TabDocuments.asp?r=111&ad=Prpt&act=update&type=PRO&aProj=pub&tablename=doc&id1=1027) that emissions "did not exceed baseline emissions" in the skipped period, when the plant was idle. The Reserve's letters to three nitric acid projects, East Dubuque, Yazoo City and Verdigris, repeat the verifier's duty to check. Its letter to Ascend does not.

## The baseline

The [US rule](https://climateactionreserve.org/wp-content/uploads/2020/10/Adipic-Acid-Production-Protocol-V1.0.pdf) averages the plant's yearly destruction rates. For this project the years are 2015–2020. The Reserve does not publish the rates. Four were quoted elsewhere: 91% in 2015, 83% in 2017, 75% in 2018 and 70% in 2020.

| Baseline | Credits for 2021–2025, as a share of those issued |
|---|---:|
| The plant's own 2015 rate, 91% | 28–40% |
| 90%, the minimum the same registry [requires in China](https://www.climateactionreserve.org/wp-content/uploads/2024/12/ENG_China_Adipic_Acid_Production_V1.0_12.6.2024.pdf) | 34–46% |

**The safeguard against bad years cannot work here.** The rule replaces any year more than two standard deviations below the average. With five years of data, no year can ever be that far below. With six, it takes five nearly identical years and one much worse. The rule's own example, in which two of six years are replaced, is mathematically impossible. This plant's known rates vary too much for the test to remove 2020, its worst known year.

**A better record earns less.** The other US plant, Invista's in Victoria, Texas, already destroyed 97% in 2017. It [listed a project](https://thereserve2.apx.com/mymodule/reg/prjView.asp?id1=1978) in 2024 to improve further. The registry now marks it completed, and no credits had been issued by June 2026.

**What this does not show.** It does not show that anyone broke the rules or let the equipment slip to earn credits. Without credits, the plant might have stayed at its 2020 level, and then the 80% baseline would be fair or even strict. We do not know why performance fell after 2015. The NOx permit may be part of it.

## What to ask

1. **Climate Action Reserve:** Did emissions exceed the baseline in July–September 2021, and what was decided? If they did, will credits be cancelled to cover the excess? A [draft question](REGISTRY_QUESTION.md) is ready but not sent.
2. **Climate Action Reserve:** Will the US rule publish approved baselines, replace the outlier test, and adopt the 90% floor used in China?
3. **Companies that bought these credits:** Ask for the approved baseline and the 2021 answer. Buyers of 2021 credits are the most exposed. About 9.5 million credits of all years had been used by June 2026.
4. **Ascend:** What destruction rate will the plant commit to after the credits end, in January 2031?

## How it was checked

[`adipic_baseline.py`](adipic_baseline.py) reproduces every estimate from [the verified figures](ascend_verified.csv), copied from 17 public verification reports, and from [the plant's EPA reports](n2o_plants.csv). The credits add up to the registry's total.

- **Baseline rate.** Two routes agree. The average of the four known years is 80%. Working back from the 2021 baseline, with 82% destroyed that year, gives 80–81%. We used 79–81%.
- **Ranges for other baselines.** The low end lets periods below the new baseline cancel later credits. The high end drops those periods.
- **Missing quarter.** The central case assumes that 30% of the N₂O was released in early January, as in 2020, and a baseline halfway between the neighbouring quarters. The range also allows the EPA total to be 5% too high or too low.
- **CO₂ equivalence.** The registry [switched from 298 to 265](https://www.climateactionreserve.org/wp-content/uploads/2022/07/2022-GWP-Update-Memo_07.13.22.pdf) in July 2022. Verified figures use whichever applied. EPA reports before 2021 are converted at 265.
- **Sources of the four rates.** The 2017 rate is from the Reserve's [2019 issue paper](https://www.climateactionreserve.org/wp-content/uploads/2019/10/Proposed-Adipic-Acid-Production-Issue-Paper_Public_FINAL.pdf). The others, and the 82% for 2021, are EPA figures quoted in the press ([for example](https://insideclimatenews.org/news/18022022/florida-ascend-plant-super-pollutants/)), read only in search results.
- **Rule version.** We read version 1.0 of the US rule. One 2023 registry letter mentions a version 1.1, which we did not find.
