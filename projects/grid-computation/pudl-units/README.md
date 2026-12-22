# Are the units right in PUDL's published tables?

22 December 2026

**Not everywhere. Five columns have wrong units, a sixth contradicts its own definition, and one is empty for the two newest editions. The 2025 plant tables also leave out about 40 GW of utility wind and solar without saying so.** We found no earlier report of any of these. [PUDL](https://catalyst.coop/pudl/) turns US federal energy filings into tables that analysts use directly. The errors are in both the nightly tables of 21 December and the stable release of 9 December. Tested patches fix [the five](units.patch) and [the empty column](aeo.patch). Nothing has been reported to the maintainers yet.

These join two PUDL errors already in the [triage review](../oss-audits-3/TRIAGE_REVIEW.md#report-first).

## Findings

| ID | Column | Error | Evidence |
|---|---|---|---|
| PUDL-05 | `saidi_minutes`, [outages at rural cooperatives](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/rus7.py#L397) | 2006 and 2007 are in hours, so they are 60 times too low. Affects 11,422 rows. | The RUS form for 2006–2007 asks for "average hours per consumer". The form from 2008 asks for "average minutes". Each cooperative's five-year average rises by a median factor of **60.98** from 2007 to 2008 and by 1.00 in the years before and after. |
| PUDL-06 | `depreciable_plant_base`, [FERC Form 1 depreciation](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/ferc1.py#L6134-L6139) | Labelled US dollars, but a million times too low for most utilities from 1994 to 2020. The code divides thousands of dollars by 1,000 instead of multiplying. | Electric plant in service divided by the largest entry for the same utility and year has a median of **1,070,569** (3,673 pairs). The original 2020 file has a median entry of 13,559 thousand dollars, published as 13.56 dollars. |
| PUDL-07 | `dry_cooling_fraction`, [EIA-860 cooling equipment](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L1417) (internal table) | 100 times too low from 2012 on. | EIA's file has 100 for a fully dry system in 2011 and 1 in 2012. The code divides every year by 100. No published value after 2011 exceeds 0.01 (348 rows). |
| PUDL-08 | `max_oil_heat_input`, [EIA-860 multi-fuel generators](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L669) | 100 times too low in 2012, the last year with data. | Same cause. EIA's median is 77 in 2011 and 0.75 in 2012. PUDL publishes 0.77 and then 0.0075. |
| PUDL-09 | `average_energy_cost_dollars_per_mwh`, [power bought by rural cooperatives](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/rus7.py#L568-L589) | A million times too low in every year. The median is $0.00006 per MWh. | Total cost divided by energy in the same row is **1,000,003** times the published value (15,107 rows, 2006–2020). The original column is in cents per kWh. The code treats it as an energy quantity and multiplies by 0.001 instead of 1,000. |
| PUDL-10 | `capacity_factor`, [renewable plants of rural cooperatives](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/rus12.py#L136) | A percentage, although PUDL [defines the column](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/metadata/fields.py#L939) as a fraction. | Generation divided by capacity gives 0.01 of the published value in all 495 rows. PUDL's data test allows values up to 100, so the maintainers must choose whether to convert or relabel. |
| PUDL-13 | `fuel_cost_real_per_mmbtu_eiaaeo`, [EIA's projected fuel costs for power plants](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eiaaeo.py#L672-L681) | Empty in all 62,933 rows from the 2025 and 2026 Annual Energy Outlooks. The column for the dollar year says 2022 in those rows. | The code only reads prices in 2022 dollars. EIA's files for those editions use 2024 and 2025 dollars. Prices in current dollars are complete. |

## Missing wind and solar plants in 2025

**PUDL-14: most large utility-owned wind and solar plants vanish from PUDL's FERC Form 1 plant tables in 2025.** Someone using the [all-plants table](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/metadata/resources/ferc1.py#L1993) would see utility solar capacity fall by 92% in one year.

| Capacity in `out_ferc1__yearly_all_plants`, GW | 2023 | 2024 | 2025 as published | 2025 with the missing plants |
|---|---:|---:|---:|---:|
| Solar | 11.0 | 16.2 | **1.2** | 19.9 |
| Wind | 24.7 | 24.8 | **8.4** | 29.0 |

FERC [changed its accounts and forms for renewable plants](https://www.federalregister.gov/documents/2023/10/05/2023-14994/accounting-and-reporting-treatment-of-certain-renewable-energy-assets). In the 2025 filings, these plants are on a new schedule 404 instead of schedule 402. PUDL reads the new schedule into its raw database, but not into its finished tables.

- **The missing rows.** [ferc_renewables_2025.csv](ferc_renewables_2025.csv) lists all 404 plants (39.7 GW, 91.9 TWh, 49 utilities) with PUDL's column names and utility IDs. [ferc_renewables_2025.py](ferc_renewables_2025.py) rebuilds it.
- **Check against 2024.** PUDL's 2024 steam-plant table has 221 large wind and solar plants, and its 2025 table has none. We found 183 of them on the new schedule by utility and name, and 182 have the same capacity within 5%. The rest may have changed names.
- **Double counting.** Five Pacific Gas & Electric solar plants (80 MW) are also in the small-plants table. The totals above count them once.
- **Also affected:** the table that links FERC plants to EIA plants (`out_pudl__yearly_assn_eia_ferc1_plant_parts`) has the same drop.
- **What the maintainers know.** Their [June update](https://github.com/catalyst-cooperative/pudl/pull/5236) says they want the new renewable and storage tables "but not in this PR". We found no open issue for it and no warning to users. The all-plants description even lists schedule 404 as included, apparently a slip for 410. [renewables_warning.patch](renewables_warning.patch) adds a warning and corrects that.

## Problems that start at the source agencies

Two more problems appear to come from the source agencies. PUDL passes the values through without a warning. [check_large.py](check_large.py) repeats both checks.

- **PUDL-11, hydrogen chloride rates in the [EPA mercury and air toxics table](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/extract/epamats.py#L44-L46).** The columns are labelled pounds per MWh and per MMBtu. In 141,340 of 218,206 hourly rows at least one rate is instead per GWh or per trillion Btu, so it is 1,000 or 1,000,000 times too high. The mass in the same row shows which. Those rows have a median input rate of 320 "pounds per MMBtu", against 0.00032 calculated from the mass. All five plants with data are affected.
- **PUDL-12, heat input of wind, solar, hydro and geothermal plants in EIA-923 (`fuel_consumed_mmbtu`).** It drops from about 8.8 to 3.4 MMBtu per MWh in 2022. The new value, 3.412, is the energy content of the electricity itself, so EIA appears to have stopped counting these plants at a fossil-plant heat rate. That is a change of method, not an error. A trend across 2021 and 2022 is misleading without a warning.

PUDL already handles the 2012 switch from percentages to fractions [for plant ownership](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L54-L58) and boiler efficiency. It missed the two columns in PUDL-07 and PUDL-08.

## The patch

We ran PUDL's own code on the original RUS files for 2006–2009, EIA files for 2011–2012 and the FERC file for 2020, with and without the patch. [check_patch.py](check_patch.py) repeats this.

| | Before | After |
|---|---|---|
| PUDL-05, median five-year average, 2006 to 2009 | 4.4, 4.9, 294, 299 | 266, 292, 294, 299 minutes |
| PUDL-06, plant in service divided by the largest entry, 141 utilities, 2020 | 1,083,000 | 1.083 |
| PUDL-07, fully dry system, 2011 and 2012 | 1, 0.01 | 1, 1 |
| PUDL-08, median, 2011 and 2012 | 0.77, 0.0075 | 0.77, 0.75 |
| PUDL-09, median price | $0.00005 per MWh | $49.90 per MWh |

Without the patch, the FERC run reproduces PUDL's published 2020 values exactly. We skipped the steps that parse asset lifetimes and assign utility IDs, which do not affect the dollar column.

The PUDL-06 patch multiplies by 1,000 through 2020 and leaves later years as filed. No single factor works after 2020: the form still asks for thousands, but about a third of utility-years look reported in dollars and a fifth in thousands. About 5% of earlier utility-years also look reported in dollars and would become too high.

The 96 related PUDL unit tests pass with and without the patch. We did not run the full pipeline or its data tests. A direct check shows that the two PUDL data tests on outage minutes would still pass.

The patch applies together with the earlier [PUDL-01](../oss-audits-4/grid-uc-expansion/patches/PUDL-01.patch) and [PUDL-02](../oss-audits-4/grid-uc-expansion/patches/PUDL-02.patch) patches. With all three, PUDL's code turns the original 2009 cooling-water files into rates that match 2010 (median ratio 1, down from 448.8, for 984 withdrawal, 821 discharge and 569 consumption systems). In a wider set of tests, 232 passed. Two could not start, with or without the patches, because we skipped PUDL's shared test setup, which needs a blocked download.

PUDL asks for a [human-written summary and disclosure of AI use](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/CONTRIBUTING.rst). One issue covering PUDL-05 to PUDL-10 and PUDL-13 is the simplest first step. PUDL-14 deserves its own, because the gap is large and others already read that table, including [an RMI model](https://github.com/rmi-electricity/patio). PUDL-11 and PUDL-12 are requests for a warning or a clean-up.

**PUDL-13 has its own patch**, [aeo.patch](aeo.patch), which reads the dollar year from EIA's units. We ran PUDL's code on EIA's original 2023, 2025 and 2026 files with and without it. The patch fills all 62,933 values and sets the dollar years to 2024 and 2025. In those years real and current prices are equal, as they should be. No other published value changes. The patch applies together with the other three. [check_aeo_patch.py](check_aeo_patch.py) repeats this.

The same table lists $0 for 40% of its coal prices. EIA enters zero when a region burns no coal, so these are missing prices, not free coal. A warning in PUDL's description would help. The same zeros [cause a larger problem in PowerGenome](OTHER_DATASETS.md#powergenome).

## How the errors were found

- [scan.py](scan.py) compares each numeric column between consecutive years for the same plant, utility or other key. It lists columns whose median changes by more than a factor of two. It covered 220 tables under 30 MB, takes about half a minute after a 570 MB download, and found PUDL-05 to PUDL-08.
- Comparing unit values with the totals beside them found PUDL-09 and PUDL-10, which affect every year equally.
- We ran the same yearly comparison on eight tables over 30 MB, and sampled EPA's hourly emissions and the hourly wind and solar profiles. This found PUDL-12 and no other unit error. Comparing masses with rates in the EPA air toxics table found PUDL-11.
- [blank_scan.py](blank_scan.py) lists columns that are filled one year and empty the next, in 280 tables. A similar scan looked for whole categories that disappear, and found PUDL-14. We reviewed the results from the finished tables. The only other error was PUDL-13. The rest that we traced follow changes in the source forms, such as FERC splitting purchased energy in 2021 and the pipeline regulator dropping excess-flow valve counts in 2023.
- [check.py](check.py) tests PUDL-05 to PUDL-10 on the published tables. [check_sources.py](check_sources.py) reads the units from the original RUS and EIA files, which PUDL stores publicly.

The scan also found problems PUDL already knows about. Pumped-storage costs for 1995 sit one column to the right ([issue 1666](https://github.com/catalyst-cooperative/pudl/issues/1666), open since 2022). PUDL's descriptions already warn that `net_salvage_pct` and `revenue_per_kwh` mix units.

Most other jumps look like accounting changes or volatile items. One is worth a question to EIA or PUDL: green-pricing revenue is about $115 per MWh for homes in 2008 to 2010, against $33 in 2007 and $20 in 2011. The form may have asked for total revenue in those three years and only the premium in others.

[Similar checks on seven other datasets](OTHER_DATASETS.md) found free coal in PowerGenome's fuel prices, two errors in residential solar in NREL's Annual Technology Baseline, and outdated Google Cloud figures in CodeCarbon. PUDL-13 came out of the PowerGenome check.

## Limits

No other RGW result uses the affected columns. The power-plan notes use PUDL's copies of other FERC, EPA and EIA data.

This is AI work without independent review. Original files were checked for 2006 to 2009 (RUS Form 7), 2011 and 2012 (EIA) and 2020 (FERC). Other years rest on published values. We searched PUDL's issues and pull requests by column and table name, which can miss a report worded differently. We did not read EPA's or EIA's own files for PUDL-11 and PUDL-12. Errors confined to a few records, and 13 large tables that mostly repeat others, were not covered. We have not measured any effect on published studies.
