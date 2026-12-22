# Are the units right in PUDL's published tables?

22 December 2026

**Not everywhere. A scan of 220 tables found four columns with unit errors that we could not find reported. The original government files confirm all four.** [PUDL](https://catalyst.coop/pudl/) turns US federal energy filings into tables that analysts use directly. The errors are in both the nightly tables of 21 December and the stable release of 9 December. Two related PUDL errors are in the [triage review](../oss-audits-3/TRIAGE_REVIEW.md#report-first). Nothing has been reported to the maintainers yet.

## Findings

| ID | Column | Error | Evidence |
|---|---|---|---|
| PUDL-05 | `saidi_minutes` in the rural-cooperative [service interruption table](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/rus7.py#L397) | 2006 and 2007 are in hours, so they are 60 times too low as minutes. Affects 11,422 rows. | The RUS form for 2006–2007 asks for "average hours per consumer". The form from 2008 asks for "average minutes". The five-year average each cooperative reports rises by a median factor of **60.98** from 2007 to 2008 (572 cooperatives) and by 1.00 in the years before and after. |
| PUDL-06 | `depreciable_plant_base` in the FERC Form 1 [depreciation table](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/ferc1.py#L6134-L6139) | Labelled US dollars, but a million times too low for 1994 to 2020. The function says it converts thousands of dollars to dollars, then divides by 1,000 where it should multiply. | Electric plant in service divided by the largest entry for the same utility and year has a median of **1,070,569** (3,673 pairs). The [form](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/docs/data_sources/ferc1/ferc1_blank_2025-07-31.html) asks for thousands. The original 2020 file has a median entry of 13,577, published as 13.56. |
| PUDL-07 | `dry_cooling_fraction` in the internal EIA-860 [cooling equipment table](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L1417) | 100 times too low from 2012 on. | EIA's file has 100 for a fully dry system in 2011 and 1, formatted as a percentage, in 2012. PUDL publishes 1.0 and then 0.01. No later value exceeds 0.01 (348 rows). |
| PUDL-08 | `max_oil_heat_input` in the EIA-860 [multi-fuel generator table](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/src/pudl/transform/eia860.py#L669) | 100 times too low in 2012, the last year with data. | EIA's file has a median of 77 in 2011 and 0.75 in 2012. PUDL publishes 0.77 and then 0.0075. |

PUDL-07 and PUDL-08 share a cause: EIA switched from percentages to fractions in 2012, while the code divides every year by 100.

## Suggested fixes

These are untested proposals. We did not run PUDL's pipeline.

- PUDL-05: multiply 2006 and 2007 by 60.
- PUDL-06: multiply by 1,000 for years up to 2020, which leaves about 5% of utility-years wrong because they look reported in dollars. From 2021 there is no single factor. The form still asks for thousands, but about a third of utility-years look reported in dollars and a fifth in thousands of dollars.
- PUDL-07 and PUDL-08: divide by 100 only for years before 2012.

PUDL asks for a [human-written summary and disclosure of AI use](https://github.com/catalyst-cooperative/pudl/blob/bfccd4ce155c29ccf7eccd671b03cad1a79897ac/CONTRIBUTING.rst). One issue covering all four, with the evidence above, would be easier to review than four patches.

## What the scan does

[scan.py](scan.py) compares each numeric column between consecutive years for the same plant, utility or other key, and lists columns whose median changes by more than a factor of two. It covers tables under 30 MB that have a date and a usable key. It takes about half a minute once the 570 MB are downloaded. [check.py](check.py) tests the four findings on five published tables. [check_sources.py](check_sources.py) reads the units from the original RUS and EIA files, using the copies PUDL stores publicly. The FERC file was checked separately because it is 98 MB.

The scan also found problems PUDL already knows about, which supports the method:

- 1995 pumped-storage costs sit one column to the right ([issue 1666](https://github.com/catalyst-cooperative/pudl/issues/1666), open since 2022).
- `net_salvage_pct` and `revenue_per_kwh` mix percentages with fractions and cents with dollars. PUDL's own descriptions warn about both.

Most other jumps look like accounting changes or volatile items. One deserves a question to EIA or PUDL: green-pricing revenue is about $115 per MWh for homes in 2008 to 2010, against $33 in 2007 and $20 in 2011. The form may have asked for total revenue in those three years and only the premium in others.

## Limits

This is AI work without independent review. The original files were checked for 2007 and 2008 (RUS), 2011 and 2012 (EIA) and 2020 (FERC). Other years rest on the published values. The scan misses errors that affect all years equally and errors confined to a few records. It caught PUDL-06 only because the scaling changed in 2021. We searched PUDL's issues and pull requests by column and table name, which can miss a report worded differently. We have not measured any effect on published studies.
