# Similar checks on seven other datasets

22 December 2026. This is AI work without independent review. Nothing has been reported upstream.

| Dataset | Result |
|---|---|
| PowerGenome input data, for US power system models | **Coal is priced at $0 wherever EIA projects no coal use.** By 2050 that covers 60 to 71 of 90 regions in the main EIA cases. |
| NREL Annual Technology Baseline (ATB) 2025, US power plant costs | Two errors in residential solar: swapped maintenance costs, and outdated financing after its tax credit ends. |
| Our World in Data, energy and CO₂ files | No new error. One known error is fixed in their code but not yet in the public CO₂ file. |
| CodeCarbon, emissions of computing | Google Cloud figures are two editions old, and 14 of 39 regions are off by more than 25%. One region name is misspelled. A tested patch is ready. |
| PyPSA `technology-data`, cost assumptions for energy models | One clear error, in a technology that current PyPSA models do not appear to use. |
| EIA-861, US utility efficiency programs | One Delaware filing in the wrong unit adds $13 billion to 2024 spending. |
| ReEDS, NREL's US power system model | Plant costs match NREL's source. One small error in an older coal price file. |

## PowerGenome

**Coal becomes free in most of the country by 2050.** [PowerGenome](https://github.com/PowerGenome/PowerGenome) builds inputs for capacity-planning models such as GenX. Its [published fuel prices](https://github.com/gschivley/PowerGenome-data) (commit `f8c25bd`, 16 December) copy EIA's Annual Energy Outlook (AEO). EIA enters $0 in years when a region's power plants burn no coal. That means "no price", but PowerGenome passes it on as a price.

| Coal price, $/MMBtu, AEO2026 baseline case | 2030 | 2038 | 2040 | 2045 | 2050 |
|---|---:|---:|---:|---:|---:|
| Mountain | 2.44 | 2.84 | **0** | **0** | **0** |
| South Atlantic | 3.17 | 2.95 | 2.84 | 2.11 | **0** |
| East North Central | 2.58 | 2.58 | 2.56 | 2.47 | **0** |
| New England | **0** | **0** | **0** | **0** | **0** |
| Regions at $0, of 90 | 6 | 6 | 22 | 22 | 71 |

- **EIA's files confirm the meaning.** We compared price with coal use for every census division, case and year in the original 2025 and 2026 files. Of 1,427 entries without coal use, 1,294 are $0 and the other 133 are leftovers of at most $0.72. With coal use, the price is at least $1.01, except for New England in the first three years of each file.
- **ReEDS treats the same zeros as missing.** Its [notes](https://github.com/ReEDS-Model/ReEDS/blob/main/inputs/fuelprices/README.md) say it carries the last earlier price forward and gives New England the Mid-Atlantic price.
- **Why it matters.** Existing coal plants look far too cheap to run. In 2050, in the AEO2026 baseline case, a typical one costs $9 per MWh with the published price and $32 with the last real price. New gas costs $30. Coal therefore undercuts new gas in all 65 affected regions outside New England instead of 32 ([coal_cost_effect.py](coal_cost_effect.py)). New coal stays more expensive than new gas on average even with free fuel, and so does new coal with carbon capture against gas with carbon capture.
- **How much coal.** PowerGenome's data lists 75 GW of coal capacity in the $0 regions that has not reached its listed retirement year by 2050 (59 GW with the AEO2025 reference case). In 2040 it is 7 GW and 11 GW.
- **Who is affected.** Runs for 2039 or later that use coal prices from 18 of the 22 EIA cases in the table. The other four have zeros only in New England. PowerGenome's [own example settings](https://github.com/PowerGenome/PowerGenome/blob/main/docs/reference/settings/fuels.md) choose the reference coal case, and another example models 2030, 2040 and 2050.
- **Fix.** Drop coal prices for years without coal use, carry the last real price forward, and give New England the Mid-Atlantic price. Built from EIA's files alone, this matches ReEDS's published prices exactly in every division for both editions, apart from the ReEDS error noted [below](#reeds).

[aeo_coal_check.py](aeo_coal_check.py) repeats the comparison with EIA and ReEDS. The cost figures assume 10.5 MMBtu per MWh for existing coal and NREL's moderate 2025 costs from PowerGenome's own table, without regional or dollar-year adjustments. We read PowerGenome's code and found no handling of zeros, but did not run it or GenX. When it merges regions it averages their prices, so a merged region can also be too cheap. We found no earlier report.

**A smaller problem:** the 2024 and 2025 cost tables give carbon-capture retrofits of coal and gas plants a capital cost of $0. NREL lists that cost under a different name, "Additional OCC", which PowerGenome's build script does not read. For coal it is about $1,960 per kW in 2030. PowerGenome's documentation does not list retrofits as an option, so few users should meet this.

PUDL's [regional fuel price table](README.md#findings) carries the same EIA zeros without a warning. They fill 40% of its coal rows.

## NREL Annual Technology Baseline

**Residential solar maintenance costs are swapped between two scenarios.** The [ATB](https://atb.nlr.gov/electricity/2025/index) is a common source of cost inputs for US electricity models. In the 2025 edition's Expanded case (`Exp` and `Exp + TC`), the Moderate and Conservative fixed O&M values for residential PV are exchanged from 2025 to 2060. Both public releases, v1.0.0 and [v2.0.0](https://oedi-data-lake.s3.amazonaws.com/ATB/electricity/parquet/2025/v2.0.0/ATBe.parquet), have the error.

| Residential PV, Expanded case, class 5, 20-year recovery | Published fixed O&M, $/kW-year | Corrected | Published LCOE, $/MWh | Corrected | Error |
|---|---:|---:|---:|---:|---:|
| Moderate, 2030 | 32.70 | 24.84 | 165.31 | 159.36 | +3.7% |
| Conservative, 2030 | 24.84 | 32.70 | 213.74 | 219.79 | −2.8% |
| Moderate, 2050 | 30.41 | 15.67 | 99.70 | 89.00 | +12.0% |
| Conservative, 2050 | 15.67 | 30.41 | 187.18 | 198.26 | −5.6% |

LCOE is the levelized cost of energy. Over all resource classes and recovery periods, the 2050 error in this case is +12% to +15% for Moderate and −6% to −7% for Conservative.

**Why this is a swap.** NREL sets residential PV fixed O&M from its ratio to capital cost. In the R&D case, the two follow one straight line in each year. Exchanging the two Expanded series puts all 2,880 values on that line exactly. As published, they miss it by up to 128%. Commercial PV, checked the same way, is already exact as published. The 2021 to 2024 editions show no such reversal. The R&D case and the Advanced scenario are not affected.

**Residential solar with tax credits costs more than without them from 2026 to 2035.** NREL's [credit schedule](https://atb.nlr.gov/electricity/2025/financial_cases_&_methods) ends the residential credit in 2025, and the published financing cost jumps in 2026. The assumed debt share does not follow. It stays near 53% until 2033 and reaches 76% only in 2036. That resembles the 2024 edition, when the credit ran through 2032. For every other technology with a debt share and a credit that ends at once, both change in the same year.

| Residential PV, 30-year recovery | 2025 | 2026 | 2030 | 2035 | 2036 |
|---|---:|---:|---:|---:|---:|
| Debt share, with-credit case | 53% | 53% | 53% | 59% | 76% |
| Commercial PV for comparison, credit ends after 2029 | 46% | 46% | 75% | 76% | 76% |
| Yearly capital charge (FCR), with-credit case | 4.1% | 6.2% | 6.2% | 5.9% | 5.3% |
| FCR without credits | 5.6% | 5.6% | 5.6% | 5.6% | 5.6% |

Commercial and residential PV have identical financing without credits, and again from 2036. Using the commercial values would lower residential LCOE from 2030 to 2033, so the published figures are about 9% to 12% too high in those years. Whether NREL intended a slower return to normal debt is a question for them.

- **Fix:** exchange the two O&M series, end the low debt share when the credit ends, then recompute LCOE. [atb_check.py](atb_check.py) tests both errors.
- **Reach:** PUDL's copy has the same O&M values. We did not check which published studies use these cases.
- **Reporting:** we found no earlier report, but NREL's [errata page](https://atb.nlr.gov/electricity/2025/errata) could not be opened from this session. Check it first. We read the O&M rule and the credit schedule only as quoted in search results for NREL's [residential PV](https://atb.nlr.gov/electricity/2025/residential_pv) and financing pages.

**PUDL still has the first 2025 release, which overstates large nuclear costs.** NREL's replacement file is dated 13 November. For 2030 in the R&D case, capital cost fell from $13,282 to $11,774 per kW in the Conservative scenario and from $7,871 to $7,508 in Moderate. Geothermal capital cost and LCOE changed by less than 1%. PUDL [opened an issue for the update](https://github.com/catalyst-cooperative/pudl/issues/5892) on 21 December, so PUDL does not need a report. Until it is done, take these values from NREL's v2.0.0.

This reaches at least one model. [PyPSA-USA](https://github.com/PyPSA/pypsa-usa) (commit `2293328`, 6 December) reads the 2025 costs from PUDL v2026.10.0. Its default case prices new large reactors at $7,807 per kW in 2030, 4.8% above NREL's current $7,449. With the Conservative scenario the gap is 12.7%. We found no issue about this there. Small reactors are not affected, and PyPSA-USA does not use the swapped residential series. We did not rerun the model.

Otherwise the 2025 file is consistent. LCOE without tax credits and total capital cost can be rebuilt from their published parts wherever those are given. A few coal, gas and hydropower costs are not in scenario order. We did not trace them, but the hydropower and coal cases also appear in earlier editions.

## CodeCarbon

**The Google Cloud table is two editions old.** [CodeCarbon](https://github.com/mlco2/codecarbon) (commit `214069c`, 16 December) estimates the emissions of computing jobs. Its [cloud table](https://github.com/mlco2/codecarbon/blob/master/codecarbon/data/cloud/impact.csv) covers only Google, and all 39 regions that can be matched equal Google's 2023 grid figures. Google has since [published 2024 and 2025](https://github.com/GoogleCloudPlatform/region-carbon-info).

| Region, gCO₂e per kWh | CodeCarbon (2023) | Google, 2025 | CodeCarbon ÷ 2025 |
|---|---:|---:|---:|
| Zurich | 59 | 21 | 2.8 |
| Paris | 34 | 16 | 2.1 |
| Warsaw | 723 | 499 | 1.5 |
| Los Angeles | 198 | 150 | 1.3 |
| Iowa | 430 | 432 | 1.0 |
| Toronto | 47 | 74 | 0.6 |
| Montréal | 2 | 11 | 0.2 |

The median region is 7% too high, and 14 of 39 are off by more than 25%. The 2023 figures are still the right ones for jobs run in 2023.

- **Misspelled region.** Doha is listed as `me-cenrtal1`, so `me-central1` is never found. CodeCarbon then uses the national figure for Qatar, 581 instead of Google's 370.
- **Missing regions.** Stockholm, Mexico and Bangkok fall back to national figures, for example 546 instead of 365 for Bangkok.
- **Fix.** [codecarbon.patch](codecarbon.patch) updates the table to 2025, corrects the name and adds the three regions. All 72 tests in the three related test files pass with and without it. [codecarbon_regions.py](codecarbon_regions.py) compares the editions and rebuilds the table.
- **Reporting.** We found no open request for this update. The project requires contributors to disclose AI use.

CodeCarbon's country figures were refreshed recently and add up. We did not compare its US, Canadian, Chinese or Nordic regional figures with their sources.

## ReEDS

**Plant costs match NREL's 2024 cost data.** [ReEDS](https://github.com/ReEDS-Model/ReEDS) (commit `9f1e2a5`, 21 December) is NREL's main model of the US power system. We compared 4,187 cost and heat-rate values for solar, onshore wind, nuclear, gas, coal, carbon capture, biopower, one solar thermal type and batteries. All agree except coal, which follows an earlier 2024 release and differs by at most 2%. [reeds_check.py](reeds_check.py) repeats this. Offshore wind follows two reference sites, so it cannot be matched to NREL's classes.

- **Error in an older file.** New England coal prices in `coal_AEO_2025_reference.csv` copy the South Atlantic column. The file's description says Mid-Atlantic, which would be up to $1.43 per MMBtu lower. New England has almost no coal power and ReEDS now uses a 2026 file by default, so the effect is small. The 2026 files are correct.
- **Open question.** ReEDS labels its 2024 geothermal costs as 2021 dollars and everything else as 2022 dollars. The 2023 files also have geothermal one year behind, so this may be deliberate. If it is not, geothermal costs are 8% too high. The public files do not settle it.

NREL staff posted the results of [their own AI-assisted audit](https://github.com/ReEDS-Model/ReEDS/issues/285) in November. It covers the model's code and does not mention either point.

## Our World in Data

Our World in Data (OWID) publishes totals next to shares, per-person values and yearly changes, so the figures can be tested against each other. Of 103 columns tested, 73 had no mismatch and 18 had mismatches in at most 1% of values. [owid_check.py](owid_check.py) repeats the test.

**One known error still affects anyone using the public CO₂ file.** Regional totals that include land use leave out some countries' emissions. OWID [corrected this on 18 December](https://github.com/owid/etl/pull/7689), but the [public file](https://github.com/owid/co2-data) dates from 10 November. Until it is updated, add the fossil and land-use columns yourself.

| Total since 1850, including land use | Public file, Mt | Sum of its two parts, Mt | Difference |
|---|---:|---:|---:|
| Africa | 143,988 | 167,578 | −14% |
| Low-income countries | 57,235 | 67,166 | −15% |
| Lower-middle-income countries | 220,397 | 250,617 | −12% |
| Asia | 847,071 | 897,814 | −6% |

For single recent years the gap is small, at most 1.2% among the regions we tabulated for 2024.

The other mismatches have ordinary explanations. Energy shares use the sum of energy sources as their base, which is up to 4.4% below the published total in Norway. Per-person methane and nitrous oxide differ mainly in very small countries, where rounding matters. We did not trace the differences in carbon intensity of energy for country groups.

## PyPSA technology-data

**The efficiency of a straw-fired heating plant falls to 3% in 2050.** [technology-data](https://github.com/PyPSA/technology-data) supplies cost and efficiency assumptions to PyPSA energy models. Its `biomass HOP` efficiency is 1.03 through 2030, then 0.78, 0.53, 0.28 and 0.03 from 2035 to 2050.

The cause is one cell in the Danish Energy Agency workbook it reads. On sheet `09c Straw HOP`, the 2050 annual efficiency is 3. The name-plate value beside it is 103.23, and the workbook's own range is 88 to 104. The years from 2035 to 2045 are interpolated toward the wrong value.

- **Fix:** use 103.23% for 2050, which makes every year 1.03.
- **Reach:** a code search found no use of `biomass HOP` in PyPSA-Eur, PyPSA-Earth or PyPSA-USA. It appears in older study repositories. We did not check whether any of them reads the affected years.
- **Reporting:** we found no earlier report. PyPSA rejects issues generated end to end by AI, so a person must write it. Given the limited reach, it ranks below the PUDL findings.

[techdata_check.py](techdata_check.py) compared 8,426 values in the agency's workbooks with their own uncertainty ranges. Most of the other values outside their range are minor emission, outage or size entries. We did not trace them.

## EIA-861 energy efficiency

**One filing triples national efficiency spending in 2024.** The Delaware Sustainable Energy Utility entered $13.06 billion in customer incentives for 15,692 MWh of savings. EIA's column is in thousands of dollars, and the filing appears to use whole dollars. The likely figure is $13.06 million, in line with $12–74 million in nearby years.

- **Effect:** US program costs for 2024 read $19.95 billion instead of about $6.9 billion. Costs were $6.4 billion in 2023 and $7.1 billion in 2025.
- **Source:** the error is in EIA's original `Energy_Efficiency_2024.xlsx`. PUDL copies it correctly.
- **Fix:** divide Delaware's 2024 incentive columns by 1,000, or exclude the entry.

PUDL's efficiency table also includes `total` rows beside the customer classes. Exclude them before adding up, or every figure doubles.
