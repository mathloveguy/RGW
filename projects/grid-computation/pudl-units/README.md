# Are the units right in PUDL's published tables?

22 December 2026

**Not everywhere. Five columns have wrong units and a sixth contradicts its own definition.** We found no earlier report of any of them. [PUDL](https://catalyst.coop/pudl/) turns US federal energy filings into tables that analysts use directly. The errors are in both the nightly tables of 21 December and the stable release of 9 December. A [tested patch](units.patch) fixes the five. Nothing has been reported to the maintainers yet.

These join two PUDL errors already in the [triage review](../oss-audits-3/TRIAGE_REVIEW.md#report-first).

## Findings

| ID | Column | Error | Evidence |
|---|---|---|---|
| PUDL-05 | `saidi_minutes`, [outages at rural cooperatives](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/rus7.py#L397) | 2006 and 2007 are in hours, so they are 60 times too low. Affects 11,422 rows. | The RUS form for 2006–2007 asks for "average hours per consumer". The form from 2008 asks for "average minutes". Each cooperative's five-year average rises by a median factor of **60.98** from 2007 to 2008 and by 1.00 in the years before and after. |
| PUDL-06 | `depreciable_plant_base`, [FERC Form 1 depreciation](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/ferc1.py#L6134-L6139) | Labelled US dollars, but a million times too low for most utilities from 1994 to 2020. The code divides thousands of dollars by 1,000 instead of multiplying. | Electric plant in service divided by the largest entry for the same utility and year has a median of **1,070,569** (3,673 pairs). The original 2020 file has a median entry of 13,577, published as 13.56. |
| PUDL-07 | `dry_cooling_fraction`, [EIA-860 cooling equipment](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L1417) (internal table) | 100 times too low from 2012 on. | EIA's file has 100 for a fully dry system in 2011 and 1 in 2012. The code divides every year by 100. No published value after 2011 exceeds 0.01 (348 rows). |
| PUDL-08 | `max_oil_heat_input`, [EIA-860 multi-fuel generators](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L669) | 100 times too low in 2012, the last year with data. | Same cause. EIA's median is 77 in 2011 and 0.75 in 2012. PUDL publishes 0.77 and then 0.0075. |
| PUDL-09 | `average_energy_cost_dollars_per_mwh`, [power bought by rural cooperatives](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/rus7.py#L568-L589) | A million times too low in every year. The median is $0.00006 per MWh. | Total cost divided by energy in the same row is **1,000,003** times the published value (15,107 rows, 2006–2020). The original column is in cents per kWh. The code treats it as an energy quantity and multiplies by 0.001 instead of 1,000. |
| PUDL-10 | `capacity_factor`, [renewable plants of rural cooperatives](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/rus12.py#L136) | A percentage, although PUDL [defines the column](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/metadata/fields.py#L939) as a fraction. | Generation divided by capacity gives 0.01 of the published value in all 495 rows. PUDL's data test allows values up to 100, so the maintainers must choose whether to convert or relabel. |

PUDL already handles the 2012 switch from percentages to fractions [for plant ownership](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L54-L58) and boiler efficiency. It missed the two columns in PUDL-07 and PUDL-08.

## The patch

We ran PUDL's own extraction and transform code on the original RUS files for 2006–2009 and EIA files for 2011–2012, with and without the patch. [check_patch.py](check_patch.py) repeats this.

| | Before | After |
|---|---|---|
| PUDL-05, median five-year average, 2006 to 2009 | 4.4, 4.9, 294, 299 | 266, 292, 294, 299 minutes |
| PUDL-07, fully dry system, 2011 and 2012 | 1, 0.01 | 1, 1 |
| PUDL-08, median, 2011 and 2012 | 0.77, 0.0075 | 0.77, 0.75 |
| PUDL-09, median price | $0.00005 per MWh | $49.90 per MWh |

PUDL-06 was tested on two made-up rows only. Its patch multiplies by 1,000 through 2020 and leaves later years as filed. No single factor works after 2020: the form still asks for thousands, but about a third of utility-years look reported in dollars and a fifth in thousands. About 5% of earlier utility-years also look reported in dollars and would become too high.

The 96 related PUDL unit tests pass with and without the patch. We did not run the full pipeline or its data tests. A direct check shows that the two PUDL data tests on outage minutes would still pass.

PUDL asks for a [human-written summary and disclosure of AI use](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/CONTRIBUTING.rst). One issue covering all six is the simplest first step.

## How the errors were found

- [scan.py](scan.py) compares each numeric column between consecutive years for the same plant, utility or other key. It lists columns whose median changes by more than a factor of two. It covered 220 tables under 30 MB, takes about half a minute after a 570 MB download, and found PUDL-05 to PUDL-08.
- Comparing unit values with the totals beside them found PUDL-09 and PUDL-10, which affect every year equally.
- [check.py](check.py) tests all six on the published tables. [check_sources.py](check_sources.py) reads the units from the original RUS and EIA files, which PUDL stores publicly.

The scan also found problems PUDL already knows about. Pumped-storage costs for 1995 sit one column to the right ([issue 1666](https://github.com/catalyst-cooperative/pudl/issues/1666), open since 2022). PUDL's descriptions already warn that `net_salvage_pct` and `revenue_per_kwh` mix units.

Most other jumps look like accounting changes or volatile items. One is worth a question to EIA or PUDL: green-pricing revenue is about $115 per MWh for homes in 2008 to 2010, against $33 in 2007 and $20 in 2011. The form may have asked for total revenue in those three years and only the premium in others.

## Limits

This is AI work without independent review. Original files were checked for 2006 to 2009 (RUS Form 7), 2011 and 2012 (EIA) and 2020 (FERC). Other years rest on published values. We searched PUDL's issues and pull requests by column and table name, which can miss a report worded differently. Errors confined to a few records, and 24 tables over 30 MB, were not covered. We have not measured any effect on published studies.
