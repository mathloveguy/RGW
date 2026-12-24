# Eighteen months: replanning holds, last month's peak limit does not

**Replanning once a day at 16:00 kept 99.70% of perfect-foresight energy savings over all 18 complete months from June 2025 through November 2026. The worst month, March 2026, kept 98.80%. The demand-charge result does not carry over as stated.** The energy-only controller lost money in 7 months but gained in 11, for a net CAD 31,380. A peak limit copied from the previous month kept 88.5% of hindsight overall, but **lost CAD 355 in March 2026** and kept only 2% in September 2026. A fixed 500 or 600 kW limit never lost money while only the distribution peak charge applied. If transmission rates were charged on the same peak, 500 kW would lose in four months.

24 December 2026. AI check of public data. A second AI session reproduced every figure with its own code and corrected the wording of four claims; no person has reviewed it. These are modeled bill components for a hypothetical steady 1 MW thermal load. No metered savings, adoption or emissions reduction was verified.

The plant, the 16:00 schedule and the billing rules are those of the [55-day test](README.md) and the [monthly demand test](DEMAND.md). Each month starts and ends with an empty tank. Money is in CAD.

## (a) Energy price only

Spread is the mean daily gap between the eight dearest and eight cheapest day-ahead hours, in CAD/MWh. Shares are of perfect foresight on settled prices. The last column is the ratio by which the marginal emission rate in displaced hours must exceed the rate in charging hours before the shift cuts emissions.

| Month | Mean price | Spread | Direct heating | Rolling plan saves | Of direct | Rolling share | Empty nightly share | Emissions break-even |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025-06 | 48.54 | 49.6 | 14,422 | 4,827 | 33.5% | 99.33% | 96.46% | 1.0658 |
| 2025-07 | 76.28 | 83.2 | 22,918 | 7,903 | 34.5% | 99.76% | 96.40% | 1.0651 |
| 2025-08 | 63.37 | 63.3 | 19,133 | 6,113 | 32.0% | 99.95% | 97.73% | 1.0649 |
| 2025-09 | 51.58 | 39.2 | 14,983 | 3,587 | 23.9% | 99.85% | 94.14% | 1.0648 |
| 2025-10 | 55.75 | 42.7 | 16,741 | 4,188 | 25.0% | 99.68% | 92.92% | 1.0626 |
| 2025-11 | 82.01 | 60.1 | 23,748 | 5,561 | 23.4% | 99.79% | 92.75% | 1.0629 |
| 2025-12 | 96.90 | 62.9 | 29,037 | 5,730 | 19.7% | 99.72% | 93.29% | 1.0625 |
| 2026-01 | 132.42 | 85.0 | 39,644 | 8,274 | 20.9% | 99.50% | **90.27%** | 1.0625 |
| 2026-02 | 117.49 | 89.1 | 31,740 | 7,796 | 24.6% | 99.83% | 95.61% | 1.0621 |
| 2026-03 | 45.85 | 28.7 | 13,774 | 2,675 | 19.4% | **98.80%** | 93.41% | 1.0612 |
| 2026-04 | 37.72 | 28.9 | 10,984 | 2,640 | 24.0% | 99.40% | 93.36% | 1.0626 |
| 2026-05 | 33.49 | 30.3 | 10,201 | 2,894 | 28.4% | 98.97% | 95.51% | 1.0622 |
| 2026-06 | 44.93 | 37.8 | 13,030 | 3,422 | 26.3% | 99.90% | 97.91% | 1.0658 |
| 2026-07 | 71.82 | 74.6 | 21,684 | 7,044 | 32.5% | 99.97% | 98.99% | 1.0660 |
| 2026-08 | 63.88 | 54.3 | 19,163 | 5,063 | 26.4% | 99.97% | 98.80% | 1.0658 |
| 2026-09 | 50.78 | 29.3 | 14,697 | 2,577 | **17.5%** | 99.81% | 97.01% | 1.0639 |
| 2026-10 | 54.53 | 34.0 | 16,290 | 3,216 | 19.7% | 99.66% | 92.08% | 1.0619 |
| 2026-11 | 54.84 | 35.6 | 15,843 | 3,183 | 20.1% | 99.77% | 94.27% | 1.0633 |
| **All 18** | 65.56 | | 348,032 | **86,693** | **24.9%** | **99.70%** | **95.11%** | |
| December–March | 97.69 | | 114,194 | 24,475 | 21.4% | 99.58% | 93.02% | |
| Other 14 | 56.45 | | 233,838 | 62,218 | 26.6% | 99.74% | 95.94% | |

One unbroken 18-month run, without emptying the tank at month ends, gives 99.69%.

## (b) With the monthly peak charge and Class B Global Adjustment

Net saving against direct heating. GA is the actual monthly Class B rate in CAD/MWh. The carried limit is the best peak for the previous month's day-ahead prices plus 60, priced at the current month's peak rate, as in [DEMAND.md](DEMAND.md). "Best on grid" picks from 450, 500, 600, 700 and 800 kW after the fact.

| Month | GA | Peak rate/kW | Energy only | 500 kW | 600 kW | Best on grid | Carried limit | Carried saves | Of hindsight | Hindsight |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025-06 | 59.72 | 6.5553 | 1,814 | 1,976 | 2,310 | 600: 2,310 | — | — | — | 2,413 |
| 2025-07 | 14.38 | 6.5553 | 5,184 | 3,338 | 4,820 | 700: 5,330 | 595 | 4,768 | 89.2% | 5,347 |
| 2025-08 | 30.10 | 6.5553 | 3,283 | 2,248 | 3,301 | 700: 3,585 | 700 | 3,585 | 99.2% | 3,615 |
| 2025-09 | 61.85 | 6.5553 | 539 | 1,209 | 1,257 | 600: 1,257 | 675 | 1,062 | 77.7% | 1,367 |
| 2025-10 | 48.85 | 6.5553 | 1,203 | 1,672 | 1,874 | 600: 1,874 | 546 | 1,854 | 95.2% | 1,948 |
| 2025-11 | 18.16 | 6.5553 | 2,806 | 1,977 | 2,671 | 700: 2,868 | 566 | 2,515 | 85.6% | 2,937 |
| 2025-12 | −2.92 | 6.5553 | 3,128 | 2,342 | 3,078 | 700: 3,204 | 700 | 3,204 | 98.8% | 3,242 |
| 2026-01 | −40.62 | 6.5553 | 5,931 | 4,265 | 5,507 | 700: 5,902 | 656 | 5,771 | 95.6% | 6,034 |
| 2026-02 | −32.81 | 6.5553 | 5,384 | 3,402 | 4,688 | 800: 5,342 | 711 | 5,231 | 96.8% | 5,406 |
| 2026-03 | 72.70 | 6.5553 | −465 | 493 | 401 | 500: 493 | 784 | **−355** | **−66.5%** | 534 |
| 2026-04 | 99.10 | 6.5553 | −687 | 574 | 326 | 500: 574 | 524 | 547 | 91.8% | 596 |
| 2026-05 | 99.51 | 6.5553 | −474 | 678 | 467 | 500: 678 | 500 | 678 | 96.9% | 699 |
| 2026-06 | 84.13 | 7.6543 | −205 | 981 | 795 | 500: 981 | 493 | 971 | 92.4% | 1,052 |
| 2026-07 | 39.83 | 7.6543 | 3,723 | 2,741 | 3,689 | 700: 4,032 | 515 | 2,922 | 72.4% | 4,039 |
| 2026-08 | 44.35 | 7.6543 | 1,708 | 1,651 | 2,144 | 600: 2,144 | 700 | 2,118 | 95.5% | 2,217 |
| 2026-09 | 64.77 | 7.6543 | **−924** | **375** | **150** | 500: 375 | 636 | 10 | 2.3% | 436 |
| 2026-10 | 64.55 | 7.6543 | −319 | 780 | 648 | 500: 780 | 485 | 754 | 88.0% | 857 |
| 2026-11 | 55.08 | 7.6543 | −251 | 805 | 676 | 500: 805 | 516 | 824 | 93.6% | 880 |
| **All 18** | | | **31,380** | **31,509** | **38,804** | 600: 38,804 | | | | 43,618 |
| December–March | | | 13,978 | 10,502 | 13,674 | 700: 14,344 | | 13,850 | 91.0% | 15,216 |

On the 17 months where a previous month exists, hindsight is worth 41,206. The carried limit keeps 36,460 (88.5%), a constant 600 kW keeps 36,494 (88.6%), a constant 500 kW keeps 29,533 (71.7%) and energy only keeps 29,566 (71.8%). The 600 kW value was picked with all months in view, so it is not a forecast test. The 500 kW value was already the best choice in the October 2026 test.

Replacing the fixed 60 with IESO's first monthly GA estimate did not help. It kept 87.2% and lost 712 in March 2026.

## Is winter different?

**Not as a season. December to February behaved like July: a wide daily price gap pays the peak charge. March behaved like April and September.**

- The peak charge is a fixed sum: 2,622 at 6.5553/kW, or 3,062 at 7.6543/kW, for the full 400 kW increase. Savings before that charge grow with the absolute daily gap. All 11 months with a gap of at least 39 CAD/MWh gained under energy-only control. All 7 months below 38 lost. This describes these 18 months and is not a tested rule. The threshold was read off afterwards, the two months nearest it (37.8 in June 2026 and 39.2 in September 2025) had different peak rates, and it fails once transmission rates are added to the same peak.
- As a share of the heating bill, December–March saves less: 21.4% against 26.6%. December–February alone gives 21.7% against 26.2%. Winter prices rose around the clock, so the gap was smaller relative to the mean.
- Winter savings came from few days. The eight days from 24 January supplied 5,292 of January's 8,274 in part (a). The first ten days of February supplied 5,652 of 7,796. December was less concentrated: its best eight consecutive days supplied 45%, against 64% in January, 63% in February and 47% in July 2026.
- March failed because the carried limit was set by February. The gap fell from 89 to 29 CAD/MWh, while the limit stayed at 784 kW. August to September 2026 failed the same way. A drop in the gap is the danger. A limit that is too low mostly forgoes savings, although any limit above 400 kW still pays a fixed peak charge.
- GA was negative from December to February, which made the extra electricity from tank losses slightly cheaper. It is a small term beside the price gap.

With the distribution charge alone, a constant limit near 500–600 kW is the safer rule for this plant. It avoided every monthly loss and gave up nothing in total against the carried limit at 600 kW. A larger peak charge changes that.

## If transmission rates use the same peak

**Then no fixed limit on the grid is safe in every month.** [DEMAND.md](DEMAND.md) notes that the tariff's network and connection rates, 4.5787 and 2.5918 per kW, may be charged on the same peak. Adding both to every month gives the table below. Whether they apply to this peak depends on the site's billing determinants, which were not checked.

| Limit | Total over 18 months | Months with a loss | Worst month |
|---|---:|---:|---:|
| 450 kW | 14,942 | 1 (September 2026) | −32 |
| 500 kW | 18,602 | 4 (March, April, May, September 2026) | −342 |
| 600 kW | 12,990 | 8 | −1,284 |
| Carried from the previous month (17 months) | 17,145 | 2 (March, September 2026) | −950 |
| Energy only | −20,248 | 12 | −3,792 |
| Hindsight | 24,702 | 0 | 74 |

These rows come from [seasons_check.py](seasons_check.py), the second session's independent code.

## Rates used

- **GA.** Actual Class B rates come from IESO's [2015–2025 workbook](https://www.ieso.ca/-/media/Files/IESO/Power-Data/data-directory/Global-Adjustment-Values-MWh.xlsx) (row "2025, Actual Rate") for June–December 2025, and from the [monthly reports](https://reports-public.ieso.ca/public/GlobalAdjustment/) `PUB_GlobalAdjustment_202512.xml` to `_202611.xml`, field `ActualRate`. The two agree for December 2025.
- **Peak, 2025.** CAD 6.5553/kW, "Distribution Volumetric Rate", General Service 50 to 1,499 kW, effective 1 January 2025: [OEB rate order EB-2024-0035](https://www.rds.oeb.ca/CMWebDrawer/Record/876217/File/document), PDF page 27.
- **Peak, January–May 2026.** The same rate, charged on an interim basis. The [OEB decision EB-2024-0115](https://www.rds.oeb.ca/CMWebDrawer/Record/941499/File/document), PDF pages 28 and 47, says rates were declared interim from 1 January 2026 and that the difference to the final rate would be collected later through riders. At the final 7.6543 instead, January–May savings change as below. The all-month totals become 29,182 for energy only, 37,705 at 600 kW and 42,540 in hindsight. No sign changes at 500 or 600 kW.
- **Peak, from June 2026.** CAD 7.6543/kW, as cited in [DEMAND.md](DEMAND.md). The OEB server did not answer on 24 December, so this page was not reopened. Every June–November 2026 bill figure and the final-rate table below depend on it. The two orders above were read from Internet Archive copies of the OEB files.

| Final rate 7.6543 | Energy only | 500 kW | 600 kW | Carried saves | Hindsight |
|---|---:|---:|---:|---:|---:|
| 2026-01 | 5,491 | 4,155 | 5,287 | 5,351 | 5,679 |
| 2026-02 | 4,944 | 3,293 | 4,468 | 4,845 | 4,984 |
| 2026-03 | −904 | 383 | 181 | −401 | 422 |
| 2026-04 | −1,126 | 464 | 106 | 472 | 505 |
| 2026-05 | −914 | 568 | 247 | 576 | 601 |

## Where the older prices are

IESO's [day-ahead directory](https://reports-public.ieso.ca/public/DAHourlyOntarioZonalPrice/) listed only 24 September to 24 December 2026. No yearly or archive file of this price was found in the public report index or on the [Data Directory page](https://www.ieso.ca/Power-Data/Data-Directory). The adjustment (LFDA) is complete in one [life-to-date file](https://reports-public.ieso.ca/public/HourlyLFDALTD/).

Day-ahead prices for May 2025 to September 2026 therefore come from a [third-party copy](https://github.com/Alirezad126/battery-day-ahead-scheduling/blob/17746d8516d0b74e70b8680f40aa72789ea0b426/data/ieso_hourly_2025-05-03_2026-09-30.xlsx), described there as IESO public data. An [identical file](https://github.com/SoushiantF/rodan-battery-scheduling) sits in a second repository, so that is one source, not two. It was checked against IESO's own publications:

| Check | Result |
|---|---|
| 60 days where the IESO file published the day before was available (53 archived, 7 still online) | Every hour identical |
| 58 archived days, August–October 2025, that IESO had republished after delivery | Largest hourly difference CAD 0.27/MWh |
| [Published monthly means](https://www.ieso.ca/Power-Data/Price-Overview/Ontario-Market-Prices), 18 months | All within CAD 0.01/MWh |
| [Weekly reports](https://reports-public.ieso.ca/public/WeeklyMarket2/), all 18 weeks from 1 December 2025 to 5 April 2026, weighted by hourly demand | All within CAD 0.03/MWh |
| Nine zonal prices from a [separate collection](https://github.com/lulopdz/ontario-grid), 13,152 hours | Ontario price inside the zonal range in every hour |

No hourly IESO original was found for January–March 2026. The weekly, monthly and zonal checks cover those months. The copy holds first-published prices, which is what an operator would have planned on. All 60 first-published files were created by 14:27 the day before.

**Gaps.** Day-ahead prices are absent for 1, 2 and 22 May 2025, and LFDA is blank on the same days. May 2025 is therefore incomplete and excluded. June 2025 has no carried limit for that reason. No hour is missing from June 2025 through November 2026, and none was filled. LFDA is final through 25 November 2026. The last 120 hours of November are preliminary.

## Limits

- Prices are first-published. IESO's later corrections, where seen, were at most CAD 0.27/MWh, but were not available for every day.
- Eighteen months contain one winter. January and February 2026 rest on one cold, high-price spell.
- The day-ahead price was zero in five hours of June 2025 and two of April 2026. A one-cent floor breaks ties in the plan. Settlement uses the true price. Where a settled price was zero or negative, the hindsight plan uses a small integer program that forbids charging and discharging at once.
- A site's other load, transmission rates charged on the same peak, riders, taxes, capital and equipment wear are excluded, as before. DEMAND.md shows that adding transmission rates to the same peak lowers the best limit, and [over these 18 months](#if-transmission-rates-use-the-same-peak) it turns several months into losses.

## Reproduce

~~~sh
cd projects/industrial-heat/marginal/ontario
python3 -B seasons.py | cmp - seasons.csv
# Optional rebuild of the input; URLs and digests are in SOURCES
python3 -B seasons.py --extract DIRECTORY | cmp - seasons_hourly.csv
~~~

[Code](seasons.py) needs NumPy and SciPy, runs in about 35 seconds on one core and pins the [hourly input](seasons_hourly.csv) by SHA-256. The rebuild also needs openpyxl, and IESO's LFDA file changes daily. [Results](seasons.csv) hold every column. The script first reproduces the published 55-day figures: CAD 5,838.51, 99.70% and 92.87%. October 2026 also matches DEMAND.md to the cent (−318.82, 780.45, 857.00). November differs by at most CAD 0.10 because 25 November has since become final. Each linear program behind the tables checks feasibility and a dual bound. In the 16 months without zero prices, a second formulation gave the same rolling and nightly schedules within 2 × 10⁻¹⁴ MW; that comparison and the 99.69% unbroken run are not regenerated by `seasons.py`.

**Independent check.** `python3 -B seasons_check.py` takes about 30 seconds. It was written by a second AI session without importing the project's code. It rebuilds all 18 months with its own programs and rolling controller, matches every monthly figure in `seasons.csv` to the cent, reproduces the 99.69% unbroken run, and prints the transmission-rate table and the December–February shares. The same session matched all 18 Global Adjustment rates to IESO's files, all 18 monthly mean prices to IESO's published means within CAD 0.01, 168 hours of late September 2026 to IESO's day-ahead files, and the 6.5553 rate to the rate order. It did not recheck the archived first-published files, the weekly reports or the 7.6543 rate.
