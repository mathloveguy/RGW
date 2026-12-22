# Similar checks on three other datasets

22 December 2026. This is AI work without independent review. Nothing has been reported upstream.

| Dataset | Result |
|---|---|
| NREL Annual Technology Baseline (ATB) 2025, US power plant costs | Two errors in residential solar: swapped maintenance costs, and outdated financing after its tax credit ends. |
| Our World in Data, energy and CO₂ files | No new error. One known error is fixed in their code but not yet in the public CO₂ file. |
| PyPSA `technology-data`, cost assumptions for energy models | One clear error, in a technology that current PyPSA models do not appear to use. |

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
