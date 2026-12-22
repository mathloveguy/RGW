# Similar checks on two other datasets

22 December 2026. This is AI work without independent review. Nothing has been reported upstream.

| Dataset | Result |
|---|---|
| Our World in Data, energy and CO₂ files | No new error. One known error is fixed in their code but not yet in the public CO₂ file. |
| PyPSA `technology-data`, cost assumptions for energy models | One clear error, in a technology that current PyPSA models do not appear to use. |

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
