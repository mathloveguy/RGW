# The same checks on Our World in Data's energy and CO₂ files

22 December 2026

**We found nothing new to report.** Our World in Data (OWID) publishes totals next to shares, per-person values and yearly changes, so the figures can be tested against each other. Of 103 columns tested, 73 had no mismatch and 18 had mismatches in at most 1% of values. [owid_check.py](owid_check.py) repeats the test.

**One known error still affects anyone using the public CO₂ file.** Regional totals that include land use leave out some countries' emissions. OWID [corrected this on 18 December](https://github.com/owid/etl/pull/7689), but the [public file](https://github.com/owid/co2-data) dates from 10 November. Until it is updated, add the fossil and land-use columns yourself.

| Total since 1850, including land use | Public file, Mt | Sum of its two parts, Mt | Difference |
|---|---:|---:|---:|
| Africa | 143,988 | 167,578 | −14% |
| Low-income countries | 57,235 | 67,166 | −15% |
| Lower-middle-income countries | 220,397 | 250,617 | −12% |
| Asia | 847,071 | 897,814 | −6% |

For single recent years the gap is small, at most 1.2% among the regions we tabulated for 2024.

The other mismatches have ordinary explanations. Energy shares use the sum of energy sources as their base, which is up to 4.4% below the published total in Norway. Per-person methane and nitrous oxide differ mainly in very small countries, where rounding matters. We did not trace the differences in carbon intensity of energy for country groups.

This is AI work without independent review.
