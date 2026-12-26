# A $115 million modeled advantage for adding Thetford may depend on surplus-capacity credits

**Consumers Energy, Michigan U-22127 · December 20, corrected December 26, 2026.** Ask for the cost and reliability of building the new Karn turbines and deferring Thetford, first under current load and then under probable load. The public cost comparison gives the larger build a **$115.051 million** advantage in one case. The public reliability comparison omits its closest rival. [Short hearing draft](CONSUMERS_COMMENT.md) · [Joint study with DTE](MICHIGAN_OVERLAP.md) · [Federal capacity records](MICHIGAN_SALES.md)

## Decision and timing

The [application, pp. 8–12](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=8) and [McLean, p. 147](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=147) seek new gas turbines at Karn (456 MW, $1.2 billion) and Thetford (919 MW, $2.4 billion). [Washburn, p. 371](https://openmpsc.com/files/79/a00cs00002EoDYrAAN.pdf#page=371) describes the June 2031 need. Separate the existing [Karn 3–4 retirement](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=594) and [Campbell's proposed closure after federal restrictions end](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=72) from the new builds.

The [joint hearing](https://www.michigan.gov/mpsc/commission/news-releases/2026/12/17/mpsc-to-hold-virtual-public-hearing-jan-7-on-dte-electric-consumers-energy-long-range-electric-plans) is January 7, 2027, 6–8 p.m. Michigan time. The [case schedule](https://openmpsc.com/files/8c/a00cs00002MhQRQAA3.pdf) lists January 12 for staff and intervenor testimony and January 22 for the early cost update. Seek the paired comparisons before the first date if possible. Neither date is a published cutoff for public comment. Recheck the [official docket](https://mi-psc.my.site.com/s/case/500cs00001p2cuaAAA/in-the-matter-of-the-application-of-consumers-energy-company-for-approval-of-an-integrated-resource-plan-and-certificates-of-necessity-under-mcl-4606s-and-4606t-certain-accounting-approvals-and-for-other-relief) for amendments.

## The decision can turn on the season in which a surplus exists

In the Current-load business-as-usual [A-23 table, p. 40](https://openmpsc.com/files/c0/a00cs00002EmG31AAF.pdf#page=40) and [Moritz, pp. 671–673](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=671), lower capital costs select both plants (Support 1a). Higher costs select Karn alone (1b). Forcing both at those higher costs (1c) produces a lower final present cost, $50,816.599 million versus $50,931.650 million in 2026 dollars. The difference is 0.226% of 1b. These support cases differ from the proposed course of action, which uses Probable load, an additional 1,500 MW in 2032.

[Moritz, pp. 592–593](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=592) values excess capacity at 75% of 2025/26 cost of new entry, escalated 2.2% a year. He describes both potential sales and retaining a buffer. [Page 599](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=599) applies the credit outside expansion optimization. The final dispatch also changes the import restriction. **Request gross present costs, the monthly difference in credited MW and the value of retaining each MW.** The reviewed public tables do not isolate the cause of the ranking change.

Take the [A-16 monthly prices, p. 9](https://openmpsc.com/files/c0/a00cs00002EmG31AAF.pdf#page=9) and ask how much of the $115.051 million would survive if that one credit were repriced. A positive number below favors 1c. Each 300 MW illustration assumes an **incremental** credited quantity in 1c relative to 1b. It does not assume that all 919 MW are marketable.

| Repeated auction, with annual escalation | Reduction in advantage per constant year-round MW | Year-round MW to erase advantage | Advantage at 300 MW year-round | Advantage at 300 MW in summer only |
|---|---:|---:|---:|---:|
| [2025/26, rest of MISO](https://cdn.misoenergy.org/2024%20State%20of%20the%20Market%20Report704622.pdf#page=105) | $163,759 | 702.56 | $65.92m | $227.41m |
| [2026/27, Zone 7](https://cdn.misoenergy.org/2026%20PRA%20Results%20Posting%2020260522%20-%20Corrections754715.pdf#page=13) | $506,411 | 227.19 | −$36.87m | $156.36m |

For each month subtract the repeated auction rate times days from the A-16 rate. Multiply by incremental credited MW and discount by calendar year. Subtract the sum from $115.051 million. In the second row the seasonal reductions per MW are **−$137,699 summer, +$219,818 fall, +$201,797 winter, +$222,495 spring**. Summer alone raises the advantage. If repricing ends in May 2035, the second row requires 773.10 year-round MW to erase it. A short market history cannot establish long-run firm value.

If the increment equaled Thetford's own seasonal credits, capped at the 1c surplus, 2025/26 prices would cut the advantage by $54.9 million and leave it positive at $60.2 million; 2026/27 Zone 7 prices would cut it by $337.3 million and reverse it ([script](consumers.py)). The answer therefore depends on the auction year repeated and on the extra credit assumed. These figures assume no 400 MW floor in 1b. If 1b met the floor discussed below, the increment could be at most the 1c surplus above 400 MW; a second AI check's rerun on that basis (not in the script) had 2025/26 prices slightly raise the advantage, to about $120 million, and 2026/27 prices still reverse it, by about $116 million. If repricing ends in May 2035, the first row would need 2,312.77 MW year-round, more than Thetford's 919 MW.

- June 2031 through December 2050 spans 235 months. [MISO seasons in the filing, p. 617](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=617) start in June, September, December and March. Escalate the auction every June by 2.2% from its planning year. Use 28 days in February as in the filed price schedule. Preserve nominal price differences to year end and discount by 1.075 raised to calendar year minus 2026. [Soni, p. 184](https://openmpsc.com/files/fe/a00cs00002EmBL4AAN.pdf#page=184) gives 7.5% for a risk study excluding 1c. This timing and rate are illustrative pending the A-23 calculation.
- The formulas hold dispatch, expansion, customer obligations and prices fixed except for this credit. An actual allocation would separate retained insurance from sold capacity. Confirm sale volume, transmission, auction clearing, costs, the offset for obligations and customer pass-through. Obtain a price or bid for equivalent firm service. Reoptimize after repricing the credit.


## Which service would a substitute need to supply?

Use the filed **1c** surplus above the planning reserve margin requirement and subtract 919 MW times the seasonal gas credit. Hold all other resources fixed. This is a way to locate a tight season. **It cannot reconstruct the optimized 1b portfolio.** In particular, a capacity credit is a planning quantity, not a promise of energy at a particular hour.

| Remaining accredited MW without Thetford | Summer | Fall | Winter | Spring |
|---|---:|---:|---:|---:|
| Share of gas MW counted | 95% | 91% | 77% | 78% |
| PY 2031 | 649.95 | 685.71 | 969.37 | 156.18 |
| PY 2032 | 354.95 | 532.71 | 825.37 | −94.82 |
| PY 2033 | 152.95 | 395.71 | 524.37 | −316.82 |
| PY 2034 | 84.95 | 177.71 | 195.37 | −316.82 |
| Minimum over the full period | 55.95 | −99.29 | −24.63 | −316.82 |

- [A-26 summer](https://openmpsc.com/files/c0/a00cs00002EmG31AAF.pdf#page=62), [fall](https://openmpsc.com/files/c0/a00cs00002EmG31AAF.pdf#page=91), [winter](https://openmpsc.com/files/fe/a00cs00002EmBL4AAN.pdf#page=20) and [spring](https://openmpsc.com/files/fe/a00cs00002EmBL4AAN.pdf#page=49) give 79 visually transcribed positions. Of 18 negative results, 13 are in spring, four in winter and one in fall. The decimals show arithmetic using rounded inputs. PY 2033 spring is March–May **2034**.
- [A-31, pp. 122–125](https://openmpsc.com/files/fe/a00cs00002EmBL4AAN.pdf#page=122), columns l and p, supply the gas and Phase 2 battery percentages. Use the ending calendar year for winter and spring, capped at 2050 in the partial December season. The [1,186 MW new battery fleet](https://openmpsc.com/files/c0/a00cs00002EmG31AAF.pdf#page=58) receives 410 and 566 credits in PY 2031 winter and spring. That implies 35% and 48% after rounding, consistent with 2032. The same lookup fits the wind rows. This mapping was inferred and checked in a separate AI reading.
- At 48% spring credit, 316.82 divided by 0.48 gives **660.04 MW**, about 661 MW if rounded up to whole MW. The filed 1c spring surplus is exactly 400 MW in five planning years (2033, 2034, 2047–2049) and never lower in any season ([data](consumers_zrc.csv)), which suggests a 400 MW floor in the model; we have not confirmed one. If 1b met the same floor, it would not show the deficits above, and 1c would have no extra spring credit in those five years. Restoring 400 MW here gives 1,493.38 MW, about 1,494 MW. These are the largest requirements across all 79 cells under those assumptions. Verify the buffer, marginal accreditation, charging and permits. The figures do not size an adequate replacement on their own.

### July still matters

With both turbines, 1c has **1,228 MW** excess summer credits in PY 2032 and **0.18 expected loss-of-load days** in the 2032 adequacy study. The public comparisons in [Soni, pp. 147–151](https://openmpsc.com/files/fe/a00cs00002EmBL4AAN.pdf#page=147), [p. 173](https://openmpsc.com/files/fe/a00cs00002EmBL4AAN.pdf#page=173) and [A-34, p. 205](https://openmpsc.com/files/fe/a00cs00002EmBL4AAN.pdf#page=205) make it risky to choose a plant or a battery size from the seasonal totals.

| Current demand in 2032 | New turbines MW | Total battery MW | Loss days/yr | Loss hours/yr | Normalized unserved energy, ppm | Market dependency hours |
|---|---:|---:|---:|---:|---:|---:|
| 1c | 1,375 | 2,116 | 0.18 | 0.6 | 5.8 | 31 |
| 2a | 0 | 3,930 | 0.59 | 3.9 | 51.3 | 342 |
| 2b | 0 | 4,930 | 0.23 | 1.1 | 12.4 | 340 |

Both battery cases remove **both** gas projects. Their battery increments relative to 1c are 1,814 and 2,814 MW. Under Probable load the proposed plan has 0.19 days, 0.7 hours and 4.4 ppm. [The company cautions](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=364) that the regional 0.10-day benchmark does not directly transfer to a utility. Ask for the same reliability criterion in each pair. Check identical July evenings with [DTE](MICHIGAN_OVERLAP.md), spring obligations and any simultaneous dependence on imports.

## Emissions and reproduction

[Revised A-49, p. 4](https://openmpsc.com/files/8e/a00cs00002UhMFwAAN.pdf#page=4) assigns 318,674 and 649,546 US tons of direct CO₂ over 2027–50 to the Karn and Thetford rows in the Scenario 1 proposed plan. In the company's business-as-usual scenario ([A-49, pp. 66–68](https://openmpsc.com/files/79/a00cs00002EoDYrAAN.pdf#page=66)) the same rows of the proposed plan total 743,928 and 1,590,446 US tons ([data](consumers_terminal.csv)). [The 2050 jump](CONSUMERS_2050.md) mainly comes from other rows. Midland’s 2030–40 calendar sum of 8,097,003 tons includes months outside the [June 2030–May 2040 contract](https://openmpsc.com/files/61/a00cs00002EmknUAAR.pdf#page=425). Continued operation is assumed even without it. Ask for incremental **regional** emissions including purchased energy and an unchanged coal exit in each alternative. [Observed Campbell generation](CAMPBELL.md) cannot supply that counterfactual.

A cold read on 26 December (an AI in the role of a commission staff economist; filings not reopened) added the capped-credit result, the 400 MW pattern and the business-as-usual emissions above; each was checked against this folder's script and data, and a second AI check then corrected the title and added the floor caveat to the capped-credit result.

Run `python3 consumers.py` here with the [seasonal inputs](consumers_zrc.csv) and [emissions](consumers_co2.csv). To rebuild from [public filing copies](consumers_sources.tsv), save each as its docket ID with the .pdf suffix. Source links point to the [Open MPSC mirror](https://openmpsc.com/cases/U-22127). Check [hashes](consumers_sources.sha256). With Poppler, run `python3 consumers.py --pdf /path/to/pdfs --save /path/to/output` using 0010, 0011 and 0156. A PDF layer warning for 0010 did not change the prices compared with the rendered table. The program embeds A-26 transcriptions. The independent AI calculation agreed on the cost and capacity arithmetic after correcting the winter and spring lookup. Underlying proprietary simulations have not been independently reproduced.
